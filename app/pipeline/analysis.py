"""AI analysis steps (OpenCode Go / any OpenAI-compatible LLM):

story    – summary, beats, characters + locations "bible", hook, style, publishing ideas
script   – fix speech-recognition errors and punctuation per sentence, tag who speaks
prompts  – one English scene description per shot ("image reading"): the model looks at one
           keyframe per group of near-identical shots and gets the locally measured palette and
           light of every shot, so text-only models (DeepSeek) still know the colours and time of day
voice    – OmniVoice instruct + speed suggestion for the narrator
"""
from __future__ import annotations

import difflib
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from ..core import TaskCtx
from .llm import LLM, image_part
from .shots import look_text

BEAT_FUNCS = ["hook", "inciting", "escalation", "reveal", "mentor", "evidence", "journey", "climax", "resolution", "other"]
AGES = ["child", "teenager", "young adult", "middle-aged", "elderly"]
PITCHES = ["very low pitch", "low pitch", "moderate pitch", "high pitch", "very high pitch"]

S = {"type": "string"}
SA = {"type": "array", "items": {"type": "string"}}

STORY_SCHEMA = {
    "type": "object",
    "properties": {
        "logline": S, "summary": S, "genre": S, "tone": S, "themes": SA,
        "narrator": {"type": "object", "properties": {
            "name": S, "gender": {"type": "string", "enum": ["male", "female"]},
            "age": {"type": "string", "enum": AGES}, "pitch": {"type": "string", "enum": PITCHES},
            "speed": {"type": "number"}, "notes": S}, "required": ["gender", "age", "pitch"]},
        "characters": {"type": "array", "items": {"type": "object", "properties": {
            "name": S, "role": S, "gender": S, "age": S, "look_en": S, "personality": S},
            "required": ["name", "role", "look_en"]}},
        "locations": {"type": "array", "items": {"type": "object", "properties": {
            "name": S, "description": S, "look_en": S}, "required": ["name", "look_en"]}},
        "beats": {"type": "array", "items": {"type": "object", "properties": {
            "start": {"type": "number"}, "title": S, "function": {"type": "string", "enum": BEAT_FUNCS}, "summary": S},
            "required": ["start", "title", "function"]}},
        "hook": S, "original_style": S, "visual_style_en": S,
        "title_ideas": SA, "description": S, "tags": SA, "suggestions": SA,
    },
    "required": ["logline", "summary", "genre", "tone", "narrator", "characters", "locations", "beats", "hook",
                 "visual_style_en", "title_ideas", "description", "tags", "suggestions"],
}

SCRIPT_SCHEMA = {
    "type": "object",
    "properties": {"lines": {"type": "array", "items": {"type": "object", "properties": {
        "id": {"type": "integer"}, "text": S, "speaker": S}, "required": ["id", "text", "speaker"]}}},
    "required": ["lines"],
}

TIMES_OF_DAY = ["day", "dawn", "dusk", "night"]
PROMPT_SCHEMA = {
    "type": "object",
    "properties": {"shots": {"type": "array", "items": {"type": "object", "properties": {
        "id": {"type": "integer"}, "prompt_en": S, "characters": SA, "location": S, "mood": S, "camera": S,
        "time": {"type": "string", "enum": TIMES_OF_DAY}, "layout": S},
        "required": ["id", "prompt_en"]}}},
    "required": ["shots"],
}


def src_text(g: dict) -> str:
    """Narration in the source language (the Vietnamese text kept when the script was translated)."""
    return g.get("src_text") or g.get("text") or g.get("orig_text") or ""


def _ts(t: float) -> str:
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def _bible(story: dict) -> str:
    chars = "\n".join(f"- {c['name']} ({c.get('role', '')}): {c.get('look_en', '')}" for c in story.get("characters", []))
    locs = "\n".join(f"- {l['name']}: {l.get('look_en', '')}" for l in story.get("locations", []))
    return f"CHARACTERS:\n{chars}\nLOCATIONS:\n{locs}"


