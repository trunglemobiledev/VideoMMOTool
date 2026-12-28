# -*- coding: utf-8 -*-
"""Tự tạo tiếng động & âm nền bằng toán (không mẫu thu, không bản quyền) -> assets/sounds/*.ogg + am-thanh.json + nghe-thu.html.
  python -X utf8 tao_am_thanh.py            # tạo tất cả
  python -X utf8 tao_am_thanh.py chuong_xe  # tạo lại một vài tiếng"""
from __future__ import annotations
import json, subprocess, sys, html
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal
KHO = Path(__file__).resolve().parents[1] / "assets" / "sounds"; SR = 44100
rg = np.random.default_rng(12)
T = lambda d: np.arange(int(d * SR)) / SR
on = lambda n: rg.standard_normal(int(n))
bp = lambda x, a, b, o=2: signal.sosfilt(signal.butter(o, [a, min(b, SR * .49)], "band", fs=SR, output="sos"), x)
lp = lambda x, a, o=2: signal.sosfilt(signal.butter(o, a, "low", fs=SR, output="sos"), x)
sin = lambda f, t: np.sin(2 * np.pi * f * t)
S = {}


def tieng(ten, loai, mo_ta, noi=0.):
    def d(f): S[ten] = (f, loai, mo_ta, noi); return f
    return d


def vang(x, d=1.2, w=.25, k=3.2):
    m = int(d * SR); ir = on(m) * np.exp(-np.arange(m) / SR * k * 2.2 / d); ir = lp(ir, 6500); ir /= np.sqrt(np.sum(ir ** 2))
    return np.concatenate([x, np.zeros(m - 1)]) * (1 - w) + signal.fftconvolve(x, ir) * w


def chuong(f, ps, d): t = T(d); return sum(g * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * k) for r, g, k in ps) * np.minimum(1, t / .0012)
def dat(y, b, x, g=1.):
    i = max(0, int(x * SR)); n = min(len(b), len(y) - i)
    if n > 0: y[i:i + n] += b[:n] * g
def nen(d): return np.zeros(int(d * SR))
def bao(d, *pts): t = T(d); return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def troi_(d, f=.5, a=.3): n = int(d * SR); k = int(d * f) + 3; return 1 - a + a * 2 * np.interp(np.linspace(0, k - 1, n), np.arange(k), rg.random(k))


# ---------------------------------------------------------------- xe cộ
R_CH = [(1, 1, 3.4), (1.005, .7, 3.2), (2.76, .5, 7), (5.4, .22, 13), (8.9, .1, 22)]
@tieng("chuong_xe", "tieng", "Chuông xe đạp: reng một cái")
def _(): y = nen(1.2); [dat(y, chuong(2350, R_CH, 1.1), i * .045, .5 + .5 * (i == 0)) for i in range(4)]; return vang(y, .9, .2)
@tieng("chuong_xe_xa", "tieng", "Ba tiếng chuông xe đạp vọng xa trong đêm")
def _():
    y = nen(4.2)
    for a in (0, .95, 1.9): [dat(y, chuong(2350, R_CH, 1.6), a + i * .05, .5 + .5 * (i == 0)) for i in range(3)]
    return vang(lp(y, 3600), 2.6, .72)
@tieng("chuong_xe_ma", "tieng", "Chuông xe đạp trầm, kéo méo, lạnh gáy")
def _(): y = nen(3.6); [dat(y, chuong(880, [(1, 1, 1.2), (1.012, .8, 1.1), (2.7, .5, 2.4), (5.3, .2, 5)], 3.4), i * .09, .8 ** i) for i in range(3)]; return vang(y, 2.8, .55)
@tieng("xich_xe", "tieng", "Xe đạp chạy: xích rè, líp kêu lách tách", .3)
def _():
    d = 6; y = bp(on(d * SR), 1800, 5200) * .05 * (1 + .5 * sin(1.3, T(d)))
    for k in np.arange(0, d, .083): dat(y, bp(on(500), 2600, 9000) * np.exp(-np.arange(500) / 70), k + rg.uniform(-.006, .006), .32 + .2 * rg.random())
    for k in np.arange(.2, d, .77): dat(y, chuong(610, [(1, .5, 40), (2.3, .4, 60)], .1), k, .35)
    return y
@tieng("banh_quay", "tieng", "Bánh xe quay không, líp tách tách chậm dần")
def _():
    d = 5; y = nen(d); x = 0.; g = .035
    while x < d - .1: dat(y, bp(on(600), 1900, 8000) * np.exp(-np.arange(600) / 60), x, .9); x += g; g *= 1.022
    return vang(y, .5, .15)
