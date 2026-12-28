# -*- coding: utf-8 -*-
"""Bối cảnh, nhân vật, âm nền của "Xe tự quẹo"."""
from __future__ import annotations
from broll import *
from ve import INK, TIME, HV_D, KF2, BLACK
SETS: dict[str, dict] = {}
XANH, TRANG_, AO_T, DA_T, DA_N, DA_Q, DA_H = "#3f9a90", "#e9e6dc", "#5b7f96", "#c9996c", "#e2b78e", "#e8c4a0", "#b98a60"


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


# ------------------------------------------------------------------ phố thị xã
def pho(t, uid, x0=0):
    p = TIME[t]; o = troi(uid, t) + rang_xa(620, p, 120)
    o += pho_nha(10, 800, 350, 330, p, "#d8c089", ("THUỐC TÂY", "#2f7f5a"), uid + "a", "#5a8f86") + pho_nha(430, 800, 380, 290, p, "#a8c0b0", ("TẠP HÓA", "#b0472f"), uid + "b", "#a8703a", True) + pho_nha(1240, 800, 420, 340, p, "#d0a08a", ("MAY ÁO DÀI", "#7a4a86"), uid + "c", "#6f8f5a", mai="ngoi") + pho_nha(1710, 800, 380, 300, p, "#c8c0a0", None, uid + "d")
    o += cay_lon(1010, 830, p, .86, 5) + f'<rect y="800" width="1920" height="62" fill="{am("#b9b0a0", p)}"/>' + "".join(P(f"M{k*96},800 l-20,62", "none", am("#8f8778", p), 4) for k in range(21)) + P("M0,862 L1920,862 M0,800 L1920,800", "none", INK, 6)
    o += f'<rect y="862" width="1920" height="218" fill="{am("#8d8680", p)}"/>' + "".join(R(k * 300 + 40, 966, 150, 13, am("#d8cfb8", p), "none", 0, 2) for k in range(7)) + "".join(loang(r_, 1010, 160, 26, "#000", .12, r_) for r_ in (300, 900, 1500))
    o += cot_dien(388, 846, 610, p, 1, p["lamp"] > .5, uid + "x") + cot_dien(1690, 846, 610, p, 1, p["lamp"] > .5, uid + "y") + day_dien([(-300, 262), (388, 262), (1690, 262), (2300, 262)])
    o += chau(860, 830, .8, p) + chau(1200, 830, .8, p, "#e8b93a") + ghe_dau(740, 846, .9, p) + ghe_dau(680, 850, .9, p, "#2f6f9f") + dep(150, 844, .7, p)
    if t == "mua": o += vung(p, [(420, 1000, 210), (1330, 950, 180)]) + mua(70, 5)
    return o
for t in ("ngay", "chieu", "dem"): add("pho_" + t, pho(t, "ph" + t), near=G(P("M0,0 Q180,120 140,320 M60,0 Q260,90 330,230", "none", INK, 14) + "".join(E(a, b, 60, 26, "#1f3326", INK, 4) for a, b in [(130, 120), (200, 210), (150, 300), (260, 130), (330, 220)]), "translate(-60,-40)"))

# ------------------------------------------------------------------ chợ đồ cũ dưới gốc me
def cho_(uid="cho"):
    p = TIME["ngay"]; o = troi(uid, "ngay") + rang_xa(600, p, 110) + pho_nha(-80, 760, 400, 260, p, "#cdb68a", None, "ca") + pho_nha(1560, 760, 460, 280, p, "#a8b8a8", None, "cb") + dat_(760, p) + cay_lon(1000, 800, p, 1.06, 9)
    bat = lambda x, y, w, c: P(f"M{x},{y} L{x+w},{y-24} L{x+w+30},{y+66} L{x-24},{y+92} Z", c, INK, 7) + "".join(P(f"M{x+k*w/6},{y-k*4} l-10,88", "none", HV_D(c), 5) for k in range(1, 6)) + P(f"M{x},{y+80} L{x},{y+330} M{x+w},{y+60} L{x+w},{y+320}", "none", INK, 11)
    o += bat(40, 500, 430, "#b5533c") + bat(1420, 480, 440, "#3f6f9a") + ke_do(250, 860, 330, 250, p, 2, 3) + ke_do(1640, 850, 340, 250, p, 2, 8)
    o += "".join(xe_dap(x, 900, .62, c, False, p, no_do=False) for x, c in ((590, "#8a5a3a"), (860, "#7a6a5a"), (1280, "#8f7a4a"))) + lop_xe(720, 830, 52, p) + lop_xe(1130, 846, 46, p) + lop_xe(1150, 800, 46, p)
    o += quat(120, 850, .8, p) + tivi(390, 640 - 22, .5, p) + ga(520, 990, .55, p) + ga(620, 1012, .4, p, "#d8b04a", True) + dep(1350, 1000, .8, p) + ghe_dau(1420, 960, .9, p) + R(1180, 930, 150, 70, "#6d7276", INK, 6, 6) + P("M1200,930 q56,-54 110,0", "none", INK, 8)
    return o + "".join(P(f"M{x},{y} L{x-150},1080 L{x+40},1080 Z", "#fff6d0", "none", 0, 'opacity=".08"') for x, y in ((820, 420), (1130, 430), (1000, 400)))
add("cho", cho_(), near=G("".join(P(f"M{x},-20 q{d},120 {d*.4:.0f},{h}", "none", INK, 6) + "".join(E(x + d * .5 + (k % 2) * 26 - 13, 30 + k * 30, 17, 8, "#2f5a38", "none", 0) for k in range(int(h / 32))) for x, d, h in ((90, 40, 250), (240, -30, 170), (1700, 34, 220), (1850, -40, 290)))))

# ------------------------------------------------------------------ nhà Tâm
def nha_ngoai(t, uid, xe=True, c_xe=XANH):
    p = TIME[t]; o = troi(uid, t) + rang_xa(600, p, 130) + dua(1650, 800, 560, p, 40) + dua(120, 800, 470, p, -30, .9) + chuoi(1840, 850, p, 1.1) + dat_(790, p)
    v = am("#9fb0a0", p); o += tuong_go(420, 360, 1020, 440, am("#8a6a4c", p), 5) + R(420, 360, 1020, 440, "none", INK, 8, 0) + P("M330,378 L520,170 L1340,170 L1530,378 Z", am("#8f8378", p), INK, 9) + "".join(P(f"M{520+k*68},172 L{330+k*100},376", "none", am("#655a50", p), 6) for k in range(1, 12))
    o += R(560, 470, 210, 330, "#14100e" if p["lamp"] < .3 else "#5a3a1c", INK, 8, 2) + R(560, 470, 74, 330, am("#5a7f86", p), INK, 6, 2) + (glow(uid + "d", 690, 640, 260, .55) if p["lamp"] > .3 else "") + R(880, 480, 210, 150, p["glass"] if p["lamp"] > .3 else "#4f6a72", INK, 8, 2) + "".join(P(f"M{880+k*42},480 l0,150", "none", INK, 7) for k in range(1, 5))
    o += P("M380,800 L380,392 M1480,800 L1480,392 M1230,800 L1230,392", "none", INK, 22) + P("M380,800 L380,392 M1480,800 L1480,392 M1230,800 L1230,392", "none", am("#6b4c33", p), 12) + R(360, 794, 1150, 40, am("#b0a594", p), INK, 6, 3)
    o += lu(1590, 850, .95, p) + lu(1740, 880, .8, p, False) + day_phoi(20, 380, 470, p, 4, 3) + chau(840, 800, .72, p) + chau(470, 800, .72, p, "#e8b93a") + dep(720, 822, .7, p, "#c96a5a") + dep(790, 826, .7, p) + ghe_dau(960, 806, .9, p, "#2f6f9f") + bang_hieu(666, 420, 100, 38, "SỐ TÁM", p, "#2f5f8f", size=20)
    o += R(280, 846, 60, 50, am("#c06a48", p), INK, 5, 4) + P("M296,846 L340,700 M320,846 L380,720", "none", am("#a08a5a", p), 10) + co_bui(0, 300, 1070, p, 3, 60) + co_bui(1600, 1920, 1074, p, 5, 70)
    if xe: o += xe_dap(1190, 852, .74, c_xe, False, p)
    if t != "ngay": o += bong_den(1080, 384, 40, uid + "bd", 330, .6)
    if t == "mua": o += vung(p, [(700, 960, 260), (1300, 1010, 190)]) + mua(80, 4)
    return o
for t in ("ngay", "chieu", "dem", "mua"): add("nha_ngoai_" + t, nha_ngoai(t, "nn" + t, t not in ("ngay", "mua")), near=G("".join(P(f"M0,{y} Q{170+y*.2},{y-60} {300+y*.3},{y+70}", "none", INK, 10) + "".join(E(60 + k * 44, y - 18 + k * 8, 42, 14, "#1d3a28", INK, 3, f'transform="rotate({20+k*6} {60+k*44} {y-18+k*8})"') for k in range(6)) for y in (60, 190)), "translate(1920,-10) scale(-1,1)"))


