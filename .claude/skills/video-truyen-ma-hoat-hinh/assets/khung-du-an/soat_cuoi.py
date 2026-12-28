# -*- coding: utf-8 -*-
"""Soát bản đã xuất: tờ ảnh toàn phim và short, độ to, khúc đen/đứng hình, câu Whisper nghe lệch nhiều. Kết quả ở .build/ks_*."""
import glob, json, re, subprocess
F = ["ffmpeg", "-hide_banner", "-y"]; d = json.load(open(".build/timeline.json", encoding="utf-8"))["total_duration"]
ds = [subprocess.Popen(F + ["-v", "error", "-i", "video.mp4", "-vf", f"fps=1/{d/46:.2f},scale=320:-1,tile=8x6", "-frames:v", "1", ".build/ks_v.jpg"]),
      subprocess.Popen(F + ["-v", "error", "-i", "short.mp4", "-vf", "fps=1/5,scale=200:-1,tile=12x1", "-frames:v", "1", ".build/ks_s.jpg"]),
      *([subprocess.Popen(F + ["-v", "error", "-i", "short2.mp4", "-vf", "fps=1/4,scale=200:-1,tile=8x1", "-frames:v", "1", ".build/ks_s2.jpg"])] if __import__("os").path.exists("short2.mp4") else []),
      *[subprocess.Popen(F + a, stderr=open(f".build/ks_{n}.txt", "w")) for n, a in (("v", ["-i", "video.mp4", "-vf", "blackdetect=d=1.2:pix_th=.06,freezedetect=n=-55dB:d=3", "-af", "loudnorm=print_format=summary", "-f", "null", "-"]), ("s", ["-i", "short.mp4", "-af", "loudnorm=print_format=summary", "-f", "null", "-"]))]]
[p.wait() for p in ds]
for n in "vs": print(n, re.findall(r"Duration: [\d:.]+|Input Integrated: +\S+|Input True Peak: +\S+|black_start\S+ \S+|freeze_start: \S+", open(f".build/ks_{n}.txt", errors="replace").read()))
A = [q for f in glob.glob(".build/asr_*.json") for q in json.load(open(f, encoding="utf-8"))]; T = {g["id"]: g for g in json.load(open(".build/timeline.json", encoding="utf-8"))["segments"]}
print("nghe", len(A), "/", len(T), "doan")
for q in sorted(A, key=lambda q: q["ratio"]):
    if q["ratio"] < .78: print(q["id"], q["ratio"], T[q["id"]]["text"][:60], q["diff"][:8])
