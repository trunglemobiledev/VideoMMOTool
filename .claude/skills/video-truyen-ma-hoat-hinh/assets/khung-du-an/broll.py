# -*- coding: utf-8 -*-
"""Thư viện B-ROLL: cận cảnh chèn, cái nào cũng có cử động. Mỗi hàm trả thân SVG 1920x1080.
Dùng: add("b_dong_ho", dong_ho("dh", 5, 15)). uid phải khác nhau giữa các bối cảnh."""
from __future__ import annotations
from do_vat import *  # noqa: F401,F403
from ve import INK, TIME, HV_D, KF2

SANG = "#ffcf70"


def dong_ho(uid, gio=5, phut=15, c="#7a4a2c", tuong="#4f6a64", nguoc=False):
    """Đồng hồ quả lắc treo tường: quả lắc đưa, kim giây nhảy."""
    a, b = (gio % 12 + phut / 60) * 30, phut * 6
    o = nen(uid, tuong, "#0c1214") + loang(420, 300, 300, 200, "#000", .2, 3) + loang(1500, 800, 300, 200, "#000", .2, 5)
    o += P("M620,60 L960,-60 L1300,60 L1300,1010 L960,1090 L620,1010 Z", c, INK, 12) + R(690, 610, 540, 380, "#1c1410", INK, 9, 12)
    o += G(f'<g {lap("mv-lac", 2, "0 0", hop=False)}>{P("M0,0 L0,280", "none", "#c9a24a", 12)}{E(0, 300, 66, 66, "#e2b94e", INK, 8)}{E(-16, 284, 20, 16, "#fff2c4", "none", 0, "opacity=" + chr(34) + ".6" + chr(34))}</g>', "translate(960,600)")
    o += E(960, 350, 262, 262, "#c9a24a", INK, 11) + E(960, 350, 228, 228, "#f6eedb", INK, 6)
    o += "".join(P(f"M{960+math.sin(math.radians(k*30))*196:.0f},{350-math.cos(math.radians(k*30))*196:.0f} L{960+math.sin(math.radians(k*30))*216:.0f},{350-math.cos(math.radians(k*30))*216:.0f}", "none", INK, 13 if k % 3 == 0 else 6) for k in range(12))
    o += "".join(chu(960 + math.sin(math.radians(k * 90)) * 158, 370 - math.cos(math.radians(k * 90)) * 158, t, 56, INK, "middle", kieu=DAM) for k, t in enumerate(("12", "3", "6", "9")))
    o += G(P("M0,30 L0,-110", "none", INK, 18), f"translate(960,350) rotate({a:.0f})") + G(P("M0,36 L0,-172", "none", INK, 11), f"translate(960,350) rotate({b})")
    o += G(f'<g {lap("mv-quayn" if nguoc else "mv-quayt", 8 if nguoc else 60, "0 0", "steps(60,end)", False)}>{P("M0,50 L0,-190", "none", "#b3261e", 5)}</g>', "translate(960,350)") + E(960, 350, 15, 15, "#b3261e", INK, 5)
    return o + glow(uid + "l", 300, 120, 900, .35)


