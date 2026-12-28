# -*- coding: utf-8 -*-
"""Bộ vẽ SVG dùng chung: nét, người nằm, bím tóc, bàn tay, cây, nhà, ghe."""
from __future__ import annotations
import math, random

INK = "#1c120c"
RED = "#d6322c"
T0 = 400  # trình phát đặt currentTime = (t + 400) s, nên hoạt cảnh chạy một lần có trễ 400 s

STYLE = """<style>
@keyframes mv-lobe{from{opacity:0;transform:translateY(-14px) scale(.6)}to{opacity:1;transform:none}}
@keyframes mv-in{from{opacity:0}to{opacity:1}}
@keyframes mv-out{from{opacity:1}to{opacity:0}}
@keyframes mv-thin{from{transform:scaleX(1)}to{transform:scaleX(.5)}}
@keyframes mv-ka{0%,60%,100%{transform:rotate(0deg)}30%{transform:rotate(15deg)}}
@keyframes mv-kb{0%,60%,100%{transform:rotate(0deg)}30%{transform:rotate(-15deg)}}
@keyframes mv-luoc{0%{transform:translate(0,-190px)}70%{transform:translate(14px,250px)}85%{transform:translate(120px,40px)}100%{transform:translate(0,-190px)}}
@keyframes mv-roi{0%,28%{transform:translateY(0) rotate(0);opacity:1}100%{transform:translateY(420px) rotate(28deg);opacity:0}}
@keyframes mv-ven{from{transform:rotate(26deg)}to{transform:rotate(0deg)}}
@keyframes mv-chai{0%,100%{transform:rotate(-20deg)}50%{transform:rotate(16deg)}}
@keyframes mv-cheo{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(9deg)}}
@keyframes mv-that{0%,100%{transform:translate(0,0)}50%{transform:translate(16px,12px)}}
@keyframes mv-that2{0%,100%{transform:translate(0,0)}50%{transform:translate(-16px,-10px)}}
@keyframes mv-troi{0%{transform:translateX(-26px) rotate(-1deg)}100%{transform:translateX(26px) rotate(1deg)}}
@keyframes mv-qua{from{transform:translateX(0)}to{transform:translateX(170px)}}
@keyframes mv-mat{0%,46%,54%,100%{transform:scaleY(1)}50%{transform:scaleY(.06)}}
@keyframes mv-noi{0%,100%{transform:scaleY(.35)}25%{transform:scaleY(1)}50%{transform:scaleY(.5)}75%{transform:scaleY(.95)}}
@keyframes mv-ep{0%,100%{transform:translateY(0)}35%{transform:translateY(26px)}60%{transform:translateY(0)}}
@keyframes mv-xa{0%{transform:translate(0,0) scale(1)}100%{transform:translate(-190px,-14px) scale(.86)}}
@keyframes mv-buoc{0%,45%,100%{transform:translate(0,0)}22%{transform:translate(10px,-54px)}}
@keyframes mv-dong{from{transform:translateX(330px)}to{transform:translateX(0)}}
@keyframes mv-quay{0%,45%{transform:translateX(0)}100%{transform:translateX(26px)}}
@keyframes mv-len{from{transform:translateY(120px)}to{transform:translateY(0)}}
</style>"""


def once(name, delay, dur=.5):
    return f'style="animation:{name} {dur}s ease-out {T0+delay:.2f}s both;transform-box:fill-box;transform-origin:50% 50%"'


def loop(name, dur, origin="50% 50%", alt=False):
    return f'style="animation:{name} {dur}s ease-in-out infinite{" alternate" if alt else ""};transform-box:fill-box;transform-origin:{origin}"'


def P(d, f="none", s=INK, w=6, x=""):
    return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {x}/>'


def R(x, y, w, h, f, s=INK, sw=6, rx=6, e=""):
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{rx}" fill="{f}" stroke="{s}" stroke-width="{sw}" {e}/>'


def E(x, y, a, b, f, s=INK, sw=5, e=""):
    return f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{a:.0f}" ry="{b:.0f}" fill="{f}" stroke="{s}" stroke-width="{sw}" {e}/>'


def G(body, t="", e=""):
    if t and ("mv-" in e):  # hoạt cảnh CSS ghi đè thuộc tính transform -> tách hai lớp
        return f'<g transform="{t}"><g {e}>{body}</g></g>'
    return f'<g transform="{t}" {e}>{body}</g>' if t else f"<g {e}>{body}</g>"


def glow(uid, x, y, r, op=.8, c="#ffcf70", flick=True):
    g = f"g{uid}{int(x)}{int(y)}"
    return (f'<radialGradient id="{g}"><stop offset="0" stop-color="{c}" stop-opacity="{op}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{g})" {"class=" + chr(34) + "mv-flicker" + chr(34) if flick else ""}/>')


def wrap(body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080" preserveAspectRatio="xMidYMid slice">'
            + STYLE + body + "</svg>")