@tieng("thang_xe", "tieng", "Thắng xe đạp rít")
def _(): d = 1.1; t = T(d); f = 1750 + 260 * np.sin(2 * np.pi * 3 * t) - 500 * t; ph = 2 * np.pi * np.cumsum(f) / SR; return vang((np.sin(ph) + .5 * np.sin(2.02 * ph) + .3 * np.sin(3.1 * ph)) * bao(d, (0, 0), (.06, 1), (.8, .7), (1.1, 0)) * (1 + .5 * sin(38, t)) + .15 * bp(on(len(t)), 900, 5000) * bao(d, (0, 0), (.1, 1), (1.1, 0)), .6, .2)
@tieng("bop_xe_do", "tieng", "Xe đổ xuống đất: khung sắt, nan hoa, chuông")
def _():
    y = nen(1.8); t = T(.4); dat(y, sin(85, t) * np.exp(-t * 16) + .7 * bp(on(len(t)), 200, 3000) * np.exp(-t * 22), 0, 1.2)
    for a, f, g in ((.02, 540, .7), (.09, 910, .5), (.21, 700, .45), (.3, 1300, .3), (.52, 620, .2)): dat(y, chuong(f, [(1, 1, 9), (1.47, .7, 12), (2.6, .5, 18), (4.1, .3, 26)], .8), a, g)
    dat(y, chuong(2350, R_CH, 1.1), .16, .35); return vang(y, .8, .2)
def may(d, f0, f1, ga): t = T(d); f = np.interp(t, np.linspace(0, d, len(f0)), f0) if isinstance(f0, (list, tuple)) else np.full(len(t), f0); ph = np.cumsum(f) / SR; x = signal.sawtooth(2 * np.pi * ph) * .6 + (np.mod(ph, 1) < .16) * 1.4 - .2; return lp(x + .5 * on(len(t)) * (np.mod(ph, 1) < .3), f1) * ga
@tieng("xe_may_qua", "tieng", "Xe máy chạy ngang rồi xa dần")
def _(): d = 5; return vang(may(d, [46, 52, 60, 55, 48, 44], 900, bao(d, (0, .05), (2.0, 1), (2.6, .8), (5, 0))), .8, .15)
@tieng("ba_gac_may", "tieng", "Ba gác máy nổ bình bịch, chạy vội", .3)
def _(): d = 6; return may(d, [22, 24, 23, 25, 24, 22], 620, troi_(d, 2, .15)) + .08 * bp(on(d * SR), 2000, 5000) * (1 + sin(11, T(d)))
@tieng("coi_xe", "tieng", "Còi xe bóp gấp hai tiếng")
def _(): y = nen(1.5); b = lambda d: lp(signal.square(2 * np.pi * 392 * T(d)) + signal.square(2 * np.pi * 494 * T(d)), 2600) * bao(d, (0, 0), (.02, 1), (d - .04, 1), (d, 0)); dat(y, b(.22), 0); dat(y, b(.6), .32); return vang(y, 1.0, .3)
@tieng("va_cham", "tieng", "Cú va xe trong mưa: rầm, kính, sắt lết")
def _():
    y = nen(2.6); t = T(.9); dat(y, (1.6 * sin(48, t) * np.exp(-t * 7) + 1.2 * bp(on(len(t)), 80, 1600) * np.exp(-t * 12)), .0, 1.2)
    for _ in range(26): dat(y, chuong(rg.uniform(1500, 6500), [(1, 1, 30), (1.7, .5, 45)], .2), .05 + rg.exponential(.22), rg.uniform(.05, .3))
    m = T(1.0); dat(y, bp(on(len(m)), 900, 3800) * np.abs(sin(21, m)) * np.exp(-m * 3), .28, .5); return vang(y, 1.6, .3)
# ---------------------------------------------------------------- cửa, nhà, đồ vật
def go1(f=118): t = T(.28); return sin(f, t) * np.exp(-t * 24) + .5 * bp(on(len(t)), 250, 1400) * np.exp(-t * 55)
@tieng("go_cua", "tieng", "Gõ cửa gỗ ba tiếng")
def _(): y = nen(1.5); [dat(y, go1(120 + i * 4), i * .32, 1 - .1 * i) for i in range(3)]; return vang(y, .7, .22)
@tieng("dap_cua", "tieng", "Đập cửa dồn dập")
def _(): y = nen(2.2); [dat(y, go1(88) + .5 * go1(150), x, g) for x, g in ((0, 1), (.2, .8), (.4, 1), (.62, .9), (.95, 1.1), (1.15, .9), (1.36, 1.2))]; return vang(y, .9, .25)
@tieng("cai_then", "tieng", "Then cửa gỗ trượt rồi chạm cạch")
def _(): d = .55; t = T(d); y = nen(1.1); dat(y, bp(on(len(t)), 300, 2200) * (.4 + .6 * np.abs(sin(17, t))) * bao(d, (0, 0), (.08, 1), (.5, .8), (.55, 0)), 0, .5); dat(y, go1(210), .54, 1.1); return vang(y, .5, .2)
@tieng("chia_khoa", "tieng", "Chùm chìa khóa lách cách")
def _(): y = nen(1.3); [dat(y, chuong(rg.uniform(2600, 5200), [(1, 1, 26), (1.53, .6, 34), (2.4, .3, 50)], .25), rg.uniform(0, .95), rg.uniform(.25, .8)) for _ in range(17)]; return vang(y, .4, .12)
@tieng("bua_sat", "tieng", "Búa gõ sắt ba nhát")
def _(): y = nen(2.0); [dat(y, chuong(760, [(1, 1, 10), (1.51, .8, 13), (2.27, .6, 17), (3.9, .5, 26), (6.1, .3, 40)], .9) + .8 * np.pad(go1(200), (0, int(.9 * SR) - len(go1(200)))), i * .48) for i in range(3)]; return vang(y, .8, .2)
@tieng("roi_do_sat", "tieng", "Cờ lê rớt xuống nền xi măng")
def _(): y = nen(1.6); [dat(y, chuong(1180 + 90 * i, [(1, 1, 12), (1.72, .7, 16), (2.93, .5, 24), (4.6, .3, 36)], .7), x, g) for i, (x, g) in enumerate(((0, 1), (.17, .6), (.29, .4), (.37, .28), (.43, .18)))]; return vang(y, .7, .2)
@tieng("chen_vo", "tieng", "Chén kiểu rớt bể")
def _():
    y = nen(1.5); t = T(.12); dat(y, bp(on(len(t)), 900, 9000) * np.exp(-t * 40), 0, 1.3)
    for _ in range(38): dat(y, chuong(rg.uniform(2400, 8600), [(1, 1, 24), (1.63, .5, 34)], .3), rg.exponential(.17), rg.uniform(.08, .45))
    return vang(y, .5, .15)