def nha_trong(t, uid):
    dem = t == "dem"; p = TIME["dem" if dem else "ngay"]; v = "#6d7f6a" if dem else "#b9c4a2"
    o = tuong_voi(v, 790, 5, "#4a5f58" if dem else "#7f9a86") + san_gach(790, "#8a5f48" if dem else "#c08a68", "#7a5240" if dem else "#a87454")
    o += R(150, 200, 300, 270, "#0d1730" if dem else "#a8d4e4", INK, 10, 3) + (E(360, 270, 34, 34, "#f3ecc8", INK, 4) if dem else dua(300, 470, 210, TIME["ngay"], 16, .5)) + "".join(P(f"M{150+k*50},200 l0,270", "none", INK, 8) for k in range(1, 6)) + P("M130,190 L250,190 Q230,340 140,460 Z M470,190 L350,190 Q370,340 460,460 Z", am("#c9a24a", p), INK, 6)
    o += lich_tuong(600, 230, 1.15, p, "23", "THÁNG 9") + R(730, 210, 190, 140, am("#6b4c33", p), INK, 7, 4) + R(746, 226, 158, 108, "#cfe0e0", INK, 4, 2) + E(796, 276, 18, 20, DA_T, INK, 4) + E(846, 270, 18, 20, DA_N, INK, 4) + P("M774,330 q22,-40 44,0 M824,330 q22,-46 44,0", AO_T, INK, 4)
    o += R(1010, 250, 230, 34, am("#7a4a2c", p), INK, 6, 3) + nhang(1080, 250, .8) + nhang(1100, 250, .8) + R(1140, 170, 66, 80, am("#a8322a", p), INK, 5, 2) + den(1050, 250, uid + "dd", .5, 160, .5)
    o += ke_do(1700, 800, 330, 520, p, 4, 6) + tivi(1420, 690, .95, p, dem, uid + "tv") + ban_go(1420, 800, 330, 110, p) + quat(1210, 800, .95, p)
    o += ban_go(930, 960, 620, 150, p, "#9a6a42") + chen(820, 784, .36) + chen(1040, 784, .36) + E(930, 782, 76, 18, "#d8dce0", INK, 5) + P("M880,780 q50,-34 100,0", "#8fae5c", INK, 4) + R(1130, 726, 40, 60, am("#3f6f9a", p), INK, 5, 8)
    o += ghe_dau(560, 980, 1.1, p) + ghe_dau(1310, 990, 1.1, p, "#2f6f9f") + dep(260, 1010, .9, p) + G(R(-60, -120, 120, 120, am("#c96a5a", p), INK, 6, 18) + P("M-30,-120 q30,-50 60,0", "none", INK, 7), "translate(130,980)")
    o += bong_den(930, -10, 150, uid + "b", 620 if dem else 200, .75 if dem else .2)
    return o + (toi(.16, "#0a1020") if dem else P("M150,200 L450,200 L900,1080 L380,1080 Z", "#fff6d0", "none", 0, 'opacity=".13"'))
for t in ("ngay", "dem"): add("nha_trong_" + t, nha_trong(t, "nt" + t), 1040, 1.2)

# ------------------------------------------------------------------ hẻm
def hem_dau(t, uid):
    p = TIME[t]; o = troi(uid, t) + rang_xa(620, p, 100) + pho_nha(-40, 800, 620, 400, p, "#c9ab84", None, uid + "a") + pho_nha(1370, 800, 640, 380, p, "#93aaa6", None, uid + "b", mai="ngoi") + dat_(800, p)
    o += P("M590,800 L820,560 L1130,560 L1360,800 Z", am("#a08d74", p), INK, 6) + P("M586,800 L586,330 L820,470 L820,560 Z", am("#a8957a", p), INK, 6) + P("M1364,800 L1364,330 L1130,470 L1130,560 Z", am("#8f8a78", p), INK, 6) + R(820, 480, 310, 84, p["s2"], "none", 0, 0) + rang_xa(562, p, 50).replace('width="1920"', 'width="0"')[:0]
    o += pho_nha(850, 562, 110, 70, p, "#b9a88a") + pho_nha(1000, 562, 100, 64, p, "#a8b0a0") + cay_lon(1290, 830, p, 1.0, 21) + "".join(E(1290 + a, 830 + b, 17, 19, am("#8a5a8f", p), INK, 3) for a, b in [(-250, -560), (-120, -520), (60, -540), (190, -570), (270, -620), (-40, -600), (130, -640), (-200, -650)])
    o += R(604, 560, 14, 270, am("#6b6a66", p), INK, 4, 2) + bang_hieu(720, 520, 310, 84, "HẺM CÂY VÚ SỮA", p, "#2f5f8f", size=33)
    # quán nước chị Bảy
    o += P("M120,560 L560,540 L600,640 L90,664 Z", am("#4f7fae", p), INK, 7) + "".join(P(f"M{120+k*88},{560-k*4} L{90+k*102},{660-k*4}", "none", am("#dfe8ee", p), 12) for k in range(1, 5)) + P("M120,650 L120,900 M556,640 L556,890", "none", INK, 11) + ban_go(330, 900, 380, 130, p) + "".join(R(200 + k * 46, 696, 28, 52, am(c, p), INK, 4, 6) for k, c in enumerate(("#d6722c", "#7a3a1c", "#e8c84a", "#5f9a5a", "#d8dcdc"))) + E(450, 742, 34, 12, am("#c9cfd2", p), INK, 4) + ghe_dau(180, 940, .95, p) + ghe_dau(480, 950, .95, p) + ghe_dau(620, 920, .9, p, "#2f6f9f")
    o += cot_dien(1600, 850, 640, p, 1, t != "mua", uid + "x") + day_dien([(-200, 240), (1600, 232), (2300, 230)]) + chau(1480, 850, .8, p) + cho(1700, 950, .62, p, lat=True) + co_bui(1500, 1920, 1074, p, 5, 60)
    if t != "chieu": o += bong_den(340, 600, 40, uid + "q", 300, .6)
    if t == "mua": o += vung(p, [(900, 930, 260), (500, 1020, 200), (1330, 1000, 180)]) + mua(80, 8)
    return o
for t in ("chieu", "dem", "mua"): add("hem_dau_" + t, hem_dau(t, "hd" + t))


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
for t, u in (("chieu", "chieu"), ("dem", "toi"), ("mua", "mua")): add("hem_" + u, hem(t, "he" + u), 1030, 1.12)

# ------------------------------------------------------------------ nhà bà Tư
def cong_tu(t, uid, xe=None):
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
add("cong_tu_chieu", cong_tu("chieu", "ctc")); add("cong_tu_toi", cong_tu("dem", "ctt", XANH)); add("cong_tu_trang", cong_tu("chieu", "ctg", TRANG_))
NGOC_MAT = dau(0, 20, 1.75, DA_Q, BLACK, "braid", "to", "cuoi", moc="") if False else ""


def ngoc_anh(sau=False):
    """Chân dung Ngọc: hai bím, nơ đỏ, áo dài trắng."""
    b = P("M-150,340 Q-150,170 -60,150 L60,150 Q150,170 150,340 Z", "#f4f1e6", INK, 8) + P("M-34,146 L-34,176 Q0,196 34,176 L34,146 Z", "#e6e0cc", INK, 6)
    for d in (-1, 1): b += bim(d * 86, 40, d * 108, 250, 5, 44, BLACK)
    return b + dau(0, 10, 1.55, DA_Q, BLACK, "short", "to", "cuoi")


def ban_tho_nho(x, y, p, uid):
    return R(x - 260, y, 520, 40, "#7a3a26", INK, 7, 3) + P(f"M{x-240},{y+40} L{x-240},{y+330} M{x+240},{y+40} L{x+240},{y+330}", "none", "#5a2a1c", 20) + "".join(P(f"M{x-250+k*62},{y+40} q32,46 62,0", "#a8322a", INK, 4) for k in range(8)) + R(x - 86, y - 250, 172, 216, "#3a2217", INK, 8, 4) + R(x - 68, y - 232, 136, 180, "#4a5f68", INK, 4, 2) + f'<clipPath id="k{uid}"><rect x="{x-66}" y="{y-230}" width="132" height="176"/></clipPath><g clip-path="url(#k{uid})">{G(ngoc_anh(), f"translate({x},{y-150}) scale(.42)")}</g>' + nhang(x - 170, y, 1.1) + nhang(x - 150, y, 1.1) + den(x + 160, y, uid + "l", .75, 300, .7) + chen(x + 100, y, .3)


def nha_tu(t, uid):
    dem = t == "dem"; p = TIME["dem" if dem else "ngay"]; o = tuong_voi("#7f6f5a" if dem else "#cdb58e", 800, 9, "#4f5f5a" if dem else "#6f8f80") + san_gach(800, "#7f5644" if dem else "#b98464", "#6d4838" if dem else "#a06f50")
    o += ban_tho_nho(960, 470, p, uid) + R(130, 220, 270, 300, "#101c34" if dem else "#f2b27a", INK, 10, 3) + "".join(P(f"M{130+k*54},220 l0,300", "none", INK, 8) for k in range(1, 5)) + bong_giay(130, 440, 270, 70, p) + P("M110,206 L230,206 Q210,380 120,520 Z M420,206 L300,206 Q320,380 410,520 Z", am("#a86a8a", p), INK, 6)
    o += lich_tuong(560, 250, 1.05, p, "25") + R(1330, 260, 180, 130, am("#6b4c33", p), INK, 6, 3) + R(1342, 272, 156, 106, am("#f6efdc", p), INK, 3, 2) + chu(1420, 308, "GIẤY KHEN", 21, am("#a8322a", p), "middle", kieu=DAM) + chu(1420, 338, "Học sinh giỏi", 20, am("#3a3638", p), "middle") + chu(1420, 366, "Lớp 9A", 20, am("#3a3638", p), "middle")
    o += G(P("M0,0 L40,28 L150,28 L190,0 L160,40 L170,300 L20,300 L30,40 Z", am("#f4f1e6", p), INK, 6) + P("M95,-34 L95,8 M60,14 L130,14", "none", INK, 6), "translate(1590,250)") + R(1560, 560, 280, 250, am("#6b4c33", p), INK, 8, 4) + R(1580, 580, 240, 100, am("#7f5c40", p), INK, 5, 3) + R(1580, 694, 240, 100, am("#7f5c40", p), INK, 5, 3) + "".join(R(1600 + k * 34, 494, 26, 66, am(c, p), INK, 4, 2) for k, c in enumerate(("#c96a5a", "#4f7fae", "#d8b04a", "#5f8f6a", "#e8e2d2")))
    o += ban_go(760, 980, 560, 130, p, "#8a5a3a") + chen(620, 832, .46, "#fbf8ee", True) + chen(900, 832, .46, "#fbf8ee", True) + E(760, 832, 70, 17, "#d8dce0", INK, 5) + P("M716,830 q44,-34 88,0", "#c98a4a", INK, 4) + P("M560,836 l60,-6 M930,836 l60,-6", "none", am("#a8703a", p), 6) + ghe_dau(420, 1000, 1.15, p) + ghe_dau(1110, 1000, 1.15, p) + R(170, 860, 170, 130, am("#a08a5a", p), INK, 6, 10) + "".join(P(f"M170,{880+k*26} l170,0", "none", am("#7f6a42", p), 5) for k in range(4))
    return o + bong_den(960, -10, 90, uid + "b", 640 if dem else 260, .7 if dem else .25) + (toi(.14, "#0a1020") if dem else "")
