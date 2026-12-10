"""Graphics provider "html": remake every shot as a coded HTML/SVG scene, then html → image.

1. read     the shot's reading from the analysis step (AI scene description, layout, time of day)
            plus the palette and light measured locally on the keyframe (shots.read_look)
2. code     the LLM (DeepSeek by default) writes a NEW background as SVG; parts that would move
            (trees, smoke, lamps, water, clouds…) are wrapped in <g class="mv-…"> from
            app/hv/motion.css. Characters are not drawn by the LLM: they come from the
            parametric library (app/hv/chars.js), placed by the scene direction (auto or AI)
3. capture  headless Chrome/Edge renders each scene with the HTML-video player and screenshots a
            still → styled/shot_XXXX.jpg for the Studio. Exporting with the HTML engine plays
            the motion: backgrounds move, characters blink and talk, the camera moves.

Without an API key the scenes are built from the set templates (no AI coding) and still captured.
"""
from __future__ import annotations

import base64
import re
import threading
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from ..core import Cancelled, TaskCtx
from . import hv_plan as hp
from .shots import look_text, thumb

HV_DIR = Path(__file__).resolve().parent.parent / "hv"

# id → (name shown in the Studio, style instruction for the SVG coder)
HTML_STYLES = {
    "flat": ("Phẳng hiện đại", "modern flat vector explainer style: clean geometric shapes, soft two-tone shading, gentle gradients in the sky"),
    "storybook": ("Truyện tranh ấm", "warm storybook vector illustration: rounded shapes, cosy lantern light, rich warm palette, soft vignette"),
    "inkwash": ("Thủy mặc", "Vietnamese ink-wash inspired vector art: muted earth tones, layered misty mountains and trees, rice-paper beige sky"),
    "eerie": ("U tối rùng rợn", "eerie folk-horror vector art: desaturated teal and grey shadows, sickly moonlight, long dark silhouettes"),
    "papercut": ("Giấy cắt lớp", "layered paper-cut look: flat paper layers with soft drop shadows between depth planes, limited palette"),
    "lacquer": ("Sơn mài", "Vietnamese lacquer painting look in vector: deep red, black and gold accents, glossy highlights"),
}

MOTION = {
    "mv-sway": "trees, bamboo, curtains, hanging lanterns, banners",
    "mv-sway-fast": "grass, leaves, small flames, reeds",
    "mv-flicker": "candle, oil lamp or fire light (wrap the glow shape)",
    "mv-glow": "moon, glowing windows, lanterns, magical light",
    "mv-twinkle": "stars or fireflies (many small circles, each its own <g class=\"mv-twinkle\">)",
    "mv-drift": "clouds, fog bands, mist (mv-drift-rev for a second layer)",
    "mv-rise": "smoke, incense smoke, steam (several wisps)",
    "mv-fall": "rain streaks, falling leaves, petals",
    "mv-shimmer": "water reflections, ripples",
    "mv-bob": "boats, things floating on water",
    "mv-float": "floating objects, spirits' light orbs",
    "mv-spin": "fans, windmills, wheels",
    "mv-blink": "a light that switches off briefly",
}

ALLOWED = {"svg", "g", "defs", "linearGradient", "radialGradient", "stop", "rect", "circle", "ellipse", "path",
           "polygon", "polyline", "line", "clipPath", "mask", "filter", "feGaussianBlur", "feOffset", "feBlend",
           "feColorMatrix", "feMerge", "feMergeNode", "feFlood", "feComposite", "feDropShadow", "pattern"}
SVG_NS = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", XLINK)
_URL = re.compile(r"url\(\s*['\"]?([^)'\"]*)['\"]?\s*\)", re.I)
_BAD_VALUE = re.compile(r"javascript:|expression\s*\(|@import|<", re.I)


