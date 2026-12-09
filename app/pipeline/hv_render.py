"""Render the HTML/CSS/SVG scene plan to MP4: several headless Chrome/Edge pages seek the
deterministic player frame by frame (HV.seek(t)), capture JPEG frames over CDP and pipe
them into ffmpeg; the chunks are concatenated and muxed with narration + music."""
from __future__ import annotations

import base64
import math
import os
import subprocess
import threading
import time
from pathlib import Path

from ..core import FFMPEG, Cancelled, TaskCtx, jdump, probe_duration
from .hv_plan import build_plan

HV_DIR = Path(__file__).resolve().parent.parent / "hv"
CHANNELS = ("chrome", "msedge", None)


def launch(p):
    last = None
    for ch in CHANNELS:
        try:
            kw = {"headless": True, "args": ["--allow-file-access-from-files", "--hide-scrollbars", "--mute-audio",
                                             "--disable-background-timer-throttling", "--disable-renderer-backgrounding"]}
            if ch:
                kw["channel"] = ch
            return p.chromium.launch(**kw)
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"Không mở được Chrome/Edge headless: {last}")


def _audio_args(job_dir: Path, proj: dict, opts: dict, total: float, narr: Path | None, first: int):
    """Same mix as the image renderer: narration + optional music with ducking."""
    r = proj.get("render", {})
    bgm = job_dir / r["bgm"] if r.get("bgm") else None
    if bgm is not None and not bgm.exists():
        bgm = None
    inputs, fc, n = [], [], first
    if narr:
        inputs += ["-i", str(narr)]
        ni = n
        n += 1
    if bgm:
        inputs += ["-stream_loop", "-1", "-i", str(bgm)]
        bi = n
        n += 1
    fmt = "aformat=sample_rates=48000:channel_layouts=stereo"
    fade = f"afade=t=out:st={max(total - 2.5, 0):.2f}:d=2.5"
    bgv = float(opts.get("bgm_volume", r.get("bgm_volume", 0.18)))
    if narr and bgm:
        if opts.get("ducking", True):
            fc.append(f"[{ni}:a]{fmt},asplit=2[n1][n2];[{bi}:a]{fmt},volume={bgv}[bg];"
                      f"[bg][n1]sidechaincompress=threshold=0.02:ratio=8:attack=40:release=700[duck];"
                      f"[duck][n2]amix=inputs=2:duration=longest:normalize=0,{fade}[a]")
        else:
            fc.append(f"[{ni}:a]{fmt}[n];[{bi}:a]{fmt},volume={bgv}[bg];[bg][n]amix=inputs=2:duration=longest:normalize=0,{fade}[a]")
    elif narr:
        fc.append(f"[{ni}:a]{fmt},apad[a]")
    elif bgm:
        fc.append(f"[{bi}:a]{fmt},volume={bgv},{fade}[a]")
    return inputs, fc