for t in ("chieu", "dem"): add("nha_tu_" + t, nha_tu(t, "tu" + t), 1040, 1.2)

# ------------------------------------------------------------------ tiệm Hai Rỡ
def tiem_hai(t, uid, he=False, xe=None):
    p = TIME[t]; o = troi(uid, t) + rang_xa(600, p, 140) + chuoi(180, 850, p, 1.2) + chuoi(1800, 850, p, 1.2) + dua(60, 800, 520, p, 20) + dat_(800, p)
    o += tuong_go(470, 330, 990, 480, am("#7a5f48", p), 12) + R(470, 330, 990, 480, "none", INK, 9, 0) + P("M400,350 L560,190 L1370,190 L1530,350 Z", am("#7f7066", p), INK, 9) + "".join(P(f"M{560+k*68},192 L{400+k*94},348", "none", am("#5a4d44", p), 6) for k in range(1, 12)) + P("M900,196 l60,70 l40,-8 l-30,-60 Z", am("#4a3f38", p), INK, 5)
    o += "".join(R(700 + k * 88, 440, 82, 370, am("#4f6a70" if k % 2 else "#456068", p), INK, 6, 2) for k in range(6 if not he else 3)) + (R(964, 440, 130, 370, "#e8a24a", INK, 7, 0) + P("M964,810 L1094,810 L1260,1060 L900,1060 Z", "#e8a24a", "none", 0, 'opacity=".25"') + glow(uid + "h", 1030, 640, 340, .8) + "".join(R(1100 + k * 88, 440, 82, 370, am("#456068", p), INK, 6, 2) for k in range(1)) if he else "")
    o += bang_hieu(960, 356, 560, 80, "SỬA XE — HAI RỠ", p, "#8a3a2a", size=44, treo=True) + "".join(lop_xe(x, y, 46, p, True) for x, y in ((540, 460), (540, 590), (1390, 460))) + "".join(P(f"M{x},810 L{x+30},640", "none", am("#8f9699", p), 8) for x in (500, 524, 1330, 1350))
    o += lop_xe(560, 830, 56, p) + lop_xe(600, 800, 56, p) + ghe_dau(1420, 860, 1.0, p) + R(1500, 780, 110, 90, am("#6d5a3a", p), INK, 6, 4) + E(1555, 780, 55, 14, am("#3a2f22", p), INK, 5) + loang(900, 940, 200, 40, "#000", .3, 6) + G(xe_dap(0, 0, .55, "#7a5a44", False, p, no_do=False), "translate(300,900) rotate(8)") + co_bui(0, 420, 1072, p, 4, 90) + co_bui(1560, 1920, 1072, p, 9, 100) + meo(1240, 340 - 4 - 0, .42, p)[:0]
    if xe: o += xe_dap(840, 950, .86, xe, False, p)
    if t == "mua": o += vung(p, [(860, 980, 260), (1320, 1010, 170)]) + mua(80, 9)
    elif t == "dem": o += bong_den(660, 356, 34, uid + "b", 230, .45)
    return o
add("tiem_hai_toi", tiem_hai("dem", "tht")); add("tiem_hai_mua", tiem_hai("mua", "thm", True)); add("tiem_hai_xe", tiem_hai("chieu", "thx", False, XANH))


def trong_tiem(uid):
    p = TIME["dem"]; o = tuong_go(0, 0, 1920, 780, "#5a4634", 7) + loang(500, 300, 260, 160, "#000", .3, 3) + loang(1400, 260, 300, 160, "#000", .3, 5) + f'<rect y="780" width="1920" height="300" fill="#4a423c"/>' + P("M0,780 L1920,780", "none", INK, 8) + loang(700, 940, 260, 60, "#000", .4, 2) + loang(1300, 980, 220, 50, "#000", .4, 4)
    o += R(60, 170, 250, 240, "#1a2436", INK, 9, 2) + "".join(P(f"M{60+k*62},170 l0,240", "none", INK, 8) for k in range(1, 4)) + "".join(P(f"M{80+k*37},180 l-12,220", "none", "#5f7a94", 4) for k in range(6)) + ke_do(560, 640, 360, 420, p, 3, 4, "xe") + "".join(lop_xe(x, 210, 66, p, True) for x in (830, 970)) + G("".join(P(f"M{k*52},0 l0,{h} m-13,0 l26,0", "none", "#9aa2a6", 11) for k, h in enumerate((110, 84, 130, 96, 120, 74))), "translate(1080,180)") + R(1050, 160, 330, 22, "#7b5638", INK, 5, 2)
    o += ban_go(470, 830, 520, 170, p, "#6b4c33") + R(300, 610, 90, 50, "#a8322a", INK, 5, 6) + P("M430,650 l80,-26 l40,30 Z", "#8f9699", INK, 5) + E(620, 648, 40, 12, "#3a3638", INK, 4) + lop_xe(860, 720, 70, p) + lop_xe(900, 700, 70, p)
    # tấm bạt phủ ba gác
    o += P("M1430,820 L1470,560 Q1540,470 1640,500 Q1760,440 1880,540 L1960,840 Q1880,870 1800,836 Q1700,880 1600,838 Q1510,872 1430,820 Z", "#4f6272", INK, 9) + P("M1520,530 Q1560,680 1510,830 M1660,500 Q1690,690 1650,846 M1810,500 Q1800,690 1840,840", "none", "#394957", 7) + E(1560, 838, 60, 60, "none", "#1c1a1c", 16)
    o += G(xe_dap(0, 0, .82, XANH, False, p), "translate(1010,1000) rotate(-90) translate(-60,-20) scale(1)")[:0] + G(xe_dap(0, 0, .8, XANH, False, p), "translate(900,1050) skewX(-38) scale(1,.52)")
    o += R(1330, 740, 90, 80, "#6d5a3a", INK, 6, 4) + P("M1250,790 l60,-14 l10,16 l-60,14 Z", "#8f9699", INK, 5) + R(170, 840, 90, 110, "#a83a2a", INK, 6, 8) + chu(215, 906, "XĂNG", 24, "#fff4d8", "middle", kieu=DAM)
    return o + bong_den(960, -10, 150, uid, 760, .8) + toi(.12)
add("trong_tiem", trong_tiem("tt"), 1030, 1.2)

# ------------------------------------------------------------------ đường ruộng, trường học
def duong(t, uid, xe="", nguoi=""):
    p = TIME[t]; o = troi(uid, t) + rang_xa(560, p, 80) + f'<rect y="560" width="1920" height="520" fill="{p["grass"]}"/>' + "".join(P(f"M0,{y} L1920,{y-10}", "none", p["grass2"], 6) for y in (590, 620, 660)) + E(420, 640, 340, 26, p["water"], INK, 4) + E(1500, 610, 300, 20, p["water"], INK, 4) + dua(260, 620, 260, p, 20, .5) + dua(1660, 600, 220, p, -14, .45)
    o += P("M0,790 L1920,760 L1920,930 L0,980 Z", am("#8d8172", p), INK, 7) + "".join(P(f"M{k*250+40},{880-k*4} l130,-3 l0,12 l-130,3 Z", am("#cfc4aa", p), "none", 0) for k in range(8)) + co_bui(-20, 1940, 792, p, 3, 60) + co_bui(-20, 1940, 1080, p, 6, 130)
    o += "".join(cot_dien(x, b, h, p, s, d, uid + str(x)) for x, b, h, s, d in ((1330, 800, 620, 1, True), (560, 806, 560, .9, False))) + day_dien([(-300, 280), (560, 282), (1330, 216), (2100, 230)]) + nhang(1296, 806, .8) + nhang(1310, 806, .8)
    o += xe + nguoi
    if t == "mua": o += vung(p, [(500, 900, 240), (1100, 860, 200), (1600, 850, 160)]) + mua(110, 2)
    return o
add("duong_dem", duong("dem", "dd")); add("duong_mua", duong("mua", "dm")); add("duong_xe_bo", duong("dem", "db", xe_dap(960, 910, .95, XANH, False, TIME["dem"]) + glow("dbx", 960, 740, 420, .35, "#cfe0ff")))
def xe_may(x, y, s, p): return G(E(-150, -60, 60, 60, "none", INK, 26) + E(160, -60, 60, 60, "none", INK, 26) + E(-150, -60, 22, 22, am("#9aa2a6", p), INK, 5) + E(160, -60, 22, 22, am("#9aa2a6", p), INK, 5) + P("M-190,-150 Q-120,-190 -20,-150 L40,-110 L110,-190 L150,-190 L120,-90 L20,-60 L-80,-60 Z", am("#a8322a", p), INK, 7) + P("M-180,-170 L0,-166 L-10,-146 L-176,-146 Z", am("#2c2320", p), INK, 6) + P("M130,-190 L110,-262 L70,-270", "none", INK, 11) + E(150, -200, 24, 24, "#ffe8a8", INK, 6), f"translate({x},{y}) scale({s})")
def tam_xe_may(x, y, s, p):
    b = xe_may(0, 0, 1, p) + P("M-90,-170 Q-100,-300 -30,-350 Q40,-350 40,-300 L10,-160 Z", am("#4f6a5a", p), INK, 6) + P("M-20,-320 Q50,-270 76,-266", "none", INK, 34) + P("M-20,-320 Q50,-270 76,-266", "none", am("#4f6a5a", p), 24) + P("M-70,-170 Q30,-180 40,-120 L40,-50", "none", INK, 40) + P("M-70,-170 Q30,-180 40,-120 L40,-50", "none", am("#3b4150", p), 30) + E(0, -400, 46, 50, am(DA_T, p), INK, 6) + P("M-56,-410 Q-50,-470 10,-466 Q58,-460 56,-416 L70,-408 L-50,-402 Z", am("#3f5f8f", p), INK, 6) + E(24, -402, 6, 7, INK, "none", 0)
    return G(b, f"translate({x},{y}) scale({s})") + P(f"M{x+160*s},{y-196*s} L{x+900},{y-330*s} L{x+900},{y+20} Z", "#ffe8a8", "none", 0, 'opacity=".2"')
