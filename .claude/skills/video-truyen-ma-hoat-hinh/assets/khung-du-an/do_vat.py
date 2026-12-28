# -*- coding: utf-8 -*-
"""Đồ vật trang trí dùng chung: thả vào bối cảnh cho cảnh hết trống. Mọi hàm trả chuỗi SVG, (x,y) = giữa đáy
trừ khi ghi khác; s = tỉ lệ; p = bảng màu TIME[...] (tự tối theo ngày/đêm)."""
from __future__ import annotations
from ve import *  # noqa: F401,F403
from ve import INK, TIME, HV_D


def am(c, p):
    """Màu c đổi theo giờ: đêm tối và ngả xanh."""
    l = p["lamp"]
    if l < .3: return c
    k = .72 if l < .8 else .5
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; t = (24, 34, 62); m = .12 if l < .8 else .26
    return "#" + "".join(f"{int(min(255, a*k*(1-m) + b*m)):02x}" for a, b in zip(v, t))


def cot_dien(x, base, h, p, s=1.0, den=False, uid="cd"):
    o = R(x - 11 * s, base - h, 22 * s, h, am("#8b8a86", p), INK, 5, 3) + R(x - 90 * s, base - h + 34, 180 * s, 14 * s, am("#6b4c33", p), INK, 4, 2)
    o += "".join(R(x + d * s - 7, base - h + 16, 14, 20, am("#d9dee0", p), INK, 3, 4) for d in (-78, -30, 30, 78))
    if den: o += P(f"M{x},{base-h+90} q70,-34 118,8", "none", INK, 9) + P(f"M{x+92},{base-h+96} l56,0 l-14,26 l-28,0 Z", am("#5f6d72", p), INK, 4) + glow(uid, int(x + 120), int(base - h + 130), int(260 * s), .7)
    return o


def day_dien(pts, cl="#15110f"):
    """pts: danh sách điểm (x,y) đầu cột; dây võng giữa các cột."""
    return "".join(P(f"M{a},{b+k} Q{(a+c)/2:.0f},{(b+d)/2+70+k*2:.0f} {c},{d+k}", "none", cl, 3) for (a, b), (c, d) in zip(pts, pts[1:]) for k in (0, 16))


def lu(x, y, s, p, nap=True):
    b = P("M-70,0 Q-122,-70 -92,-150 Q-74,-186 -56,-190 L56,-190 Q74,-186 92,-150 Q122,-70 70,0 Z", am("#9c5f3c", p), INK, 6) + P("M-100,-110 Q0,-88 100,-110 M-92,-60 Q0,-40 92,-60", "none", am("#6f4028", p), 5) + E(0, -190, 60, 14, am("#3a2a22", p), INK, 5)
    if nap: b += P("M-68,-194 Q0,-236 68,-194 Z", am("#b9b2a2", p), INK, 5) + E(0, -218, 12, 8, am("#8c8576", p), INK, 4)
    return G(b, f"translate({x},{y}) scale({s})")


def chau(x, y, s, p, hoa="#d6492f"):
    b = "".join(P(f"M0,-70 Q{d*.5},-150 {d},{-120-abs(d)*.3} Q{d*.4},-110 0,-70 Z", p["leaf"] if k % 2 else p["leaf2"], INK, 4) for k, d in enumerate((-90, -56, -20, 24, 60, 92)))
    b += "".join(E(a, d, 13, 13, am(hoa, p), INK, 3) for a, d in [(-60, -150), (10, -178), (66, -144)]) + P("M-46,-74 L46,-74 L34,0 L-34,0 Z", am("#a8553a", p), INK, 5) + R(-52, -86, 104, 18, am("#c06a48", p), INK, 5, 4)
    return G(b, f"translate({x},{y}) scale({s})")


def dep(x, y, s, p, c="#3f6fa0", rot=0):
    b = "".join(G(P("M-16,40 Q-24,0 -18,-34 Q0,-54 18,-34 Q24,0 16,40 Q0,54 -16,40 Z", am(c, p), INK, 4) + P("M-14,-6 L0,-26 L14,-6", "none", am("#e8e2d2", p), 6), f"translate({d},0) rotate({r}) scale(1,.55)") for d, r in ((-24, -8), (24, 14)))
    return G(b, f"translate({x},{y}) rotate({rot}) scale({s})")


