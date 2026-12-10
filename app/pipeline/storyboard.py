"""Story text → project ("Truyện chữ → video"): no source video, the pasted story is the script.

split_story   – local: paragraphs → screen-sized lines, quoted / dashed speech marked as dialogue
read_story    – AI: story bible (characters, places, beats, narrator, YouTube kit) in the same shape as
                analysis.analyze_story, so every later step (HTML scenes, voice, translation) works unchanged
direct_lines  – AI, in batches: who says each line and how the lines group into shots (place, time,
                who is in the picture, an English description of the picture)
layout        – time every line by reading speed (the voice re-times voiced lines later), shots in between
The pictures are then made by the HTML scene engine (html_scene.remake), dialogue is shown as speech
bubbles by the HV player and the video is rendered with the HTML engine.
"""
from __future__ import annotations

import re
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed

from ..core import TaskCtx
from . import analysis as ai
from .hv_plan import SLOTS, fold

S = {"type": "string"}
SA = {"type": "array", "items": S}
TIMES = ["day", "dawn", "dusk", "night"]
DIRECT_SCHEMA = {
    "type": "object",
    "properties": {
        "lines": {"type": "array", "items": {"type": "object", "properties": {
            "id": {"type": "integer"}, "speaker": S}, "required": ["id", "speaker"]}},
        "shots": {"type": "array", "items": {"type": "object", "properties": {
            "start_id": {"type": "integer"}, "location": S, "time": {"type": "string", "enum": TIMES},
            "characters": SA, "mood": S, "camera": S, "layout": S, "prompt_en": S},
            "required": ["start_id", "location", "time", "characters", "prompt_en"]}},
    },
    "required": ["lines", "shots"],
}

MAX_CHARS = 150_000
VOICE_MODES = ("narration", "all", "none")  # who is read aloud: narration only / every line / nothing (text only)
DIALOG_STYLES = ("bubble", "box", "sub")

# Reading time for text that is not read aloud. Netflix timed-text guides: 17 chars/s for adults in
# Vietnamese and Thai (Thai counted without vowel/tone marks), 20 in English; a caption is at most
# 2 lines and stays 5/6 s – 7 s. Stories are read while watching the picture, so a little slower,
# plus about 1 s per caption to look at the scene (Ren'Py auto-advance uses the same margin).
CPS = {"vi": 15.0, "th": 15.0, "en": 17.0}
PER_CAPTION, MIN_CAPTION, MAX_CAPTION = 1.0, 1.5, 7.0
GAP_LINE, GAP_SHOT, GAP_BEAT, INTRO = 0.4, 0.6, 3.0, 3.2


def vlen(text: str) -> int:
    return sum(1 for c in text if unicodedata.category(c) != "Mn")


def read_secs(text: str, kind: str = "narr", lang: str = "vi") -> float:
    """Seconds to read `text` as the captions it becomes (≤2 lines of 42 characters each)."""
    from .render import wrap
    lines = wrap(text, 42) or [text]
    caps = [" ".join(lines[i:i + 2]) for i in range(0, len(lines), 2)]
    cps = CPS.get(lang, 15.0)
    return round(sum(min(MAX_CAPTION, max(MIN_CAPTION, vlen(c) / cps + PER_CAPTION)) for c in caps), 2)


# ================================================================ local split
_OPEN = {"“": "”", "\"": "\"", "«": "»", "„": "“", "「": "」", "『": "』"}
_DASH = re.compile(r"^\s*[-–—―]\s*")
_SENT = re.compile(r"(?<=[.!?…])[\"”»」]?\s+(?=\S)")
_LETTER = re.compile(r"\w", re.U)


def _quotes(para: str) -> list[tuple[str, str]]:
    """Split a paragraph into ("narr", text) / ("dialog", text) chunks at quotation marks."""
    out, i, buf = [], 0, ""
    while i < len(para):
        c = para[i]
        close = _OPEN.get(c)
        j = para.find(close, i + 1) if close else -1
        # a straight quote only opens speech at a word start
        if close and j > i + 1 and (c != "\"" or i == 0 or not para[i - 1].isalnum()):
            if buf.strip():
                out.append(("narr", buf.strip()))
            out.append(("dialog", para[i + 1:j].strip()))
            buf, i = "", j + 1
            continue
        buf += c
        i += 1
    if buf.strip():
        out.append(("narr", buf.strip()))
    return [(k, t) for k, t in out if _LETTER.search(t)]


