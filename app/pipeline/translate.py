"""Translate the remake into another language (Thai first) with the analysis LLM — DeepSeek on
OpenCode Go by default, or the model set in Cài đặt → "Model dịch".

What is translated
  kit     character names (one consistent spelling), chapter titles, title ideas, YouTube
          description and tags — first, so the script batches share the same names
  script  every narration line, written as natural spoken narration for a voice-over

Storage (nothing Vietnamese is lost, switching language back and forth is free):
  segment["src_text"]   the Vietnamese line the translation was made from
  segment["tr"][lang]   the translated line (also edited when the user edits the line)
  segment["text"]       the line used for voice, subtitles and script.txt = tr[lang] or src_text
  proj["lang"]          language of the new video ("vi" = untouched)
  proj["translation"]   {lang: {model, names, beats, title_ideas, description, tags, kicker, updated}}
"""
from __future__ import annotations

import json
import re
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed

from ..core import TaskCtx

# code → (Vietnamese label for the UI, English name for prompts, OmniVoice language code)
LANGS = {
    "vi": ("Tiếng Việt (giữ nguyên)", "Vietnamese", "vi"),
    "th": ("Tiếng Thái", "Thai", "th"),
    "en": ("Tiếng Anh", "English", "en"),
}
KICKER = {"vi": "PHẦN", "th": "ตอนที่", "en": "PART"}
SAMPLES = {
    "vi": "Người già ở quê tôi tin rằng người chết sẽ đầu thai.",
    "th": "คนเฒ่าคนแก่ในหมู่บ้านของผมเชื่อว่า คนตายแล้วจะได้ไปเกิดใหม่",
    "en": "The old folks in my village believe that the dead are born again.",
}
SCRIPT_RX = {"th": re.compile(r"[฀-๿]")}
NOTES = {
    "th": ("Write the everyday spoken Thai of a Thai storytelling channel (ภาษาพูดที่เป็นธรรมชาติ, not formal "
           "written Thai). Narrator pronoun: {pron}. Turn Vietnamese kinship words into natural Thai ones "
           "(bà nội → ย่า, bà ngoại → ยาย, ông nội → ปู่, ông ngoại → ตา, chú/bác → ลุง/อา, cô/dì → ป้า/น้า, "
           "anh/chị → พี่, em → น้อง). Write Vietnamese names in Thai script exactly as in the glossary. Thai has no "
           "full stops: separate phrases and sentences with a single space, never put spaces between every word. "
           "Write numbers in Thai words."),
    "en": "Write natural spoken English for a storytelling voice-over. Keep Vietnamese names as in the glossary.",
}

S = {"type": "string"}
LINES_SCHEMA = {
    "type": "object",
    "properties": {"lines": {"type": "array", "items": {"type": "object", "properties": {
        "id": {"type": "integer"}, "text": S}, "required": ["id", "text"]}}},
    "required": ["lines"],
}
KIT_SCHEMA = {
    "type": "object",
    "properties": {
        "names": {"type": "array", "items": {"type": "object", "properties": {"src": S, "dst": S}, "required": ["src", "dst"]}},
        "beats": {"type": "array", "items": S},
        "title_ideas": {"type": "array", "items": S},
        "description": S,
        "tags": {"type": "array", "items": S},
    },
    "required": ["names", "beats", "title_ideas", "description", "tags"],
}


def lang_name(code: str) -> str:
    return LANGS.get(code, (code, code, code))[1]


def lang_label(code: str) -> str:
    """Vietnamese name for logs and messages, e.g. "tiếng Thái"."""
    label = LANGS.get(code, (code,))[0].split(" (")[0]
    return label[:1].lower() + label[1:]


def voice_lang(code: str) -> str:
    return LANGS.get(code, (code, code, code))[2]


