"""Tạo thumbnail.jpg 1280x720: TỐI ĐA 4 CHỮ + MỘT vật/gương mặt sáng rõ (không phủ sương).

Chạy (lấy khung từ .build/picture.mp4):
    .venv\\Scripts\\python.exe -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/lam_thumbnail.py ^
        workspace/ten-video --text "ĐỪNG MỞ|BUỒNG SAU" --at 186 --focus 0.62,0.55 --zoom 1.8

    --text   chữ in hoa, "|" để xuống dòng (tối đa 4 chữ, 2 dòng); dòng cuối màu vàng
    --at     giây lấy khung hình; hoặc --image anh.png (ảnh tĩnh tự vẽ riêng cho thumbnail)
    --focus  tâm vật chính trong khung gốc, tỉ lệ 0-1 (x,y); --zoom phóng to quanh tâm đó
    --side   phía đặt chữ: trai (mặc định) / phai

Xuất thêm thumbnail-nho.png (168x94, gần cỡ thật trên điện thoại): không nhận ra vật chính ở cỡ
này thì chọn khung khác.
"""
from __future__ import annotations
import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageStat

W, H = 1280, 720
FONT = Path(__file__).resolve().parents[1] / "assets" / "fonts" / "BeVietnamPro-ExtraBold.ttf"
CREAM, YELLOW, DARK = (255, 246, 228), (255, 202, 63), (6, 7, 10)
MAX_WORDS, MAX_LINES = 4, 2


def grab(proj: Path, at: float) -> Image.Image:
    src = proj / ".build" / "picture.mp4"
    if not src.exists():
        raise SystemExit(f"Chua co {src} — dung --image hoac xuat hinh truoc.")
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "f.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{at:.3f}", "-i", str(src), "-frames:v", "1", str(p)], check=True)
        if not p.exists():
            raise SystemExit(f"Khong lay duoc khung hinh o giay {at}.")
        return Image.open(p).convert("RGB").copy()


def main() -> int:
    ap = argparse.ArgumentParser(description="Thumbnail toi da 4 chu + 1 vat chinh")
    ap.add_argument("project", type=Path)
    ap.add_argument("--text", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--at", type=float)
    g.add_argument("--image", type=Path)
    ap.add_argument("--focus", default="0.5,0.5")
    ap.add_argument("--zoom", type=float, default=1.6)
    ap.add_argument("--side", choices=["trai", "phai"], default="trai")
    ap.add_argument("-o", "--out", type=Path, default=None)
    a = ap.parse_args()

    lines = [x.strip().upper() for x in a.text.replace("\\n", "|").split("|") if x.strip()]
    words = sum(len(x.split()) for x in lines)
    if not lines or words > MAX_WORDS or len(lines) > MAX_LINES:
        raise SystemExit(f"Chu thumbnail phai co 1-{MAX_WORDS} chu, toi da {MAX_LINES} dong (dang co {words} chu, {len(lines)} dong).")
    fx, fy = (float(v) for v in a.focus.split(","))
    if not (0 <= fx <= 1 and 0 <= fy <= 1) or a.zoom < 1:
        raise SystemExit("--focus phai trong 0-1 va --zoom >= 1.")

    im = Image.open(a.image).convert("RGB") if a.image else grab(a.project, a.at)
    # vật chính nằm giữa nửa khung không có chữ
    sw, sh = im.width / a.zoom, im.width / a.zoom * H / W
    if sh > im.height:
        sw, sh = im.height * W / H, float(im.height)
    cx = 0.71 if a.side == "trai" else 0.29
    left, top = round(fx * im.width - cx * sw), round(fy * im.height - 0.52 * sh)
    top = max(0, min(top, im.height - round(sh)))
    im = im.crop((left, top, left + round(sw), top + round(sh))).resize((W, H), Image.LANCZOS)  # ngoài mép = đen

    # vật chính quá tối thì nâng sáng có giới hạn
    px = int(cx * W)
    lum = ImageStat.Stat(im.crop((px - 220, 150, px + 220, 600)).convert("L")).mean[0]
    im = ImageEnhance.Brightness(im).enhance(max(1.0, min(2.0, 105 / max(lum, 1))))
    im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.15)).enhance(1.2)

    # tối dần về phía chữ và 4 góc, giữ nguyên độ sáng vật chính
    black = Image.new("RGB", (W, H), DARK)
    mask = Image.new("L", (W, 1))
    for x in range(W):
        d = x if a.side == "trai" else W - 1 - x
        mask.putpixel((x, 0), int(235 * max(0.0, min(1.0, (700 - d) / 420))))
    im = Image.composite(black, im, mask.resize((W, H)))
    vig = Image.new("L", (W, H), 150)
    ImageDraw.Draw(vig).ellipse((px - 520, -120, px + 520, H + 120), fill=0)
    im = Image.composite(black, im, vig.filter(ImageFilter.GaussianBlur(120)))

    draw = ImageDraw.Draw(im)
    size = 190
    while size > 70:
        f = ImageFont.truetype(str(FONT), size)
        if max(draw.textlength(t, font=f) for t in lines) <= 640:
            break
        size -= 4
    step = int(size * 1.22)
    y = (H - step * len(lines)) // 2 - size // 10
    for i, t in enumerate(lines):
        x = 52 if a.side == "trai" else W - 52 - draw.textlength(t, font=f)
        fill = YELLOW if i == len(lines) - 1 else CREAM
        draw.text((x + 5, y + 7), t, font=f, fill=(0, 0, 0), stroke_width=10, stroke_fill=(0, 0, 0))
        draw.text((x, y), t, font=f, fill=fill, stroke_width=8, stroke_fill=DARK)
        y += step

    out = a.out or a.project / "thumbnail.jpg"
    im.save(out, quality=93, subsampling=0)
    small = out.with_name(out.stem + "-nho.png")
    im.resize((168, 94), Image.LANCZOS).save(small)
    print(f"OK {out} | {words} chu, co {size}px | xem thu co that: {small}")
    if lum < 28:
        print("! Vat chinh trong khung goc rat toi: nen chon khung sang hon hoac ve anh rieng (--image).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