add("duong_mua_tam", duong("mua", "dt", tam_xe_may(760, 900, 1.05, TIME["mua"])))


def truong(uid):
    p = TIME["chieu"]; o = troi(uid, "chieu") + rang_xa(600, p, 90) + dat_(810, p); c = am("#e0c480", p)
    o += R(180, 330, 1560, 470, c, INK, 8, 0) + P("M140,346 L240,220 L1680,220 L1780,346 Z", am("#a8553a", p), INK, 8) + "".join(P(f"M{240+k*80},222 L{140+k*91},344", "none", am("#7a3a28", p), 5) for k in range(1, 18)) + R(180, 550, 1560, 26, HV_D(c), INK, 5, 0)
    o += "".join(R(240 + k * 190, y, 110, h, am("#4f7f8a", p), INK, 6, 2) + P(f"M{295+k*190},{y} l0,{h}", "none", INK, 4) for k in range(8) for y, h in ((390, 120), (610, 190)))
    o += R(400, 560, 60, 270, am("#c9bfa8", p), INK, 7, 2) + R(1460, 560, 60, 270, am("#c9bfa8", p), INK, 7, 2) + P("M400,560 Q960,400 1520,560 L1520,500 Q960,340 400,500 Z", am("#2f5f8f", p), INK, 7) + f'<path id="cv{uid}" d="M470,540 Q960,396 1450,540" fill="none"/><text font-size="44" {DAM} fill="#fff4d8"><textPath href="#cv{uid}" startOffset="50%" text-anchor="middle">TRƯỜNG TRUNG HỌC CƠ SỞ</textPath></text>'
    o += cay_lon(1700, 850, p, .95, 14).replace(p["leaf"], "#a8452f").replace(p["leaf2"], "#7f3a2a") + R(940, 470, 10, 330, am("#8f9699", p), INK, 3, 2) + f'<g class="mv-sway">{P("M950,474 L1070,490 L1070,560 L950,546 Z", am("#d6322c", p), INK, 4) + P("M1008,496 l5,14 l15,1 l-12,9 l4,15 l-12,-9 l-12,9 l4,-15 l-12,-9 l15,-1 Z", "#ffd84a", "none", 0)}</g>'
    o += chau(560, 830, .85, p) + chau(1370, 830, .85, p, "#e8b93a") + "".join(xe_dap(x, 880, .42, cc, False, p, no_do=False) for x, cc in ((190, "#c96a5a"), (300, "#5f8fae"))) + ghe_dau(1600, 900, .9, p)
    return o
add("truong", truong("tr"))

# ------------------------------------------------------------------ người đạp xe
P_C, P_D = TIME["chieu"], TIME["dem"]
nguoi_ngan = lambda x, y, s, p, **k: nguoi_dap(x, y, s, XANH, "#f4f1e6", "#2f4a7a", BLACK, DA_N, False, p, **k)
nguoi_tam = lambda x, y, s, p, **k: nguoi_dap(x, y, s, XANH, AO_T, "#3b4150", BLACK, DA_T, False, p, **k)
nguoi_ngoc = lambda x, y, s, p, **k: nguoi_dap(x, y, s, TRANG_, "#f7f5ee", "#efece2", BLACK, DA_Q, True, p, **k)
add("xe_ngan_pho", pho("chieu", "xn") + nguoi_ngan(960, 1030, .98, P_C)); add("xe_tam_pho", pho("chieu", "xt") + nguoi_tam(940, 1036, 1.05, P_C)); add("xe_tam_hem", hem("chieu", "xh") + nguoi_tam(960, 1040, 1.02, P_C))
long_den = lambda x, y, s, c="#e0302a", sang=True, uid="ld": (glow(uid, x, y, int(260 * s), .7, "#ff9a5a") if sang else "") + G("".join(P(f"M0,-100 L24,-30 L0,0 L-24,-30 Z", c if k % 2 else "#f2b13a", INK, 5, f'transform="rotate({k*72})"') for k in range(5)) + E(0, 0, 112, 112, "none", INK, 6) + E(0, 0, 24, 24, "#ffe08a", INK, 4), f"translate({x},{y}) scale({s})")
add("xe_ngoc_pho", pho("chieu", "xg") + nguoi_ngoc(960, 1030, 1.0, P_C) + long_den(1215, 740, .55, uid="ldg")); add("xe_ngoc_dem", duong("dem", "xd", nguoi_ngoc(900, 940, .95, P_D, op=.82) + glow("xdg", 900, 660, 420, .4, "#cfe0ff") + long_den(1140, 670, .5, uid="ldx")))
add("xe_dat_hem", hem_dau("chieu", "xv") + G(xe_dap(0, 0, .82, XANH, False, P_C), "translate(1090,1000)") + G(R(-40, -300, 86, 160, am("#f4f1e6", P_C), INK, 6, 26) + P("M-34,-146 L44,-146 L38,-10 L8,-10 L4,-110 L-4,-10 L-34,-10 Z", am("#2f4a7a", P_C), INK, 6) + P("M20,-270 Q90,-250 140,-262", "none", INK, 34) + P("M20,-270 Q90,-250 140,-262", "none", am("#f4f1e6", P_C), 24) + E(146, -262, 15, 14, am(DA_N, P_C), INK, 5) + dau(4, -350, .62, am(DA_N, P_C), BLACK, "bob", "to", "ha"), "translate(1050,1000) scale(1.05)"))

