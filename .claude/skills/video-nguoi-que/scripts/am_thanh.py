"""Âm thanh cho video người que: hiệu ứng, tiếng nền bối cảnh và nhạc nền, tất cả tự tổng hợp (không bản quyền)."""
from __future__ import annotations

import numpy as np
from scipy import signal

SR = 48000
_c: dict = {}


def _t(d): return np.arange(int(d * SR)) / SR
def _n(d, seed=1): return np.random.default_rng(seed).standard_normal(int(d * SR))
def _bp(x, lo, hi): return signal.sosfilt(signal.butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
def _lp(x, f): return signal.sosfilt(signal.butter(2, f, "low", fs=SR, output="sos"), x)
def _hp(x, f): return signal.sosfilt(signal.butter(2, f, "high", fs=SR, output="sos"), x)
def _norm(x): return x / (np.abs(x).max() + 1e-9)
def _sweep(f0, f1, d, p=1.0): k = np.linspace(0, 1, int(d * SR)) ** p; return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * k) / SR)
def _pan(m, a=0.0, b=0.0):  # mono -> stereo, lia từ a sang b (-1..1)
    k = (np.linspace(a, b, len(m)) + 1) * np.pi / 4
    return np.stack([m * np.cos(k), m * np.sin(k)], 1) * 1.35


def _tone(f, d, dec=6.0, harm=(1, .35, .12)):
    t = _t(d); return sum(a * np.sin(2 * np.pi * f * (i + 1) * t) for i, a in enumerate(harm)) * np.exp(-t * dec) * np.minimum(1, t * 400)


def _whoosh(d=.5, lo=300, hi=3200, seed=1, a=-.8, b=.8):
    n = _n(d, seed); k = np.linspace(0, 1, len(n)); env = np.sin(np.pi * k ** .75) ** 2; out = np.zeros_like(n)
    for i, (l, h) in enumerate([(lo, lo * 2.2), (lo * 1.8, hi * .6), (hi * .5, hi)]):
        out += _bp(n, l, h) * np.exp(-((k - .28 - .22 * i) ** 2) / .05)
    return _pan(_norm(out * env), a, b)


def _place(parts, d):
    y = np.zeros(int(d * SR))
    for at, x in parts:
        i = int(at * SR); x = x[:len(y) - i]; y[i:i + len(x)] += x
    return y


def _ex(d, k): return np.exp(-_t(d) * k)


def _keu(f, d, lo=700, hi=3400, amp=1.0):  # một âm gà kêu: răng cưa theo cao độ f (danh sách mốc), lọc cho ra tiếng cổ họng
    n = int(d * SR); k = np.linspace(0, 1, n); p = np.interp(k, np.linspace(0, 1, len(f)), f) * (1 + .012 * np.sin(2 * np.pi * 27 * k * d))
    x = signal.sawtooth(2 * np.pi * np.cumsum(p) / SR); y = _bp(x, lo, hi) + .35 * _bp(x, 300, 900) + .06 * _bp(_n(d, 77), 1500, 5000)
    return _norm(y * np.minimum(1, k * d * 45) * np.minimum(1, (1 - k) * d * 18)) * amp