def render_html(job_dir: Path, proj: dict, opts: dict, ctx: TaskCtx) -> dict:
    from playwright.sync_api import sync_playwright

    from .render import publish_kit
    from .transcript import to_srt

    preview = bool(opts.get("preview"))
    W, H = (1280, 720) if preview or str(opts.get("resolution")) == "720" else (1920, 1080)
    fps = int(opts.get("fps") or 25)
    out_dir = job_dir / "output"
    out_dir.mkdir(exist_ok=True)
    plan = build_plan(job_dir, proj, opts, lambda rel: (job_dir / rel).resolve().as_uri())
    total = plan["duration"]
    jdump(out_dir / "hv_plan.json", {k: v for k, v in plan.items() if k != "sets"})
    if not plan["voiced"]:
        ctx.log("Chưa lồng tiếng → dựng theo nhịp gốc, không có lời đọc")
    (out_dir / "subtitles.srt").write_text(to_srt(plan["cues"]), encoding="utf-8")
    (out_dir / "script.txt").write_text("\n".join(s["text"] for s in proj["segments"] if (s.get("text") or "").strip()), encoding="utf-8")
    if proj.get("timeline"):
        (out_dir / "youtube.txt").write_text(publish_kit(proj, proj["timeline"]), encoding="utf-8")

    N = int(math.ceil(total * fps))
    workers = int(opts.get("workers") or max(2, min(6, (os.cpu_count() or 4) // 3)))
    workers = max(1, min(workers, math.ceil(N / (fps * 4))))
    chunk = math.ceil(N / workers)
    tmp = out_dir / "hv_tmp"
    tmp.mkdir(exist_ok=True)
    for f in tmp.glob("*"):
        f.unlink()
    ctx.log(f"Dựng HTML→video: {len(plan['scenes'])} cảnh, {N} khung {W}x{H}@{fps}, {workers} trình duyệt song song")
    enc = opts.get("encoder") or "libx264"
    venc = ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "21"] if enc == "h264_nvenc" else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19"]

    done = [0]
    lock = threading.Lock()
    errors: list[str] = []
    stop = threading.Event()
    t_start = time.time()

    def work(k: int):
        f0, f1 = k * chunk, min(N, (k + 1) * chunk)
        if f0 >= f1:
            return
        seg = tmp / f"seg_{k:02d}.mp4"
        cmd = [FFMPEG, "-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps), "-i", "-",
               *venc, "-pix_fmt", "yuv420p", "-r", str(fps), str(seg)]
        with open(tmp / f"seg_{k:02d}.log", "wb") as logf:
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=logf)
            try:
                with sync_playwright() as p:
                    browser = launch(p)
                    page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
                    page.on("pageerror", lambda e: errors.append(f"JS: {e}"))
                    page.goto((HV_DIR / "render.html").as_uri())
                    page.evaluate("([p,w,h]) => window.__load(p,w,h)", [plan, W, H])
                    cdp = page.context.new_cdp_session(page)
                    for f in range(f0, f1):
                        if stop.is_set():
                            raise Cancelled()
                        page.evaluate("t => HV.seek(t)", f / fps)
                        shot = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 92, "optimizeForSpeed": True})
                        proc.stdin.write(base64.b64decode(shot["data"]))
                        with lock:
                            done[0] += 1
                    browser.close()
                proc.stdin.close()
                if proc.wait() != 0:
                    raise RuntimeError("ffmpeg lỗi: " + (tmp / f"seg_{k:02d}.log").read_text(errors="replace")[-800:])
            except BaseException as e:
                stop.set()
                proc.kill()
                if not isinstance(e, Cancelled):
                    errors.append(f"{type(e).__name__}: {e}")
                raise

    threads = [threading.Thread(target=lambda k=k: _safe(work, k), daemon=True) for k in range(workers)]
    for t in threads:
        t.start()
    try:
        while any(t.is_alive() for t in threads):
            time.sleep(0.5)
            if ctx.cancel_flag:
                stop.set()
            n = done[0]
            el = time.time() - t_start
            rate = n / el if el > 0 else 0
            eta = (N - n) / rate if rate > 0 else 0
            if not stop.is_set():
                ctx.progress(min(n / N, 0.99) * 0.97, f"Khung {n}/{N} · {rate:.0f} khung/s · còn ~{eta / 60:.1f} phút")
    finally:
        if ctx.cancel_flag:
            stop.set()
        for t in threads:
            t.join()
    ctx.check()
    real = [e for e in errors if not e.startswith("JS:")]
    if real:
        raise RuntimeError(real[0])
    js = [e for e in errors if e.startswith("JS:")]
    if js:
        ctx.log(f"Cảnh báo trình duyệt: {js[0][:200]}")
    ctx.log(f"Chụp xong {N} khung sau {time.time() - t_start:.0f}s → ghép video + âm thanh")

    # concat + audio
    lst = tmp / "list.txt"
    segs = sorted(tmp.glob("seg_*.mp4"))
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in segs), encoding="utf-8")
    narr = job_dir / "voice" / "narration.wav" if plan["voiced"] else None
    out = out_dir / ("preview.mp4" if preview else "final.mp4")
    a_in, fc = _audio_args(job_dir, proj, opts, total, narr, 1)
    cmd = [FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), *a_in]
    if fc:
        cmd += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-an"]
    cmd += ["-c:v", "copy", "-movflags", "+faststart", "-t", f"{total:.3f}", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffmpeg ghép lỗi: " + r.stderr[-1200:])
    for f in tmp.glob("*"):
        f.unlink()
    tmp.rmdir()
    dur = probe_duration(out)
    ctx.log(f"Xong: {out.name} ({dur:.1f} s, {time.time() - t_start:.0f}s tổng)")
    return {"file": f"output/{out.name}", "duration": round(dur, 2), "width": W, "height": H, "preview": preview, "engine": "html"}


def _safe(fn, *a):
    try:
        fn(*a)
    except BaseException:  # noqa: BLE001 - recorded in `errors` / stop flag
        pass