# ================================================================ SVG sanitising
def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def sanitize_svg(text: str, prefix: str) -> tuple[str, int]:
    """Keep only drawing elements, drop scripts/text/images/external references and event
    attributes, scope every id with `prefix` (several scenes share the page during a
    cross-fade, and duplicate gradient ids would paint one scene with another's colours).
    Returns (svg, number of motion groups)."""
    m = re.search(r"<svg\b.*?</svg\s*>", text or "", flags=re.S | re.I)
    if not m:
        raise ValueError("không có thẻ <svg> hoàn chỉnh trong câu trả lời")
    raw = re.sub(r"<!DOCTYPE[^>]*>|<\?xml[^>]*\?>|<!--.*?-->", "", m.group(0), flags=re.S)
    if 'xmlns="' not in raw[:300]:
        raw = raw.replace("<svg", f'<svg xmlns="{SVG_NS}"', 1)
    if "xlink:" in raw and "xmlns:xlink" not in raw[:400]:
        raw = raw.replace("<svg", f'<svg xmlns:xlink="{XLINK}"', 1)
    root = ET.fromstring(raw)
    if _local(root.tag) != "svg":
        raise ValueError("phần tử gốc không phải <svg>")

    ids: dict[str, str] = {}
    for el in root.iter():
        if el.get("id"):
            ids[el.get("id")] = f"{prefix}-{re.sub(r'[^A-Za-z0-9_-]', '_', el.get('id'))}"

    def fix_refs(v: str) -> str | None:
        if _BAD_VALUE.search(v):
            return None
        for u in _URL.findall(v):
            if not u.startswith("#"):
                return None
        return _URL.sub(lambda mm: f"url(#{ids.get(mm.group(1)[1:], mm.group(1)[1:])})", v)

    def clean(el):
        for child in list(el):
            if _local(child.tag) not in ALLOWED:
                el.remove(child)
                continue
            clean(child)
        for k in list(el.attrib):
            name = _local(k)
            v = el.attrib[k]
            if name.lower().startswith("on") or name in ("class",) and not re.fullmatch(r"[\w\s-]*", v):
                del el.attrib[k]
                continue
            if name == "href":
                if not v.startswith("#"):
                    del el.attrib[k]
                else:
                    el.attrib[k] = "#" + ids.get(v[1:], v[1:])
                continue
            if name == "id":
                el.attrib[k] = ids.get(v, v)
                continue
            fixed = fix_refs(v)
            if fixed is None:
                del el.attrib[k]
            else:
                el.attrib[k] = fixed

    clean(root)
    if "viewBox" not in root.attrib:
        root.set("viewBox", "0 0 1920 1080")
    root.set("width", "1920")
    root.set("height", "1080")
    root.set("preserveAspectRatio", "xMidYMid slice")
    motion = 0
    for el in root.iter():
        cls = el.get("class")
        if cls:
            keep = [c for c in cls.split() if c in MOTION or c == "mv-drift-rev"]
            if keep:
                el.set("class", " ".join(keep))
                motion += 1
            else:
                del el.attrib["class"]
    shapes = sum(1 for el in root.iter() if _local(el.tag) in ("rect", "circle", "ellipse", "path", "polygon", "polyline", "line"))
    if shapes < 6:
        raise ValueError(f"SVG quá sơ sài ({shapes} hình)")
    out = ET.tostring(root, encoding="unicode")
    if len(out) > 300_000:
        raise ValueError("SVG quá lớn")
    return out, motion


# ================================================================ AI coding
SYSTEM = ("You are a background artist for a 2D animated storytelling YouTube channel. You draw by writing SVG "
          "code by hand: clean vector shapes, layered depth (far, middle and near planes), gradients for sky and "
          "light, simple shading with semi-transparent shapes, a clear focal area. Your backgrounds look finished "
          "and rich (40–120 shapes that fill the whole 1920×1080 frame), never like icons or clip-art.")


def _shot_brief(rep: dict, group: list[dict], story: dict, proj: dict) -> dict:
    meta = rep.get("ai_meta") or {}
    loc_name = (meta.get("location") or "").strip()
    loc_look = ""
    for loc in story.get("locations") or []:
        n = (loc.get("name") or "").lower()
        if n and (n in loc_name.lower() or loc_name.lower() in n):
            loc_look = loc.get("look_en") or ""
            break
    segs = proj.get("segments") or []
    a, b = min(s["start"] for s in group), max(s["end"] for s in group)
    narr = " ".join(hp.vtext(g) for g in segs if g["end"] > a + 0.15 and g["start"] < b - 0.15)
    return {"scene": rep.get("ai_prompt") or "", "place": loc_name, "place_look": loc_look,
            "time": meta.get("time") or (rep.get("look") or {}).get("light") or "",
            "layout": meta.get("layout") or "", "mood": meta.get("mood") or "",
            "look": look_text(rep.get("look")), "narration": narr[:400]}


