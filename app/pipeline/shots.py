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
        run([FFMPEG, "-y", "-v", "error", "-threads", "2", "-ss", f"{t:.3f}", "-i", str(video), "-an", "-sn", "-dn",
             "-frames:v", "1", "-q:v", "2", str(dst)])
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


def clean_frame(src: Path, dst: Path, mode: str = "inpaint") -> np.ndarray:
    """Remove burned-in text, write the cleaned JPEG and return the image (so callers
    do not decode the file again)."""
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
    return img


def thumb(src: Path | np.ndarray, dst: Path, width: int = 360) -> None:
    img = src if isinstance(src, np.ndarray) else cv2.imread(str(src))
    if img is None:
        return
    h, w = img.shape[:2]
    img = cv2.resize(img, (width, int(h * width / w)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(dst), img, [cv2.IMWRITE_JPEG_QUALITY, 85])


def small(src: Path | np.ndarray) -> np.ndarray:
    img = src if isinstance(src, np.ndarray) else cv2.imread(str(src))
    return cv2.resize(img, (96, 54), interpolation=cv2.INTER_AREA).astype(np.float32)


def read_look(src: Path | np.ndarray, k: int = 5) -> dict:
    """Cheap local reading of a frame: dominant colours (with their share) and light level.
    Lets text-only models (DeepSeek) and the HTML remake know the palette and time of day
    of the original shot without sending the picture."""
    img = src if isinstance(src, np.ndarray) else cv2.imread(str(src))
    if img is None:
        return {}
    sm = cv2.resize(img, (48, 27), interpolation=cv2.INTER_AREA)
    data = sm.reshape(-1, 3).astype(np.float32)
    k = min(k, len(np.unique(data, axis=0)))
    if k < 1:
        return {}
    _, labels, centers = cv2.kmeans(data, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 12, 1.0),
                                    2, cv2.KMEANS_PP_CENTERS)
    counts = np.bincount(labels.ravel(), minlength=k)
    order = np.argsort(-counts)
    palette = ["#%02x%02x%02x" % (int(centers[i][2]), int(centers[i][1]), int(centers[i][0])) for i in order]
    hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(np.float32) / 255
    v, sat = float(hsv[:, 2].mean()), float(hsv[:, 1].mean())
    b, _g, r = (float(x) / 255 for x in data.mean(0))
    warm = r - b
    if v < 0.28:
        light = "night"
    elif v < 0.5 and warm > 0.08:
        light = "dusk"
    elif v < 0.42:
        light = "dim"
    else:
        light = "day"
    return {"palette": palette, "share": [round(float(counts[i]) / float(counts.sum()), 2) for i in order],
            "light": light, "bright": round(v, 2), "sat": round(sat, 2)}


def look_text(look: dict | None) -> str:
    """Short English hint for prompts, e.g. 'light: night; colours #1b2433 46%, #3e5a6b 21%'."""
    if not look or not look.get("palette"):
        return ""
    cols = ", ".join(f"{c} {int(sh * 100)}%" for c, sh in zip(look["palette"][:4], look.get("share", [])[:4]))
    return f"light: {look.get('light', '?')}; colours {cols}"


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
    """Clean every keyframe, then derive thumbnail, grouping thumbnail and colour reading from
    the same decoded image (one JPEG decode per shot instead of three)."""
    frames, clean, thumbs = job_dir / "frames", job_dir / "clean", job_dir / "thumbs"
    clean.mkdir(exist_ok=True)
    thumbs.mkdir(exist_ok=True)

    def one(s):
        name = f"shot_{s['id']:04d}.jpg"
        img = clean_frame(frames / name, clean / name, mode)
        thumb(img, thumbs / name)
        s["frame"] = f"frames/{name}"
        s["clean"] = f"clean/{name}"
        s["thumb"] = f"thumbs/{name}"
        s["look"] = read_look(img)
        return small(img)

    smalls: list[np.ndarray] = []
    with ThreadPoolExecutor(8) as ex:
        for i, sm in enumerate(ex.map(one, shots)):
            smalls.append(sm)
            if ctx and i % 10 == 0:
                ctx.progress(0.82 + 0.15 * i / max(1, len(shots)), f"Làm sạch khung hình {i}/{len(shots)}")
    for s, g in zip(shots, group_similar(smalls)):
        s["group"] = g


def ensure_looks(job_dir: Path, shots: list[dict]) -> int:
    """Fill s['look'] for projects analysed before colour reading existed. Returns how many were added."""
    todo = [s for s in shots if not s.get("look") and s.get("clean")]

    def one(s):
        s["look"] = read_look(job_dir / s["clean"])

    with ThreadPoolExecutor(8) as ex:
        list(ex.map(one, todo))
    return len(todo)