@tieng("muong_chen", "tieng", "Muỗng chạm chén, so đũa")
def _(): y = nen(1.6); [dat(y, chuong(f, [(1, 1, 15), (2.7, .4, 24)], .4), x, g) for x, f, g in ((0, 3100, .7), (.3, 3350, .5), (.72, 2950, .8), (1.0, 3400, .4))]; return vang(y, .4, .15)
@tieng("rot_nuoc", "tieng", "Rót nước vô ly")
def _():
    d = 2.6; y = .25 * bp(on(d * SR), 500, 3000) * bao(d, (0, 0), (.15, 1), (2.3, 1), (2.6, 0))
    for x in np.sort(rg.uniform(0, 2.4, 150)): m = T(.06); f = 420 + 330 * x + rg.uniform(-120, 160); dat(y, np.sin(2 * np.pi * (f * m + 2600 * m ** 2)) * np.exp(-m * 60), x, rg.uniform(.15, .6))
    return y
@tieng("giot_nuoc", "tieng", "Nước nhỏ giọt, vang", .2)
def _(): y = nen(6); m = T(.13); [dat(y, np.sin(2 * np.pi * (f * m + 3300 * m ** 2)) * np.exp(-m * 34), x, g) for x, f, g in ((.2, 780, 1), (1.55, 860, .7), (2.7, 720, .9), (4.2, 900, .6), (5.1, 790, .85))]; return vang(y, 1.7, .5)[:6 * SR]
@tieng("dong_ho", "tieng", "Đồng hồ treo tường tích tắc", .05)
def _(): y = nen(8); [dat(y, bp(on(900), 1500 if i % 2 else 2100, 7000) * np.exp(-np.arange(900) / 90) + np.pad(chuong(3300 if i % 2 else 4100, [(1, .3, 90)], .02), (0, 900 - int(.02 * SR))), i * .5) for i in range(16)]; return vang(y, .3, .12)[:8 * SR]
@tieng("dong_ho_go", "tieng", "Đồng hồ quả lắc đổ năm tiếng")
def _(): y = nen(8.5); [dat(y, chuong(311, [(1, 1, 1.3), (2.02, .7, 1.9), (2.99, .55, 2.7), (4.17, .35, 4), (5.43, .2, 7)], 3.4), i * 1.3) for i in range(5)]; return vang(y, 1.8, .3)
@tieng("cong_tac", "tieng", "Bật công tắc đèn")
def _(): y = nen(.4); dat(y, bp(on(500), 1500, 9000) * np.exp(-np.arange(500) / 50), .02, 1); dat(y, bp(on(500), 900, 6000) * np.exp(-np.arange(500) / 70), .055, .6); return vang(y, .3, .12)
@tieng("den_chop", "tieng", "Bóng đèn chập chờn, rè điện")
def _(): d = 2.4; t = T(d); g = (np.interp(t * 19, np.arange(60), rg.random(60)) > .5) * 1.; g = lp(g, 90); return (signal.sawtooth(2 * np.pi * 100 * t) * .4 + bp(on(len(t)), 2500, 9000) * .5) * g * bao(d, (0, 0), (.1, 1), (2.1, 1), (2.4, 0))
@tieng("lat_giay", "tieng", "Lật trang vở")
def _(): d = .7; t = T(d); return bp(on(len(t)), 1400, 9000) * (np.exp(-((t - .16) / .09) ** 2) + .8 * np.exp(-((t - .42) / .06) ** 2)) * (.5 + .5 * np.abs(sin(33, t)))
@tieng("viet_but", "tieng", "Ngòi bút sột soạt trên giấy", .1)
def _(): d = 4; t = T(d); return bp(on(len(t)), 2200, 7000) * np.clip(sin(4.1, t) + .6 * sin(6.7, t + .3), 0, None) * troi_(d, 3, .4)
@tieng("cao_son", "tieng", "Cạo sơn trên khung sắt: rẹt, rẹt")
def _(): y = nen(2.4); [dat(y, bp(on(.34 * SR), 1700, 6800) * bao(.34, (0, 0), (.05, 1), (.25, .8), (.34, 0)) * (1 + .6 * sin(140, T(.34))), i * .55, 1 - .1 * i) for i in range(4)]; return vang(y, .4, .12)
@tieng("mo_quet", "tieng", "Quẹt diêm bén lửa")
def _(): d = 1.3; t = T(d); return bp(on(len(t)), 1500, 9500) * bao(d, (0, 0), (.02, .7), (.12, .5), (.16, 1), (.4, .5), (1.3, 0)) + .4 * lp(on(len(t)), 500) * bao(d, (0, 0), (.15, 0), (.25, 1), (1.3, 0))
@tieng("ton_do", "tieng", "Tấm tôn đổ loảng xoảng")
def _(): t = T(1.6); y = bp(on(len(t)), 300, 5000) * np.exp(-t * 5) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 13 * t * np.exp(-t * .5)))); return vang(y + sum(.35 * sin(f, t) * np.exp(-t * 4.5) for f in (213, 341, 577, 911, 1403)) + 1.2 * sin(70, t) * np.exp(-t * 14), 1.1, .25)
# ---------------------------------------------------------------- bước chân
def buoc(f, lo, hi, k, n, g): 
    y = nen(n * g + .5)
    for i in range(n): t = T(.2); dat(y, sin(f, t) * np.exp(-t * 34) * .8 + bp(on(len(t)), lo, hi) * np.exp(-t * k), i * g + rg.uniform(-.015, .015), rg.uniform(.75, 1)); t2 = T(.12); dat(y, bp(on(len(t2)), lo * 1.4, hi) * np.exp(-t2 * k * 1.3), i * g + .11, .3)
    return vang(y, .4, .12)
