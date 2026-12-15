"""Regenerate assets/engine/tex/paper.jpg (the paper grain laid over every frame).
Only needed if the file is lost; the result is committed with the skill."""
from pathlib import Path

import cv2
import numpy as np

out = Path(__file__).resolve().parent.parent / "assets" / "engine" / "tex" / "paper.jpg"
out.parent.mkdir(parents=True, exist_ok=True)
r = np.random.default_rng(11)
n = 768


def layer(sigma, amp):
    a = r.standard_normal((n, n)).astype(np.float32)
    p = int(sigma * 3) + 1   # wrap by hand so the texture tiles without a seam
    a = cv2.GaussianBlur(np.pad(a, p, mode="wrap"), (0, 0), sigma)[p:-p, p:-p]
    return a / (a.std() or 1) * amp


tex = 128 + layer(0.6, 13) + layer(2.5, 9) + layer(14, 7) + layer(60, 5)
fib = np.zeros((n, n), np.float32)  # short paper fibres
for _ in range(900):
    x, y, ang, ln = r.integers(0, n), r.integers(0, n), r.uniform(0, np.pi), r.integers(6, 26)
    cv2.line(fib, (int(x), int(y)), (int(x + np.cos(ang) * ln), int(y + np.sin(ang) * ln)), float(r.uniform(-14, 14)), 1, cv2.LINE_AA)
tex += cv2.GaussianBlur(fib, (0, 0), 0.6)
cv2.imwrite(str(out), np.clip(tex, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86])
print(out, out.stat().st_size // 1024, "KB")