def ghe_dau(x, y, s, p, c="#c0392b"):
    return G(P("M-40,0 L-30,-84 M40,0 L30,-84 M-20,0 L-16,-84 M20,0 L16,-84", "none", INK, 13) + P("M-40,0 L-30,-84 M40,0 L30,-84 M-20,0 L-16,-84 M20,0 L16,-84", "none", am(c, p), 7) + R(-46, -96, 92, 18, am(c, p), INK, 5, 6), f"translate({x},{y}) scale({s})")


def ban_go(x, y, w, h, p, c="#8a5a3a", khan=None):
    o = R(x - w / 2 + 14, y - h, 22, h, am(HV_D(c), p), INK, 5, 2) + R(x + w / 2 - 36, y - h, 22, h, am(HV_D(c), p), INK, 5, 2) + P(f"M{x-w/2+30},{y-h*.35} L{x+w/2-30},{y-h*.35}", "none", am(HV_D(c), p), 10) + R(x - w / 2, y - h - 20, w, 26, am(c, p), INK, 6, 4)
    if khan: o += P(f"M{x-w*.3},{y-h-20} L{x+w*.3},{y-h-20} L{x+w*.26},{y-h+60} Q{x},{y-h+84} {x-w*.26},{y-h+60} Z", am(khan, p), INK, 5)
    return o


def ke_do(x, y, w, h, p, tang=3, seed=1, do="hop"):
    """Kệ đồ nhiều tầng: chai lọ, hộp, cuộn dây (do='hop') hoặc phụ tùng xe (do='xe')."""
    r = random.Random(seed); o = R(x - w / 2, y - h, w, h, am("#3f2f25", p), INK, 6, 3)
    for k in range(tang):
        yy = y - h + (k + 1) * h / tang; q = x - w / 2 + 16
        while q < x + w / 2 - 44:
            b = r.uniform(24, 52); c = r.uniform(.4, .78) * h / tang; col = am(r.choice(["#b5533c", "#c99a3f", "#5f8a8c", "#8f9a5a", "#d8cba6", "#6d6a86", "#a8735a"]), p)
            if do == "xe" and r.random() < .4: rr = h / tang * .36; o += E(q + rr, yy - rr - 6, rr, rr, "none", am("#262223", p), 13) + E(q + rr, yy - rr - 6, rr * .55, rr * .55, "none", am("#8f9699", p), 5); q += rr * 2 + 14; continue
            o += (R(q, yy - c, b, c - 5, col, INK, 4, 3) if r.random() < .55 else P(f"M{q},{yy-5} L{q},{yy-c*.6:.0f} Q{q},{yy-c*.72:.0f} {q+b*.32:.0f},{yy-c*.78:.0f} L{q+b*.32:.0f},{yy-c:.0f} L{q+b*.68:.0f},{yy-c:.0f} L{q+b*.68:.0f},{yy-c*.78:.0f} Q{q+b},{yy-c*.72:.0f} {q+b},{yy-c*.6:.0f} L{q+b},{yy-5} Z", col, INK, 4)); q += b + r.uniform(6, 18)
        o += R(x - w / 2, yy - 8, w, 12, am("#7b5638", p), INK, 4, 1)
    return o


def lop_xe(x, y, r, p, treo=False):
    return E(x, y, r, r, "none", INK, r * .3) + E(x, y, r, r, "none", am("#3a3638", p), r * .2) + "".join(P(f"M{x+math.cos(a)*r*.88:.0f},{y+math.sin(a)*r*.88:.0f} L{x+math.cos(a)*r*1.1:.0f},{y+math.sin(a)*r*1.1:.0f}", "none", am("#5a5558", p), 3) for a in [k * math.pi / 9 for k in range(18)]) + (P(f"M{x},{y-r*1.1} l0,-34", "none", INK, 5) if treo else "")


def bong_den(x, y, day, uid, r=320, op=.75, lac=True, mau="#ffd98a", moth=True):
    """Bóng đèn tròn treo dây; (x,y) = đầu dây trên trần."""
    b = P(f"M0,0 L0,{day}", "none", INK, 5) + R(-11, day, 22, 26, "#4a4540", INK, 4, 4) + E(0, day + 48, 25, 29, "#fff3c4", INK, 4) + P(f"M-9,{day+52} l6,-14 l6,14 l6,-14", "none", "#e8902a", 3) + glow(uid, 0, day + 50, r, op, mau)
    if moth: b += "".join(f'<g {lap("mv-buom", d)}><g transform="translate({a},{day+c})"><g {lap("mv-canh", .16)}>{P("M0,0 Q-22,-20 -20,4 Q-12,14 0,4 Q12,14 20,4 Q22,-20 0,0 Z", "#6b5a44", INK, 2)}</g></g></g>' for a, c, d in ((-60, 30, 2.6), (54, 84, 3.4)))
    return G(f'<g {lap("mv-lacnhe", 3.6, "0 0", hop=False)}>{b}</g>' if lac else b, f"translate({x},{y})")