@tieng("buoc_dat", "tieng", "Bước chân dép trên đường đất, sỏi", .1)
def _(): return buoc(75, 500, 4200, 30, 7, .56)
@tieng("buoc_go", "tieng", "Bước chân trên sàn gỗ, chậm", .1)
def _(): return buoc(105, 180, 1300, 40, 6, .72)
@tieng("chay_dat", "tieng", "Chạy gấp trên đất", .05)
def _(): return buoc(82, 500, 4600, 34, 14, .27)
@tieng("buoc_nuoc", "tieng", "Bước chân lội vũng nước mưa", .1)
def _():
    y = nen(4.4)
    for i in range(6): t = T(.42); dat(y, bp(on(len(t)), 500, 5200) * bao(.42, (0, 0), (.03, 1), (.14, .45), (.42, 0)), i * .68, rg.uniform(.7, 1)); m = T(.07); [dat(y, np.sin(2 * np.pi * (rg.uniform(500, 1200) * m + 2500 * m * m)) * np.exp(-m * 50), i * .68 + rg.uniform(.1, .35), .3) for _ in range(4)]
    return y
# ---------------------------------------------------------------- vật, thiên nhiên
def formant(f0, fs, d, rung=5): t = T(d); f = np.interp(t, np.linspace(0, d, len(f0)), f0) * (1 + .012 * sin(rung, t)); src = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) + .12 * on(len(t)); return sum(g * bp(src, c - w, c + w) for c, w, g in fs)
@tieng("cho_tru", "tieng", "Chó tru dài trong đêm")
def _(): d = 3.6; return vang(formant([300, 430, 560, 575, 560, 520, 410, 320], [(560, 120, 1), (1150, 180, .5), (2500, 300, .12)], d, 4.6) * bao(d, (0, 0), (.35, .8), (1.2, 1), (2.8, .7), (3.6, 0)), 2.4, .5)
@tieng("cho_sua", "tieng", "Chó sủa ba tiếng xa")
def _():
    y = nen(2.2)
    for x in (0, .42, 1.05): dat(y, formant([330, 480, 300, 210], [(650, 200, 1), (1500, 300, .7), (2800, 500, .3)], .2, 0) * bao(.2, (0, 0), (.02, 1), (.1, .7), (.2, 0)), x)
    return vang(y, 1.6, .4)
@tieng("cu_keu", "tieng", "Chim cú rúc: cú… cú")
def _(): y = nen(3.4); b = lambda d, f: (sin(f, T(d)) + .25 * sin(2 * f, T(d)) + .1 * bp(on(d * SR), 300, 800)) * bao(d, (0, 0), (.08, 1), (d * .7, .8), (d, 0)); dat(y, b(.34, 372), 0, .8); dat(y, b(.8, 350), .62); dat(y, b(.34, 372), 2.2, .5); return vang(y, 2.2, .5)
@tieng("ga_gay", "tieng", "Gà gáy sáng")
def _(): d = 2.2; return vang(formant([430, 620, 560, 760, 900, 930, 880, 700, 460], [(1100, 260, 1), (2100, 400, .8), (3500, 600, .35)], d, 9) * bao(d, (0, 0), (.06, .8), (.2, .25), (.26, .9), (.42, .3), (.5, 1), (1.5, .9), (2.2, 0)), 1.4, .3)
@tieng("ech_nhai", "tieng", "Ếch nhái kêu sau mưa", 1.)
def _():
    d = 10; y = nen(d)
    for f, g, a, l in ((210, .62, 1, 24), (290, .47, .6, 30), (1450, .33, .22, 46), (175, 1.1, .8, 18)):
        x = rg.uniform(0, .5)
        while x < d - .4: t = T(.26); dat(y, signal.sawtooth(2 * np.pi * f * t) * (.5 + .5 * signal.square(2 * np.pi * l * t)) * bao(.26, (0, 0), (.03, 1), (.18, .8), (.26, 0)), x, a * rg.uniform(.6, 1)); x += g * rg.uniform(.85, 1.3)
    return vang(bp(y, 150, 3500), 1.0, .35)[:d * SR]