def mat_can(uid, skin="#d9ab82", iris="#4a2c1a", trong="", c2="#120a08", mo=1.0, mau_mi="#1f1712"):
    """Cận một con mắt: chớp, đồng tử co, có hình phản chiếu (trong = SVG quanh gốc 0,0 bán kính ~150)."""
    o = nen(uid, skin, HV_D(skin, .42)) + P("M160,470 Q560,60 1180,150 Q1560,210 1780,480", "none", HV_D(skin, .6), 16) + P("M330,800 Q880,1010 1560,760", "none", HV_D(skin, .66), 13)
    o += f'<g style="animation:mv-mat 5s linear infinite;transform-box:fill-box;transform-origin:50% 50%"><clipPath id="m{uid}"><path d="M260,560 Q640,{560-330*mo:.0f} 1020,{560-340*mo:.0f} Q1420,{560-320*mo:.0f} 1690,590 Q1360,{560+300*mo:.0f} 960,{560+300*mo:.0f} Q560,{560+290*mo:.0f} 260,560 Z"/></clipPath><g clip-path="url(#m{uid})"><rect width="1920" height="1080" fill="#f4ede2"/>'
    o += "".join(P(f"M{x},{y} q{d},{e} {d*2},{e*.4:.0f}", "none", "#c96a5a", 4, 'opacity=".5"') for x, y, d, e in [(330, 560, 60, -26), (360, 620, 70, 20), (1600, 590, -60, 24), (1560, 520, -70, -10)])
    o += E(980, 560, 270, 270, iris, INK, 14) + "".join(P(f"M{980+math.cos(a)*120:.0f},{560+math.sin(a)*120:.0f} L{980+math.cos(a)*252:.0f},{560+math.sin(a)*252:.0f}", "none", "#ffffff", 5, 'opacity=".16"') for a in [k * math.pi / 14 for k in range(28)])
    o += f'<g {lap("mv-pulse", 3)}>{E(980, 560, 150, 150, "#0a0604", "none", 0)}</g>' + G(trong, "translate(980,560)") + E(1080, 450, 46, 38, "#fff", "none", 0, 'opacity=".9"') + E(890, 660, 22, 18, "#fff", "none", 0, 'opacity=".5"') + "</g>"
    o += P(f"M240,566 Q640,{560-330*mo:.0f} 1020,{560-340*mo:.0f} Q1420,{560-320*mo:.0f} 1710,596", "none", mau_mi, 34) + P(f"M260,570 Q560,{560+290*mo:.0f} 960,{560+300*mo:.0f} Q1360,{560+300*mo:.0f} 1690,596", "none", HV_D(skin, .5), 12)
    o += "".join(P(f"M{x},{y} q{d},-50 {d*1.7:.0f},-96", "none", mau_mi, 14) for x, y, d in [(1330, 296, 26), (1450, 344, 38), (1560, 412, 48), (1210, 254, 14), (640, 316, -20), (520, 372, -34)] if mo > .7) + "</g>"
    return o + toi(.0) + glow(uid + "l", 1500, 100, 800, .25)


def buoc_chan(uid, t="dem", dat="soil", quan="#3b4150", skin="#c9996c", dep_="#3f6fa0", nuoc_=False):
    """Hai bàn chân bước ngang khung, đất trôi ngược (máy đi theo)."""
    p = TIME[t]; o = troi(uid, t) + rang_xa(560, p, 120)
    r = random.Random(6); mat = "".join(P(f"M{r.uniform(-60,2200):.0f},{y:.0f} q40,-10 {r.uniform(70,150):.0f},0", "none", p["soil2"], 7) + (E(r.uniform(0, 2200), y + 12, 13, 7, p["soil2"], INK, 3)) for y in [r.uniform(730, 1060) for _ in range(34)]) + co_bui(-20, 2240, 716, p, 4, 90)
    o += f'<rect y="700" width="1920" height="380" fill="{p[dat]}"/>' + P("M0,700 L1920,700", "none", INK, 7) + f'<g {lap("mv-datlui", 1.2, kieu="linear")}>{mat}</g>'
    def ban(c, d, op=1): return f'<g style="animation:mv-chan1 1.2s linear {d}s infinite;transform-box:fill-box;transform-origin:50% 100%">' + P(f"M-120,-900 L90,-900 L70,-170 L-92,-170 Z", c, INK, 9) + P("M-66,-170 L46,-170 L56,-66 L-74,-66 Z", am(skin, p), INK, 8) + P("M-88,-84 Q-110,-10 -80,0 L170,0 Q196,-24 130,-52 Q70,-70 52,-96 Z", am(skin, p), INK, 8) + P("M-104,6 L196,6 L196,32 L-104,32 Z", am(dep_, p), INK, 7) + P("M20,-70 Q80,-90 140,4", "none", am(dep_, p), 18) + "</g>"
    o += G(ban(HV_D(am(quan, p)), -.6), "translate(1000,900)") + G(ban(am(quan, p), 0), "translate(900,950)")
    if nuoc_: o += mua(80, 9) + "".join(f'<g {lap("mv-gon", 1.2)}>{E(x, y, 130, 26, "none", p["rip"], 6)}</g>' for x, y in ((760, 960), (1120, 920)))
    return o


