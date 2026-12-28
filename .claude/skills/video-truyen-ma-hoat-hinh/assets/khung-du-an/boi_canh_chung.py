# -*- coding: utf-8 -*-
"""Bối cảnh dùng chung cho mọi truyện: from boi_canh_chung import *  rồi add("ten", ham(...)).
t = ngay | chieu | dem | khuya | mua (tuỳ hàm). uid phải khác nhau giữa các bối cảnh.
Địa điểm chính của truyện nên vẽ riêng trong boi_canh.py; ở đây chỉ là những nơi quen dùng làm nền."""
from __future__ import annotations
import math, random
from broll import *
from ve import INK, TIME, HV_D, KF2, BLACK
SETS: dict[str, dict] = {}
XANH, TRANG_, AO_T, DA_T, DA_N, DA_Q, DA_H = "#3f9a90", "#e9e6dc", "#5b7f96", "#c9996c", "#e2b78e", "#e8c4a0", "#b98a60"


def kf(k, ten, khung):
    """Thêm keyframe riêng cho bối cảnh k. ten phải bắt đầu bằng mv-."""
    assert ten.startswith("mv-"); s = SETS[k]["svg"]; assert "@keyframes mv-quayt" in s; SETS[k]["svg"] = s.replace("@keyframes mv-quayt", f"@keyframes {ten}{{{khung}}}@keyframes mv-quayt", 1)


def add(k, body, floor=1010, scale=1.16, near="", **o):
    SETS[k] = dict({"svg": wrap(KF2 + body), "floor": floor, "scale": scale}, **({"near": wrap(near)} if near else {}), **o)


def dat_(y, p, h=None, c="soil", seed=2):
    r = random.Random(seed); return f'<rect y="{y}" width="1920" height="{1080-y}" fill="{p[c]}"/>' + P(f"M0,{y} L1920,{y}", "none", INK, 6) + "".join(P(f"M{r.uniform(-20,1880):.0f},{r.uniform(y+16,1070):.0f} q30,-8 {r.uniform(40,130):.0f},0", "none", p[c + "2"] if c + "2" in p else HV_D(p[c]), 6) for _ in range(26)) + "".join(E(r.uniform(0, 1920), r.uniform(y + 14, 1070), r.uniform(5, 12), 5, p["soil2"], INK, 2) for _ in range(20))


def vung(p, ds): return "".join(E(x, y, a, a * .16, p["water"], INK, 4) + f'<g {lap("mv-gon", 1.1)}>{E(x, y, a*.7, a*.1, "none", p["rip"], 4)}</g>' for x, y, a in ds)


def pho_nha(x, y, w, h, p, c, bang=None, uid="p", cua_="#5a7f86", mo=False, mai="ton"):
    """Nhà phố thấp thị xã: tường vôi, mái tôn/ngói, bảng hiệu, cửa lá sách."""
    c = am(c, p); o = R(x, y - h, w, h, c, INK, 7, 0) + loang(x + w * .3, y - h * .6, 70, 60, "#000", .14, int(x)) + R(x, y - 60, w, 60, HV_D(c), INK, 4, 0)
    o += P(f"M{x-34},{y-h+8} L{x+22},{y-h-90} L{x+w-22},{y-h-90} L{x+w+34},{y-h+8} Z", am("#a8553a" if mai == "ngoi" else "#8a7a6a", p), INK, 7) + "".join(P(f"M{x+22+k*(w-44)/8:.0f},{y-h-88} L{x-34+k*(w+68)/8:.0f},{y-h+6}", "none", am("#6b3422" if mai == "ngoi" else "#5f5348", p), 5) for k in range(1, 8))
    dw = w * .42; dx = x + w * .3
    o += R(dx, y - h * .62, dw, h * .62, "#1a1210" if not (mo and p["lamp"] > .3) else p["glass"], INK, 6, 2)
    if not mo: o += "".join(R(dx + k * dw / 4 + 3, y - h * .62 + 6, dw / 4 - 6, h * .62 - 8, am(cua_, p), INK, 4, 2) + "".join(P(f"M{dx+k*dw/4+10:.0f},{y-h*.62+30+j*26:.0f} l{dw/4-20:.0f},0", "none", HV_D(am(cua_, p)), 4) for j in range(int(h * .5 / 26))) for k in range(4))
    if bang: o += bang_hieu(x + w / 2, y - h + 20, w * .8, 60, bang[0], p, bang[1], size=36)
    if p["lamp"] > .5: o += R(x + 24, y - h * .55, w * .18, h * .24, p["glass"], INK, 5, 2) + glow(uid + "w", int(x + 24 + w * .09), int(y - h * .43), 150, .5)
    else: o += R(x + 24, y - h * .55, w * .18, h * .24, am("#7f9aa0", p), INK, 5, 2) + P(f"M{x+24+w*.09},{y-h*.55} l0,{h*.24}", "none", INK, 4)
    return o


def pho(t, uid, bang=("THUỐC TÂY", "TẠP HÓA", "MAY ÁO DÀI")):
    p = TIME[t]; o = troi(uid, t) + rang_xa(620, p, 120)
    o += pho_nha(10, 800, 350, 330, p, "#d8c089", (bang[0], "#2f7f5a"), uid + "a", "#5a8f86") + pho_nha(430, 800, 380, 290, p, "#a8c0b0", (bang[1], "#b0472f"), uid + "b", "#a8703a", True) + pho_nha(1240, 800, 420, 340, p, "#d0a08a", (bang[2], "#7a4a86"), uid + "c", "#6f8f5a", mai="ngoi") + pho_nha(1710, 800, 380, 300, p, "#c8c0a0", None, uid + "d")
    o += cay_lon(1010, 830, p, .86, 5) + f'<rect y="800" width="1920" height="62" fill="{am("#b9b0a0", p)}"/>' + "".join(P(f"M{k*96},800 l-20,62", "none", am("#8f8778", p), 4) for k in range(21)) + P("M0,862 L1920,862 M0,800 L1920,800", "none", INK, 6)
    o += f'<rect y="862" width="1920" height="218" fill="{am("#8d8680", p)}"/>' + "".join(R(k * 300 + 40, 966, 150, 13, am("#d8cfb8", p), "none", 0, 2) for k in range(7)) + "".join(loang(r_, 1010, 160, 26, "#000", .12, r_) for r_ in (300, 900, 1500))
    o += cot_dien(388, 846, 610, p, 1, p["lamp"] > .5, uid + "x") + cot_dien(1690, 846, 610, p, 1, p["lamp"] > .5, uid + "y") + day_dien([(-300, 262), (388, 262), (1690, 262), (2300, 262)])
    o += chau(860, 830, .8, p) + chau(1200, 830, .8, p, "#e8b93a") + ghe_dau(740, 846, .9, p) + ghe_dau(680, 850, .9, p, "#2f6f9f") + dep(150, 844, .7, p)
    if t == "mua": o += vung(p, [(420, 1000, 210), (1330, 950, 180)]) + mua(70, 5)
    return o


def cho_(uid="cho"):
    p = TIME["ngay"]; o = troi(uid, "ngay") + rang_xa(600, p, 110) + pho_nha(-80, 760, 400, 260, p, "#cdb68a", None, "ca") + pho_nha(1560, 760, 460, 280, p, "#a8b8a8", None, "cb") + dat_(760, p) + cay_lon(1000, 800, p, 1.06, 9)
    bat = lambda x, y, w, c: P(f"M{x},{y} L{x+w},{y-24} L{x+w+30},{y+66} L{x-24},{y+92} Z", c, INK, 7) + "".join(P(f"M{x+k*w/6},{y-k*4} l-10,88", "none", HV_D(c), 5) for k in range(1, 6)) + P(f"M{x},{y+80} L{x},{y+330} M{x+w},{y+60} L{x+w},{y+320}", "none", INK, 11)
    o += bat(40, 500, 430, "#b5533c") + bat(1420, 480, 440, "#3f6f9a") + ke_do(250, 860, 330, 250, p, 2, 3) + ke_do(1640, 850, 340, 250, p, 2, 8)
    o += "".join(xe_dap(x, 900, .62, c, False, p, no_do=False) for x, c in ((590, "#8a5a3a"), (860, "#7a6a5a"), (1280, "#8f7a4a"))) + lop_xe(720, 830, 52, p) + lop_xe(1130, 846, 46, p) + lop_xe(1150, 800, 46, p)
    o += quat(120, 850, .8, p) + tivi(390, 640 - 22, .5, p) + ga(520, 990, .55, p) + ga(620, 1012, .4, p, "#d8b04a", True) + dep(1350, 1000, .8, p) + ghe_dau(1420, 960, .9, p) + R(1180, 930, 150, 70, "#6d7276", INK, 6, 6) + P("M1200,930 q56,-54 110,0", "none", INK, 8)
    return o + "".join(P(f"M{x},{y} L{x-150},1080 L{x+40},1080 Z", "#fff6d0", "none", 0, 'opacity=".08"') for x, y in ((820, 420), (1130, 430), (1000, 400)))


def nha_ngoai(t, uid, xe=True, c_xe=XANH, so="SỐ TÁM"):
    p = TIME[t]; o = troi(uid, t) + rang_xa(600, p, 130) + dua(1650, 800, 560, p, 40) + dua(120, 800, 470, p, -30, .9) + chuoi(1840, 850, p, 1.1) + dat_(790, p)
    v = am("#9fb0a0", p); o += tuong_go(420, 360, 1020, 440, am("#8a6a4c", p), 5) + R(420, 360, 1020, 440, "none", INK, 8, 0) + P("M330,378 L520,170 L1340,170 L1530,378 Z", am("#8f8378", p), INK, 9) + "".join(P(f"M{520+k*68},172 L{330+k*100},376", "none", am("#655a50", p), 6) for k in range(1, 12))
    o += R(560, 470, 210, 330, "#14100e" if p["lamp"] < .3 else "#5a3a1c", INK, 8, 2) + R(560, 470, 74, 330, am("#5a7f86", p), INK, 6, 2) + (glow(uid + "d", 690, 640, 260, .55) if p["lamp"] > .3 else "") + R(880, 480, 210, 150, p["glass"] if p["lamp"] > .3 else "#4f6a72", INK, 8, 2) + "".join(P(f"M{880+k*42},480 l0,150", "none", INK, 7) for k in range(1, 5))
    o += P("M380,800 L380,392 M1480,800 L1480,392 M1230,800 L1230,392", "none", INK, 22) + P("M380,800 L380,392 M1480,800 L1480,392 M1230,800 L1230,392", "none", am("#6b4c33", p), 12) + R(360, 794, 1150, 40, am("#b0a594", p), INK, 6, 3)
    o += lu(1590, 850, .95, p) + lu(1740, 880, .8, p, False) + day_phoi(20, 380, 470, p, 4, 3) + chau(840, 800, .72, p) + chau(470, 800, .72, p, "#e8b93a") + dep(720, 822, .7, p, "#c96a5a") + dep(790, 826, .7, p) + ghe_dau(960, 806, .9, p, "#2f6f9f") + bang_hieu(666, 420, 100, 38, so, p, "#2f5f8f", size=20)
    o += R(280, 846, 60, 50, am("#c06a48", p), INK, 5, 4) + P("M296,846 L340,700 M320,846 L380,720", "none", am("#a08a5a", p), 10) + co_bui(0, 300, 1070, p, 3, 60) + co_bui(1600, 1920, 1074, p, 5, 70)
    if xe: o += xe_dap(1190, 852, .74, c_xe, False, p)
    if t != "ngay": o += bong_den(1080, 384, 40, uid + "bd", 330, .6)
    if t == "mua": o += vung(p, [(700, 960, 260), (1300, 1010, 190)]) + mua(80, 4)
    return o