# ------------------------------------------------------------------ tóc
def bim(x0, y0, x1, y1, n, w, c, ribbon=True, step=None, start=0.0, tuft=True, bow=1.0):
    """Bím tóc: từng cặp múi so le; step != None -> hiện dần từng múi."""
    o = []; ang = math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90
    L = math.hypot(x1 - x0, y1 - y0) / n; hi = "#ffffff"
    if tuft:
        t = P(f"M{-w*.30},{0} Q{-w*.42},{w*.7} {-w*.1},{w*1.25} L{w*.12},{w*1.3} Q{w*.42},{w*.7} {w*.3},0 Z", c, INK, 5)
        o.append(G(t, f"translate({x1:.0f},{y1:.0f}) rotate({ang:.1f})", once("mv-in", start + (step or 0) * n) if step else ""))
    for i in range(n):
        k = (i + .5) / n; x = x0 + (x1 - x0) * k; y = y0 + (y1 - y0) * k; sd = -1 if i % 2 else 1
        lob = (f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})"><g transform="translate({sd*w*.17:.1f},0) rotate({sd*34})">'
               + E(0, 0, w * .36, L * .98, c, INK, 5) + P(f"M{-w*.1:.0f},{-L*.5:.0f} Q{w*.05:.0f},0 {-w*.06:.0f},{L*.55:.0f}", "none", hi, 3, 'opacity=".22"') + "</g></g>")
        o.append(f"<g {once('mv-lobe', start + step*i, .35)}>{lob}</g>" if step else lob)
    if ribbon:
        b = no(0, 0, w / 60 * bow)
        o.append(G(f"<g {once('mv-lobe', start + (step or 0)*n + .15, .4)}>{b}</g>" if step else b, f"translate({x1:.0f},{y1:.0f}) rotate({ang:.1f})"))
    return "".join(o)


def no(x, y, s=1.0):
    """Nơ dây đỏ."""
    b = (P("M-8,4 Q-30,40 -22,78", "none", INK, 17) + P("M-8,4 Q-30,40 -22,78", "none", RED, 10) + P("M8,4 Q34,36 24,70", "none", INK, 17) + P("M8,4 Q34,36 24,70", "none", RED, 10)
         + P("M0,0 Q-46,-34 -58,-4 Q-50,26 0,0 Z", RED, INK, 5) + P("M0,0 Q46,-34 58,-4 Q50,26 0,0 Z", RED, INK, 5) + R(-13, -13, 26, 26, "#a81f1c", INK, 5, 7))
    return G(b, f"translate({x},{y}) scale({s:.2f})")


def soi_toc(x, y, w, h, c, n=9, seed=1, op=.35, col="#ffffff"):
    r = random.Random(seed); o = []
    for i in range(n):
        a = x + w * (i + .5) / n; d = r.uniform(-14, 14)
        o.append(P(f"M{a:.0f},{y:.0f} Q{a+d:.0f},{y+h*.35:.0f} {a-d*.6:.0f},{y+h*.65:.0f} T{a+d*.4:.0f},{y+h:.0f}", "none", col, 3, f'opacity="{op*r.uniform(.4,1):.2f}"'))
    return "".join(o)


# ------------------------------------------------------------------ người
def nguoi_nam(x, y, s=1.0, hair="xoa", hc="#b9b4aa", skin="#dcb48e", cloth="#eee8da", smile=False, top="#8a7f9a", covered=True, day=False, ribbons=2, old=True, hands=False):
    """Người nằm, đầu bên trái, mặt quay ra người xem. Vẽ đứng rồi xoay -90 độ."""
    b = [R(-95, -70, 190, 112, "#c9b48c", INK, 5, 26)]  # gối
    if hair == "xoa":
        b.append(P("M-58,-20 Q-100,40 -92,150 Q-150,210 -176,330 Q-150,350 -128,300 Q-120,350 -96,372 Q-70,300 -56,190 L-40,40 L40,40 L52,190 Q70,300 84,330 Q104,220 86,110 Q92,30 58,-20 Z", hc, INK, 5))
        b.append(soi_toc(-120, 60, 60, 270, hc, 5, 3)); b.append(soi_toc(56, 60, 26, 200, hc, 3, 4))
    if hair == "ngan":
        b.append(P("M-60,-10 Q-80,60 -66,104 L66,104 Q80,60 60,-10 Z", hc, INK, 5))
    b.append(R(-20, 40, 40, 44, skin, INK, 4, 8))
    if covered:
        b.append(P("M-84,92 Q0,66 84,92 L100,420 Q104,600 74,640 Q0,668 -74,640 Q-104,600 -100,420 Z", cloth, INK, 6))
        b.append(P("M-40,140 Q-54,300 -36,560 M34,150 Q52,330 30,580 M0,240 Q8,360 -6,500", "none", "#b9b09c", 4, 'opacity=".7"'))
        b.append(E(-28, 628, 26, 18, cloth, "#8d846f", 4)); b.append(E(28, 628, 26, 18, cloth, "#8d846f", 4))
    else:
        b.append(R(-46, 330, 40, 280, "#3d3530", INK, 5, 14)); b.append(R(6, 330, 40, 280, "#3d3530", INK, 5, 14))
        b.append(R(-66, 74, 132, 280, top, INK, 6, 26))
        b.append(R(-88, 96, 34, 170, top, INK, 5, 16)); b.append(R(54, 96, 34, 170, top, INK, 5, 16))
        b.append(E(-30, 262, 30, 17, skin, INK, 4)); b.append(E(30, 256, 30, 17, skin, INK, 4))
    # đầu
    b.append(E(-54, 4, 10, 14, skin, INK, 4)); b.append(E(54, 4, 10, 14, skin, INK, 4))
    b.append(E(0, 0, 55, 62, skin, INK, 4))
    b.append(P("M-32,4 Q-21,13 -10,4 M10,4 Q21,13 32,4", "none", INK, 4))
    b.append(P("M-30,-14 L-12,-16 M12,-16 L30,-14", "none", "#8a8378" if old else "#2a1d15", 4))
    b.append(P("M-3,14 q4,6 7,0", "none", "#a87f5e", 3))
    b.append(P("M-15,28 Q0,42 15,28" if smile else "M-10,32 Q0,35 10,32", "none", INK, 4))
    if old:
        b.append(P("M-22,-30 q22,-6 44,0 M-34,16 q8,5 14,0 M20,16 q8,5 14,0", "none", "#a87f5e", 3))
    b.append(P("M-57,4 C-64,-86 64,-86 57,4 L52,-16 Q0,-52 -52,-16 Z", hc, INK, 4))
    if hair == "bim":
        b.append(P("M0,-64 L0,-38", "none", INK, 3))
        b.append(bim(-62, 16, -76, 300, 11, 46, hc, ribbons >= 1, bow=.95)); b.append(bim(62, 16, 76, 300, 11, 46, hc, ribbons >= 2, bow=.95))
    return G("".join(b), f"translate({x},{y}) scale({s}) rotate(-90)")