def lich_tuong(x, y, s, p, so="15", tren="THÁNG 9", duoi="1999"):
    """(x,y) = giữa đỉnh."""
    b = R(-62, 0, 124, 34, am("#a8322a", p), INK, 5, 4) + R(-62, 30, 124, 142, am("#f4efe0", p), INK, 5, 3) + chu(0, 58, tren, 20, am("#a8322a", p), "middle", kieu=DAM) + chu(0, 130, so, 76, am("#b3261e", p), "middle", kieu=DAM) + chu(0, 160, duoi, 20, am("#3a3638", p), "middle", kieu=DAM)
    return G(b, f"translate({x},{y}) scale({s})")


def quat(x, y, s, p):
    b = E(0, 0, 46, 12, am("#5f7f8c", p), INK, 5) + R(-6, -120, 12, 120, am("#8fa3a8", p), INK, 4, 3) + E(0, -170, 66, 66, "none", INK, 6)
    b += G(f'<g {lap("mv-quayt", .5, "0 0", "linear", False)}>' + "".join(G(E(0, -30, 17, 30, am("#6fa3b8", p), INK, 3), f"rotate({a})") for a in (0, 120, 240)) + "</g>", "translate(0,-170)") + "".join(P(f"M0,-170 L{62*math.cos(a):.0f},{-170+62*math.sin(a):.0f}", "none", INK, 2) for a in [k * math.pi / 6 for k in range(12)]) + E(0, -170, 12, 12, am("#d8dcdc", p), INK, 4)
    return G(b, f"translate({x},{y}) scale({s})")


def tivi(x, y, s, p, sang=False, uid="tv"):
    b = R(-110, -150, 220, 150, am("#4a3426", p), INK, 6, 12) + R(-92, -134, 146, 116, "#9fc4d8" if sang else "#20262a", INK, 5, 22) + "".join(E(82, k, 10, 10, am("#c9b48c", p), INK, 3) for k in (-110, -80)) + "".join(P(f"M66,{k} L98,{k}", "none", INK, 3) for k in (-50, -40, -30)) + P("M-20,-150 L-70,-236 M10,-150 L56,-240", "none", INK, 5)
    return G(b, f"translate({x},{y}) scale({s})") + (glow(uid, x - 20, y - 76, 260 * s, .45, "#9fd0ff") if sang else "")


def day_phoi(x1, x2, y, p, seed=1, n=5):
    r = random.Random(seed); o = P(f"M{x1},{y} Q{(x1+x2)/2},{y+44} {x2},{y}", "none", INK, 4)
    for k in range(n):
        q = x1 + (x2 - x1) * (k + .6) / (n + .3); yy = y + 44 * 4 * ((k + .6) / (n + .3)) * (1 - (k + .6) / (n + .3)) * .5; c = am(r.choice(["#c96a5a", "#7fa3b8", "#e8e2d2", "#c9a24a", "#7a8f5a", "#8d7aa8"]), p)
        o += G(f'<g class="mv-sway" style="transform-origin:50% 0%">' + (P("M-44,0 L44,0 L60,44 L38,52 L36,130 L-36,130 L-38,52 L-60,44 Z", c, INK, 5) if r.random() < .6 else P("M-32,0 L32,0 L40,136 L6,136 L0,40 L-6,136 L-40,136 Z", c, INK, 5)) + "</g>", f"translate({q:.0f},{yy:.0f})")
    return o