# ================================================================== B-ROLL
for k, g, m in (("b_dong_ho", 5, 15), ("b_dong_ho13", 5, 13), ("b_dong_ho14", 5, 14), ("b_dong_ho6", 6, 0)): add(k, dong_ho(k, g, m))
add("b_pov", duong_troi("pv", "chieu", ghi=True, mau=XANH)); add("b_pov_re", duong_troi("pr", "chieu", ghi=True, mau=XANH, re=True, hem=True)); add("b_pov_dem", duong_troi("pd", "dem", mau=XANH)); add("b_pov_mua", duong_troi("pm", "mua", mau="#a8322a", mua_=True))
add("b_anh_tho", anh_tho("at", ngoc_anh(), "NGUYỄN THỊ NGỌC")); add("b_mat_tam", mat_can("mt", DA_T)); add("b_mat_ngan", mat_can("mn", DA_N, "#3a2416", G(E(0, 0, 90, 90, "#f6eedb", "none", 0, 'opacity=".7"') + P("M0,0 L70,6 M0,0 L20,50", "none", INK, 9)), mo=1.1))
add("b_mat_hai", mat_can("mh", DA_H, "#3a2c20", mo=1.15)); add("b_mat_mua", mat_can("mm", DA_T, "#3a2416", G("".join(P(f"M{x},-120 l-12,240", "none", "#a9bccd", 6) for x in range(-110, 130, 34)) + G(xe_dap(0, 0, .3, TRANG_, False, TIME["mua"]), "translate(0,70)")), "#0a1018"))
add("b_banh_chieu", banh_quay("bc", "chieu", XANH)); add("b_ban_dap", troi("bd", "chieu") + dat_(930, P_C) + G(xe_dap(0, 0, 3.0, XANH, True, P_C), "translate(1010,1290)"))
add("b_chuong", chuong_xe("ch")); add("b_chuong_im", chuong_xe("ci", reo=False, c1="#8a9a6a")); add("b_chuong_sang", chuong_xe("cs", c1="#c98a5a"))
add("b_no", nen("no", "#4a5f66", "#0b1012") + P("M-20,640 Q600,560 1000,600 Q1500,640 1940,560", "none", INK, 120) + P("M-20,640 Q600,560 1000,600 Q1500,640 1940,560", "none", "#aeb6b8", 94) + P("M-20,616 Q600,536 1000,576 Q1500,616 1940,536", "none", "#e4e9ea", 14) + f'<g class="mv-sway" style="transform-origin:50% 20%">{no(960, 590, 5.4)}</g>' + glow("nol", 1500, 100, 800, .4))
add("b_chan_ngan", buoc_chan("cn", "ngay", quan="#2f4a7a", skin=DA_N, dep_="#c96a5a")); add("b_chan_tam", buoc_chan("ct", "dem"))
bac_ = lambda n, c: R(-190, -92, 380, 184, c, INK, 7, 5) + R(-170, -74, 340, 148, "none", HV_D(c), 4, 3) + E(-70, 0, 46, 54, "none", HV_D(c), 5) + chu(76, 20, n, 50, HV_D(c, .5), "middle", kieu=DAM)
add("b_tien", nen("ti", "#7f9a86", "#1c2a22") + van_go(0, "#8a6238", "#6b4a2c") + "".join(G(bac_(n, c), f"translate({x},{y}) rotate({r})") for n, c, x, y, r in (("20.000", "#7fa8c4", 760, 420, -14), ("20.000", "#7fa8c4", 1080, 380, 8), ("10.000", "#c97a6a", 900, 560, -4), ("10.000", "#c97a6a", 1220, 590, 16), ("5.000", "#8fa8b8", 690, 660, 10), ("5.000", "#8fa8b8", 1000, 720, -9))) + G(tay(0, 0, 0, 1.7, DA_T, AO_T, True), "translate(1330,980) rotate(-30)") + glow("til", 400, 60, 700, .35))
add("b_xe_goc", f'<rect width="1920" height="1080" fill="#5f5a48"/>' + tuong_go(0, 0, 1920, 760, "#6f5a42", 3) + dat_(760, TIME["ngay"]) + "".join(xe_dap(x, 960, .9, c, False, TIME["chieu"], no_do=False, gio=False) for x, c in ((260, "#7a5a44"), (560, "#6d5a4a"))) + P("M1250,0 L1700,0 L1300,1080 L640,1080 Z", "#fff2c0", "none", 0, 'opacity=".2"') + xe_dap(1040, 990, 1.25, "#4fb0a4", False, TIME["ngay"]) + lop_xe(1660, 880, 110, TIME["chieu"]) + lop_xe(1720, 800, 110, TIME["chieu"]) + glow("xgl", 1040, 700, 620, .3))
co_le = P("M-200,-26 L140,-26 Q160,-70 220,-70 L196,-28 L216,0 L196,28 L220,70 Q160,70 140,26 L-200,26 Q-250,60 -290,20 Q-300,-40 -250,-52 Q-214,-50 -200,-26 Z", "#a8b0b4", INK, 10) + E(-250, 0, 22, 22, "#4a423c", INK, 7)
add("b_co_le", nen("cl", "#a8977a", "#4a3c2a") + dat_(0, TIME["ngay"]) + f'<g {mot_lan("mv-rot", .55, .05)}>{G(co_le, "translate(960,640) rotate(-18) scale(1.4)")}</g>' + G("".join(P(f"M{math.cos(a)*300:.0f},{math.sin(a)*110:.0f} L{math.cos(a)*400:.0f},{math.sin(a)*150:.0f}", "none", "#e8dcc0", 10) for a in [k * .7 for k in range(9)]), "translate(960,700)", mot_lan("mv-hien", .2, .4)) + G(dep(0, 0, 2.6, TIME["ngay"], "#5a4a3a", 160), "translate(960,1040)"))
add("b_siet_oc", nen("so", "#7f9a9a", "#1c2a2c") + P("M960,-50 L960,420", "none", INK, 120) + P("M960,-50 L960,420", "none", "#c3cacb", 92) + P("M880,420 L1040,420 L1080,1100 L840,1100 Z", XANH, INK, 14) + R(850, 400, 220, 110, "#aeb6b8", INK, 11, 10) + P("M850,440 L1070,440 M850,474 L1070,474", "none", INK, 5) + f'<g {lap("mv-lacnhe", .9, "0% 50%")}>{G(co_le, "translate(1290,455) scale(1.15,1.15) rotate(180)")}{G(tay(0, 0, 0, 1.8, DA_T, AO_T, True), "translate(1560,560) rotate(-70)")}</g>')
co = lambda uid, t: troi(uid, t) + rang_xa(700, TIME[t], 100) + dat_(860, TIME[t])
add("b_co_re", co("cr", "chieu") + f'<g {mot_lan("mv-re2", 2.6, .4, "960px 200px", False)}>' + P("M700,300 Q720,-40 960,-60 Q1200,-40 1220,300", "none", INK, 60) + P("M700,300 Q720,-40 960,-60 Q1200,-40 1220,300", "none", XANH, 38) + P("M760,980 L820,180 M1160,980 L1100,180", "none", INK, 52) + P("M760,980 L820,180 M1160,980 L1100,180", "none", XANH, 32) + E(960, 640, 90, 400, "#33302f", INK, 14) + E(960, 640, 46, 350, "#c3cacb", INK, 7) + "".join(P(f"M914,{y} l92,0", "none", "#5a5558", 7) for y in range(270, 1020, 50)) + R(740, 600, 440, 34, "#c3cacb", INK, 8, 10) + "</g>")
SETS["b_co_re"]["svg"] = SETS["b_co_re"]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-re2{0%{transform:skewY(0) scaleX(1) translateX(0)}100%{transform:skewY(-9deg) scaleX(1.5) translateX(90px)}}@keyframes mv-quayt", 1)
SETS["b_co_le"]["svg"] = SETS["b_co_le"]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-rot{0%{transform:translateY(-700px) rotate(-60deg)}60%{transform:translateY(0) rotate(6deg)}78%{transform:translateY(-46px) rotate(-5deg)}100%{transform:translateY(0) rotate(0)}}@keyframes mv-quayt", 1)
add("b_trang", trang_may("tg")); add("b_mai_mua", mai_mua("ma"))
pN = TIME["dem"]
add("b_banh_dem", tuong_go(0, 0, 1920, 860, "#4a3a2c", 6) + f'<rect y="860" width="1920" height="220" fill="#5a544c"/>' + P("M0,860 L1920,860", "none", INK, 8) + G(xe_dap(0, 0, 2.9, XANH, False, pN), "translate(330,1010)") + G(f'<g {lap("mv-quayt", 1.5, "0 0", "linear", False)}>' + "".join(P(f"M0,0 L{262*math.cos(a):.0f},{262*math.sin(a):.0f}", "none", "#aeb8bc", 7) for a in [k * math.pi / 7 for k in range(14)]) + P("M-46,-240 L46,-240", "none", "#e0632f", 24) + "</g>" + E(0, 0, 36, 36, "#c3cacb", INK, 9), "translate(910,703)") + P("M1400,860 L1500,0 L1920,0 L1920,860 Z", "#ffe8a8", "none", 0, 'opacity=".07"') + glow("bdl", 900, 600, 760, .3, "#cfe0ff") + toi(.12))
ong = lambda c: P("M-60,320 L1980,560", "none", INK, 330) + P("M-60,320 L1980,560", "none", c, 306) + P("M-60,232 L1980,472", "none", "#ffffff", 20, 'opacity=".28"')
son = lambda w: "".join(G(P(d, TRANG_, INK, 5), "") for d in (["M760,330 l80,-40 l110,30 l60,70 l-70,60 l-120,-10 l-70,-50 Z"] if w == 1 else ["M560,300 l140,-60 l230,20 l210,60 l170,30 l60,90 l-90,110 l-220,10 l-240,-50 l-200,-40 l-80,-90 Z"]))
add("b_troc_son", nen("ts", "#3a4a50", "#080c0e") + ong(XANH) + son(1) + glow("tsl", 700, 260, 700, .55) + G(tay(0, 0, 0, 1.5, DA_T, AO_T, True), "translate(1250,820) rotate(-40)"))
dao = P("M0,0 L330,-30 Q380,-20 396,10 L0,30 Z", "#c9d0d3", INK, 8) + R(-190, -8, 200, 46, "#7a4a2c", INK, 8, 14)
add("b_cao_son", nen("ks", "#3a4a50", "#080c0e") + ong(XANH) + son(2) + f'<g {lap("mv-day", .55)}>{G(dao, "translate(1330,560) rotate(196)")}{G(tay(0, 0, 0, 1.6, DA_T, AO_T, True), "translate(1450,650) rotate(-60)")}</g>' + "".join(f'<g style="animation:mv-giot 1.1s linear {-k*.2}s infinite;--roi:420px">{P(f"M{700+k*70},470 l22,-8 l10,14 l-20,12 Z", XANH, INK, 3)}</g>' for k in range(6)) + glow("ksl", 700, 260, 700, .5))
for k in ("b_cao_son",): SETS[k]["svg"] = SETS[k]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-day{0%,100%{transform:translate(60px,8px)}50%{transform:translate(-210px,-26px)}}@keyframes mv-quayt", 1)
add("b_ten_ngoc", nen("tn", "#3a4a50", "#080c0e") + ong(XANH) + son(2) + f'<g {mot_lan("mv-hien", .8, .3)}>' + G(chu(0, 0, "NGỌC  9A", 118, "#4a3a34", "middle", kieu='font-family="Segoe Print,Comic Sans MS,cursive" font-weight="700"'), "translate(935,452) rotate(6.7)") + "</g>" + glow("tnl", 800, 300, 760, .55))
def tay_ma(uid):
    o = duong_troi(uid, "chieu", ghi=False, mau=XANH, hem=False) + toi(.25)
    o += P("M200,760 Q900,560 1720,700", "none", INK, 120) + P("M200,760 Q900,560 1720,700", "none", "#aeb6b8", 94) + R(1160, 560, 620, 210, "#2c2320", INK, 12, 80).replace("<rect", '<rect transform="rotate(8 1470 665)"')
    t1 = R(-190, -110, 420, 230, DA_T, INK, 11, 90) + "".join(R(-180 + k * 100, -160, 92, 180, DA_T, INK, 9, 42) for k in range(4)) + P("M230,-40 L620,120 L560,330 L170,120 Z", AO_T, INK, 11)
    t2 = R(-150, -86, 300, 170, "#b9cfd2", INK, 8, 74) + "".join(R(-150 + k * 74, -130 - (k in (1, 2)) * 22, 64, 160, "#b9cfd2", INK, 7, 30) + E(-118 + k * 74, -104 - (k in (1, 2)) * 22, 16, 18, "#dfeaea", "#7f979c", 3) for k in range(4)) + P("M-120,66 L-1500,-560 L-1300,-900 L-70,-84 Z", "#dfe6e6", INK, 10) + P("M-150,40 Q-150,-20 -84,-76", "none", INK, 9) + P("M-240,-30 L-900,-380 M-200,-90 L-800,-450", "none", "#a9b6b9", 8) + "".join(E(x, y, 8, 12, "#e8f6fa", "#7f979c", 3) for x, y in ((-60, 60), (40, 70), (120, 40)))
    return o + G(t1, "translate(1400,640) rotate(8)") + f'<g {mot_lan("mv-dat", 1.3, .15)}>{G(t2, "translate(1330,500) rotate(8)")}</g>' + glow(uid + "l", 1200, 420, 620, .35, "#bfe0ff")