def localized(proj: dict) -> dict:
    """Translated names / chapter titles / YouTube kit for the current language, {} for Vietnamese."""
    lang = proj.get("lang") or "vi"
    if lang == "vi":
        return {}
    tr = ((proj.get("translation") or {}).get(lang)) or {}
    return {**tr, "lang": lang, "kicker": tr.get("kicker") or KICKER.get(lang, "")}


def _script_ok(text: str, lang: str) -> bool:
    rx = SCRIPT_RX.get(lang)
    if not text.strip():
        return False
    if not rx:
        return True
    letters = [c for c in text if unicodedata.category(c).startswith("L")]
    return bool(letters) and sum(1 for c in letters if rx.match(c)) / len(letters) >= 0.6


def _speakers(segs: list[dict]) -> list[str]:
    seen = []
    for s in segs:
        sp = (s.get("speaker") or "").strip()
        if sp and sp not in ("narrator", "mixed") and sp not in seen:
            seen.append(sp)
    return seen


# ---------------------------------------------------------------- kit (names, chapters, YouTube)
def translate_kit(llm, proj: dict, lang: str, ctx: TaskCtx) -> dict:
    story = (proj.get("ai") or {}).get("story") or {}
    target = lang_name(lang)
    names = [c.get("name") for c in story.get("characters") or [] if c.get("name")]
    for sp in _speakers(proj.get("segments") or []):
        if sp not in names:
            names.append(sp)
    for c in ((proj.get("hv") or {}).get("cast") or {}).values():
        if c.get("name") and c["name"] not in names:
            names.append(c["name"])
    beats = [b.get("title", "") for b in story.get("beats") or []]
    src = {
        "story": f"{story.get('logline', '')}\n{story.get('summary', '')}".strip() or (proj.get("meta") or {}).get("title", ""),
        "names": names, "chapter_titles": beats, "title_ideas": story.get("title_ideas") or [(proj.get("meta") or {}).get("title", "")],
        "description": story.get("description") or "", "tags": story.get("tags") or [],
    }
    system = (f"You localise Vietnamese YouTube storytelling videos (folk tales, ghost stories) for a {target} audience. "
              f"Translate into natural, catchy {target} that {target} viewers would click and search for; never "
              f"word-for-word. Keep the story facts.")
    user = f"""SOURCE (Vietnamese, JSON):
{json.dumps(src, ensure_ascii=False, indent=1)}

Return:
- names: one entry per source name, src = the exact Vietnamese name, dst = how it is written in {target}
  ({'Thai script transliteration that sounds like the Vietnamese name; for kinship titles like "Bà", "Ông", "Chú" use the natural Thai kinship word' if lang == 'th' else 'keep Vietnamese names, translate kinship titles'}).
- beats: the chapter titles translated, same order and count as chapter_titles, short and gripping.
- title_ideas: 3 YouTube titles in {target} (curiosity, not clickbait lies).
- description: the YouTube description in {target} (2–3 short paragraphs, keep the line saying the story is fiction).
- tags: 10–15 {target} search tags people would really type."""

    def check(o):
        if len(o.get("beats") or []) < len(beats) * 0.8:
            raise ValueError("thiếu tên chương")

    ctx.log(f"AI dịch tên nhân vật, chương và bộ YouTube sang {lang_label(lang)}…")
    res = llm.structured([{"role": "system", "content": system}, {"role": "user", "content": user}],
                         "submit_localisation", KIT_SCHEMA, "Localised names and publishing kit",
                         effort="low", temperature=0.5, check=check)
    name_map = {}
    for x in res.get("names") or []:
        if isinstance(x, dict) and x.get("src") and x.get("dst"):
            name_map[str(x["src"]).strip()] = str(x["dst"]).strip()
    out_beats = [str(b) for b in res.get("beats") or []][: len(beats)]
    out_beats += beats[len(out_beats):]
    return {"names": name_map, "beats": out_beats, "title_ideas": [str(t) for t in res.get("title_ideas") or []][:5],
            "description": str(res.get("description") or ""), "tags": [str(t) for t in res.get("tags") or []][:20],
            "kicker": KICKER.get(lang, "")}