def ga(x, y, s, p, c="#b5653a", lat=False):
    b = P("M-52,-30 Q-86,-80 -96,-96 Q-70,-92 -44,-66 Q-10,-86 30,-66 Q36,-112 58,-112 Q80,-108 74,-84 Q66,-30 28,-14 Q-24,0 -52,-30 Z", am(c, p), INK, 5) + P("M48,-112 q4,-20 14,-8 q8,-14 12,6 Z", am("#d6322c", p), INK, 3) + P("M76,-98 l20,6 l-20,8 Z", am("#e0a63a", p), INK, 3) + E(62, -98, 4, 4, INK, "none", 0) + P("M-6,-12 l-4,24 M14,-14 l2,26", "none", am("#e0a63a", p), 5)
    return G(f'<g {lap("mv-lacnhe", 1.1, "50% 90%")}>{b}</g>', f"translate({x},{y}) scale({-s if lat else s},{s})")


def cho(x, y, s, p, c="#c99a5a", lat=False, vay=True):
    """Chó ngồi nhìn."""
    b = f'<g {lap("mv-duoi", .7 if vay else 3, "0% 100%")}>{P("M-60,-20 Q-120,-40 -112,-92", "none", INK, 22)}{P("M-60,-20 Q-120,-40 -112,-92", "none", am(c, p), 14)}</g>'
    b += P("M-70,0 Q-92,-90 -20,-130 L40,-130 Q64,-60 52,0 Z", am(c, p), INK, 6) + P("M22,0 L22,-60 M44,0 L46,-60", "none", INK, 4) + E(22, -168, 54, 48, am(c, p), INK, 6) + P("M-22,-196 Q-50,-190 -46,-140 Q-26,-150 -12,-178 Z M62,-196 Q92,-190 90,-140 Q70,-150 56,-178 Z", am(HV_D(c), p), INK, 5) + E(28, -150, 26, 20, am("#ecd9b8", p), INK, 4) + E(28, -160, 9, 7, INK, "none", 0) + E(4, -176, 6, 7, INK, "none", 0) + E(46, -176, 6, 7, INK, "none", 0)
    return G(b, f"translate({x},{y}) scale({-s if lat else s},{s})")


def meo(x, y, s, p, c="#1b1a20", mat="#ffd23a", lat=False):
    """Mèo ngồi, mắt sáng."""
    b = f'<g {lap("mv-duoi", 2.4, "0% 100%")}>{P("M44,-10 Q120,-14 112,-84", "none", INK, 20)}{P("M44,-10 Q120,-14 112,-84", "none", c, 14)}</g>' + P("M-48,0 Q-66,-90 -26,-128 L26,-128 Q66,-90 48,0 Z", c, INK, 5) + E(0, -154, 46, 40, c, INK, 5) + P("M-42,-172 L-40,-222 L-8,-190 Z M42,-172 L40,-222 L8,-190 Z", c, INK, 5)
    b += f'<g class="mv-blink">{E(-17, -156, 11, 12, mat, INK, 3)}{E(17, -156, 11, 12, mat, INK, 3)}{E(-17, -156, 3, 10, INK, "none", 0)}{E(17, -156, 3, 10, INK, "none", 0)}</g>'
    return G(b, f"translate({x},{y}) scale({-s if lat else s},{s})")


def cay_lon(x, base, p, s=1.0, seed=3):
    """Cây tán rộng (me, còng, bàng): thân nứt vỏ, tán nhiều lớp, lá rung."""
    r = random.Random(seed); T = p["trunk"]
    o = P(f"M{x-70*s},{base} Q{x-34*s},{base-120*s} {x-48*s},{base-400*s} Q{x-120*s},{base-500*s} {x-250*s},{base-560*s} L{x-230*s},{base-590*s} Q{x-90*s},{base-540*s} {x-10*s},{base-470*s} Q{x+80*s},{base-560*s} {x+240*s},{base-600*s} L{x+250*s},{base-566*s} Q{x+110*s},{base-500*s} {x+48*s},{base-390*s} Q{x+36*s},{base-120*s} {x+84*s},{base} Z", T, INK, 7)
    o += "".join(P(f"M{x+d*s},{base-h*s} q{r.uniform(-14,14):.0f},-40 {r.uniform(-8,8):.0f},-90", "none", HV_D(T, .7), 4) for d, h in [(-20, 40), (14, 70), (-8, 180), (22, 210), (-24, 260)])
    for layer, c in ((0, p["leaf2"]), (1, p["leaf"])):
        o += '<g class="mv-breathe">' + "".join(E(x + dx * s, base + (dy + layer * 34) * s, a * s, a * .56 * s, c, INK if layer == 0 else "none", 5) for dx, dy, a in [(-330, -600, 150), (-190, -690, 170), (0, -740, 190), (190, -700, 175), (330, -610, 150), (-90, -590, 170), (110, -590, 170)]) + "</g>"
    hi = "#ffffff" if p["lamp"] < .3 else "#9fb8d8"
    o += "".join(P(f"M{x+r.uniform(-400,380)*s:.0f},{base-r.uniform(560,800)*s:.0f} q12,-12 26,0", "none", hi, 4, f'opacity="{r.uniform(.12,.3):.2f}"') for _ in range(34))
    return o


