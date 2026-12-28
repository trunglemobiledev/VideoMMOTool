"""Bối cảnh & nhân vật THÁI LAN (อีสาน — miền Đông Bắc Thái) cho video truyện ma hoạt hình 2D.

Cung cấp bộ set SVG 1920×1080 (nhà sàn, ใต้ถุน, trongเรือน, วัด, ป่าช้า, ทุ่งนา, sala, ศาลพระภูมิ)
và bảng nhân vật Thái dùng đúng từ vựng của engine app/hv/chars.js (kể cả 2 kiểu áo mới thêm:
top "thai_blouse" = เสื้อคอกลม+สไบ, top "pha_sin" = เสื้อ+ผ้าถุง với bottom_color là màuผ้าถุง).

Dùng như module:
    import boi_canh_thai as bt
    sets = bt.thai_sets()          # {ten_set: {"svg": "<svg ...>", "floor": 1010, "scale": 1.14}}
    cast = bt.thai_cast()          # {ma_nhan_vat: spec cho engine chars.js}
    plan["sets"].update(sets); plan["cast"].update(cast)
    plan["watermark"] = json.load(open(brand.json))["watermark"]

CLI:
    python -X utf8 scripts/boi_canh_thai.py list
    python -X utf8 scripts/boi_canh_thai.py preview <thu-muc-anh>   # plan mẫu + chụp ảnh thế bằng Chrome/Playwright
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import random
import sys
from pathlib import Path

W, H = 1920, 1080
OUT = 'stroke="rgba(30,18,10,.5)" stroke-width="3.4" stroke-linejoin="round"'
SKY = {"day": ("#86bde6", "#d8ecf7"), "dawn": ("#6f82b9", "#f2c497"), "dusk": ("#3f3c6e", "#e7a173"),
       "night": ("#070b1f", "#232b55"), "storm": ("#2c3240", "#5b6170")}


def _sky(t: str) -> str:
    a, b = SKY.get(t, SKY["day"])
    return (f'<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/>'
            f'<stop offset="1" stop-color="{b}"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#sk)"/>')


def _stars(seed: int, n: int = 110, ymax: int = 460) -> str:
    r = random.Random(seed)
    return "".join(f'<circle cx="{r.random() * W:.0f}" cy="{r.random() * ymax:.0f}" r="{0.8 + r.random() * 1.7:.1f}" '
                   f'fill="#fff" opacity="{0.35 + r.random() * 0.6:.2f}"/>' for _ in range(n))


def _moon(x: int, y: int, t: str) -> str:
    if t in ("night", "storm"):
        return "" if t == "storm" else f'<circle cx="{x}" cy="{y}" r="58" fill="#f3ecc8" opacity=".95"/>'
    if t == "dusk":
        return f'<circle cx="{x}" cy="{y + 210}" r="72" fill="#f6c77a" opacity=".92"/>'
    if t == "dawn":
        return f'<circle cx="{x}" cy="{y + 230}" r="64" fill="#fde2a4" opacity=".9"/>'
    return f'<circle cx="{x}" cy="{y}" r="50" fill="#fff4c4"/>'


def _hills(y: int, c: str, amp: int, seed: int) -> str:
    r = random.Random(seed)
    d = f"M0,{H} L0,{y}"
    for x in range(0, W, 240):
        d += f" Q{x + 120},{y - amp * (0.4 + r.random())} {x + 240},{y + (r.random() - 0.5) * amp * 0.4}"
    return f'<path d="{d} L{W},{H} Z" fill="{c}"/>'


def _palm(x: int, y: int, s: float, c: str) -> str:
    o = (f'<path d="M{x},{y} Q{x + 22 * s},{y - 200 * s} {x + 6 * s},{y - 400 * s}" stroke="{c}" stroke-width="{11 * s}" '
         f'fill="none" stroke-linecap="round"/>')
    tx, ty = x + 6 * s, y - 400 * s
    for dx, dy in [(-175, 40), (-125, -35), (-60, -65), (0, -78), (60, -62), (125, -30), (175, 45)]:
        o += (f'<path d="M{tx},{ty} Q{tx + dx * 0.5 * s},{ty + (dy - 50) * s} {tx + dx * s},{ty + (dy + 42) * s}" '
              f'stroke="{c}" stroke-width="{8 * s}" fill="none" stroke-linecap="round"/>')
    o += f'<circle cx="{tx}" cy="{ty + 8 * s}" r="{14 * s}" fill="#5b4a2a"/>'
    return o


def _banana(x: int, y: int, s: float, leaf: str, trunk: str = "#7a6a3a") -> str:
    o = f'<path d="M{x},{y} Q{x + 10 * s},{y - 120 * s} {x},{y - 230 * s}" stroke="{trunk}" stroke-width="{20 * s}" fill="none"/>'
    for i, (dx, dy) in enumerate([(-150, -60), (-100, -150), (-20, -190), (70, -170), (150, -90), (-120, 10), (130, 0)]):
        rot = -25 + i * 9
        o += (f'<ellipse cx="{x + dx * s}" cy="{y - 230 * s + dy * s}" rx="{92 * s}" ry="{26 * s}" fill="{leaf}" '
              f'transform="rotate({rot} {x} {y - 230 * s})" {OUT}/>')
    return o


def _ban(x: int, y: int, w: int, stilt: int, wall: str, roof: str, dark: bool = False) -> str:
    """Nhà sànอีสาน: sàn cao trên cột, mái dốc 2 lớp, hồi nhà tam giác, cửa sổ nhỏ."""
    h = int(w * 0.42)
    sy = y - stilt
    o = ""
    for i in range(5):  # cột
        px = x + 12 + i * (w - 24) / 4
        o += f'<rect x="{px - 8:.0f}" y="{sy}" width="16" height="{stilt + 8}" fill="#4a3524" {OUT}/>'
    o += f'<rect x="{x - 18}" y="{sy + 22}" width="{w + 36}" height="16" fill="#6b4c30" {OUT}/>'  # sàn
    o += f'<rect x="{x}" y="{sy - h}" width="{w}" height="{h}" fill="{wall}" {OUT}/>'          # vách
    # vách gỗ dọc + cửa + cửa sổ
    for i in range(1, int(w // 46)):
        o += f'<path d="M{x + i * 46},{sy - h + 6} L{x + i * 46},{sy - 4}" stroke="{_sh(wall, -0.12)}" stroke-width="3"/>'
    o += (f'<rect x="{x + w * 0.42:.0f}" y="{sy - h * 0.72:.0f}" width="{w * 0.2:.0f}" height="{h * 0.72:.0f}" '
          f'fill="{_sh(wall, -0.5)}" {OUT}/>')
    for fx in (0.14, 0.72):
        o += f'<rect x="{x + w * fx:.0f}" y="{sy - h * 0.62:.0f}" width="{w * 0.13:.0f}" height="{h * 0.3:.0f}" fill="{_sh(wall, -0.42)}" {OUT}/>'
    # mái dốc (2 lớp) + ช่อฟ้า
    peak = (x + w / 2, sy - h - h * 0.95)
    o += (f'<path d="M{x - 44},{sy - h + 6} L{peak[0]:.0f},{peak[1]:.0f} L{x + w + 44},{sy - h + 6} '
          f'L{x + w + 14},{sy - h + 6} L{peak[0]:.0f},{peak[1] + 26:.0f} L{x - 14},{sy - h + 6} Z" fill="{roof}" {OUT}/>')
    o += (f'<path d="M{x - 18},{sy - h - 6} Q{peak[0]:.0f},{peak[1] - 18:.0f} {x + w + 18},{sy - h - 6}" '
          f'stroke="{_sh(roof, 0.25)}" stroke-width="10" fill="none"/>')
    o += f'<path d="M{peak[0]:.0f},{peak[1]} l-14,-26 M{peak[0]:.0f},{peak[1]} l14,-26" stroke="#caa25a" stroke-width="5"/>'
    if dark:  # đèn dầu trong cửa nhà
        o += f'<circle cx="{x + w * 0.52:.0f}" cy="{sy - h * 0.36:.0f}" r="46" fill="#ffd27a" opacity=".22"/>'
        o += f'<rect x="{x + w * 0.42:.0f}" y="{sy - h * 0.72:.0f}" width="{w * 0.2:.0f}" height="{h * 0.72:.0f}" fill="#ffcf7a" opacity=".35"/>'
    o += f'<path d="M{x + w * 0.5:.0f},{sy - h * 0.7:.0f} L{x + w * 0.5:.0f},{sy}" stroke="#6b4c30" stroke-width="10"/>'  # cầu thang
    return o


def _sh(hexc: str, k: float) -> str:
    hexc = hexc.lstrip("#")
    r, g, b = (int(hexc[i:i + 2], 16) for i in (0, 2, 4))
    if k >= 0:
        r, g, b = (int(v + (255 - v) * k) for v in (r, g, b))
    else:
        r, g, b = (int(v * (1 + k)) for v in (r, g, b))
    return f"#{max(0, min(255, r)):02x}{max(0, min(255, g)):02x}{max(0, min(255, b)):02x}"


def _wrap(svg: str, floor: int = 1010, scale: float = 1.14) -> dict:
    return {"svg": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
                   f'preserveAspectRatio="xMidYMid slice">{svg}</svg>', "floor": floor, "scale": scale}


# ================================================================== sets
def set_ban_isaan(time: str = "day") -> dict:
    dark = time in ("night", "storm")
    o = _sky(time) + (_stars(7) if time == "night" else "") + _moon(1520, 170, time)
    o += _hills(560, "#1d2a3a" if dark else "#6f8f6a", 60, 3) + _hills(610, "#22344a" if dark else "#7ea167", 40, 5)
    o += f'<rect y="620" width="{W}" height="460" fill="{"#2a2f27" if dark else "#a8956d"}"/>'
    o += f'<path d="M780,1080 Q900,800 980,640 L1090,640 Q1080,800 1220,1080 Z" fill="{"#3a3428" if dark else "#c6ad78"}"/>'
    o += _ban(360, 780, 430, 150, "#c7b394" if not dark else "#6a6052", "#9b3f2a" if not dark else "#4e2a22", dark)
    o += _ban(1130, 760, 380, 136, "#bfa98a" if not dark else "#5e5548", "#8c3a28" if not dark else "#46261f", dark)
    o += _palm(120, 800, 1.1, "#1a2a1c" if dark else "#2f5a35") + _palm(1830, 800, 1.0, "#1a2a1c" if dark else "#2f5a35")
    o += _banana(760, 800, 0.8, "#132218" if dark else "#3f7a3c") + _banana(1620, 790, 0.7, "#132218" if dark else "#3f7a3c")
    # hàng rào tre + ตุง (cờ giấy) + ศาลพระภูมิ
    o += f'<path d="M0,770 L360,770 M0,815 L360,815" stroke="#6b4f2f" stroke-width="7"/>'
    for x in range(0, 360, 34):
        o += f'<rect x="{x}" y="730" width="11" height="100" fill="#7a5c36"/>'
    for x, c in [(250, "#e0574a"), (270, "#f2c14e"), (290, "#4f9ecf")]:
        o += f'<path d="M{x},690 l30,10 l-12,60 l-12,-14 l-12,14 Z" fill="{c}" opacity=".9" {OUT}/>'
    o += f'<rect x="1480" y="770" width="12" height="70" fill="#cdb27a"/>' + \
         f'<path d="M1460,770 L1700,770 L1670,720 L1490,720Z" fill="#b8563f" {OUT}/>' + \
         f'<path d="M1560,720 l20,-34 l20,34Z" fill="#caa25a" {OUT}/>' + \
         f'<rect x="1500" y="740" width="160" height="16" fill="#8a6a3a"/>'
    return _wrap(o, 1010, 1.14)


def set_tai_thun(time: str = "night") -> dict:
    """Gầm nhà sàn (ใต้ถุน): cột gỗ, โอ่งน้ำ, ครกตำข้าว, цаг? xe bò, ไซดักปลา, rìu."""
    dark = time == "night"
    wc = "#f2e6c8" if dark else "#f7f0dd"
    o = f'<rect width="{W}" height="{H}" fill="{"#2a241d" if dark else "#c9b48e"}"/>' if dark else \
        f'<defs><linearGradient id="tg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9ec7ea"/><stop offset="1" stop-color="#e8f2f8"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#tg)"/>'
    o += f'<rect y="820" width="{W}" height="260" fill="{"#3a2f22" if dark else "#8a7350"}"/>'
    for i in range(1, 8):
        y = 820 + 260 * (i / 8) ** 1.5
        o += f'<path d="M0,{y} L{W},{y}" stroke="{"#2a2118" if dark else "#74603f"}" stroke-width="3"/>'
    # dầm ngang + sàn trên
    o += f'<rect y="120" width="{W}" height="70" fill="{"#3b2a1c" if dark else "#6b4c30"}" {OUT}/>'
    for x in (140, 720, 1220, 1780):
        o += f'<rect x="{x - 30}" y="160" width="60" height="700" fill="{"#2f2217" if dark else "#5a4030"}" {OUT}/>'
    # โอ่งน้ำ (chum) + gáo dừa
    for cx in (400, 560):
        o += (f'<path d="M{cx - 86},690 Q{cx - 110},590 {cx - 70},540 L{cx + 70},540 Q{cx + 110},590 {cx + 86},690 '
              f'Q{cx},720 {cx - 86},690Z" fill="#6a4a34" {OUT}/><ellipse cx="{cx}" cy="540" rx="70" ry="18" fill="#4a3426" {OUT}/>')
        o += f'<path d="M{cx - 70},610 Q{cx},630 {cx + 70},610" stroke="#3a2a1e" stroke-width="4" fill="none"/>'
    # ครกตำข้าว (cối giã gạo) + chày
    o += f'<path d="M930,830 Q900,690 980,670 L1110,670 Q1190,690 1160,830 Q1045,860 930,830Z" fill="#8a6a44" {OUT}/>'
    o += f'<path d="M1010,660 L1120,360" stroke="#a88250" stroke-width="26" stroke-linecap="round"/><path d="M1010,660 L1120,360" stroke="#6a4e2e" stroke-width="7" stroke-linecap="round"/>'
    # xe bò (bánh gỗ)
    o += f'<circle cx="1540" cy="740" r="120" fill="none" stroke="#5a4030" stroke-width="18"/><circle cx="1540" cy="740" r="22" fill="#3a2a1c"/>'
    for a in range(0, 360, 45):
        o += f'<path d="M1540,740 l{120 * math.cos(math.radians(a)):.0f},{120 * math.sin(math.radians(a)):.0f}" stroke="#5a4030" stroke-width="10"/>'
    o += f'<path d="M1420,650 L1700,600 L1700,640 L1450,700Z" fill="#6b4c30" {OUT}/>'
    # ไซดักปลาแขวน + rìu? treo tường
    o += f'<path d="M1740,330 Q1780,470 1700,560 Q1640,470 1680,330 Z" fill="#b08a52" opacity=".9" {OUT}/>'
    if dark:  # đèn dầu trong góc
        o += '<defs><radialGradient id="lg"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".55"/><stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></radialGradient></defs>'
        o += f'<circle cx="1045" cy="560" r="380" fill="url(#lg)"/>'
    return _wrap(o, 1010, 1.15)


def set_nai_ruen(time: str = "night") -> dict:
    """Trong nhà sàn: vách gỗ, sàn ván, chiếu ngủ, hóc bếp lửa, หิ้งพระ, khung cửi, chăn, khay cơm."""
    dark = time == "night"
    wall = "#2a2520" if dark else "#8a6a48"
    o = f'<rect width="{W}" height="{H}" fill="{wall}"/>'
    for x in range(0, W, 92):
        o += f'<rect x="{x}" y="0" width="92" height="770" fill="{_sh(wall, 0.04 if (x // 92) % 2 else 0)}"/><path d="M{x},0 L{x},770" stroke="{_sh(wall, -0.25)}" stroke-width="4"/>'
    o += f'<rect y="770" width="{W}" height="310" fill="{"#3a2f26" if dark else "#8f6a40"}"/>'
    for i in range(1, 9):
        y = 770 + 310 * (i / 9) ** 1.4
        o += f'<path d="M0,{y} L{W},{y}" stroke="{"#2e251d" if dark else "#7a5a35"}" stroke-width="3"/>'
    # หิ้งพระ (bàn thờ nhỏ treo tường) + hương
    o += f'<rect x="850" y="250" width="220" height="20" fill="#5a3a20" {OUT}/><rect x="900" y="180" width="120" height="72" fill="#d9c89a" {OUT}/>'
    o += f'<circle cx="960" cy="222" r="24" fill="#c9a24a"/><rect x="946" y="216" width="28" height="34" rx="8" fill="#b8862f"/>'
    o += f'<path d="M930,250 l4,-70 M960,250 l0,-80 M990,250 l-4,-70" stroke="#6b4a2a" stroke-width="3"/>'
    o += ''.join(f'<circle cx="{930 + i}{"" if i in (0, 2) else ""}" cy="182" r="3" fill="#ff8a3a"/>' for i in range(3))
    # cửa sổ bên phải: trời đêm/ngày
    o += _sky(time).replace('id="sk"', 'id="wsk"').replace(f'width="{W}" height="{H}"', 'x="1540" y="180" width="270" height="340"') if False else ""
    a, b = SKY.get(time, SKY["night"])
    o += (f'<defs><linearGradient id="win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/>'
          f'<stop offset="1" stop-color="{b}"/></linearGradient></defs><rect x="1500" y="170" width="310" height="360" fill="url(#win)" {OUT}/>')
    if dark:
        o += '<circle cx="1740" cy="250" r="34" fill="#f3ecc8"/>'
    o += '<rect x="1488" y="160" width="334" height="18" fill="#4a3220"/><path d="M1655,170 L1655,530 M1500,350 L1810,350" stroke="#4a3220" stroke-width="10"/>'
    # chiếu (เสื่อ) trên sàn + khay cơm + bát
    o += '<path d="M300,860 L1180,840 L1220,980 L260,1000 Z" fill="#c9a76a" opacity=".9" ' + OUT + '/>'
    for i in range(9):
        o += f'<path d="M{300 + i * 98},{862 - i} L{268 + i * 108},{996 + i * 0.5}" stroke="#a8854c" stroke-width="3"/>'
    o += '<ellipse cx="1070" cy="905" rx="120" ry="34" fill="#7a5a34" ' + OUT + '/>'
    o += '<ellipse cx="1050" cy="890" rx="44" ry="20" fill="#e9e2d0" ' + OUT + '/><ellipse cx="1050" cy="884" rx="30" ry="12" fill="#fbf6e8"/>'
    o += '<ellipse cx="1130" cy="896" rx="22" ry="12" fill="#b8862f" ' + OUT + '/>'
    # khung cửi gỗ + chăn gấp
    o += '<rect x="120" y="480" width="20" height="360" fill="#4a3220" ' + OUT + '/><rect x="300" y="480" width="20" height="360" fill="#4a3220" ' + OUT + '/>'
    o += '<rect x="130" y="500" width="180" height="26" fill="#6b4a2e" ' + OUT + '/><rect x="150" y="560" width="140" height="180" fill="#3f6b8a" opacity=".85" ' + OUT + '/>'
    if dark:
        o += '<defs><radialGradient id="lg"><stop offset="0" stop-color="#ffc66a" stop-opacity=".5"/><stop offset="1" stop-color="#ffc66a" stop-opacity="0"/></radialGradient></defs>'
        o += '<circle cx="960" cy="420" r="520" fill="url(#lg)"/>'
        o += '<path d="M1330,760 L1370,760 L1358,680 L1342,680 Z" fill="#b8862f" ' + OUT + '/><ellipse cx="1350" cy="670" rx="16" ry="26" fill="#ffe0a0" opacity=".85"/>'
    return _wrap(o, 1000, 1.16)


def set_wat_thai(time: str = "day") -> dict:
    """วัดอีสาน: อุโบสถ mái dốc 2 tầng, chedi vàng, เสมา, câyโพธิ์, ธง, lối đi gạch."""
    dark = time in ("night", "storm", "dusk")
    o = _sky(time) + (_stars(13, 80, 300) if time == "night" else "") + _moon(1620, 150, time)
    o += _hills(520, "#1b2836" if dark else "#6f8f6a", 50, 23)
    o += f'<rect y="640" width="{W}" height="440" fill="{"#2e2a26" if dark else "#c9b994"}"/>'
    # chedi vàng
    cx = 1580
    o += (f'<path d="M{cx - 120},620 L{cx - 86},330 L{cx + 86},330 L{cx + 120},620 Z" fill="#d9a93a" {OUT}/>'
          f'<rect x="{cx - 128}" y="600" width="256" height="40" fill="#b8862f" {OUT}/><rect x="{cx - 100}" y="310" width="200" height="30" fill="#e8bf52" {OUT}/>'
          f'<path d="M{cx - 60},310 Q{cx},230 {cx - 20},190 L{cx},90 L{cx + 20},190 Q{cx},230 {cx + 60},310 Z" fill="#e8bf52" {OUT}/>'
          f'<circle cx="{cx}" cy="96" r="14" fill="#f6d76e" {OUT}/>')
    # อุโบสถ: nền cao, tường trắng, cửa gỗ chạm, mái 2 tầng dốc
    o += f'<rect x="420" y="720" width="960" height="40" fill="{"#5a544a" if dark else "#a89f8c"}" {OUT}/>'
    o += f'<rect x="500" y="470" width="800" height="250" fill="{"#6a6154" if dark else "#efe6cf"}" {OUT}/>'
    for i in range(4):
        x = 560 + i * 190
        o += f'<rect x="{x}" y="510" width="70" height="210" fill="#7a2a1c" {OUT}/><rect x="{x + 12}" y="524" width="46" height="182" fill="none" stroke="#d6aa45" stroke-width="3"/>'
    o += f'<rect x="860" y="560" width="100" height="160" fill="{_sh("#7a2a1c", -0.25)}" {OUT}/>'
    o += (f'<path d="M420,480 L470,330 L1330,330 L1380,480 Z" fill="{"#4e2a22" if dark else "#8a3b2a"}" {OUT}/>'
          f'<path d="M470,340 L530,240 L1270,240 L1330,340 Z" fill="{"#5e342a" if dark else "#a24a34"}" {OUT}/>'
          f'<path d="M530,240 q-4,-46 -30,-62 q34,12 42,58 M1270,240 q4,-46 30,-62 q-34,12 -42,58" fill="#e2b655" stroke="#b8862f" stroke-width="3"/>'
          f'<path d="M960,238 l0,-40" stroke="#e2b655" stroke-width="7" stroke-linecap="round"/>')
    # เสมา (bai sema) dọc lối đi
    for x in (400, 1500):
        o += f'<path d="M{x - 26},800 q26,-110 52,0Z" fill="#d9c89a" {OUT}/>'
    # câyโพธิ์ lớn với tua cột vải
    o += f'<rect x="170" y="360" width="46" height="440" fill="#4a3626" {OUT}/>'
    for dx, dy, r in [(-120, -90, 130), (0, -170, 150), (120, -100, 130), (-60, -260, 110), (70, -250, 110)]:
        o += f'<ellipse cx="{190 + dx}" cy="{430 + dy}" rx="{r}" ry="{r * 0.82}" fill="{"#17281b" if dark else "#3f7b3e"}" {OUT}/>'
    for x, c in [(160, "#e8d36a"), (205, "#d9573f"), (230, "#e8d36a")]:
        o += f'<path d="M{x},520 l0,150" stroke="{c}" stroke-width="8"/><path d="M{x - 16},670 l16,-26 l16,26" fill="{c}"/>'
    for i in range(1, 10):
        y = 760 + 320 * (i / 10) ** 1.5
        o += f'<path d="M900,{y} L{W},{y}" stroke="{"#3a352d" if dark else "#b5a88c"}" stroke-width="{2 + i * 1.3}"/>'
    return _wrap(o, 1030, 1.1)


def set_pa_chaa_night() -> dict:
    """ป่าช้า (nghĩa địa trong rừng): bãi đất, mồ đắp, giàn thiêu, vải trắng, ธงผี, cây cao, trăng."""
    o = _sky("night") + _stars(77, 120, 420) + _moon(1480, 160, "night")
    o += _hills(600, "#16222a", 60, 71)
    o += f'<rect y="660" width="{W}" height="420" fill="#1d2a1c"/>'
    for i, (x, w, h) in enumerate([(360, 150, 80), (560, 120, 64), (1280, 140, 70), (1600, 110, 58)]):
        o += f'<path d="M{x - w / 2},760 L{x - w / 2 + 14},{760 - h} Q{x},{760 - h - 26} {x + w / 2 - 14},{760 - h} L{x + w / 2},760 Z" fill="#4a4d3a" {OUT}/>'
    for x in (900, 1300):
        o += f'<rect x="{x - 8}" y="560" width="16" height="270" fill="#4a3524"/><path d="M{x},580 l0,90 M{x},580 l-40,50 M{x},580 l40,50" stroke="#5a4a3a" stroke-width="6"/>'
        o += f'<path d="M{x},580 l40,50 l-12,-40 l22,4 l-30,-30Z" fill="#e8e2d0" opacity=".85"/>'
    # giàn thiêu + vải trắng + quanh quạ
    o += f'<rect x="1000" y="740" width="320" height="26" fill="#5a4030" {OUT}/>'
    for x in (1020, 1300):
        o += f'<rect x="{x}" y="760" width="18" height="110" fill="#4a3524"/>'
    o += f'<path d="M1010,740 Q1160,640 1310,740 Z" fill="#e6dfcc" opacity=".92" {OUT}/>'
    o += f'<path d="M1160,676 q-40,40 0,80 q40,-40 0,-80Z" fill="#ffcf7a" opacity=".35"/>'
    for x, h in [(170, 900), (1840, 880)]:
        o += f'<rect x="{x - 22}" y="{1080 - h}" width="44" height="{h}" fill="#101a14" {OUT}/>'
        for a in range(5):
            o += f'<ellipse cx="{x + (a - 2) * 50}" cy="{200 + (a % 2) * 60}" rx="120" ry="80" fill="#0d1712"/>'
    o += '<defs><radialGradient id="mg"><stop offset="0" stop-color="#9fb6d6" stop-opacity=".22"/><stop offset="1" stop-color="#9fb6d6" stop-opacity="0"/></radialGradient></defs><circle cx="1160" cy="700" r="430" fill="url(#mg)"/>'
    return _wrap(o, 1030, 1.12)


def set_thung_na(time: str = "day") -> dict:
    dark = time in ("night", "storm")
    o = _sky(time) + (_stars(31, 90, 360) if time == "night" else "") + _moon(1500, 160, time)
    o += _hills(470, "#1b2836" if dark else "#6f8f6a", 60, 21)
    o += f'<rect y="520" width="{W}" height="560" fill="{"#173322" if dark else "#7fae4e"}"/>'
    for i in range(14):
        y = 520 + 560 * (i / 14) ** 1.6
        o += f'<path d="M0,{y} L{W},{y}" stroke="{"#1f4029" if dark else ("#a8c565" if i % 2 else "#6e9c40")}" stroke-width="{2 + i * 1.4}"/>'
    # nước ruộng phản chiếu trời
    o += f'<path d="M980,660 L1720,660 L1660,560 L1060,560Z" fill="{"#2a4466" if dark else "#9fd2e8"}" opacity=".75"/>'
    # ฟาง (đống rơm) + trâu + hàng thốt nốt
    for x, w in [(360, 150), (620, 110)]:
        o += f'<path d="M{x - w / 2},780 Q{x},{780 - w * 1.1} {x + w / 2},780 Z" fill="{"#5a4a2a" if dark else "#d9b65e"}" {OUT}/>'
        o += f'<path d="M{x},560 l0,-40" stroke="#8a6a3a" stroke-width="6"/>'
    for x, y, s in [(1250, 760, 1.0), (1420, 790, 0.8)]:
        o += (f'<path d="M{x - 130 * s},{y - 60 * s} Q{x},{y - 150 * s} {x + 130 * s},{y - 60 * s} L{x + 122 * s},{y + 10 * s} '
              f'L{x + 70 * s},{y + 10 * s} L{x + 52 * s},{y + 120 * s} L{x + 26 * s},{y + 120 * s} L{x + 18 * s},{y + 20 * s} '
              f'L{x - 22 * s},{y + 20 * s} L{x - 28 * s},{y + 120 * s} L{x - 54 * s},{y + 120 * s} L{x - 72 * s},{y + 10 * s} L{x - 122 * s},{y + 10 * s} Z" fill="{"#2e2a25" if dark else "#6a6560"}" {OUT}/>'
              f'<path d="M{x + 118 * s},{y - 80 * s} q{34 * s},{-48 * s} {10 * s},{-70 * s} M{x + 128 * s},{y - 76 * s} q{44 * s},{-20 * s} {36 * s},{-56 * s}" stroke="#e6dcc0" stroke-width="{8 * s}" fill="none"/>')
    for x in (80, 1750):
        o += _palm(x, 700, 0.95, "#17281b" if dark else "#3c6a3c")
    o += f'<path d="M1400,1080 L1700,600 L1760,600 L1700,1080Z" fill="{"#3a3528" if dark else "#c9b07a"}"/>'
    return _wrap(o, 1020, 1.15)


def set_sala(time: str = "day") -> dict:
    dark = time in ("night", "storm")
    o = _sky(time) + (_stars(41, 90, 420) if time == "night" else "") + _moon(1600, 150, time)
    o += _hills(560, "#1a2735" if dark else "#71936b", 50, 9)
    o += f'<rect y="700" width="{W}" height="380" fill="{"#2b2a22" if dark else "#c9b994"}"/>'
    for x in (560, 900, 1220, 1560):
        o += f'<rect x="{x}" y="420" width="44" height="400" fill="{"#4a3324" if dark else "#7a5434"}" {OUT}/>'
        o += f'<rect x="{x - 14}" y="400" width="72" height="26" fill="#5a3c28" {OUT}/>'
    # bậc thềm + ghế dài
    o += f'<path d="M420,820 L1700,820 L1740,880 L380,880Z" fill="{"#4f4a40" if dark else "#a89f8c"}" {OUT}/>'
    o += f'<rect x="700" y="720" width="420" height="22" fill="#6b4c30" {OUT}/><rect x="720" y="742" width="16" height="90" fill="#4a3220"/><rect x="1084" y="742" width="16" height="90" fill="#4a3220"/>'
    o += (f'<path d="M360,440 L520,250 L1560,250 L1720,440 Z" fill="{"#4e2a22" if dark else "#8a3b2a"}" {OUT}/>'
          f'<path d="M520,260 L600,120 L1480,120 L1560,260 Z" fill="{"#5e342a" if dark else "#a24a34"}" {OUT}/>'
          f'<path d="M440,420 L1720,420 L1700,450 L460,450Z" fill="{"#3f221b" if dark else "#6e2f22"}"/>')
    if dark:
        o += '<defs><radialGradient id="lg"><stop offset="0" stop-color="#ffc66a" stop-opacity=".42"/><stop offset="1" stop-color="#ffc66a" stop-opacity="0"/></radialGradient></defs><circle cx="1060" cy="500" r="420" fill="url(#lg)"/>'
        o += '<path d="M1030,400 L1070,400 L1060,330 L1040,330Z" fill="#b8862f"/><ellipse cx="1050" cy="318" rx="14" ry="22" fill="#ffe0a0"/>'
    return _wrap(o, 1020, 1.13)


def set_san_phra_phum(time: str = "dusk") -> dict:
    """Sân nhà có ศาลพระภูมิ (miếu thờ thần đất) + cây bồ đề nhỏ + ống hương."""
    dark = time in ("night", "storm")
    o = _sky(time) + (_stars(11, 80, 420) if time == "night" else "") + _moon(1560, 160, time)
    o += _hills(620, "#1c2938" if dark else "#71936b", 50, 19)
    o += f'<rect y="660" width="{W}" height="420" fill="{"#2f2b24" if dark else "#b09a6e"}"/>'
    o += f'<rect x="820" y="820" width="280" height="40" fill="{"#5a4a3a" if dark else "#a58a5e"}" {OUT}/>'
    o += f'<rect x="880" y="700" width="160" height="124" fill="{"#6a5a44" if dark else "#d9b45a"}" {OUT}/>'
    o += f'<path d="M850,710 L960,560 L1070,710 Z" fill="#8a3b2a" {OUT}/><path d="M960,560 L960,520" stroke="#e2b655" stroke-width="8"/>'
    o += f'<rect x="920" y="760" width="80" height="64" fill="{"#3a2a1c" if dark else "#7a2a1c"}" {OUT}/>'
    for x in (940, 960, 980):
        o += f'<path d="M{x},760 l0,-50" stroke="#6b4a2a" stroke-width="3"/><circle cx="{x}" cy="708" r="4" fill="#ff8a3a"/>'
    o += f'<ellipse cx="820" cy="860" rx="26" ry="14" fill="#d9c89a" {OUT}/><path d="M812,860 q8,-40 16,0" fill="#e8bf52"/>'
    o += _banana(1500, 780, 1.0, "#132218" if dark else "#3f7a3c") + _palm(190, 780, 1.0, "#17281b" if dark else "#3c6a3c")
    o += f'<path d="M0,900 L1920,900" stroke="{"#221e19" if dark else "#8f7b52"}" stroke-width="40"/>'
    return _wrap(o, 1020, 1.14)


def thai_sets() -> dict:
    return {
        "ban_isaan_ngay": set_ban_isaan("day"), "ban_isaan_chieu": set_ban_isaan("dusk"), "ban_isaan_dem": set_ban_isaan("night"),
        "tai_thun_ngay": set_tai_thun("day"), "tai_thun_dem": set_tai_thun("night"),
        "nai_ruen_ngay": set_nai_ruen("day"), "nai_ruen_dem": set_nai_ruen("night"),
        "wat_thai_ngay": set_wat_thai("day"), "wat_thai_chieu": set_wat_thai("dusk"), "wat_thai_dem": set_wat_thai("night"),
        "pa_chaa_dem": set_pa_chaa_night(),
        "thung_na_ngay": set_thung_na("day"), "thung_na_chieu": set_thung_na("dusk"), "thung_na_dem": set_thung_na("night"),
        "sala_ngay": set_sala("day"), "sala_dem": set_sala("night"),
        "san_phra_phum_chieu": set_san_phra_phum("dusk"), "san_phra_phum_dem": set_san_phra_phum("night"),
    }


# ================================================================== cast Thái
def thai_cast() -> dict:
    """Nhân vật đặc trưng truyện ma อีสาน (dùng top "thai_blouse"/"pha_sin" mới thêm trong chars.js).
    bottom_color của pha_sin chính là màuผ้าถุง. Đổi tên/tuổi/màu theo truyện."""
    return {
        "phu_kam": {"gender": "male", "age": "child", "hair": "short", "hair_color": "#1c1511", "top": "shirt",
                    "top_color": "#e9e4d6", "bottom_color": "#2f4260", "skin": "#b9825a"},                     # bé trai 12 tuổi
        "lung_khwan": {"gender": "male", "age": "adult", "hair": "short", "top": "plaid", "top_color": "#5c6e8a",
                       "bottom_color": "#2e3138", "skin": "#a9744c", "extras": ["stubble", "mustache"]},          # người chú
        "pho_si_thai": {"gender": "male", "age": "elderly", "hair": "short", "hair_color": "#d7d2c6", "top": "shirt",
                        "top_color": "#efe8d4", "bottom_color": "#7a6a52", "skin": "#b07a50",
                        "extras": ["wrinkles", "long_beard"]},                                                 # หมอผี / thầy cúng
        "phra_tham": {"gender": "male", "age": "adult", "hair": "bald", "top": "robe", "top_color": "#d98a2b",
                      "bottom_color": "#c47a24", "skin": "#9a6a44", "extras": []},                                # nhà sư
        "pa_nuan": {"gender": "female", "age": "middle", "hair": "bun", "hair_color": "#241a15", "top": "pha_sin",
                    "top_color": "#b5533f", "bottom_color": "#2f4a5e", "skin": "#c99a6e", "extras": ["earrings"]},  # ป้านวล
        "yai_bua": {"gender": "female", "age": "elderly", "hair": "bun", "hair_color": "#cfc9bc", "top": "thai_blouse",
                    "top_color": "#6e6a9a", "bottom_color": "#3d5a4c", "skin": "#b98a62",
                    "extras": ["wrinkles", "earrings"]},                                                       # ยายบัว
        "nang_phi": {"gender": "female", "age": "adult", "hair": "long", "hair_color": "#1a1310", "top": "thai_blouse",
                     "top_color": "#d8d2c4", "bottom_color": "#4a3f52", "skin": "#cfd8e0", "extras": ["ghost"]},  # hồn ma
        "ai_kham": {"gender": "male", "age": "child", "hair": "short", "top": "shirt", "top_color": "#f2f2f2",
                    "bottom_color": "#1f2c44", "skin": "#b9825a", "extras": []},                                  # bạn học
        "ta_khong": {"gender": "male", "age": "middle", "hair": "short", "top": "tshirt", "top_color": "#7a8a6a",
                     "bottom_color": "#3a3a3a", "skin": "#8f623e", "extras": ["wrinkles", "mustache"]},          # ông lão đi rừng
    }


# ================================================================== preview
def preview(outdir: Path) -> int:
    from playwright.sync_api import sync_playwright
    root = Path(__file__).resolve().parents[4]
    hv = root / "app" / "hv"
    outdir.mkdir(parents=True, exist_ok=True)
    sets, cast = thai_sets(), thai_cast()
    scenes = []
    demos = [("ban_isaan_ngay", ["phu_kam"], "neutral", "stand"), ("ban_isaan_dem", ["nang_phi"], "scared", "stand"),
             ("tai_thun_dem", ["pa_nuan"], "worried", "stand"), ("nai_ruen_dem", ["yai_bua"], "sad", "sit"),
             ("wat_thai_ngay", ["phra_tham"], "neutral", "stand"), ("pa_chaa_dem", ["pho_si_thai"], "scared", "stand"),
             ("thung_na_ngay", ["lung_khwan"], "neutral", "stand"), ("sala_dem", ["ta_khong"], "worried", "sit"),
             ("san_phra_phum_chieu", ["ai_kham"], "neutral", "stand")]
    for i, (st, cs, ex, pose) in enumerate(demos):
        scenes.append({"id": f"s{i}", "start": i * 3.0, "end": i * 3.0 + 3.0, "set": st,
                       "actors": [{"cast": cs[0], "x": 0.5, "pose": pose, "expr": ex, "size": 1.0, "look": 0}],
                       "fx": ["vignette"] + (["night"] if st.endswith("dem") else [])})
    plan = {"duration": len(scenes) * 3.0, "voiced": False, "watermark": "ร้อยผีราตรี", "sets": sets, "cast": cast,
            "scenes": scenes, "cues": [], "cards": [], "xfade": 0.3, "style": {}}
    (outdir / "preview-plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True,
                                    args=["--allow-file-access-from-files", "--hide-scrollbars", "--mute-audio"])
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto((hv / "render.html").as_uri())
        page.evaluate("([p,w,h]) => window.__load(p,w,h)", [plan, 1280, 720])
        cdp = page.context.new_cdp_session(page)
        files = []
        for i, sc in enumerate(scenes):
            page.evaluate("t => HV.seek(t)", sc["start"] + 1.0)
            page.wait_for_timeout(80)
            shot = cdp.send("Page.captureScreenshot", {"format": "png"})
            fp = outdir / f"thai_{i}_{sc['set']}.png"
            fp.write_bytes(base64.b64decode(shot["data"]))
            files.append(fp)
        browser.close()
    print(f"JS errors: {errs[:3]}" if errs else "JS ok")
    print("stills:", len(files), "->", outdir)
    return 1 if errs else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    p = sub.add_parser("preview")
    p.add_argument("outdir", type=Path)
    a = ap.parse_args()
    if a.cmd == "list":
        print("sets:", ", ".join(thai_sets()))
        print("cast:", ", ".join(thai_cast()))
        return 0
    return preview(a.outdir)


if __name__ == "__main__":
    raise SystemExit(main())
