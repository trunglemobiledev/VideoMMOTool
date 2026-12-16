"""Paper-collage videos ("Cắt dán giấy") in the Studio: /api/collage/...

The engine is the project skill `.claude/skills/video-cat-dan-giay` (the HTML stage and
scripts/collage.py). This module only wraps it: a project is a normal workspace folder
(`project.json` with kind "collage") plus the skill's `storyboard.json`.

Light work (timing plan, sound mix, narration) runs in-process through the skill's module;
Chrome work (layout check, final render) runs the skill's CLI as a subprocess so it can be
cancelled and cannot take the server down."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from fastapi import APIRouter, Body, FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles

from . import core
from .core import Cancelled, Job, TaskCtx, jdump, jload, load_settings

SKILL = core.ROOT / ".claude" / "skills" / "video-cat-dan-giay"
ENGINE = SKILL / "assets" / "engine"
SCRIPT = SKILL / "scripts" / "collage.py"
EXAMPLE = SKILL / "assets" / "example" / "storyboard.json"
MAX_CHARS = 6000
MAX_ATTACH = 60 * 1024 * 1024  # per uploaded file
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
VID_EXT = {".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v"}

router = APIRouter(prefix="/api/collage", tags=["collage"])
_deps: dict = {}
_engine = None


def attach(app: FastAPI, *, job, start, llm) -> None:
    _deps.update(job=job, start=start, llm=llm)
    app.include_router(router)
    if ENGINE.is_dir():
        app.mount("/collage-engine", StaticFiles(directory=str(ENGINE)), name="collage-engine")


def engine():
    """The skill's collage.py, imported once."""
    global _engine
    if _engine is None:
        if not SCRIPT.exists():
            raise HTTPException(500, "Thiếu skill video-cat-dan-giay (.claude/skills/video-cat-dan-giay) nên chưa dựng được video cắt dán")
        spec = importlib.util.spec_from_file_location("vmmo_collage", SCRIPT)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _engine = mod
    return _engine


# ================================================================ storyboard without AI
_NUM = re.compile(r"\d{1,2}\s?giờ(?:\s?\d{1,2}(?:\s?phút)?)?|[+\-]?\d[\d.,:]*(?:\s?(?:tỷ|tỉ|triệu|nghìn|ngàn|trăm|đồng|giờ|phút|giây|ngày|tháng|năm|tuổi|người|lần|tờ|đ|%)(?![\wÀ-ỹ]))*", re.I)
_TRIM = " \t\"'“”‘’.,;:!?…-–—()"
_EMOJI = [(r"nhà|trọ|phòng", "🏠"), (r"xe máy|chiếc xe", "🛵"), (r"ô tô|xe hơi", "🚗"), (r"quà|hộp", "📦"), (r"cà phê|quán", "☕"),
          (r"nhẫn|cưới", "💍"), (r"thư|email", "✉️"), (r"chìa khóa", "🔑"), (r"bệnh viện|mổ|thuốc", "🏥")]
# characters that fit on one line beside the picture (landscape) or across the frame (portrait)
_CAP = {False: {"xxl": 7, "xl": 11, "l": 16, "m": 24}, True: {"xxl": 6, "xl": 10, "l": 16, "m": 24}}
_ORDER = ["xxl", "xl", "l", "m"]


def split_sentences(text: str) -> list[str]:
    parts = [p.strip() for p in re.split(r"(?<=[.!?…])[\"”’]?\s+|\n+", text) if p and p.strip(_TRIM)]
    out: list[str] = []
    for p in parts:
        if out and len(p.split()) < 5 and len(out[-1].split()) < 14:
            out[-1] += " " + p
        else:
            out.append(p)
    return out


def _fit(text: str, want: str, portrait: bool) -> str:
    """Largest size from `want` downwards whose one-line capacity holds the text."""
    for s in _ORDER[_ORDER.index(want):]:
        if len(text) <= _CAP[portrait][s]:
            return s
    return "m"


def _clip_words(s: str, n: int, tail: bool = False) -> str:
    w = s.strip(_TRIM).split()
    return " ".join(w[-n:] if tail else w[:n]).strip(_TRIM)


def _figure(sentence: str, i: int) -> dict:
    low = sentence.lower()
    it: dict = {"type": "figure", "hair": "short", "glasses": True, "shirt": "plain"}
    if re.search(r"\b(mẹ|bà|cô|chị|vợ|con gái|em gái)\b", low):
        it.update(hair="bun" if re.search(r"\b(mẹ|bà)\b", low) else "long", glasses=False, shirt="pattern")
    elif re.search(r"\b(bố|ba|ông|anh|sếp|chồng|đồng nghiệp|người kia|người lạ)\b", low):
        it.update(glasses=False, shirt="dark")
    it["mood"] = ("sad" if re.search(r"buồn|khóc|mất|nợ|lo|sợ|tiếc|chần chừ|im lặng", low) else
                  "wow" if "!" in sentence or _NUM.search(sentence) else
                  "neutral" if "?" in sentence else "smile")
    return it


