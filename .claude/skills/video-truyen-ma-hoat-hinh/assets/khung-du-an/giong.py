# -*- coding: utf-8 -*-
"""Sinh giọng đọc nhanh: chia kịch bản cho 4 tiến trình Piper điền kho câu .build/cache, rồi ghép một lượt.
Dùng: python giong.py   (thay cho piper_timeline.py script.json -o .build)"""
import json, shutil, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; B = H / ".build"; N = 4
S = next(p / ".claude/skills/video-truyen-ma-hoat-hinh/scripts/piper_timeline.py" for p in H.parents if (p / ".claude/skills/video-truyen-ma-hoat-hinh/scripts").exists())
subprocess.run([sys.executable, "-X", "utf8", "kich_ban.py"], cwd=H, check=True)
sc = json.loads((H / "script.json").read_text(encoding="utf-8")); T = [s for s in sc["segments"] if "text" in s]
(B / "cache").mkdir(parents=True, exist_ok=True); ds = []
for i in range(N):
    d = B / f"tts{i}"; (d / "cache").mkdir(parents=True, exist_ok=True); (d / "s.json").write_text(json.dumps(dict(sc, segments=T[i::N]), ensure_ascii=False), encoding="utf-8")
    for f in (B / "cache").glob("*.wav"): shutil.copy2(f, d / "cache")
    ds.append((d, subprocess.Popen([sys.executable, "-X", "utf8", str(S), str(d / "s.json"), "-o", str(d)], stdout=open(d / "log.txt", "w", encoding="utf-8"), stderr=subprocess.STDOUT)))
for d, p in ds:
    if p.wait(): print((d / "log.txt").read_text(encoding="utf-8")[-600:]); sys.exit(1)
    for f in (d / "cache").glob("*.wav"): shutil.copy2(f, B / "cache")
    shutil.rmtree(d)
r = subprocess.run([sys.executable, "-X", "utf8", str(S), "script.json", "-o", ".build"], cwd=H, capture_output=True, text=True, encoding="utf-8"); print(r.stdout.strip().splitlines()[-1] if not r.returncode else r.stderr[-600:]); sys.exit(r.returncode)