# ------------------------------------------------------------ story
def analyze_story(llm: LLM, proj: dict, job_dir: Path, use_images: bool, ctx: TaskCtx) -> dict:
    m = proj.get("meta", {})
    lines = "\n".join(f"[{_ts(s['start'])}] {s['orig_text']}" for s in proj["segments"])
    chapters = "\n".join(f"{_ts(c['start'])} {c['title']}" for c in m.get("chapters") or []) or "(không có)"
    system = ("Bạn là biên tập viên kịch bản và đạo diễn hình ảnh cho kênh YouTube truyện kể tiếng Việt. "
              "Bạn phân tích video gốc để đội sản xuất làm một phiên bản mới với đồ họa và giọng đọc mới. "
              "Trả lời các trường mô tả bằng tiếng Việt; các trường *_en bằng tiếng Anh, cụ thể, dùng được làm prompt vẽ.")
    text = f"""TIÊU ĐỀ: {m.get('title')}
KÊNH: {m.get('channel')} · THỜI LƯỢNG: {_ts(m.get('duration') or 0)}
CHƯƠNG GỐC:
{chapters}
MÔ TẢ GỐC (rút gọn): {(m.get('description') or '')[:1500]}

TRANSCRIPT CÓ MỐC THỜI GIAN:
{lines}

YÊU CẦU:
- logline 1 câu; summary 5–8 câu đủ mở bài → kết.
- narrator: người kể chuyện (giới tính, độ tuổi, cao độ giọng hợp truyện; speed 0.85–1.1 cho nhịp kể).
- characters: mọi nhân vật có tên/vai trò. look_en = ngoại hình cố định để vẽ nhất quán (tuổi, dáng, tóc, trang phục, dấu hiệu nhận biết).
- locations: các bối cảnh lặp lại; look_en mô tả kiến trúc, đồ vật, ánh sáng.
- beats: 6–10 nhịp truyện theo thứ tự, start = giây trên video gốc; title là tên chương MỚI ngắn gọn, hấp dẫn (không chép tên chương gốc).
- hook: vì sao 60 giây đầu giữ chân người xem. original_style: mô tả phong cách hình ảnh gốc.
- visual_style_en: đề xuất một phong cách vẽ MỚI phù hợp không khí truyện.
- title_ideas: 3 tiêu đề mới; description: mô tả YouTube mới (2–3 đoạn, có dòng 'truyện hư cấu'); tags: 10–15 thẻ.
- suggestions: 4–6 gợi ý để bản làm lại mượt và cuốn hơn (nhịp, cắt cảnh, giọng, nhạc)."""
    content: list | str = text
    if use_images and llm.vision and proj.get("shots"):
        shots = proj["shots"]
        cands, seen = [], set()
        for i in range(12):  # evenly spaced, skipping repeats of the same background
            sh_ = shots[int(i * (len(shots) - 1) / 11)]
            if sh_.get("group") not in seen:
                seen.add(sh_.get("group"))
                cands.append(sh_)
        picks = [cands[round(i * (len(cands) - 1) / 5)] for i in range(6)] if len(cands) > 6 else cands
        content = [{"type": "text", "text": text + "\n\nKèm 6 khung hình mẫu của video gốc (theo thứ tự thời gian):"}]
        content += [image_part(job_dir / p["clean"], 448) for p in picks]

    def check(o):
        if not o.get("beats") or not o.get("characters"):
            raise ValueError("thiếu beats/characters")

    ctx.log(f"AI: phân tích truyện ({len(proj['segments'])} câu)…")
    story = llm.structured([{"role": "system", "content": system}, {"role": "user", "content": content}],
                           "submit_story_analysis", STORY_SCHEMA, "Kết quả phân tích truyện", effort="high", check=check)
    story["beats"] = sorted([b for b in story.get("beats", []) if isinstance(b.get("start"), (int, float))],
                            key=lambda b: b["start"])
    return story