def nha_trong(t, uid, lich=("23", "THÁNG 9", "1999"), co_tv=True):
    dem = t == "dem"; p = TIME["dem" if dem else "ngay"]; v = "#6d7f6a" if dem else "#b9c4a2"
    o = tuong_voi(v, 790, 5, "#4a5f58" if dem else "#7f9a86") + san_gach(790, "#8a5f48" if dem else "#c08a68", "#7a5240" if dem else "#a87454")
    o += R(150, 200, 300, 270, "#0d1730" if dem else "#a8d4e4", INK, 10, 3) + (E(360, 270, 34, 34, "#f3ecc8", INK, 4) if dem else dua(300, 470, 210, TIME["ngay"], 16, .5)) + "".join(P(f"M{150+k*50},200 l0,270", "none", INK, 8) for k in range(1, 6)) + P("M130,190 L250,190 Q230,340 140,460 Z M470,190 L350,190 Q370,340 460,460 Z", am("#c9a24a", p), INK, 6)
    o += lich_tuong(600, 230, 1.15, p, *lich) + R(730, 210, 190, 140, am("#6b4c33", p), INK, 7, 4) + R(746, 226, 158, 108, "#cfe0e0", INK, 4, 2) + E(796, 276, 18, 20, DA_T, INK, 4) + E(846, 270, 18, 20, DA_N, INK, 4) + P("M774,330 q22,-40 44,0 M824,330 q22,-46 44,0", AO_T, INK, 4)
    o += R(1010, 250, 230, 34, am("#7a4a2c", p), INK, 6, 3) + nhang(1080, 250, .8) + nhang(1100, 250, .8) + R(1140, 170, 66, 80, am("#a8322a", p), INK, 5, 2) + den(1050, 250, uid + "dd", .5, 160, .5)
    o += ke_do(1700, 800, 330, 520, p, 4, 6) + (tivi(1420, 690, .95, p, dem, uid + "tv") if co_tv else den(1420, 690, uid + "tv", 1.0, 260, .6 if dem else .15)) + ban_go(1420, 800, 330, 110, p) + quat(1210, 800, .95, p)
    o += ban_go(930, 960, 620, 150, p, "#9a6a42") + chen(820, 784, .36) + chen(1040, 784, .36) + E(930, 782, 76, 18, "#d8dce0", INK, 5) + P("M880,780 q50,-34 100,0", "#8fae5c", INK, 4) + R(1130, 726, 40, 60, am("#3f6f9a", p), INK, 5, 8)
    o += ghe_dau(560, 980, 1.1, p) + ghe_dau(1310, 990, 1.1, p, "#2f6f9f") + dep(260, 1010, .9, p) + G(R(-60, -120, 120, 120, am("#c96a5a", p), INK, 6, 18) + P("M-30,-120 q30,-50 60,0", "none", INK, 7), "translate(130,980)")
    o += bong_den(930, -10, 150, uid + "b", 620 if dem else 200, .75 if dem else .2)
    return o + (toi(.16, "#0a1020") if dem else P("M150,200 L450,200 L900,1080 L380,1080 Z", "#fff6d0", "none", 0, 'opacity=".13"'))


def hem_dau(t, uid, bang="HẺM CÂY VÚ SỮA"):
    p = TIME[t]; o = troi(uid, t) + rang_xa(620, p, 100) + pho_nha(-40, 800, 620, 400, p, "#c9ab84", None, uid + "a") + pho_nha(1370, 800, 640, 380, p, "#93aaa6", None, uid + "b", mai="ngoi") + dat_(800, p)
    o += P("M590,800 L820,560 L1130,560 L1360,800 Z", am("#a08d74", p), INK, 6) + P("M586,800 L586,330 L820,470 L820,560 Z", am("#a8957a", p), INK, 6) + P("M1364,800 L1364,330 L1130,470 L1130,560 Z", am("#8f8a78", p), INK, 6) + R(820, 480, 310, 84, p["s2"], "none", 0, 0) + rang_xa(562, p, 50).replace('width="1920"', 'width="0"')[:0]
    o += pho_nha(850, 562, 110, 70, p, "#b9a88a") + pho_nha(1000, 562, 100, 64, p, "#a8b0a0") + cay_lon(1290, 830, p, 1.0, 21) + "".join(E(1290 + a, 830 + b, 17, 19, am("#8a5a8f", p), INK, 3) for a, b in [(-250, -560), (-120, -520), (60, -540), (190, -570), (270, -620), (-40, -600), (130, -640), (-200, -650)])
    o += R(604, 560, 14, 270, am("#6b6a66", p), INK, 4, 2) + bang_hieu(720, 520, 310, 84, bang, p, "#2f5f8f", size=33)
    # quán nước chị Bảy
    o += P("M120,560 L560,540 L600,640 L90,664 Z", am("#4f7fae", p), INK, 7) + "".join(P(f"M{120+k*88},{560-k*4} L{90+k*102},{660-k*4}", "none", am("#dfe8ee", p), 12) for k in range(1, 5)) + P("M120,650 L120,900 M556,640 L556,890", "none", INK, 11) + ban_go(330, 900, 380, 130, p) + "".join(R(200 + k * 46, 696, 28, 52, am(c, p), INK, 4, 6) for k, c in enumerate(("#d6722c", "#7a3a1c", "#e8c84a", "#5f9a5a", "#d8dcdc"))) + E(450, 742, 34, 12, am("#c9cfd2", p), INK, 4) + ghe_dau(180, 940, .95, p) + ghe_dau(480, 950, .95, p) + ghe_dau(620, 920, .9, p, "#2f6f9f")
    o += cot_dien(1600, 850, 640, p, 1, t != "mua", uid + "x") + day_dien([(-200, 240), (1600, 232), (2300, 230)]) + chau(1480, 850, .8, p) + cho(1700, 950, .62, p, lat=True) + co_bui(1500, 1920, 1074, p, 5, 60)
    if t != "chieu": o += bong_den(340, 600, 40, uid + "q", 300, .6)
    if t == "mua": o += vung(p, [(900, 930, 260), (500, 1020, 200), (1330, 1000, 180)]) + mua(80, 8)
    return o


def hem(t, uid):
    p = TIME[t]; r = random.Random(8); o = troi(uid, t) + rang_xa(560, p, 90)
    o += P("M760,560 L1160,560 L1920,1080 L0,1080 Z", am("#a08d74", p), INK, 6) + "".join(P(f"M{960+(k-4)*46},560 L{960+(k-4)*250},1080", "none", am("#8a785f", p), 4) for k in range(9)) + "".join(P(f"M{760-(y-560)*1.46:.0f},{y} L{1160+(y-560)*1.46:.0f},{y}", "none", am("#8a785f", p), 4) for y in (590, 640, 720, 840, 1000))
    for sg in (1, -1):
        m = lambda x: 960 - sg * x
        for a, b, c, i in ((960, 640, "#c9ab84", 0), (640, 400, "#8fa8a4", 1), (400, 200, "#b88f7a", 2)):
            ya, yb = 560 + (a - 200) * .684, 560 + (b - 200) * .684; ha, hb = (a - 200) * .86 + 160, (b - 200) * .86 + 160; cc = am(c if sg > 0 else ("#a8b48f", "#c8a070", "#8f9ab0")[i], p)
            o += P(f"M{m(a)},{ya:.0f} L{m(a)},{ya-ha:.0f} L{m(b)},{yb-hb:.0f} L{m(b)},{yb:.0f} Z", cc, INK, 7) + P(f"M{m(a)},{ya-ha:.0f} L{m(b)},{yb-hb:.0f} L{m(b-30)},{yb-hb+30:.0f} L{m(a-70)},{ya-ha+54:.0f} Z", am("#7a6a5c", p), INK, 6)
            u, v_ = a - (a - b) * .3, a - (a - b) * .68; yu, yv = 560 + (u - 200) * .684, 560 + (v_ - 200) * .684; hu, hv_ = ((u - 200) * .86 + 160) * .6, ((v_ - 200) * .86 + 160) * .6
            lit = p["lamp"] > .5 and (i + sg) % 2; o += P(f"M{m(u)},{yu:.0f} L{m(u)},{yu-hu:.0f} L{m(v_)},{yv-hv_:.0f} L{m(v_)},{yv:.0f} Z", p["glass"] if lit else am("#4f6f78", p), INK, 6) + P(f"M{m((u+v_)/2)},{(yu+yv)/2:.0f} l0,{-(hu+hv_)/2:.0f}", "none", INK, 5)
            if lit: o += glow(f"{uid}{i}{sg}", int(m((u + v_) / 2)), int(yu - hu * .5), 240, .5)
    o += day_phoi(330, 760, 300, p, 9, 4) + day_dien([(-80, 60), (640, 250), (1280, 260), (2000, 70)]) + cot_dien(1330, 700, 520, p, .8, p["lamp"] > .3, uid + "k") + chau(300, 950, 1.1, p) + chau(470, 850, .85, p, "#e8b93a") + chau(1560, 900, 1.0, p, "#d9468a") + lu(1720, 1000, .95, p) + ghe_dau(1440, 960, 1.0, p) + ghe_dau(420, 1010, 1.05, p, "#2f6f9f") + dep(1290, 850, .6, p) + ga(690, 800, .42, p) + meo(560, 770, .5, p)
    if t == "mua": o += vung(p, [(900, 900, 260), (1130, 720, 130), (600, 1030, 230)]) + mua(80, 6)
    return o


def cong_nha(t, uid, xe=None):
    p = TIME[t]; o = troi(uid, t) + rang_xa(600, p, 110) + dua(1700, 800, 520, p, 30) + dat_(810, p)
    o += pho_nha(520, 800, 880, 400, p, "#d6bd8c", None, uid + "n", "#4f7f6a", False, "ngoi") + chau(600, 806, .7, p) + chau(1330, 806, .7, p, "#e8b93a")
    w = am("#b9ad98", p)
    for a, b in ((-20, 660), (1190, 1940)): o += R(a, 600, b - a, 230, w, INK, 7, 0) + loang((a + b) / 2, 720, 200, 60, "#000", .13, a + 30) + R(a, 584, b - a, 30, HV_D(w), INK, 6, 3) + "".join(P(f"M{a+40+k*70},830 l0,-56 l34,0 l0,56", "none", HV_D(w), 5) for k in range(int((b - a) / 70)))
    for x in (640, 1150): o += R(x, 500, 74, 336, am("#c9bfa8", p), INK, 8, 2) + R(x - 12, 484, 98, 34, am("#a8553a", p), INK, 6, 3)
    o += G("".join(R(k * 40, 0, 14, 260, am("#3f6f5a", p), INK, 4, 3) + E(k * 40 + 7, -8, 11, 13, am("#3f6f5a", p), INK, 3) for k in range(6)) + R(-4, 60, 236, 14, am("#3f6f5a", p), INK, 4, 2) + R(-4, 190, 236, 14, am("#3f6f5a", p), INK, 4, 2), "translate(716,574)")
    o += G("".join(R(k * 22, -k * 9, 12, 262 + k * 12, am("#3f6f5a", p), INK, 4, 3) for k in range(6)), "translate(1030,574)")
    o += bong_giay(560, 330, 760, 210, p, "#d9468a", 4) + bong_giay(1290, 470, 330, 150, p, "#d9468a", 8) + "".join(E(x, y, 9, 6, am("#d9468a", p), INK, 2) for x, y in [(700, 880), (810, 930), (960, 890), (1080, 960), (1230, 900), (1400, 940)])
    o += lu(260, 890, .95, p) + ghe_dau(1420, 920, 1.0, p) + ga(1580, 960, .55, p, lat=True) + dep(980, 862, .7, p, "#8a6fae") + co_bui(0, 260, 1070, p, 7, 60)
    if p["lamp"] > .3: o += bong_den(960, 420, 50, uid + "b", 300, .6)
    if xe: o += xe_dap(620, 960, .82, xe, False, p)
    return o