# ================================================================ attachments + article link
_TAG_STRIP = re.compile(r"(?is)<(script|style|noscript|svg|iframe|form|nav|header|footer)\b.*?</\1>")


def extract_article_text(raw: str) -> str:
    """HTML of an article page → readable plain text: title first, then the paragraphs."""
    import html as _html
    t = _TAG_STRIP.sub(" ", raw or "")
    m = re.search(r"(?is)<article\b.*?</article>", t) or re.search(r"(?is)<main\b.*?</main>", t)
    if m:
        t = m.group(0)
    title = re.search(r"(?is)<title[^>]*>(.*?)</title>", raw or "")
    t = re.sub(r"(?i)</(p|div|h[1-6]|li|section|article|blockquote|tr|td)>|<br\s*/?>", "\n", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = _html.unescape(t)
    t = re.sub(r"[ \t\u00a0]+", " ", t)
    lines = [ln.strip() for ln in t.splitlines() if ln.strip()]
    if title and title.group(1).strip():
        head = _html.unescape(re.sub(r"<[^>]+>", "", title.group(1))).strip()
        if head and (not lines or head not in lines[0]):
            lines.insert(0, head)
    return "\n".join(lines)


def fetch_article(url: str) -> str:
    """Article URL → its text, for using the page as the story/idea."""
    import requests
    if not re.match(r"https?://", url or ""):
        raise HTTPException(400, "Link bài viết phải bắt đầu bằng http:// hoặc https://")
    try:
        r = requests.get(url, timeout=25, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36",
            "Accept-Language": "vi,en;q=0.8"})
    except requests.RequestException as e:
        raise HTTPException(400, f"Không mở được link bài viết: {e}")
    if not r.ok:
        raise HTTPException(400, f"Link bài viết trả lỗi HTTP {r.status_code}")
    raw = r.text
    is_html = "html" in (r.headers.get("content-type") or "").lower() or bool(re.search(r"(?i)<html|<body|<p[ >]", raw[:4000]))
    text = extract_article_text(raw) if is_html else raw
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) < 40:
        raise HTTPException(400, "Không đọc được nội dung bài viết (trang chặn tải hoặc chỉ có JavaScript)")
    return text


def _unique(p: Path) -> Path:
    if not p.exists():
        return p
    for k in range(2, 1000):
        q = p.with_stem(f"{p.stem}_{k}")
        if not q.exists():
            return q
    return p


