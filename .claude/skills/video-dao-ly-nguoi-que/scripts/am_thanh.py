"""Nhạc nền piano và tiếng động tự tổng hợp (không dùng file mẫu nên không vướng bản quyền)."""
from __future__ import annotations

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
_kho: dict = {}


def _r(seed):
    return np.random.default_rng(seed)


def _loc(x, f, kieu, bac=2):
    return sosfilt(butter(bac, f, kieu, fs=SR, output="sos"), x)


def _quet(n, f0, f1, seed, q=0.6):
    """Tiếng gió: nhiễu qua các dải lọc trượt từ f0 tới f1."""
    x, out, k = _r(seed).standard_normal(n), np.zeros(n), 8
    pos = np.linspace(0, k - 1, n)
    for i in range(k):
        f = f0 * (f1 / f0) ** (i / (k - 1))
        w = np.clip(1 - np.abs(pos - i), 0, 1)
        out += _loc(x, [f * (1 - q * 0.5), min(f * (1 + q), SR * 0.45)], "bandpass") * w
    return out / (np.abs(out).max() + 1e-9)


def tieng(ten: str) -> np.ndarray:
    if ten in _kho:
        return _kho[ten]

    def t(d):
        return np.arange(int(d * SR)) / SR
    if ten in ("luot", "vut", "vut_manh"):
        d = {"luot": 0.26, "vut": 0.42, "vut_manh": 0.62}[ten]
        x = t(d)
        y = _quet(len(x), 700, 3800, 3) * np.sin(np.pi * x / d) ** 1.7 * {"luot": 0.5, "vut": 0.75, "vut_manh": 0.95}[ten]
    elif ten == "pop":
        x = t(0.12)
        y = np.sin(2 * np.pi * np.cumsum(330 + 620 * np.clip(x / 0.05, 0, 1)) / SR) * np.exp(-x * 42) * 0.7
    elif ten == "xu":
        x = t(0.7)
        y = sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x * k) for f, a, k in [(2093, .4, 9), (3136, .34, 8), (4699, .2, 12), (6270, .12, 16)])
        z = np.zeros_like(y)
        j = int(0.075 * SR)
        z[j:] = y[:-j]
        y = y * 0.55 + z * 0.8
    elif ten == "xu_roi":
        y = np.zeros(int(1.5 * SR))
        g = _r(5)
        for _ in range(13):
            c, a = tieng("xu")[: int(0.4 * SR)], int(g.random() * 1.0 * SR)
            y[a:a + len(c)] += c * (0.25 + 0.4 * g.random())
    elif ten in ("dap", "dap_manh"):
        d = 0.35 if ten == "dap" else 0.9
        x = t(d)
        y = np.sin(2 * np.pi * np.cumsum(48 + 95 * np.exp(-x * 22)) / SR) * np.exp(-x * (13 if ten == "dap" else 5)) * 0.95
        y += _loc(_r(9).standard_normal(len(x)), 1500, "lowpass") * np.exp(-x * 55) * 0.35
    elif ten == "dang":                                   # tiếng dâng trước câu chốt
        x = t(1.6)
        y = _quet(len(x), 250, 5200, 8, 0.8) * (x / 1.6) ** 2.6 * 0.8
    elif ten == "chuong":
        x = t(2.2)
        y = sum(a * np.sin(2 * np.pi * 523.25 * m * x) * np.exp(-x * k) for m, a, k in [(1, .5, 2.2), (2.76, .25, 3.6), (5.4, .12, 6), (.5, .2, 1.8)])
    elif ten == "tich_tac":
        y = np.zeros(int(2.0 * SR))
        for i in range(4):
            x = t(0.05)
            c = (np.sin(2 * np.pi * (2500 if i % 2 else 1900) * x) + _r(i).standard_normal(len(x)) * .4) * np.exp(-x * 150) * .55
            a = int(i * 0.5 * SR)
            y[a:a + len(c)] += c
    elif ten == "tim_dap":
        y = np.zeros(int(1.7 * SR))
        for a in (0, .22, .85, 1.07):
            x = t(0.22)
            c = np.sin(2 * np.pi * np.cumsum(42 + 38 * np.exp(-x * 30)) / SR) * np.exp(-x * 17)
            i = int(a * SR)
            y[i:i + len(c)] += c * (0.9 if a in (0, .85) else .6)
    elif ten == "gay":                                    # xích/đồ vỡ
        x = t(0.7)
        y = sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x * k) for f, a, k in [(1370, .3, 14), (2210, .3, 18), (3530, .25, 22), (5120, .15, 30)])
        y += _loc(_r(4).standard_normal(len(x)), 2000, "highpass") * np.exp(-x * 30) * .5
    elif ten == "giay":
        x = t(0.34)
        y = _loc(_r(6).standard_normal(len(x)), 2300, "highpass") * np.abs(np.sin(x * 47)) * np.sin(np.pi * x / .34) * .4
    elif ten == "buoc":
        y = np.zeros(int(1.5 * SR))
        for i in range(4):
            x = t(0.1)
            c = _loc(_r(i + 20).standard_normal(len(x)), 480, "lowpass") * np.exp(-x * 45) * 1.5
            a = int(i * .37 * SR)
            y[a:a + len(c)] += c
    elif ten == "cua":
        x = t(0.9)
        y = np.sin(2 * np.pi * np.cumsum(210 + 60 * np.sin(x * 9) + 40 * x) / SR) * np.sin(np.pi * np.clip(x / .7, 0, 1)) * .16
        y = _loc(np.sign(y) * np.abs(y) ** .6, 1700, "lowpass") * .7
        k = int(.7 * SR)
        y[k:] += tieng("dap")[: len(y) - k] * .5
    elif ten == "mua":
        x = t(4.0)
        y = _loc(_r(12).standard_normal(len(x)), [500, 7000], "bandpass") * .16 * np.clip(np.minimum(x / .5, (4 - x) / 1.2), 0, 1)
    elif ten == "sam":
        x = t(2.6)
        y = _loc(_r(13).standard_normal(len(x)), 130, "lowpass", 3) * np.exp(-x * 1.5) * np.clip(x / .05, 0, 1) * 3.4
    elif ten == "vo_tay":
        y = np.zeros(int(1.8 * SR))
        g = _r(15)
        for _ in range(95):
            c = _loc(g.standard_normal(int(.03 * SR)), [900, 4200], "bandpass") * np.exp(-np.arange(int(.03 * SR)) / SR * 130)
            a = int(g.random() * 1.6 * SR)
            y[a:a + len(c)] += c * (.2 + .3 * g.random())
        y *= np.linspace(1, .25, len(y))
    elif ten == "sang":                                   # lấp lánh, hy vọng
        y = np.zeros(int(1.4 * SR))
        for i, f in enumerate((1047, 1319, 1568, 2093, 2637)):
            x = t(.7)
            a = int(i * .085 * SR)
            y[a:a + len(x)] += np.sin(2 * np.pi * f * x) * np.exp(-x * 7) * .22
    else:
        raise KeyError(ten)
    y = np.asarray(y, dtype=np.float32)
    m = float(np.abs(y).max())
    _kho[ten] = y / m * 0.9 if m > .9 else y
    return _kho[ten]