def ban_tho_nho(x, y, p, uid, chan_dung=""):
    """chan_dung: SVG quanh gốc (0,0), cao khoảng 300 px."""
    return R(x - 260, y, 520, 40, "#7a3a26", INK, 7, 3) + P(f"M{x-240},{y+40} L{x-240},{y+330} M{x+240},{y+40} L{x+240},{y+330}", "none", "#5a2a1c", 20) + "".join(P(f"M{x-250+k*62},{y+40} q32,46 62,0", "#a8322a", INK, 4) for k in range(8)) + R(x - 86, y - 250, 172, 216, "#3a2217", INK, 8, 4) + R(x - 68, y - 232, 136, 180, "#4a5f68", INK, 4, 2) + f'<clipPath id="k{uid}"><rect x="{x-66}" y="{y-230}" width="132" height="176"/></clipPath><g clip-path="url(#k{uid})">{G(chan_dung, f"translate({x},{y-150}) scale(.42)")}</g>' + nhang(x - 170, y, 1.1) + nhang(x - 150, y, 1.1) + den(x + 160, y, uid + "l", .75, 300, .7) + chen(x + 100, y, .3)


def nha_tho(t, uid, chan_dung="", lich=("25", "THÁNG 9", "1999"), khen=None, ao=False):
    """Gian giữa có bàn thờ, mâm cơm. khen: 3 dòng chữ trên giấy khen treo tường; ao: treo áo dài trắng."""
    dem = t == "dem"; p = TIME["dem" if dem else "ngay"]; o = tuong_voi("#7f6f5a" if dem else "#cdb58e", 800, 9, "#4f5f5a" if dem else "#6f8f80") + san_gach(800, "#7f5644" if dem else "#b98464", "#6d4838" if dem else "#a06f50")
    o += ban_tho_nho(960, 470, p, uid, chan_dung) + R(130, 220, 270, 300, "#101c34" if dem else "#f2b27a", INK, 10, 3) + "".join(P(f"M{130+k*54},220 l0,300", "none", INK, 8) for k in range(1, 5)) + bong_giay(130, 440, 270, 70, p) + P("M110,206 L230,206 Q210,380 120,520 Z M420,206 L300,206 Q320,380 410,520 Z", am("#a86a8a", p), INK, 6)
    o += lich_tuong(560, 250, 1.05, p, *lich)
    if khen: o += R(1330, 260, 180, 130, am("#6b4c33", p), INK, 6, 3) + R(1342, 272, 156, 106, am("#f6efdc", p), INK, 3, 2) + chu(1420, 308, khen[0], 21, am("#a8322a", p), "middle", kieu=DAM) + chu(1420, 338, khen[1], 20, am("#3a3638", p), "middle") + chu(1420, 366, khen[2], 20, am("#3a3638", p), "middle")
    if ao: o += G(P("M0,0 L40,28 L150,28 L190,0 L160,40 L170,300 L20,300 L30,40 Z", am("#f4f1e6", p), INK, 6) + P("M95,-34 L95,8 M60,14 L130,14", "none", INK, 6), "translate(1590,250)")
    o += R(1560, 560, 280, 250, am("#6b4c33", p), INK, 8, 4) + R(1580, 580, 240, 100, am("#7f5c40", p), INK, 5, 3) + R(1580, 694, 240, 100, am("#7f5c40", p), INK, 5, 3) + "".join(R(1600 + k * 34, 494, 26, 66, am(c, p), INK, 4, 2) for k, c in enumerate(("#c96a5a", "#4f7fae", "#d8b04a", "#5f8f6a", "#e8e2d2")))
    o += ban_go(760, 980, 560, 130, p, "#8a5a3a") + chen(620, 832, .46, "#fbf8ee", True) + chen(900, 832, .46, "#fbf8ee", True) + E(760, 832, 70, 17, "#d8dce0", INK, 5) + P("M716,830 q44,-34 88,0", "#c98a4a", INK, 4) + P("M560,836 l60,-6 M930,836 l60,-6", "none", am("#a8703a", p), 6) + ghe_dau(420, 1000, 1.15, p) + ghe_dau(1110, 1000, 1.15, p) + R(170, 860, 170, 130, am("#a08a5a", p), INK, 6, 10) + "".join(P(f"M170,{880+k*26} l170,0", "none", am("#7f6a42", p), 5) for k in range(4))
    return o + bong_den(960, -10, 90, uid + "b", 640 if dem else 260, .7 if dem else .25) + (toi(.14, "#0a1020") if dem else "")


def duong(t, uid, xe="", nguoi="", nhang_=False):
    p = TIME[t]; o = troi(uid, t) + rang_xa(560, p, 80) + f'<rect y="560" width="1920" height="520" fill="{p["grass"]}"/>' + "".join(P(f"M0,{y} L1920,{y-10}", "none", p["grass2"], 6) for y in (590, 620, 660)) + E(420, 640, 340, 26, p["water"], INK, 4) + E(1500, 610, 300, 20, p["water"], INK, 4) + dua(260, 620, 260, p, 20, .5) + dua(1660, 600, 220, p, -14, .45)
    o += P("M0,790 L1920,760 L1920,930 L0,980 Z", am("#8d8172", p), INK, 7) + "".join(P(f"M{k*250+40},{880-k*4} l130,-3 l0,12 l-130,3 Z", am("#cfc4aa", p), "none", 0) for k in range(8)) + co_bui(-20, 1940, 792, p, 3, 60) + co_bui(-20, 1940, 1080, p, 6, 130)
    o += "".join(cot_dien(x, b, h, p, s, d, uid + str(x)) for x, b, h, s, d in ((1330, 800, 620, 1, p["lamp"] > .3), (560, 806, 560, .9, False))) + day_dien([(-300, 280), (560, 282), (1330, 216), (2100, 230)]) + (nhang(1296, 806, .8) + nhang(1310, 806, .8) if nhang_ else "")
    o += xe + nguoi
    if t == "mua": o += vung(p, [(500, 900, 240), (1100, 860, 200), (1600, 850, 160)]) + mua(110, 2)
    return o


def xe_may(x, y, s, p): return G(E(-150, -60, 60, 60, "none", INK, 26) + E(160, -60, 60, 60, "none", INK, 26) + E(-150, -60, 22, 22, am("#9aa2a6", p), INK, 5) + E(160, -60, 22, 22, am("#9aa2a6", p), INK, 5) + P("M-190,-150 Q-120,-190 -20,-150 L40,-110 L110,-190 L150,-190 L120,-90 L20,-60 L-80,-60 Z", am("#a8322a", p), INK, 7) + P("M-180,-170 L0,-166 L-10,-146 L-176,-146 Z", am("#2c2320", p), INK, 6) + P("M130,-190 L110,-262 L70,-270", "none", INK, 11) + E(150, -200, 24, 24, "#ffe8a8", INK, 6), f"translate({x},{y}) scale({s})")


def truong(uid, t="chieu", ten="TRƯỜNG TRUNG HỌC CƠ SỞ"):
    p = TIME[t]; o = troi(uid, t) + rang_xa(600, p, 90) + dat_(810, p); c = am("#e0c480", p)
    o += R(180, 330, 1560, 470, c, INK, 8, 0) + P("M140,346 L240,220 L1680,220 L1780,346 Z", am("#a8553a", p), INK, 8) + "".join(P(f"M{240+k*80},222 L{140+k*91},344", "none", am("#7a3a28", p), 5) for k in range(1, 18)) + R(180, 550, 1560, 26, HV_D(c), INK, 5, 0)
    o += "".join(R(240 + k * 190, y, 110, h, am("#4f7f8a", p), INK, 6, 2) + P(f"M{295+k*190},{y} l0,{h}", "none", INK, 4) for k in range(8) for y, h in ((390, 120), (610, 190)))
    o += R(400, 560, 60, 270, am("#c9bfa8", p), INK, 7, 2) + R(1460, 560, 60, 270, am("#c9bfa8", p), INK, 7, 2) + P("M400,560 Q960,400 1520,560 L1520,500 Q960,340 400,500 Z", am("#2f5f8f", p), INK, 7) + f'<path id="cv{uid}" d="M470,540 Q960,396 1450,540" fill="none"/><text font-size="44" {DAM} fill="#fff4d8"><textPath href="#cv{uid}" startOffset="50%" text-anchor="middle">{ten}</textPath></text>'
    o += cay_lon(1700, 850, p, .95, 14).replace(p["leaf"], "#a8452f").replace(p["leaf2"], "#7f3a2a") + R(940, 470, 10, 330, am("#8f9699", p), INK, 3, 2) + f'<g class="mv-sway">{P("M950,474 L1070,490 L1070,560 L950,546 Z", am("#d6322c", p), INK, 4) + P("M1008,496 l5,14 l15,1 l-12,9 l4,15 l-12,-9 l-12,9 l4,-15 l-12,-9 l15,-1 Z", "#ffd84a", "none", 0)}</g>'
    o += chau(560, 830, .85, p) + chau(1370, 830, .85, p, "#e8b93a") + "".join(xe_dap(x, 880, .42, cc, False, p, no_do=False) for x, cc in ((190, "#c96a5a"), (300, "#5f8fae"))) + ghe_dau(1600, 900, .9, p)
    return o


long_den = lambda x, y, s, c="#e0302a", sang=True, uid="ld": (glow(uid, x, y, int(260 * s), .7, "#ff9a5a") if sang else "") + G("".join(P(f"M0,-100 L24,-30 L0,0 L-24,-30 Z", c if k % 2 else "#f2b13a", INK, 5, f'transform="rotate({k*72})"') for k in range(5)) + E(0, 0, 112, 112, "none", INK, 6) + E(0, 0, 24, 24, "#ffe08a", INK, 4), f"translate({x},{y}) scale({s})")


co = lambda uid, t: troi(uid, t) + rang_xa(700, TIME[t], 100) + dat_(860, TIME[t])


def c(g, age, hair, hc, top, tc, bc, skin, *ex): return {"gender": g, "age": age, "hair": hair, "hair_color": hc, "top": top, "top_color": tc, "bottom_color": bc, "skin": skin, "extras": list(ex)}


# ================================================================== CẢNH MIỀN LÁ, SÔNG RẠCH (rút từ Lớp học đêm)
from ve import DAM
PH = 'font-family="Baloo,Baloo 2,Arial" font-weight="600" font-style="italic"'
LICH = ("12", "THÁNG 8", "1985"); MA = "#cfdedd"
phan = lambda x, y, t, s=60, f="#f1f4ee", neo="start", r=0: chu(x, y, t, s, f, neo, r, kieu=PH)

