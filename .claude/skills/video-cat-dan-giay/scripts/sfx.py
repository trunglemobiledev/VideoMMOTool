"""Tiny synthesised sound effects for the collage video (no sample files, no licences):
whoosh (a prop slides in), thud (a label slams down), rip (torn-paper wipe), pop, tick."""
from __future__ import annotations

import numpy as np

_cache: dict = {}


def _lowpass(x: np.ndarray, cutoff: np.ndarray, sr: int) -> np.ndarray:
    """One-pole low-pass whose cutoff (Hz) may change per sample."""
    a = 1 - np.exp(-2 * np.pi * cutoff / sr)
    y, s = np.empty_like(x), 0.0
    for i in range(len(x)):
        s += a[i] * (x[i] - s)
        y[i] = s
    return y


def _env(n: int, attack: float, sr: int, power: float = 2.0) -> np.ndarray:
    t = np.arange(n) / sr
    d = n / sr
    return np.minimum(t / max(attack, 1e-4), 1) * np.clip(1 - t / d, 0, 1) ** power


def sound(kind: str, sr: int = 24000) -> np.ndarray:
    if (kind, sr) in _cache:
        return _cache[(kind, sr)]
    r = np.random.default_rng(sum(map(ord, kind)))  # fixed seed: same sound every build
    if kind in ("whoosh", "whoosh_big"):
        d = 0.5 if kind == "whoosh_big" else 0.3
        n = int(d * sr)
        t = np.linspace(0, 1, n)
        cut = 500 + 5200 * np.sin(np.pi * t) ** 2
        x = _lowpass(r.standard_normal(n).astype(np.float64), cut, sr)
        x = x - _lowpass(x, np.full(n, 220.0), sr)
        y = x * np.sin(np.pi * t) ** 1.5
        y = y / (np.abs(y).max() or 1) * (0.5 if kind == "whoosh_big" else 0.34)
    elif kind == "thud":
        n = int(0.26 * sr)
        t = np.arange(n) / sr
        f = 95 * np.exp(-t * 9) + 46
        y = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 17) * 0.8
        click = _lowpass(r.standard_normal(n), np.full(n, 1800.0), sr) * np.exp(-t * 90) * 0.5
        y = y + click
    elif kind == "rip":
        n = int(0.42 * sr)
        t = np.arange(n) / sr
        x = r.standard_normal(n)
        x = x - _lowpass(x, np.full(n, 1500.0), sr)
        crackle = (r.random(n) > 0.93).astype(float)
        crackle = _lowpass(crackle, np.full(n, 900.0), sr) * 6 + 0.25
        y = x * crackle * _env(n, 0.02, sr, 1.2) * 0.22
    elif kind == "pop":
        n = int(0.09 * sr)
        t = np.arange(n) / sr
        f = 420 + 700 * t / 0.09
        y = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 48) * 0.4
    elif kind == "tick":
        n = int(0.03 * sr)
        t = np.arange(n) / sr
        y = (r.standard_normal(n) * 0.5 + np.sin(2 * np.pi * 2100 * t)) * np.exp(-t * 240) * 0.16
    else:
        y = np.zeros(1)
    y = y.astype(np.float32)
    _cache[(kind, sr)] = y
    return y
