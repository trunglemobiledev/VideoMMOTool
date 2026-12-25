"""Sinh phụ đề ASS karaoke (chữ sáng dần theo từng chữ, nhãn tên nhân vật màu vàng)
từ .build/timeline.json của piper_timeline.py.

Chạy:
    .venv\\Scripts\\python.exe -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/lam_phu_de.py ^
        workspace/ten-video/.build -o workspace/ten-video/.build/subs.ass

Muốn phụ đề có nhãn tên nhân vật + ngoặc kép cho một đoạn trong script.json thì thêm
"label": "Bà nội" (và tuỳ chọn "quotes": false) vào đoạn đó. Ví dụ:
    {"speaker": "ba_noi", "label": "Bà nội", "text": "Sáng bữa ông mày mất..."}

Burn vào video (dùng kèm thư mục font có sẵn trong skill):
    ffmpeg -i picture.mp4 -vf "ass=subs.ass:fontsdir=.claude/skills/video-truyen-ma-hoat-hinh/assets/fonts" ...
"""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

YELLOW = r"\c&H004FD5FF&"   # #ffd54f (BGR)
WHITE = r"\c&H00FFFFFF&"
PUNCT = ".,!?;:…"


def syllable_weight(w: str) -> int:
    w = re.sub(r"[^\wÀ-ỹ]", "", w.lower())
    if not w:
        return 1
    groups = re.findall(r"[aeiouyàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ]", w)
    return max(1, len(groups)) + 0.4


def chunk_text(text: str, max_chars: int = 86) -> list[str]:
    """Chia câu dài thành các mảnh ≤ max_chars, ưu tiên cắt ở dấu phẩy / chấm giữa câu."""
    text = re.sub(r"\s+", " ", text.strip())
    if len(text) <= max_chars:
        return [text] if text else []
    # cắt theo dấu phẩy / chấm phẩy / hai chấm / chấm + khoảng trắng
    parts = re.split(r"(?<=[,;:])\s+|(?<=[.!?])\s+", text)
    parts = [p.strip() for p in parts if p.strip()]
    out: list[str] = []
    cur = ""
    for p in parts:
        cand = (cur + " " + p).strip()
        if cur and len(cand) > max_chars:
            out.append(cur)
            cur = p
        else:
            cur = cand
    if cur:
        out.append(cur)
    # mảnh nào vẫn dài quá thì cắt theo khoảng trắng cho vừa
    final: list[str] = []
    for p in out:
        while len(p) > max_chars + 12:
            cut = p.rfind(" ", 0, max_chars)
            if cut < 20:
                break
            final.append(p[:cut].strip())
            p = p[cut:].strip()
        if p:
            final.append(p)
    return final


def wrap_two_lines(text: str, width: int = 42) -> list[str]:
    if len(text) <= width:
        return [text]
    words = text.split(" ")
    total = len(text)
    best = None
    acc = 0
    for i in range(len(words) - 1):
        acc += len(words[i]) + 1
        l1 = " ".join(words[: i + 1])
        l2 = " ".join(words[i + 1:])
        if len(l1) <= width + 4 and len(l2) <= width + 4:
            score = abs(len(l1) - len(l2)) + (0 if l1[-1:] in ",.;!?" else 2.5)
            if best is None or score < best[0]:
                best = (score, [l1, l2])
    if best:
        return best[1]
    # không chia được 2 dòng cân: cắt thô ở giữa
    mid = len(words) // 2
    return [" ".join(words[:mid]), " ".join(words[mid:])]