def vach_la(x, y, w, h, c, seed=1):
    r = random.Random(seed); o = R(x, y, w, h, c, INK, 7, 0)
    for k in range(int(w / 34)): o += P(f"M{x+k*34+r.uniform(-4,4):.0f},{y+3} l{r.uniform(-8,8):.0f},{h-6}", "none", HV_D(c, .82), 5)
    return o + "".join(P(f"M{x},{y+h*q:.0f} l{w},0", "none", HV_D(c, .6), 9) for q in (.33, .7))

CAU = ("Con cò mà đi ăn đêm,", "Đậu phải cành mềm,", "lộn cổ xuống ao.")
def bang_den(x, y, w, h, s=1.0, chu_=True, op=1, tit="Bài mới"):
    return R(x - 18, y - 18, w + 36, h + 36, "#7a5a38", INK, 8, 5) + R(x, y, w, h, "#24382f", INK, 6, 3) + E(x + w * .7, y + h * .7, w * .24, h * .16, "#5f7a6c", "none", 0, 'opacity=".25"') + (f'<g opacity="{op}">' + phan(x + w / 2, y + 66 * s, tit, 46 * s, "#ffe9a8", "middle") + "".join(phan(x + 40 * s, y + (142 + k * 78) * s, c, 44 * s) for k, c in enumerate(CAU)) + "</g>" if chu_ else "") + R(x - 10, y + h + 14, w + 20, 16, "#8f6a44", INK, 5, 2)


def ban_hoc(x, y, s, p, gay=False):
    g = am("#8a6238", p); return G(R(-190, -120, 380, 26, g, INK, 6, 3) + R(-170, -94, 340, 40, HV_D(g), INK, 5, 0) + P("M-160,-54 L-170,0 M160,-54 L170,0", "none", INK, 20) + P("M-160,-54 L-170,0 M160,-54 L170,0", "none", g, 11), f"translate({x},{y}) scale({s}) rotate({-13 if gay else 0})")

def bo_xa(p, sang=False, uid="bx", nha=True):
    o = rang_xa(540, p, 110) + f'<rect y="536" width="1920" height="40" fill="{p["grass"]}"/>' + P("M0,536 L1920,536", "none", INK, 5) + dua(1640, 540, 230, p, 14, .45) + dua(240, 540, 250, p, -12, .45) + nha_la(420, 540, 190, 110, p, uid=uid + "n")
    if not nha: return o
    o += R(1190, 456, 280, 84, am("#8c7a4e", p), INK, 5, 0) + P("M1160,462 Q1200,400 1240,386 L1420,386 Q1470,400 1500,462 Z", am("#75663f", p), INK, 5) + "".join(R(x, 480, 34, 30, p["glass"] if sang else "#16110d", INK, 4, 0) for x in (1215, 1265, 1375, 1420)) + R(1312, 474, 44, 66, p["glass"] if sang else "#16110d", INK, 4, 0)
    return o + (glow(uid + "g", 1330, 500, 260, .8) if sang else "")


def ben(t, uid):
    p = TIME[t]; o = troi(uid, t) + bo_xa(p, False, uid) + nuoc(576, 250, p, 3) + dat_(810, p) + cay_lon(150, 860, p, 1.0, 11) + "".join(P(f"M{x},{860} q4,-50 0,-{h}", "none", INK, 13) + P(f"M{x},{860} q4,-50 0,-{h}", "none", am("#6b5a44", p), 7) for x, h in ((40, 60), (90, 90), (250, 84), (300, 60), (340, 44)))
    o += ghe(1400, 800, 620, p, False, False, uid + "g") + "".join(P(f"M{x},940 L{x},{y}", "none", INK, 26) + P(f"M{x},940 L{x},{y}", "none", am("#7a5f3f", p), 15) for x, y in ((1010, 700), (1330, 720), (1640, 700))) + P("M960,860 L1700,850 L1760,920 L930,935 Z", am("#8a6a48", p), INK, 7) + "".join(P(f"M{985+k*60},{859} l-16,72", "none", am("#5f4830", p), 5) for k in range(1, 12)) + P("M1330,730 q-60,60 -90,70", "none", am("#c9b98a", p), 6)
    o += lu(560, 880, .8, p) + ghe_dau(700, 930, .95, p) + bang_hieu(860, 560, 190, 66, "BẾN ĐÒ", p, "#5a4632", size=34) + P("M800,626 L800,850 M920,626 L920,850", "none", INK, 13) + co_bui(1720, 1930, 1070, p, 5, 80) + dep(640, 960, .8, p)
    if p["lamp"] > .3 and t != "mua": o += den_bao(1010, 640, .8, uid + "b", 280, .6)
    if t == "mua": o += vung(p, [(700, 1000, 220), (1300, 1010, 170)]) + mua(90, 4)
    return o

def kinh(t, uid):
    p = TIME[t]; o = troi(uid, t) + bo_xa(p, False, uid) + nuoc(576, 510, p, 6) + "".join(P(f"M{x},{y} q30,-26 60,0 q-30,16 -60,0 Z", am("#5f8a4a", p), INK, 4) + E(x + 30, y - 22, 9, 12, am("#a88ac0", p), INK, 3) for x, y in ((180, 760), (320, 900), (1620, 720), (1760, 880), (1500, 1000)))
    if t == "mua": o += mua(110, 7)
    g = am("#7a5236", p); th = P("M430,800 Q960,900 1500,796 L1580,770 Q1500,1010 1240,1010 L700,1010 Q470,1000 360,776 Z", g, INK, 9) + P("M440,850 Q960,940 1500,846 M480,910 Q960,980 1450,906", "none", HV_D(g), 7) + P("M430,800 Q960,900 1500,796", "none", am("#a87850", p), 13) + "".join(E(x, 1016, 210, 13, "none", p["rip"], 5) for x in (560, 960, 1380))
    return o, th

def nha_la_trong(uid, lich=("12", "THÁNG 8", "1985")):
    """Nhà bà Sáu: vách lá, nền đất, đèn dầu (ấp sâu năm 1985 chưa có điện)."""
    p = TIME["dem"]; v = "#7d6a44"; o = R(0, 0, 1920, 1080, v, "none", 0, 0) + vach_la(-10, -10, 1940, 800, v, 21) + "".join(P(f"M{x},-10 L{x},790", "none", INK, 32) + P(f"M{x},-10 L{x},790", "none", HV_D(v, .72), 20) for x in (520, 1330)) + P("M0,70 L1920,70", "none", INK, 28) + P("M0,70 L1920,70", "none", HV_D(v, .7), 16)
    o += R(130, 220, 290, 250, "#0d1730", INK, 10, 3) + E(340, 290, 32, 32, "#f3ecc8", INK, 4) + "".join(P(f"M{130+k*58},220 l0,250", "none", INK, 9) for k in range(1, 5)) + lich_tuong(640, 230, 1.1, p, *lich) + G(E(0, 0, 92, 34, "#c9a45c", INK, 6) + P("M-92,0 L0,-84 L92,0", "#d8b66c", INK, 6) + "".join(P(f"M0,-80 L{x},2", "none", "#a8843f", 3) for x in (-60, -28, 0, 28, 60)), "translate(880,310)")
    o += R(1010, 260, 250, 32, "#6b4a30", INK, 6, 3) + nhang(1080, 260, .8) + nhang(1104, 260, .8) + R(1150, 180, 70, 80, "#a8322a", INK, 5, 2) + den(1045, 260, uid + "d", .5, 160, .5)
    o += f'<rect y="790" width="1920" height="290" fill="#6a5238"/>' + P("M0,790 L1920,790", "none", INK, 8) + "".join(loang(x, y, 210, 34, "#000", .2, x) for x, y in ((380, 900), (1180, 1000), (1700, 900)))
    o += R(1400, 560, 460, 30, "#8a6238", INK, 7, 4) + "".join(P(f"M{x},590 L{x},800", "none", INK, 24) + P(f"M{x},590 L{x},800", "none", "#7a5632", 13) for x in (1430, 1830)) + P("M1420,560 L1420,430 Q1630,400 1840,430 L1840,560", "none", "#d9d3c4", 6) + P("M1400,560 Q1640,520 1860,560 L1860,470 Q1640,360 1400,470 Z", "#d9d3c4", INK, 7, 'opacity=".55"') + R(1420, 520, 150, 42, "#c96a5a", INK, 6, 18) + lu(1240, 850, .75, p)
    o += ban_go(900, 960, 620, 150, p, "#9a6a42") + chen(760, 784, .36) + chen(1030, 784, .36) + E(890, 782, 76, 18, "#d8dce0", INK, 5) + P("M840,780 q50,-34 100,0", "#8fae5c", INK, 4) + den(1130, 806, uid + "b", .85, 560, .8)
    o += ghe_dau(530, 980, 1.1, p) + ghe_dau(1290, 990, 1.1, p, "#8a6238") + dep(260, 1010, .9, p) + G(R(-60, -120, 120, 120, "#7a4a2c", INK, 6, 14) + P("M-30,-120 q30,-50 60,0", "none", INK, 7), "translate(130,980)")
    return o + toi(.1, "#0a1020")

bong_be = lambda x, y, s=1.0, c="#dff2ff": G(E(0, -150, 62, 68, c, "none", 0) + P("M-90,60 Q-90,-80 0,-84 Q90,-80 90,60 Z", c, "none", 0), f"translate({x},{y}) scale({s})")

tich = lambda x, y, s=1.0: P(f"M{x},{y} l{18*s},{22*s} l{40*s},{-56*s}", "none", "#c8281e", 9 * s)

phan_vien = lambda x, y, s, r=0: G(R(-110, -30, 220, 60, "#f6f6ee", INK, 9, 14) + R(-96, -20, 190, 12, "#ffffff", "none", 0, 6) + E(108, 0, 12, 28, "#dcdcd0", INK, 6), f"translate({x},{y}) rotate({r}) scale({s})")

dua_ = lambda r: G(R(-300, -9, 600, 18, "#a8703a", INK, 6, 6) + R(210, -9, 90, 18, "#5a2a1c", INK, 6, 6), f"rotate({r})")

nam = lambda sk, ao: R(-190, -120, 400, 250, sk, INK, 11, 100) + "".join(R(-186 + k * 100, -170, 94, 190, sk, INK, 9, 44) for k in range(4)) + P("M-120,60 Q0,20 130,60", "none", HV_D(sk), 9) + P("M-150,120 L-190,620 L210,620 L160,120 Z", ao, INK, 11)

long_tay = P("M-250,620 L-230,330 Q-330,220 -300,90 Q-290,-60 -190,-90 L190,-90 Q290,-40 280,110 Q280,260 220,340 L240,620 Z", DA_N, INK, 12) + "".join(R(-216 + k * 112, -390 + abs(k - 1.4) * 44, 100, 360, DA_N, INK, 10, 48) for k in range(4)) + G(R(-48, -210, 96, 270, DA_N, INK, 10, 46), "translate(-290,150) rotate(-42)") + R(-206, -110, 420, 130, DA_N, "none", 0, 40) + P("M-170,60 Q-20,10 180,60 M-150,170 Q0,110 150,200", "none", HV_D(DA_N), 9)

giot_ = lambda ds, y, roi: "".join(f'<g style="animation:mv-giot 1.5s linear {-k*.36}s infinite;--roi:{roi}px">{P(f"M{x},{y} q-13,28 0,40 q13,-10 0,-40 Z", "#cfe8f0", INK, 4)}</g>' for k, x in enumerate(ds))

