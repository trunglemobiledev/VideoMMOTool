"""Step 5 – compose the final video: picture track warped to the new narration timeline,
Ken Burns motion, crossfades, burned-in subtitles and watermark, music ducking."""
from __future__ import annotations

import bisect
import math
import re
import subprocess
import unicodedata
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ..core import FFMPEG, TaskCtx, probe_duration
from .transcript import to_srt
from .voice import warp

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]


def _font(size: int) -> ImageFont.FreeTypeFont:
    for f in FONT_CANDIDATES:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)


class Overlay:
    def __init__(self, rgba: np.ndarray, x: int, y: int):
        self.x, self.y = x, y
        self.h, self.w = rgba.shape[:2]
        a = rgba[..., 3:4].astype(np.uint16)
        self.pre = rgba[..., 2::-1].astype(np.uint16) * a  # RGB → BGR, premultiplied
        self.inv = 255 - a

    def apply(self, frame: np.ndarray) -> None:
        H, W = frame.shape[:2]
        x0, y0 = max(self.x, 0), max(self.y, 0)
        x1, y1 = min(self.x + self.w, W), min(self.y + self.h, H)
        if x1 <= x0 or y1 <= y0:
            return
        sx, sy = x0 - self.x, y0 - self.y
        roi = frame[y0:y1, x0:x1]
        pre = self.pre[sy:sy + (y1 - y0), sx:sx + (x1 - x0)]
        inv = self.inv[sy:sy + (y1 - y0), sx:sx + (x1 - x0)]
        roi[:] = ((roi.astype(np.uint16) * inv + pre) // 255).astype(np.uint8)


def text_overlay(text: str, W: int, H: int, size: int, *, pos: str = "bottom", color=(255, 255, 255),
                 alpha: int = 255, max_chars: int = 42) -> Overlay:
    font = _font(size)
    lines = wrap(text, max_chars)
    stroke = max(2, size // 12)
    dummy = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    boxes = [dummy.textbbox((0, 0), l, font=font, stroke_width=stroke) for l in lines]
    lh = int(size * 1.25)
    tw = max(b[2] - b[0] for b in boxes) + stroke * 2 + 8
    th = lh * len(lines) + stroke * 2 + 8
    img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, (l, b) in enumerate(zip(lines, boxes)):
        lw = b[2] - b[0]
        d.text(((tw - lw) // 2 - b[0], 4 + i * lh), l, font=font, fill=(*color, alpha),
               stroke_width=stroke, stroke_fill=(0, 0, 0, alpha))
    rgba = np.array(img)
    if pos == "bottom":
        x, y = (W - tw) // 2, int(H * 0.93) - th
    else:  # top-right watermark
        x, y = W - tw - int(W * 0.02), int(H * 0.025)
    return Overlay(rgba, x, y)


COMPLEX = re.compile(r"[฀-໿က-႟ក-៿ऀ-෿]")  # Thai, Lao, Myanmar, Khmer, Indic
THAI_LEAD = set("เแโใไ")
THAI_FOLLOW = set("ะาำๅๆ")


def vlen(text: str) -> int:
    """Visible length: combining marks (Thai vowels above/below, tone marks) take no width."""
    return sum(1 for c in text if not unicodedata.combining(c) and unicodedata.category(c) != "Mn")


def _split_long(word: str, max_chars: int) -> list[str]:
    """Break a token with no spaces (Thai writes words together) at a position that does not
    separate a consonant from its vowel/tone marks."""
    out, cur = [], ""
    for i, c in enumerate(word):
        prev = word[i - 1] if i else ""
        ok = (cur and unicodedata.category(c) != "Mn" and c not in THAI_FOLLOW and prev not in THAI_LEAD)
        if ok and vlen(cur) >= max_chars:
            out.append(cur)
            cur = ""
        cur += c
    if cur:
        out.append(cur)
    return out


def wrap(text: str, max_chars: int) -> list[str]:
    words, lines, cur = [], [], ""
    for w in text.split():
        words += _split_long(w, max_chars) if vlen(w) > max_chars else [w]
    for w in words:
        if cur and vlen(cur) + 1 + vlen(w) > max_chars:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines or [""]


def needs_html_text(texts) -> bool:
    """True when some text needs complex shaping that Pillow cannot do without libraqm
    (Thai marks would overlap) → subtitles are drawn by Chrome instead (html → image)."""
    try:
        from PIL import features
        if features.check("raqm"):
            return False
    except Exception:  # noqa: BLE001
        pass
    return any(COMPLEX.search(t or "") for t in texts)


def subtitle_cues(segments: list[dict], placed: list[dict], max_chars: int = 42) -> list[dict]:
    """Split each voiced segment into ≤2-line cues timed by character share."""
    by_id = {s["id"]: s for s in segments}
    cues = []
    for p in placed:
        text = (by_id[p["id"]].get("text") or "").strip()
        lines = wrap(text, max_chars)
        chunks = [" ".join(lines[i:i + 2]) for i in range(0, len(lines), 2)]
        total = sum(len(c) for c in chunks) or 1
        t = p["start"]
        for c in chunks:
            d = (p["end"] - p["start"]) * len(c) / total
            cues.append({"start": round(t, 3), "end": round(t + d, 3), "text": c,
                         "speaker": by_id[p["id"]].get("speaker") or "narrator"})
            t += d
    return cues


def _mmss(t: float) -> str:
    t = int(round(t))
    h, r = divmod(t, 3600)
    return f"{h}:{r // 60:02d}:{r % 60:02d}" if h else f"{r // 60}:{r % 60:02d}"


def publish_kit(proj: dict, tl: dict) -> str:
    """Titles, description, chapters re-timed to the new video, tags (from the AI analysis;
    the translated kit when the video was translated)."""
    from .translate import localized
    story = dict((proj.get("ai") or {}).get("story") or {})
    loc = localized(proj)
    if loc:
        for k in ("title_ideas", "description", "tags"):
            if loc.get(k):
                story[k] = loc[k]
        titles = loc.get("beats") or []
        story["beats"] = [{**b, "title": titles[i] if i < len(titles) and titles[i] else b.get("title")}
                          for i, b in enumerate(story.get("beats") or [])]
    marks = [(b["start"], b["title"]) for b in story.get("beats", []) if b.get("title")]
    if not marks:
        marks = [(c["start"], c["title"]) for c in proj.get("meta", {}).get("chapters") or []]
    chapters, last = [], -999.0
    for i, (t, title) in enumerate(marks):
        nt = 0.0 if i == 0 else warp(t, tl)
        if nt - last >= 10:  # YouTube needs >= 10 s per chapter
            chapters.append(f"{_mmss(nt)} {title}")
            last = nt
    out = []
    if story.get("title_ideas"):
        out += ["# TIÊU ĐỀ GỢI Ý"] + [f"- {t}" for t in story["title_ideas"]] + [""]
    out += ["# MÔ TẢ", story.get("description") or "", ""]
    if len(chapters) >= 3:
        out += ["# CHƯƠNG", *chapters, ""]
    if story.get("tags"):
        out += ["# TAGS", ", ".join(story["tags"])]
    return "\n".join(out).strip() + "\n"


def _cue_color(c: dict, opts: dict) -> tuple:
    spk = c.get("speaker") or "narrator"
    dialog = opts.get("dialog_color", True) and spk not in ("narrator", "mixed", "")
    return (255, 214, 90, 1.0) if dialog else (255, 255, 255, 1.0)


def _png_overlay(path: Path) -> Overlay:
    """Overlay from a PNG made by html_scene.text_pngs (position encoded in the file name)."""
    rgba = np.array(Image.open(path).convert("RGBA"))
    x, y = (int(v) for v in path.stem.split("_")[-2:])
    return Overlay(rgba, x, y)


# ------------------------------------------------------------ picture track
MOTIONS = ("in", "right", "out", "left")


class ShotImage:
    def __init__(self, path: Path, W: int, H: int, zoom: float):
        img = cv2.imread(str(path))
        if img is None:
            img = np.zeros((H, W, 3), np.uint8)
        S = 1.0 + zoom
        h, w = img.shape[:2]
        s = max(W * S / w, H * S / h)
        self.base = cv2.resize(img, (math.ceil(w * s), math.ceil(h * s)),
                               interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        self.S, self.W, self.H = S, W, H

    def frame(self, motion: str, p: float, zoom: float) -> np.ndarray:
        W, H, S = self.W, self.H, self.S
        BH, BW = self.base.shape[:2]
        p = p * p * (3 - 2 * p)  # smoothstep
        if zoom <= 0 or motion == "still":
            z = 1.0
            cxf = 0.5
        elif motion == "in":
            z, cxf = 1 + zoom * p, 0.5
        elif motion == "out":
            z, cxf = 1 + zoom * (1 - p), 0.5
        elif motion == "right":
            z, cxf = 1 + zoom * 0.6, p
        else:
            z, cxf = 1 + zoom * 0.6, 1 - p
        m = z / S
        hw, hh = W / (2 * m), H / (2 * m)
        cx = hw + (BW - 2 * hw) * cxf
        cy = BH / 2
        M = np.float32([[m, 0, W / 2 - m * cx], [0, m, H / 2 - m * cy]])
        return cv2.warpAffine(self.base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def render(job_dir: Path, proj: dict, opts: dict, ctx: TaskCtx) -> dict:
    W, H = (1280, 720) if str(opts.get("resolution")) == "720" else (1920, 1080)
    fps = int(opts.get("fps") or 25)
    zoom = float(opts.get("kenburns", 0.08) or 0)
    xfade = float(opts.get("xfade", 0.4) or 0)
    preview = bool(opts.get("preview"))
    out_dir = job_dir / "output"
    out_dir.mkdir(exist_ok=True)

    shots = proj["shots"]
    segments = proj["segments"]
    tl = proj.get("timeline")
    narr = job_dir / "voice" / "narration.wav"
    if not tl or not narr.exists():
        ctx.log("Chưa có lồng tiếng → dựng theo nhịp gốc, không có lời đọc")
        D = proj["meta"].get("duration") or shots[-1]["end"]
        tl = {"orig": [0, D], "new": [0, D], "segments": [], "total": D}
        narr = None
    else:
        missing = [s["id"] for s in segments if (s.get("text") or "").strip() and not s.get("tts")]
        if missing:
            ctx.log(f"Cảnh báo: {len(missing)} câu chưa lồng tiếng → đoạn hình tương ứng sẽ bị rút ngắn")
    total = float(tl["total"])
    if preview:
        W, H = 1280, 720
        total = min(total, float(opts.get("preview_seconds") or 45))

    # picture track on the new timeline
    track = []
    for i, s in enumerate(shots):
        a, b = warp(s["start"], tl), warp(s["end"], tl)
        if b - a < 1.0 / fps:
            continue
        img = s.get("styled") or s.get("clean") or s.get("frame")
        # per-shot motion chosen in the Studio editor ("still" = no movement), else the default rotation
        track.append({"start": a, "end": b, "img": job_dir / img, "motion": s.get("motion") or MOTIONS[i % 4]})
    if not track:
        raise RuntimeError("Không có cảnh nào để dựng")
    track[0]["start"] = 0.0
    for i in range(len(track) - 1):
        track[i]["end"] = track[i + 1]["start"]
    track[-1]["end"] = max(track[-1]["end"], total)
    starts = [t["start"] for t in track]

    # overlays
    sub_size = int(H * float(opts.get("sub_size", 0.048)))
    cues = subtitle_cues(segments, tl["segments"]) if opts.get("subtitles", True) else []
    if preview:
        cues = [c for c in cues if c["start"] < total]
    cue_starts = [c["start"] for c in cues]
    wm_text = (opts.get("watermark") or "").strip()
    html_subs: list[Path] | None = None
    if needs_html_text([c["text"] for c in cues] + [wm_text]):
        from .html_scene import text_pngs
        ctx.log(f"Phụ đề chữ {'Thái' if any(COMPLEX.search(c['text']) for c in cues) else 'phức tạp'} → vẽ chữ bằng Chrome")
        items = [(c["text"], _cue_color(c, opts), sub_size, "bottom") for c in cues]
        if wm_text:
            items.append((wm_text, (255, 255, 255, 0.75), int(H * 0.03), "top-right"))
        html_subs = text_pngs(items, W, H, out_dir / "subs_tmp")
    wm = None
    if wm_text:
        wm = _png_overlay(html_subs[-1]) if html_subs else text_overlay(wm_text, W, H, int(H * 0.03), pos="top-right", alpha=190, max_chars=60)
    (out_dir / "subtitles.srt").write_text(to_srt(cues), encoding="utf-8")
    script = "\n".join(s["text"] for s in segments if (s.get("text") or "").strip())
    (out_dir / "script.txt").write_text(script, encoding="utf-8")
    (out_dir / "youtube.txt").write_text(publish_kit(proj, tl), encoding="utf-8")

    # ffmpeg
    out = out_dir / ("preview.mp4" if preview else "final.mp4")
    cmd = [FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    bgm = job_dir / proj.get("render", {}).get("bgm", "") if proj.get("render", {}).get("bgm") else None
    if bgm is not None and not bgm.exists():
        bgm = None
    fc, n_in = [], 1
    if narr:
        cmd += ["-i", str(narr)]
        nar_idx = n_in
        n_in += 1
    if bgm:
        cmd += ["-stream_loop", "-1", "-i", str(bgm)]
        bgm_idx = n_in
        n_in += 1
    fmt = "aformat=sample_rates=48000:channel_layouts=stereo"
    fade = f"afade=t=out:st={max(total - 2.5, 0):.2f}:d=2.5"
    bgv = float(opts.get("bgm_volume", 0.18))
    if narr and bgm:
        if opts.get("ducking", True):
            fc.append(f"[{nar_idx}:a]{fmt},asplit=2[n1][n2];[{bgm_idx}:a]{fmt},volume={bgv}[bg];"
                      f"[bg][n1]sidechaincompress=threshold=0.02:ratio=8:attack=40:release=700[duck];"
                      f"[duck][n2]amix=inputs=2:duration=longest:normalize=0,{fade}[a]")
        else:
            fc.append(f"[{nar_idx}:a]{fmt}[n];[{bgm_idx}:a]{fmt},volume={bgv}[bg];"
                      f"[bg][n]amix=inputs=2:duration=longest:normalize=0,{fade}[a]")
    elif narr:
        fc.append(f"[{nar_idx}:a]{fmt},apad[a]")
    elif bgm:
        fc.append(f"[{bgm_idx}:a]{fmt},volume={bgv},{fade}[a]")
    if fc:
        cmd += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-an"]
    enc = opts.get("encoder") or "libx264"
    if enc == "h264_nvenc":
        cmd += ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "21"]
    else:
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20"]
    cmd += ["-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", f"{total:.3f}", str(out)]

    log_path = out_dir / "ffmpeg.log"
    N = int(math.ceil(total * fps))
    ctx.log(f"Dựng {len(track)} cảnh, {N} khung hình {W}x{H}@{fps}")
    cache: dict[int, ShotImage] = {}

    def shot_img(i: int) -> ShotImage:
        if i not in cache:
            cache[i] = ShotImage(track[i]["img"], W, H, zoom)
            for k in [k for k in cache if k < i - 1]:
                del cache[k]
        return cache[i]

    def shot_frame(i: int, t: float) -> np.ndarray:
        s = track[i]
        a, b = s["start"] - xfade / 2, s["end"] + xfade / 2
        p = min(max((t - a) / max(b - a, 1e-3), 0.0), 1.0)
        return shot_img(i).frame(s["motion"], p, zoom)

    with open(log_path, "wb") as logf:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=logf)
        try:
            cue_cache: tuple[int, Overlay] | None = None
            for f in range(N):
                t = f / fps
                i = max(0, bisect.bisect_right(starts, t) - 1)
                s = track[i]
                frame = None
                if xfade > 0:
                    if i + 1 < len(track):
                        x = min(xfade, (s["end"] - s["start"]), (track[i + 1]["end"] - track[i + 1]["start"]))
                        if t >= s["end"] - x / 2:
                            alpha = (t - (s["end"] - x / 2)) / x
                            frame = cv2.addWeighted(shot_frame(i, t), 1 - alpha, shot_frame(i + 1, t), alpha, 0)
                    if frame is None and i > 0:
                        pv = track[i - 1]
                        x = min(xfade, (s["end"] - s["start"]), (pv["end"] - pv["start"]))
                        if t < s["start"] + x / 2:
                            alpha = (t - (s["start"] - x / 2)) / x
                            frame = cv2.addWeighted(shot_frame(i - 1, t), 1 - alpha, shot_frame(i, t), alpha, 0)
                if frame is None:
                    frame = shot_frame(i, t)
                if cues:
                    ci = bisect.bisect_right(cue_starts, t) - 1
                    if ci >= 0 and t < cues[ci]["end"]:
                        if not cue_cache or cue_cache[0] != ci:
                            if html_subs:
                                cue_cache = (ci, _png_overlay(html_subs[ci]))
                            else:
                                cue_cache = (ci, text_overlay(cues[ci]["text"], W, H, sub_size, color=_cue_color(cues[ci], opts)[:3]))
                        cue_cache[1].apply(frame)
                if wm:
                    wm.apply(frame)
                proc.stdin.write(frame.tobytes())
                if f % 50 == 0:
                    ctx.progress(f / N, f"Dựng khung {f}/{N} ({t / 60:.1f}/{total / 60:.1f} phút)")
            proc.stdin.close()
            rc = proc.wait()
        except BaseException:
            proc.kill()
            raise
    if html_subs:
        import shutil
        shutil.rmtree(out_dir / "subs_tmp", ignore_errors=True)
    if rc != 0:
        raise RuntimeError("ffmpeg lỗi: " + log_path.read_text(encoding="utf-8", errors="replace")[-1500:])
    dur = probe_duration(out)
    ctx.log(f"Xong: {out.name} ({dur:.1f} s)")
    return {"file": f"output/{out.name}", "duration": round(dur, 2), "width": W, "height": H, "preview": preview}