def local_storyboard(text: str, title: str = "", portrait: bool = False, voice: bool = True,
                     images: list[dict] | None = None) -> dict:
    """Narration → storyboard with no AI: one sentence per scene, labels lifted from the sentence
    (its number, how it opens, how it ends), a stand-in figure or prop on the other side.
    `images` ({name, file, cut}) become cut-out stickers placed in the scenes."""
    images = images or []
    names = [x["name"] for x in images]
    sents = split_sentences(text)
    n = len(sents)
    chapters = {}
    if n >= 6:
        chapters = {2: "Câu chuyện", max(3, round(n * 0.55)): "Bước ngoặt", n - 2: "Lựa chọn"}
    scenes = []
    for i, s in enumerate(sents):
        core_s = s.strip(_TRIM)
        words = core_s.split()
        question = s.rstrip("\"”’ ").endswith("?")
        clauses = [c.strip(_TRIM) for c in re.split(r"[,;:—–]\s+", core_s) if len(c.strip(_TRIM).split()) >= 2]
        nums = [m for m in _NUM.finditer(core_s) if len(m.group(0).strip()) > 1]
        num = nums[0] if nums else None

        def num_text(m) -> str:
            """The number with its unit; a bare number takes the word after it ("40" → "40 đêm")."""
            t = m.group(0).strip()
            nxt = re.match(r" ([^\W\d]+)", core_s[m.end():]) if not re.search(r"[^\W\d]", t) and not m.group(0).endswith(" ") else None
            return t + (" " + nxt.group(1) if nxt else "")

        def tail_of(clause: str) -> str:
            c = clause.strip(_TRIM)
            return c if len(c.split()) <= 4 else _clip_words(c, 3, tail=True)
        picks: list[tuple[str, str, str]] = []   # (text, colour, wanted size)
        if len(words) <= 5:
            picks.append((core_s + ("?" if question else ""), "blackyellow" if question else "red", "xl"))
        else:
            lead = _clip_words(clauses[0] if clauses else core_s, 4)
            if num and num.start() < len(lead) + 2:
                lead = ""   # the sentence opens with its number: no separate lead-in
            if lead:
                picks.append((lead, "yellow" if i % 2 == 0 else "cream", "m"))
            if num:
                picks.append((num_text(num), "red", "xxl"))
                if len(nums) > 1:
                    picks.append((num_text(nums[1]), "black", "xl"))
                elif len(clauses) >= 2 and num.group(0) not in clauses[-1]:
                    picks.append((tail_of(clauses[-1]), "black", "l"))
            else:
                if len(clauses) >= 3:
                    picks.append((_clip_words(clauses[1], 3), "cream" if i % 2 == 0 else "yellow", "m"))
                picks.append((tail_of(clauses[-1] if clauses else core_s) + ("?" if question else ""), "blackyellow" if question else "red", "xl"))
        if len(words) >= 14 and len(clauses) >= 2 and len(clauses[-1].split()) >= 6 and len(picks) < 4:
            # a long sentence: mark where its last clause starts, so the picture keeps moving
            picks.insert(len(picks) - 1, (_clip_words(clauses[-1], 3), "cream", "m"))
        seen, labels = set(), []
        for t, col, size in picks:
            key = t.lower().rstrip("?")
            if not t or key in seen or any(key in o or o in key for o in seen):
                continue
            seen.add(key)
            labels.append((t, col, size))
        left = i % 2 == 0   # which side the picture is on (landscape)
        ys = {1: [46], 2: [24, 56], 3: [18, 44, 72], 4: [14, 36, 58, 80]}[max(1, min(4, len(labels)))]
        items: list[dict] = []
        emo = next((e for pat, e in _EMOJI if re.search(pat, core_s.lower())), None)
        clock = re.search(r"\b(\d{1,2})\s?(?:giờ|h|:)\s?(\d{1,2})\b", core_s)
        if clock:
            vis: dict = {"type": "clock", "time": f"{int(clock.group(1)):02d}:{int(clock.group(2)):02d}", "w": 44 if portrait else 24}
        elif images and (i % 3 != 1 or not emo):
            pic = images[i % len(images)]
            vis = {"type": "cutout", "src": pic["name"], "w": 46 if portrait else 30}
        elif emo and i % 3 == 1:
            vis = {"type": "emoji", "char": emo, "w": 46 if portrait else 24}
        else:
            vis = _figure(s, i)
            vis["w"] = 58 if portrait else 27
        if vis["type"] in ("figure", "cutout") and not left and not portrait:
            vis["flip"] = True
        if portrait:
            vis.update(x=50, y=62 if vis["type"] in ("figure", "cutout") else 58)
        else:
            big = vis["type"] in ("figure", "cutout")
            vis.update(x=(15 if left else 85) if big else (20 if left else 80), y=70 if big else 54)
        vis["at"] = 0.1
        items.append(vis)
        for k, (t, col, size) in enumerate(labels[:4]):
            if len(labels) >= 4 and size in ("xxl", "xl"):   # four rows: nothing may be huge
                size = "xl" if size == "xxl" else "l"
            sz = _fit(t, size, portrait)
            lab = {"type": "label", "text": t, "color": col, "size": sz, "rot": (-3, 2, -2, 3)[k % 4], "cue": t.rstrip("?")}
            if portrait:
                lab.update(x=48, y=(13, 27, 78, 86)[k] if len(labels) > 1 else 22)
            else:
                lab.update(x=64 if left else 36, y=ys[k])
            items.append(lab)
        sc: dict = {"id": f"c{i + 1:02d}", "say": s, "items": items}
        if i in chapters and i < n - 1:
            sc.update(chapter=chapters[i], enter="zip")
        elif i:
            sc["enter"] = "push" if i % 3 == 0 else "cut"
        if i == n - 1 and n > 1:
            sc.update(bg="yellow", pause=0.8, enter="push")
        scenes.append(sc)
    sb = {"title": title or _clip_words(text, 7), "size": [720, 1280] if portrait else [1280, 720], "fps": 30,
          "voice": {"speed": 1.12, "num_step": 16} if voice else False,   # no "instruct": the skill's default narrator
          "scenes": scenes}
    if images:
        sb["assets"] = {x["name"]: {"src": f"img/{x['file']}", "cut": x.get("cut") or "bw"} for x in images}
    return sb


# ================================================================ storyboard written by AI
_ITEM = {"type": "object", "properties": {
    "type": {"type": "string", "enum": ["label", "text", "tiles", "ticket", "phone", "paper", "figure", "emoji", "clock", "arrow"]},
    "text": {"type": "string"}, "color": {"type": "string"}, "size": {"type": "string"}, "font": {"type": "string"},
    "x": {"type": "number"}, "y": {"type": "number"}, "w": {"type": "number"}, "h": {"type": "number"}, "rot": {"type": "number"},
    "cue": {"type": "string"}, "at": {"type": "number"}, "in": {"type": "string"},
    "number": {"type": "string"}, "title": {"type": "string"}, "char": {"type": "string"}, "time": {"type": "string"},
    "hair": {"type": "string"}, "mood": {"type": "string"}, "shirt": {"type": "string"}, "glasses": {"type": "boolean"}, "flip": {"type": "boolean"},
    "items": {"type": "array", "items": {"type": "object"}}}, "required": ["type"]}