def song(uid, t):
    p = TIME[t]; o = troi(uid, t) + rang_xa(330, p, 70) + nuoc(330, 760, p, 9) + "".join(f'<g {lap("mv-may", 7+k*2, "0 0", "linear", False)}>{P(f"M{x},{y} q120,-16 240,0 t240,0", "none", p["rip"], 9)}</g>' for k, (x, y) in enumerate(((200, 460), (900, 560), (400, 700), (1100, 820))))
    if t == "dem": o += "".join(P(f"M{420-w},{y} l{2*w},0", "none", "#f3ecc8", 12, 'opacity=".6"') for w, y in ((60, 390), (90, 430), (50, 470), (110, 520), (40, 566), (80, 620)))
    return o + ("" if t == "dem" else P("M620,1100 L900,640 Q960,560 1020,640 L1300,1100 Z", am("#7a5236", p), INK, 12) + P("M740,1100 L940,700 L980,700 L1180,1100 Z", am("#a87850", p), INK, 8))


# ================================================================== VÙNG NÚI, SÂN NHÀ LÁ, LU, GIẾNG (rút từ Lu nước đầy)
MA = "#cfdedd"
def nui(y, p, xa=True):
    """Dãy Bảy Núi: ba lớp núi tròn, có đá."""
    a, b = HV_L(p["far"], .72) if xa else p["far"], p["far"]
    o = P(f"M-20,{y} Q180,{y-250} 420,{y-330} Q560,{y-380} 700,{y-240} Q900,{y-90} 1060,{y-210} Q1240,{y-430} 1440,{y-400} Q1660,{y-330} 1940,{y-120} L1940,{y} Z", a, INK, 6)
    o += P(f"M-20,{y} Q200,{y-120} 420,{y-160} Q640,{y-190} 860,{y-70} Q1100,{y-30} 1300,{y-150} Q1560,{y-220} 1940,{y-40} L1940,{y} Z", b, INK, 6)
    return o + "".join(P(f"M{x},{y-h} q26,-30 52,0 l-6,20 l-40,0 Z", am("#9a948a", p), INK, 4) for x, h in ((330, 220), (480, 270), (1290, 290), (1480, 320), (620, 120), (1380, 110), (1600, 120))) + "".join(E(x, y - h, 34, 26, p["leaf"], INK, 4) for x, h in ((200, 70), (260, 84), (760, 60), (1120, 40), (1240, 80), (1700, 96), (1760, 76)))


def HV_L(c, k):
    n = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; return "#%02x%02x%02x" % tuple(int(v * k + 170 * (1 - k)) for v in n)


def thot_not(x, base, h, p, s=1.0):
    """Cây thốt nốt."""
    o = P(f"M{x},{base} Q{x+6},{base-h*.5} {x},{base-h}", "none", INK, 26 * s) + P(f"M{x},{base} Q{x+6},{base-h*.5} {x},{base-h}", "none", p["trunk"], 16 * s)
    for k in range(13):
        a = math.radians(-200 + k * 18.5); q = (92 + k % 3 * 10) * s; u, v = x + math.cos(a) * q, base - h + math.sin(a) * q
        o += P(f"M{x},{base-h} L{u-math.sin(a)*20*s:.0f},{v+math.cos(a)*20*s:.0f} L{u+math.cos(a)*22*s:.0f},{v+math.sin(a)*22*s:.0f} L{u+math.sin(a)*20*s:.0f},{v-math.cos(a)*20*s:.0f} Z", p["leaf"] if k % 2 else p["leaf2"], INK, 4)
    return o + "".join(E(x + a * s, base - h + 26 * s, 13 * s, 13 * s, am("#4a2f2a", p), INK, 3) for a in (-20, 6, 28))


def nut_dat(p, y=800, seed=4):
    r = random.Random(seed); return "".join(P(f"M{x:.0f},{q:.0f} l{r.uniform(20,60):.0f},{r.uniform(-14,16):.0f} l{r.uniform(20,50):.0f},{r.uniform(-12,18):.0f} m-40,0 l{r.uniform(-20,20):.0f},{r.uniform(18,34):.0f}", "none", p["soil2"], 5) for x, q in ((r.uniform(0, 1850), r.uniform(y + 20, 1060)) for _ in range(20)))


def lu_to(x, y, s, p, uid="lt", day=False):
    return G(lu(0, 0, 1, p, False) + (E(0, -190, 54, 11, am("#7fb4c4", p), INK, 3) if day else ""), f"translate({x},{y}) scale({s})")


def xom(t, uid):
    p = TIME[t]; o = troi(uid, t) + nui(664, p) + thot_not(980, 660, 330, p, .8) + thot_not(80, 700, 460, p) + dat_(660, p) + (nut_dat(p, 680) if t != "mua" else "")
    for k, (x, w) in enumerate(((190, 300), (640, 280), (1130, 300), (1600, 290))):
        o += nha_la(x, 800, w, 180, p, uid=f"{uid}n{k}") + lu_to(x + w * .5 + 86, 830, .62, p, f"{uid}l{k}", True)
    o += P("M0,900 Q500,850 960,890 T1920,870 L1920,960 Q1400,980 960,970 T0,1000 Z", p["soil2"], "none", 0) + co_bui(0, 260, 1070, p, 3, 50) + co_bui(1640, 1930, 1074, p, 5, 50)
    if t != "mua": o += ga(860, 930, .5, p) + ga(940, 950, .36, p, "#d8b04a", True) if t == "ngay" else ""
    else: o += vung(p, [(500, 1000, 230), (1330, 1010, 260), (900, 880, 120)]) + mua(110, 4)
    return o

def san(t, uid):
    """Sân nhà: nhà lá bên trái, cái lu lớn bên phải (x=1240), bụi chuối, rào tre."""
    p = TIME[t]; o = troi(uid, t) + nui(600, p) + f'<rect y="590" width="1920" height="180" fill="{p["grass"]}"/>' + P("M0,592 L1920,592", "none", INK, 5) + thot_not(1700, 780, 540, p, 1.1) + dat_(760, p) + (nut_dat(p, 780, 9) if t != "mua" else "")
    o += "".join(P(f"M{x},{800} L{x+4},660", "none", INK, 16) + P(f"M{x},800 L{x+4},660", "none", am("#a08a5a", p), 9) for x in range(1390, 1920, 58)) + P("M1370,700 L1920,690 M1370,760 L1920,750", "none", INK, 14) + P("M1370,700 L1920,690 M1370,760 L1920,750", "none", am("#a08a5a", p), 8)
    v = am("#a58a58", p); o += vach_la(90, 400, 780, 420, v, 6) + R(400, 480, 170, 340, p["glass"] if p["lamp"] > .3 and t != "mua" else "#15110e", INK, 8, 2) + R(640, 520, 150, 130, p["glass"] if p["lamp"] > .3 else "#2b3a40", INK, 8, 2) + "".join(P(f"M{640+k*50},520 l0,130", "none", INK, 6) for k in (1, 2)) + R(180, 520, 150, 130, "#2b3a40", INK, 8, 2)
    o += P("M10,430 Q120,240 250,190 L730,190 Q860,240 960,430 Z", am("#93804a", p), INK, 9) + "".join(P(f"M{random.Random(k).uniform(130,840):.0f},{random.Random(k+99).uniform(220,410):.0f} l{(random.Random(k).uniform(130,840)-480)*.05:.0f},38", "none", am("#6d5d36", p), 5) for k in range(44)) + "".join(P(f"M{14+k*32},426 l{(-1)**k*6},34 l18,-16 Z", am("#93804a", p), INK, 4) for k in range(29))
    if p["lamp"] > .3 and t != "mua": o += glow(uid + "g", 485, 660, 330, .6)
    o += R(380, 814, 210, 26, am("#7a6248", p), INK, 6, 3) + dep(640, 850, .8, p) + ghe_dau(740, 860, .95, p, "#8a6238") + chuoi(1010, 830, p, 1.25) + chuoi(1120, 800, p, .9)
    o += E(1250, 900, 170, 26, "#4a3626" if t != "mua" else p["water"], "none", 0, 'opacity=".7"') + lu_to(1250, 900, 1.55, p, uid + "l", t == "mua") + G(P("M0,0 q40,-20 80,0 q-10,34 -40,34 q-30,0 -40,-34 Z", am("#7a5a3a", p), INK, 5) + P("M76,2 L160,-30", "none", INK, 13) + P("M76,2 L160,-30", "none", am("#a08a5a", p), 7), "translate(1390,900)")
    if t == "mua": o += vung(p, [(620, 980, 260), (1500, 1010, 220)]) + mua(110, 6)
    return o + co_bui(0, 200, 1072, p, 3, 60) + co_bui(1700, 1930, 1070, p, 8, 60)

def lu_can(uid, day=True, dem=False, trong_="", them=""):
    """Nhìn chếch từ trên xuống miệng lu."""
    c, c2 = ("#a8653f", "#6f4028") if not dem else ("#5f4236", "#3a2822"); o = nen(uid, "#c0a07a" if not dem else "#27304a", "#6a5238" if not dem else "#080b16") + P("M330,1100 Q180,760 420,470 L1500,470 Q1740,760 1590,1100 Z", c, INK, 14) + P("M300,800 Q960,960 1620,800", "none", c2, 12) + E(960, 470, 600, 220, c, INK, 14) + E(960, 476, 500, 172, "#14100e", INK, 10)
    if day: o += f'<clipPath id="{uid}c"><ellipse cx="960" cy="476" rx="496" ry="168"/></clipPath><g clip-path="url(#{uid}c)">' + E(960, 520, 500, 160, "#6fb0c4" if not dem else "#2f5a7a", INK, 7) + E(820, 480, 170, 34, "#d8f0f4" if not dem else "#8fb4d0", "none", 0, 'opacity=".6"') + "".join(f'<g {lap("mv-gon", 1.8+k*.5)}>{E(1010, 530, 130+k*110, 36+k*28, "none", "#e4f6f8" if not dem else "#a9c8e0", 5)}</g>' for k in range(3)) + "</g>"
    else: o += f'<clipPath id="{uid}c"><ellipse cx="960" cy="476" rx="496" ry="168"/></clipPath><g clip-path="url(#{uid}c)">' + E(960, 600, 420, 130, "#3a2a20", INK, 6) + P("M700,560 l60,30 l50,-14 l70,36 M1120,560 l-40,34 l40,30", "none", "#1a100c", 7) + trong_ + "</g>"
    return o + them + glow(uid + "l", 520, 140, 800, .35, "#ffe0a0" if not dem else "#bfd8ff")

bi_ = lambda x, y, s: G(E(0, 0, 50, 50, "#2f8fb4", INK, 9) + P("M-30,16 Q-6,-34 30,-10 Q6,8 -30,16 Z", "#8fe0e8", "none", 0) + E(-16, -18, 13, 10, "#ffffff", "none", 0), f"translate({x},{y}) scale({s})")