add("b_tay_ma", tay_ma("tm")); SETS["b_tay_ma"]["svg"] = SETS["b_tay_ma"]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-dat{0%{transform:translate(-520px,-420px);opacity:.2}70%{transform:translate(0,14px);opacity:.92}100%{transform:translate(0,0);opacity:.92}}@keyframes mv-quayt", 1)
add("b_cua_mo", cua_he("cm", glow("cml", 960, 560, 420, .7) + den(960, 900, "cmd", 1.1, 300, .6), "#4f7f6a", "#c9a878"))
add("b_yen_sau", co("ys", "chieu") + G(xe_dap(0, 0, 3.4, XANH, False, P_C, no_do=False), "translate(1160,1330)") + "".join(f'<g style="animation:mv-giot 1.5s linear {-k*.5}s infinite;--roi:480px">{P(f"M{x},452 q-14,26 0,38 q14,-10 0,-38 Z", "#bfe2ee", INK, 4)}</g>' for k, x in enumerate((420, 560, 700))) + "".join(E(x, 440, a, 9, "#a9c4d0", INK, 3) for x, a in ((430, 60), (560, 80), (690, 50))) + glow("ysl", 560, 330, 420, .4, "#cfe6ff"))
add("b_long_den", nen("lg", "#5a2a26", "#0a0405") + "".join(P(f"M{x},-10 L{x},{y-150*s:.0f}", "none", INK, 6) + f'<g {lap("mv-lacnhe", 3+k*.5, "50% 0%")}>{long_den(x, y, s, c, True, f"lg{k}")}</g>' for k, (x, y, s, c) in enumerate(((420, 430, 1.4, "#e0302a"), (980, 520, 2.3, "#d6286a"), (1560, 400, 1.5, "#2f9a5a")))))
def mam(uid, n):
    o = nen(uid, "#7a5a3c", "#140c06") + van_go(420, "#7a5434", "#5f3f26"); xs = {2: (650, 1230), 3: (470, 960, 1450)}[n]; c1 = {2: 2.1, 3: 1.6}[n]
    o += E(960, 610, 210, 56, "#d8dce0", INK, 9) + P("M820,600 q140,-90 280,0", "#c98a4a", INK, 7) + P("M880,560 q40,-24 60,8 M960,556 q50,-20 80,14", "none", "#5f8f3a", 11) if n == 2 else ""
    for k, x in enumerate(xs): o += chen(x, 860, c1, "#fbf8ee", True) + P(f"M{x-150},{920} l300,-14 M{x-150},{940} l300,-14", "none", "#a8703a", 11)
    return o + den(1740, 620, uid + "d", 1.5, 560, .7)
add("b_hai_chen", mam("hc", 2)); add("b_ba_chen", mam("bc3", 3))
pM = TIME["mua"]
def den_pha(uid, gan=False):
    o = duong_troi(uid, "mua", den_=False, ghi=False, mua_=False); s = 1.0 if not gan else 2.4
    b = P("M-170,-150 L170,-150 L200,60 L-200,60 Z", "#3f5f7a", INK, 9) + R(-120, -120, 240, 100, "#101820", INK, 7, 8) + R(-230, 40, 460, 70, "#5a4a3a", INK, 8, 6) + E(0, 10, 44, 44, "#fff6d0", INK, 7) + R(-22, 80, 44, 110, "#1c1a1c", INK, 7, 14)
    return o + G(f'<g {lap("mv-ruc", .3, kieu="linear")}>{b}</g>', f"translate(960,{620 if not gan else 640}) scale({s})") + glow(uid + "g", 960, 640, 560 if not gan else 1300, .95, "#fff2c0", False) + mua(120, 3)
add("b_den_xe", den_pha("dx")); add("b_loa_den", den_pha("lo", True))
def pov_ba_gac(uid):
    o = duong_troi(uid, "mua", den_=True, ghi=False, mua_=True) + f'<g style="animation:mv-toigan 1.9s ease-in {T0}s both;transform-origin:985px 500px">' + G(E(0, 0, 15, 40, "#c3cacb", INK, 3) + R(-26, -96, 52, 70, "#f4f1e6", INK, 4, 14) + E(0, -116, 20, 22, BLACK, INK, 3) + bim(-14, -106, -20, -52, 4, 11, BLACK) + bim(14, -106, 20, -52, 4, 11, BLACK), "translate(985,560)") + "</g>"
    return o + P("M300,1080 Q360,860 640,850 L1280,850 Q1560,860 1620,1080 Z", "#3f5f7a", INK, 12) + P("M420,930 Q600,800 760,840 M1500,930 Q1320,800 1160,840", "none", INK, 46) + P("M420,930 Q600,800 760,840 M1500,930 Q1320,800 1160,840", "none", "#8f9699", 28) + E(960, 880, 60, 40, "#ffe8a8", INK, 9)