def duong_troi(uid, t="dem", den_=True, ghi=True, mau="#4fa89a", mua_=False, re=False, hem=False):
    """POV người chạy xe: đường trôi về phía mình, hai bên cột/cây lao tới, tay lái phía dưới. re=True: tay lái tự bẻ."""
    p = TIME[t]; o = troi(uid, t) + rang_xa(470, p, 90) + f'<rect y="460" width="1920" height="620" fill="{p["grass"]}"/>' + P("M900,460 L1020,460 L1900,1080 L20,1080 Z", am("#8d8172", p), INK, 7)
    if hem: o += P("M0,0 L900,430 L900,470 L0,1080 Z", am("#9a8b74", p), INK, 8) + P("M1920,0 L1020,430 L1020,470 L1920,1080 Z", am("#8a7a66", p), INK, 8) + "".join(P(f"M{0},{y} L900,{440+y*.02:.0f} M1920,{y} L1020,{440+y*.02:.0f}", "none", am("#6b5d4c", p), 5) for y in range(120, 1000, 130))
    o += "".join(f'<g style="animation:mv-toi 1.6s cubic-bezier(.6,0,1,.6) {-k*.4}s infinite;transform-origin:960px 470px">{P("M940,480 L980,480 L990,520 L930,520 Z", am("#d8cfb8", p), "none", 0)}</g>' for k in range(4)) if not hem else ""
    if not hem:
        o += "".join(f'<g style="animation:mv-toi 2.4s cubic-bezier(.6,0,1,.6) {-k*.6}s infinite;transform-origin:960px 440px">{P(f"M{x},440 L{x},360 M{x-14},372 L{x+14},372", "none", am("#4a3b30", p), 7)}</g>' for k, x in enumerate((820, 1100, 830, 1090)))
    if den_ and p["lamp"] > .3: o += P("M960,1000 L400,470 L1520,470 Z", "#ffe8a8", "none", 0, 'opacity=".16"') + glow(uid + "g", 960, 560, 420, .45, "#ffe8a8")
    if mua_: o += mua(90, 6)
    if ghi:
        g = P("M-620,40 Q-560,-90 -330,-96 L-120,-60 L120,-60 L330,-96 Q560,-90 620,40", "none", INK, 62) + P("M-620,40 Q-560,-90 -330,-96 L-120,-60 L120,-60 L330,-96 Q560,-90 620,40", "none", am("#c3cacb", p), 42) + R(-690, 0, 170, 92, am("#2c2320", p), INK, 9, 34) + R(520, 0, 170, 92, am("#2c2320", p), INK, 9, 34)
        g += R(-60, -100, 120, 300, am(mau, p), INK, 10, 20) + E(-250, -128, 74, 58, am("#d8dcdc", p), INK, 9) + E(-268, -146, 22, 14, "#fff", "none", 0) + P("M-196,-106 l44,20", "none", INK, 15)
        g += "".join(G(R(-60, -46, 150, 96, am("#dcae86", p), INK, 8, 40) + "".join(R(-50 + k * 36, -62, 34, 66, am("#dcae86", p), INK, 6, 16) for k in range(4)), f"translate({x},30)") for x in (-600, 590)) if re != "khong_tay" else ""
        o += G(f'<g {mot_lan("mv-re", 2.2, .5, "0 60px", False) if re else lap("mv-lacnhe", 2.2, "0 60px", hop=False)}>{g}</g>', "translate(960,960)")
    return o


def chuong_xe(uid, no_=True, reo=True, c1="#4a5f66", ri=True, mua_=False):
    """Cận cái chuông xe đạp, rung và toả vòng âm."""
    b = P("M-900,190 Q-300,130 0,150 Q400,176 900,110", "none", INK, 108) + P("M-900,190 Q-300,130 0,150 Q400,176 900,110", "none", "#aeb6b8", 84) + P("M-900,170 Q-300,110 0,130 Q400,156 900,90", "none", "#e4e9ea", 14)
    c = P("M-250,90 Q-250,-190 0,-200 Q250,-190 250,90 Z", "#c5cccd", INK, 13) + E(0, 90, 250, 54, "#8f999c", INK, 12) + P("M-180,40 Q-176,-120 -40,-150", "none", "#fff", 22, 'opacity=".75"') + E(0, -202, 30, 20, "#8f999c", INK, 9)
    if ri: c += loang(110, -10, 110, 80, "#a8552a", .8, 4) + loang(-120, 50, 80, 50, "#a8552a", .6, 7)
    c += P("M236,70 Q360,40 420,-60 Q450,-90 480,-60 Q470,40 250,130 Z", "#8f999c", INK, 11)
    o = nen(uid, c1, "#0b1012") + G(b, "translate(960,650)") + G(f'<g {lap("mv-ruc", .14, kieu="linear")}>{c}</g>' if reo else c, "translate(960,560)")
    if reo: o += "".join(f'<g style="animation:mv-gon 1.5s ease-out {-k*.5}s infinite;transform-box:fill-box;transform-origin:50% 50%">{E(960, 520, 640, 480, "none", "#ffe9b0", 7)}</g>' for k in range(3))
    if no_: o += G(no(0, 0, 3.0), "translate(610,700) rotate(8)")
    if mua_: o += mua(90, 5)
    return o + glow(uid + "l", 1500, 100, 800, .4)