def lung_be(x, y, s=1.0, hc="#1f1712", top="#d98a8a", ribbons=2, half=False, op=1.0, adult=False, e=""):
    """Bé gái nhìn từ sau lưng, tóc rẽ ngôi thắt hai bím. (x,y) = tâm đầu."""
    h = 200 if not adult else 270
    b = [P(f"M-62,{h} L-54,92 Q-50,70 -20,66 L20,66 Q50,70 54,92 L62,{h} Z", top, INK, 5), R(-14, 48, 28, 26, "#d8ab84", INK, 4, 6)]
    b += [E(-58, 6, 11, 15, "#e0b48c", INK, 4), E(58, 6, 11, 15, "#e0b48c", INK, 4), E(0, 0, 58, 64, hc, INK, 5)]
    b.append(P("M0,-62 Q3,-10 0,58", "none", "#e0b48c", 5, 'opacity=".8"'))
    b.append(P("M-10,-50 Q-46,-20 -50,30 M10,-50 Q46,-20 50,30", "none", "#fff", 3, 'opacity=".18"'))
    b.append(bim(-46, 44, -60, 172, 6, 38, hc, ribbons >= 1, bow=1)); b.append(bim(46, 44, 60, 172, 6, 38, hc, ribbons >= 2, bow=1))
    return G("".join(b), f"translate({x},{y}) scale({s})", f'opacity="{op}" {e}')


def tay(x, y, rot, s=1.0, skin="#d9ab82", sleeve="#7d7396", grip=False, flip=False):
    """Bàn tay cận cảnh: cổ tay đi xuống, ngón hướng lên."""
    b = R(-62, 118, 124, 420, sleeve, INK, 7, 20) + R(-46, 60, 92, 92, skin, INK, 6, 24)
    ln = [92, 116, 110, 84] if not grip else [44, 54, 52, 42]
    for i, l in enumerate(ln):
        fx = -54 + i * 36
        b += R(fx - 17, -l, 34, l + 40, skin, INK, 6, 17)
    b += P("M-62,-6 Q-70,90 -40,112 L40,112 Q72,90 64,-6 Q0,-22 -62,-6 Z", skin, INK, 6) + R(-58, -4, 116, 40, skin, skin, 0, 10)
    b += G(R(-18, -78, 36, 104, skin, INK, 6, 18), "translate(72,62) rotate(42)")
    b += P("M-36,34 Q0,48 36,34", "none", "#a87a55", 4, 'opacity=".6"')
    return G(b, f"translate({x},{y}) rotate({rot}) scale({-s if flip else s},{s})")


def ban_chan(x, y, rot, s=1.0, c="#6f9fc0", op=.75, left=False):
    b = f'<path d="M-15,34 Q-20,6 -21,-16 Q-18,-34 2,-34 Q22,-32 19,-10 Q12,6 15,34 Q12,52 0,52 Q-12,52 -15,34 Z" fill="{c}"/>'
    for i, (dx, dy, r) in enumerate([(-17, -45, 8), (-3, -50, 6.5), (8, -48, 6), (17, -42, 5.5), (24, -34, 5)]):
        b += f'<circle cx="{dx}" cy="{dy}" r="{r}" fill="{c}"/>'
    return G(b, f"translate({x:.0f},{y:.0f}) rotate({rot}) scale({s if left else -s:.2f},{s:.2f})", f'opacity="{op}"')


# ------------------------------------------------------------------ thời khắc
TIME = {
    "ngay": dict(s1="#6fb0dc", s2="#e3f0ee", far="#5f8f6a", leaf="#3f7a48", leaf2="#2c5c38", trunk="#6b4c33", grass="#8fae5c", grass2="#738f49", soil="#c0a983", soil2="#a38c67", water="#7fa9ae", water2="#5f8c94", rip="#dceeee", wall="#b9925f", wall2="#94713f", roof="#a88b4e", roof2="#7f6636", wood="#94704a", wood2="#6c4f33", glass="#5a3d28", lamp=0),
    "chieu": dict(s1="#4a4a8c", s2="#f2a56a", far="#5a4a66", leaf="#3a5a44", leaf2="#284434", trunk="#4a3428", grass="#6d7048", grass2="#575a3a", soil="#977d62", soil2="#7c654e", water="#8a7596", water2="#665a80", rip="#f6cba6", wall="#a27a52", wall2="#7f5d3c", roof="#8a6c40", roof2="#68502e", wood="#80603f", wood2="#5c442d", glass="#ffcf70", lamp=.7),
    "dem": dict(s1="#0b1230", s2="#2b3e6e", far="#1b2c46", leaf="#1f4334", leaf2="#16332a", trunk="#2c221c", grass="#2a4238", grass2="#20342d", soil="#3b3a48", soil2="#2d2c39", water="#253f5e", water2="#1a2f4a", rip="#7c98bc", wall="#5b4a3b", wall2="#46382c", roof="#4b3d2b", roof2="#382d20", wood="#4d3b2d", wood2="#372a20", glass="#ffc65e", lamp=1),
    "mua": dict(s1="#232c3c", s2="#566274", far="#2e3d42", leaf="#2c4a3b", leaf2="#1f382d", trunk="#332921", grass="#40564a", grass2="#33463c", soil="#5a5249", soil2="#474039", water="#46607a", water2="#334a60", rip="#a9bccd", wall="#6d5c4b", wall2="#574839", roof="#55472f", roof2="#413624", wood="#5c4938", wood2="#43352a", glass="#ffc65e", lamp=.9),
}