@tieng("muoi_vo_ve", "tieng", "Muỗi vo ve sát tai")
def _(): d = 3; t = T(d); f = 620 + 45 * sin(.8, t) + 20 * sin(3.1, t); return lp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR), 3800) * (.15 + .85 * np.exp(-((t - 1.4) / .6) ** 2))
@tieng("la_xao_xac", "tieng", "Tán lá me xào xạc theo gió", 1.)
def _(): d = 8; return bp(on(d * SR), 1300, 6500) * troi_(d, 1.1, .5) ** 2 + .3 * bp(on(d * SR), 200, 800) * troi_(d, .6, .4)
@tieng("gio_rit", "tieng", "Gió rít qua khe cửa", 1.)
def _():
    d = 9; t = T(d); y = 0
    for f, w in ((520, 1), (780, .6), (1240, .3)): m = f * (1 + .18 * (troi_(d, .7, .5) - 1)); y = y + w * np.sin(2 * np.pi * np.cumsum(m) / SR) * lp(np.abs(on(len(t))), 9) * troi_(d, .8, .5) ** 2
    return y * .8 + .35 * bp(on(len(t)), 250, 1500) * troi_(d, .6, .5)
@tieng("mua_mai_ton", "tieng", "Mưa đổ lộp độp trên mái tôn", 1.)
def _():
    d = 10; y = .5 * bp(on(d * SR), 500, 7500) * troi_(d, .5, .12)
    for x in rg.uniform(0, d - .1, 900): m = int(rg.uniform(.012, .035) * SR); dat(y, np.sin(2 * np.pi * rg.uniform(480, 1700) * np.arange(m) / SR) * np.exp(-np.arange(m) / m * 5), x, rg.uniform(.2, 1.1))
    return y
@tieng("lua_chay", "tieng", "Lửa cháy lép bép", 1.)
def _():
    d = 8; y = bp(on(d * SR), 90, 700) * troi_(d, 3, .3) * .5
    for _ in range(80): m = rg.integers(200, 1500); dat(y, bp(on(m), 1200, 7000) * np.exp(-np.arange(m) / m * 7), rg.uniform(0, d - .1), rg.uniform(.5, 2.2))
    return y
@tieng("khong_khi_pho", "tieng", "Phố thị xã ban ngày: xe xa, chim sẻ", 1.)
def _():
    d = 12; y = .5 * lp(on(d * SR), 380) * troi_(d, .4, .4)
    for _ in range(34): x = rg.uniform(0, d - .4); t = T(rg.uniform(.05, .1)); f = rg.uniform(3300, 5200); dat(y, np.sin(2 * np.pi * (f * t + rg.choice([-9000, 9000]) * t * t)) * np.sin(np.pi * t / t[-1]), x, rg.uniform(.03, .12))
    for x in (2.2, 7.6): dat(y, may(3, [40, 48, 44], 500, bao(3, (0, 0), (1.4, 1), (3, 0))), x, .35)
    return y
@tieng("cho_dong", "tieng", "Chợ đông rì rầm, rao hàng xa (không thành lời)", 1.)
def _():
    d = 12; y = .12 * bp(on(d * SR), 200, 2500)
    for _ in range(95): l = rg.uniform(.12, .5); f = rg.choice([125, 150, 210, 250]) * rg.uniform(.9, 1.15); c = rg.uniform(380, 800); dat(y, formant([f, f * rg.uniform(.85, 1.25), f], [(c, 110, 1), (c * 2.4, 220, .5), (2700, 400, .12)], l, 0) * np.sin(np.pi * T(l) / l), rg.uniform(0, d - .6), rg.uniform(.15, .6))
    return vang(y, .9, .4)[:d * SR]
# ---------------------------------------------------------------- căng thẳng, chuyển cảnh
@tieng("vut_qua", "tieng", "Vút: chuyển cảnh nhanh")
def _(): d = .55; t = T(d); return sum(bp(on(len(t)), f, f * 2.2) * np.exp(-((t - .1 - k * .07) / .09) ** 2) for k, f in enumerate((400, 900, 1900, 3600)))
@tieng("hut_nguoc", "tieng", "Hút ngược dồn vô rồi tắt phụp, đặt trước cú sốc")
def _(): d = 1.9; t = T(d); y = (bp(on(len(t)), 300, 5000) * .5 + .6 * sin(220, t) + .4 * sin(233, t) + .3 * sin(466, t)) * (t / d) ** 3.4; return y * bao(d, (0, 1), (d - .02, 1), (d, 0))
@tieng("tram_sut", "tieng", "Trầm sụt: hẫng chân, tim rớt")
def _(): d = 2.6; t = T(d); return np.sin(2 * np.pi * np.cumsum(28 + 92 * np.exp(-t * 2.2)) / SR) * np.minimum(1, t / .01) * np.exp(-t * 1.5)
@tieng("dan_rit", "tieng", "Dây đàn rít chói, lệch tông")
def _(): d = 2.4; t = T(d); y = sum(signal.sawtooth(2 * np.pi * np.cumsum(f * (1 + .006 * sin(6.3 + k * .4, t) + .03 * t)) / SR) for k, f in enumerate((987, 1046, 1109, 1480))); return vang(bp(y, 700, 6500) * bao(d, (0, 0), (.05, 1), (.5, .65), (2.0, .9), (2.4, 0)) * (.8 + .2 * sin(13, t)), 1.4, .3)
@tieng("dan_day_cang", "nhac", "Dây trầm rung giữ căng, chờ chuyện xảy ra", 1.5)
def _():
    d = 26; t = T(d); y = 0
    for k, f in enumerate((55, 58.3, 82.4, 110.6)): y = y + signal.sawtooth(2 * np.pi * np.cumsum(f * (1 + .003 * sin(.23 + k * .07, t))) / SR + k) * (.6 + .4 * sin(.11 + .05 * k, t))
    return lp(y, 420) * (.82 + .18 * sin(7.5, t)) + .1 * bp(on(len(t)), 2500, 6000) * troi_(d, .4, .5)
