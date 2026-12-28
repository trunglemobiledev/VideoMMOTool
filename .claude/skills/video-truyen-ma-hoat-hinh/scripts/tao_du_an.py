# -*- coding: utf-8 -*-
"""Tạo dự án mới từ khung mẫu: python -X utf8 tao_du_an.py workspace/truyen-ma-ten-truyen"""
import json, shutil, sys
from pathlib import Path
S = Path(__file__).resolve().parents[1]; d = Path(sys.argv[1]).resolve()
if d.exists() and any(d.iterdir()): raise SystemExit(f"Da co san: {d}")
shutil.copytree(S / "assets" / "khung-du-an", d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__")); shutil.copytree(S / "assets" / "fonts", d / ".build" / "fonts", dirs_exist_ok=True)
(d / "du_an.json").write_text(json.dumps({"skill": S.as_posix()}, ensure_ascii=False), encoding="utf-8")
print("OK", d, "\nViet tiep: kich_ban.py, boi_canh.py (xem references/a-roll-b-roll.md)")
