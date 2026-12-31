"""Tiếng động và nhạc nền tự sinh bằng công thức (không vướng bản quyền), lồng dưới lời đọc."""
import json
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt

SR = 44100


def loc(x, a, b=None):
    return sosfilt(butter(2, [a, b] if b else a, 'band' if b else 'low', fs=SR, output='sos'), x)


def T(d): return np.arange(int(d * SR)) / SR
def quet(t, f0, f1, k=1): f = f0 + (f1 - f0) * (t / t[-1]) ** k; return np.sin(2 * np.pi * np.cumsum(f) / SR)


def tieng(ten, r):
    n = lambda d: r.standard_normal(int(d * SR))
    if ten in ('vut', 'vut_len'):
        t = T(.34); z = n(.34); e = np.sin(np.pi * (t / t[-1]) ** .7) ** 2; m = np.linspace(0, 1, len(t)) if ten == 'vut_len' else np.sin(np.pi * t / t[-1])
        return (loc(z, 300, 1400) * (1 - m) + loc(z, 1200, 6000) * m) * e * 1.5
    if ten == 'bup': t = T(.11); return quet(t, 380, 980, .6) * np.exp(-t * 34) * np.minimum(1, t * 900)
    if ten == 'bung': t = T(.42); return np.sin(2 * np.pi * (170 * t + 46 * np.sin(2 * np.pi * 11 * t) / 11 + 210 * t * t)) * np.exp(-t * 8) * .8
    if ten == 'rot': t = T(.34); return quet(t, 1500, 420) * np.sin(np.pi * t / t[-1]) ** .5 * .32
    if ten == 'tuot': t = T(.42); return quet(t, 1250, 190, .8) * np.sin(np.pi * t / t[-1]) ** .6 * .36
    if ten == 'cham': t = T(.3); return quet(t, 150, 44, .5) * np.exp(-t * 15) * 1.2 + loc(n(.3), 900) * np.exp(-t * 48) * .9
    if ten == 'ting': t = T(.9); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((2093, .5, 6), (4186, .22, 9), (6271, .1, 13))) * np.minimum(1, t * 700)
    if ten == 'chuong': t = T(1.1); return sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1760, .5), (2640, .3), (3520, .16))) * np.exp(-t * 3) * (np.sin(2 * np.pi * 15 * t) > -.2) * .8
    if ten == 'sang': t = T(.8); return sum(np.sin(2 * np.pi * f * t + i) * .13 for i, f in enumerate((1047, 1319, 1568, 2093, 2637))) * np.sin(np.pi * np.minimum(1, t / .8)) ** .6
    if ten == 'tach': t = T(.13); z = n(.13); return loc(z, 1800, 9000) * (np.exp(-t * 90) + .7 * np.exp(-np.abs(t - .07) * 190)) * 1.4
    if ten == 'cach': t = T(.06); return (np.sin(2 * np.pi * 2100 * t) * .5 + n(.06) * .4) * np.exp(-t * 110)
    if ten == 'tich': t = T(.05); return np.sin(2 * np.pi * 3100 * t) * np.exp(-t * 130) * .6
    if ten == 'soat': t = T(.3); return loc(n(.3), 1500, 7000) * np.sin(np.pi * t / t[-1]) ** 1.4 * (.7 + .3 * np.sin(2 * np.pi * 22 * t))
    if ten == 'bop': t = T(.22); return quet(t, 320, 70, .5) * np.exp(-t * 20) + loc(n(.22), 700, 5000) * np.exp(-t * 60) * .8
    if ten == 'bong': t = T(.2); return quet(t, 500, 1700, 1.6) * np.sin(np.pi * t / t[-1]) ** .8 * .55
    if ten == 'phao': t = T(.7); return n(.7) * np.exp(-t * 60) + loc(n(.7), 3000, 9000) * np.exp(-t * 6) * (r.random(len(t)) > .985) * 5
    if ten == 'phun': t = T(.8); return loc(n(.8), 200, 2600) * np.sin(np.pi * np.minimum(1, t / .8) ** .5) * 1.3
    if ten == 'soi': t = T(1.3); return (loc(n(1.3), 300, 1800) * .5 + quet(t, 1300, 2500, .7) * .22) * np.minimum(1, t * 2) * np.minimum(1, (1.3 - t) * 8)
    if ten == 'rot_nuoc': t = T(.9); return loc(n(.9), 500, 3200) * np.sin(np.pi * t / t[-1]) ** .4 * (.6 + .4 * np.sin(2 * np.pi * 17 * t) * np.sin(2 * np.pi * 7 * t)) * .9
    if ten == 'ngay': t = T(1.25); return loc(sum(np.sin(2 * np.pi * k * 68 * t + .6 * np.sin(2 * np.pi * 24 * t)) / k for k in range(1, 12)) + n(1.25) * .5, 120, 1300) * np.sin(np.pi * t / t[-1]) ** 1.3 * .9
    if ten == 'be': t = T(.5); return loc(np.sign(np.sin(2 * np.pi * (330 * t + 3 * np.sin(2 * np.pi * 9 * t)))), 500, 2600) * np.sin(np.pi * t / t[-1]) ** .5 * .5
    if ten == 'dien': t = T(.45); return loc(np.sign(np.sin(2 * np.pi * 120 * t)) * (r.random(len(t)) > .4), 900, 6000) * np.sin(np.pi * t / t[-1]) * .7
    if ten == 'hut': t = T(.5); return quet(t, 700, 180, .7) * np.sin(np.pi * t / t[-1]) * .4
    if ten == 'coi': t = T(.55); return np.sin(2 * np.pi * (2650 * t + 5 * np.sin(2 * np.pi * 31 * t))) * (.65 + .35 * np.sin(2 * np.pi * 31 * t)) * np.minimum(1, t * 60) * np.minimum(1, (.55 - t) * 25) * .6
    if ten == 'xoet': t = T(.42); f = 900 + 800 * np.sin(2 * np.pi * 5.2 * t); return (loc(n(.42), 700, 5000) * .8 + np.sin(2 * np.pi * np.cumsum(f) / SR) * .35) * np.abs(np.sin(2 * np.pi * 5.2 * t)) ** .5 * np.minimum(1, (.42 - t) * 14)
    if ten == 'tua': t = T(.7); return (quet(t, 700, 2600) * .3 + loc(n(.7), 1500, 6000) * .35) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 19 * t))) * np.minimum(1, t * 30) * np.minimum(1, (.7 - t) * 12)
    if ten == 'ta_da':
        o = np.zeros(int(1.1 * SR))
        for i, (d, c) in enumerate(((0, (523, 659, 784)), (.16, (659, 784, 1047)))):
            t = T(.16 if i == 0 else .9); y = sum(loc(np.sign(np.sin(2 * np.pi * f * t)), 2600) for f in c) * np.exp(-t * (6 if i == 0 else 3)) * np.minimum(1, t * 200) * .2; k = int(d * SR); o[k:k + len(y)] += y
        return o
    if ten == 'hut_hang': # kèn tụt hơi
        o = []
        for i, f in enumerate((392, 370, 349, 311)): t = T(.24 if i < 3 else .7); o.append(loc(np.sign(np.sin(2 * np.pi * f * t + 1.6 * np.sin(2 * np.pi * 6 * t))), 1500) * np.sin(np.pi * np.minimum(1, t / t[-1])) ** .4 * .4)
        return np.concatenate(o)
    raise SystemExit(f'Không có tiếng "{ten}"')


