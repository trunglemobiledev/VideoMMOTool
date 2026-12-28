# -*- coding: utf-8 -*-
"""Ảnh bìa 1280x720: 2-3 chữ cực to + MỘT khuôn mặt hoặc MỘT đồ vật. Dùng: from bia_mau import bia, xem_nho
  bia("A", svg_nền, [actor...], cast, [("XE TỰ", 190, TRANG), ("QUẸO", 250, VANG)], blur=6)
actor = A(...) của phan_canh (size 5-7, top 0.1-0.2). Chữ tự co cho vừa `rong` (tỉ lệ bề ngang khung)."""
from __future__ import annotations
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
B = Path(".build"); FT = str(B / "fonts" / "BeVietnamPro-ExtraBold.ttf"); TRANG, VANG, DO = (255, 250, 236), (255, 206, 48), (255, 66, 48)


def ve_chu(im, dong, x=36, y=None, rong=.5, nghieng=-3):
    W, H = im.size; lop = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lop); L = []
    for t, s, c in dong:
        f = ImageFont.truetype(FT, s)
        while d.textlength(t, font=f) > W * rong and s > 60: s -= 4; f = ImageFont.truetype(FT, s)
        b = d.textbbox((0, 0), t, font=f); L.append((t, f, c, b[1], b[3] - b[1], s))
    cao = sum(l[4] for l in L) + 34 * (len(L) - 1); yy = (H - cao) / 2 + 14 if y is None else y
    for t, f, c, o, h, s in L:
        d.text((x + 8, yy - o + 10), t, font=f, fill=(0, 0, 0, 255), stroke_width=20, stroke_fill=(0, 0, 0, 255)); d.text((x, yy - o), t, font=f, fill=c + (255,), stroke_width=13, stroke_fill=(8, 8, 14, 255)); yy += h + 34
    if nghieng: lop = lop.rotate(-nghieng, Image.BICUBIC, center=(W * .25, H * .5))
    im.paste(lop, (0, 0), lop); print("  co chu:", [(l[0], l[5]) for l in L], "| so chu:", sum(len(t.split()) for t, _, _ in dong)); return im


def bia(ten, svg, actors, cast, dong, blur=0, dim=.8, fx=(), fg="", toi_trai=.72, rong=.5, **kw):
    che = f'<linearGradient id="tl{ten}"><stop offset="0" stop-color="#04060c" stop-opacity="{toi_trai}"/><stop offset=".42" stop-color="#04060c" stop-opacity="{toi_trai*.6}"/><stop offset=".62" stop-color="#04060c" stop-opacity="0"/></linearGradient><rect width="1920" height="1080" fill="url(#tl{ten})"/>'
    from ve import wrap
    svg = svg if svg.lstrip().startswith("<svg") else wrap(svg)
    plan = {"duration": 4, "voiced": True, "watermark": "", "style": {"sub_size": .046}, "cast": cast, "cues": [], "cards": [], "sets": {"t": {"svg": svg, "floor": 1010, "scale": 1.2, "fg": wrap(che + fg)}},
            "scenes": [{"id": "t" + ten, "start": 0, "end": 4, "set": "t", "actors": actors, "fx": list(fx), "camera": {"preset": "static"}, **({"blur": blur, "dim": dim} if blur else {})}]}
    q = B / f"bia_{ten}.json"; q.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8"); o = B / f"bia_{ten}"
    subprocess.run([sys.executable, "-X", "utf8", "hv_tools.py", "stills", str(q), "--times", "0.9", "--out", str(o)], check=True, capture_output=True)
    im = Image.open(next(o.glob("still*.jpg"))).convert("RGB").resize((1280, 720), Image.LANCZOS)
    from PIL import ImageEnhance
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.3)).enhance(1.12); ve_chu(im, dong, rong=rong, **kw); f = B / f"bia_{ten}.jpg"; im.save(f, quality=93, subsampling=0); print(f); return f


def xem_nho(fs, out=".build/bia_so_sanh.jpg"):
    """Hàng trên: bìa vừa; hàng dưới: cỡ nhìn trên điện thoại (168x94). Không đọc được ở hàng dưới = làm lại."""
    im = Image.new("RGB", (len(fs) * 660, 500), (15, 15, 15))
    for k, f in enumerate(fs): a = Image.open(f); im.paste(a.resize((640, 360), Image.LANCZOS), (k * 660 + 10, 10)); im.paste(a.resize((168, 94), Image.LANCZOS), (k * 660 + 10, 390))
    im.save(out, quality=92); print(out)
