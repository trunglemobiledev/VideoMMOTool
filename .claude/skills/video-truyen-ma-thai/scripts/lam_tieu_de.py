"""Sinh titles.ass (khối tiêu đề đầu video tiếng Thái: kicker tên kênh + tên truyện + địa danh)
từ timeline.json và assets/brand.json.

Chạy:
    .venv\\Scripts\\python.exe -X utf8 .claude/skills/video-truyen-ma-thai/scripts/lam_tieu_de.py ^
        workspace/ten-video/.build --title "ปีศาจในครกตำข้าว" ^
        --location "บ้านหนองแวง จ.ขอนแก่น — พ.ศ. 2526"

Mặc định: hiện 1,3 s → hết câu đọc tên truyện + 0,6 s (4-6,5 s), font Kanit ExtraBold.
Dùng khi encode cuối:
    ffmpeg ... -vf "ass=subs.ass:fontsdir=fonts,ass=titles.ass:fontsdir=fonts,..."
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]


def esc(s: str) -> str:
    return str(s).replace("{", "(").replace("}", ")").replace("\n", " ")


def ts(sec: float) -> str:
    sec = max(0.0, sec)
    return f"{int(sec // 3600)}:{int((sec % 3600) // 60):02d}:{sec % 60:05.2f}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("build", type=Path, help="thư mục .build (chứa timeline.json) hoặc file timeline.json")
    ap.add_argument("--title", required=True)
    ap.add_argument("--location", default="")
    ap.add_argument("--brand", type=Path, default=SKILL / "assets" / "brand.json")
    ap.add_argument("-o", "--out", type=Path, default=None)
    ap.add_argument("--start", type=float, default=1.0)
    ap.add_argument("--end", type=float, default=None, help="mặc định hết câu đọc tên truyện + 0,6 s, trong 4-7 s")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--font", default="Kanit ExtraBold")
    ap.add_argument("--kicker-font", default="Kanit SemiBold")
    args = ap.parse_args()

    build = args.build if args.build.is_dir() else args.build.parent
    out = args.out or (build / "titles.ass")
    brand = json.loads(args.brand.read_text(encoding="utf-8")) if args.brand.exists() else {}
    kicker = brand.get("title_kicker") or brand.get("watermark") or brand.get("channel") or ""
    end = args.end
    if end is None:
        try:
            tl = json.loads((build / "timeline.json").read_text(encoding="utf-8"))
            first_end = tl["segments"][0]["end"]
            end = max(4.0, min(7.0, first_end + 0.6))
        except Exception:  # noqa: BLE001
            end = 5.6

    k = args.height / 720.0
    W, H = args.width, args.height
    x = round(68 * k)
    fs_k, fs_t, fs_l = round(26 * k), round(52 * k), round(26 * k)
    y_k, y_t, y_l = round(34 * k), round(74 * k), round(140 * k)
    bord_1, bord_2, bord_3 = round(2.4 * k, 1), round(3.4 * k, 1), round(2.2 * k, 1)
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
Style: Brand,{args.font},{fs_t},{CREAM},{CREAM},&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,{bord_2},{sh},7,20,20,0,1
Style: Kicker,{args.kicker_font},{fs_k},{YELLOW},{YELLOW},&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,{bord_1},{sh},7,20,20,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,{ts(args.start)},{ts(end)},Kicker,,0,0,0,,{{\\an7\\pos({x},{y_k})\\fad(350,450)}}{esc(kicker)}
Dialogue: 0,{ts(args.start + 0.15)},{ts(end)},Brand,,0,0,0,,{{\\an7\\pos({x},{y_t})\\fad(350,450)}}{esc(args.title)}
"""
    if args.location.strip():
        ass += (f"Dialogue: 0,{ts(args.start + 0.35)},{ts(end)},Kicker,,0,0,0,,"
                f"{{\\an7\\pos({x},{y_l})\\fs{fs_l}\\c{WHITE}\\fad(350,450)}}{esc(args.location)}\n")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(ass, encoding="utf-8-sig")
    print(f"OK {out} | title='{args.title}' | kicker='{kicker}' | hien {args.start:.1f}-{end:.1f}s | {W}x{H}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