# ---------------------------------------------------------------- script
def translate_lines(llm, proj: dict, lang: str, names: dict, ctx: TaskCtx, progress=(0.1, 0.95),
                    batch: int = 30, only: set[int] | None = None) -> dict[int, str]:
    segs = [s for s in proj["segments"] if (s.get("src_text") or s.get("text") or "").strip()]
    if only is not None:
        segs = [s for s in segs if s["id"] in only]
    story = (proj.get("ai") or {}).get("story") or {}
    target = lang_name(lang)
    narrator = (story.get("narrator") or {}).get("gender")
    pron = "ผม" if narrator != "female" else "ฉัน"
    note = NOTES.get(lang, "").format(pron=pron)
    glossary = "\n".join(f"- {k} → {v}" for k, v in names.items()) or "(none)"
    system = (f"You are the {target} translator and voice-over writer of a {target} YouTube storytelling channel. "
              f"Translate each Vietnamese narration line into vivid, natural spoken {target} that a narrator reads "
              f"aloud: same meaning, emotion and suspense, nothing added or dropped, one output line per input id "
              f"(never merge or split lines). Keep each line about as long to say as the original, because the "
              f"voice must fit the same picture. Dialogue stays dialogue, in the speaker's voice. {note}\n\n"
              f"STORY: {story.get('logline') or story.get('summary') or ''}\nGLOSSARY (use exactly):\n{glossary}")
    all_segs = proj["segments"]
    pos = {s["id"]: i for i, s in enumerate(all_segs)}

    def src(s):
        return (s.get("src_text") or s.get("text") or "").strip()

    def run(b):
        i0 = pos[b[0]["id"]]
        before = "\n".join(f"(before) {src(s)}" for s in all_segs[max(0, i0 - 3):i0])
        items = "\n".join(json.dumps({"id": s["id"], "text": src(s),
                                      **({"speaker": s["speaker"]} if s.get("speaker") not in (None, "", "narrator") else {})},
                                     ensure_ascii=False) for s in b)
        user = f"Context:\n{before or '(story start)'}\n\nLines to translate (JSON per line):\n{items}\n\nReturn all {len(b)} lines in {target}."
        ids = {s["id"] for s in b}

        def check(o):
            good = {int(x["id"]) for x in o.get("lines", []) if "id" in x and _script_ok(str(x.get("text") or ""), lang)}
            if len(good & ids) < len(ids) * 0.9:
                raise ValueError(f"thiếu câu hoặc chưa dịch sang {target}")

        return llm.structured([{"role": "system", "content": system}, {"role": "user", "content": user}],
                              "submit_translation", LINES_SCHEMA, f"Lines translated into {target}",
                              effort="low", temperature=0.4, check=check)

    out: dict[int, str] = {}
    want = {s["id"] for s in segs}

    def collect(res):
        for x in res.get("lines", []):
            try:
                sid = int(x["id"])
            except (KeyError, TypeError, ValueError):
                continue
            t = re.sub(r"\s+", " ", str(x.get("text") or "")).strip()
            if sid in want and _script_ok(t, lang):
                out[sid] = t

    a, z = progress
    batches = [segs[i:i + batch] for i in range(0, len(segs), batch)]
    done = 0
    with ThreadPoolExecutor(4) as ex:
        futs = [ex.submit(run, b) for b in batches]
        for f in as_completed(futs):
            ctx.check()
            try:
                collect(f.result())
            except Exception as e:  # noqa: BLE001 - keep the other batches
                ctx.log(f"Một lô dịch lỗi: {e}")
            done += 1
            ctx.progress(a + (z - a) * 0.85 * done / max(1, len(batches)), f"AI dịch lời kể {done}/{len(batches)} lô")
    missing = [s for s in segs if s["id"] not in out]
    if missing and out:
        ctx.log(f"Dịch bù {len(missing)} câu còn thiếu")
        with ThreadPoolExecutor(4) as ex:
            for f in as_completed([ex.submit(run, missing[i:i + 8]) for i in range(0, len(missing), 8)]):
                ctx.check()
                try:
                    collect(f.result())
                except Exception as e:  # noqa: BLE001
                    ctx.log(f"Dịch bù lỗi: {e}")
    elif missing:
        raise RuntimeError(f"AI không dịch được câu nào sang {lang_label(lang)}")
    return out