SFX = {
    "chip": lambda: _pan(_place([(a, _sweep(f, f * .66, .085, .7) * np.hanning(int(.085 * SR))) for a, f in ((0, 4700), (.15, 4950), (.36, 4600), (.5, 5000))], .65)),
    "cuc": lambda: _pan(_place([(a, _keu([430, 330, 240], d, 350, 1700, g)) for a, d, g in ((0, .08, .8), (.2, .08, .8), (.4, .16, 1))], .65)),
    "gay": lambda: _pan(_place([(0, _keu([430, 560, 540], .17, amp=.7)), (.22, _keu([600, 690, 660], .17, amp=.85)), (.44, _keu([690, 860, 820], .26, amp=1)), (.76, _keu([800, 880, 850, 700, 480], .85, amp=.95))], 1.7)),
    "nut": lambda: _pan(_place([(a, _bp(_n(.05, 60 + i), 1500, 7500) * _ex(.05, 85) * g) for i, (a, g) in enumerate(((0, 1), (.05, .6), (.12, .9), (.2, .5), (.24, .8)))], .32)),
    "vut": lambda: _whoosh(.45, seed=2), "vut_nhe": lambda: _whoosh(.6, 200, 1500, 3, .6, -.6) * .7, "vut_nhanh": lambda: _whoosh(.26, 500, 5200, 4, -1, 1),
    "bung": lambda: _pan(_sweep(280, 900, .11, .6) * _ex(.11, 18)), "bup": lambda: _pan(_sweep(620, 190, .16, .5) * _ex(.16, 14)),
    "ding": lambda: _pan(_tone(1568, 1.1, 4.5, (1, .4, .2)) + .5 * _tone(2093, 1.1, 5)), "dung": lambda: _pan(_place([(0, _tone(988, .5, 7)), (.11, _tone(1319, .8, 5))], .95)),
    "sai": lambda: _pan(np.sign(np.sin(2 * np.pi * 138 * _t(.42))) * .5 * np.where((_t(.42) % .21) < .16, 1, 0)), "bip": lambda: _pan(np.sin(2 * np.pi * 1850 * _t(.09)) * np.hanning(int(.09 * SR))),
    "thit": lambda: _pan(_sweep(170, 42, .38, .4) * _ex(.38, 9) + _lp(_n(.38, 5), 900) * _ex(.38, 38) * .8), "rung": lambda: _pan(_sweep(95, 30, .9, .4) * _ex(.9, 4) + _lp(_n(.9, 6), 240) * _ex(.9, 5) * 2),
    "tach": lambda: _pan(_bp(_n(.05, 7), 1800, 6000) * _ex(.05, 90)), "dong_dau": lambda: _pan(_lp(_n(.2, 8), 1400) * _ex(.2, 32) * 2 + _sweep(140, 60, .2) * _ex(.2, 20)),
    "giay": lambda: _pan(sum(np.pad(_hp(_n(.07, 20 + i), 2200) * np.hanning(int(.07 * SR)) * (.5 + .5 * (i % 2)), (int(i * .06 * SR), int((7 - i) * .06 * SR)))[:int(.5 * SR)] for i in range(7)), -.2, .2),
    "tien": lambda: _pan(_place([(0, _bp(_n(.08, 9), 1500, 5000) * _ex(.08, 40)), (.1, _tone(1976, .9, 5, (1, .6, .4))), (.17, _tone(2637, .85, 5, (1, .5, .3)))], 1.05)),
    "dong_ho": lambda: _pan(_place([(0, _tone(2400, .05, 90)), (.5, _tone(1800, .05, 90)), (1.0, _tone(2400, .05, 90)), (1.5, _tone(1800, .05, 90))], 1.8)),
    "dem_so": lambda: _pan(_place([(i * .055, _tone(1500 + i * 14, .035, 80)) for i in range(26)], 1.55)), "len_giong": lambda: _pan((_sweep(180, 1100, 1.4, 1.8) * .35 + _bp(_n(1.4, 10), 500, 5000) * .7) * np.linspace(0, 1, int(1.4 * SR)) ** 2.4),
    "bong": lambda: _pan(np.sin(2 * np.pi * np.cumsum(230 + 120 * np.exp(-_t(.5) * 7) * np.sin(2 * np.pi * 15 * _t(.5))) / SR) * _ex(.5, 7)), "that_bai": lambda: _pan(_place([(i * .3, signal.sawtooth(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 6 * _t(.34 if i < 3 else .9)))) / SR) * np.hanning(int((.34 if i < 3 else .9) * SR)) ** .5 * .5) for i, f in enumerate([311, 294, 277, 262])], 1.85)),
    "chien_thang": lambda: _pan(_place([(i * .11, _tone(f, .9 if i == 3 else .3, 3.4 if i == 3 else 7, (1, .5, .33, .2))) for i, f in enumerate([523, 659, 784, 1047])], 1.3)), "buoc_chan": lambda: _pan(_place([(i * .27, _lp(_n(.07, 30 + i), 750) * _ex(.07, 45)) for i in range(4)], .95)),
    "go_phim": lambda: _pan(_place([(a, _bp(_n(.03, 40 + i), 1400, 6500) * _ex(.03, 120)) for i, a in enumerate([0, .11, .19, .33, .41, .52, .66, .74])], .85)), "chup": lambda: _pan(_place([(0, _bp(_n(.05, 11), 1200, 7000) * _ex(.05, 70)), (.09, _bp(_n(.07, 12), 800, 5000) * _ex(.07, 50))], .2)),
    "tim": lambda: _pan(_place([(k + j, _sweep(75, 42, .16) * _ex(.16, 16) * g) for k in (0, .85) for j, g in ((0, 1), (.24, .7))], 1.6)), "ong": lambda: _pan(_place([(i * .35, np.abs(np.sin(2 * np.pi * 22 * _t(.24))) * np.sin(2 * np.pi * 165 * _t(.24))) for i in range(2)], .7)),
    "chuong": lambda: _pan(_place([(0, _tone(784, .9, 4)), (.38, _tone(622, 1.2, 3.2))], 1.7)), "phep": lambda: _pan(_place([(i * .05, _tone(1047 * 2 ** (n / 12), .5, 8)) for i, n in enumerate([0, 4, 7, 12, 16, 19, 24])], .95), -.6, .6), "a_ha": lambda: _pan(_place([(0, _tone(880, .18, 10)), (.09, _tone(1175, .18, 10)), (.18, _tone(1760, .9, 5))], 1.1)),
    "xe": lambda: _pan(_lp(signal.sawtooth(2 * np.pi * np.cumsum(82 + 26 * np.sin(np.pi * np.linspace(0, 1, int(1.6 * SR)))) / SR) + _n(1.6, 13) * .5, 700) * np.hanning(int(1.6 * SR)), -1, 1), "mua": lambda: _pan(_hp(_n(3, 14), 900) * np.hanning(int(3 * SR)) ** .4 * .5), "dien": lambda: _pan(_bp(np.sign(np.sin(2 * np.pi * 100 * _t(.4))) * _n(.4, 15), 700, 6000) * (_n(.4, 16) > -.3)),
    "vo_tay": lambda: _pan(sum(np.pad(_bp(_n(.03, 100 + i), 900, 4200) * _ex(.03, 110), (int(((i * .0137) % 1.6) * SR), int(1.7 * SR)))[:int(1.7 * SR)] for i in range(150)) * np.hanning(int(1.7 * SR)) ** .4),
}
ALIAS = {"whoosh": "vut", "pop": "bung", "wrong": "sai", "cash": "tien", "tick": "dong_ho", "thud": "thit", "boom": "rung", "riser": "len_giong", "fail": "that_bai", "win": "chien_thang"}