add("b_pov_ba_gac", pov_ba_gac("pb")); SETS["b_pov_ba_gac"]["svg"] = SETS["b_pov_ba_gac"]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-toigan{0%{transform:scale(.6)}100%{transform:scale(2.6)}}@keyframes mv-quayt", 1)
add("b_then", then_cua("th", False, "#456068") + f'<g {lap("mv-go", 1.0)}>{G(tay(0, 0, 0, 2.2, DA_T, AO_T, True), "translate(560,900) rotate(20)")}</g>')
SETS["b_then"]["svg"] = SETS["b_then"]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-go{0%,100%{transform:translateX(0)}20%{transform:translateX(70px)}40%{transform:translateX(0)}55%{transform:translateX(70px)}75%{transform:translateX(0)}}@keyframes mv-quayt", 1)
add("b_mat_khe", "<g>" + mat_can("mk", DA_H, "#3a2c20", mo=1.15) + "</g>" + tuong_go(-60, 0, 800, 1080, "#3f545a", 2) + tuong_go(1230, 0, 760, 1080, "#3f545a", 5) + P("M740,0 L740,1080 M1230,0 L1230,1080", "none", INK, 16) + toi(.2))
add("b_bang_hieu", tiem_hai("dem", "bh")[:0] + tuong_go(0, 0, 1920, 1080, "#4a3a2c", 8) + P("M430,-10 L430,330 M1490,-10 L1490,330", "none", INK, 12) + f'<g {lap("mv-lacnhe", 3.2, "50% 0%")}>' + R(250, 320, 1420, 440, "#7a3226", INK, 16, 10) + R(286, 356, 1348, 368, "none", "#f0d9a8", 7, 6) + chu(960, 490, "SỬA XE", 96, "#f0d9a8", "middle", kieu=DAM) + chu(960, 670, "HAI RỠ", 170, "#fff4d8", "middle", kieu=DAM) + loang(500, 640, 160, 80, "#000", .25, 4) + "</g>" + glow("bhl", 960, 200, 900, .45) + toi(.1))
add("b_nhang_cot", troi("nc", "dem") + rang_xa(620, pN, 90) + dat_(820, pN) + R(1010, -20, 210, 900, "#6d6c6a", INK, 12, 0) + "".join(P(f"M{1040+k*40},{100+k*190} l30,40 l-14,40", "none", "#4a4948", 6) for k in range(4)) + E(860, 900, 120, 46, "#8a5a3a", INK, 9) + "".join(nhang(800 + k * 24, 880, 2.0 + (k % 3) * .14) for k in range(6)) + G(tay(0, 0, 0, 1.6, DA_H, "#8c5046", True), "translate(620,860) rotate(30)")[:0] + co_bui(1240, 1920, 1078, pN, 3, 150) + co_bui(0, 620, 1078, pN, 8, 130) + glow("ncl", 860, 640, 460, .5, "#ff9a5a"))
chai = lambda x, y, s, c: G(P("M-60,0 L-60,-240 Q-56,-300 -24,-330 L-24,-420 L24,-420 L24,-330 Q56,-300 60,-240 L60,0 Z", c, INK, 9) + R(-52, -210, 104, 120, "#f4efe0", INK, 5, 4) + R(-28, -446, 56, 34, "#a8322a", INK, 6, 4), f"translate({x},{y}) scale({s})")
add("b_chai_ruou", nen("cr2", "#4a5a4a", "#0c100c") + van_go(760, "#6b4c33", "#4d3524") + chai(620, 860, 1.35, "#5f8f6a") + chai(860, 880, 1.35, "#8a5a3a") + f'<g {mot_lan("mv-do", 1.6, 1.0, "1240px 880px", False)}>{chai(1240, 880, 1.35, "#5f8f6a")}</g>' + chen(1040, 900, 1.2) + glow("crl", 700, 200, 800, .5))
SETS["b_chai_ruou"]["svg"] = SETS["b_chai_ruou"]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-do{0%{transform:rotate(0)}30%{transform:rotate(-6deg)}100%{transform:rotate(84deg)}}@keyframes mv-quayt", 1)
khoa = lambda x, y, s, mo: G(P("M-70,-60 L-70,-170 Q-70,-260 0,-260 Q70,-260 70,-170 L70,-60" if not mo else "M-70,-60 L-70,-170 Q-70,-260 0,-260 Q70,-260 70,-190", "none", INK, 46) + P("M-70,-60 L-70,-170 Q-70,-260 0,-260 Q70,-260 70,-170 L70,-60" if not mo else "M-70,-60 L-70,-170 Q-70,-260 0,-260 Q70,-260 70,-190", "none", "#c3cacb", 28) + R(-120, -80, 240, 200, "#c9a24a", INK, 12, 20) + E(0, 6, 24, 24, INK, "none", 0) + P("M0,10 L0,60", "none", INK, 18) + P("M-90,-50 L-90,80", "none", "#fff", 10, 'opacity=".4"'), f"translate({x},{y}) scale({s})")
xich = lambda y, x0=0, x1=1920: "".join(E(x, y + (6 if k % 2 else -6), 50, 24, "none", INK, 22) + E(x, y + (6 if k % 2 else -6), 50, 24, "none", "#9aa2a6", 11) for k, x in enumerate(range(x0, x1, 74)))
add("b_o_khoa", tuong_go(0, 0, 1920, 1080, "#5a4838", 9) + R(1160, 0, 90, 1080, "#6b4c33", INK, 10, 0) + G(xe_dap(0, 0, 2.6, XANH, False, pM), "translate(700,1240)") + xich(560, -20, 1200) + khoa(960, 640, 1.3, False) + glow("okl", 1500, 80, 800, .3))
add("b_khoa_dat", dat_(0, pM) + E(900, 700, 760, 230, pM["water"], INK, 7) + P("M300,300 Q900,420 1700,260", "none", pM["soil2"], 40, 'stroke-dasharray="26 18"') + G(xich(0, -400, 60), "translate(780,660) rotate(-24)") + G(khoa(0, 0, 1.35, True), "translate(1040,700) rotate(70)") + "".join(f'<g style="animation:mv-gon 1s ease-out {-k*.2}s infinite;transform-box:fill-box;transform-origin:50% 50%">{E(x, y, 90, 26, "none", pM["rip"], 5)}</g>' for k, (x, y) in enumerate(((560, 640), (760, 820), (1300, 640), (1240, 840), (480, 760)))))
add("b_vet_banh", dat_(0, pM, seed=5) + "".join(E(x, y, a, a * .4, pM["water"], INK, 5) for x, y, a in ((330, 820, 220), (1560, 420, 200), (420, 260, 150))) + P("M1180,1100 C1090,820 850,620 960,-20", "none", HV_D(pM["soil"], .5), 76) + P("M1180,1100 C1090,820 850,620 960,-20", "none", HV_D(pM["soil"], .76), 48, 'stroke-dasharray="16 20"') + "".join(f'<g style="animation:mv-gon 1s ease-out {-k*.17}s infinite;transform-box:fill-box;transform-origin:50% 50%">{E(x, y, 70, 26, "none", pM["rip"], 5)}</g>' for k, (x, y) in enumerate(((330, 820), (1560, 420), (420, 260), (260, 860), (1640, 440)))))
bua_ = R(-26, -60, 52, 560, "#9a6a42", INK, 10, 14) + P("M-150,-150 L120,-150 Q190,-140 210,-84 L120,-60 L-150,-60 Z", "#8f9699", INK, 11) + P("M-130,-130 L100,-130", "none", "#dfe5e7", 10)
nam_ = lambda c, ao: R(-76, -66, 176, 150, c, INK, 9, 56) + "".join(R(-96, -66 + k * 37, 116, 40, c, INK, 7, 19) for k in range(4)) + P("M90,-50 L520,60 L480,260 L70,90 Z", ao, INK, 10)
add("b_bua", nen("bu", "#4a3a2c", "#080504") + f'<g {lap("mv-ruc", .5, kieu="linear")}>{G(bua_, "translate(880,360) rotate(-12)")}{G(nam_(DA_H, "#8c5046"), "translate(960,700)")}</g>' + glow("bul", 900, 100, 800, .5))
add("b_bua_gio", trong_tiem("bg") + toi(.3) + f'<g {mot_lan("mv-gio", 1.4, .05, "1500px 1000px", False)}>{G(bua_, "translate(880,330) rotate(-24) scale(1.2)")}{G(nam_(DA_H, "#8c5046"), "translate(1040,720) scale(1.25)")}</g>')
SETS["b_bua_gio"]["svg"] = SETS["b_bua_gio"]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-gio{0%{transform:rotate(-46deg) translateY(300px)}100%{transform:rotate(0)}}@keyframes mv-quayt", 1)
add("b_den_tat", nen("dt", "#4a3a2c", "#070504") + tuong_go(0, 0, 1920, 1080, "#4a3828", 5) + f'<g {mot_lan("mv-tatden", 2.0, 0)}>{bong_den(960, -60, 420, "dtb", 900, .85).replace("scale(1)", "scale(1)")}</g>' + f'<g {mot_lan("mv-toidan", 2.0, 0)}><rect width="1920" height="1080" fill="#030406"/></g>')
SETS["b_den_tat"]["svg"] = SETS["b_den_tat"]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-tatden{0%,100%{opacity:1}}@keyframes mv-toidan{0%,20%{opacity:0}24%{opacity:.8}30%{opacity:.1}44%{opacity:.7}50%{opacity:.05}72%{opacity:.1}76%,100%{opacity:.97}}@keyframes mv-quayt", 1)
add("b_toi_den", f'<rect width="1920" height="1080" fill="#020305"/>' + f'<g opacity=".34" {lap("mv-pulse", 3)}>{chuong_xe("td", True, True, "#1a2a34")}</g>' + toi(.35))
add("b_ao_uot", nen("au", "#2a3a44", "#05080a") + P("M720,-60 L1200,-60 L1290,1100 L960,1010 L640,1100 Z", "#eceae0", INK, 12) + P("M960,300 L960,1010 M840,200 Q820,600 780,1040 M1080,200 Q1110,600 1150,1050", "none", "#b9c4c6", 8) + P("M700,-60 L560,560 L650,590 L770,120 Z M1220,-60 L1360,560 L1270,590 L1150,120 Z", "#e2e2da", INK, 11) + R(572, 566, 74, 110, "#c9d6d6", INK, 8, 34) + R(1274, 566, 74, 110, "#c9d6d6", INK, 8, 34) + bim(820, -60, 800, 330, 6, 86, BLACK) + bim(1100, -60, 1120, 330, 6, 86, BLACK) + "".join(f'<g style="animation:mv-giot 1.3s linear {-k*.23}s infinite;--roi:380px">{P(f"M{x},{y} q-14,28 0,40 q14,-12 0,-40 Z", "#bfe2ee", INK, 4)}</g>' for k, (x, y) in enumerate(((610, 680), (1312, 680), (800, 640), (960, 690), (1120, 650)))) + E(960, 1070, 700, 60, "#22343c", INK, 6) + glow("aul", 960, 200, 760, .35, "#cfe6ff"))
def ba_gac(mop=True): return P("M-420,-60 L-420,-330 L120,-330 L120,-60 Z", "#5a7f9a", INK, 11) + "".join(P(f"M{-420+k*90},-330 l0,270", "none", "#3f5f7a", 7) for k in range(1, 6)) + P("M120,-90 L330,-150 L360,-400" if not mop else "M120,-90 L300,-120 L310,-330 L372,-392", "none", INK, 34) + P("M120,-90 L330,-150 L360,-400" if not mop else "M120,-90 L300,-120 L310,-330 L372,-392", "none", "#a8322a", 20) + R(140, -250, 130, 60, "#2c2320", INK, 8, 14) + P("M250,-420 L430,-400", "none", INK, 22) + (P("M330,-330 L440,-300 L420,-180 L360,-210 L316,-170 Z", "#7f8f9a", INK, 9) + P("M350,-300 l40,40 l-30,20 M410,-280 l-20,60", "none", INK, 6) if mop else R(320, -330, 110, 110, "#7f8f9a", INK, 9, 8)) + E(400, -330, 40, 40, "#c9c4a8" if mop else "#ffe8a8", INK, 9) + (P("M376,-352 L424,-306 M396,-366 L400,-296 M370,-326 L430,-336", "none", INK, 5) if mop else "") + "".join(E(x, -60, 76, 76, "none", INK, 40) + E(x, -60, 76, 76, "none", "#33302f", 26) + E(x, -60, 26, 26, "#8f9699", INK, 6) for x in (-300, -20, 370))
bat_ = P("M-560,30 L-520,-380 Q-300,-520 -60,-430 Q200,-520 420,-440 Q560,-400 580,30 Q460,70 340,24 Q180,80 40,30 Q-120,80 -260,26 Q-420,76 -560,30 Z", "#4f6272", INK, 13) + P("M-380,-430 Q-330,-200 -390,30 M-120,-440 Q-90,-200 -130,40 M140,-460 Q150,-200 200,40 M400,-430 Q380,-200 430,40", "none", "#394957", 9)
nua = lambda x, y, s: G("".join(P("M0,-100 L24,-30 L0,0 L-24,-30 Z", "#c93a30" if k % 2 else "#c9983a", INK, 5, f'transform="rotate({k*72+20})"') for k in (0, 1, 4)) + P("M-60,90 A112,112 0 1 1 100,46", "none", INK, 7) + P("M20,30 l40,40 M-10,40 l-30,60", "none", "#a8703a", 6), f"translate({x},{y}) scale({s})")
add("b_ba_gac", tuong_go(0, 0, 1920, 800, "#4a3828", 6) + f'<rect y="800" width="1920" height="280" fill="#3f3833"/>' + P("M0,800 L1920,800", "none", INK, 8) + G(ba_gac() + nua(420, -230, .8), "translate(960,900) scale(1.3)") + f'<g {mot_lan("mv-tuotbat", 1.6, .5)}>{G(bat_, "translate(960,900) scale(1.3)")}</g>' + glow("bgl", 960, 120, 900, .5))
SETS["b_ba_gac"]["svg"] = SETS["b_ba_gac"]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-tuotbat{0%{transform:none}20%{transform:translate(-20px,10px) skewX(2deg)}100%{transform:translate(-700px,640px) scale(.9,.35) skewX(20deg)}}@keyframes mv-quayt", 1)
add("b_ba_gac_mop", tuong_go(0, 0, 1920, 1080, "#3f3022", 6) + G(ba_gac() + nua(420, -230, .8), "translate(120,1330) scale(2.5)") + glow("bml", 1200, 200, 900, .5))
add("b_nua_den", nen("nd", "#3a4a54", "#07090b") + G(P("M330,-330 L440,-300 L420,-180 L360,-210 L316,-170 Z", "#7f8f9a", INK, 4) + P("M350,-300 l40,40 l-30,20 M410,-280 l-20,60 M330,-250 l70,30", "none", INK, 3), "translate(-2000,1900) scale(7.4)") + G(nua(0, 0, 3.6), "translate(960,560) rotate(8)") + "".join(P(f"M{x},{y} l14,60 l-10,40", "none", "#c93a30", 6) for x, y in ((820, 860), (1100, 840))) + glow("ndl", 960, 300, 760, .5))
def tay_ngoc(uid, bam):
    o = troi(uid, "mua") + rang_xa(420, pM, 80) + f'<rect y="420" width="1920" height="660" fill="{pM["grass2"]}"/>' + co_bui(-20, 1940, 700, pM, 5, 260) + G(xe_dap(0, 0, 2.4, TRANG_, False, pM), f"translate(560,1050) rotate(-14)" if not bam else "translate(520,1240) rotate(-14) scale(1.35)")
    t = R(-60, -40, 130, 86, "#d8c4ac", INK, 8, 34) + "".join(R(-120 + (k % 2) * 8, -44 + k * 23, 90, 24, "#d8c4ac", INK, 6, 12) for k in range(4)) + P("M60,-34 L480,110 L440,230 L40,46 Z", "#eceae0", INK, 9)
    x, y = (1330, 330) if not bam else (1330, 190); o += f'<g {lap("mv-vuon" if not bam else "mv-ruc", 2.6 if not bam else .3)}>{G(t, f"translate({x},{y}) scale({1.15 if not bam else 1.5})")}</g>'
    if bam: o += "".join(f'<g style="animation:mv-gon 1.5s ease-out {-k*.5}s infinite;transform-box:fill-box;transform-origin:50% 50%">{E(1130, 240, 560, 380, "none", "#ffe9b0", 7)}</g>' for k in range(3))
    return o + co_bui(-20, 1940, 1086, pM, 9, 330) + mua(120, 4) + toi(.2)