@tieng("dan_tranh_buon", "nhac", "Đàn dây gảy thưa, điệu buồn miền Tây", 2.)
def _():
    d = 32; y = nen(d); ns = [294, 330, 392, 440, 494, 588]; x = .4
    while x < d - 3:
        f = rg.choice(ns); n = int(2.6 * SR); L = int(SR / f); b = rg.uniform(-1, 1, L); o = np.empty(n)
        o = signal.lfilter([1], np.concatenate([[1], np.zeros(L - 1), [-.4975, -.4975]]), np.concatenate([b, np.zeros(n - L)]))
        t = np.arange(n) / SR; o = np.interp(np.arange(n) + 14 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t * 2), np.arange(n), o); dat(y, o * np.exp(-t * .7), x, rg.uniform(.5, 1)); x += rg.choice([.55, 1.1, 1.65, 2.2])
    return vang(y, 2.4, .35)[:d * SR]
@tieng("tieng_u_tai", "tieng", "Ù tai sau cú sốc")
def _(): d = 4; t = T(d); return (sin(3150, t) + .5 * sin(3162, t) + .5 * lp(on(len(t)), 260)) * bao(d, (0, 0), (.15, 1), (1.5, .7), (4, 0))
@tieng("mo_tung", "tieng", "Mõ gỗ gõ đều", .1)
def _(): y = nen(5.6); [dat(y, chuong(560, [(1, 1, 24), (1.9, .4, 40), (2.8, .2, 60)], .3), i * .7) for i in range(8)]; return vang(y, .9, .25)[:int(5.6 * SR)]
@tieng("trong_cung", "tieng", "Trống cúng dồn", .1)
def _(): y = nen(6.3); b = lambda: (lambda t: np.sin(2 * np.pi * (78 * t + 1.6 * (1 - np.exp(-t * 30)))) * np.exp(-t * 8) + .25 * bp(on(len(t)), 200, 900) * np.exp(-t * 45))(T(.6)); [dat(y, b(), i * 1.56 + x, g) for i in range(4) for x, g in ((0, 1), (.39, .6), (.78, .8), (1.17, .55))]; return y

# ---------------------------------------------------------------- đợt 2: ong, nước, đám đông, trẻ con, trống
@tieng("ong_ro", "tieng", "Bầy ong kêu ù ù", 1.)
def _():
    d = 8; t = T(d); y = nen(d)
    for k in range(26): f = rg.uniform(165, 265); y += signal.sawtooth(2 * np.pi * np.cumsum(f * (1 + .035 * (troi_(d, 2.5, .9) - 1) + .01 * sin(rg.uniform(4, 9), t))) / SR + k) * troi_(d, 1.2, .8) * rg.uniform(.3, 1)
    return bp(y, 150, 2600) + .06 * bp(on(len(t)), 900, 4200) * np.abs(y / np.abs(y).max())
@tieng("nuoc_ro", "tieng", "Nước vỗ mạn xuồng, chèo khua", .8)
def _():
    d = 8; y = .16 * lp(on(d * SR), 700) * troi_(d, .7, .7)
    for x in (.3, 2.2, 4.1, 6.0): L = 1.1; dat(y, bp(on(L * SR), 260, 2400) * bao(L, (0, 0), (.18, 1), (.5, .5), (1.1, 0)), x, .8); [dat(y, (lambda m, f: np.sin(2 * np.pi * (f * m + 1900 * m * m)) * np.exp(-m * 34))(T(.1), rg.uniform(380, 900)), x + .5 + rg.uniform(0, .7), .35) for _ in range(5)]
    return y
@tieng("roi_nuoc", "tieng", "Rơi tùm xuống nước")
def _():
    y = nen(2.2); L = 1.3; dat(y, bp(on(L * SR), 180, 4200) * bao(L, (0, 0), (.02, 1), (.2, .55), (1.3, 0)), .02); t = T(.4); dat(y, np.sin(2 * np.pi * (120 * t - 90 * t * t)) * np.exp(-t * 9), 0, 1.1)
    [dat(y, (lambda m, f: np.sin(2 * np.pi * (f * m + 2600 * m * m)) * np.exp(-m * 40))(T(.09), rg.uniform(300, 1100)), rg.uniform(.3, 1.8), rg.uniform(.15, .45)) for _ in range(22)]; return vang(y, .7, .18)
def tay1(): n = int(.07 * SR); return bp(on(n), rg.uniform(700, 1300), rg.uniform(2600, 5200)) * np.exp(-np.arange(n) / SR * rg.uniform(55, 95))
@tieng("vo_tay", "tieng", "Cả rạp vỗ tay", .6)
def _():
    d = 6; y = nen(d)
    for k in range(46):
        x = rg.uniform(0, .25); g = rg.uniform(.2, 1)
        while x < d: dat(y, tay1(), x, g * rg.uniform(.6, 1)); x += rg.uniform(.17, .27)
    return vang(y, 1.5, .35)[:d * SR]