TIME["tat"] = dict(TIME["dem"], glass="#15110f", lamp=.1)
TIME["khuya"] = dict(TIME["dem"], s1="#070c20", s2="#1c2b4c", leaf="#1b3a2e", leaf2="#122a23", far="#13213a", water="#1c314c", water2="#132339", rip="#6d89ad", trunk="#2a201a", grass="#22362f", grass2="#1a2a25", soil="#33303a", soil2="#25232d")


def troi(uid, t):
    p = TIME[t]
    o = [f'<linearGradient id="sk{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p["s1"]}"/><stop offset="1" stop-color="{p["s2"]}"/></linearGradient><rect width="1920" height="1080" fill="url(#sk{uid})"/>']
    r = random.Random(5)
    if t in ("dem", "tat", "khuya"):
        for _ in range(70):
            o.append(f'<circle class="mv-twinkle" cx="{r.uniform(0,1920):.0f}" cy="{r.uniform(0,380):.0f}" r="{r.uniform(1,2.6):.1f}" fill="#fff"/>')
        o.append(E(420, 170, 150, 150, "#f3ecc8", "none", 0, 'opacity=".09"') + E(420, 170, 62, 62, "#f3ecc8", "none", 0))
    elif t == "mua":
        for _ in range(9):
            x, y, s = r.uniform(0, 1900), r.uniform(20, 190), r.uniform(1.1, 2)
            o.append(E(x, y, 180 * s, 48 * s, "#39434f", "none", 0, 'opacity=".75"'))
    elif t == "chieu":
        o.append(E(1420, 430, 200, 200, "#ffd08a", "none", 0, 'opacity=".2"') + E(1420, 430, 78, 78, "#ffdf9e", "none", 0))
        for x, y, s in [(500, 180, 1.5), (1150, 130, 1.1)]:
            o.append(f'<g class="mv-drift">{E(x, y, 180*s, 30*s, "#f7c39a", "none", 0, "opacity=" + chr(34) + ".5" + chr(34))}</g>')
    else:
        for x, y, s in [(360, 170, 1.2), (900, 110, .9), (1480, 200, 1.3)]:
            o.append(f'<g class="mv-drift" opacity=".85">{E(x, y, 150*s, 34*s, "#fff", "none", 0)}{E(x+60*s, y-26*s, 80*s, 36*s, "#fff", "none", 0)}</g>')
    return "".join(o)


def dua(x, base, h, p, lean=30, s=1.0):
    """Cây dừa."""
    tx, ty = x + lean, base - h
    o = P(f"M{x-11*s},{base} Q{x+lean*.2-8*s:.0f},{base-h*.5:.0f} {tx-6*s},{ty} L{tx+6*s},{ty} Q{x+lean*.2+12*s:.0f},{base-h*.5:.0f} {x+13*s},{base} Z", p["trunk"], INK, 4)
    fr = ""
    for a in (-168, -140, -108, -72, -40, -12, 14, 166):
        L = 150 * s; ex, ey = tx + L * math.cos(math.radians(a)), ty + L * .62 * math.sin(math.radians(a)) + 34 * s
        mx, my = (tx + ex) / 2, min(ty, ey) - 44 * s
        fr += P(f"M{tx},{ty} Q{mx:.0f},{my:.0f} {ex:.0f},{ey:.0f} Q{mx:.0f},{my+40*s:.0f} {tx},{ty} Z", p["leaf"] if a % 3 else p["leaf2"], INK, 3)
    fr += E(tx - 12 * s, ty + 12 * s, 13 * s, 15 * s, "#7a6a35", INK, 3) + E(tx + 14 * s, ty + 14 * s, 13 * s, 15 * s, "#7a6a35", INK, 3)
    return o + f'<g class="mv-sway" style="transform-origin:50% 60%">{fr}</g>'


def chuoi(x, base, p, s=1.0):
    o = R(x - 13 * s, base - 170 * s, 26 * s, 170 * s, "#7f8f52" if p["lamp"] == 0 else p["leaf"], INK, 4, 8)
    for a, L in ((-150, 170), (-118, 190), (-84, 200), (-52, 190), (-24, 165)):
        ex, ey = x + L * s * math.cos(math.radians(a)), base - 165 * s + L * s * math.sin(math.radians(a)) * .9
        nx, ny = 26 * s * math.sin(math.radians(a)), -26 * s * math.cos(math.radians(a)); mx, my = (x + ex) / 2, (base - 165 * s + ey) / 2 - 16 * s
        o += P(f"M{x},{base-165*s:.0f} Q{mx+nx:.0f},{my+ny:.0f} {ex:.0f},{ey:.0f} Q{mx-nx:.0f},{my-ny:.0f} {x},{base-165*s:.0f} Z", p["leaf"] if a % 4 else p["leaf2"], INK, 3)
    return o