def banh_quay(uid, t="dem", c="#4fa89a", nhanh=.9, lui=False, bun=False):
    """Cận bánh xe quay, nan loáng, đất trôi."""
    p = TIME[t]; o = troi(uid, t) + rang_xa(560, p, 120) + f'<rect y="900" width="1920" height="180" fill="{p["soil"]}"/>' + P("M0,900 L1920,900", "none", INK, 7)
    r = random.Random(3); o += f'<g {lap("mv-datlui", .8, kieu="linear")}>' + "".join(P(f"M{r.uniform(-40,2200):.0f},{r.uniform(925,1060):.0f} q30,-8 {r.uniform(60,140):.0f},0", "none", p["soil2"], 7) for _ in range(28)) + "</g>"
    K = am("#c3cacb", p); nan = "".join(P(f"M0,0 L{372*math.cos(a):.0f},{372*math.sin(a):.0f}", "none", K, 6) for a in [k * math.pi / 12 for k in range(24)]) + P("M-60,-340 L60,-340", "none", am("#e0632f", p), 30) + P("M350,-20 q30,20 10,50", "none", "#fff", 8)
    b = f'<g {lap("mv-quayn" if lui else "mv-quayt", nhanh, "0 0", "linear", False)}>{nan}</g>' + E(0, 0, 410, 410, "none", INK, 78) + E(0, 0, 410, 410, "none", am("#33302f", p), 58) + E(0, 0, 366, 366, "none", K, 16) + E(0, 0, 50, 50, K, INK, 12)
    o += G(b, "translate(900,480)") + P("M900,480 L1290,-60", "none", INK, 66) + P("M900,480 L1290,-60", "none", am(c, p), 44) + P("M430,330 Q560,-20 900,-20 Q1240,-10 1370,300", "none", INK, 58) + P("M430,330 Q560,-20 900,-20 Q1240,-10 1370,300", "none", am(c, p), 38)
    if bun: o += mua(80, 7) + "".join(f'<g style="animation:mv-giot 0.7s linear {-k*.13}s infinite;--roi:-190px">{E(600-k*50, 860, 12, 9, p["rip"], "none", 0)}</g>' for k in range(6))
    return o


def giot_nuoc(uid, c1="#2e4a52", c2="#070d10", cua="mai", giot=3):
    """Giọt nước rơi xuống vũng, gợn vòng."""
    o = nen(uid, c1, c2) + E(960, 900, 820, 150, "#1b323b", INK, 9) + E(960, 890, 700, 110, "#27464f", "none", 0)
    o += "".join(f'<g style="animation:mv-giot 1.6s linear {-k*.55}s infinite;--roi:760px">{P(f"M{x},90 q-20,38 0,52 q20,-14 0,-52 Z", "#bfe2ee", INK, 4)}</g><g style="animation:mv-gon 1.6s ease-out {-k*.55}s infinite;transform-box:fill-box;transform-origin:50% 50%">{E(x, 890, 230, 46, "none", "#cfeaf2", 7)}</g>' for k, x in enumerate((960, 640, 1290)[:giot]))
    return o + (P("M0,0 L1920,0 L1920,60 " + " ".join(f"Q{1920-k*120-60},{110} {1920-k*120-120},60" for k in range(16)) + " Z", "#4b4038", INK, 9) if cua == "mai" else "")


def mai_mua(uid, t="mua", mau="#7d5f48"):
    """Mái tôn nhìn từ hiên: nước chảy thành dây, sân nổi bong bóng."""
    p = TIME[t]; o = troi(uid, t) + rang_xa(620, p, 90) + dua(1500, 800, 460, p, 30, 1) + dua(420, 800, 400, p, -26, .9) + f'<rect y="780" width="1920" height="300" fill="{p["soil"]}"/>' + E(960, 930, 900, 110, p["water"], INK, 6)
    o += P("M0,0 L1920,0 L1920,250 L0,250 Z", am(mau, p), INK, 9) + "".join(P(f"M{k*80+20},0 L{k*80},250", "none", am(HV_D(mau, .7), p), 13) for k in range(25)) + "".join(E(k * 80 + 40, 250, 40, 22, am(mau, p), INK, 6) for k in range(25))
    o += "".join(f'<g style="animation:mv-fall .5s linear {-(k%5)*.1}s infinite">{P(f"M{k*80+40},262 L{k*80+38},900", "none", p["rip"], 9, "stroke-dasharray=" + chr(34) + "70 26" + chr(34) + " opacity=" + chr(34) + ".75" + chr(34))}</g>' for k in range(24))
    return o + "".join(f'<g style="animation:mv-gon 1s ease-out {-(k%7)*.14}s infinite;transform-box:fill-box;transform-origin:50% 50%">{E(k*80+38, 910 + (k % 3) * 26, 60, 15, "none", "#dcebf2", 5)}</g>' for k in range(24)) + mua(60, 4)