def _sentences(text: str, max_len: int) -> list[str]:
    parts = [p.strip() for p in _SENT.split(text) if p.strip()]
    out: list[str] = []
    for p in parts:  # very short sentences join the next one so the screen does not flash
        if out and vlen(out[-1]) < 28 and vlen(out[-1]) + vlen(p) <= max_len:
            out[-1] += " " + p
        else:
            out.append(p)
    final: list[str] = []
    for p in out:  # too long for the screen → break at the comma nearest the middle
        while vlen(p) > max_len:
            cuts = [m.end() for m in re.finditer(r"[,;:–]\s", p)]
            mid = len(p) / 2
            cut = min(cuts, key=lambda x: abs(x - mid)) if cuts else None
            if not cut or cut < len(p) * 0.2 or cut > len(p) * 0.8:
                sp = p.rfind(" ", 0, int(mid) + 20)
                cut = sp + 1 if sp > len(p) * 0.25 else int(mid)
            final.append(p[:cut].strip())
            p = p[cut:].strip()
        if p:
            final.append(p)
    return final


def split_story(text: str, max_len: int = 200) -> list[dict]:
    """Story text → [{"id", "text", "kind": "narr"|"dialog", "para"}]. Keeps the author's words."""
    text = unicodedata.normalize("NFC", text or "").replace("\r\n", "\n").replace("\r", "\n")
    lines: list[dict] = []
    for pi, para in enumerate(p for p in re.split(r"\n+", text) if p.strip()):
        para = re.sub(r"[ \t ]+", " ", para).strip()
        chunks: list[tuple[str, str]]
        if _DASH.match(para):  # "- Con ơi, về thôi! - bà gọi."
            body = _DASH.sub("", para)
            m = re.search(r"\s[-–—]\s", body)
            said, tag = (body[:m.start()], body[m.end():]) if m else (body, "")
            chunks = [("dialog", said.strip())] + ([("narr", tag.strip())] if _LETTER.search(tag) else [])
        else:
            chunks = _quotes(para)
        for kind, chunk in chunks:
            for s in _sentences(chunk, max_len):
                lines.append({"text": s, "kind": kind, "para": pi})
    for i, ln in enumerate(lines):
        ln["id"] = i
    return lines


def detect_lang(text: str) -> str:
    thai = sum(1 for c in text if "฀" <= c <= "๿")
    letters = sum(1 for c in text if c.isalpha()) or 1
    if thai / letters > 0.3:
        return "th"
    vi = sum(1 for c in text.lower() if c in "ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ")
    return "vi" if vi / letters > 0.02 else "en"