def cay_gao(x, base, p, s=1.0):
    o = P(f"M{x-46*s},{base} Q{x-22*s},{base-220*s} {x-34*s},{base-430*s} L{x+34*s},{base-430*s} Q{x+24*s},{base-200*s} {x+60*s},{base} Z", p["trunk"], INK, 6)
    o += P(f"M{x-20*s},{base-360*s} Q{x-150*s},{base-430*s} {x-190*s},{base-520*s} M{x+20*s},{base-350*s} Q{x+140*s},{base-420*s} {x+190*s},{base-500*s}", "none", p["trunk"], 24 * s)
    for dx, dy, a, b in [(-190, -540, 150, 86), (180, -530, 160, 90), (0, -620, 210, 110), (-90, -500, 140, 74), (100, -480, 130, 70)]:
        o += E(x + dx * s, base + dy * s, a * s, b * s, p["leaf"] if dx else p["leaf2"], INK, 4)
    return o


def rang_xa(y, p, h=70):
    r = random.Random(8); d = f"M0,{y}"
    for x in range(0, 1981, 60):
        d += f" Q{x+30},{y-h-r.uniform(-20,40):.0f} {x+60},{y-r.uniform(10,40):.0f}"
    return P(d + f" L1980,{y+60} L0,{y+60} Z", p["far"], "none", 0)


def nuoc(y, h, p, seed=2):
    r = random.Random(seed); o = f'<rect y="{y}" width="1920" height="{h}" fill="{p["water"]}"/><rect y="{y+h*.55:.0f}" width="1920" height="{h*.45+2:.0f}" fill="{p["water2"]}" opacity=".7"/>'
    for i in range(int(h / 9)):
        x, yy, w = r.uniform(-40, 1880), y + r.uniform(12, h - 10), r.uniform(60, 180)
        o += f'<g class="{"mv-drift" if i % 2 else "mv-drift-rev"}">' + P(f"M{x:.0f},{yy:.0f} q{w/2:.0f},-8 {w:.0f},0", "none", p["rip"], 4, f'opacity="{r.uniform(.2,.5):.2f}"') + "</g>"
    return o


def nha_la(x, y, w, h, p, door=True, win=True, uid="n"):
    """Nhà lá: (x,y) = góc trái dưới."""
    o = R(x, y - h, w, h, p["wall"], INK, 7, 2)
    for k in range(1, int(h / 34)):
        o += P(f"M{x+4},{y-h+k*34:.0f} L{x+w-4},{y-h+k*34:.0f}", "none", p["wall2"], 4, 'opacity=".7"')
    if win:
        o += R(x + w * .13, y - h * .72, w * .2, h * .34, p["glass"], INK, 6, 3) + P(f"M{x+w*.23},{y-h*.72} L{x+w*.23},{y-h*.38}", "none", INK, 5)
    if door:
        o += R(x + w * .52, y - h * .78, w * .25, h * .78, p["wood2"], INK, 7, 3) + P(f"M{x+w*.645},{y-h*.76} L{x+w*.645},{y-4}", "none", INK, 4)
    o += P(f"M{x-w*.12},{y-h+16} L{x+w*.16},{y-h-h*.62} L{x+w*.84},{y-h-h*.62} L{x+w*1.12},{y-h+16} Z", p["roof"], INK, 8)
    for k in range(1, 12):
        a = x - w * .1 + k * w * 1.2 / 12; b = x + w * .17 + k * w * .66 / 12
        o += P(f"M{b:.0f},{y-h-h*.6:.0f} L{a:.0f},{y-h+12:.0f}", "none", p["roof2"], 4, 'opacity=".75"')
    return o


def ghe(x, y, w, p, mui=True, lamp=False, uid="gh", hom=False, tint=None):
    """Ghe nhỏ, (x,y) = giữa mép nước."""
    c = tint or p["wood"]; h = w * .15; o = ""
    if mui:
        mw = w * .42; o += P(f"M{x-mw/2:.0f},{y-h*.7:.0f} L{x-mw/2:.0f},{y-h*1.7:.0f} Q{x:.0f},{y-h*3.1:.0f} {x+mw/2:.0f},{y-h*1.7:.0f} L{x+mw/2:.0f},{y-h*.7:.0f} Z", p["roof"], INK, 6)
        for k in range(1, 6):
            a = x - mw / 2 + k * mw / 6
            o += P(f"M{a:.0f},{y-h*.8:.0f} L{a:.0f},{y-h*1.9-h*.45*math.sin(k/6*math.pi):.0f}", "none", p["roof2"], 4)
        if lamp:
            o += R(x - mw * .22, y - h * 1.75, mw * .44, h * 1.05, "#ffc65e", INK, 5, 14)
    if hom:
        o += hom_go(x, y - h * .9, w * .5, w * .1)
    o += P(f"M{x-w/2:.0f},{y-h*1.25:.0f} Q{x-w*.36:.0f},{y-h*.72:.0f} {x:.0f},{y-h*.7:.0f} Q{x+w*.36:.0f},{y-h*.72:.0f} {x+w/2:.0f},{y-h*1.25:.0f} Q{x+w*.4:.0f},{y+h*.45:.0f} {x+w*.2:.0f},{y+h*.42:.0f} L{x-w*.2:.0f},{y+h*.42:.0f} Q{x-w*.4:.0f},{y+h*.45:.0f} {x-w/2:.0f},{y-h*1.25:.0f} Z", c, INK, 7)
    o += P(f"M{x-w*.4:.0f},{y-h*.35:.0f} Q{x:.0f},{y-h*.02:.0f} {x+w*.4:.0f},{y-h*.35:.0f}", "none", INK, 4, 'opacity=".5"')
    if lamp:
        o += R(x + w * .33, y - h * 1.75, w * .03, h * .5, "#ffe8a8", INK, 4, 5) + glow(uid, int(x + w * .345), int(y - h * 1.5), int(w * .36), .75)
    return o