def trang_may(uid, do_=False, doi=True):
    """Trăng lớn, mây trôi ngang; doi=True: có dơi."""
    c = "#e8a07a" if do_ else "#f3ecc8"; o = troi(uid, "khuya").replace('cx="420" cy="170"', 'cx="-900" cy="170"') + glow(uid + "g", 960, 480, 800, .5, c, False) + E(960, 480, 300, 300, c, INK, 8) + "".join(E(x, y, r, r * .8, HV_D(c, .86), "none", 0) for x, y, r in [(860, 400, 60), (1060, 540, 84), (930, 640, 44), (1100, 350, 34)])
    o += "".join(f'<g {lap("mv-may", d, kieu="linear", alt=True)}>{E(x, y, w, h, "#1a2745", "none", 0, "opacity=" + chr(34) + ".88" + chr(34))}{E(x + w*.5, y - h*.5, w*.6, h*.8, "#1a2745", "none", 0, "opacity=" + chr(34) + ".88" + chr(34))}</g>' for x, y, w, h, d in [(560, 610, 440, 60, 18), (1300, 420, 400, 50, 24), (900, 760, 520, 66, 30)])
    if doi: o += "".join(f'<g {lap("mv-buom", 4 + k)}><g transform="translate({x},{y}) scale({s})"><g {lap("mv-canh", .3)}>{P("M0,0 Q-30,-40 -80,-26 Q-66,-6 -60,14 Q-40,-2 -26,18 Q-12,6 0,20 Q12,6 26,18 Q40,-2 60,14 Q66,-6 80,-26 Q30,-40 0,0 Z", "#0a0d18", INK, 2)}</g></g></g>' for k, (x, y, s) in enumerate([(700, 300, 1.0), (1280, 240, .8), (1180, 660, .7)]))
    return o + rang_xa(1010, dict(TIME["khuya"], far="#0a1222"), 130)


def then_cua(uid, mo=True, c="#6b4c33", tay_=None):
    """Then gài cửa trượt mở, khe sáng hé ra. tay_: màu da bàn tay kéo then."""
    o = tuong_go(0, 0, 1920, 1080, c, 4) + (f'<g {mot_lan("mv-hien", 1.4, 1.0)}>' if mo else "<g>") + P("M952,0 L968,0 L968,1080 L952,1080 Z", SANG if mo else "#0d0806", "none", 0) + "</g>" + P("M944,0 L944,1080 M976,0 L976,1080", "none", INK, 9)
    t = R(640, 500, 640, 96, "#a07448", INK, 11, 14) + P("M670,532 L1240,528 M680,566 L1200,570", "none", "#7a5634", 5) + E(700, 548, 26, 26, "#3a3432", INK, 8)
    if tay_: t += G(tay(0, 0, 0, 1.25, tay_, "#4f7a6a", True), "translate(700,690) rotate(6)")
    o += R(560, 470, 150, 160, "#4a3426", INK, 10, 10) + (f'<g {mot_lan("mv-then", 1.2, .5)}>{t}</g>' if mo else t) + R(1010, 470, 170, 160, "#4a3426", INK, 10, 10, 'fill-opacity=".96"')
    return o + (glow(uid, 960, 540, 520, .3) if mo else "") + toi(.12)


def cua_he(uid, sau="", c="#5a4130", tuong="#5f7a72"):
    """Cánh cửa từ từ mở, đen ngòm phía sau (sau = SVG nhìn thấy bên trong khung 700..1220 x 140..1000)."""
    o = tuong_voi(tuong, 1000, 6) + f'<rect y="1000" width="1920" height="80" fill="#3a2f28"/>' + R(690, 130, 540, 880, "#07080c", INK, 14, 4) + sau
    o += f'<g style="animation:mv-mocua 3.4s ease-in-out {T0+.4:.1f}s both;transform-origin:700px 500px">' + R(700, 140, 520, 860, c, INK, 11, 3) + "".join(R(748, y, 424, 220, HV_D(c, .84), INK, 7, 6) for y in (190, 450, 710)) + E(1176, 580, 20, 20, "#c9a24a", INK, 6) + "</g>"
    return o + toi(.18)