# ================================================================ AI: story bible
def read_story(llm, title: str, lines: list[dict], lang: str, ctx: TaskCtx) -> dict:
    numbered = "\n".join(f"#{ln['id']} {'— ' if ln['kind'] == 'dialog' else ''}{ln['text']}" for ln in lines)
    system = ("Bạn là biên tập viên kịch bản và đạo diễn hình ảnh cho kênh YouTube truyện kể hoạt hình 2D. "
              "Bạn đọc một truyện chữ để đội sản xuất dựng thành video hoạt hình có lời kể và thoại hiện bằng chữ. "
              "Trả lời các trường mô tả bằng tiếng Việt; các trường *_en bằng tiếng Anh, cụ thể, dùng được làm prompt vẽ.")
    user = f"""TÊN TRUYỆN: {title or '(chưa có)'}
NGÔN NGỮ TRUYỆN: {lang}
TRUYỆN (mỗi dòng là một câu, đánh số #; dòng có '— ' là lời thoại):
{numbered}

YÊU CẦU:
- logline 1 câu; summary 5–8 câu đủ mở bài → kết.
- narrator: người kể (giới tính, độ tuổi, cao độ giọng hợp truyện; speed 0.85–1.1).
- characters: MỌI nhân vật có lời thoại hoặc xuất hiện. name = tên gọi ngắn đúng như truyện dùng (vd "Bà nội", "Tèo", "Ông Tư").
  gender male/female; age child/teenager/young adult/middle-aged/elderly; look_en = ngoại hình cố định để vẽ nhất quán.
- locations: các bối cảnh; look_en mô tả kiến trúc, đồ vật, ánh sáng.
- beats: 4–10 nhịp theo thứ tự; start = SỐ THỨ TỰ # của câu mở đầu nhịp (nhịp đầu tiên start = 0); title là tên chương ngắn, hấp dẫn.
- hook: câu mở đầu video nên nhấn vào điều gì. visual_style_en: phong cách vẽ hợp không khí truyện.
- title_ideas: 3 tiêu đề YouTube; description: mô tả YouTube (2–3 đoạn, có dòng 'truyện hư cấu'); tags: 10–15 thẻ.
- suggestions: 3–5 gợi ý để video cuốn hơn (nhịp, nhạc, cách hiện thoại)."""

    def check(o):
        if not o.get("beats") or not o.get("characters") and any(ln["kind"] == "dialog" for ln in lines):
            raise ValueError("thiếu beats/characters")

    ctx.log(f"AI đọc truyện ({len(lines)} câu, {sum(vlen(ln['text']) for ln in lines):,} ký tự)…")
    story = llm.structured([{"role": "system", "content": system}, {"role": "user", "content": user}],
                           "submit_story_analysis", ai.STORY_SCHEMA, "Kết quả phân tích truyện", effort="high", check=check)
    n = len(lines)
    beats = []
    for b in story.get("beats") or []:
        try:
            k = int(round(float(b.get("start") or 0)))
        except (TypeError, ValueError):
            continue
        beats.append({**b, "line": max(0, min(n - 1, k))})
    beats.sort(key=lambda b: b["line"])
    uniq: list[dict] = []
    for b in beats:
        if not uniq or b["line"] > uniq[-1]["line"]:
            uniq.append(b)
    if uniq:
        uniq[0]["line"] = 0
    story["beats"] = uniq
    return story