# ------------------------------------------------------------ script cleanup
def clean_script(llm: LLM, proj: dict, story: dict | None, ctx: TaskCtx, batch: int = 40,
                 progress=(0.0, 1.0)) -> tuple[list[dict], int]:
    segs = proj["segments"]
    names = ", ".join(c["name"] for c in (story or {}).get("characters", [])) or "(chưa rõ)"
    summary = (story or {}).get("summary", "")
    system = ("Bạn là biên tập viên phụ đề tiếng Việt. Transcript lấy từ nhận dạng giọng nói tự động nên có lỗi. "
              "Nhiệm vụ: sửa lỗi nhận dạng (từ nghe nhầm, sai chính tả, viết hoa tên riêng) và đặt dấu câu để đọc "
              "lên tự nhiên. TUYỆT ĐỐI không viết lại, không thêm bớt ý, không gộp hay tách câu, giữ nguyên id và "
              "giữ chữ số. speaker = 'narrator' nếu là lời kể; tên nhân vật nếu cả câu là lời thoại trực tiếp của "
              "người đó; 'mixed' nếu vừa kể vừa thoại.")
    batches = [segs[i:i + batch] for i in range(0, len(segs), batch)]
    out: dict[int, dict] = {}
    rejected = 0

    def run(b):
        prev = [s for s in segs if s["id"] < b[0]["id"]][-3:]
        ctx_lines = "\n".join(f"(trước) {s['orig_text']}" for s in prev)
        items = "\n".join(json.dumps({"id": s["id"], "text": s["orig_text"]}, ensure_ascii=False) for s in b)
        user = (f"Tóm tắt truyện: {summary}\nTên nhân vật: {names}\n\nNgữ cảnh trước đó:\n{ctx_lines or '(đầu truyện)'}"
                f"\n\nCác câu cần sửa (JSON mỗi dòng):\n{items}\n\nTrả về đủ {len(b)} câu.")
        ids = {s["id"] for s in b}

        def check(o):
            got = {int(x["id"]) for x in o.get("lines", []) if "id" in x}
            if len(got & ids) < len(ids) * 0.9:
                raise ValueError("thiếu câu")

        return llm.structured([{"role": "system", "content": system}, {"role": "user", "content": user}],
                              "submit_lines", SCRIPT_SCHEMA, "Các câu đã sửa", effort="low", temperature=0.1,
                              check=check)

    done = 0
    with ThreadPoolExecutor(4) as ex:
        futs = [ex.submit(run, b) for b in batches]
        for f in as_completed(futs):
            ctx.check()
            for x in f.result().get("lines", []):
                try:
                    out[int(x["id"])] = x
                except (KeyError, ValueError, TypeError):
                    pass
            done += 1
            a, b = progress
            ctx.progress(a + (b - a) * done / len(batches), f"AI sửa kịch bản {done}/{len(batches)} lô")

    by_id = {s["id"]: s for s in segs}
    results = []
    for sid, x in out.items():
        s = by_id.get(sid)
        if not s:
            continue
        new = re.sub(r"\s+", " ", str(x.get("text") or "")).strip()
        ratio = difflib.SequenceMatcher(None, s["orig_text"].lower(), new.lower()).ratio()
        if not new or ratio < 0.72:  # the model rewrote instead of correcting → keep original
            rejected += 1
            new = s["orig_text"]
        results.append({"id": sid, "text": new, "speaker": str(x.get("speaker") or "narrator").strip()})
    return results, rejected


# ------------------------------------------------------------ shot prompts ("image reading")
def pack_batches(shots: list[dict], with_img: bool, max_img: int = 8, max_shots: int = 16,
                 text_shots: int = 28) -> list[list[dict]]:
    """Consecutive shots per request. With pictures a batch holds at most `max_img` DISTINCT
    pictures (shots of the same similar-frame group share one), so repeated backgrounds no
    longer cost an image each; without pictures batches are simply larger."""
    if not with_img:
        return [shots[i:i + text_shots] for i in range(0, len(shots), text_shots)]
    batches, cur, groups = [], [], set()
    for s in shots:
        g = s.get("group", ("s", s["id"]))
        if cur and (len(cur) >= max_shots or (g not in groups and len(groups) >= max_img)):
            batches.append(cur)
            cur, groups = [], set()
        cur.append(s)
        groups.add(g)
    if cur:
        batches.append(cur)
    return batches