def anh_tho(uid, chan_dung, ten="", nen_="#3d4f58", nut=False):
    """Di ảnh trên bàn thờ: chan_dung = SVG quanh gốc (0,0) ~ 300px; nhang khói, đèn chong."""
    o = nen(uid, "#6a3a26", "#120805") + R(0, 860, 1920, 220, "#6b2f22", INK, 9, 0) + "".join(P(f"M{k*160},862 q80,60 160,0", "#a8322a", INK, 5) for k in range(12))
    o += R(650, 90, 620, 760, "#3a2217", INK, 13, 8) + R(694, 134, 532, 672, nen_, INK, 7, 4) + f'<clipPath id="c{uid}"><rect x="698" y="138" width="524" height="664"/></clipPath><g clip-path="url(#c{uid})">{G(chan_dung, "translate(960,470)")}</g>' + P("M700,140 L980,140 L700,520 Z", "#fff", "none", 0, 'opacity=".09"')
    if ten: w = max(340, len(ten) * 27 + 50); o += R(960 - w / 2, 822, w, 60, "#a8322a", INK, 7, 6) + chu(960, 866, ten, 40, "#ffe6a8", "middle", kieu=DAM)
    if nut: o += P("M1210,150 L1080,300 L1120,360 L980,520 L1030,590 L900,780 M1080,300 L960,290 M980,520 L860,480", "none", "#eef4f6", 6)
    o += R(330, 800, 180, 130, "#c9a24a", INK, 9, 14) + nhang(390, 806, 1.7) + nhang(425, 806, 1.8) + nhang(460, 806, 1.7) + den(1440, 900, uid + "a", 1.5, 420, .7) + chau(1700, 900, 1.3, TIME["ngay"], "#e8b93a")
    return o


def thu_viet(uid, dong, muc="#27406f", tay_=True, size=66, giay="#f3ecd8", tieu=""):
    """Trang vở viết tay: từng dòng hiện dần, bàn tay cầm bút rung."""
    o = nen(uid, "#8a6238", "#1c120a") + van_go(0, "#7a5434", "#5f3f26") + R(-520, -470, 1040, 1100, giay, INK, 10, 6).replace("<rect", '<rect transform="translate(940,480) rotate(-3)"')
    n = "".join(P(f"M-500,{y} L500,{y}", "none", "#a9c0d6", 4) for y in range(-370, 600, 96)) + P("M-400,-460 L-400,600", "none", "#d98a8a", 4) + (chu(0, -390, tieu, 54, "#a8322a", "middle") if tieu else "")
    n += "".join(f'<g {mot_lan("mv-hien", .9, .4 + k*1.0)}>{chu(-370, -286 + k*96, t, size, muc)}</g>' for k, t in enumerate(dong))
    o += G(n, "translate(940,480) rotate(-3)")
    if tay_: o += G(f'<g {lap("mv-lacnhe", .5)}>{R(-15, -300, 30, 260, "#2f4f8a", INK, 7, 8)}{P("M-12,-300 L0,-350 L12,-300 Z", "#e8d9b0", INK, 5)}</g>' + tay(40, 20, 0, 1.2, "#e2b78e", "#f1eee2", True), "translate(1420,880) rotate(-34)")
    return o + glow(uid + "l", 300, 60, 800, .4)


def den_can(uid, c1="#5a4632", tat=False, n=2):
    """Đèn dầu cận, bướm đêm lượn; tat=True: ngọn đèn tắt giữa chừng."""
    f = f'<g class="mv-sway-fast">{P("M0,-250 Q-70,-350 0,-500 Q70,-350 0,-250 Z", "#ffb13b", "none", 0)}{P("M0,-256 Q-34,-320 0,-400 Q34,-320 0,-256 Z", "#fff2c4", "none", 0)}</g>'
    o = nen(uid, c1, "#0a0605") + van_go(880, "#5a3f2b", "#402c1e")
    g = P("M-150,0 L-120,-70 L120,-70 L150,0 Z", "#8a6a2f", INK, 11) + E(0, -150, 140, 100, "#c79a3e", INK, 11) + E(-46, -180, 34, 22, "#fff", "none", 0, 'opacity=".35"') + R(-50, -262, 100, 40, "#8a6a2f", INK, 9, 8)
    g += (f'<g {mot_lan("mv-bien", .5, 1.6)}>{f}</g>' if tat else f) + P("M-86,-250 Q-150,-430 -62,-640 L62,-640 Q150,-430 86,-250 Z", "#fff2c4", INK, 9, 'fill-opacity=".16"')
    lg = glow(uid + "g", 960, 540, 900, .7); o += (f'<g {mot_lan("mv-bien", .5, 1.6)}>{lg}</g>' if tat else lg) + G(g, "translate(960,930)")
    o += "".join(f'<g {lap("mv-buom", 2.2 + k)}><g transform="translate({x},{y}) scale(2.4)"><g {lap("mv-canh", .14 + k*.03)}>{P("M0,0 Q-22,-20 -20,4 Q-12,14 0,4 Q12,14 20,4 Q22,-20 0,0 Z", "#8a7558", INK, 2)}</g></g></g>' for k, (x, y) in enumerate(((740, 420), (1180, 340), (1100, 640))[:n]))
    return o + (f'<g {mot_lan("mv-hien", .6, 1.7)}>{toi(.8)}</g>' if tat else "")