def hom_go(x, y, w, h, c="#8b3f2c"):
    """Quan tài gỗ, (x,y) = giữa đáy."""
    return (P(f"M{x-w/2:.0f},{y:.0f} L{x-w/2-h*.1:.0f},{y-h*.75:.0f} L{x+w/2+h*.1:.0f},{y-h*.75:.0f} L{x+w/2:.0f},{y:.0f} Z", c, INK, 6)
            + P(f"M{x-w/2-h*.22:.0f},{y-h*.75:.0f} Q{x:.0f},{y-h*1.35:.0f} {x+w/2+h*.22:.0f},{y-h*.75:.0f} Z", "#a5533a", INK, 6)
            + P(f"M{x-w*.42:.0f},{y-h*.38:.0f} L{x+w*.42:.0f},{y-h*.38:.0f}", "none", "#e0b04e", 4, 'opacity=".8"'))


def den(x, y, uid, s=1.0, r=300, op=.7):
    """Đèn dầu, (x,y) = đáy đèn."""
    return (glow(uid, int(x), int(y - 86 * s), int(r), op)
            + G(P("M-30,0 L-24,-16 L24,-16 L30,0 Z", "#8a6a2f", INK, 5) + E(0, -34, 26, 20, "#c79a3e", INK, 5) + P("M-15,-52 Q-26,-88 -11,-120 L11,-120 Q26,-88 15,-52 Z", "#fff2c4", INK, 4, 'fill-opacity=".55"')
                + f'<g class="mv-sway-fast">{P("M0,-58 Q-12,-76 0,-100 Q12,-76 0,-58 Z", "#ffb13b", "none", 0)}</g>', f"translate({x},{y}) scale({s})"))


def mua(n=70, seed=3):
    r = random.Random(seed)
    return "".join(f'<g class="mv-fall">{P(f"M{r.uniform(0,1920):.0f},{r.uniform(0,1000):.0f} l-12,52", "none", "#cfdcea", 3, "opacity=" + chr(34) + ".4" + chr(34))}</g>' for _ in range(n))


# ------------------------------------------------------------------ cận cảnh dùng chung
BLACK, BAC = "#1f1712", "#e4e0d8"
DAM = 'font-family="BVP,Arial" font-weight="800"'

def HV_D(c, k=.76):
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(a*k):02x}" for a in v)


def dau(x, y, s, skin, hc, kieu="short", mat="nham", mieng="thang", rot=0, old=False, moc="", noi=False, tim=False):
    """Đầu người cận cảnh. mat: nham | mo | to | khoc; kieu: short | long | bob | bun (búi tó)."""
    b = ""
    if kieu == "bun":
        b += E(0, -128, 46, 40, hc, INK, 7) + P("M-26,-140 Q0,-116 26,-140", "none", HV_D(hc), 5); kieu = "long0"
    if kieu == "long":
        b += P("M-104,-30 Q-140,120 -120,250 Q0,290 120,250 Q140,120 104,-30 Z", hc, INK, 7)
    if kieu == "bob":
        b += P("M-108,-30 Q-124,70 -92,104 L92,104 Q124,70 108,-30 Z", hc, INK, 7)
    b += E(-97, 10, 17, 25, skin, INK, 6) + E(97, 10, 17, 25, skin, INK, 6) + E(0, 0, 97, 108, skin, INK, 7)
    br = "#8a8378" if old else hc
    if mat == "nham":
        b += P("M-56,10 Q-37,24 -18,10 M18,10 Q37,24 56,10", "none", INK, 7)
    elif mat == "khoc":
        b += P("M-56,16 Q-37,-2 -18,16 M18,16 Q37,-2 56,16", "none", INK, 7) + "".join(f'<g class="mv-glow">{P(f"M{q},28 q-10,34 0,48 q10,-14 0,-48 Z", "#9fd8f7", "#4a90ba", 3)}</g>' for q in (-37, 37))
    else:
        rr = 25 if mat == "to" else 19
        b += "".join(f'<g style="animation:mv-mat 4s linear infinite;transform-box:fill-box;transform-origin:50% 50%">{E(q, 8, rr, rr + 2, "#fff", INK, 5)}<circle cx="{q+6}" cy="10" r="{rr*.45:.0f}" fill="{INK}"/><circle cx="{q+10}" cy="5" r="4" fill="#fff"/></g>' for q in (-37, 37))
    if mat in ("to", "khoc"):
        b += P("M-60,-26 L-22,-40 M22,-40 L60,-26", "none", br, 9)
    else:
        b += P("M-58,-30 L-20,-33 M20,-33 L58,-30", "none", br, 9)
    b += P("M-5,30 q6,10 12,0", "none", HV_D(skin), 5)
    lip = "#6d5a8c" if tim else INK
    m = {"thang": P("M-18,62 Q0,66 18,62", "none", lip, 8 if tim else 6), "buon": P("M-20,68 Q0,52 20,68", "none", lip, 6), "ha": E(0, 64, 20, 22, "#7a2a22", INK, 6), "khoc": P("M-32,78 Q0,38 32,78 Q0,96 -32,78 Z", "#7a2a22", INK, 6), "cuoi": P("M-24,56 Q0,84 24,56", "none", INK, 6)}[mieng]
    b += f'<g {loop("mv-noi", 1)}>{E(0, 64, 20, 20, "#7a2a22", INK, 6)}</g>' if noi else m
    if old:
        b += P("M-40,-56 q40,-10 80,0 M-72,34 q14,8 26,0 M46,34 q14,8 26,0", "none", HV_D(skin), 5)
    b += P({"short": "M-101,4 C-112,-136 112,-136 101,4 L88,-32 Q20,-70 -34,-50 Q-78,-36 -90,-6 Z", "long0": "M-101,4 C-112,-136 112,-136 101,4 L94,-14 Q50,-66 0,-76 Q-50,-66 -94,-14 Z", "long": "M-101,4 C-112,-136 112,-136 101,4 L94,-14 Q50,-66 0,-76 Q-50,-66 -94,-14 Z", "bob": "M-101,4 C-112,-136 112,-136 101,4 L92,-30 L-92,-30 Z"}[kieu], hc, INK, 6)
    return G(b + moc, f"translate({x},{y}) rotate({rot}) scale({s})")