def bong_giay(x, y, w, h, p, c="#d9468a", seed=4):
    """Giàn bông giấy phủ (x,y)-(x+w,y+h)."""
    r = random.Random(seed); o = "".join(E(x + r.uniform(0, w), y + r.uniform(0, h) * r.uniform(.4, 1), r.uniform(26, 48), r.uniform(20, 34), p["leaf"] if k % 2 else p["leaf2"], INK, 3) for k in range(int(w / 16)))
    o += "".join(G(P("M0,0 Q-14,-20 0,-24 Q14,-20 0,0 M0,0 Q20,-10 24,4 Q14,16 0,0 M0,0 Q-20,-10 -24,4 Q-14,16 0,0", am(c, p), INK, 2), f"translate({x+r.uniform(0,w):.0f},{y+r.uniform(0,h)*r.uniform(.4,1.1):.0f}) scale({r.uniform(.8,1.5):.2f})") for _ in range(int(w / 9)))
    return f'<g class="mv-breathe">{o}</g>'


def co_bui(x0, x1, y, p, seed=2, h=46):
    r = random.Random(seed); return "".join(P(f"M{q:.0f},{y} q{r.uniform(-14,14):.0f},{-h*r.uniform(.4,1):.0f} {r.uniform(-24,24):.0f},{-h*r.uniform(.7,1.2):.0f}", "none", p["leaf"] if k % 2 else p["grass2"], 6) for k, q in enumerate([r.uniform(x0, x1) for _ in range(int((x1 - x0) / 15))]))


def bang_hieu(x, y, w, h, t, p, nen_="#2f6f8f", mau="#fff4d8", size=44, treo=False):
    """(x,y) = giữa đỉnh bảng."""
    b = R(-w / 2, 0, w, h, am(nen_, p), INK, 7, 6) + R(-w / 2 + 10, 10, w - 20, h - 20, "none", am(mau, p), 3, 4) + chu(0, h / 2 + size * .36, t, size, am(mau, p), "middle", kieu=DAM)
    if treo: return P(f"M{x-w*.36},{y-44} L{x-w*.36},{y+4} M{x+w*.36},{y-44} L{x+w*.36},{y+4}", "none", INK, 5) + G(f'<g {lap("mv-lacnhe", 3.4, "50% 0%")}>{b}</g>', f"translate({x},{y})")
    return G(b, f"translate({x},{y})")


def tuong_go(x, y, w, h, c, seed=1, doc=True):
    """Vách ván có vân, có mắt gỗ, có đinh. (x,y) = góc trái trên."""
    r = random.Random(seed); d, o = HV_D(c, .74), R(x, y, w, h, c, "none", 0, 0); b = 92; n = int((w if doc else h) / b) + 1
    for k in range(n):
        q = (x if doc else y) + k * b
        if doc: o += P(f"M{q},{y} L{q},{y+h}", "none", d, 6) + "".join(P(f"M{q+r.uniform(18,70):.0f},{y+r.uniform(0,h*.6):.0f} q{r.uniform(-8,8):.0f},{h*.12:.0f} {r.uniform(-6,6):.0f},{h*r.uniform(.2,.4):.0f}", "none", d, 3, 'opacity=".55"') for _ in range(2))
        else: o += P(f"M{x},{q} L{x+w},{q}", "none", d, 6) + "".join(P(f"M{x+r.uniform(0,w*.7):.0f},{q+r.uniform(20,70):.0f} q{w*.08:.0f},{r.uniform(-9,9):.0f} {w*r.uniform(.12,.26):.0f},{r.uniform(-5,5):.0f}", "none", d, 3, 'opacity=".55"') for _ in range(3))
        if r.random() < .5: a, e = (q + 46, y + r.uniform(.2, .8) * h) if doc else (x + r.uniform(.1, .9) * w, q + 46); o += E(a, e, 11, 17, "none", d, 4) + E(a, e, 4, 7, d, "none", 0)
    return o


