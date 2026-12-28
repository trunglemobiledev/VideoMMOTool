"""Render từng đoạn video (chunk) để có thể chạy tiếp nếu bị ngắt giữa chừng."""
from __future__ import annotations
import json, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE / ".build"
PLAN = BUILD / "plan.json"
PARTS = BUILD / "parts"
PARTS.mkdir(exist_ok=True)
ARG = sys.argv[1:]  # `i n`: chỉ render khúc i, i+n, ...; `ghep`: nối
ROOT = Path(r"D:\AI\VideoMMO")
PY = ROOT / ".venv" / "Scripts" / "python.exe"
TOOL = HERE / "hv_tools.py"

plan = json.loads(PLAN.read_text(encoding="utf-8"))
total = plan["duration"]
CHUNK = 70.0
ranges = []
t = 0.0
while t < total - 0.01:
    e = min(total, t + CHUNK)
    ranges.append((round(t, 2), round(e, 2)))
    t = e

def dur_of(p: Path) -> float:
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
        return float(r.stdout.strip())
    except Exception:
        return 0.0

for i, (a, b) in enumerate(ranges):
    if len(ARG) == 2 and i % int(ARG[1]) != int(ARG[0]):
        continue
    out = PARTS / f"part_{i:02d}.mp4"
    want = b - a
    if out.exists() and abs(dur_of(out) - want) < 0.5:
        print(f"skip part {i:02d} ({a:.0f}-{b:.0f})", flush=True)
        continue
    print(f"render part {i:02d}: {a:.0f} -> {b:.0f} ({want:.1f}s)", flush=True)
    t0 = time.time()
    r = subprocess.run([str(PY), "-X", "utf8", str(TOOL), "render", str(PLAN), "--out", str(out),
                        "--fps", "30", "--workers", "4", "--start", str(a), "--end", str(b)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(f"  rc={r.returncode} in {time.time()-t0:.0f}s | {(r.stdout.strip().splitlines() or [''])[-1]}", flush=True)
    if r.returncode != 0:
        print(r.stdout[-500:], r.stderr[-800:], flush=True)
        sys.exit(1)

if len(ARG) == 2:
    print("XONG LUONG", ARG[0], flush=True)
    sys.exit(0)
lst = BUILD / "parts_list.txt"
lst.write_text("".join(f"file '{(PARTS / f'part_{i:02d}.mp4').as_posix()}'\n" for i in range(len(ranges))), encoding="utf-8")
out = BUILD / "picture.mp4"
r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], capture_output=True, text=True)
print("concat rc", r.returncode, r.stderr[-300:], flush=True)
print("DONE picture.mp4", round(dur_of(out), 2), "s", flush=True)