TEN_TIENG = ["luot", "vut", "vut_manh", "pop", "xu", "xu_roi", "dap", "dap_manh", "dang", "chuong", "tich_tac", "tim_dap", "gay", "giay", "buoc", "cua", "mua", "sam", "vo_tay", "sang"]

# mỗi sắc thái: vòng hợp âm (nốt MIDI) và nhịp
SAC_THAI = {
    "suy_tu": (62, [(57, 60, 64), (53, 57, 60), (48, 55, 64), (55, 59, 62)]),       # Am F C G
    "buon": (54, [(50, 57, 65), (46, 53, 62), (53, 57, 60), (48, 55, 64)]),         # Dm Bb F C
    "hy_vong": (70, [(48, 55, 64), (55, 59, 62), (57, 60, 64), (53, 57, 60)]),      # C G Am F
    "cang": (58, [(57, 60, 64), (57, 60, 65), (56, 59, 64), (57, 60, 64)]),         # Am F/A E/G# Am
}


def _not(m, d, v):
    f, x = 440 * 2 ** ((m - 69) / 12), np.arange(int(d * SR)) / SR
    y = sum((v ** (i * .35)) / (i + 1) ** 1.75 * np.sin(2 * np.pi * f * (i + 1) * (1 + .00035 * (i + 1) ** 2) * x) * np.exp(-x * (.9 + .55 * i + f / 900)) for i in range(6))
    return y * np.clip(x / .006, 0, 1) * np.clip((d - x) / .12, 0, 1) * v