def code_background(llm, brief: dict, style_text: str, prefix: str, image: Path | None = None,
                    fresh: bool = False) -> tuple[str, int]:
    from .llm import image_part
    moves = "\n".join(f"   - {k}: {v}" for k, v in MOTION.items())
    if fresh:  # nothing from the source video: the picture is invented from the story
        head = f"""Paint the SETTING for this moment of the story as an ORIGINAL illustration. There is no reference picture:
invent the composition, viewpoint, shapes and palette yourself, guided only by the story.

SCENE: {brief['scene'] or '(not described — infer from the narration)'}
PLACE: {brief['place'] or '?'}{(' — ' + brief['place_look']) if brief['place_look'] else ''}
TIME OF DAY: {brief['time'] or 'infer'}   MOOD: {brief['mood'] or 'infer'}
LAYOUT IDEA: {brief['layout'] or 'your choice'}
STYLE: {style_text}
NARRATION (context only): {brief['narration'] or '(none)'}
"""
    else:
        head = f"""Redraw the SETTING of this shot as a NEW illustration: the same kind of place and a similar composition,
but your own design, shapes and details. It must not look like a copy of the original frame.

SCENE (what the original shot shows): {brief['scene'] or '(not described — infer from the narration)'}
PLACE: {brief['place'] or '?'}{(' — ' + brief['place_look']) if brief['place_look'] else ''}
TIME OF DAY: {brief['time'] or 'infer'}   MOOD: {brief['mood'] or 'infer'}
ORIGINAL LIGHT AND COLOURS: {brief['look'] or 'unknown'} (use a related but clearly different palette)
LAYOUT: {brief['layout'] or 'infer'}
STYLE: {style_text}
NARRATION (Vietnamese, context only): {brief['narration'] or '(none)'}
"""
    user = head + f"""
Rules:
1. Background only: NO people, NO human figures or silhouettes, NO text, letters, numbers or logos. Characters are
   composited on top later and stand on the floor line y≈990, so keep the zone x 320–1600, y 560–1080 free of tall
   objects (put furniture and props at the sides or in the back; the floor itself must be drawn).
2. Motion: wrap 2–6 elements that would naturally move in <g class="CLASS">, using ONLY these classes:
{moves}
   Do not animate the whole picture. Do not write CSS or a <style> element.
3. Allowed elements only: svg g defs linearGradient radialGradient stop rect circle ellipse path polygon polyline line
   clipPath mask filter feGaussianBlur. No <script>, <style>, <text>, <image>, <use>, <foreignObject>, no external
   links, no event attributes.
4. <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080">. Keep the code under 14 KB.
Reply with the SVG code only."""
    content: list | str = user
    if image is not None and not fresh:
        content = [{"type": "text", "text": user + "\n\nThe ORIGINAL frame (for composition only, do not copy it):"},
                   image_part(image, 512)]
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": content}]
    last = None
    for attempt in range(2):
        msg = llm.chat(msgs, effort="low", temperature=0.7, max_tokens=12000)
        txt = msg.get("content") or ""
        try:
            return sanitize_svg(txt, prefix)
        except (ValueError, ET.ParseError) as e:
            last = e
            msgs = msgs + [{"role": "assistant", "content": txt[:2000] + ("…" if len(txt) > 2000 else "")},
                           {"role": "user", "content": f"That SVG could not be used ({e}). Reply again with ONE complete, "
                                                       f"well-formed SVG under 12 KB, following all the rules."}]
    raise ValueError(f"AI không code được SVG hợp lệ: {last}")


# ================================================================ direction
def ensure_direction(job, ctx: TaskCtx, llm, vision: bool, story: dict | None = None, fresh: bool = False) -> dict:
    """Cast + per-shot direction (who stands where, expression, camera, effects).
    Keeps an existing direction (it may have been edited by hand in /hv/).
    story: the bible to design from (default: the project's); fresh: no source picture, design from the story alone."""
    proj = job.load()
    hv = proj.get("hv") or {}
    if hv.get("shots") and hv.get("sets"):
        return hv
    if story is not None:
        proj = {**proj, "ai": {**(proj.get("ai") or {}), "story": story}}
    story = (proj.get("ai") or {}).get("story")
    if llm is not None and story:
        ctx.progress(0.03, "AI thiết kế nhân vật và bối cảnh…")
        cast, sets = hp.ai_design(llm, proj, ctx, fresh=fresh)
        dirs = hp.ai_direct(llm, proj, job.dir, cast, sets, vision, ctx, progress=(0.05, 0.25))
        src = "ai"
    else:
        cast, sets = hp.auto_design(proj)
        dirs = hp.auto_direct(proj, cast, sets)
        src = "auto"
    hv = {"cast": cast, "sets": sets, "shots": dirs, "source": src, "updated": time.time()}
    job.mutate(lambda p: p.update(hv=hv))
    ctx.log(f"Dàn cảnh ({src}): {len(cast)} nhân vật, {len(sets)} bối cảnh")
    return hv