TEN = 'vut vut_len bup bung rot tuot cham ting chuong sang tach cach tich soat bop bong phao phun soi rot_nuoc ngay be dien hut ta_da hut_hang coi xoet tua'.split()


def day(f, d, sang=.5, r=None):  # dây gảy
    n = int(SR / f); b = r.uniform(-1, 1, n); b = np.convolve(b, np.ones(3) / 3, 'same'); o = np.zeros(int(d * SR)); L = len(o); k = 0
    while k < L:
        m = min(n, L - k); o[k:k + m] = b[:m]; b = .994 * (sang * b + (1 - sang) * np.roll(b, 1)); k += n
    return o * np.exp(-T(d)[:L] * 3.2)


def nhac(dai, bpm, r):
    """Nền tinh nghịch: dây gảy, trầm nhún, lắc nhẹ. Đủ vui mà không lấn lời."""
    o = np.zeros(int((dai + 3) * SR)); p = 60 / bpm; hz = lambda m: 440 * 2 ** ((m - 69) / 12); kho = {}
    def dan(m, d, t, v):
        k = (m, d)
        if k not in kho: kho[k] = day(hz(m), d, .5, r)
        i = int(t * SR); y = kho[k]; j = min(len(y), len(o) - i)
        if j > 0: o[i:i + j] += y[:j] * v
    V = [(48, (64, 67, 72)), (45, (60, 64, 69)), (50, (62, 65, 69)), (43, (62, 67, 71))]; ga = [(0, 76), (.75, 74), (1.5, 72), (2.5, 74), (3, 76), (3.5, 79)], [(0, 81), (1, 79), (1.5, 76), (2.5, 74), (3.25, 72)], [(.5, 74), (1, 77), (1.5, 81), (2.5, 79), (3, 77)], [(0, 74), (.75, 71), (1.5, 67), (2.5, 71), (3, 74)]
    t = 0; o_ = 0
    while t < dai + 1:
        b, ch = V[o_ % 4]
        for k, m in ((0, b), (2, b + 7)): dan(m, .8, t + k * p, .9)
        for k in (1, 3):
            for m in ch: dan(m, .35, t + k * p, .30)
        if (o_ // 4) % 2 == 0 or o_ % 2:
            for k, m in ga[o_ % 4]: dan(m, .5, t + k * p, .42)
        for k in range(8):
            i = int((t + k * p / 2) * SR); y = loc(r.standard_normal(int(.045 * SR)), 5000, 11000) * np.exp(-T(.045) * 80); o[i:i + len(y)] += y[:max(0, len(o) - i)] * (.11 if k % 2 else .05)
        t += 4 * p; o_ += 1
    return loc(o[:int(dai * SR)], 7500)


def tron(da, info, sk, ra):
    phim, m = info['phim'], info['moc']; r = np.random.default_rng(7); n = int(sk['tong'] * SR) + 1; loi = np.zeros(n); hu = np.zeros(n)
    for c in sk['canh']:
        q = m.get(c['id'])
        if not q or not q.get('_x'): continue
        x, s = q['_x']; x = resample_poly(x, SR, s) if s != SR else x; x = x * min(.13 / max(np.sqrt((x[np.abs(x) > .02] ** 2).mean()), .01), .9 / np.abs(x).max()); i = int((c['bat_dau'] + c['lead']) * SR); k = min(len(x), n - i); loi[i:i + k] += x[:k]
    kho, cuoi = {}, {}
    for t, l, to in sk['sk']:
        if t - cuoi.get(l, -9) < .09: continue     # hai tiếng giống nhau dồn cục thì bỏ bớt
        cuoi[l] = t
        if l not in kho:
            f = da / 'tieng-dong' / (l + '.wav')
            if f.exists(): y, s = sf.read(f); y = y if y.ndim == 1 else y.mean(1); y = resample_poly(y, SR, s) if s != SR else y
            else: y = tieng(l, r)
            y = y / max(np.abs(y).max(), 1e-6); kho[l] = y
        y = kho[l] * to * .30; i = int(max(0, t) * SR); k = min(len(y), n - i); hu[i:i + k] += y[:k]
    N = phim.get('nhac', {'to': .5}); nen = np.zeros(n)
    if N:
        if N.get('tep'): y, s = sf.read(da / N['tep']); y = y if y.ndim == 1 else y.mean(1); y = resample_poly(y, SR, s) if s != SR else y; nen = np.resize(y, n)
        else: y = nhac(sk['tong'], N.get('bpm', 112), r); nen[:len(y)] = y[:n]
        nen = nen / max(np.sqrt((nen ** 2).mean()), 1e-6) * .055 * N.get('to', .5) * 2
        k = int(.05 * SR); e = np.sqrt(np.convolve(loi ** 2, np.ones(k) / k, 'same')); g = 1 - .62 * np.clip(e / .05, 0, 1); g = np.convolve(g, np.ones(k * 3) / (k * 3), 'same')
        for c in sk['canh']:
            for t, d in c['im']:
                a, b = int((c['bat_dau'] + t) * SR), int((c['bat_dau'] + t + d) * SR); g[max(0, a):b] = 0
        nen *= np.convolve(g, np.ones(900) / 900, 'same'); f = int(.5 * SR); nen[-f:] *= np.linspace(1, .25, f)
    x = loi + hu + nen; x = np.tanh(x * 1.5) / 1.5; sf.write(ra, x / max(np.abs(x).max(), 1e-6) * .92, SR)


if __name__ == '__main__':
    import sys
    d = Path(sys.argv[1] if len(sys.argv) > 1 else 'nghe-thu'); d.mkdir(exist_ok=True); r = np.random.default_rng(7)
    for t in TEN: y = tieng(t, r); sf.write(d / f'{t}.wav', y / np.abs(y).max() * .7, SR)
    print(len(TEN), 'tiếng ->', d)
