# -*- coding: utf-8 -*-
"""Chạy trọn khâu xuất sau khi đã duyệt ảnh thử: hình (n luồng) → nối → phụ đề, tựa → âm thanh → ghép → short.
Dùng: python xuat_het.py [số luồng, mặc định 3]   Nhật ký: .build/xuat.log. Chạy lại thì bỏ qua đoạn hình đã xong."""
import json, subprocess, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent; B = H / ".build"; PY = [sys.executable, "-X", "utf8"]
S = next(p / ".claude/skills/video-truyen-ma-hoat-hinh/scripts" for p in H.parents if (p / ".claude/skills/video-truyen-ma-hoat-hinh/scripts").exists())
import kich_ban as K
log = open(B / "xuat.log", "w", encoding="utf-8")


def chay(*a):
    t = time.time(); r = subprocess.run([*PY, *map(str, a)], cwd=H, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log.write(f"$ {a}\n{r.stdout}\n{r.stderr}\n"); log.flush()
    print(Path(str(a[0])).name, "rc", r.returncode, f"{time.time()-t:.0f}s |", *((r.stdout.strip().splitlines() or [""])[-2:]), flush=True)
    if r.returncode: print(r.stderr[-900:]); sys.exit(1)


n = int(sys.argv[1]) if len(sys.argv) > 1 else 3; t0 = time.time()
(B / "parts").mkdir(exist_ok=True)
cu = B / "parts" / "plan.txt"; ma = str(hash_ := __import__("hashlib").md5((B / "plan.json").read_bytes()).hexdigest())
if not cu.exists() or cu.read_text() != ma:
    for f in (B / "parts").glob("part_*.mp4"): f.unlink()  # kế hoạch đã đổi: khúc hình cũ không dùng được
    cu.write_text(ma)
for lan in range(3):  # Chrome thỉnh thoảng lỗi chụp khung: chạy lại, khúc nào xong rồi thì tự bỏ qua
    ds = [subprocess.Popen([*PY, "render_chunks.py", str(i), str(n)], cwd=H, stdout=open(B / f"luong{i}.log", "a" if lan else "w", encoding="utf-8"), stderr=subprocess.STDOUT) for i in range(n)]
    if not any([p.wait() for p in ds]): break
    print("render loi, thu lai", lan + 1, flush=True); time.sleep(4)
else: print("LOI render, xem .build/luong*.log"); sys.exit(1)
print("hinh xong", f"{time.time()-t0:.0f}s", flush=True)
chay("render_chunks.py"); chay(S / "lam_phu_de.py", ".build"); chay(S / "lam_tieu_de.py", ".build", "--title", K.TITLE, "--location", K.LOCATION); chay("hau_ky.py")
chay(S / "audio_design.py", ".build", "--cues", "cues.json", "-o", ".build/mix.wav"); chay("ghep.py")
if (H / "short.json").exists(): chay(S / "lam_short.py", ".")
if (H / "short2.json").exists(): chay(S / "lam_short.py", ".", "--config", "short2.json", "-o", "short2.mp4")  # kiểu B: vào thẳng cao trào
print("XONG", f"{time.time()-t0:.0f}s")
