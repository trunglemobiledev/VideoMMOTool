"""Ghép picture.mp4 + phụ đề + tựa + mix.wav -> video.mp4 (mờ dần đầu và cuối).
Tiếng: giới hạn đỉnh ở 192 kHz, nén AAC 320k, đo lại; còn quá -0,8 dBTP thì hạ trần rồi nén lại (AAC hay đội đỉnh ở tiếng vỗ, tiếng đập).
argv "tieng": chỉ thay tiếng của video.mp4 đã có, không dựng lại hình."""
import json, re, subprocess, sys
from pathlib import Path
B = Path(".build")
def ff(*a): return subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostats", *a], cwd=B, capture_output=True, text=True, encoding="utf-8", errors="replace")
def dinh(f): return float(re.search(r"True peak:\s+Peak:\s+(-?[\d.]+)", ff("-i", f, "-af", "ebur128=peak=true", "-f", "null", "-").stderr)[1])
tran = .75
for _ in range(6):
    r = ff("-i", "mix.wav", "-af", f"aresample=192000,alimiter=limit={tran:.3f}:level=false,aresample=48000", "-c:a", "aac", "-b:a", "320k", "tieng.m4a"); assert not r.returncode, r.stderr[-800:]
    tp = dinh("tieng.m4a"); print("tran", round(tran, 3), "dinh", tp)
    if tp <= -.8: break
    tran *= 10 ** (min(-.3, -.9 - tp) / 20)
if "tieng" in sys.argv:
    r = ff("-i", "../video.mp4", "-i", "tieng.m4a", "-map", "0:v", "-map", "1:a", "-c", "copy", "-shortest", "-movflags", "+faststart", "moi.mp4"); assert not r.returncode, r.stderr[-800:]
    (B / "moi.mp4").replace("video.mp4")
else:
    d = json.load(open(".build/timeline.json", encoding="utf-8"))["total_duration"]
    v = f"[0:v]ass=subs.ass:fontsdir=fonts,ass=titles.ass:fontsdir=fonts,fade=t=in:st=0:d=0.4,fade=t=out:st={d-1.0:.2f}:d=1.0[v]"
    r = ff("-i", "picture.mp4", "-i", "tieng.m4a", "-filter_complex", v, "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", "-movflags", "+faststart", "../video.mp4")
    if r.returncode: print(r.stderr[-800:])
print("rc", r.returncode)