@tieng("vo_tay_mot", "tieng", "Một người vỗ tay chậm trong rạp trống")
def _(): y = nen(4.6); [dat(y, tay1() * 1.0, x, 1) for x in (0, .75, 1.5, 2.25, 3.0, 3.75)]; return vang(y, 2.6, .5)
@tieng("be_khoc", "tieng", "Em bé khóc oe oe")
def _():
    y = nen(4.4)
    for x, L in ((0, .8), (1.05, .95), (2.25, .75), (3.2, .9)): dat(y, formant([380, 470, 520, 500, 430, 360], [(1050, 260, 1), (2700, 420, .7), (3900, 600, .25)], L, 7) * bao(L, (0, 0), (.07, .9), (.35, 1), (L * .8, .7), (L, 0)), x)
    return vang(y, .9, .2)
@tieng("be_cuoi", "tieng", "Con nít cười khúc khích, vọng xa")
def _():
    y = nen(3.2)
    for i, x in enumerate((0, .19, .37, .55, .74, 1.3, 1.48, 1.66, 1.85)): dat(y, formant([560, 690, 520], [(950, 260, 1), (2900, 500, .5)], .14, 0) * bao(.14, (0, 0), (.02, 1), (.14, 0)), x, 1 - .05 * i)
    return vang(y, 2.4, .55)
@tieng("coi_pha", "tieng", "Còi phà hụ dài")
def _(): d = 3.4; t = T(d); y = sum(g * signal.sawtooth(2 * np.pi * f * t) for f, g in ((131, 1), (165, .7), (196, .4))); return vang(lp(y, 1100) * bao(d, (0, 0), (.15, 1), (2.8, .95), (3.4, 0)), 2.8, .4)
@tieng("may_pha", "tieng", "Máy phà nổ trầm đều", .8)
def _(): d = 8; t = T(d); return may(d, [15.5, 16, 15.7, 16.2], 420, troi_(d, .5, .12)) + .12 * lp(on(d * SR), 900) * troi_(d, .6, .5)
@tieng("trong_ngo", "nhac", "Trống dồn đua ghe ngo", .1)
def _(): y = nen(8); b = lambda f, k: (lambda t: np.sin(2 * np.pi * (f * t + 1.8 * (1 - np.exp(-t * 34)))) * np.exp(-t * k) + .3 * bp(on(len(t)), 250, 1500) * np.exp(-t * 50))(T(.4)); [dat(y, b(f, k), i * .8 + x, g) for i in range(10) for x, f, k, g in ((0, 92, 9, 1), (.2, 150, 14, .5), (.4, 118, 11, .8), (.6, 150, 14, .55), (.7, 150, 16, .35))]; return y
@tieng("tu_huyt", "tieng", "Tu huýt thổi nhịp")
def _(): y = nen(2.4); b = lambda L: bp(signal.sawtooth(2 * np.pi * np.cumsum(2850 + 120 * signal.square(2 * np.pi * 32 * T(L))) / SR), 2200, 6800) * bao(L, (0, 0), (.02, 1), (L - .03, 1), (L, 0)); dat(y, b(.22), 0); dat(y, b(.22), .42); dat(y, b(.7), .84); return vang(y, .9, .2)
@tieng("mai_cheo", "tieng", "Hàng mái chèo cùng bổ xuống nước", .1)
def _():
    y = nen(4.8)
    for i in range(6): L = .5; dat(y, bp(on(L * SR), 200, 3200) * bao(L, (0, 0), (.03, 1), (.16, .5), (.5, 0)), i * .8, 1); t = T(.2); dat(y, sin(88, t) * np.exp(-t * 18), i * .8, .7)
    return vang(y, .5, .12)[:int(4.8 * SR)]
KEM = [(0, 988), (.28, 1175), (.56, 1319), (.98, 1175), (1.26, 988), (1.68, 880), (1.96, 988), (2.52, 784)]
@tieng("chuong_kem", "tieng", "Chuông xe kem leng keng, điệu tự đặt")
def _(): y = nen(4.6); [dat(y, chuong(f * 1.5, [(1, 1, 5), (2.76, .35, 9), (5.4, .15, 16)], 1.6), x, 1) for x, f in KEM]; return vang(y, 1.0, .25)
@tieng("chuong_kem_ma", "tieng", "Chuông xe kem chậm, chùng, lạc giọng")
def _(): y = nen(8.4); [dat(y, chuong(f * .97 * (1 - .018 * i), [(1, 1, 2.4), (1.013, .7, 2.3), (2.76, .3, 6), (5.4, .1, 12)], 3), x * 1.75, 1) for i, (x, f) in enumerate(KEM)]; return vang(y, 3.2, .55)
@tieng("xao_bai", "tieng", "Xào bài, chia bài")
def _(): y = nen(3.4); [dat(y, bp(on(700), 1800, 9000) * np.exp(-np.arange(700) / 130), x, rg.uniform(.4, .9)) for x in np.concatenate([np.linspace(0, .7, 34), np.linspace(.9, 1.6, 34), np.arange(2.0, 3.2, .16)])]; return vang(y, .3, .12)
@tieng("dap_bai", "tieng", "Đập lá bài xuống chiếu")
def _(): y = nen(.8); t = T(.3); dat(y, bp(on(len(t)), 500, 6000) * np.exp(-t * 60) + .9 * sin(140, t) * np.exp(-t * 28), .01); return vang(y, .5, .15)
@tieng("ca_nha_xi_xao", "tieng", "Đám đông xì xào nhỏ", 1.)
def _():
    d = 8; y = nen(d)
    for k in range(60): L = rg.uniform(.12, .3); f = rg.uniform(110, 240); dat(y, formant([f, f * 1.15, f * .9], [(rg.uniform(400, 800), 160, 1), (rg.uniform(1100, 2000), 300, .4)], L, 0) * bao(L, (0, 0), (.04, 1), (L, 0)), rg.uniform(0, d - .4), rg.uniform(.2, .8))
    return vang(lp(y, 2400), 1.6, .5)[:d * SR]
