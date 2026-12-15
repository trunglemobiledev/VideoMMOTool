"""Turn a picture into a paper cut-out sticker: remove the background, give it the printed
look of the collage style, add the white hand-cut border.

    python -X utf8 cutout.py in.jpg out.png [--mode bw|spot|color|keep] [--keep red] [--outline 16] [--bg auto|flat|alpha|grabcut|rembg]

  bw    black-and-white halftone photo (people in the reference video)
  spot  black-and-white, but one colour family stays (--keep red|green|yellow|blue): the red bucket, the green shirt
  color faded vintage colour (objects: car, house, glass of coffee)
  keep  only cut and outline, colours untouched

Background removal works best on a picture with a plain, even background (ask the image
generator for "isolated on a plain white background"). A picture that already has
transparency is used as it is.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

CREAM = (251, 246, 232)
HUES = {"red": [(0, 12), (168, 180)], "yellow": [(18, 36)], "green": [(36, 90)], "blue": [(90, 135)]}


def _mask(rgb: np.ndarray, alpha: np.ndarray | None, tol: int, bg: str) -> tuple[np.ndarray, str]:
    h, w = rgb.shape[:2]
    if bg in ("auto", "alpha") and alpha is not None and (alpha < 250).mean() > 0.01:
        return (alpha > 128).astype(np.uint8), "dùng nền trong suốt có sẵn"
    b = max(2, min(h, w) // 100)
    border = np.concatenate([rgb[:b].reshape(-1, 3), rgb[-b:].reshape(-1, 3), rgb[:, :b].reshape(-1, 3), rgb[:, -b:].reshape(-1, 3)]).astype(np.float32)
    med = np.median(border, axis=0)
    spread = float(np.percentile(np.linalg.norm(border - med, axis=1), 85))
    if bg == "flat" or (bg == "auto" and spread < tol * 0.8):
        diff = np.linalg.norm(rgb.astype(np.float32) - med, axis=2)
        cand = (diff < tol).astype(np.uint8)
        n, lab = cv2.connectedComponents(cand, connectivity=4)
        edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        back = np.isin(lab, edge[edge > 0])
        return (~back).astype(np.uint8), f"tách nền phẳng (độ lệch viền {spread:.0f})"
    if bg in ("auto", "rembg"):
        try:
            from rembg import remove  # optional
            out = np.array(remove(Image.fromarray(rgb)))
            return (out[..., 3] > 128).astype(np.uint8), "tách nền bằng rembg"
        except Exception:  # noqa: BLE001
            if bg == "rembg":
                raise
    s = 480 / max(h, w)
    small = cv2.resize(rgb, (max(8, int(w * s)), max(8, int(h * s))))
    m = np.zeros(small.shape[:2], np.uint8)
    sh, sw = small.shape[:2]
    rect = (int(sw * .04), int(sh * .04), int(sw * .92), int(sh * .92))
    cv2.grabCut(cv2.cvtColor(small, cv2.COLOR_RGB2BGR), m, rect, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_RECT)
    fg = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
    return cv2.resize(fg, (w, h), interpolation=cv2.INTER_NEAREST), "nền phức tạp → GrabCut (nên kiểm tra bằng mắt; ảnh nền trắng cho kết quả tốt hơn)"


def _clean(m: np.ndarray) -> np.ndarray:
    k = max(3, (min(m.shape) // 300) | 1)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k * 2 + 1, k * 2 + 1)))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    if n > 2:
        big = stats[1:, cv2.CC_STAT_AREA].max()
        for i in range(1, n):
            if stats[i, cv2.CC_STAT_AREA] < big * 0.02:
                m[lab == i] = 0
    return m


def _print_look(rgb: np.ndarray, mode: str, keep: str | None, seed: int = 7) -> np.ndarray:
    if mode == "keep":
        return rgb
    r = np.random.default_rng(seed)
    f = rgb.astype(np.float32)
    h, w = f.shape[:2]
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    gray = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8)).apply(gray).astype(np.float32)
    gray = np.clip((gray - 128) * 1.18 + 132, 0, 255)
    # printed look: coarse grain + a faint dot screen, then the warm tone of old paper
    grain = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), 0.7) * 15
    p = max(4.0, max(h, w) / 260)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.deg2rad(32)
    dots = np.cos((xx * np.cos(a) + yy * np.sin(a)) * 2 * np.pi / p) * np.cos((-xx * np.sin(a) + yy * np.cos(a)) * 2 * np.pi / p)
    g = np.clip(gray + grain + dots * 9 * (1 - np.abs(gray - 128) / 128), 0, 255)
    bw = np.stack([g * 1.0, g * 0.965, g * 0.88], axis=2) + np.array([6, 4, 0], np.float32)
    if mode == "bw":
        out = bw
    elif mode == "spot":
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        sel = np.zeros((h, w), bool)
        for lo, hi in HUES.get(keep or "red", HUES["red"]):
            sel |= (hsv[..., 0] >= lo) & (hsv[..., 0] <= hi)
        sel &= (hsv[..., 1] > 80) & (hsv[..., 2] > 50)
        sm = cv2.GaussianBlur(sel.astype(np.float32), (0, 0), 2.0)[..., None]
        col = np.clip((f - 128) * 1.1 + 128 + grain[..., None] * 0.6, 0, 255)
        out = bw * (1 - sm) + col * sm
    else:  # color: faded vintage print
        mean = f.mean(axis=2, keepdims=True)
        col = mean + (f - mean) * 0.78
        col = col * np.array([1.03, 1.0, 0.9], np.float32) + np.array([8, 5, -4], np.float32)
        out = np.clip((col - 128) * 1.08 + 130, 0, 255) + grain[..., None] * 0.7 + (dots * 5)[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


def make(src: Path, dst: Path, mode: str = "bw", outline: int | None = None, keep: str | None = None, tol: int = 30, bg: str = "auto", max_side: int = 1300) -> str:
    im = Image.open(src).convert("RGBA")
    if max(im.size) > max_side:
        s = max_side / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    arr = np.array(im)
    rgb, alpha = np.ascontiguousarray(arr[..., :3]), arr[..., 3]
    m, how = _mask(rgb, alpha if (alpha < 255).any() else None, tol, bg)
    m = _clean(m)
    if m.mean() < 0.01 or m.mean() > 0.985:
        raise ValueError("không tách được chủ thể khỏi nền (ảnh nên có nền trơn, hoặc dùng PNG trong suốt)")
    ys, xs = np.nonzero(m)
    o = outline if outline is not None else max(8, round(max(np.ptp(ys), np.ptp(xs)) * 0.022))
    pad = o * 2 + 6
    y0, y1, x0, x1 = max(0, ys.min() - 2), ys.max() + 3, max(0, xs.min() - 2), xs.max() + 3
    rgb, m = rgb[y0:y1, x0:x1], m[y0:y1, x0:x1]
    rgb = cv2.copyMakeBorder(rgb, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
    m = cv2.copyMakeBorder(m, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    look = _print_look(rgb, mode, keep)
    inner = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8)[..., None]
    # scissor-cut border: a dilated silhouette with slightly uneven width, straightened like real cuts
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (o * 2 + 1, o * 2 + 1))
    ring = cv2.dilate(m, k).astype(np.float32)
    r = np.random.default_rng(3)
    wob = cv2.GaussianBlur(r.standard_normal(m.shape).astype(np.float32), (0, 0), o * 1.6)
    wob = wob / (np.abs(wob).max() or 1) * 0.3
    ring = (cv2.GaussianBlur(ring, (0, 0), o * 0.45) + wob > 0.45).astype(np.float32)
    ring = np.maximum(cv2.GaussianBlur(ring, (0, 0), 0.9), inner[..., 0])
    paper = np.empty_like(look, dtype=np.float32)
    paper[:] = CREAM
    paper += (cv2.GaussianBlur(r.standard_normal(m.shape).astype(np.float32), (0, 0), 1.2) * 5)[..., None]
    out = paper * (1 - inner) + look.astype(np.float32) * inner
    rgba = np.dstack([np.clip(out, 0, 255), ring * 255]).astype(np.uint8)
    dst.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, "RGBA").save(dst, optimize=True)
    return f"{how}; kiểu {mode}; viền {o}px; {rgba.shape[1]}x{rgba.shape[0]}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--mode", default="bw", choices=["bw", "spot", "color", "keep"])
    ap.add_argument("--keep", choices=list(HUES))
    ap.add_argument("--outline", type=int)
    ap.add_argument("--tol", type=int, default=30)
    ap.add_argument("--bg", default="auto", choices=["auto", "flat", "alpha", "grabcut", "rembg"])
    a = ap.parse_args()
    print(make(Path(a.src), Path(a.dst), a.mode, a.outline, a.keep, a.tol, a.bg))