# ---------------------------------------------------------------- apply / switch
def apply_lang(proj: dict, lang: str) -> int:
    """Point segment["text"] at the given language. Returns how many lines have no translation."""
    missing = 0
    for s in proj["segments"]:
        if "src_text" not in s:
            s["src_text"] = s.get("text") or ""
        if lang == "vi":
            s["text"] = s["src_text"]
            continue
        t = (s.get("tr") or {}).get(lang)
        if t:
            s["text"] = t
        elif s["src_text"].strip():
            missing += 1
            s["text"] = s["src_text"]
    proj["lang"] = lang
    proj.setdefault("voice", {})["language"] = voice_lang(lang)
    return missing


def run(job, ctx: TaskCtx, llm, lang: str, opts: dict) -> dict:
    """Translate the project into `lang` and switch the new video to it."""
    if lang not in LANGS or lang == "vi":
        raise RuntimeError("Ngôn ngữ dịch không hỗ trợ")
    target = lang_label(lang)
    t0 = time.time()
    proj = job.load()
    if not proj.get("segments"):
        raise RuntimeError("Chưa có lời kể để dịch")
    for s in proj["segments"]:  # the Vietnamese source = current text, unless we already switched away from it
        if "src_text" not in s or (proj.get("lang") or "vi") == "vi":
            s["src_text"] = s.get("text") or ""
    only_missing = bool(opts.get("only_missing"))
    kit = ((proj.get("translation") or {}).get(lang)) if only_missing else None
    if not kit or not kit.get("names") and not kit.get("beats"):
        ctx.progress(0.03, f"AI dịch tên nhân vật và bộ YouTube sang {target}…")
        try:
            kit = translate_kit(llm, proj, lang, ctx)
        except Exception as e:  # noqa: BLE001 - the script still gets translated
            ctx.log(f"Dịch bộ YouTube lỗi ({e}) → vẫn dịch lời kể")
            kit = {"names": {}, "beats": [], "title_ideas": [], "description": "", "tags": [], "kicker": KICKER.get(lang, "")}
    only = {s["id"] for s in proj["segments"] if not (s.get("tr") or {}).get(lang)} if only_missing else None
    ctx.log(f"AI ({llm.model}) dịch {len(only) if only is not None else len(proj['segments'])} câu lời kể sang {target}…")
    lines = translate_lines(llm, proj, lang, kit.get("names") or {}, ctx, progress=(0.1, 0.96), only=only)

    def upd(p):
        was_vi = (p.get("lang") or "vi") == "vi"
        for s in p["segments"]:
            if was_vi or "src_text" not in s:  # Vietnamese edits made since the last translation are the new source
                s["src_text"] = s.get("text") or ""
            if s["id"] in lines:
                s.setdefault("tr", {})[lang] = lines[s["id"]]
        p.setdefault("translation", {})[lang] = {**kit, "model": llm.model, "lines": len(lines), "updated": time.time()}
        missing = apply_lang(p, lang)
        p["translation"][lang]["missing"] = missing

    job.mutate(upd)
    missing = ((job.load().get("translation") or {}).get(lang) or {}).get("missing", 0)
    ctx.log(f"Đã dịch {len(lines)} câu sang {target} sau {time.time() - t0:.0f}s"
            + (f" · {missing} câu chưa dịch được (giữ tiếng Việt, bấm 'Dịch câu còn thiếu')" if missing else ""))
    return {"lines": len(lines), "missing": missing}