STORYBOARD_SCHEMA = {"type": "object", "properties": {
    "title": {"type": "string"},
    "scenes": {"type": "array", "items": {"type": "object", "properties": {
        "id": {"type": "string"}, "say": {"type": "string"}, "chapter": {"type": "string"},
        "enter": {"type": "string", "enum": ["cut", "zip", "swipe", "push"]}, "bg": {"type": "string"},
        "pause": {"type": "number"}, "items": {"type": "array", "items": _ITEM}},
        "required": ["id", "say", "items"]}}},
    "required": ["title", "scenes"]}


def ai_storyboard(llm, text: str, opts: dict, log, images: list[dict] | None = None) -> dict:
    """The skill's own reference pages are the brief, so the web app and the skill stay in step."""
    col = engine()
    images = images or []
    refs = "\n\n".join((SKILL / "references" / f).read_text(encoding="utf-8") for f in ("kich-ban.md", "storyboard.md"))
    portrait, secs = bool(opts.get("portrait")), int(opts.get("seconds") or 45)
    system = ("You write short Vietnamese 'paper collage' story videos (torn-paper labels slamming in on spoken keywords). "
              "Follow the two reference documents below exactly: the script formula and the storyboard.json format. "
              "Use ONLY built-in elements (label, text, tiles, ticket, phone, paper, figure, emoji, clock, arrow); never "
              "cutout or photo, there are no picture files. Every `cue` must be an exact substring of its scene's `say`. "
              "Each scene needs one figure or prop with at 0.1 and 2-4 labels with cue. Narration is Vietnamese, second person "
              "('bạn'). Keep proper names as written.\n\n" + refs)
    user = (f"Make a video of about {secs} seconds, {'portrait 9:16 (follow the portrait layout numbers)' if portrait else 'landscape 16:9'}.\n"
            f"{'The text below is the finished narration: keep its wording, one sentence per scene.' if opts.get('mode') == 'text' else 'The text below is the idea: write the narration yourself with the script formula.'}\n\n{text}")
    if images:
        names = ", ".join(f'"{x["name"]}"' for x in images)
        user += (f"\n\nPICTURES AVAILABLE ({len(images)}): {names}. Most scenes get one as the main visual: "
                 '{"type":"cutout","src":"<name>","x":…,"y":…,"w":…} (rotate through them), and 2–4 labels with cue. '
                 "Never write a cutout src that is not in this list.")

    def check(obj):
        assets = {x["name"]: {"url": "", "outline": True} for x in images}
        sb = dict(obj, size=[720, 1280] if portrait else [1280, 720], assets=assets)
        _, warn = col.build_plan(sb, Path("."), Path("."), None, assets)
        bad = [w for w in warn if "cue" in w or "cảnh trống" in w or "không có cảnh" in w or "chưa có ảnh" in w]
        if bad:
            raise ValueError("fix these: " + "; ".join(bad[:8]))
        if len(obj.get("scenes") or []) < 3:
            raise ValueError("need at least 3 scenes")

    obj = llm.structured([{"role": "system", "content": system}, {"role": "user", "content": user}],
                         "submit_collage_storyboard", STORYBOARD_SCHEMA, "storyboard.json của video cắt dán giấy", effort="medium", check=check)
    if images:
        obj["assets"] = {x["name"]: {"src": f"img/{x['file']}", "cut": x.get("cut") or "bw"} for x in images}
    log(f"AI viết xong: {len(obj['scenes'])} cảnh")
    return obj


# ================================================================ project state
def _sb_path(job: Job) -> Path:
    return job.p("storyboard.json")


def _load_sb(job: Job) -> dict:
    sb = jload(_sb_path(job))
    if not isinstance(sb, dict):
        raise HTTPException(400, "Dự án chưa có storyboard")
    return sb


def _valid_voice(job: Job, sb: dict, proj: dict) -> tuple[dict | None, list[str]]:
    """Cached narration clips whose sentence is still the one that was read. → (clips, ids to re-read)"""
    c = proj.get("collage") or {}
    if not c.get("voice") or sb.get("voice") is False:
        return None, []
    cached = jload(job.p(".build", "voice.json"), {}) or {}
    said = c.get("voiced") or {}
    ok, stale = {}, []
    for sc in sb.get("scenes") or []:
        sid, say = str(sc.get("id")), (sc.get("say") or "").strip()
        if not say:
            continue
        clip = cached.get(sid)
        if clip and said.get(sid) == say and Path(clip["file"]).exists():
            ok[sid] = clip
        else:
            stale.append(sid)
    return (ok or None), stale


def _web(obj, jid: str, job_uri: str, eng_uri: str):
    if isinstance(obj, dict):
        return {k: _web(v, jid, job_uri, eng_uri) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_web(v, jid, job_uri, eng_uri) for v in obj]
    if isinstance(obj, str):
        if obj.startswith(job_uri):
            return f"/ws/{jid}" + obj[len(job_uri):]
        if obj.startswith(eng_uri):
            return "/collage-engine" + obj[len(eng_uri):]
    return obj