def thach_sung(uid, tuong="#7a8f80", bong=True):
    """Thằn lằn bám tường gần bóng đèn, đuôi quẫy, chờ con bướm."""
    g = f'<g {lap("mv-duoi", 1.6, "0% 50%")}>{P("M-120,0 Q-240,40 -330,-20", "none", INK, 40)}{P("M-120,0 Q-240,40 -330,-20", "none", "#c9b48c", 26)}</g>' + P("M-140,-40 Q0,-86 120,-40 Q190,-60 250,-10 Q256,16 200,40 Q140,56 110,44 Q0,80 -140,44 Z", "#d6c29a", INK, 9) + E(196, -22, 15, 15, "#1b1a20", INK, 5) + "".join(P(f"M{x},{y} q{a},{b} {a*2},{b*.8:.0f}", "none", INK, 26) + P(f"M{x},{y} q{a},{b} {a*2},{b*.8:.0f}", "none", "#d6c29a", 15) + "".join(E(x + a * 2 + d, y + b * .8 + e, 9, 9, "#d6c29a", INK, 4) for d, e in ((-14, 8), (0, 14), (14, 6))) for x, y, a, b in [(90, -40, 24, -70), (90, 44, 24, 70), (-90, -36, -26, -66), (-90, 40, -26, 66)])
    return tuong_voi(tuong, 1080, 9, vien=False) + G(g, "translate(760,640) rotate(-24) scale(1.35)") + bong_den(1330, -20, 330, uid, 760, .7) + toi(.12)


def radio(uid, c="#a8553a"):
    """Radio cassette: đèn dò sáng, băng quay, loa rung."""
    o = nen(uid, "#5a6a52", "#0c100c") + van_go(820, "#6b4c33", "#4d3524") + R(380, 270, 1160, 590, c, INK, 13, 30) + P("M480,270 L520,170 L1400,170 L1440,270", "none", INK, 30) + P("M480,270 L520,170 L1400,170 L1440,270", "none", HV_D(c), 14)
    for x in (580, 1340): o += f'<g {lap("mv-pulse", .5)}>{E(x, 590, 176, 176, "#2a2422", INK, 11)}{E(x, 590, 120, 120, "#3d3532", INK, 6)}{E(x, 590, 46, 46, "#5a5048", INK, 6)}</g>'
    o += R(760, 320, 400, 74, "#ffe9b0", INK, 8, 8) + "".join(P(f"M{790+k*34},332 L{790+k*34},{350 if k%2 else 360}", "none", INK, 4) for k in range(11)) + f'<g {lap("mv-lacnhe", 5)}>{P("M960,326 L960,388", "none", "#d6322c", 7)}</g>' + R(790, 470, 340, 250, "#2a2422", INK, 9, 12)
    o += "".join(G(E(0, 0, 58, 58, "#e8e2d2", INK, 7) + f'<g {lap("mv-quayt", 3, "0 0", "linear", False)}>' + "".join(G(R(-7, -44, 14, 24, INK, "none", 0, 2), f"rotate({a})") for a in range(0, 360, 60)) + "</g>", f"translate({x},590)") for x in (878, 1042)) + "".join(R(800 + k * 66, 760, 56, 40, "#d8cba6", INK, 6, 6) for k in range(5)) + glow(uid + "g", 960, 350, 420, .6)
    return o


def ho_dien_thoai(uid, c="#a8322a"):
    """Điện thoại bàn quay số reo rung."""
    b = P("M-330,220 L-250,-60 Q-220,-100 -150,-100 L150,-100 Q220,-100 250,-60 L330,220 Q330,260 280,260 L-280,260 Q-330,260 -330,220 Z", c, INK, 13) + E(0, 70, 150, 140, "#e8e2d2", INK, 9) + "".join(E(math.cos(a) * 104, 70 + math.sin(a) * 96, 22, 21, "#3a3234", INK, 5) for a in [k * math.pi / 5.4 - 2.2 for k in range(10)]) + E(0, 70, 46, 43, c, INK, 6)
    t = P("M-380,-130 Q-390,-250 -270,-250 Q-200,-250 -190,-190 L190,-190 Q200,-250 270,-250 Q390,-250 380,-130 Q376,-100 330,-100 L260,-100 Q220,-104 216,-140 L-216,-140 Q-220,-104 -260,-100 L-330,-100 Q-376,-100 -380,-130 Z", HV_D(c, .85), INK, 13)
    return nen(uid, "#4f5f66", "#0a0e10") + van_go(800, "#6b4c33", "#4d3524") + G(b + f'<g {lap("mv-ruc", .12, kieu="linear")}>{t}</g>', "translate(960,640) scale(1.25)") + "".join(f'<g style="animation:mv-gon 1.2s ease-out {-k*.6}s infinite;transform-box:fill-box;transform-origin:50% 50%">{E(960, 420, 720, 420, "none", "#ffe9b0", 6)}</g>' for k in range(2))


