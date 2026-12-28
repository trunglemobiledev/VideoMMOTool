"""Sinh phụ đề ASS karaoke TIẾNG THÁI (chữ sáng dần theo từng từ, nhãn tên nhân vật màu vàng)
từ .build/timeline.json của piper_timeline.py.

Tiếng Thái viết liền không cách chữ, nên script tách từ bằng PyThaiNLP, chia thời gian theo số âm
tiết của từng từ, và chỉ xuống dòng ở ranh giới từ (không bao giờ tách phụ âm khỏi dấu nguyên âm/
dấu thanh). Độ dài dòng tính theo ký tự HIỂN THỊ (dấu trên/dưới không chiếm bề ngang).

Chạy:
    .venv\\Scripts\\python.exe -X utf8 .claude/skills/video-truyen-ma-thai/scripts/lam_phu_de.py ^
        workspace/ten-video/.build -o workspace/ten-video/.build/subs.ass

Đoạn có "label": "ยาย" trong script.json -> nhãn vàng "| ยาย" phía trên + ngoặc kép “...”.

Burn vào video (font Kanit có sẵn trong skill):
    ffmpeg -i picture.mp4 -vf "ass=subs.ass:fontsdir=.claude/skills/video-truyen-ma-thai/assets/fonts" ...
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thai_text import syllables, vlen, words, wrap_lines  # noqa: E402

YELLOW = r"\c&H004FD5FF&"   # #ffd54f (BGR)
WHITE = r"\c&H00FFFFFF&"
FONT = "Kanit SemiBold"
TITLE_FONT = "Kanit ExtraBold"


def chunk_text(text: str, max_chars: int = 80) -> list[str]:
    """Chia câu dài thành các mảnh ≤ max_chars ký tự hiển thị, ưu tiên cắt ở khoảng trắng."""
    text = " ".join(text.split())
    if vlen(text) <= max_chars:
        return [text] if text else []
    out, cur = [], ""
    for part in text.split(" "):
        cand = (cur + " " + part).strip()
        if cur and vlen(cand) > max_chars:
            out.append(cur)
            cur = part
        else:
            cur = cand
    if cur:
        out.append(cur)
    final: list[str] = []
    for p in out:
        if vlen(p) <= max_chars + 10:
            final.append(p)
            continue
        cur = ""
        for w in words(p):
            if cur and vlen(cur + w) > max_chars:
                final.append(cur.strip())
                cur = w
            else:
                cur += w
        if cur.strip():
            final.append(cur.strip())
    return final


def _esc(s: str) -> str:
    return s.replace("{", "(").replace("}", ")").replace("\\", "/")


def karaoke_line(text: str, dur: float, quoted: bool, width: int = 40) -> str:
    """Nội dung ASS cho 1 mẩu phụ đề: \\kf theo từng TỪ tiếng Thái (thời gian theo số âm tiết).
    width = số ký tự hiển thị tối đa mỗi dòng (40 cho video ngang, ~20 cho short dọc)."""
    lines = wrap_lines(text, width, max_lines=2)
    toks_per_line = [words(line) for line in lines]
    flat = [t for toks in toks_per_line for t in toks]
    weights = [0.0 if t == " " else (syllables(t) or max(1, vlen(t) / 3)) + 0.15 for t in flat]
    total = sum(weights) or 1.0
    cs_total = max(1, int(round(dur * 100)))
    cs = [int(round(cs_total * w / total)) for w in weights]
    nz = [i for i, w in enumerate(weights) if w > 0]
    if nz:
        cs[nz[-1]] = max(1, cs[nz[-1]] + cs_total - sum(cs))
    out_lines, k = [], 0
    for toks in toks_per_line:
        pieces = []
        for t in toks:
            c = cs[k]
            k += 1
            if t == " ":
                pieces.append(" ")
            else:
                pieces.append(f"{{\\kf{max(1, c)}}}{_esc(t)}")
        out_lines.append("".join(pieces))
    body = r"\N".join(out_lines)
    if quoted:
        body = "“" + body + "”"
    return body


def ts(sec: float) -> str:
    sec = max(0.0, sec)
    return f"{int(sec // 3600)}:{int((sec % 3600) // 60):02d}:{sec % 60:05.2f}"


def main() -> int:
    ap = argparse.ArgumentParser(description="ASS karaoke subtitle generator (Thai)")
    ap.add_argument("timeline", type=Path, help=".build/timeline.json hoặc thư mục build")
    ap.add_argument("-o", "--out", type=Path, default=None)
    ap.add_argument("--font", default=FONT)
    ap.add_argument("--size", type=int, default=34, help="cỡ chữ ở 720p (1080p tự nhân)")
    ap.add_argument("--margin-v", type=int, default=46, help="cách đáy (px theo 720p)")
    ap.add_argument("--max-chars", type=int, default=80, help="tối đa ký tự hiển thị 1 mẩu (2 dòng)")
    ap.add_argument("--line-width", type=int, default=40, help="tối đa ký tự hiển thị 1 dòng")
    ap.add_argument("--width", type=int, default=1280, help="PlayResX (1920 nếu xuất 1080p)")
    ap.add_argument("--height", type=int, default=720, help="PlayResY")
    args = ap.parse_args()

    tl_path = args.timeline / "timeline.json" if args.timeline.is_dir() else args.timeline
    tl = json.loads(tl_path.read_text(encoding="utf-8"))
    out = args.out or (tl_path.parent / "subs.ass")
    k = args.height / 720.0
    size, label_size = round(args.size * k), round(args.size * 0.74 * k)
    outline, mv = round(4.4 * k, 1), round(args.margin_v * k)

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {args.width}
PlayResY: {args.height}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{args.font},{size},&H00FFFFFF,&H00A6A6A6,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,{outline},{round(1.6 * k, 1)},2,60,60,{mv},222

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    rows: list[tuple[float, float, str]] = []
    for seg in tl.get("segments", []):
        label = seg.get("label")
        quotes = bool(seg.get("quotes", True)) if label else False
        for sent in seg.get("sentences", []):
            text = sent["text"].strip()
            s0, s1 = float(sent["start"]), float(sent["end"])
            if s1 <= s0 or not text:
                continue
            chunks = chunk_text(text, args.max_chars)
            lens = [max(1, syllables(c)) for c in chunks]
            t = s0
            for ci, c in enumerate(chunks):
                cdur = (s1 - s0) * lens[ci] / sum(lens)
                body = karaoke_line(c, max(0.2, cdur - 0.02), quoted=quotes, width=args.line_width)
                if label and ci == 0:
                    body = "{" + f"{YELLOW}\\fs{label_size}" + f"}}| {_esc(str(label))}\\N" + "{" + f"{WHITE}\\fs{size}" + "}" + body
                rows.append((t, t + cdur + 0.10, body))
                t += cdur
    rows.sort(key=lambda r: r[0])
    ev = []
    for i, (a, b, body) in enumerate(rows):
        if i + 1 < len(rows):
            b = min(b, rows[i + 1][0])   # không để 2 mẩu chồng giờ (libass sẽ đẩy lệch chỗ)
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,,0,0,0,,{body}")
    out.write_text(header + "\n".join(ev) + "\n", encoding="utf-8-sig")
    print(f"OK {out} | {len(ev)} dong phu de | font={args.font} size={size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
