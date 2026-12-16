"""Find, collect and label the pictures of a collage video.

Every video keeps its pictures in <video>/img/ and one label file, img/nhan.json, that says
for each picture what it is (person / object / background), what it shows, how to cut it,
and where it came from. Labels come from the user, from Claude looking at the pictures, or
from this script's own guesses (marked "auto" until someone checks them).

    python -X utf8 images.py needs  workspace/ten/storyboard.json          # what pictures the story still lacks → img/can-tim.json
    python -X utf8 images.py search workspace/ten/img                      # search the web for every need that has a query
    python -X utf8 images.py search workspace/ten/img --id xe --q "red vintage car isolated white" --kind object
    python -X utf8 images.py pick   workspace/ten/img xe 3 [--cut color] [--desc "..."]
    python -X utf8 images.py scan   workspace/ten/img                      # the user's own pictures: guess labels, make a contact sheet
    python -X utf8 images.py label  workspace/ten/img xe desc="xe hơi đỏ cũ" cut=color tags=xe,đỏ
    python -X utf8 images.py assets workspace/ten/storyboard.json          # labels → storyboard "assets" + img/NGUON-ANH.md

Web sources, all free to use in a video with the licence filters below:
  openverse  (no key)  CC0, public domain and CC BY pictures from Flickr, Wikimedia and others
  commons    (no key)  Wikimedia Commons, same licences
  pexels     PEXELS_API_KEY (env or settings.json "pexels_api_key"), Pexels licence, no credit needed
  pixabay    PIXABAY_API_KEY (env or settings.json "pixabay_api_key"), Pixabay licence, no credit needed
Share-alike (CC BY-SA) and non-commercial licences are skipped unless --allow-sa is given.
"""
from __future__ import annotations

import argparse
import html
import io
import json
import os
import re
import shutil
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

UA = "VideoMMO-collage-image-search/1.0"
MAX_BYTES = 15 * 1024 * 1024
KINDS = ("person", "object", "background", "texture")
PREFIX = {"nguoi": "person", "nhanvat": "person", "person": "person", "vat": "object", "dovat": "object", "object": "object",
          "nen": "background", "bg": "background", "background": "background", "texture": "texture", "giay": "texture"}
HUE_NAMES = [("red", [(0, 10), (170, 180)]), ("yellow", [(18, 36)]), ("green", [(36, 90)]), ("blue", [(90, 135)])]
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def log(*a):
    print(*a, flush=True)


def slug(s: str) -> str:
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "anh"


# ------------------------------------------------------------------ label file
def load_labels(img: Path) -> dict:
    f = img / "nhan.json"
    return json.loads(f.read_text("utf-8")) if f.exists() else {}


def save_labels(img: Path, labels: dict) -> None:
    img.mkdir(parents=True, exist_ok=True)
    (img / "nhan.json").write_text(json.dumps(labels, ensure_ascii=False, indent=2), "utf-8")