# ================================================================ html → image
def capture_stills(job_dir: Path, plan: dict, items: list[tuple[float, Path]], ctx: TaskCtx | None = None,
                   W: int = 1920, H: int = 1080, workers: int = 3, progress=(0.0, 1.0)) -> int:
    """Render the scenes of `plan` in headless Chrome/Edge and save a JPEG at each (time, path)."""
    from playwright.sync_api import sync_playwright

    from .hv_render import launch
    if not items:
        return 0
    workers = max(1, min(workers, (len(items) + 7) // 8))
    chunks = [items[k::workers] for k in range(workers)]
    done = [0]
    errors: list[str] = []
    lock = threading.Lock()
    stop = threading.Event()

    def work(chunk):
        with sync_playwright() as p:
            browser = launch(p)
            try:
                page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
                page.on("pageerror", lambda e: errors.append(f"JS: {e}"))
                page.goto((HV_DIR / "render.html").as_uri())
                page.evaluate("([p,w,h]) => window.__load(p,w,h)", [plan, W, H])
                cdp = page.context.new_cdp_session(page)
                for t, out in chunk:
                    if stop.is_set() or (ctx and ctx.cancel_flag):
                        raise Cancelled()
                    page.evaluate("t => HV.seek(t)", t)
                    shot = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 93})
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_bytes(base64.b64decode(shot["data"]))
                    with lock:
                        done[0] += 1
                        n = done[0]
                    if ctx:
                        a, z = progress
                        ctx.progress(a + (z - a) * n / len(items), f"Chụp cảnh HTML → ảnh {n}/{len(items)}")
            finally:
                browser.close()

    with ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(work, c) for c in chunks if c]
        for f in as_completed(futs):
            try:
                f.result()
            except Cancelled:
                stop.set()
                raise
            except Exception as e:  # noqa: BLE001
                stop.set()
                raise RuntimeError(f"Chụp ảnh từ HTML lỗi: {type(e).__name__}: {e}") from e
    js = [e for e in errors if e.startswith("JS:")]
    if js and ctx:
        ctx.log(f"Cảnh báo trình duyệt: {js[0][:200]}")
    return done[0]