# ================================================================ AI: speakers + shots
def direct_lines(llm, lines: list[dict], story: dict, ctx: TaskCtx, batch: int = 36,
                 progress=(0.0, 1.0)) -> tuple[dict[int, str], list[dict]]:
    """Returns ({line id: speaker}, [shot dicts with start_id…]) covering every line."""
    names = [c.get("name") for c in story.get("characters") or [] if c.get("name")]
    bible = ai._bible(story)
    system = ("Bạn là đạo diễn phân cảnh (storyboard) cho video hoạt hình 2D kể truyện. Mỗi cảnh là một bức tranh "
              "nền vẽ tay + các nhân vật đứng trong đó; lời kể hiện thành phụ đề, lời thoại hiện thành bong bóng chữ "
              "cạnh nhân vật đang nói. Bạn chia các câu thành cảnh và ghi rõ ai nói câu nào.")
    batches = [lines[i:i + batch] for i in range(0, len(lines), batch)]

    def run(b):
        i0 = b[0]["id"]
        before = "\n".join(f"(trước) {ln['text']}" for ln in lines[max(0, i0 - 3):i0])
        items = "\n".join(f"#{ln['id']} [{'THOẠI' if ln['kind'] == 'dialog' else 'kể'}] {ln['text']}" for ln in b)
        user = f"""{bible}

NGỮ CẢNH TRƯỚC ĐÓ:
{before or '(mở đầu truyện)'}

CÁC CÂU CẦN XỬ LÝ:
{items}

YÊU CẦU:
1. lines: mỗi câu một mục {{id, speaker}}. Câu kể → speaker "narrator". Câu [THOẠI] → tên nhân vật đang nói, viết
   ĐÚNG một tên trong danh sách nhân vật ({', '.join(names) or 'chưa có'}). Câu [kể] nhưng thực ra là lời nói
   trực tiếp cũng ghi tên người nói.
2. shots: chia các câu trên thành cảnh theo thứ tự; shots[0].start_id = {i0}; mỗi cảnh chạy tới start_id của
   cảnh kế. Đổi cảnh khi đổi nơi chốn, thời gian, hành động, người nói, hoặc sau 1–3 câu (một cảnh khoảng 4–10 giây:
   người xem cần thấy hình mới vài giây một lần). Cùng một nơi thì giữ đúng tên location để dùng lại bối cảnh,
   đổi camera (wide → medium → close) để có nhịp. Cảnh có thoại phải có mặt người nói trong characters.
   - location: tên bối cảnh (dùng tên trong danh sách bối cảnh nếu có); time: day/dawn/dusk/night.
   - characters: tên các nhân vật có mặt trong tranh (tối đa 4).
   - mood: không khí (tiếng Việt, ngắn); camera: wide / medium / close / push_in / pan…
   - layout: bố cục ngắn bằng tiếng Anh (vd "house on the left, path to the right").
   - prompt_en: 1–3 câu tiếng Anh mô tả bức tranh: nơi chốn, ánh sáng, đồ vật, ai đứng đâu đang làm gì. Không có chữ."""
        ids = {ln["id"] for ln in b}

        def check(o):
            got = {int(x["id"]) for x in o.get("lines", []) if "id" in x}
            if len(got & ids) < len(ids) * 0.9:
                raise ValueError("thiếu câu")
            if not o.get("shots"):
                raise ValueError("thiếu cảnh")

        return llm.structured([{"role": "system", "content": system}, {"role": "user", "content": user}],
                              "submit_storyboard", DIRECT_SCHEMA, "Người nói từng câu và phân cảnh",
                              effort="low", temperature=0.3, check=check)

    speakers: dict[int, str] = {}
    shots: dict[int, dict] = {}
    a, z = progress
    done = 0
    with ThreadPoolExecutor(4) as ex:
        futs = {ex.submit(run, b): b for b in batches}
        for f in as_completed(futs):
            ctx.check()
            b = futs[f]
            ids = {ln["id"] for ln in b}
            try:
                res = f.result()
            except Exception as e:  # noqa: BLE001 - this batch falls back to simple local shots
                ctx.log(f"Phân cảnh lô #{b[0]['id']}: AI lỗi ({e}) → chia cảnh tự động")
                res = {"lines": [], "shots": []}
            for x in res.get("lines") or []:
                try:
                    sid = int(x["id"])
                except (KeyError, TypeError, ValueError):
                    continue
                if sid in ids and str(x.get("speaker") or "").strip():
                    speakers[sid] = str(x["speaker"]).strip()
            got = False
            for sh in res.get("shots") or []:
                try:
                    k = int(sh["start_id"])
                except (KeyError, TypeError, ValueError):
                    continue
                if k in ids:
                    shots[k] = sh
                    got = True
            if not got or b[0]["id"] not in shots:  # every batch starts a shot
                for k in range(b[0]["id"], b[-1]["id"] + 1, 3):
                    shots.setdefault(k, {"start_id": k, "location": "", "time": "", "characters": [], "prompt_en": ""})
                    if got:
                        break
            done += 1
            ctx.progress(a + (z - a) * done / len(batches), f"AI phân cảnh {done}/{len(batches)} lô")
    return speakers, [shots[k] for k in sorted(shots)]


def local_story(lines: list[dict], title: str) -> dict:
    """No AI key: one chapter every ~25 lines, no character bible (the HTML engine guesses from keywords)."""
    beats = [{"line": i, "start": 0, "title": f"{title or 'Phần'} ({n + 1})" if i else (title or "Mở đầu"), "function": "other"}
             for n, i in enumerate(range(0, len(lines), 25))]
    return {"logline": "", "summary": "", "characters": [], "locations": [], "beats": beats,
            "narrator": {"gender": "male", "age": "middle-aged", "pitch": "low pitch"}, "title_ideas": [title] if title else []}


def local_direct(lines: list[dict]) -> tuple[dict[int, str], list[dict]]:
    """No AI key: dialogue keeps an unknown speaker, a new shot every 3 lines or paragraph change."""
    shots, last_para, count = [], None, 0
    for ln in lines:
        if not shots or count >= 2 or (ln["para"] != last_para and count >= 1):
            shots.append({"start_id": ln["id"], "location": "", "time": "", "characters": [], "prompt_en": ""})
            count = 0
        count += 1
        last_para = ln["para"]
    return {ln["id"]: ("narrator" if ln["kind"] == "narr" else "Nhân vật") for ln in lines}, shots