add("b_tay_ngoc", tay_ngoc("tgn", False)); add("b_tay_bam", tay_ngoc("tbm", True)); SETS["b_tay_ngoc"]["svg"] = SETS["b_tay_ngoc"]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-vuon{0%{transform:translate(170px,110px)}70%,100%{transform:translate(0,0)}}@keyframes mv-quayt", 1)
choi = P("M-40,-260 L40,-260 L60,120 L-60,120 Z", "#c9b48c", INK, 9) + R(-24, -560, 48, 310, "#9a6a42", INK, 9, 14)
def son_xe(uid, c1, c2, nn):
    return nen(uid, nn, "#0a0c0c") + ong(c1) + f'<clipPath id="s{uid}"><rect x="-100" y="0" width="1100" height="1080" {mot_lan("mv-quetson", 2.4, .1, "0% 50%")}/></clipPath><g clip-path="url(#s{uid})">{ong(c2)}</g>' + f'<g {lap("mv-day", .7)}>{G(P("M-60,-130 L60,-130 L50,10 L-50,10 Z", c2, INK, 8) + R(-70, -190, 140, 66, "#8f9699", INK, 8, 6) + R(-22, -430, 44, 250, "#9a6a42", INK, 8, 14) + G(tay(0, 0, 0, 1.4, DA_H if c2 == XANH else DA_T, "#8c5046" if c2 == XANH else AO_T, True), "translate(10,-300) rotate(150)"), "translate(1020,470) rotate(24)")}</g>' + glow(uid + "l", 500, 100, 800, .4)
for k, a in (("b_son_xe", ("sx", TRANG_, XANH, "#3a3a34")), ("b_son_trang", ("st", XANH, TRANG_, "#a8875a"))):
    add(k, son_xe(*a)); SETS[k]["svg"] = SETS[k]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-quetson{from{transform:scaleX(.2)}to{transform:scaleX(1)}}@keyframes mv-day{0%,100%{transform:translate(60px,8px)}50%{transform:translate(-260px,-30px)}}@keyframes mv-quayt", 1)
add("b_chen_be", dat_(0, pM, seed=8) + E(960, 700, 560, 190, pM["water"], INK, 7) + E(960, 690, 300, 100, "#e8d9a8", INK, 5, 'opacity=".9"') + "".join(G(P(d, "#f4f1ea", INK, 8) + P(e, "none", "#3f6f9a", 9), f'translate({x},{y}) rotate({r})', f'{mot_lan("mv-vang", .5, .35 + k*.02)}') for k, (d, e, x, y, r) in enumerate((("M-90,40 Q-110,-60 -10,-90 L30,0 Z", "M-88,0 Q-80,-50 -20,-74", 760, 640, 0), ("M-80,-20 L60,-80 Q110,0 30,60 Z", "M56,-60 Q90,0 30,44", 1130, 620, 10), ("M-60,50 L-20,-60 L80,-10 Z", "M-20,-44 L70,-4", 930, 820, 30), ("M-50,0 L30,-50 L50,40 Z", "M26,-36 L42,30", 1270, 780, -20), ("M-40,-30 L50,-10 L0,50 Z", "M-30,-22 L40,-6", 640, 800, 50)))) + P("M1330,560 l260,-70 l16,22 l-250,86 Z", "#c9cfd2", INK, 7) + "".join(E(x, y, 15, 12, "#d8b04a", INK, 3) for x, y in ((880, 660), (980, 720), (1040, 660), (900, 740), (1100, 730))) + "".join(f'<g style="animation:mv-gon 1s ease-out {-k*.2}s infinite;transform-box:fill-box;transform-origin:50% 50%">{E(x, y, 80, 26, "none", pM["rip"], 5)}</g>' for k, (x, y) in enumerate(((560, 720), (1380, 700), (960, 860), (700, 600)))))
SETS["b_chen_be"]["svg"] = SETS["b_chen_be"]["svg"].replace("@keyframes mv-quayt", "@keyframes mv-vang{0%{transform:translateY(-60px) scale(.3);opacity:0}100%{transform:none;opacity:1}}@keyframes mv-quayt", 1)
add("b_tai", nen("ta", "#5a6a74", "#0c1218") + P("M-60,-60 L1100,-60 Q1240,300 1200,640 Q1150,960 900,1140 L-60,1140 Z", am(DA_T, pM), INK, 12) + P("M-60,-60 L980,-60 Q1000,120 860,250 Q760,150 640,240 Q560,420 420,440 L-60,420 Z", BLACK, INK, 11) + P("M640,360 Q760,220 900,330 Q1000,440 920,640 Q860,820 740,800 Q650,780 670,680 Q600,560 640,360 Z", am("#d6a67a", pM), INK, 12) + P("M720,400 Q800,340 850,430 Q880,540 800,640 M740,520 Q800,520 790,600 Q760,680 740,690", "none", HV_D(am(DA_T, pM), .6), 13) + "".join(f'<g style="animation:mv-gon 1.4s ease-out {-k*.47}s infinite;transform-box:fill-box;transform-origin:50% 50%">{E(1330, 560, 420, 420, "none", "#ffe9b0", 8)}</g>' for k in range(3)) + mua(110, 7))

# ------------------------------------------------------------------ nhân vật
def c(g, age, hair, hc, top, tc, bc, skin, *ex): return {"gender": g, "age": age, "hair": hair, "hair_color": hc, "top": top, "top_color": tc, "bottom_color": bc, "skin": skin, "extras": list(ex)}
CAST = {"tam": c("male", "adult", "short", BLACK, "shirt", AO_T, "#3b4150", DA_T, "khan_ran"), "ngan": c("female", "child", "bob", BLACK, "shirt", "#f4f1e6", "#2f4a7a", DA_N, "blush"),
        "hai": c("male", "middle", "spiky", "#2a211b", "tshirt", "#8c5046", "#33363c", DA_H, "mustache", "scar"), "tu": c("female", "middle", "bun", "#8d877d", "ao_ba_ba", "#7d5a9c", "#2f2a30", "#d3a884", "wrinkles"),
        "bay": c("female", "adult", "non", BLACK, "ao_ba_ba", "#c98a5a", "#2f2a30", "#d2a47c"), "ngoc": c("female", "child", "braid", BLACK, "ao_dai", "#f7f5ee", "#efece2", "#dbe4e2", "ghost"),
        "xom_nam": c("male", "elderly", "bald", "#d9d6cf", "ao_ba_ba", "#6f6a58", "#2d2b28", DA_H, "beard"), "xom_nu": c("female", "middle", "long", "#2a1f1a", "ao_ba_ba", "#6f8fa8", "#2f2a30", "#dbb28c"), "nguoi_la": c("male", "adult", "short", BLACK, "shirt", "#333333", "#222222", "#444444")}
CAST["tam_gia"] = dict(CAST["tam"], age="middle", hair_color="#a39d92", top_color="#6b7a5a", extras=["mustache", "glasses", "wrinkles"]); CAST["tam_mua"] = dict(CAST["tam"], top_color="#4f6a5a", extras=["khan_ran"])
CAST["ngoc_sang"] = dict(CAST["ngoc"], skin=DA_Q, extras=["blush"]); CAST["ngan_no"] = dict(CAST["ngan"], hair="braid")
ROLE = {"ngan": ("ngan",), "tu": ("tu",), "hai": ("hai",), "bay": ("bay",), "narrator": ()}
# âm nền theo tên bối cảnh (biểu thức khớp cả tên); số = dB so với giọng
AM_NEN = {r"(pho_ngay|pho_chieu|xe_.*_pho|truong)": [("khong_khi_pho", -26)], r"cho|b_xe_goc|b_co_le|b_chuong_im": [("cho_dong", -25)], r".*_mua(_tam)?|b_mai_mua|b_tay_.*|b_den_xe|b_loa_den|b_pov_mua|b_pov_ba_gac|b_khoa_dat|b_vet_banh|b_chen_be|b_tai|b_mat_mua": [("mua_mai_ton", -21)],
          r"trong_tiem|b_bua.*|b_ba_gac.*|b_nua_den|b_ao_uot|b_den_tat|b_toi_den": [("mua_mai_ton", -26)], r".*_dem|.*_toi|b_trang|duong_xe_bo|b_nhang_cot": [("de_keu_dem", -26)], r"(hem|cong_tu|nha_ngoai|xe_tam_hem|xe_dat).*": [("la_xao_xac", -28)]}
AM_NEN = {k: v for k, v in AM_NEN.items()}

if __name__ == "__main__":
    print(len(SETS), "boi canh", round(sum(len(v["svg"]) for v in SETS.values()) / 1e6, 1), "MB")
