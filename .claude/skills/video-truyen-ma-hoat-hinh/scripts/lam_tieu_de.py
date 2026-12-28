"""Sinh titles.ass (tiêu đề + địa danh + kicker tên kênh Bách Quỷ Dạ Hành) cho đầu video.

Chạy:
    .venv\\Scripts\\python.exe -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/lam_tieu_de.py ^
        workspace/ten-video/.build --title "Dấu tay trên ngực" ^
        --location "CÂY DỪA, LONG HỒ, VĨNH LONG — NĂM 1983"

Đọc assets/brand.json (kicker = BÁCH QUỶ DẠ HÀNH, font Be Vietnam Pro ExtraBold), ghi titles.ass.
Dùng khi encode cuối:
    ffmpeg ... -vf "ass=subs.ass:fontsdir=fonts,ass=titles.ass:fontsdir=fonts,..."
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

from kiem_tra_kich_ban import greeting_segment


def esc(s: str) -> str:
    return str(s).replace("{", "(").replace("}", ")").replace("\n", " ")


def ts(sec: float) -> str:
    sec = max(0.0, sec)
    return f"{int(sec//3600)}:{int((sec%3600)//60):02d}:{sec%60:05.2f}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("build", type=Path, help="thư mục .build (chứa timeline.json) hoặc file timeline.json")
    ap.add_argument("--title", required=True)
    ap.add_argument("--location", default="")
    ap.add_argument("--brand", type=Path, default=Path(__file__).resolve().parents[1] / "assets" / "brand.json")
    ap.add_argument("-o", "--out", type=Path, default=None)
    ap.add_argument("--start", type=float, default=None, help="mặc định bám câu chào kênh trong timeline.json")
    ap.add_argument("--end", type=float, default=None, help="mặc định hết câu chào + 0.6 s")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--font", default="Be Vietnam Pro ExtraBold")
    args = ap.parse_args()

    build = args.build if args.build.is_dir() else args.build.parent
    out = args.out or (build / "titles.ass")
    brand = {}
    if args.brand.exists():
        brand = json.loads(args.brand.read_text(encoding="utf-8"))
    kicker = brand.get("title_kicker") or brand.get("watermark") or "BÁCH QUỶ DẠ HÀNH"
    # Khối tiêu đề hiện đúng lúc đọc câu chào kênh (sau cảnh sốc), không phải lúc nào cũng ở đầu video
    start, end = args.start, args.end
    if start is None or end is None:
        s0, e0 = 1.3, 5.6
        try:
            tl = json.loads((build / "timeline.json").read_text(encoding="utf-8"))
            g = greeting_segment(tl["segments"], brand.get("channel") or "Bách Quỷ Dạ Hành")
            seg = tl["segments"][g or 0]
            s0 = max(0.0, seg["start"]) + (0.2 if g else 1.3)
            e0 = max(s0 + 2.7, min(s0 + 6.5, seg["end"] + 0.6))
        except (OSError, KeyError, IndexError, ValueError):
            print("! Khong doc duoc timeline.json — dung moc mac dinh 1.3-5.6 s.")
        start = s0 if start is None else start
        end = max(start + 2.0, e0) if end is None else end

    k = args.height / 720.0
    W, H = args.width, args.height
    x = round(68 * k)
    fs_k, fs_t, fs_l = round(15 * k), round(46 * k), round(15 * k)
    y_k, y_t, y_l = round(42 * k), round(66 * k), round(132 * k)
    bord_1, bord_2, bord_3 = round(2.6 * k, 1), round(3.2 * k, 1), round(2.4 * k, 1)
    sh = round(1.4 * k, 1)
    YELLOW = "&H004FD5FF&"
    CREAM = "&H00A4D9F3&"
    WHITE = "&H00FFFFFF&"

    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Brand,{args.font},{fs_t},{CREAM},{CREAM},&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,{bord_2},{sh},7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,{ts(start)},{ts(end)},Brand,,0,0,0,,{{\\an7\\pos({x},{y_k})\\fs{fs_k}\\fsp3\\c{YELLOW}\\bord{bord_1}\\shad{sh}\\fad(350,450)}}{esc(kicker)}
Dialogue: 0,{ts(start + 0.15)},{ts(end)},Brand,,0,0,0,,{{\\an7\\pos({x},{y_t})\\fs{fs_t}\\fsp0\\c{CREAM}\\bord{bord_2}\\shad{sh}\\fad(350,450)}}{esc(args.title)}
"""
    if args.location.strip():
        ass += f"Dialogue: 0,{ts(start + 0.35)},{ts(end)},Brand,,0,0,0,,{{\\an7\\pos({x},{y_l})\\fs{fs_l}\\fsp4\\c{WHITE}\\bord{bord_3}\\shad{sh}\\fad(350,450)}}{esc(args.location)}\n"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(ass, encoding="utf-8-sig")
    print(f"OK {out} | title='{args.title}' | kicker='{kicker}' | hien {start:.1f}-{end:.1f}s | {W}x{H}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
