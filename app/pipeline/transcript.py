"""Turn YouTube VTT (word-timed auto captions or plain cues) or Whisper output into
sentence-level segments with timestamps."""
from __future__ import annotations

import html
import re
from pathlib import Path

TS = re.compile(r"(\d+):(\d{2}):(\d{2})\.(\d{3})")
CUE = re.compile(r"^\s*(\d+:\d{2}:\d{2}\.\d{3})\s+-->\s+(\d+:\d{2}:\d{2}\.\d{3})")
INLINE_TS = re.compile(r"<(\d+:\d{2}:\d{2}\.\d{3})>")
TAG = re.compile(r"</?[^>]+>")
SENT_END = ("." , "?", "!", "…", "?\"", ".\"", "!\"", ".”", "?”", "!”")


def _sec(stamp: str) -> float:
    h, m, s, ms = map(int, TS.match(stamp).groups())
    return h * 3600 + m * 60 + s + ms / 1000


def parse_vtt(path: Path) -> list[dict]:
    """Return chunks [{start, end, text}]; word-level when the VTT carries inline timings."""
    text = Path(path).read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    # Group lines by cue header. (Auto captions put a whitespace-only line between the
    # timing line and the text, so splitting on blank lines would orphan the text.)
    raw_cues: list[tuple[float, float, list[str]]] = []
    for line in text.split("\n"):
        m = CUE.match(line)
        if m:
            raw_cues.append((_sec(m.group(1)), _sec(m.group(2)), []))
        elif raw_cues and line.strip() and not line.strip().isdigit():
            raw_cues[-1][2].append(line)
    words: list[list] = []  # [start, end, word]
    cues: list[dict] = []
    for c_start, c_end, payload in raw_cues:
        timed = [l for l in payload if INLINE_TS.search(l)]
        if timed:
            for line in timed:
                parts = INLINE_TS.split(line)
                t = c_start
                for i, part in enumerate(parts):
                    if i % 2 == 1:
                        t = _sec(part)
                        continue
                    for w in TAG.sub("", part).split():
                        words.append([t, c_end, w])
        elif payload:
            cues.append({"start": c_start, "end": c_end, "text": TAG.sub("", " ".join(payload)).strip()})

    if words:
        words.sort(key=lambda w: w[0])
        for i in range(len(words) - 1):
            words[i][1] = min(words[i + 1][0], words[i][0] + 1.2)
        words[-1][1] = max(words[-1][1], words[-1][0] + 0.3)
        return [{"start": a, "end": b, "text": w} for a, b, w in words]

    # plain cues: rolling captions repeat the previous line → drop repeated prefix
    out, last = [], ""
    for c in cues:
        t = c["text"]
        if t == last:
            continue
        if last and t.startswith(last):
            t = t[len(last):].strip()
        last = c["text"]
        if t:
            out.append({**c, "text": t})
    return out


def _clean_tokens(chunks: list[dict]) -> list[dict]:
    """Unescape, drop [music] style tags and '>>' speaker-change markers."""
    out, in_tag = [], False
    for c in chunks:
        t = html.unescape(c["text"]).replace(">>", " ").strip()
        # bracket tags may span tokens: "[âm" "nhạc]"
        kept = []
        for tok in t.split():
            if tok.startswith("[") and not in_tag:
                in_tag = not tok.endswith("]")
                continue
            if in_tag:
                if tok.endswith("]"):
                    in_tag = False
                continue
            kept.append(tok)
        t = " ".join(kept)
        if t:
            out.append({**c, "text": t})
    return out


def to_segments(chunks: list[dict], max_words: int = 30, max_gap: float = 1.5) -> list[dict]:
    chunks = _clean_tokens(chunks)
    segs: list[dict] = []
    cur: list[dict] = []

    def flush():
        if cur:
            segs.append({
                "start": round(cur[0]["start"], 3),
                "end": round(cur[-1]["end"], 3),
                "text": re.sub(r"\s+", " ", " ".join(c["text"] for c in cur)).strip(),
            })
            cur.clear()

    for c in chunks:
        if cur and c["start"] - cur[-1]["end"] > max_gap:
            flush()
        cur.append(c)
        n = sum(len(x["text"].split()) for x in cur)
        t = c["text"]
        if t.endswith(SENT_END) or n >= max_words or (t.endswith((",", ";", ":")) and n >= max_words * 0.6):
            flush()
    flush()

    # merge tiny fragments into the following sentence
    merged: list[dict] = []
    i = 0
    while i < len(segs):
        s = dict(segs[i])
        while (
            len(s["text"].split()) < 4
            and i + 1 < len(segs)
            and segs[i + 1]["start"] - s["end"] < 0.8
            and len(s["text"].split()) + len(segs[i + 1]["text"].split()) <= max_words
        ):
            i += 1
            s["text"] = s["text"] + " " + segs[i]["text"]
            s["end"] = segs[i]["end"]
        merged.append(s)
        i += 1

    return [
        {"id": i, "start": s["start"], "end": s["end"], "orig_text": s["text"], "text": s["text"]}
        for i, s in enumerate(merged)
    ]


def whisper_chunks(audio_path: Path, model_name: str, lang: str | None, ctx=None) -> list[dict]:
    """Fallback ASR with transformers' Whisper pipeline (slow on CPU)."""
    import torch
    from transformers import pipeline

    if ctx:
        ctx.log(f"Tải Whisper {model_name} (lần đầu sẽ lâu)…")
    dev = 0 if torch.cuda.is_available() and torch.cuda.get_device_properties(0).total_memory > 5e9 else -1
    asr = pipeline(
        "automatic-speech-recognition",
        model=model_name,
        device=dev,
        dtype=torch.float16 if dev == 0 else torch.float32,
    )
    if ctx:
        ctx.log("Đang nhận dạng giọng nói…")
    kw = {"task": "transcribe"}
    if lang and lang != "auto":
        kw["language"] = lang
    res = asr(str(audio_path), chunk_length_s=30, batch_size=4, return_timestamps=True, generate_kwargs=kw)
    out = []
    for ch in res.get("chunks", []):
        a, b = ch["timestamp"]
        if a is None:
            continue
        out.append({"start": float(a), "end": float(b if b is not None else a + 2), "text": ch["text"].strip()})
    return out


def to_srt(segs: list[dict], key_start="start", key_end="end", key_text="text") -> str:
    def fmt(t):
        ms = int(round(t * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"

    rows = []
    for i, s in enumerate([s for s in segs if s.get(key_text)], 1):
        rows.append(f"{i}\n{fmt(s[key_start])} --> {fmt(s[key_end])}\n{s[key_text]}\n")
    return "\n".join(rows)