# ------------------------------------------------------------------ looking at a picture
def inspect(im: Image.Image) -> dict:
    """Cheap facts that decide how a picture can be used: transparent? plain background? main colour?"""
    im = im.copy()
    im.thumbnail((400, 400))
    rgba = np.array(im.convert("RGBA"))
    rgb, a = rgba[..., :3].astype(np.float32), rgba[..., 3]
    out = {"transparent": bool((a < 250).mean() > 0.01)}
    b = max(2, min(rgb.shape[:2]) // 50)
    border = np.concatenate([rgb[:b].reshape(-1, 3), rgb[-b:].reshape(-1, 3), rgb[:, :b].reshape(-1, 3), rgb[:, -b:].reshape(-1, 3)])
    med = np.median(border, axis=0)
    spread = float(np.percentile(np.linalg.norm(border - med, axis=1), 85))
    out["plain_bg"] = out["transparent"] or spread < 24
    out["bg_light"] = bool(med.mean() > 200)
    import cv2
    hsv = cv2.cvtColor(rgba[..., :3], cv2.COLOR_RGB2HSV)
    sat = (hsv[..., 1] > 90) & (hsv[..., 2] > 60) & (a > 128)
    out["colourful"] = float(sat.mean())
    best, share = None, 0.0
    for name, ranges in HUE_NAMES:
        sel = np.zeros(sat.shape, bool)
        for lo, hi in ranges:
            sel |= (hsv[..., 0] >= lo) & (hsv[..., 0] <= hi)
        s = float((sel & sat).mean())
        if s > share:
            best, share = name, s
    out["main_colour"] = best if share > 0.06 else None
    return out


def guess_label(fname: str, w: int, h: int, facts: dict) -> dict:
    stem = Path(fname).stem
    parts = re.split(r"[_\-\s]+", slug(stem), maxsplit=1)
    kind = PREFIX.get(parts[0].replace("-", ""))
    name = parts[1] if kind and len(parts) > 1 else slug(stem)
    by = "user" if kind else "auto"
    if not kind:
        if facts["plain_bg"]:
            kind = "object"
        elif w >= h * 1.2 or h >= w * 1.6:
            kind = "background"
        else:
            kind = "object"
    lab = {"file": fname, "kind": kind, "desc": "", "tags": [], "size": [w, h], "plain_bg": facts["plain_bg"],
           "transparent": facts["transparent"], "labeled_by": by}
    lab.update(cut_for(kind, facts))
    return lab, name


def cut_for(kind: str, facts: dict) -> dict:
    if kind == "background" or kind == "texture":
        return {"cut": None}
    if kind == "person":
        return {"cut": "spot", "keep": facts["main_colour"]} if facts.get("main_colour") in ("red", "green") else {"cut": "bw"}
    return {"cut": "color"}


# ------------------------------------------------------------------ contact sheet
def _font(size: int, bold=False):
    for f in (["arialbd.ttf", "segoeuib.ttf"] if bold else ["arial.ttf", "segoeui.ttf"]):
        for d in (Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts", Path("/usr/share/fonts/truetype/dejavu")):
            if (d / f).exists():
                return ImageFont.truetype(str(d / f), size)
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def contact_sheet(items: list[tuple[str, Path, list[str]]], dst: Path, title: str, cols: int = 4, tile: int = 300) -> Path:
    """items: (big number/label, picture path, lines under it). Checkerboard behind transparent pictures."""
    rows = max(1, (len(items) + cols - 1) // cols)
    th = tile + 62
    sheet = Image.new("RGB", (cols * tile + (cols + 1) * 10, rows * th + (rows + 1) * 10 + 44), (236, 232, 222))
    d = ImageDraw.Draw(sheet)
    d.text((12, 10), title, fill=(30, 30, 30), font=_font(22, True))
    fb, fs = _font(30, True), _font(15)
    cb = Image.new("RGB", (tile, tile), (255, 255, 255))
    cd = ImageDraw.Draw(cb)
    for y in range(0, tile, 16):
        for x in range(0, tile, 16):
            if (x + y) // 16 % 2:
                cd.rectangle([x, y, x + 15, y + 15], fill=(214, 214, 214))
    for i, (tag, p, lines) in enumerate(items):
        x0 = 10 + (i % cols) * (tile + 10)
        y0 = 54 + (i // cols) * (th + 10)
        try:
            im = Image.open(p)
            im.thumbnail((tile, tile))
            cell = cb.copy() if im.mode in ("RGBA", "LA", "P") else Image.new("RGB", (tile, tile), (250, 248, 242))
            im = im.convert("RGBA")
            cell.paste(im, ((tile - im.width) // 2, (tile - im.height) // 2), im)
        except Exception as e:  # noqa: BLE001
            cell = cb.copy()
            ImageDraw.Draw(cell).text((10, 10), f"lỗi: {e}"[:40], fill=(200, 0, 0), font=fs)
        sheet.paste(cell, (x0, y0))
        d.rectangle([x0, y0, x0 + 8 + d.textlength(tag, font=fb) + 8, y0 + 40], fill=(20, 20, 20))
        d.text((x0 + 8, y0 + 3), tag, fill=(255, 214, 0), font=fb)
        for k, line in enumerate(lines[:3]):
            d.text((x0 + 2, y0 + tile + 3 + k * 19), line[:44], fill=(40, 40, 40), font=fs)
    dst.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dst, quality=86)
    return dst


# ------------------------------------------------------------------ web
def _get(url: str, timeout=25, accept="application/json") -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - fixed https sources
        data = r.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file quá lớn")
    return data


def _json(url: str, headers: dict | None = None) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=25) as r:  # noqa: S310
        return json.loads(r.read().decode("utf-8"))


def _strip(s: str | None) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def _lic_ok(lic: str, allow_sa: bool) -> bool:
    l = lic.lower()
    if re.search(r"\bnc\b|non-?commercial|\bnd\b|no-?deriv", l):
        return False
    if re.search(r"\bsa\b|share-?alike", l):
        return allow_sa
    return bool(re.search(r"cc0|public domain|\bpd\b|^pd-|cc[ -]by|attribution", l))


def src_openverse(q: str, n: int, kind: str, allow_sa: bool) -> list[dict]:
    lic = "cc0,pdm,by" + (",by-sa" if allow_sa else "")
    params = {"q": q, "license": lic, "page_size": min(20, max(n * 2, 10)), "mature": "false"}
    if kind == "background":
        params["aspect_ratio"] = "wide"
    data = _json("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(params))
    out = []
    for r in data.get("results", []):
        name = f"{r.get('license', '')}".upper()
        name = "CC0" if name == "CC0" else "Public Domain" if name == "PDM" else f"CC {name} {r.get('license_version') or ''}".strip()
        out.append({"site": "openverse/" + (r.get("source") or r.get("provider") or "?"), "title": r.get("title") or "",
                    "url": r.get("url"), "fallback": f"https://api.openverse.org/v1/images/{r['id']}/thumb/?full_size=true",
                    "page": r.get("foreign_landing_url"), "author": r.get("creator") or "", "license": name,
                    "license_url": r.get("license_url"), "w": r.get("width"), "h": r.get("height"),
                    "attribution_required": name not in ("CC0", "Public Domain")})
    return out


def src_commons(q: str, n: int, kind: str, allow_sa: bool) -> list[dict]:
    params = {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{q} filetype:bitmap", "gsrnamespace": 6,
              "gsrlimit": min(40, n * 4), "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1600,
              "iiextmetadatafilter": "LicenseShortName|Artist|AttributionRequired|ObjectName"}
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    data = _json(url)
    if "error" in data:  # "search is too busy" happens; one retry
        time.sleep(4)
        data = _json(url)
        if "error" in data:
            raise RuntimeError(data["error"].get("info", "lỗi API"))
    pages = sorted((data.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata") or {}
        lic = _strip((md.get("LicenseShortName") or {}).get("value"))
        if not lic or not _lic_ok(lic, allow_sa) or ii.get("mime") not in ("image/jpeg", "image/png", "image/webp"):
            continue
        out.append({"site": "wikimedia-commons", "title": _strip((md.get("ObjectName") or {}).get("value")) or p.get("title", ""),
                    "url": ii.get("thumburl") or ii.get("url"), "fallback": ii.get("url"), "page": ii.get("descriptionurl"),
                    "author": _strip((md.get("Artist") or {}).get("value"))[:120], "license": lic, "w": ii.get("width"), "h": ii.get("height"),
                    "attribution_required": (md.get("AttributionRequired") or {}).get("value", "true") != "false"
                    and not re.search(r"public domain|cc0|pd", lic, re.I)})
    return out


def _key(name: str) -> str | None:
    if os.environ.get(name.upper()):
        return os.environ[name.upper()]
    for p in [Path.cwd(), *Path.cwd().parents, *Path(__file__).resolve().parents]:
        s = p / "settings.json"
        if s.exists() and (p / "app").is_dir():
            try:
                return json.loads(s.read_text("utf-8")).get(name.lower()) or None
            except Exception:  # noqa: BLE001
                return None
    return None


def src_pexels(q: str, n: int, kind: str, allow_sa: bool) -> list[dict]:
    key = _key("pexels_api_key")
    if not key:
        return []
    params = {"query": q, "per_page": min(30, n * 2)}
    if kind == "background":
        params["orientation"] = "landscape"
    data = _json("https://api.pexels.com/v1/search?" + urllib.parse.urlencode(params), {"Authorization": key})
    return [{"site": "pexels", "title": p.get("alt") or "", "url": p["src"].get("large2x") or p["src"]["original"], "fallback": p["src"].get("large"),
             "page": p.get("url"), "author": p.get("photographer") or "", "license": "Pexels License", "w": p.get("width"), "h": p.get("height"),
             "attribution_required": False} for p in data.get("photos", [])]


def src_pixabay(q: str, n: int, kind: str, allow_sa: bool) -> list[dict]:
    key = _key("pixabay_api_key")
    if not key:
        return []
    params = {"key": key, "q": q[:100], "per_page": max(3, min(50, n * 2)), "safesearch": "true", "image_type": "photo"}
    if kind == "background":
        params["orientation"] = "horizontal"
    data = _json("https://pixabay.com/api/?" + urllib.parse.urlencode(params))
    return [{"site": "pixabay", "title": h.get("tags") or "", "url": h.get("largeImageURL"), "fallback": h.get("webformatURL"),
             "page": h.get("pageURL"), "author": h.get("user") or "", "license": "Pixabay Content License", "w": h.get("imageWidth"),
             "h": h.get("imageHeight"), "attribution_required": False} for h in data.get("hits", [])]


SOURCES = {"openverse": src_openverse, "commons": src_commons, "pexels": src_pexels, "pixabay": src_pixabay}


def _download(c: dict, dst_noext: Path) -> Path | None:
    """Download, open with PIL, re-encode: what lands on disk is a clean JPG/PNG, never the server's bytes."""
    for url in (c.get("url"), c.get("fallback")):
        if not url or not url.startswith("https://"):
            continue
        try:
            data = _get(url, accept="image/*")
            im = Image.open(io.BytesIO(data))
            im.load()
            if min(im.size) < 160:
                raise ValueError("ảnh quá nhỏ")
            if max(im.size) > 2400:
                im.thumbnail((2400, 2400), Image.LANCZOS)
            has_a = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
            if has_a:
                p = dst_noext.with_suffix(".png")
                im.convert("RGBA").save(p, optimize=True)
            else:
                p = dst_noext.with_suffix(".jpg")
                im.convert("RGB").save(p, quality=92)
            return p
        except Exception as e:  # noqa: BLE001
            c.setdefault("errors", []).append(f"{url[:60]}…: {e}")
    return None


STYLE_WORDS = {"isolated", "white", "plain", "background", "png", "transparent", "cutout", "on", "a", "an", "the", "of", "with", "photo", "photograph", "image"}


def _looser(q: str) -> list[str]:
    """Search engines here AND every word: a long query finds nothing. Try it, then without style words, then shorter."""
    out = [q]
    words = [w for w in q.split() if w.lower() not in STYLE_WORDS]
    while len(words) >= 2:
        t = " ".join(words)
        if t not in out:
            out.append(t)
        words = words[:-1]
    return out


def search_one(img: Path, nid: str, q: str, kind: str, n: int, sources: list[str], allow_sa: bool, note: str = "") -> Path | None:
    cand_dir = img / "_ung-vien" / nid
    if cand_dir.exists():
        shutil.rmtree(cand_dir)
    cand_dir.mkdir(parents=True)
    found: list[dict] = []
    for s in sources:
        for qq in _looser(q):
            try:
                got = SOURCES[s](qq, n, kind, allow_sa)
            except Exception as e:  # noqa: BLE001
                log(f"  {s}: lỗi ({e})")
                break
            if got:
                log(f"  {s}: {len(got)} kết quả" + (f" (nới từ khóa thành \"{qq}\")" if qq != q else ""))
                found += got
                break
        else:
            log(f"  {s}: 0 kết quả")
    # interleave the sources so one site does not fill every slot
    by_site: dict[str, list] = {}
    for c in found:
        by_site.setdefault(c["site"].split("/")[0], []).append(c)
    order = []
    while any(by_site.values()):
        for k in list(by_site):
            if by_site[k]:
                order.append(by_site[k].pop(0))
    meta, tiles = [], []
    for c in order:
        if len(meta) >= n:
            break
        k = len(meta) + 1
        p = _download(c, cand_dir / f"{k:02d}")
        if not p:
            continue
        with Image.open(p) as im:
            facts = inspect(im)
            c["w"], c["h"] = im.size
        c.update(file=p.name, n=k, facts=facts)
        meta.append(c)
        flags = ("PNG trong" if facts["transparent"] else "nền trơn" if facts["plain_bg"] else "nền rối")
        tiles.append((f"{k}", p, [f"{c['w']}x{c['h']} · {flags}", f"{c['license']} · {c['site'].split('/')[-1]}", c["title"][:44]]))
        time.sleep(0.2)
    (cand_dir / "ung-vien.json").write_text(json.dumps({"id": nid, "query": q, "kind": kind, "note": note, "candidates": meta},
                                                       ensure_ascii=False, indent=2), "utf-8")
    if not tiles:
        log(f"  → không tải được ảnh nào cho \"{nid}\"; đổi từ khóa (tiếng Anh, cụ thể hơn) hoặc xin ảnh người dùng")
        return None
    sheet = contact_sheet(tiles, cand_dir / "sheet.jpg", f"{nid} — \"{q}\" ({kind})")
    log(f"  → {len(tiles)} ảnh, tờ xem: {sheet}")
    return sheet


# ------------------------------------------------------------------ commands
def cmd_needs(a):
    sb_path = Path(a.storyboard)
    sb = json.loads(sb_path.read_text("utf-8"))
    img = sb_path.parent / "img"
    have = set((sb.get("assets") or {}).keys()) | set(load_labels(img).keys())
    needs_f = img / "can-tim.json"
    needs = json.loads(needs_f.read_text("utf-8")) if needs_f.exists() else []
    known = {n["id"] for n in needs}
    stand_ins = []

    def walk(items, scene):
        for it in items or []:
            t = it.get("type")
            if t in ("cutout", "photo") and it.get("src") not in have and it.get("src") not in known:
                needs.append({"id": it["src"], "kind": "object" if t == "cutout" else "background",
                              "query": "", "scene": scene["id"], "say": scene.get("say", "")})
                known.add(it["src"])
            if t in ("figure", "emoji"):
                stand_ins.append((scene["id"], t, it.get("char") or it.get("mood") or "", scene.get("say", "")))
            walk(it.get("items"), scene)

    for sc in sb.get("scenes", []):
        bg = sc.get("bg") if isinstance(sc.get("bg"), dict) else {}
        if bg.get("photo") and bg["photo"] not in have and bg["photo"] not in known:
            needs.append({"id": bg["photo"], "kind": "background", "query": "", "scene": sc["id"], "say": sc.get("say", "")})
            known.add(bg["photo"])
        walk(sc.get("items"), sc)
    img.mkdir(parents=True, exist_ok=True)
    needs_f.write_text(json.dumps(needs, ensure_ascii=False, indent=2), "utf-8")
    log(f"Ảnh storyboard gọi mà chưa có: {sum(1 for n in needs if n['id'] not in have)}  → {needs_f}")
    for n in needs:
        if n["id"] not in have:
            log(f"  {n['id']:<14} {n['kind']:<10} query: {n.get('query') or '(chưa có, cần điền)'}")
    if stand_ins:
        log(f"\nĐồ thế chỗ (figure/emoji) có thể thay bằng ảnh thật: {len(stand_ins)}")
        for sid, t, what, say in stand_ins:
            log(f"  [{sid}] {t} {what}  — \"{say[:60]}\"")


def cmd_search(a):
    img = Path(a.img)
    allow_sa = a.allow_sa
    sources = [s.strip() for s in a.source.split(",") if s.strip()]
    for s in ("pexels", "pixabay"):
        if s in sources and not _key(f"{s}_api_key"):
            sources.remove(s)
    if a.q:
        if not a.id:
            sys.exit("--q cần đi kèm --id")
        jobs = [{"id": a.id, "query": a.q, "kind": a.kind}]
    else:
        f = img / "can-tim.json"
        if not f.exists():
            sys.exit(f"chưa có {f}; chạy 'needs' hoặc dùng --id/--q")
        labels = load_labels(img)
        jobs = [n for n in json.loads(f.read_text("utf-8")) if n.get("query") and (a.redo or n["id"] not in labels)]
        if a.only:
            jobs = [n for n in jobs if n["id"] in a.only.split(",")]
    if not jobs:
        log("Không có gì để tìm (mỗi mục trong can-tim.json cần 'query'; mục đã có nhãn thì bỏ qua, thêm --redo để tìm lại).")
        return
    log(f"Nguồn: {', '.join(sources)}  ·  giấy phép: CC0, public domain, CC BY{', CC BY-SA' if allow_sa else ''}{' + Pexels/Pixabay' if any(s in sources for s in ('pexels', 'pixabay')) else ''}")
    sheets = []
    for j in jobs:
        log(f"\n[{j['id']}] \"{j['query']}\" ({j.get('kind', 'object')})")
        s = search_one(img, j["id"], j["query"], j.get("kind", "object"), a.n, sources, allow_sa, j.get("say", ""))
        if s:
            sheets.append(s)
    log("\nMở từng tờ xem bằng Read, chọn số ảnh hợp nhất rồi: images.py pick <img> <id> <số>")


def _apply_kv(lab: dict, kv: list[str]) -> None:
    for item in kv:
        if "=" not in item:
            sys.exit(f"'{item}': cần dạng khóa=giá trị")
        k, v = item.split("=", 1)
        k = {"mo_ta": "desc", "mota": "desc", "loai": "kind", "nhan": "tags"}.get(k, k)
        if k == "tags":
            lab[k] = [t.strip() for t in v.split(",") if t.strip()]
        elif k == "kind":
            v = PREFIX.get(slug(v).replace("-", ""), v)
            if v not in KINDS:
                sys.exit(f"kind phải là một trong {KINDS}")
            lab[k] = v
        elif v.lower() in ("", "none", "null", "khong"):
            lab[k] = None
        else:
            lab[k] = v


def cmd_pick(a):
    img = Path(a.img)
    cand_dir = img / "_ung-vien" / a.id
    meta = json.loads((cand_dir / "ung-vien.json").read_text("utf-8"))
    c = next((x for x in meta["candidates"] if x["n"] == a.n), None)
    if not c:
        sys.exit(f"không có ứng viên số {a.n} cho {a.id}")
    src = cand_dir / c["file"]
    dst = img / f"{a.id}{src.suffix}"
    for old in img.glob(f"{a.id}.*"):
        if old.suffix.lower() in IMG_EXT:
            old.unlink()
    shutil.copy2(src, dst)
    labels = load_labels(img)
    kind = a.kind or meta.get("kind") or "object"
    lab = {"file": dst.name, "kind": kind, "desc": a.desc or c.get("title", ""), "tags": [], "size": [c["w"], c["h"]],
           "plain_bg": c["facts"]["plain_bg"], "transparent": c["facts"]["transparent"], "labeled_by": "claude",
           **cut_for(kind, c["facts"]),
           "source": {k: c.get(k) for k in ("site", "title", "page", "author", "license", "license_url", "attribution_required")}}
    if kind in ("person", "object") and not c["facts"]["plain_bg"]:
        lab["note"] = "nền rối: cắt bằng GrabCut, nhìn lại kết quả; xấu thì dùng làm 'photo' (khung chữ nhật) thay vì 'cutout'"
    if a.cut:
        lab["cut"] = None if a.cut == "none" else a.cut
    if a.keep:
        lab["keep"] = a.keep
    _apply_kv(lab, a.set or [])
    labels[a.id] = lab
    save_labels(img, labels)
    log(f"Đã chọn {a.id} = ứng viên {a.n} → {dst}  ({c['license']}, {c['site']})")
    log(json.dumps(lab, ensure_ascii=False, indent=2))


def cmd_scan(a):
    img = Path(a.img)
    labels = load_labels(img)
    by_file = {v["file"]: k for k, v in labels.items()}
    files = sorted(p for p in img.iterdir() if p.is_file() and p.suffix.lower() in IMG_EXT and not p.name.startswith("_"))
    if not files:
        sys.exit(f"không có ảnh nào trong {img}")
    tiles, new = [], 0
    for p in files:
        try:
            with Image.open(p) as im:
                im.load()
                facts, (w, h) = inspect(im), im.size
        except Exception as e:  # noqa: BLE001
            log(f"  bỏ qua {p.name}: không mở được ({e})")
            continue
        key = by_file.get(p.name)
        if not key:
            lab, key = guess_label(p.name, w, h, facts)
            while key in labels:
                key += "-2"
            lab["source"] = {"site": "nguoi-dung", "license": "của người dùng"}
            labels[key] = lab
            by_file[p.name] = key
            new += 1
        lab = labels[key]
        flags = "PNG trong" if facts["transparent"] else "nền trơn" if facts["plain_bg"] else "nền rối"
        tiles.append((key, p, [f"{p.name}", f"{lab['kind']} · cut={lab.get('cut')}{'/' + lab['keep'] if lab.get('keep') else ''} · {flags}",
                               f"[{lab['labeled_by']}] {lab.get('desc') or '(chưa mô tả)'}"]))
    save_labels(img, labels)
    sheet = contact_sheet(tiles, img / "_sheet.jpg", f"{img} — {len(tiles)} ảnh (số trên ô = id trong nhan.json)")
    log(f"{len(tiles)} ảnh, {new} ảnh mới được đoán nhãn. Tờ xem: {sheet}")
    todo = [k for k, v in labels.items() if v.get("labeled_by") == "auto" or not v.get("desc")]
    if todo:
        log(f"Cần xem và dán nhãn (images.py label …): {', '.join(todo)}")


def cmd_label(a):
    img = Path(a.img)
    labels = load_labels(img)
    key = a.id if a.id in labels else next((k for k, v in labels.items() if v["file"] == a.id), None)
    if not key:
        sys.exit(f"không thấy '{a.id}' trong {img / 'nhan.json'} (chạy scan trước)")
    lab = labels[key]
    _apply_kv(lab, a.kv)
    if any(x.startswith(("kind=", "loai=")) for x in a.kv) and not any(x.startswith("cut=") for x in a.kv):
        with Image.open(img / lab["file"]) as im:
            lab.update(cut_for(lab["kind"], inspect(im)))
    new_id = lab.pop("id", None)
    lab["labeled_by"] = a.by
    if new_id and new_id != key:
        labels[new_id] = labels.pop(key)
        key = new_id
    save_labels(img, labels)
    log(f"{key}: " + json.dumps(labels[key], ensure_ascii=False))


def cmd_assets(a):
    sb_path = Path(a.storyboard)
    sb = json.loads(sb_path.read_text("utf-8"))
    img = sb_path.parent / "img"
    labels = load_labels(img)
    assets = sb.setdefault("assets", {})
    added = []
    for k, lab in labels.items():
        if k in assets and not a.force:
            continue
        spec: dict = {"src": f"img/{lab['file']}"}
        if lab.get("cut"):
            spec["cut"] = lab["cut"]
            if lab.get("keep"):
                spec["keep"] = lab["keep"]
            if not lab.get("plain_bg") and not lab.get("transparent"):
                spec["bg"] = "grabcut"
        assets[k] = spec if len(spec) > 1 else spec["src"]
        added.append(k)
    sb_path.write_text(json.dumps(sb, ensure_ascii=False, indent=2), "utf-8")
    lines = ["# Nguồn ảnh", "", "Dán phần \"Ghi công\" vào mô tả video. Ảnh CC BY bắt buộc ghi tác giả và giấy phép.", "", "## Ghi công", ""]
    credit = []
    for k, lab in labels.items():
        s = lab.get("source") or {}
        if s.get("site") in (None, "nguoi-dung", "tao-anh"):
            continue
        who = s.get("author") or "không rõ tác giả"
        credit.append(f"- \"{s.get('title') or k}\" – {who} – {s.get('license')} – {s.get('page')}")
    lines += credit or ["(không có ảnh nào cần ghi công)"]
    lines += ["", "## Toàn bộ ảnh", "", "| id | loại | mô tả | nguồn | giấy phép | nhãn bởi |", "|---|---|---|---|---|---|"]
    for k, lab in labels.items():
        s = lab.get("source") or {}
        lines.append(f"| {k} | {lab.get('kind')} | {lab.get('desc') or ''} | {s.get('site', '')} | {s.get('license', '')} | {lab.get('labeled_by')} |")
    (img / "NGUON-ANH.md").write_text("\n".join(lines) + "\n", "utf-8")
    log(f"Thêm vào assets: {', '.join(added) or '(không có gì mới)'}  ·  ghi nguồn: {img / 'NGUON-ANH.md'}")
    used = set()

    def walk(items):
        for it in items or []:
            if it.get("type") in ("cutout", "photo"):
                used.add(it.get("src"))
            walk(it.get("items"))
    for sc in sb.get("scenes", []):
        if isinstance(sc.get("bg"), dict):
            used.add(sc["bg"].get("photo"))
        walk(sc.get("items"))
    unused = [k for k in labels if k not in used]
    if unused:
        log(f"Ảnh có trong assets nhưng chưa cảnh nào dùng: {', '.join(unused)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("needs", help="ảnh storyboard còn thiếu → img/can-tim.json")
    p.add_argument("storyboard")
    p = sub.add_parser("search", help="tìm ảnh trên mạng, tải ứng viên, làm tờ xem")
    p.add_argument("img")
    p.add_argument("--id")
    p.add_argument("--q", help="từ khóa (tiếng Anh cho nhiều kết quả hơn)")
    p.add_argument("--kind", default="object", choices=KINDS)
    p.add_argument("--n", type=int, default=8, help="số ứng viên mỗi mục")
    p.add_argument("--source", default="openverse,commons,pexels,pixabay")
    p.add_argument("--only", help="chỉ tìm các id này (phẩy)")
    p.add_argument("--redo", action="store_true", help="tìm lại cả mục đã có ảnh")
    p.add_argument("--allow-sa", action="store_true", help="nhận cả CC BY-SA")
    p = sub.add_parser("pick", help="chọn một ứng viên làm ảnh chính thức + dán nhãn")
    p.add_argument("img")
    p.add_argument("id")
    p.add_argument("n", type=int)
    p.add_argument("--kind", choices=KINDS)
    p.add_argument("--cut", choices=["bw", "spot", "color", "keep", "none"])
    p.add_argument("--keep", choices=["red", "green", "yellow", "blue"])
    p.add_argument("--desc")
    p.add_argument("--set", nargs="*", help="khóa=giá trị thêm (tags=a,b …)")
    p = sub.add_parser("scan", help="đoán nhãn cho ảnh người dùng đưa + tờ xem")
    p.add_argument("img")
    p = sub.add_parser("label", help="sửa nhãn: desc=… kind=… cut=… keep=… tags=a,b id=ten-moi")
    p.add_argument("img")
    p.add_argument("id", help="id hoặc tên file")
    p.add_argument("kv", nargs="+")
    p.add_argument("--by", default="claude", choices=["claude", "user"])
    p = sub.add_parser("assets", help="nhãn → assets của storyboard + img/NGUON-ANH.md")
    p.add_argument("storyboard")
    p.add_argument("--force", action="store_true", help="ghi đè assets đã khai báo")
    a = ap.parse_args()
    {"needs": cmd_needs, "search": cmd_search, "pick": cmd_pick, "scan": cmd_scan, "label": cmd_label, "assets": cmd_assets}[a.cmd](a)


if __name__ == "__main__":
    main()