def cat_dat(uid):
    """Mặt cắt: lu trên mặt đất, nước rỉ xuống hầm giếng."""
    o = troi(uid, "dem") + R(-10, 300, 1940, 800, "#5a4230", INK, 10, 0) + "".join(E(random.Random(k).uniform(40, 1880), random.Random(k + 7).uniform(360, 1050), random.Random(k).uniform(14, 34), 14, "#4a3424", INK, 3) for k in range(34)) + P("M0,302 q60,-22 120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0", "none", "#7d6248", 13) + lu_to(960, 312, 1.5, pC) + R(700, 470, 520, 640, "#0b0807", INK, 13, 0) + R(660, 440, 600, 46, "#8a6238", INK, 10, 3) + "".join(P(f"M{660+k*150},440 l0,46", "none", INK, 8) for k in range(1, 4)) + P("M960,316 q-20,60 4,124", "none", "#8fc4d8", 15) + P("M960,316 q-20,60 4,124", "none", "#e4f6f8", 5)
    return o + giot_((900, 966, 1030), 486, 420) + E(960, 1040, 250, 60, "#3f7f98", INK, 8) + f'<g {lap("mv-gon", 1.5)}>{E(960, 1030, 180, 28, "none", "#bfe8f2", 7)}</g>'

van_ = lambda dx=0: "".join(G(R(-140, -420, 270, 840, ("#8a6238", "#7a5632", "#94704a", "#80603a")[k], INK, 12, 5) + "".join(P(f"M{-90+j*56},-400 q14,380 -6,800", "none", "#5a3e26", 5) for j in range(4)) + E(-90, -360, 11, 11, "#3a3a3a", INK, 3) + E(90, -360, 11, 11, "#3a3a3a", INK, 3) + E(0, 360, 11, 11, "#3a3a3a", INK, 3), f"translate({560+k*276+dx},560)") for k in range(4))

def gieng(uid, bi=False):
    """Nhìn thẳng xuống lòng giếng."""
    o = f'<rect width="1920" height="1080" fill="#4a382a"/>' + E(960, 540, 880, 520, "#6b5240", INK, 15) + "".join(E(960, 540, 780 - k * 105, 460 - k * 62, HV_D("#5a4232", 1 - k * .17), INK, 7) for k in range(5)) + E(960, 540, 300, 176, "#0b1a24" if not bi else "#2f7f98", INK, 9)
    o += "".join(P(f"M{960+math.cos(a)*r_:.0f},{540+math.sin(a)*r_*.59:.0f} l{math.cos(a)*50:.0f},{math.sin(a)*30:.0f}", "none", "#2a1c14", 7) for a, r_ in [(k * .52, 420 + k % 3 * 130) for k in range(12)])
    o += f'<g {lap("mv-gon", 2)}>{E(960, 540, 200, 112, "none", "#7fb8cc" if not bi else "#e4fbff", 7)}</g>' + E(860, 480, 60, 20, "#bfe0ee", "none", 0, 'opacity=".5"')
    if bi: o += glow(uid + "g", 960, 540, 420, .6, "#bff4ff") + bi_(960, 556, 1.1)
    return o + giot_((760, 1180), 160, 380)


# ================================================================== GIẤY, CHỮ, CẦU VÁN, ĐÁM CƯỚI, VƯỜN BƯỞI, HÌNH CHỤP (rút từ Nét chữ ma, Đôi bông lạ)
XM = "#27406f"; CHI = "#3f74b4"; D, Y, C_ = TIME["dem"], TIME["ngay"], TIME["chieu"]; VANG_ = "#e8b93a"; DO = "#c8281e"

def ghe_tua(x, y, s, p, uot=False):
    g = am("#8a5a38", p); return G("".join(P(f"M{a},0 L{b},-150", "none", INK, 24) + P(f"M{a},0 L{b},-150", "none", g, 13) for a, b in ((-70, -62), (70, 62))) + "".join(P(f"M{a},-150 L{a},-370", "none", INK, 24) + P(f"M{a},-150 L{a},-370", "none", g, 13) for a in (-62, 62)) + "".join(R(-62, y0, 124, 30, g, INK, 6, 5) for y0 in (-370, -310, -250)) + R(-86, -172, 172, 30, g, INK, 7, 6) + (P("M-70,-172 q70,-12 140,0 q-10,14 -70,14 q-60,0 -70,-14 Z", "#7fb4cc", INK, 4) + E(0, 12, 130, 18, "#6fa4bc", INK, 4) if uot else ""), f"translate({x},{y}) scale({s})")

def cau(t, uid):
    """Cầu ván ra mé sông sau nhà: mặt cầu ngang y=850, lan can sau."""
    p = TIME[t]; g = am("#8a6a48", p); o = troi(uid, t) + rang_xa(500, p, 120) + f'<rect y="496" width="1920" height="34" fill="{p["grass"]}"/>' + nha_la(1560, 505, 210, 120, p, uid=uid + "n") + dua(300, 510, 260, p, -14, .5) + dua(1360, 510, 230, p, 12, .45) + nuoc(530, 560, p, 8)
    o += "".join(P(f"M{x},{y} q30,-24 60,0 q-30,16 -60,0 Z", am("#5f8a4a", p), INK, 4) + E(x + 30, y - 20, 9, 11, am("#a88ac0", p), INK, 3) for x, y in ((140, 640), (420, 700), (1500, 660), (1760, 720)))
    o += "".join(P(f"M{x},1090 L{x},610", "none", INK, 36) + P(f"M{x},1090 L{x},610", "none", am("#6b4c33", p), 22) for x in (120, 540, 960, 1380, 1800)) + "".join(P(f"M-10,{y} L1930,{y+4}", "none", INK, 28) + P(f"M-10,{y} L1930,{y+4}", "none", g, 16) for y in (650, 740))
    o += P("M-20,850 L1940,850 L1940,1000 L-20,1000 Z", g, INK, 9) + "".join(P(f"M{k*96-20},850 l-22,150", "none", HV_D(g), 8) for k in range(1, 22)) + P("M-20,1000 L1940,1000", "none", INK, 26) + P("M-20,1000 L1940,1000", "none", am("#5a3f2a", p), 14)
    if t == "dem": o += "".join(P(f"M{1000-w},{y} l{2*w},0", "none", "#f3ecc8", 9, 'opacity=".5"') for w, y in ((60, 560), (90, 590), (50, 620)))
    if t == "mua": o += vung(p, [(500, 940, 150), (1500, 930, 170)]) + mua(120, 5)
    return o

def ban(uid, c1="#8a6238", c2="#1c120a", g="#7a5434"): return nen(uid, c1, c2) + van_go(0, g, HV_D(g))
def to_giay(w, h, c="#f3ecd8", ke=True, le=True): return R(-w / 2, -h / 2, w, h, c, INK, 10, 6) + ("".join(P(f"M{-w/2+14},{y} L{w/2-14},{y}", "none", "#a9c0d6", 4) for y in range(int(-h / 2 + 96), int(h / 2 - 20), 96)) if ke else "") + (P(f"M{-w/2+90},{-h/2+8} L{-w/2+90},{h/2-8}", "none", "#d98a8a", 4) if le else "")

def but_chi(x, y, r, s=1.0, c=CHI): return G(R(-17, -330, 34, 280, c, INK, 8, 4) + R(-17, -352, 34, 30, "#e88a9a", INK, 6, 5) + P("M-17,-50 L0,0 L17,-50 Z", "#f0d8a8", INK, 7) + P("M-6,-16 L0,0 L6,-16 Z", c, c, 3), f"translate({x},{y}) rotate({r}) scale({s})")
def tay_viet(x, y, r, s, sk, ao, c=CHI, nho=False): return G(f'<g {lap("mv-lacnhe", .5)}>{but_chi(0, 0, 14, 1.0, c)}{G(tay(40, 60, 0, 1.0 if nho else 1.25, sk, ao, True), "translate(10,-10)")}</g>', f"translate({x},{y}) rotate({r}) scale({s})")

def nguoi_ve(x, y, s, ao, toc="#2a2a30", w=9): return G(E(0, -150, 44, 46, "none", CHI, w) + P("M-46,-160 Q-60,-60 -48,-30 M46,-160 Q60,-60 48,-30 M-44,-170 Q0,-230 44,-170", "none", toc, w + 3) + P("M-50,60 L-30,-96 L30,-96 L50,60 Z", ao, CHI, w) + P("M-24,60 L-26,130 M24,60 L26,130 M-34,-80 L-84,-10 M34,-80 L84,-10", "none", CHI, w) + E(-15, -154, 4, 5, CHI, CHI, 3) + E(15, -154, 4, 5, CHI, CHI, 3), f"translate({x},{y}) scale({s})")

def tranh(uid, body, dem=True): return ban(uid, *(("#5a4632", "#0c0806", "#5f4330") if dem else ())) + G(R(-720, -480, 1440, 960, "#f6f0de", INK, 10, 6) + body, "translate(960,540) rotate(-2)") + glow(uid + "l", 500, 60, 860, .45)

nuoc_c = lambda uid: nen(uid, "#24405a", "#050b14") + f'<rect y="640" width="1920" height="440" fill="#16324a"/>' + "".join(f'<g {lap("mv-gon", 1.6+k*.4)}>{E(960, 800, 260+k*170, 50+k*40, "none", "#7fb0cc", 7)}</g>' for k in range(4))

def cong_cuoi(x, y, s, p): return G("".join(P(f"M{a},0 L{a},-420", "none", INK, 34) + P(f"M{a},0 L{a},-420", "none", am("#4f8a3a", p), 22) for a in (-210, 210)) + P("M-210,-420 Q0,-600 210,-420", "none", INK, 60) + P("M-210,-420 Q0,-600 210,-420", "none", am("#4f8a3a", p), 46) + "".join(E(a, b, 22, 21, am(("#e8463a", "#f3ecd8", "#f08aa8", "#ffd23f")[k % 4], p), INK, 4) for k, (a, b) in enumerate(((-210, -80), (-210, -180), (-210, -290), (-200, -410), (-130, -480), (-45, -510), (45, -510), (130, -480), (200, -410), (210, -290), (210, -180), (210, -80)))) + R(-150, -430, 300, 76, am(DO, p), INK, 6, 10) + chu(0, -376, "TÂN HÔN", 50, am("#ffe9a8", p), "middle", kieu=DAM), f"translate({x},{y}) scale({s})")

