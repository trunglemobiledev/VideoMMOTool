"""Step 2 – shot detection (crossfade-aware), keyframes, burned-in text removal, grouping."""
from __future__ import annotations

import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

from ..core import FFMPEG, TaskCtx, probe_duration, run

AW, AH = 64, 36  # analysis resolution


def detect(video: Path, threshold: float = 12.0, min_shot: float = 2.0, fps: int = 4,
           ctx: TaskCtx | None = None) -> tuple[list[dict], dict]:
    """Compare each frame with the frame 1 s later (catches slow crossfades that
    ffmpeg's scene score misses). Subtitle band and watermark rows are ignored."""
    dur = probe_duration(video)
    if ctx:
        ctx.log("Giải mã khung hình để dò cảnh…")
    proc = subprocess.run(
        [FFMPEG, "-v", "error", "-i", str(video), "-vf", f"fps={fps},scale={AW}:{AH},format=gray",
         "-f", "rawvideo", "-"],
        capture_output=True,
    )
    a = np.frombuffer(proc.stdout, np.uint8)
    n = len(a) // (AW * AH)
    if n < fps * 2:
        return [{"id": 0, "start": 0.0, "end": dur}], {"count": 1}
    a = a[: n * AW * AH].reshape(n, AH, AW).astype(np.float32)
    a = a[:, int(AH * 0.14): int(AH * 0.78), :]
    k = fps
    dk = np.abs(a[k:] - a[:-k]).mean(axis=(1, 2))

    cuts: list[float] = []
    above = dk > threshold
    i = 0
    while i < len(above):
        if above[i]:
            j = i
            while j + 1 < len(above) and above[j + 1]:
                j += 1
            t = ((i + j) / 2 + k / 2) / fps
            if t - (cuts[-1] if cuts else 0.0) >= min_shot and dur - t >= min_shot * 0.5:
                cuts.append(round(t, 3))
            i = j + 1
        else:
            i += 1

    bounds = [0.0] + cuts + [dur]
    shots = [{"id": i, "start": round(bounds[i], 3), "end": round(bounds[i + 1], 3)} for i in range(len(bounds) - 1)]
    lens = np.diff(bounds)
    stats = {
        "count": len(shots),
        "avg": round(float(lens.mean()), 2),
        "median": round(float(np.median(lens)), 2),
        "min": round(float(lens.min()), 2),
        "max": round(float(lens.max()), 2),
        "duration": round(dur, 2),
    }
    return shots, stats


def _key_time(s: dict) -> float:
    d = s["end"] - s["start"]
    return round(s["start"] + min(max(d * 0.5, 0.6), max(d - 0.6, 0.0)), 3)


def extract_keyframes(video: Path, shots: list[dict], out_dir: Path, ctx: TaskCtx | None = None) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    def one(s):
        t = _key_time(s)
        s["t_key"] = t
        dst = out_dir / f"shot_{s['id']:04d}.jpg"
        run([FFMPEG, "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1", "-q:v", "2", str(dst)])
        return dst

    with ThreadPoolExecutor(8) as ex:
        for i, _ in enumerate(ex.map(one, shots)):
            if ctx and i % 10 == 0:
                ctx.progress(0.70 + 0.12 * i / max(1, len(shots)), f"Trích khung hình {i}/{len(shots)}")


# ------------------------------------------------------------ text removal
def text_mask(img: np.ndarray, sub_band=(0.78, 0.98), wm_box=(0.72, 0.0, 1.0, 0.13)) -> np.ndarray:
    """Mask thin bright strokes (white/yellow captions, watermark) in the given regions."""
    h, w = img.shape[:2]
    v = img.max(axis=2)
    ks = max(9, (h // 45) | 1)
    tophat = cv2.morphologyEx(v, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ks, ks)))
    strokes = ((tophat > 40) & (v > 130)).astype(np.uint8) * 255
    region = np.zeros((h, w), np.uint8)
    y0, y1 = int(h * sub_band[0]), int(h * sub_band[1])
    region[y0:y1, int(w * 0.04): int(w * 0.96)] = 255
    x0, yy0, x1, yy1 = wm_box
    region[int(h * yy0): int(h * yy1), int(w * x0): int(w * x1)] = 255
    mask = cv2.bitwise_and(strokes, region)
    d = max(3, h // 120)
    return cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * d + 1, 2 * d + 1)))


def clean_frame(src: Path, dst: Path, mode: str = "inpaint") -> None:
    img = cv2.imread(str(src))
    if img is None:
        raise RuntimeError(f"Không đọc được {src}")
    if mode != "none":
        mask = text_mask(img, sub_band=(0.78, 0.98) if mode == "inpaint" else (1.0, 1.0))
        if mask.any():
            img = cv2.inpaint(img, mask, 5, cv2.INPAINT_TELEA)
    if mode == "crop":
        h, w = img.shape[:2]
        ch = int(h * 0.80)
        cw = int(ch * w / h)
        x0 = (w - cw) // 2
        img = cv2.resize(img[0:ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(str(dst), img, [cv2.IMWRITE_JPEG_QUALITY, 93])


def thumb(src: Path, dst: Path, width: int = 360) -> None:
    img = cv2.imread(str(src))
    if img is None:
        return
    h, w = img.shape[:2]
    img = cv2.resize(img, (width, int(h * width / w)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(dst), img, [cv2.IMWRITE_JPEG_QUALITY, 85])


def small(path: Path) -> np.ndarray:
    img = cv2.imread(str(path))
    return cv2.resize(img, (96, 54), interpolation=cv2.INTER_AREA).astype(np.float32)


def group_similar(smalls: list[np.ndarray], max_block_diff: float = 12.0) -> list[int]:
    """Greedy grouping of near-identical frames. Distance = the largest mean difference
    over 6x6-pixel blocks of a 96x54 thumbnail, so one character entering an otherwise
    identical room keeps the shots apart (a global average would hide it)."""
    reps: list[np.ndarray] = []
    groups: list[int] = []
    for a in smalls:
        gid = None
        if reps:
            d = np.abs(np.stack(reps) - a).mean(-1)  # (R, 54, 96)
            blocks = d.reshape(len(reps), 9, 6, 16, 6).mean(axis=(2, 4)).max(axis=(1, 2))
            best = int(np.argmin(blocks))
            if blocks[best] <= max_block_diff:
                gid = best
        if gid is None:
            gid = len(reps)
            reps.append(a)
        groups.append(gid)
    return groups


def process_frames(job_dir: Path, shots: list[dict], mode: str, ctx: TaskCtx | None = None) -> None:
    frames, clean, thumbs = job_dir / "frames", job_dir / "clean", job_dir / "thumbs"
    clean.mkdir(exist_ok=True)
    thumbs.mkdir(exist_ok=True)

    def one(s):
        name = f"shot_{s['id']:04d}.jpg"
        clean_frame(frames / name, clean / name, mode)
        thumb(clean / name, thumbs / name)
        s["frame"] = f"frames/{name}"
        s["clean"] = f"clean/{name}"
        s["thumb"] = f"thumbs/{name}"

    with ThreadPoolExecutor(8) as ex:
        for i, _ in enumerate(ex.map(one, shots)):
            if ctx and i % 10 == 0:
                ctx.progress(0.82 + 0.15 * i / max(1, len(shots)), f"Làm sạch khung hình {i}/{len(shots)}")
    for s, g in zip(shots, group_similar([small(clean / f"shot_{s['id']:04d}.jpg") for s in shots])):
        s["group"] = g
