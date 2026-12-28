# -*- coding: utf-8 -*-
"""Khâu cuối, chạy nền: dựng hình (3 luồng) và nghe soát lời (2 luồng, chỉ cần narration.wav) CÙNG LÚC, xong mới soát tổng."""
import subprocess, sys, time
P = [sys.executable, "-X", "utf8"]; t = time.time()
for f in __import__("glob").glob(".build/asr_*.json"): __import__("os").remove(f)  # bản soát cũ
for a in (["kich_ban.py"], ["thu.py", "chu"]):  # sửa kịch bản/bối cảnh sau lần thử cuối vẫn phải vào video
    r = subprocess.run(P + a, capture_output=True, text=True, encoding="utf-8")
    if r.returncode or (a[0] == "thu.py" and "Không có lỗi" not in r.stdout): print(r.stdout[-1500:], r.stderr[-900:]); sys.exit("LOI dung plan")
nghe = [subprocess.Popen(P + ["soat_loi.py", str(i), "2"], stdout=open(f".build/asr{i}.log", "w", encoding="utf-8"), stderr=subprocess.STDOUT) for i in range(2)]
r = subprocess.run(P + ["xuat_het.py", "3"]); [p.wait() for p in nghe]
if r.returncode: sys.exit("LOI xuat")
subprocess.run(P + ["soat_cuoi.py"]); print("TRON", round(time.time() - t), "s")
