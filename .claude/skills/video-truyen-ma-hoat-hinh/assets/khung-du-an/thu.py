# -*- coding: utf-8 -*-
"""Vòng thử nhanh: giọng -> plan -> kiểm tra -> tờ ảnh bối cảnh (bo0-2) và cảnh diễn (sc0-4) chạy song song. argv: 'chu' = bỏ qua ảnh."""
import subprocess, sys, pathlib
P = [sys.executable, "-X", "utf8"]; S = pathlib.Path("../../.claude/skills/video-truyen-ma-hoat-hinh/scripts/kiem_tra_plan.py")
for a, n in ((["giong.py"], 1), (["make_plan.py"], 9), ([str(S), ".build/plan.json"], 4)):
    r = subprocess.run(P + a, capture_output=True, text=True, encoding="utf-8"); print("\n".join((r.stdout.strip().splitlines() or ["?"])[-n:])); 
    if r.returncode: print(r.stderr[-1500:]); sys.exit(1)
if "chu" in sys.argv: sys.exit()
v = [["sets", f"bo{i}", str(i), "3"] for i in range(3)] + [["scenes", f"sc{i}", str(i), "5"] for i in range(5)]
for k in range(0, 8, 8): [p.wait() for p in [subprocess.Popen(P + ["xem_bo.py", *a], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for a in v[k:k + 8]]]
print("anh:", sorted(str(p) for p in pathlib.Path(".build").glob("*/sheet.jpg")))