def sfx(name):
    name = ALIAS.get(name, name)
    if name not in _c:
        _c[name] = _norm(SFX[name]()) * .9
    return _c[name]


def ambience(kind, d, seed=0):
    """Tiếng nền theo bối cảnh, rất khẽ."""
    if d <= 0: return np.zeros((0, 2))
    d2 = max(d, .6); a, b = _n(d2, seed + 1), _n(d2, seed + 2); t = _t(d2)
    def st(lo, hi, g=1.0): return np.stack([_bp(a, lo, hi), _bp(b, lo, hi)], 1) * g
    if kind == "dong": x = st(250, 1400) * (1 + .5 * np.sin(2 * np.pi * .7 * t) * np.sin(2 * np.pi * 1.9 * t))[:, None] + st(60, 200, .8)
    elif kind == "pho": x = st(60, 420, 1.6) * (1 + .4 * np.sin(2 * np.pi * .23 * t))[:, None] + st(1500, 4000, .12)
    elif kind == "thien_nhien":
        x = st(300, 2200, .5) * (1 + .4 * np.sin(2 * np.pi * .3 * t))[:, None]; r = np.random.default_rng(seed)
        for _ in range(int(d2 / 1.1) + 1):
            at = int(r.random() * max(1, len(t) - SR // 3)); c = np.sin(2 * np.pi * np.cumsum(3300 + 700 * np.sin(2 * np.pi * 21 * _t(.22))) / SR) * np.hanning(int(.22 * SR)) * .35; c = c[:len(t) - at]; x[at:at + len(c), r.integers(2)] += c
    elif kind == "dem": x = st(100, 500, .5) + (np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 26 * t) > .2) * (np.sin(2 * np.pi * .9 * t) > -.2) * .12)[:, None]
    elif kind == "may": x = st(70, 300, 1.4) + (np.sin(2 * np.pi * 100 * t) * .25 + np.sin(2 * np.pi * 50 * t) * .3)[:, None]
    else: x = st(80, 420) + st(900, 2600, .1)
    return (x / (np.sqrt((x ** 2).mean()) + 1e-9))[:int(d * SR)]