def shot_prompts(llm: LLM, proj: dict, story: dict | None, job_dir: Path, use_images: bool, ctx: TaskCtx,
                 progress=(0.0, 1.0), only: set[int] | None = None) -> list[dict]:
    shots = [s for s in proj["shots"] if only is None or s["id"] in only]
    segs = proj["segments"]
    with_img = use_images and llm.vision
    bible = _bible(story or {})
    system = ("You are a storyboard artist. For each shot write ONE English scene description for an image model: "
              "who is visible (use the exact character looks from the bible, keep them consistent), where, what they "
              "are doing, emotion, lighting, camera framing. Describe CONTENT only — never mention an art style, "
              "text, subtitles, logos or watermarks. 35–70 words per shot. Also give time of day and a short "
              "'layout' (where the main subjects and objects sit in the frame: left/centre/right, foreground/back). "
              "Each shot lists the measured light level and dominant colours of the original frame; use them for "
              "lighting and time of day.")
    if story:
        system += f"\n\nSTORY: {story.get('logline', '')}\n{bible}"

    def text_for(s):
        parts = [src_text(g) for g in segs if g["end"] > s["start"] + 0.15 and g["start"] < s["end"] - 0.15]
        return " ".join(parts) or "(no narration – music/transition)"

    def run(b, images: bool):
        content: list = [{"type": "text", "text": "Shots in order (Vietnamese narration heard during each shot):"}]
        first_of: dict = {}
        n_img = 0
        for s in b:
            look = look_text(s.get("look"))
            line = f"\nSHOT {s['id']} [{_ts(s['start'])}–{_ts(s['end'])}]: {text_for(s)}" + (f"\n  ({look})" if look else "")
            g = s.get("group", ("s", s["id"]))
            if images and g in first_of:
                line += f"\n  (same picture as SHOT {first_of[g]})"
            content.append({"type": "text", "text": line})
            if images and g not in first_of:
                first_of[g] = s["id"]
                try:
                    content.append(image_part(job_dir / s["clean"], 384))
                    n_img += 1
                except (OSError, ValueError):
                    pass
        ids = {s["id"] for s in b}

        def check(o):
            got = {int(x["id"]) for x in o.get("shots", []) if "id" in x}
            if len(got & ids) < len(ids) * 0.8:
                raise ValueError("thiếu shot")

        msgs = [{"role": "system", "content": system},
                {"role": "user", "content": content if n_img else "\n".join(p["text"] for p in content)}]
        return llm.structured(msgs, "submit_shot_prompts", PROMPT_SCHEMA, "Scene description per shot",
                              effort="low", temperature=0.4, check=check)

    got: dict[int, dict] = {}
    want = {s["id"] for s in shots}

    def collect(res):
        for x in res.get("shots", []):
            try:
                sid = int(x["id"])
            except (KeyError, TypeError, ValueError):
                continue
            if sid in want and (x.get("prompt_en") or "").strip():
                got[sid] = x

    batches = pack_batches(shots, with_img)
    n_pics = len({s.get("group", ("s", s["id"])) for s in shots}) if with_img else 0
    ctx.log(f"AI đọc ảnh: {len(shots)} cảnh → {len(batches)} lượt gọi" + (f", {n_pics} ảnh (gộp cảnh giống nhau)" if with_img else ", chỉ dùng chữ + bảng màu"))
    a, z = progress
    done = 0
    with ThreadPoolExecutor(4) as ex:
        futs = [ex.submit(run, b, with_img) for b in batches]
        for f in as_completed(futs):
            ctx.check()
            try:
                collect(f.result())
            except Exception as e:  # noqa: BLE001 - one bad batch must not lose the others
                ctx.log(f"Một lô mô tả cảnh lỗi: {e}")
            done += 1
            ctx.progress(a + (z - a) * 0.9 * done / len(batches), f"AI viết prompt cảnh {done}/{len(batches)} lô")

    missing = [s for s in shots if s["id"] not in got]
    if missing and len(missing) < len(shots):  # second pass for shots the model skipped, smaller batches
        ctx.log(f"Viết bù {len(missing)} cảnh AI bỏ sót")
        with ThreadPoolExecutor(4) as ex:
            for f in as_completed([ex.submit(run, b, with_img) for b in pack_batches(missing, with_img, 4, 6, 10)]):
                ctx.check()
                try:
                    collect(f.result())
                except Exception as e:  # noqa: BLE001
                    ctx.log(f"Viết bù lỗi: {e}")
    elif missing:
        raise RuntimeError("AI không viết được mô tả cảnh nào")
    ctx.progress(z, f"AI viết prompt cảnh: {len(got)}/{len(shots)}")
    return list(got.values())


# ------------------------------------------------------------ voice
def voice_suggestion(story: dict) -> dict:
    n = story.get("narrator") or {}
    parts = [n.get("gender"), n.get("age"), n.get("pitch")]
    instruct = ", ".join(p for p in parts if p in ("male", "female") or p in AGES or p in PITCHES)
    try:
        speed = round(min(max(float(n.get("speed") or 0.95), 0.85), 1.1), 2)
    except (TypeError, ValueError):
        speed = 0.95
    return {"instruct": instruct or "male, middle-aged, low pitch", "speed": speed,
            "who": n.get("name") or "", "notes": n.get("notes") or ""}
