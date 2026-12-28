"""Công cụ dựng hình cho dự án: dùng engine HTML-video của VideoMMO (app/hv) để chụp ảnh thế
hoặc render toàn bộ video từ plan.json.

  python -X utf8 hv_tools.py stills <plan.json> --times 5,42,99 --out <dir>
  python -X utf8 hv_tools.py render <plan.json> --out <picture.mp4> --fps 30 --workers 5 [--from 0 --to 20]
"""
from __future__ import annotations
import argparse, base64, json, math, subprocess, sys, threading, time
from pathlib import Path

ROOT = Path(r"D:\AI\VideoMMO")
HV_DIR = Path(__file__).resolve().parent / "hv"  # bản sao engine, đã sửa lông mày / dáng ngồi / hai bím
FFMPEG = "ffmpeg"


def launch(p):
    last = None
    for ch in ("chrome", "msedge", None):
        try:
            kw = {"headless": True, "args": ["--allow-file-access-from-files", "--hide-scrollbars", "--mute-audio",
                                              "--disable-background-timer-throttling", "--disable-renderer-backgrounding"]}
            if ch:
                kw["channel"] = ch
            return p.chromium.launch(**kw)
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"Không mở được Chrome/Edge headless: {last}")


def cmd_stills(args):
    from playwright.sync_api import sync_playwright
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    times = [float(x) for x in args.times.split(",")] if args.times else []
    if not times:
        d = plan["duration"]
        times = [d * i / 11 for i in range(12)]
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    W, H = args.width, args.height
    with sync_playwright() as p:
        browser = launch(p)
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto((HV_DIR / "render.html").as_uri())
        page.evaluate("([p,w,h]) => window.__load(p,w,h)", [plan, W, H])
        cdp = page.context.new_cdp_session(page)
        files = []
        for i, t in enumerate(times):
            page.evaluate("t => HV.seek(t)", t)
            page.wait_for_timeout(60)
            shot = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 88})
            fp = out / f"still_{i:02d}_{t:06.1f}.jpg"
            fp.write_bytes(base64.b64decode(shot["data"]))
            files.append(fp)
        browser.close()
    if errs:
        print("JS errors:", errs[:3])
    print("stills:", len(files), "->", out)
    # contact sheet 4 cột
    try:
        from PIL import Image, ImageDraw
        cols = 4
        tw = 480
        th = round(tw * H / W)
        rows = math.ceil(len(files) / cols)
        sheet = Image.new("RGB", (cols * tw, rows * (th + 24)), (20, 16, 18))
        dr = ImageDraw.Draw(sheet)
        for i, fp in enumerate(files):
            im = Image.open(fp).convert("RGB").resize((tw, th))
            x, y = (i % cols) * tw, (i // cols) * (th + 24)
            sheet.paste(im, (x, y))
            dr.text((x + 6, y + th + 4), f"{times[i]:.1f}s", fill=(240, 220, 160))
        sp = out / "sheet.jpg"
        sheet.save(sp, quality=88)
        print("sheet:", sp)
    except Exception as e:  # noqa: BLE001
        print("sheet loi:", e)


def cmd_render(args):
    from playwright.sync_api import sync_playwright
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    out = Path(args.out).resolve()
    W, H = args.width, args.height
    fps = args.fps
    t_from = args.start if args.start is not None else 0.0
    t_to = args.end if args.end is not None else plan["duration"]
    N0 = int(math.floor(t_from * fps)); N1 = int(math.ceil(min(t_to, plan["duration"]) * fps))
    N = N1 - N0
    workers = args.workers
    chunk = math.ceil(N / workers)
    tmp = out.parent / (out.stem + "_tmp")
    tmp.mkdir(parents=True, exist_ok=True)
    for f in tmp.glob("*"):
        f.unlink()
    errors = []
    stop = threading.Event()
    done = [0]; lock = threading.Lock(); t0 = time.time()

    def work(k):
        f0 = N0 + k * chunk; f1 = min(N1, f0 + chunk)
        if f0 >= f1:
            return
        seg = tmp / f"seg_{k:02d}.mp4"
        cmd = [FFMPEG, "-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps), "-i", "-",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(fps), str(seg)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            with sync_playwright() as p:
                browser = launch(p)
                page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto((HV_DIR / "render.html").as_uri())
                page.evaluate("([p,w,h]) => window.__load(p,w,h)", [plan, W, H])
                cdp = page.context.new_cdp_session(page)
                for f in range(f0, f1):
                    if stop.is_set():
                        break
                    page.evaluate("t => HV.seek(t)", f / fps)
                    shot = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 88, "optimizeForSpeed": True})
                    proc.stdin.write(base64.b64decode(shot["data"]))
                    with lock:
                        done[0] += 1
                        if done[0] % 300 == 0:
                            el = time.time() - t0; print(f"{done[0]}/{N} frames ({done[0]/el:.1f} fps)", flush=True)
                browser.close()
            proc.stdin.close()
            proc.wait()
        except Exception as e:  # noqa: BLE001
            errors.append(f"{type(e).__name__}: {e}")
            stop.set(); proc.kill()

    threads = [threading.Thread(target=lambda k=k: work(k), daemon=True) for k in range(workers)]
    for t in threads: t.start()
    for t in threads: t.join()
    if errors:
        print("ERRORS:", errors[:3]); return 1
    segs = sorted(tmp.glob("seg_*.mp4"))
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in segs), encoding="utf-8")
    r = subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], capture_output=True, text=True)
    if r.returncode != 0:
        print("concat loi:", r.stderr[-500:]); return 1
    for f in tmp.glob("*"): f.unlink()
    tmp.rmdir()
    print(f"OK {out} | {N} frames in {time.time()-t0:.0f}s ({(N)/(time.time()-t0):.1f} fps) | {N/fps:.1f}s video")
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stills"); s.add_argument("plan"); s.add_argument("--times", default=""); s.add_argument("--out", required=True); s.add_argument("--width", type=int, default=1280); s.add_argument("--height", type=int, default=720)
    r = sub.add_parser("render"); r.add_argument("plan"); r.add_argument("--out", required=True); r.add_argument("--fps", type=int, default=30); r.add_argument("--workers", type=int, default=5); r.add_argument("--width", type=int, default=1280); r.add_argument("--height", type=int, default=720); r.add_argument("--start", type=float, default=None); r.add_argument("--end", type=float, default=None)
    args = ap.parse_args()
    if args.cmd == "stills": cmd_stills(args)
    else: sys.exit(cmd_render(args))


if __name__ == "__main__":
    main()