def karaoke_line(text: str, dur: float, quoted: bool, width: int = 42) -> str:
    """Trả về nội dung ASS cho một mẩu phụ đề: chữ karaoke \\kf theo từng từ.
    width = số ký tự tối đa mỗi dòng (42 cho video ngang, ~24 cho short dọc)."""
    words = text.split(" ")
    weights = [syllable_weight(w) for w in words]
    total = sum(weights) or 1.0
    # chia thời lượng thành centisecond, bù sai số vào từ cuối
    cs_total = max(1, int(round(dur * 100)))
    cs = [max(1, int(round(cs_total * w / total))) for w in weights]
    diff = cs_total - sum(cs)
    if cs:
        cs[-1] = max(1, cs[-1] + diff)
    lines = wrap_two_lines(text, width)
    # căn thời gian theo ký tự để từ đầu dòng 2 nối tiếp dòng 1
    out_lines: list[str] = []
    for li, line in enumerate(lines):
        lw = line.split(" ")
        # lấy đúng phần cs tương ứng
        start_idx = sum(len(x.split(" ")) for x in lines[:li])
        seg = cs[start_idx:start_idx + len(lw)]
        if not seg:
            seg = [1] * len(lw)
        pieces = []
        for i, (w, c) in enumerate(zip(lw, seg)):
            # dấu câu dính theo từ đứng trước; \kf áp lên cả cụm
            pieces.append(f"{{\\kf{c}}}{w}")
        out_lines.append(" ".join(pieces))
    body = r"\N".join(out_lines)
    if quoted:
        body = "“" + body + "”"
    return body


def ts(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def main() -> int:
    ap = argparse.ArgumentParser(description="ASS karaoke subtitle generator")
    ap.add_argument("timeline", type=Path, help=".build/timeline.json hoặc thư mục build")
    ap.add_argument("-o", "--out", type=Path, default=None)
    ap.add_argument("--font", default="Be Vietnam Pro ExtraBold")
    ap.add_argument("--size", type=int, default=34, help="cỡ chữ ở 720p (1080p dùng ~48)")
    ap.add_argument("--margin-v", type=int, default=52, help="cách đáy (px theo PlayRes 720p)")
    ap.add_argument("--max-chars", type=int, default=86)
    ap.add_argument("--width", type=int, default=1280, help="PlayResX (dùng 1920 nếu xuất 1080p)")
    ap.add_argument("--height", type=int, default=720, help="PlayResY")
    args = ap.parse_args()

    tl_path = args.timeline / "timeline.json" if args.timeline.is_dir() else args.timeline
    tl = json.loads(tl_path.read_text(encoding="utf-8"))
    out = args.out or (tl_path.parent / "subs.ass")
    scale = args.height / 720.0
    size = round(args.size * scale)
    label_size = round(args.size * 0.74 * scale)
    outline = round(4.6 * scale * 10) / 10
    mv = round(args.margin_v * scale)

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {args.width}
PlayResY: {args.height}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{args.font},{size},&H00FFFFFF,&H00A6A6A6,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,{outline},{round(1.6*scale,1)},2,60,60,{mv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    rows: list[str] = []
    for seg in tl.get("segments", []):
        label = seg.get("label")
        quotes = bool(seg.get("quotes", True)) if label else False
        for sent in seg.get("sentences", []):
            text = sent["text"].strip()
            s0, s1 = float(sent["start"]), float(sent["end"])
            if s1 <= s0:
                continue
            chunks = chunk_text(text, args.max_chars)
            lens = [max(1, len(c)) for c in chunks]
            tot = sum(lens)
            t = s0
            for ci, c in enumerate(chunks):
                cdur = (s1 - s0) * lens[ci] / tot
                c_start, c_end = t, t + cdur
                t = c_end
                body = karaoke_line(c.strip(), max(0.2, cdur - 0.02), quoted=quotes)
                if label and ci == 0:
                    safe = str(label).replace("{", "(").replace("}", ")")
                    body = "{" + f"{YELLOW}\\fs{label_size}" + f"}}| {safe}\\N" + "{" + f"{WHITE}\\fs{size}" + "}" + body
                # kéo dài hiển thị thêm 0.12s cho dễ đọc, tránh chồng mẩu sau
                disp_end = c_end + 0.10
                rows.append(f"Dialogue: 0,{ts(c_start)},{ts(disp_end)},Sub,,0,0,0,,{body}")
    out.write_text(header + "\n".join(rows) + "\n", encoding="utf-8-sig")
    print(f"OK {out} | {len(rows)} dong phu de | font={args.font} size={size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