def dau_toc_dai(x, y, s, skin, hc, ao, mat, mieng, **k):
    """Tóc dài xõa hai bên vai, thấy cổ và ngực áo ở giữa (khỏi thành bộ râu)."""
    than = P("M-62,300 L-70,170 Q-30,140 -26,96 L26,96 Q30,140 70,170 L62,300 Z", ao, INK, 5) + P("M-26,90 L-26,132 Q0,166 26,132 L26,90 Z", skin, INK, 4)
    return dau(x, y, s, skin, hc, "long", mat, mieng, **k) + G(than, f"translate({x},{y}) rotate({k.get('rot', 0)}) scale({s})") + dau(x, y, s, skin, hc, "long0", mat, mieng, **k)


def chen(x, y, s=1.0, chao=None, khoi=False):
    b = P("M-120,0 Q-110,96 -46,112 L46,112 Q110,96 120,0 Z", "#e9ecec", INK, 7) + P("M-100,40 q30,16 60,4 M10,48 q30,8 70,-10", "none", "#4a78a8", 6) + R(-46, 108, 92, 16, "#d3d8d8", INK, 6, 5) + E(0, 0, 120, 30, "#cfd5d6", INK, 7)
    if chao:
        b += E(0, 3, 102, 22, chao, "#c9c2ae", 4) + "".join(E(a, d, 9, 4, "#fff", "none", 0) for a, d in [(-50, 0), (-10, 8), (36, -2), (62, 6), (-26, -6)])
    if khoi:
        b += "".join(f'<g class="mv-rise">{P(f"M{a},-20 q-20,-34 0,-64 q20,-30 0,-62", "none", "#e8edf2", 9, "opacity=" + chr(34) + ".45" + chr(34))}</g>' for a in (-40, 10, 50))
    return G(b, f"translate({x},{y}) scale({s})")


def nhang(x, y, s=1.0):
    return G(P("M0,0 L8,-190", "none", "#a8322a", 8) + '<circle class="mv-twinkle" cx="8" cy="-194" r="9" fill="#ff9a3a"/>' + f'<g class="mv-rise">{P("M8,-200 q-26,-50 0,-90 q24,-40 0,-80", "none", "#d6dbe2", 6, "opacity=" + chr(34) + ".5" + chr(34))}</g>', f"translate({x},{y}) scale({s})")


def den_bao(x, y, s=1.0, uid="db", r=330, op=.75):
    """Đèn bão, (x,y) = quai xách."""
    b = P("M-34,60 Q-40,0 0,0 Q40,0 34,60", "none", INK, 7) + R(-26, 46, 52, 18, "#5f7a86", INK, 5, 5) + P("M-30,64 Q-44,110 -28,150 L28,150 Q44,110 30,64 Z", "#fff0b8", INK, 5, 'fill-opacity=".75"') + f'<g class="mv-sway-fast">{P("M0,140 Q-16,112 0,82 Q16,112 0,140 Z", "#ffa52e", "none", 0)}</g>'
    b += P("M-40,62 L-40,152 M40,62 L40,152", "none", "#5f7a86", 6) + R(-40, 148, 80, 34, "#5f7a86", INK, 5, 8)
    return glow(uid, int(x), int(y + 105 * s), int(r), op) + G(b, f"translate({x},{y}) scale({s})")


def nen(uid, c1, c2, gx=.5, gy=.45):
    return f'<radialGradient id="n{uid}" cx="{gx}" cy="{gy}" r=".8"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient><rect width="1920" height="1080" fill="url(#n{uid})"/>'


def van_go(y=0, c="#6b4c33", c2="#523a27"):
    return f'<rect y="{y}" width="1920" height="{1080-y}" fill="{c}"/>' + "".join(P(f"M0,{k} Q700,{k-8} 1200,{k+6} T1920,{k}", "none", c2, 6) for k in range(y + 60, 1080, 96))