def _url(job: Job, *parts: str) -> str | None:
    f = job.p(*parts)
    return f"/ws/{job.id}/{'/'.join(parts)}?v={int(f.stat().st_mtime)}" if f.exists() else None


def state(job: Job) -> dict:
    """Everything the page needs: storyboard text, the timing plan with web URLs, sound, warnings."""
    col = engine()
    proj = job.load()
    c = proj.get("collage") or {}
    sb = _load_sb(job)
    build = job.p(".build")
    build.mkdir(exist_ok=True)
    assets, warn = col.prepare_assets(sb, job.dir, build)
    voice, stale = _valid_voice(job, sb, proj)
    plan, w2 = col.build_plan(sb, job.dir, build, voice, assets)
    warn += w2
    try:
        narr, sfx = col.mix_tracks(plan, voice, sb, build)
    except Exception as e:  # noqa: BLE001 - the picture still previews without sound
        narr = sfx = None
        warn.append(f"không trộn được âm thanh: {e}")
    if not narr and job.p(".build", "narration.wav").exists():
        job.p(".build", "narration.wav").unlink()
    say = " ".join(s.get("say") or "" for s in plan["scenes"])
    want_voice = bool(c.get("voice")) and sb.get("voice") is not False
    return {
        "text": _sb_path(job).read_text(encoding="utf-8"),
        "plan": _web(plan, job.id, job.dir.resolve().as_uri(), ENGINE.resolve().as_uri()),
        "warnings": list(dict.fromkeys(warn)),
        "layout": c.get("layout"),   # result of the last layout check: {warnings, sheets, at}
        "audio": {"narr": _url(job, ".build", "narration.wav") if narr else None, "sfx": _url(job, ".build", "sfx.wav") if sfx else None},
        "voice": {"wanted": want_voice, "done": bool(voice) and not stale, "stale": stale if voice else [],
                  "model_ready": col.voice_model_ready(load_settings())},
        "stats": {"duration": plan["duration"], "scenes": len(plan["scenes"]), "syllables": col.syllables(say),
                  "estimated": not (voice and not stale) and want_voice},
        "output": _url(job, "output", "video.mp4"),
        "render": proj.get("render") or {},
        "has_llm": bool(load_settings().get("llm_api_key")),
        "source": c.get("source"),
    }