def match_name(sp: str, names: list[str]) -> str:
    """Speaker label → the character name it refers to (or the label itself)."""
    f = fold(sp)
    for n in names:
        fn = fold(n)
        if fn and (fn == f or fn in f or f in fn):
            return n
    return sp


# ================================================================ timing
def layout(lines: list[dict], speakers: dict[int, str], shots: list[dict], story: dict, lang: str,
           voice_mode: str) -> tuple[list[dict], list[dict], float]:
    """Segments + shots on a reading-speed timeline (seconds)."""
    names = [c.get("name") for c in story.get("characters") or [] if c.get("name")]
    beat_lines = {b["line"] for b in story.get("beats") or []}
    shot_starts = {sh["start_id"] for sh in shots} | {0}
    segs, t = [], INTRO
    for ln in lines:
        i = ln["id"]
        sp = speakers.get(i) or ("narrator" if ln["kind"] == "narr" else "")
        if sp.lower() in ("narrator", "người kể", "nguoi ke", "kể", ""):
            sp = "narrator" if ln["kind"] == "narr" or not names else sp
        if sp and sp != "narrator":
            sp = match_name(sp, names)
        kind = "dialog" if sp not in ("narrator", "") else "narr"
        if i in beat_lines and i > 0:
            t += GAP_BEAT
        elif i in shot_starts and i > 0:
            t += GAP_SHOT
        elif i > 0:
            t += GAP_LINE
        d = read_secs(ln["text"], kind, lang)
        mute = voice_mode == "none" or (voice_mode == "narration" and kind == "dialog")
        segs.append({"id": i, "start": round(t, 3), "end": round(t + d, 3), "text": ln["text"], "orig_text": ln["text"],
                     "speaker": sp or "narrator", "kind": kind, "mute": mute})
        t += d
    total = round(t + 2.0, 3)

    # beats: the chapter card shows in the pause before the first line of the beat
    by_id = {s["id"]: s for s in segs}
    for b in story.get("beats") or []:
        s = by_id.get(b["line"])
        b["start"] = 0.0 if not s or b["line"] == 0 else round(max(0.0, s["start"] - GAP_BEAT + 0.1), 3)

    # shots
    groups: dict[tuple, int] = {}
    out = []
    starts = [sh["start_id"] for sh in shots]
    for k, sh in enumerate(shots):
        first = by_id[sh["start_id"]]
        last_id = (starts[k + 1] - 1) if k + 1 < len(shots) else segs[-1]["id"]
        a = 0.0 if k == 0 else round(first["start"] - (GAP_BEAT if sh["start_id"] in beat_lines else GAP_SHOT) / 2, 3)
        key = (fold(sh.get("location") or f"shot{k}"), sh.get("time") or "")
        g = groups.setdefault(key, len(groups))
        meta = {"characters": [match_name(c, names) for c in sh.get("characters") or []][:4],
                "location": sh.get("location") or "", "mood": sh.get("mood") or "", "camera": sh.get("camera") or "",
                "time": sh.get("time") if sh.get("time") in TIMES else "", "layout": sh.get("layout") or ""}
        out.append({"id": k, "start": a, "end": 0.0, "group": g, "first_line": sh["start_id"], "last_line": last_id,
                    "ai_prompt": (sh.get("prompt_en") or "").strip(), "ai_meta": {k2: v for k2, v in meta.items() if v}})
    for k in range(len(out)):
        out[k]["end"] = out[k + 1]["start"] if k + 1 < len(out) else total
    return segs, out, total


# ================================================================ a video's own script → brand-new shots
MIN_SHOT = 1.5


def lines_from_segments(segs: list[dict]) -> tuple[list[dict], list[dict]]:
    """Script of a video project → numbered storyboard lines (empty/removed lines left out).
    Returns (lines, the segments they come from, in the same order)."""
    used = [g for g in segs if (g.get("src_text") or g.get("text") or "").strip()]
    lines = []
    for i, g in enumerate(used):
        sp = (g.get("speaker") or "narrator").strip()
        kind = "dialog" if g.get("kind") == "dialog" or sp not in ("narrator", "mixed", "") else "narr"
        lines.append({"id": i, "text": (g.get("src_text") or g.get("text")).strip(), "kind": kind, "para": 0})
    return lines, used