def le(t, uid):
    """Nhà trên ngày lễ: bàn thờ màn đỏ, chữ hỷ, bàn sáu mâm. t: ngay (đám hỏi) | cuoi | dem (đèn cầy tắt)."""
    dem = t == "dem"; p = D if dem else Y; cu = t != "ngay"; w = "#6a5a4a" if dem else "#e8d8ae"
    o = tuong_voi(w, 790, 5, "#4a3a30" if dem else "#b08a5a") + san_gach(790, "#7a4a3a" if dem else "#b8604a", "#6a3e30" if dem else "#a04e3c")
    o += R(560, 90, 800, 620, am("#6b3a22", p), INK, 12, 6) + R(600, 130, 720, 540, am("#a8322a" if cu else "#8a4a2c", p), INK, 7, 3) + "".join(P(f"M{610+k*88},134 L{610+k*88},668", "none", am("#8a2620" if cu else "#75401f", p), 5) for k in range(1, 8))
    o += (P("M540,70 L1380,70 L1380,150 Q1240,220 1100,150 Q960,230 820,150 Q680,220 540,150 Z", am(DO, p), INK, 8) + E(960, 300, 120, 120, am("#d8463a", p), INK, 7) + chu(960, 336, "HỶ", 110, am("#ffd23f", p), "middle", kieu=DAM)) if cu else (R(880, 180, 160, 200, am("#c9a24a", p), INK, 7, 4) + R(900, 200, 120, 160, "#cfe0e0", INK, 4, 2) + E(960, 262, 30, 34, DA_H, INK, 5) + P("M912,360 Q916,302 960,302 Q1004,302 1008,360 Z", "#4a4650", INK, 5))
    o += R(640, 500, 640, 40, am("#7a4a2c", p), INK, 7, 4) + "".join(R(x - 22, 380, 44, 120, am(DO, p), INK, 6, 6) + (E(x, 356, 12, 24, "#ffd24a", "#e8762a", 4) + glow(uid + str(x), x, 356, 170, .5) if not dem else P(f"M{x},378 q-14,-30 6,-60 q14,-24 -4,-54", "none", "#c9c5bb", 6, 'opacity=".6"')) for x in (720, 1200)) + nhang(960, 500, 1.1) + E(830, 484, 60, 22, am("#e8953a", p), INK, 5) + E(1090, 484, 60, 22, am("#5f9a4a", p), INK, 5)
    for x in (120, 1500): o += R(x, 180, 260, 240, "#0d1730" if dem else "#a8d4e4", INK, 10, 3) + "".join(P(f"M{x+k*65},180 l0,240", "none", INK, 7) for k in (1, 2, 3)) + P(f"M{x-24},166 L{x+110},166 Q{x+90},320 {x-10},400 Z M{x+284},166 L{x+150},166 Q{x+170},320 {x+270},400 Z", am("#c96a7a", p), INK, 6)
    o += "".join(P(f"M{x},560 Q{x+190},640 {x+380},560", "none", am(("#e8463a", "#ffd23f")[k % 2], p), 9) + "".join(E(x + 40 + j * 75, 584 + (18 if 0 < j < 4 else 0), 15, 15, am(("#f08aa8", "#fff2c4")[j % 2], p), INK, 3) for j in range(5)) for k, x in enumerate((90, 1450)))
    o += R(360, 850, 1200, 40, am("#a8322a", p), INK, 8, 4) + P("M360,888 L1560,888 L1540,990 L380,990 Z", am("#c8463a", p), INK, 7) + "".join(E(460 + k * 200, 846, 86, 20, am("#c9a24a", p), INK, 6) + P(f"M{384+k*200},842 Q{460+k*200},{742} {536+k*200},842 Z", am(DO, p), INK, 6) + E(460 + k * 200, 788, 13, 11, am("#ffd23f", p), INK, 4) for k in range(6))
    return o + (toi(.2, "#0a1020") if dem else P("M1500,180 L1760,180 L1300,1080 L800,1080 Z", "#fff6d0", "none", 0, 'opacity=".12"'))

def buoi(x, base, s, p, trai=True): return G(P("M-60,0 Q-40,-200 -54,-330 L-150,-440 L-120,-460 L-20,-370 L10,-500 L44,-500 L40,-360 L150,-450 L176,-424 L66,-310 Q50,-180 76,0 Z", p["trunk"], INK, 9) + "".join(E(a, b, r_, r_ * .72, p["leaf"] if k % 2 else p["leaf2"], INK, 8) for k, (a, b, r_) in enumerate(((-210, -520, 170), (190, -530, 170), (0, -640, 210), (-110, -440, 130), (130, -450, 120)))) + "".join(E(a, b, 44, 48, am("#c8d05a", p), INK, 6) + P(f"M{a},{b-46} l6,-26", "none", INK, 6) for a, b in (((-240, -410), (-60, -430), (120, -400), (270, -450), (20, -560)) if trai else ())) + P("M-60,0 q-60,-20 -110,16 M76,0 q50,-20 110,14", "none", INK, 26) + P("M-60,0 q-60,-20 -110,16 M76,0 q50,-20 110,14", "none", p["trunk"], 14), f"translate({x},{base}) scale({s})")
def vuon(t, uid):
    """Vườn bưởi sau hè: gốc bưởi già ở x≈1300, hè nhà bên trái."""
    p = TIME[t]; o = troi(uid, t) + rang_xa(620, p, 150) + f'<rect y="610" width="1920" height="200" fill="{p["grass"]}"/>' + P("M0,612 L1920,612", "none", INK, 5) + buoi(760, 740, .5, p) + buoi(1720, 760, .56, p) + chuoi(1010, 770, p, .9) + dat_(790, p)
    o += tuong_go(-20, 330, 420, 480, am("#8a6a4c", p), 7) + R(-20, 330, 420, 480, "none", INK, 8, 0) + P("M-20,250 L460,330 L460,372 L-20,300 Z", am("#8f8378", p), INK, 8) + R(120, 470, 180, 340, "#14100e" if t != "dem" else "#ffc65e", INK, 8, 2) + (glow(uid + "g", 210, 640, 280, .55) if t == "dem" else "") + R(60, 806, 330, 30, am("#b0a594", p), INK, 6, 3)
    o += E(1310, 902, 260, 30, "#000", "none", 0, 'opacity=".25"') + buoi(1310, 900, 1.12, p) + lu(520, 880, .85, p) + chau(660, 860, .8, p) + "".join(E(x, y, 15, 12, am("#f6f3e6", p), INK, 3) for x, y in ((1130, 940), (1240, 980), (1420, 950), (1520, 990), (1060, 1000)))
    return o + co_bui(1650, 1930, 1072, p, 4, 70) + co_bui(700, 900, 1072, p, 9, 50)

def tiem(t, uid):
    dem = t == "dem"; p = D if dem else Y; o = tuong_voi("#5a6478" if dem else "#c4cbd8", 790, 3, "#454e60" if dem else "#8f9ab0") + san_gach(790, "#7a5a48" if dem else "#b08a6a", "#6a4c3c" if dem else "#9c7858")
    o += R(560, 130, 620, 560, am("#4f8fb0", p), INK, 11, 4) + P("M560,560 Q760,500 900,560 T1180,540 L1180,690 L560,690 Z", am("#6fae6a", p), INK, 6) + E(1020, 260, 60, 60, am("#ffe9a8", p), INK, 6) + dua(700, 640, 300, p, 20, .55) + R(540, 684, 660, 26, am("#7a5a3a", p), INK, 7, 3)
    for k, (x, y, w, h) in enumerate(((110, 160, 170, 220), (320, 190, 150, 190), (120, 430, 150, 190), (310, 420, 170, 210), (1620, 170, 190, 240), (1640, 450, 160, 200))): o += R(x, y, w, h, am("#c9a24a" if k % 2 else "#6b3a22", p), INK, 7, 3) + R(x + 16, y + 16, w - 32, h - 32, am(("#cfe0e0", "#f0dcd0", "#dfe8d0")[k % 3], p), INK, 4, 2) + E(x + w / 2 - 20, y + h * .5, 19, 22, am(DA_T, p), INK, 4) + E(x + w / 2 + 22, y + h * .47, 19, 22, am(DA_N, p), INK, 4) + P(f"M{x+w/2-46:.0f},{y+h-18} q26,-60 48,0 M{x+w/2:.0f},{y+h-18} q24,-68 46,0", am("#f3f0e6", p), INK, 5)
    o += "".join(P(f"M1330,560 L{x},980", "none", INK, 22) + P(f"M1330,560 L{x},980", "none", am("#8a6a4a", p), 11) for x in (1230, 1330, 1430)) + R(1230, 420, 200, 140, "#2a2a30", INK, 9, 8) + E(1240, 490, 20, 46, "#6a8a9a", INK, 8) + R(1290, 390, 80, 34, "#3a3a42", INK, 7, 5) + P("M1420,430 q60,60 40,170 l-60,-10 q10,-90 -20,-120 Z", "#1a1a20", INK, 6)
    o += ghe_dau(880, 980, 1.2, p, "#a8322a") + ban_go(300, 960, 380, 170, p) + R(180, 740, 110, 50, am("#e8b93a", p), INK, 6, 4) + R(320, 750, 120, 40, am("#d8463a", p), INK, 6, 4) + bong_den(900, -10, 120, uid + "b", 560 if dem else 200, .7 if dem else .2)
    return o + (toi(.16, "#0a1020") if dem else "")

def buong():
    p = D; o = tuong_voi("#5f5a72", 790, 6, "#4a4660") + san_gach(790, "#7a5a48", "#6a4c3c") + R(150, 190, 280, 270, "#0d1730", INK, 10, 3) + E(350, 260, 32, 32, "#f3ecc8", INK, 4) + "".join(P(f"M{150+k*56},190 l0,270", "none", INK, 8) for k in range(1, 5)) + P("M130,176 L260,176 Q240,340 140,440 Z M450,176 L320,176 Q340,340 440,440 Z", am("#c96a7a", p), INK, 6)
    o += R(1060, 610, 800, 60, am("#8a5a38", p), INK, 9, 6) + R(1080, 540, 760, 80, am("#e8d8c8", p), INK, 7, 18) + R(1100, 490, 170, 70, am("#f08aa8", p), INK, 6, 26) + "".join(P(f"M{x},670 L{x},900", "none", INK, 32) for x in (1090, 1830)) + "".join(P(f"M{x},610 L{x},170", "none", INK, 18) for x in (1080, 1840)) + P("M1060,170 L1860,170 L1860,250 Q1660,310 1460,250 Q1260,310 1060,250 Z", am("#f3ecd8", p), INK, 7, 'opacity=".85"') + P("M1070,240 Q1140,420 1090,610 M1850,240 Q1780,420 1830,610", "none", am("#f3ecd8", p), 26, 'opacity=".7"')
    o += ban_go(640, 900, 360, 170, p, "#9a6a42") + E(640, 560, 120, 140, am("#c9a24a", p), INK, 8) + E(640, 560, 98, 118, "#8fa9b8", INK, 5) + R(560, 690, 100, 44, am(DO, p), INK, 6, 6) + den(780, 730, "bub", .8, 520, .8)
    return o + dep(980, 1010, .9, p, "#e07a9a") + toi(.1, "#0a1020")

def bong(x, y, s, r=0, moc=True): return G((P("M0,-60 Q0,-150 40,-150 Q78,-146 66,-96", "none", INK, 18) + P("M0,-60 Q0,-150 40,-150 Q78,-146 66,-96", "none", "#c98f2a", 9) if moc else "") + "".join(G(E(0, -44, 34, 40, "#e0a92f", INK, 8) + E(-8, -52, 11, 15, "#ffe28a", "none", 0), f"rotate({a})") for a in range(0, 360, 72)) + E(0, 0, 26, 26, "#c8281e", INK, 7) + E(-8, -8, 8, 6, "#ffb0a0", "none", 0) + P("M0,76 L0,112", "none", INK, 11) + P("M0,104 Q-24,142 0,166 Q24,142 0,104 Z", "#ffd23f", INK, 7), f"translate({x},{y}) rotate({r}) scale({s})")

lua_do = lambda uid, c=DO: nen(uid, "#d8463a", "#3a0806") + "".join(P(f"M{-200+k*300},-20 Q{60+k*300},500 {-120+k*300},1100", "none", HV_D(c, .72), 26, 'opacity=".6"') for k in range(8))