def guong(uid, trong="", nut=True):
    """Gương soi mờ hơi nước, vết nứt chạy dần; trong = SVG quanh gốc trong gương."""
    o = tuong_voi("#6a7f86", 1080, 5, vien=False) + E(960, 540, 470, 500, "#7a4a2c", INK, 14) + E(960, 540, 410, 440, "#a9c6cf", INK, 8) + f'<clipPath id="g{uid}"><ellipse cx="960" cy="540" rx="404" ry="434"/></clipPath><g clip-path="url(#g{uid})">{G(trong, "translate(960,560)")}{P("M560,380 L900,60 L1040,60 L560,560 Z", "#fff", "none", 0, "opacity=" + chr(34) + ".18" + chr(34))}</g>'
    if nut: o += "".join(P(d, "none", "#f4fbff", 7, f'stroke-dasharray="1400" style="animation:mv-keo {1.2+k*.4}s ease-out {T0+.8+k*.2:.1f}s both"') for k, d in enumerate(("M1130,300 L1010,430 L1060,520 L900,640 L930,760 L820,900", "M1010,430 L860,380 L760,420 L640,360", "M1060,520 L1200,560 L1290,680", "M900,640 L760,620 L680,720")))
    return o + toi(.2)


def bong_tuong(uid, hinh, tuong="#a89468", di=True):
    """Bóng người lướt trên tường, đèn chập chờn. hinh = SVG quanh gốc (chân), sẽ tô đen."""
    return tuong_voi(tuong, 1080, 8, "#7f7450") + (f'<g {mot_lan("mv-bongdi", 4.5, .2)}>' if di else "<g>") + G(f'<g style="filter:brightness(0) blur(7px)" opacity=".62">{hinh}</g>', "translate(960,1060)") + "</g>" + glow(uid, 200, 200, 900, .5) + f'<g class="mv-flicker">{toi(.12)}</g>'


def noi_soi(uid, chao="#efe6cc"):
    """Nồi sôi sùng sục trên bếp củi."""
    r = random.Random(4); o = nen(uid, "#6a3a22", "#0c0604") + lua(700, 960, .85) + lua(1220, 960, .85) + lua(960, 990, 1.0) + P("M470,520 Q480,880 700,900 L1220,900 Q1440,880 1450,520 Z", "#4d5357", INK, 13) + E(960, 520, 490, 110, "#2c3033", INK, 12) + E(960, 530, 440, 86, chao, INK, 6)
    o += "".join(f'<g style="animation:mv-pulse {r.uniform(.5,1):.2f}s ease-in-out {-k*.13:.2f}s infinite;transform-box:fill-box;transform-origin:50% 50%">{E(r.uniform(620,1300), r.uniform(490,570), r.uniform(16,38), r.uniform(10,20), "#fff8e6", HV_D(chao), 4)}</g>' for k in range(16)) + "".join(f'<g class="mv-rise">{P(f"M{x},420 q-50,-90 0,-180 q46,-90 0,-170", "none", "#e8edf2", 26, "opacity=" + chr(34) + ".3" + chr(34))}</g>' for x in (760, 940, 1130))
    return o + glow(uid + "g", 960, 900, 900, .5, "#ff9a4a")


def cat_giua(*ds):
    """Ghép nhiều khung cận xếp cạnh nhau (chia màn hình 2-3 ô), mỗi ô là (svg, dx): dx = điểm giữa cần lấy."""
    n = len(ds); w = 1920 / n; o = ""
    for k, (d, cx) in enumerate(ds): o += f'<svg x="{k*w:.0f}" y="0" width="{w:.0f}" height="1080" viewBox="{cx-w/2:.0f} 0 {w:.0f} 1080" preserveAspectRatio="xMidYMid slice">{d}</svg>'
    return o + "".join(P(f"M{k*w:.0f},0 L{k*w:.0f},1080", "none", "#0a0806", 22) for k in range(1, n))