def nhac(giay: float, sac_thai: str = "suy_tu", seed: int = 1) -> np.ndarray:
    """Nhạc stereo dài đúng `giay`: piano mềm + nền dây mỏng, có vang."""
    bpm, vong = SAC_THAI.get(sac_thai, SAC_THAI["suy_tu"])
    g, phach = _r(seed), 60 / bpm
    o_nhip, n_nhip = 4 * phach, 16
    L = int(n_nhip * o_nhip * SR)
    duoi = int(5 * SR)
    x = np.zeros((L + duoi, 2))

    def dat(t0, y, pan):
        i = int(max(0, t0) * SR)
        y = y[: len(x) - i]
        x[i:i + len(y), 0] += y * np.sqrt(.5 - pan / 2)
        x[i:i + len(y), 1] += y * np.sqrt(.5 + pan / 2)
    for b in range(n_nhip):
        ch, t0 = vong[b % 4], b * o_nhip
        dat(t0, _not(ch[0] - 12, 4.5, .55), -.15)
        mau = [0, 1, 2, 1, 2, 1, 2, 1] if b % 2 == 0 else [0, 2, 1, 2, 1, 2, 1, 2]
        for k, j in enumerate(mau):
            if k and g.random() < .16:
                continue
            dat(t0 + k * phach / 2 + g.normal(0, .008), _not(ch[j] + (12 if k > 3 and g.random() < .3 else 0), 2.6, .3 + .12 * g.random()), (j - 1) * .3)
        if b % 2 == 1 or b >= 8:                          # giai điệu thưa
            for k in g.choice([0, 1, 1.5, 2, 3], 2, replace=False):
                dat(t0 + k * phach, _not(int(g.choice(ch)) + 12, 3.2, .42), .2)
        tt = np.arange(int((o_nhip + 1.5) * SR)) / SR     # nền dây
        e = np.clip(tt / 1.3, 0, 1) * np.clip((tt[-1] - tt) / 1.5, 0, 1)
        for q, m in enumerate(ch):
            f = 440 * 2 ** ((m - 69) / 12)
            dat(t0, sum(np.sin(2 * np.pi * f * dd * tt + q) + .35 * np.sin(4 * np.pi * f * dd * tt) for dd in (.997, 1.003)) * e * .022, (q - 1) * .5)
    tr = np.arange(int(2.6 * SR)) / SR
    ra = np.zeros_like(x)
    for c in (0, 1):
        ir = _loc(_r(40 + c).standard_normal(len(tr)) * np.exp(-tr * 2.6), 3800, "lowpass")
        ra[:, c] = fftconvolve(x[:, c], ir / np.sqrt((ir ** 2).sum()))[: len(x)]
    x = x * .75 + ra * .4
    x[:duoi] += x[L:L + duoi]                             # nối vòng không hở
    x = x[:L]
    x = np.stack([_loc(x[:, c], 5200, "lowpass", 1) for c in (0, 1)], 1)
    n = int(giay * SR)
    y = np.tile(x, (n // L + 1, 1))[:n]
    y /= np.sqrt((y ** 2).mean()) + 1e-9
    v = np.clip(np.minimum(np.arange(n) / SR / .8, (n - np.arange(n)) / SR / 2.5), 0, 1)
    return (y * v[:, None]).astype(np.float32)