@tieng("ghe_go", "tieng", "Ghế gỗ xếp bật cái cộp", .1)
def _(): y = nen(1.0); [dat(y, go1(210) + .4 * bp(on(int(.28 * SR)), 900, 3500) * np.exp(-T(.28) * 45), x, g) for x, g in ((.02, 1), (.12, .4))]; return vang(y, 1.6, .35)
@tieng("rang_lan", "tieng", "Vật nhỏ lăn trên mái tôn rồi rớt")
def _():
    y = nen(2.4); x, g = .02, .34
    while g > .035: dat(y, chuong(rg.uniform(1500, 2100), [(1, 1, 26), (1.7, .5, 34)], .16), x, .4 + g); x += g; g *= .82
    return vang(y, .7, .2)
@tieng("gio_vai", "tieng", "Áo quần phơi phần phật trong gió", .6)
def _():
    d = 6; y = nen(d); x = 0
    while x < d - .3: L = rg.uniform(.08, .2); dat(y, bp(on(L * SR), 180, 1700) * bao(L, (0, 0), (.02, 1), (L, 0)), x, rg.uniform(.3, 1)); x += rg.uniform(.07, .32)
    return y + .2 * bp(on(d * SR), 200, 900) * troi_(d, .5, .6)


def main():
    chon = [a for a in sys.argv[1:] if a in S] or list(S); j = KHO / "am-thanh.json"; D = json.loads(j.read_text(encoding="utf-8")); A = D["am_thanh"]
    for ten in chon:
        f, loai, mo, noi = S[ten]; y = np.asarray(f(), float); y -= y.mean(); m = int(.004 * SR); y[:m] *= np.linspace(0, 1, m); y[-m * 4:] *= np.linspace(1, 0, m * 4) if not noi else 1
        y *= .84 / np.abs(y).max(); w = KHO / (ten + ".tmp.wav"); sf.write(w, y, SR)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(w), "-c:a", "libvorbis", "-q:a", "4", str(KHO / (ten + ".ogg"))], check=True); w.unlink()
        e = np.sqrt(signal.fftconvolve(y ** 2, np.ones(2205) / 2205, "same").clip(0))
        A[ten] = {"file": ten + ".ogg", "loai": loai, "mo_ta": mo, "thoi_luong": round(len(y) / SR, 2), "dinh": round(int(np.argmax(e)) / SR, 2), "noi_vong": noi, "giay_phep": "Tự tạo", "tac_gia": "VideoMMO (tao_am_thanh.py)", "tieu_de_goc": "", "trang_goc": "", "file_goc": ""}
    j.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
    h = '<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Nghe thử âm thanh</title><style>body{font:16px system-ui;margin:24px;background:#14171f;color:#eee}td,th{padding:6px 12px 6px 0;text-align:left;border-bottom:1px solid #333}a{color:#ffd54f}code{color:#ffd98a}audio{height:32px}</style><h1>Nghe thử âm thanh</h1><p>Tiếng tải về đều là CC0, còn lại là tự tạo. Tên màu vàng là giá trị dùng trong <code>sfx=</code>, <code>amb=</code> hoặc <code>"type"</code>.</p>'
    for tit, dk in (("Nhạc nền và âm nền", lambda a: a["loai"] == "nhac"), ("Hiệu ứng tải về (CC0)", lambda a: a["loai"] != "nhac" and a["giay_phep"] != "Tự tạo"), ("Hiệu ứng tự tạo", lambda a: a["loai"] != "nhac" and a["giay_phep"] == "Tự tạo")):
        h += f"<h2>{tit}</h2><table><tr><th>Tên<th>Mô tả<th>Dài<th>Nghe<th>Tác giả</tr>" + "".join(f'<tr><td><code>{k}</code><td>{html.escape(a["mo_ta"])}<td>{a["thoi_luong"]:.0f} s<td><audio controls preload="none" src="{a["file"]}"></audio><td>' + (f'<a href="{a["trang_goc"]}">{html.escape(a["tac_gia"])}</a>' if a["trang_goc"] else "tự tạo") + "</tr>" for k, a in A.items() if dk(a)) + "</table>"
    (KHO / "nghe-thu.html").write_text(h, encoding="utf-8"); print(len(chon), "tieng;", len(A), "trong kho")


if __name__ == "__main__":
    main()