def chu(x, y, t, size=54, fill="#3a2a5c", anchor="start", rot=0, kieu='font-family="Times New Roman,serif" font-style="italic" font-weight="700"'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" {kieu} font-size="{size}" fill="{fill}" transform="rotate({rot} {x} {y})">{t}</text>'


lua = lambda x, y, s: G(f'<g class="mv-sway-fast">{P("M-120,40 Q-170,-90 -70,-200 Q-60,-110 -10,-140 Q-30,-280 60,-370 Q50,-210 110,-160 Q130,-200 120,-240 Q200,-90 130,40 Z", "#ff7a2a", INK, 7)}{P("M-70,40 Q-100,-40 -40,-120 Q-20,-60 20,-90 Q20,-160 50,-200 Q60,-90 90,-50 Q110,0 80,40 Z", "#ffd04a", "none", 0)}</g>', f"translate({x},{y}) scale({s})")


def lap(ten, d, o="50% 50%", kieu="ease-in-out", hop=True, alt=False):
    """Hoạt cảnh lặp. hop=True: gốc xoay tính theo hộp của hình; False: theo toạ độ 0,0 của nhóm."""
    return f'style="animation:{ten} {d}s {kieu} infinite{" alternate" if alt else ""};{"transform-box:fill-box;" if hop else ""}transform-origin:{o}"'


def mot_lan(ten, d, tre=.3, o="50% 50%", hop=True):
    """Hoạt cảnh chạy một lần, bắt đầu sau `tre` giây kể từ đầu cảnh."""
    return f'style="animation:{ten} {d}s ease-in-out {T0+tre:.2f}s both;{"transform-box:fill-box;" if hop else ""}transform-origin:{o}"'


def toi(op=.3, c="#05070d"):
    return f'<rect width="1920" height="1080" fill="{c}" opacity="{op}"/>'


def loang(x, y, a, b, c="#000", op=.12, seed=1):
    """Vết ố, vết bẩn mềm trên tường/đất."""
    r = random.Random(seed); return "".join(E(x + r.uniform(-a, a) * .6, y + r.uniform(-b, b) * .6, a * r.uniform(.3, .7), b * r.uniform(.3, .7), c, "none", 0, f'opacity="{op*r.uniform(.5,1):.2f}"') for _ in range(5))


KF2 = """<style>
@keyframes mv-quayt{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes mv-quayn{from{transform:rotate(0deg)}to{transform:rotate(-360deg)}}
@keyframes mv-lac{0%,100%{transform:rotate(-14deg)}50%{transform:rotate(14deg)}}
@keyframes mv-lacnhe{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}
@keyframes mv-tich{0%,8%{transform:rotate(0deg)}10%,100%{transform:rotate(6deg)}}
@keyframes mv-giot{0%{transform:translateY(0);opacity:0}8%{opacity:1}60%{transform:translateY(var(--roi,520px));opacity:1}62%,100%{transform:translateY(var(--roi,520px));opacity:0}}
@keyframes mv-gon{0%,58%{transform:scale(.05);opacity:0}62%{opacity:.9}100%{transform:scale(1);opacity:0}}
@keyframes mv-chan1{0%{transform:translate(-150px,0) rotate(6deg)}25%{transform:translate(0,-86px) rotate(-14deg)}50%{transform:translate(150px,0) rotate(0)}100%{transform:translate(-150px,0) rotate(6deg)}}
@keyframes mv-datlui{from{transform:translateX(0)}to{transform:translateX(-300px)}}
@keyframes mv-toi{0%{transform:translateY(-10px) scale(.2);opacity:0}15%{opacity:1}100%{transform:translateY(560px) scale(2.8);opacity:1}}
@keyframes mv-may{from{transform:translateX(-360px)}to{transform:translateX(420px)}}
@keyframes mv-mocua{0%{transform:scaleX(1)}100%{transform:scaleX(.42)}}
@keyframes mv-dongtu{0%,30%{transform:scale(1)}55%,100%{transform:scale(.42)}}
@keyframes mv-hien{from{opacity:0}to{opacity:1}}
@keyframes mv-bien{from{opacity:1}to{opacity:0}}
@keyframes mv-then{0%{transform:translateX(0)}100%{transform:translateX(-190px)}}
@keyframes mv-ruc{0%,100%{transform:translate(0,0)}20%{transform:translate(-7px,3px)}40%{transform:translate(8px,-4px)}60%{transform:translate(-6px,-3px)}80%{transform:translate(6px,4px)}}
@keyframes mv-buom{0%{transform:translate(0,0)}25%{transform:translate(90px,-56px)}50%{transform:translate(18px,44px)}75%{transform:translate(-96px,-30px)}100%{transform:translate(0,0)}}
@keyframes mv-canh{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.25)}}
@keyframes mv-lat{0%,40%{transform:rotateX(0) translateY(0);opacity:1}100%{transform:translate(120px,620px) rotate(34deg);opacity:0}}
@keyframes mv-bongdi{from{transform:translateX(-900px)}to{transform:translateX(900px)}}
@keyframes mv-keo{from{stroke-dashoffset:1400}to{stroke-dashoffset:0}}
@keyframes mv-duoi{0%,100%{transform:rotate(-10deg)}50%{transform:rotate(16deg)}}
@keyframes mv-hoi{0%,100%{transform:scale(1,1)}50%{transform:scale(1.02,1.05)}}
@keyframes mv-re{0%,30%{transform:rotate(0deg)}75%,100%{transform:rotate(30deg)}}
</style>"""