AMB = {"sieu_thi": "dong", "ke_hang": "dong", "thu_ngan": "dong", "san_bay": "dong", "quan_an": "dong", "ngan_hang": "dong", "duong_pho": "pho", "cong_vien": "thien_nhien", "dong_que": "thien_nhien", "bien": "thien_nhien", "phong_ngu": "dem", "vu_tru": "may", "nha_may": "may", "tau_xe": "may", "thang_may": "may"}

MOODS = {  # nhịp, bậc hợp âm (nửa cung so với gốc), giai điệu gảy
    "to_mo": (104, 57, [[0, 3, 7], [8, 12, 15], [5, 8, 12], [7, 11, 14]], [1, 0, 1, 1, 0, 1, 0, 1]), "vui": (118, 60, [[0, 4, 7], [9, 12, 16], [5, 9, 12], [7, 11, 14]], [1, 0, 1, 1, 0, 1, 1, 0]),
    "am": (84, 58, [[0, 4, 7], [7, 11, 14], [9, 12, 16], [5, 9, 12]], [1, 0, 1, 0, 1, 0, 1, 0]), "cang": (96, 50, [[0, 3, 7], [0, 3, 8], [1, 5, 8], [0, 3, 7]], [1, 1, 0, 1, 1, 0, 1, 0]),
}


def music(mood, d):
    """Nhạc nền gảy nhẹ (pizzicato + bè trầm), lặp có biến tấu theo từng 4 ô nhịp."""
    bpm, root, chords, pat = MOODS[mood]; e = 60 / bpm / 2; L = int(d * SR) + SR * 2; y = np.zeros((L, 2)); r = np.random.default_rng(4); cache = {}
    def note(m, k, dur):
        if (m, k) not in cache:
            f = 440 * 2 ** ((m - 69) / 12); t = _t(dur); cache[(m, k)] = {"p": _tone(f, dur, 7.5, (1, .42, .2, .06)), "b": np.sin(2 * np.pi * f * t) * np.exp(-t * 2.4) * np.minimum(1, t * 120), "s": (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * 1.003 * t)) * np.hanning(len(t))}[k]
        return cache[(m, k)]
    def add(x, at, g, p):
        i = int(at * SR); x = x[:max(0, L - i)]; y[i:i + len(x), 0] += x * g * (1 - p); y[i:i + len(x), 1] += x * g * (1 + p)
    bars = int(d / (e * 8)) + 1
    for b in range(bars):
        ch = chords[b % 4]; t0 = b * e * 8; sec = (b // 4) % 4
        for k in (0, 4): add(note(root - 12 + ch[0] - (12 if ch[0] > 7 else 0), "b", .9), t0 + k * e, .5, 0)
        for m in ch: add(note(root + m, "s", e * 8.6), t0 - .1 if t0 > .1 else 0, .055, .3 * (m % 3 - 1))
        if sec == 3 and b % 4 < 2: continue  # chừa khoảng thở
        for k in range(8):
            if pat[(k + (b % 2) * 2) % 8]: add(note(root + 12 + ch[int(r.integers(3))] + (12 if sec == 2 and k % 4 == 3 else 0), "p", .7), t0 + k * e + r.random() * .006, .2 + .08 * (k % 4 == 0), .35 * (r.random() * 2 - 1))
        if sec in (1, 2):
            for k in (2, 6): add(_bp(_n(.05, k), 3000, 8000) * _ex(.05, 90), t0 + k * e, .05, .2)
    y = y[:int(d * SR)]; return y / (np.sqrt((y ** 2).mean()) + 1e-9)