# ================================================================ tasks
def _cli(job: Job, ctx: TaskCtx, args: list[str], span=(0.0, 1.0)) -> list[str]:
    """Run the skill's CLI, mirror its log, follow "khung n/N", honour Cancel. → its warnings."""
    cmd = [sys.executable, "-X", "utf8", str(SCRIPT), *args]
    proc = subprocess.Popen(cmd, cwd=str(core.ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    lines, warn, in_warn = [], [], False
    try:
        for line in proc.stdout:
            line = line.rstrip()
            if not line.strip() or "Loading weights" in line:
                continue
            lines.append(line)
            m = re.search(r"khung (\d+)/(\d+)", line)
            if m:
                ctx.progress(span[0] + (span[1] - span[0]) * int(m.group(1)) / max(1, int(m.group(2))), f"Dựng khung {m.group(1)}/{m.group(2)}")
            else:
                ctx.log(line.strip()[:200])
            if "CẦN XEM LẠI" in line:
                in_warn = True
            elif in_warn and line.strip().startswith("- "):
                warn.append(line.strip()[2:])
            ctx.check()
    except Cancelled:
        proc.kill()
        raise
    finally:
        proc.stdout.close()
    if proc.wait() != 0:
        raise RuntimeError("Bộ dựng cắt dán lỗi: " + " | ".join(lines[-4:])[-900:])
    return warn


def _voice_flag(job: Job) -> list[str]:
    return [] if (job.load().get("collage") or {}).get("voice") else ["--no-voice"]


def do_write(job: Job, ctx: TaskCtx, opts: dict) -> None:
    """Idea or narration → storyboard.json (AI when a key is set, else the local layout)."""
    proj = job.load()
    c = proj.get("collage") or {}
    opts = {**(c.get("opts") or {}), **opts}
    images = [x for x in c.get("images") or [] if job.p("img", x.get("file") or "").exists()]
    text = job.p("source", "story.txt").read_text(encoding="utf-8")
    portrait, voice = bool(opts.get("portrait")), bool(opts.get("voice"))
    if images:
        ctx.log(f"Đính kèm: {len(images)} ảnh sẽ thành sticker cắt dán trong cảnh")
    sb, source = None, "local"
    if load_settings().get("llm_api_key"):
        ctx.progress(0.1, "AI đang viết kịch bản và dàn cảnh…")
        try:
            sb = ai_storyboard(_deps["llm"](job, ctx), text, opts, ctx.log, images)
            sb.update(size=[720, 1280] if portrait else [1280, 720], fps=30,
                      voice={"speed": 1.12, "num_step": 16} if voice else False)
            source = "ai"
        except Cancelled:
            raise
        except Exception as e:  # noqa: BLE001 - the app must still produce a video without AI
            ctx.log(f"AI lỗi ({e}) → dàn cảnh tự động từ lời đọc")
            sb = None
    if sb is None:
        ctx.progress(0.5, "Dàn cảnh tự động từ lời đọc…")
        sb = local_storyboard(text, opts.get("title") or "", portrait, voice, images)
    if opts.get("title"):
        sb["title"] = opts["title"]
    jdump(_sb_path(job), sb)

    def fin(p):
        p["stage"] = "analyzed"
        p.setdefault("meta", {})["title"] = sb.get("title") or p["meta"].get("title")
        p.setdefault("collage", {})["source"] = source
    job.mutate(fin)
    ctx.progress(1.0, "Đã dàn xong các cảnh")


def do_check(job: Job, ctx: TaskCtx) -> None:
    ctx.progress(0.05, "Chụp ảnh thử từng cảnh…")
    warn = _cli(job, ctx, ["stills", str(_sb_path(job)), *_voice_flag(job)], (0.05, 0.95))
    stills = job.p(".build", "stills")
    first = stills / "001.jpg"
    if first.exists():
        from PIL import Image
        job.p("source").mkdir(exist_ok=True)
        im = Image.open(first).convert("RGB")
        im.thumbnail((640, 640))
        im.save(job.p("source", "thumb.jpg"), quality=85)
    sheets = [f".build/stills/{f.name}" for f in sorted(stills.glob("sheet_*.jpg"))]
    job.mutate(lambda p: p.setdefault("collage", {}).update(layout={"warnings": warn, "sheets": sheets, "at": time.time()}))
    ctx.progress(1.0, "Không có cảnh báo bố cục" if not warn else f"{len(warn)} chỗ cần xem lại")


def do_voice(job: Job, ctx: TaskCtx, allow_download: bool = False) -> None:
    col = engine()
    sb = _load_sb(job)
    old = col.log

    def log(*a):
        line = " ".join(str(x) for x in a).strip()
        m = re.search(r"đọc (\d+)/(\d+)", line)
        if m:
            ctx.progress(0.1 + 0.85 * (int(m.group(1)) - 1) / max(1, int(m.group(2))), line[:120])
        elif line:
            ctx.log(line[:200])
        ctx.check()
    col.log = log
    try:
        ctx.progress(0.03, "Nạp giọng đọc OmniVoice…")
        try:
            clips = col.make_voice(sb, job.dir, job.p(".build"), allow_download)
        except col.VoiceMissing as e:
            raise RuntimeError(str(e)) from e
    finally:
        col.log = old
    said = {str(s.get("id")): (s.get("say") or "").strip() for s in sb.get("scenes") or []}

    def fin(p):
        p.setdefault("collage", {}).update(voice=True, voiced={k: v for k, v in said.items() if k in clips})
        if p.get("stage") != "rendered":
            p["stage"] = "voiced"
    job.mutate(fin)
    ctx.progress(1.0, f"Đã đọc {len(clips)} câu")


def do_render(job: Job, ctx: TaskCtx, opts: dict) -> None:
    out = job.p("output", "video.mp4")
    out.parent.mkdir(exist_ok=True)
    tmp = out.with_name("video.part.mp4")
    scale = "1.5" if str(opts.get("resolution")) == "1080" else "1"
    ctx.progress(0.02, "Chuẩn bị dựng…")
    warn = _cli(job, ctx, ["render", str(_sb_path(job)), "--scale", scale, "--out", str(tmp), *_voice_flag(job)], (0.04, 0.97))
    if not tmp.exists():
        raise RuntimeError("Bộ dựng không tạo ra file video")
    tmp.replace(out)
    dur = core.probe_duration(out)
    try:
        job.p("source").mkdir(exist_ok=True)
        core.run([core.FFMPEG, "-y", "-v", "error", "-ss", "1.5", "-i", str(out), "-frames:v", "1", "-vf", "scale=640:-2", str(job.p("source", "thumb.jpg"))])
    except RuntimeError:
        pass
    sb = _load_sb(job)
    said = {str(s.get("id")): (s.get("say") or "").strip() for s in sb.get("scenes") or []}

    def fin(p):
        p["stage"] = "rendered"
        p["render"] = {"output": "output/video.mp4", "resolution": "1080" if scale == "1.5" else "720", "warnings": warn, "at": time.time()}
        p.setdefault("meta", {})["duration"] = dur
        c = p.setdefault("collage", {})
        if c.get("voice") and not any("KHÔNG CÓ LỜI ĐỌC" in w for w in warn):
            c["voiced"] = said   # the render read any changed sentence again
    job.mutate(fin)
    ctx.progress(1.0, "Đã xuất video")


# ================================================================ endpoints
def _collage_job(jid: str) -> Job:
    job = _deps["job"](jid)
    if job.load().get("kind") != "collage":
        raise HTTPException(400, "Đây không phải dự án cắt dán giấy")
    return job


def _busy(jid: str) -> None:
    t = core.TASKS.get(jid)
    if t and t.state == "running":
        raise HTTPException(409, "Đang chạy tác vụ, hãy đợi xong hoặc hủy trước")


@router.post("")
def create(body: dict = Body(...)):
    """body: {mode: "idea" | "text" | "example", text, title, portrait, voice, seconds,
              article?: URL of an article to read, attach?: files will be uploaded after creating}"""
    engine()
    mode = body.get("mode") if body.get("mode") in ("idea", "text", "example") else "text"
    text = (body.get("text") or "").strip()
    has_key = bool(load_settings().get("llm_api_key"))
    if mode == "idea" and not has_key:
        mode = "text"   # nothing can expand an idea without AI: treat the text as the narration
    article = (body.get("article") or "").strip()
    art = fetch_article(article) if mode != "example" and article else None
    if art:
        text = ((text + "\n\nBÀI VIẾT THAM KHẢO:\n" + art) if mode == "idea" else (text + "\n\n" + art if text else art)).strip()
    if mode != "example":
        if len(text) < 20:
            raise HTTPException(400, "Hãy viết ý tưởng hoặc dán lời đọc (ít nhất một hai câu)")
        if len(text) > MAX_CHARS:
            raise HTTPException(400, f"Dài quá ({len(text):,} ký tự, tối đa {MAX_CHARS:,}) — video cắt dán hợp với truyện 30–120 giây")
    title = (body.get("title") or "").strip()[:150]
    portrait, voice = bool(body.get("portrait")), bool(body.get("voice", True))
    jid = f"cdg{hashlib.sha1((text or str(time.time())).encode()).hexdigest()[:8]}-{time.strftime('%Y%m%d-%H%M%S')}"
    job = Job(jid)
    job.dir.mkdir(parents=True)
    job.p("source").mkdir()
    job.p("img").mkdir()
    proj = {"id": jid, "kind": "collage", "created": time.time(), "stage": "new", "shots": [], "segments": [],
            "meta": {"title": title or ("Ví dụ: Chuyển nhầm 200 triệu" if mode == "example" else ""), "channel": "Cắt dán giấy"},
            "collage": {"voice": voice, "portrait": portrait, "source": "example" if mode == "example" else None,
                        "article": article or None}}
    if mode == "example":
        sb = jload(EXAMPLE)
        if not voice:
            sb["voice"] = False
        jdump(_sb_path(job), sb)
        proj["stage"] = "analyzed"
        job.save(proj)
        return {"id": jid}
    job.p("source", "story.txt").write_text(text, encoding="utf-8")
    if art:
        job.p("source", "article.txt").write_text(art, encoding="utf-8")
    opts = {"mode": mode, "title": title, "portrait": portrait, "voice": voice, "seconds": body.get("seconds")}
    proj["collage"]["opts"] = opts
    job.save(proj)
    if body.get("attach"):   # the UI uploads pictures/videos first, then calls /write
        return {"id": jid, "pending": True}
    _deps["start"](jid, "cl_write", lambda ctx: do_write(job, ctx, opts))
    return {"id": jid}


@router.post("/{jid}/attach")
async def attach_file(jid: str, file: UploadFile = File(...)):
    """A picture or video for the storyboard. Everything is kept in the project: pictures land in
    img/ as cut-out stickers, a video is saved whole and a few of its frames are taken."""
    job = _collage_job(jid)
    data = await file.read()
    if not data:
        raise HTTPException(400, "File rỗng")
    if len(data) > MAX_ATTACH:
        raise HTTPException(400, f"File quá lớn ({len(data) / 1e6:.0f} MB, tối đa {MAX_ATTACH // 1e6:.0f} MB)")
    orig = Path(file.filename or "file")
    suffix = orig.suffix.lower()
    stem = re.sub(r"[^\w\-]+", "_", orig.stem, flags=re.UNICODE).strip("_")[:40] or "file"
    if suffix not in IMG_EXT and suffix not in VID_EXT:
        raise HTTPException(400, "Chỉ nhận ảnh (jpg, png, webp…) hoặc video (mp4, mov, webm…)")
    att = job.p("source", "attachments")
    att.mkdir(parents=True, exist_ok=True)
    job.p("img").mkdir(exist_ok=True)
    saved = _unique(att / (stem + suffix))
    saved.write_bytes(data)
    images: list[dict] = []
    if suffix in IMG_EXT:
        dst = _unique(job.p("img", stem + suffix))
        dst.write_bytes(data)
        images.append({"file": dst.name, "cut": "keep" if suffix == ".png" else "bw"})
    else:
        dur = core.probe_duration(saved)
        for k, frac in enumerate((0.15, 0.5, 0.85)):
            dst = _unique(job.p("img", f"{stem}_{k + 1}.jpg"))
            try:
                core.run([core.FFMPEG, "-y", "-v", "error", "-ss", f"{dur * frac:.2f}", "-i", str(saved),
                          "-frames:v", "1", "-q:v", "2", str(dst)])
            except RuntimeError:
                continue
            if dst.exists():
                images.append({"file": dst.name, "cut": "bw"})

    def fin(p):
        lst = p.setdefault("collage", {}).setdefault("images", [])
        for x in images:
            lst.append({"name": f"anh{len(lst) + 1}", **x})

    job.mutate(fin)
    return {"saved": f"source/attachments/{saved.name}", "images": images,
            "names": [x["name"] for x in (job.load().get("collage") or {}).get("images") or []]}


@router.post("/{jid}/write")
def write(jid: str, body: dict = Body(default={})):
    """Build the storyboard once the attachments are in (used when the project was created with attach)."""
    job = _collage_job(jid)
    if _sb_path(job).exists():
        return {"ok": True, "written": True}
    return _deps["start"](jid, "cl_write", lambda ctx: do_write(job, ctx, body))


@router.get("/{jid}")
def get_state(jid: str):
    job = _collage_job(jid)
    if not _sb_path(job).exists():
        return {"pending": True}
    return state(job)


@router.post("/{jid}/storyboard")
def save_storyboard(jid: str, body: dict = Body(...)):
    """body: {text: "<storyboard.json as text>"} → the new state"""
    job = _collage_job(jid)
    _busy(jid)
    try:
        sb = json.loads(body.get("text") or "")
    except json.JSONDecodeError as e:
        raise HTTPException(400, f"JSON chưa đúng ở dòng {e.lineno}, cột {e.colno}: {e.msg}")
    if not isinstance(sb, dict) or not isinstance(sb.get("scenes"), list) or not sb["scenes"]:
        raise HTTPException(400, "Storyboard phải có danh sách \"scenes\"")
    path = _sb_path(job)
    old = path.read_text(encoding="utf-8") if path.exists() else None
    if old == body["text"]:
        return state(job)
    path.write_text(body["text"], encoding="utf-8")
    try:
        new_state = state(job)   # builds the plan: a storyboard the engine cannot use is not kept
    except Exception as e:  # noqa: BLE001 - whatever the engine chokes on, the old file comes back
        if old is None:
            path.unlink()
        else:
            path.write_text(old, encoding="utf-8")
        raise HTTPException(400, f"Storyboard chưa dùng được, chưa lưu: {e}")
    if old is not None:   # one step of undo on disk
        job.p(".build", "storyboard.prev.json").write_text(old, encoding="utf-8")

    def fin(p):
        c = p.setdefault("collage", {})
        c["voice"] = sb.get("voice") is not False and c.get("voice", True)
        c.pop("layout", None)   # the last layout check describes the old storyboard
        if p.get("render"):
            p["render"]["stale"] = True   # the exported file no longer matches
        if sb.get("title"):
            p.setdefault("meta", {})["title"] = sb["title"]
    job.mutate(fin)
    new_state.update(layout=None, render=job.load().get("render") or {})
    return new_state


@router.post("/{jid}/options")
def set_options(jid: str, body: dict = Body(...)):
    """body: {voice: bool}"""
    job = _collage_job(jid)
    _busy(jid)
    def fin(p):
        c = p.setdefault("collage", {})
        if bool(c.get("voice")) != bool(body.get("voice")) and p.get("render"):
            p["render"]["stale"] = True
        c["voice"] = bool(body.get("voice"))
    job.mutate(fin)
    return state(job)


@router.post("/{jid}/check")
def check(jid: str):
    job = _collage_job(jid)
    _load_sb(job)
    return _deps["start"](jid, "cl_check", lambda ctx: do_check(job, ctx))


@router.post("/{jid}/voice")
def voice(jid: str, body: dict = Body(default={})):
    """body: {allow_download: bool} — the ~3.3 GB model is only fetched when the user said yes"""
    job = _collage_job(jid)
    _load_sb(job)
    allow = bool(body.get("allow_download"))
    if not allow and not engine().voice_model_ready(load_settings()):
        raise HTTPException(428, "Máy chưa có mô hình giọng đọc OmniVoice (tải khoảng 3,3 GB)")
    job.mutate(lambda p: p.setdefault("collage", {}).update(voice=True))
    return _deps["start"](jid, "cl_voice", lambda ctx: do_voice(job, ctx, allow))


@router.post("/{jid}/render")
def render(jid: str, body: dict = Body(default={})):
    """body: {resolution: "720" | "1080"}"""
    job = _collage_job(jid)
    _load_sb(job)
    return _deps["start"](jid, "cl_render", lambda ctx: do_render(job, ctx, body))