def plain_story(story: dict | None) -> dict:
    """The story bible without anything that describes how the SOURCE video looks (look_en, visual style),
    so the new cast and sets are designed from the story alone."""
    s = dict(story or {})
    s["characters"] = [{k: c[k] for k in ("name", "role", "gender", "age") if c.get(k)} for c in s.get("characters") or [] if c.get("name")]
    s["locations"] = [{"name": loc["name"]} for loc in s.get("locations") or [] if loc.get("name")]
    s.pop("visual_style_en", None)
    return s


def retime_shots(shots: list[dict], used: list[dict], duration: float, story: dict) -> list[dict]:
    """Storyboard shots (start_id = line index) → shots on the video's own timeline. Cuts fall in the pause
    between two sentences; a shot shorter than MIN_SHOT joins the one before."""
    names = [c.get("name") for c in story.get("characters") or [] if c.get("name")]
    n = len(used)
    if not n:
        return []
    by_start: dict[int, dict] = {}
    for sh in shots:
        try:
            k = max(0, min(n - 1, int(sh.get("start_id", 0))))
        except (TypeError, ValueError):
            continue
        by_start.setdefault(k, sh)
    clean = [{**by_start[k], "start_id": k} for k in sorted(by_start)] or [{"start_id": 0}]
    clean[0]["start_id"] = 0

    def cut(k: int) -> float:
        if k == 0:
            return 0.0
        a, b = used[k - 1]["end"], used[k]["start"]
        return round((a + b) / 2 if b >= a else b, 3)

    groups: dict[tuple, int] = {}
    out: list[dict] = []
    for sh in clean:
        t = cut(sh["start_id"])
        if out and t - out[-1]["start"] < MIN_SHOT:
            continue
        key = (fold(sh.get("location") or f"shot{len(out)}"), sh.get("time") or "")
        g = groups.setdefault(key, len(groups))
        meta = {"characters": [match_name(c, names) for c in sh.get("characters") or []][:4],
                "location": sh.get("location") or "", "mood": sh.get("mood") or "", "camera": sh.get("camera") or "",
                "time": sh.get("time") if sh.get("time") in TIMES else "", "layout": sh.get("layout") or ""}
        out.append({"id": len(out), "start": t, "end": 0.0, "group": g, "first_line": sh["start_id"],
                    "ai_prompt": (sh.get("prompt_en") or "").strip(), "ai_meta": {k: v for k, v in meta.items() if v},
                    "fresh": True, "frame": "", "clean": "", "thumb": ""})
    end = max(float(duration or 0), used[-1]["end"])
    for k, s in enumerate(out):
        s["end"] = out[k + 1]["start"] if k + 1 < len(out) else round(end, 3)
        s["last_line"] = (out[k + 1]["first_line"] - 1) if k + 1 < len(out) else n - 1
    return out


# ================================================================ direction: speakers on screen
def ensure_speakers(hv: dict, shots: list[dict], segs: list[dict]) -> int:
    """Every character who talks in a shot must stand in it, or the bubble has nobody to point at."""
    cast = hv.get("cast") or {}
    by_name = {fold(c.get("name", "")): cid for cid, c in cast.items() if c.get("name")}
    added = 0
    for s in shots:
        d = hv.setdefault("shots", {}).setdefault(str(s["id"]), {"set": None, "actors": [], "camera": {"preset": "push_in"}, "fx": []})
        acts = d.setdefault("actors", [])
        have = {a.get("cast") for a in acts}
        talkers = []
        for g in segs:
            if g["start"] >= s["start"] and g["start"] < s["end"] and g.get("kind") == "dialog":
                f = fold(g.get("speaker") or "")
                cid = by_name.get(f) or next((c for n, c in by_name.items() if n and (n in f or f in n)), None)
                if cid and cid not in talkers:
                    talkers.append(cid)
        for cid in talkers:
            if cid in have or len(acts) >= 4:
                continue
            used = {a.get("slot") for a in acts}
            slot = next((x for x in ("left", "right", "center_left", "center_right", "center") if x not in used), "center")
            acts.append({"cast": cid, "slot": slot, "x": SLOTS[slot][0], "depth": 0, "expr": "neutral", "action": "idle", "pose": "stand"})
            have.add(cid)
            added += 1
    return added