TEXT_PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:transparent;overflow:hidden}
#t{position:absolute;left:0;top:0;display:inline-block;text-align:center;font-weight:700;line-height:1.25;padding:8px 12px;
font-family:"Leelawadee UI","Tahoma","Noto Sans Thai","Segoe UI",Arial,sans-serif;white-space:normal;line-break:auto}
</style></head><body><div id="t"></div></body></html>"""


def text_pngs(items: list[tuple], W: int, H: int, out_dir: Path) -> list[Path]:
    """Draw caption text with Chrome (html → image) for scripts Pillow cannot shape without
    libraqm (Thai vowel and tone marks). items: (text, (r, g, b, alpha), font px, "bottom"|"top-right").
    Returns one transparent PNG per item, named <index>_<x>_<y>.png with its position in the frame."""
    from playwright.sync_api import sync_playwright

    from .hv_render import launch
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in out_dir.glob("*.png"):
        f.unlink()
    paths: list[Path] = []
    cache: dict[tuple, Path] = {}
    with sync_playwright() as p:
        browser = launch(p)
        try:
            page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            page.set_content(TEXT_PAGE)
            for i, (text, color, size, pos) in enumerate(items):
                key = (text, tuple(color), size, pos)
                if key in cache:  # identical caption (repeated line): reuse the file
                    paths.append(cache[key])
                    continue
                k = max(2, size // 12)
                shadow = ",".join(f"{dx}px {dy}px 0 #000" for dx in (-k, 0, k) for dy in (-k, 0, k) if dx or dy)
                shadow += f",0 {k + 1}px {k * 3}px rgba(0,0,0,.6)"
                r, g, b, a = color
                box = page.evaluate(
                    """([t, c, fs, sh, mw]) => { const e = document.getElementById('t'); e.textContent = t;
                       e.style.color = c; e.style.fontSize = fs + 'px'; e.style.textShadow = sh; e.style.maxWidth = mw + 'px';
                       const r = e.getBoundingClientRect(); return [Math.ceil(r.width), Math.ceil(r.height)]; }""",
                    [text, f"rgba({r},{g},{b},{a})", size, shadow, int(W * (0.86 if pos == "bottom" else 0.6))])
                w, h = max(1, box[0]), max(1, box[1])
                if pos == "bottom":
                    x, y = (W - w) // 2, max(0, int(H * 0.93) - h)
                else:
                    x, y = max(0, W - w - int(W * 0.02)), int(H * 0.025)
                png = page.screenshot(clip={"x": 0, "y": 0, "width": w, "height": h}, omit_background=True, type="png")
                f = out_dir / f"{i:05d}_{x}_{y}.png"
                f.write_bytes(png)
                cache[key] = f
                paths.append(f)
        finally:
            browser.close()
    return paths


# ================================================================ provider entry
def remake(job, ctx: TaskCtx, opts: dict, targets: list[dict], settings: dict, llm=None) -> list[tuple]:
    """Remake `targets` (shot dicts) as HTML scenes. Returns the per-shot updates for the caller."""
    from .storyboard import plain_story
    proj = job.load()
    fresh = bool(opts.get("fresh"))  # invent everything from the story: no source frame, colours or looks
    story = (proj.get("ai") or {}).get("story") or {}
    if fresh:
        story = plain_story(story)
    use_ai = llm is not None and bool(opts.get("html_ai", True))
    vision = bool(opts.get("vision", settings.get("llm_vision", True))) and not fresh
    style_key = opts.get("style") if opts.get("style") in HTML_STYLES else "flat"
    style_text = (opts.get("custom_style") or "").strip() or HTML_STYLES[style_key][1]
    if (opts.get("extra_prompt") or "").strip():
        style_text += ". Extra wishes: " + opts["extra_prompt"].strip()
    per = opts.get("html_per") if opts.get("html_per") in ("group", "location") else "group"
    actors_on = bool(opts.get("html_actors", True))

    hv = ensure_direction(job, ctx, llm if use_ai else None, vision, story if fresh else None, fresh)
    cast, sets, dirs = hv["cast"], hv["sets"], hv["shots"]
    (job.dir / "hv" / "sets").mkdir(parents=True, exist_ok=True)

    # --- code backgrounds -------------------------------------------------------------
    coded: dict[str, str] = {}  # set id → svg rel path (new or reused)
    jobs: dict[str, tuple[dict, list[dict]]] = {}
    for s in targets:
        d = dirs.get(str(s["id"])) or {}
        if per == "location":
            sid = d.get("set") if d.get("set") in sets else next(iter(sets))
        else:
            sid = f"g{s.get('group', s['id'])}" if opts.get("dedupe", True) else f"s{s['id']}"
        rep, grp = jobs.get(sid, (s, []))
        grp.append(s)
        if len(s.get("ai_prompt") or "") > len(rep.get("ai_prompt") or ""):
            rep = s
        jobs[sid] = (rep, grp)

    if use_ai:
        if not fresh and not any(s.get("ai_prompt") for s in targets):
            ctx.log("Mẹo: chạy “AI phân tích → Mô tả từng cảnh” trước để AI đọc ảnh, cảnh HTML sẽ sát hình gốc hơn")
        n = len(jobs)
        ctx.log(f"AI code {n} bối cảnh SVG có chuyển động ({'mỗi nhóm cảnh giống nhau một hình' if per == 'group' else 'mỗi địa điểm một hình'}"
                f"{', thiết kế mới chỉ từ lời kể, không xem hình gốc' if fresh else ''}) · {llm.model}")
        done, fails = 0, 0
        a, z = 0.25, 0.85

        def one(sid):
            rep, grp = jobs[sid]
            brief = _shot_brief(rep, grp, story, proj)
            if fresh:
                brief["look"] = ""
            if per == "location":
                sdef = sets.get(sid) or {}
                brief["place"] = sdef.get("name") or brief["place"]
                brief["place_look"] = sdef.get("look_en") or brief["place_look"]
            img = job.p(rep["clean"]) if vision and llm.vision and rep.get("clean") else None
            svg, motion = code_background(llm, brief, style_text, prefix=sid, image=img, fresh=fresh)
            rel = f"hv/sets/{sid}.svg"
            job.p(rel).write_text(svg, encoding="utf-8")
            return sid, rel, motion

        with ThreadPoolExecutor(4) as ex:
            futs = {ex.submit(one, sid): sid for sid in jobs}
            for f in as_completed(futs):
                ctx.check()
                sid = futs[f]
                try:
                    _sid, rel, motion = f.result()
                    coded[sid] = rel
                    if motion == 0:
                        ctx.log(f"Bối cảnh {sid}: không có phần chuyển động")
                except Exception as e:  # noqa: BLE001
                    fails += 1
                    ctx.log(f"Bối cảnh {sid}: AI code SVG lỗi ({e}) → dùng mẫu có sẵn")
                    if fails >= 5 and not coded:
                        for x in futs:
                            x.cancel()
                        raise RuntimeError(f"AI không code được bối cảnh nào: {e}")
                done += 1
                ctx.progress(a + (z - a) * done / n, f"AI code bối cảnh {done}/{n}")
    else:
        ctx.log("Không dùng AI code bối cảnh → dựng từ bối cảnh mẫu có sẵn")

    # --- update the direction ------------------------------------------------------------
    def upd(p):
        h = p.setdefault("hv", hv)
        for sid, rel in coded.items():
            if per == "location" and sid in h["sets"]:
                h["sets"][sid].update(svg=rel, use_svg=True)
            else:
                rep, grp = jobs[sid]
                meta = rep.get("ai_meta") or {}
                h["sets"][sid] = {"name": meta.get("location") or f"Cảnh {rep['id']}", "template": "plain", "params": {},
                                  "svg": rel, "use_svg": True, "html": True, "keys": []}
        for sid, (rep, grp) in jobs.items():
            for s in grp:
                d = h["shots"].setdefault(str(s["id"]), {"set": sid, "actors": [], "camera": {"preset": "push_in"}, "fx": []})
                if sid in coded:
                    d["set"] = sid
                    d["fx"] = [f for f in d.get("fx") or [] if f not in ("night", "dark", "smoke")]  # the SVG has its own light and smoke
                elif d.get("set") == "image" or d.get("set") not in h["sets"]:
                    d["set"] = next((k for k in h["sets"] if not h["sets"][k].get("html")), d.get("set"))
                if not actors_on:
                    d["actors"] = []
        h["updated"] = time.time()

    job.mutate(upd)

    # --- html → image --------------------------------------------------------------------
    proj = job.load()
    file_url = lambda rel: (job.dir / rel).resolve().as_uri()  # noqa: E731
    plan = hp.still_plan(job.dir, proj, [s["id"] for s in targets], file_url)
    items = [(sc["start"] + sc["still_at"], job.p("styled", f"shot_{sc['shot']:04d}.jpg")) for sc in plan["scenes"]]
    ctx.log(f"Chụp {len(items)} cảnh HTML thành ảnh (Chrome/Edge chạy ngầm)")
    capture_stills(job.dir, plan, items, ctx, progress=(0.86, 0.99))
    v = int(time.time() * 1000) % 10**9
    out = []
    for s in targets:
        name = f"shot_{s['id']:04d}.jpg"
        if not job.p("styled", name).exists():
            continue
        thumb(job.p("styled", name), job.p("thumbs", "st_" + name))
        d = (proj["hv"]["shots"] or {}).get(str(s["id"])) or {}
        who = ", ".join((proj["hv"]["cast"].get(a["cast"]) or {}).get("name", a["cast"]) for a in d.get("actors") or [])
        sdef = proj["hv"]["sets"].get(d.get("set")) or {}
        desc = f"HTML · bối cảnh {sdef.get('name', d.get('set'))}" + (" (AI code, có chuyển động)" if sdef.get("use_svg") else " (mẫu)") + \
               (f" · nhân vật: {who}" if who else "") + f" · máy quay {(d.get('camera') or {}).get('preset', '')}"
        out.append((s["id"], f"styled/{name}", f"thumbs/st_{name}", v, desc))
    return out