def san_gach(y, c1, c2, n=13):
    """Nền gạch bông phối cảnh từ y xuống đáy."""
    o = f'<rect y="{y}" width="1920" height="{1080-y}" fill="{c1}"/>'; ys = [y + (1080 - y) * (k / 5) ** 1.5 for k in range(6)]
    X = lambda k, yy: 960 + (k - n / 2) * (150 + (yy - y) * .62)
    for a in range(5):
        for k in range(-3, n + 3):
            if (a + k) % 2: o += P(f"M{X(k,ys[a]):.0f},{ys[a]:.0f} L{X(k+1,ys[a]):.0f},{ys[a]:.0f} L{X(k+1,ys[a+1]):.0f},{ys[a+1]:.0f} L{X(k,ys[a+1]):.0f},{ys[a+1]:.0f} Z", c2, "none", 0)
    return o + P(f"M0,{y} L1920,{y}", "none", INK, 7)


def tuong_voi(c, y=780, seed=3, chan="#6d8f86", vien=True):
    """Tường vôi cũ: loang ố, nứt chân chim, chân tường sơn đậm."""
    r = random.Random(seed); o = f'<rect width="1920" height="{y}" fill="{c}"/>'
    o += "".join(loang(r.uniform(0, 1920), r.uniform(60, y - 150), 170, 110, HV_D(c, .5), .16, k) for k in range(5))
    o += "".join(P(f"M{a:.0f},{b:.0f} l{r.uniform(-30,30):.0f},50 l{r.uniform(-34,34):.0f},44 m-10,-40 l{r.uniform(10,40):.0f},22", "none", HV_D(c, .62), 3) for a, b in [(r.uniform(100, 1800), r.uniform(40, y * .5)) for _ in range(4)])
    if vien: o += f'<rect y="{y-190}" width="1920" height="190" fill="{chan}"/>' + P(f"M0,{y-190} L1920,{y-190}", "none", HV_D(chan, .6), 7)
    return o


def xe_dap(x, y, s=1.0, c="#4fa89a", quay=False, p=None, no_do=True, gio=True, nghieng=0, lui=False, day_=1.0):
    """Xe đạp mini nữ nhìn ngang, đầu xe bên phải. (x,y) = giữa đáy hai bánh. quay: bánh và giò dĩa quay."""
    p = p or TIME["ngay"]; C = am(c, p); D = am("#33302f", p); K = am("#c3cacb", p); sp = "mv-quayn" if lui else "mv-quayt"
    def banh(cx):
        nan = "".join(P(f"M0,0 L{92*math.cos(a):.0f},{92*math.sin(a):.0f}", "none", K, 3) for a in [k * math.pi / 7 for k in range(14)])
        i = nan + P("M-16,-84 L16,-84", "none", am("#e0632f", p), 9)
        return G((f'<g {lap(sp, .9/day_, "0 0", "linear", False)}>{i}</g>' if quay else i) + E(0, 0, 100, 100, "none", INK, 21) + E(0, 0, 100, 100, "none", D, 14) + E(0, 0, 88, 88, "none", K, 5) + E(0, 0, 13, 13, K, INK, 4), f"translate({cx},-106)")
    L = lambda d, w=15, cc=None: P(d, "none", INK, w + 8) + P(d, "none", cc or C, w)
    b = banh(-190) + banh(200)
    b += L("M-190,-106 L-20,-100 L-74,-268 Z", 11) + L("M-20,-100 Q90,-130 158,-262", 18) + L("M200,-106 L156,-300", 14) + L("M-74,-268 L-84,-316", 12, K)
    b += P("M-300,-150 Q-280,-236 -190,-238 Q-120,-236 -96,-176 M96,-150 Q112,-232 200,-236 Q276,-236 306,-160", "none", INK, 20) + P("M-300,-150 Q-280,-236 -190,-238 Q-120,-236 -96,-176 M96,-150 Q112,-232 200,-236 Q276,-236 306,-160", "none", C, 12)
    b += R(-268, -262, 176, 13, K, INK, 5, 4) + P("M-256,-250 L-196,-112", "none", INK, 7) + P("M-148,-326 Q-80,-352 -34,-322 Q-60,-304 -92,-304 Q-128,-306 -148,-326 Z", am("#2c2320", p), INK, 6)
    b += P("M156,-300 L146,-364 Q120,-384 84,-372", "none", INK, 17) + P("M156,-300 L146,-364 Q120,-384 84,-372", "none", K, 9) + R(58, -384, 44, 20, am("#2c2320", p), INK, 4, 8)
    b += E(136, -384, 19, 15, am("#d8dcdc", p), INK, 5) + E(136, -388, 6, 4, "#fff", "none", 0)
    if no_do: b += G(P("M0,0 Q-26,-18 -30,2 Q-24,16 0,0 Q26,-18 30,2 Q24,16 0,0 Z M0,0 L-14,40 M0,0 L16,36", am("#d6322c", p), INK, 4), "translate(118,-360) scale(.8)")
    if gio: b += P("M170,-350 L276,-350 L262,-258 L186,-258 Z", am("#d6cfbf", p), INK, 6) + "".join(P(f"M{170+k*26},-348 L{186+k*19},-260", "none", INK, 3) for k in range(1, 4)) + P("M176,-318 L272,-318 M181,-288 L267,-288", "none", INK, 3)
    ped = P("M0,0 L0,46 M-22,48 L22,48 M0,0 L0,-46 M-22,-48 L22,-48", "none", INK, 11) + P("M0,0 L0,46 M0,0 L0,-46", "none", K, 5)
    b += E(-20, -100, 34, 34, "none", INK, 13) + E(-20, -100, 34, 34, "none", K, 6) + P("M-20,-134 L-190,-122 M-20,-66 L-190,-90", "none", INK, 5) + G(f'<g {lap(sp, 1.5/day_, "0 0", "linear", False)}>{ped}</g>' if quay else ped, "translate(-20,-100)")
    b += "" if quay else P("M-60,-104 L-100,-6", "none", INK, 10)
    return G(b, f"translate({x},{y}) rotate({nghieng}) scale({s})")