def tai(uid, da=DA_T, deo=True, ruoi=True, nu=True, ma=False, bgc=("#7a5a68", "#160c12")):
    """Vành tai cận, nhìn từ phía sau vai: nốt ruồi son sau dái tai."""
    d2 = HV_D(da, .82); o = nen(uid, *bgc) + P("M-20,1100 L-20,-20 L640,-20 Q760,300 700,620 Q690,860 860,1100 Z", da, INK, 13) + (P("M-20,-20 L900,-20 Q820,200 720,240 Q560,120 420,260 Q300,560 330,1100 L-20,1100 Z", BLACK, INK, 10) if nu else P("M-20,-20 L860,-20 Q800,180 700,240 Q520,160 400,280 Q360,420 380,520 L-20,560 Z", BLACK, INK, 10))
    o += P("M760,330 Q780,150 960,150 Q1180,160 1190,400 Q1190,560 1080,640 Q1040,680 1030,760 Q1000,860 900,840 Q800,820 790,700 Z", da, INK, 14) + P("M850,350 Q880,240 970,240 Q1090,256 1096,400 Q1096,510 1010,570 Q950,620 950,690", "none", d2, 20) + P("M890,470 Q930,400 990,440 Q1010,520 930,560", "none", d2, 15)
    if ruoi: o += E(630, 660, 24, 24, "#c8281e", HV_D(da, .6), 6) + E(623, 652, 7, 6, "#ffb0a0", "none", 0)
    if deo: o += E(915, 800, 10, 10, INK, INK, 3) + bong(915, 900, 1.25, 0, False)
    elif ma or nu: o += E(915, 790, 13, 16, "#3a1a16", INK, 5)
    return o + glow(uid + "l", 1400, 200, 900, .45 if not ma else .7, "#ffcf70" if not ma else "#bfe8ff", not ma)

def ng(x, y, s, ao, da, toc="nam", nu=False, ma=False, cuoi=True, deo=False, voan=False):
    """Người đứng trong hình: gốc ở cổ chân áo, cao ~ 420*s."""
    e = 'opacity=".9"' if ma else ""
    b = (P("M-70,-300 Q-96,-140 -80,-60 L80,-60 Q96,-140 70,-300 Z", BLACK, INK, 6) if nu and toc != "bui" else "") + P("M-84,0 L-66,-190 Q-60,-226 0,-226 Q60,-226 66,-190 L84,0 Z", ao, INK, 7) + P("M-64,-190 L-92,-40 M64,-190 L92,-40", "none", INK, 7) + E(0, -300, 64, 72, da, INK, 7)
    b += P("M-66,-300 Q-70,-388 0,-386 Q70,-388 66,-300 Q40,-350 0,-350 Q-40,-350 -66,-300 Z", BLACK if toc != "bac" else "#c9c5bb", INK, 6) + (E(0, -396, 26, 22, "#c9c5bb", INK, 6) if toc == "bui" else "")
    b += (E(-22, -300, 5, 7, INK, INK, 2) + E(22, -300, 5, 7, INK, INK, 2) + (P("M-18,-268 Q0,-250 18,-268", "none", INK, 5) if cuoi else P("M-14,-260 L14,-260", "none", INK, 5))) if not ma else ""
    if ma: b += E(0, -296, 58, 66, "#dfeaea", "none", 0) + E(-66, -286, 11, 16, "#eef8f8", INK, 4) + E(66, -286, 11, 16, "#eef8f8", INK, 4) + E(-22, -300, 17, 20, "#7d959c", "none", 0, 'opacity=".55"') + E(22, -300, 17, 20, "#7d959c", "none", 0, 'opacity=".55"') + E(0, -256, 15, 7, "#8a9aa0", "none", 0, 'opacity=".5"') + P("M-66,-300 Q-92,-160 -72,-90 L-40,-190 Z M66,-300 Q92,-160 72,-90 L40,-190 Z", BLACK, INK, 4)
    if deo: b += E(-64, -262, 8, 10, "#ffd23f", INK, 3) + E(64, -262, 8, 10, "#ffd23f", INK, 3)
    return G(b, f"translate({x},{y}) scale({s})", e)
def hinh(uid, ds, nen2="#8a3a2c", hy=True, tieu=""):
    o = nen(uid, "#4a2a20", "#0c0604") + van_go(0, "#5a3a28", "#432a1c") + R(250, 70, 1420, 940, "#f6f0e0", INK, 11, 4) + f'<clipPath id="h{uid}"><rect x="310" y="130" width="1300" height="760"/></clipPath><g clip-path="url(#h{uid})">' + R(310, 130, 1300, 760, nen2, "none", 0, 0) + (R(700, 160, 520, 330, "#a8322a", INK, 7, 4) + E(960, 280, 80, 80, "#d8463a", INK, 6) + chu(960, 306, "HỶ", 76, "#ffd23f", "middle", kieu=DAM) if hy else "") + ds + "</g>" + R(310, 130, 1300, 760, "none", INK, 8, 0) + (phan(960, 968, tieu, 54, "#5a4a3a", "middle") if tieu else "")
    return o + glow(uid + "l", 500, 60, 860, .35) + '<rect width="1920" height="1080" fill="#7a5a2a" opacity=".1"/>'

def thung(x, y, s, be=True): return G(P("M-330,0 Q-300,230 -190,260 L190,260 Q300,230 330,0 Z", "#b8863a", INK, 13) + "".join(P(f"M{-310+k*8},{40+k*56} Q0,{120+k*56} {310-k*8},{40+k*56}", "none", "#8a6226", 8) for k in range(4)) + E(0, 0, 334, 96, "#6a4a1c", INK, 12) + (P("M-240,10 Q-200,-110 0,-100 Q210,-110 240,10 Q120,70 0,66 Q-120,70 -240,10 Z", "#f3ecd8", INK, 9) + E(0, -50, 74, 72, "#f0c49c", INK, 8) + P("M-34,-46 q14,12 28,0 M8,-46 q14,12 28,0", "none", INK, 7) + E(0, -14, 11, 9, "#a84a40", INK, 4) + P("M-80,-60 Q-70,-140 0,-140 Q70,-140 80,-60 Q40,-110 0,-106 Q-40,-110 -80,-60 Z", "#f3ecd8", INK, 8) + "".join(G("".join(E(math.cos(a) * 14, math.sin(a) * 14, 10, 10, "#e8b93a", "none", 0) for a in [q * 1.257 for q in range(5)]) + E(0, 0, 6, 6, "#c8281e", "none", 0), f"translate({a_},{b_})") for a_, b_ in ((-150, 0), (150, 4), (110, 34))) if be else P("M-200,10 Q0,60 200,10", "none", "#3a2810", 13)), f"translate({x},{y}) scale({s})")
nc = lambda uid, t="dem": f'<rect width="1920" height="1080" fill="{TIME[t]["water"]}"/>' + "".join(f'<g {lap("mv-gon", 2+k*.3)}>{P(f"M{(k*331)%1500},{90+k*98} q90,-24 180,0 t180,0", "none", TIME[t]["rip"], 8)}</g>' for k in range(10)) + toi(.15)

def nen_cuoi(uid, tat=False):
    o = nen(uid, "#8a2a1c", "#160404") + R(0, 860, 1920, 220, "#6b2f22", INK, 9, 0)
    for k, x in enumerate((680, 1240)):
        o += R(x - 90, 300, 180, 560, DO, INK, 13, 12) + P(f"M{x-50},800 Q{x+80},740 {x-10},660 Q{x-90},580 {x+30},520 Q{x+80},460 {x-20},400", "none", "#ffd23f", 20) + "".join(E(x + d, y, 13, 13, "#fff2c4", "none", 0) for d, y in ((40, 760), (-50, 620), (52, 500))) + E(x, 300, 90, 24, "#e8564a", INK, 9) + P(f"M{x},296 L{x},250", "none", INK, 9) + R(x - 150, 850, 300, 44, "#c9a24a", INK, 9, 8)
        fl = f'<g class="mv-sway-fast">{P(f"M{x},260 Q{x-60},170 {x},50 Q{x+60},170 {x},260 Z", "#ffb13b", "none", 0)}{P(f"M{x},252 Q{x-28},200 {x},140 Q{x+28},200 {x},252 Z", "#fff2c4", "none", 0)}</g>' + glow(f"{uid}{k}", x, 180, 520, .7)
        o += f'<g {mot_lan("mv-bien", .35, .6)}>{fl}</g><g {mot_lan("mv-hien", .8, .8)}>{P(f"M{x},246 q-30,-60 10,-120 q30,-50 -10,-110", "none", "#c9c5bb", 13, chr(111) + "pacity=" + chr(34) + ".6" + chr(34))}</g>' if tat else fl
    return o + (f'<g {mot_lan("mv-hien", .5, .7)}>{toi(.55)}</g>' if tat else "")

# ---------------------------------------------------------------- mảnh dùng chung thêm sau (vách ván, cửa sổ song, trời sao không trăng, bàn tay)
OPA = lambda v: f'opacity="{v}"'
def vach_van(p, c_="#9a7f58", san_="#8a6a4a"): return "".join(R(-10 + k * 120, -20, 120, 860, am(c_ if k % 2 else HV_D(c_, .93), p), INK, 6, 0) for k in range(17)) + R(-20, 96, 1960, 40, am("#5f4126", p), INK, 9, 3) + "".join(R(x, -20, 58, 870, am("#5f4126", p), INK, 10, 3) for x in (30, 1830)) + f'<rect y="820" width="1920" height="270" fill="{am(san_, p)}"/>' + P("M0,822 L1920,822", "none", INK, 10) + "".join(E((k * 277) % 1900, 860 + (k * 61) % 200, 46, 9, am(HV_D(san_, .8), p), "none", 0) for k in range(24))
def cua_so(x, y, t, uid, w=260, h=220): return f'<clipPath id="{uid}c"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{uid}c)">{G(troi(uid + "t", t), f"translate({x-100},{y-40}) scale(.34)")}</g>' + R(x, y, w, h, "none", INK, 12, 3) + "".join(P(f"M{x+w/5*k},{y} l0,{h}", "none", INK, 9) for k in range(1, 5))
def troi_sao(uid, s1=None, s2=None): return f'<linearGradient id="{uid}s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{s1 or TIME["dem"]["s1"]}"/><stop offset="1" stop-color="{s2 or TIME["dem"]["s2"]}"/></linearGradient><rect width="1920" height="1080" fill="url(#{uid}s)"/>' + "".join(E((k * 397) % 1900, (k * 211) % 480, 2 + k % 2, 2 + k % 2, "#fff", "none", 0) for k in range(60))
def ban_tay(x, y, s=1.0, c="#d9a67c", sl=None, thieu=None, r=0, lat=False):
    """Bàn tay xoè, lòng bàn tay hướng ra, ngón cái bên trái khung hình (tay TRÁI người đối diện). thieu: ngón cụt 0=trỏ .. 3=út. lat=True: tay phải."""
    o = (R(-105, 130, 210, 420, sl, INK, 13, 30) if sl else "") + R(-66, 60, 132, 160, c, INK, 13, 40)
    o += G(R(-32, -170, 64, 190, c, INK, 13, 32), "translate(-104,40) rotate(-52)")
    for k, (dx, dai, g) in enumerate(((-78, 210, -9), (-26, 240, -2), (26, 222, 5), (76, 172, 13))): o += G(R(-29, -(58 if thieu == k else dai), 58, (58 if thieu == k else dai) + 40, c, INK, 13, 29) + (P("M-14,-40 l28,0 M-10,-28 l20,0", "none", HV_D(c, .7), 6) if thieu == k else ""), f"translate({dx},-70) rotate({g})")
    o += P("M-112,-60 Q-120,120 -60,150 L62,150 Q116,120 110,-60 Q0,-110 -112,-60 Z", c, "none", 0) + P("M-112,-50 Q-120,120 -60,150 L62,150 Q116,120 110,-50", "none", INK, 13) + P("M-70,-10 Q0,30 76,-20 M-60,60 Q-10,10 0,130", "none", HV_D(c, .74), 8)
    return G(o, f"translate({x},{y}) rotate({r}) scale({-s if lat else s},{s})")