def nguoi_dap(x, y, s, c, ao="#f4f1e6", quan="#2f3a4c", toc="#1f1712", skin="#dcae86", bim_=True, p=None, quay=True, nguoi_sau="", non=False, op=1, day_=1.0):
    """Người đạp xe nhìn ngang (đi sang phải), chân đạp theo giò dĩa. nguoi_sau: SVG ngồi sau (gốc = yên sau)."""
    p = p or TIME["ngay"]; A, Q, T, S = am(ao, p), am(quan, p), am(toc, p), am(skin, p)
    chan_ = lambda k: f'<g {lap("mv-lac", 1.5/day_, "50% 0%")}>' + P("M-70,-330 Q10,-330 22,-236 Q24,-170 " + ("6,-62" if k else "-34,-140"), "none", INK, 44) + P("M-70,-330 Q10,-330 22,-236 Q24,-170 " + ("6,-62" if k else "-34,-140"), "none", Q if k else HV_D(Q), 34) + "</g>"
    b = G(nguoi_sau, "translate(-186,-262)") + chan_(0) + xe_dap(0, 0, 1, c, quay, p, day_=day_) + chan_(1)
    b += P("M-118,-330 Q-124,-470 -40,-520 Q20,-520 22,-470 Q0,-400 -28,-322 Q-70,-306 -118,-330 Z", A, INK, 6) + P("M-16,-486 Q56,-440 92,-380", "none", INK, 38) + P("M-16,-486 Q56,-440 92,-380", "none", A, 28) + E(96, -376, 15, 14, S, INK, 5)
    if bim_: b += f'<g class="mv-sway" style="transform-origin:100% 0%">{bim(-34, -556, -96, -430, 5, 36, T)}</g>'
    b += R(-24, -540, 30, 34, S, INK, 4, 6) + E(4, -590, 54, 58, S, INK, 6) + P("M56,-600 q12,14 -2,20", S, INK, 4) + E(32, -594, 6, 8, INK, "none", 0) + P("M22,-612 l22,-3", "none", T, 6) + P("M28,-562 q12,4 20,-2", "none", INK, 4) + P("M52,-622 Q30,-660 -10,-654 Q-62,-640 -58,-578 Q-50,-544 -30,-540 Q-20,-590 6,-606 Q30,-610 52,-622 Z", T, INK, 5)
    if non: b += P("M-86,-628 L4,-722 L94,-628 Q4,-606 -86,-628 Z", am("#dcc48d", p), INK, 6)
    return G(b, f"translate({x},{y}) scale({s})", f'opacity="{op}"')
