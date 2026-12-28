"""Soát phần mở đầu, tiêu đề và kiểu kể TRƯỚC khi dựng hình (chạy ngay sau piper_timeline.py).

    .venv\\Scripts\\python.exe -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/kiem_tra_kich_ban.py ^
        workspace/ten-video --tieu-de "Ba tôi đóng hòm hai mươi năm, có một cái không ai đặt"

LỖI (thoát mã 1): câu đầu là lời chào kênh; cảnh sốc > 10 s; thiếu lời chào kênh; vào truyện sau giây 40.
CẢNH BÁO: tiêu đề không có người kể "tôi", tiêu đề > 75 ký tự hoặc còn đuôi "| Truyện ma…",
thiếu "kieu_ke", hoặc trùng kiểu kể với tập làm gần nhất.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

COLD_MAX, STORY_MAX, TITLE_MAX = 10.0, 40.0, 75
KIEU_KE = {"4-loi-ke", "mot-mach", "dieu-tra", "hoi-dap"}
BRAND = Path(__file__).resolve().parents[1] / "assets" / "brand.json"


def greeting_segment(segments: list[dict], channel: str, limit: int = 4) -> int | None:
    """Vị trí đoạn chào kênh (có tên kênh) trong vài đoạn đầu; None nếu không thấy."""
    for i, seg in enumerate(segments[:limit]):
        text = seg.get("text") or " ".join(s["text"] for s in seg.get("sentences", []))
        if channel.lower() in text.lower():
            return i
    return None


def previous_style(proj: Path) -> tuple[str, str] | None:
    others = []
    for p in proj.resolve().parent.glob("*/script.json"):
        if p.parent == proj.resolve():
            continue
        try:
            k = json.loads(p.read_text(encoding="utf-8")).get("kieu_ke")
        except (OSError, ValueError):
            continue
        if k:
            others.append((p.stat().st_mtime, p.parent.name, k))
    return max(others)[1:] if others else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("project", type=Path)
    ap.add_argument("--tieu-de", default=None, help="tiêu đề YouTube (mặc định script.json: youtube_title, rồi title)")
    a = ap.parse_args()
    tl_path = a.project / ".build" / "timeline.json"
    if not tl_path.exists():
        raise SystemExit(f"Chua co {tl_path} — chay piper_timeline.py truoc.")
    tl = json.loads(tl_path.read_text(encoding="utf-8"))
    script = json.loads((a.project / "script.json").read_text(encoding="utf-8"))
    channel = json.loads(BRAND.read_text(encoding="utf-8"))["channel"]
    err, warn = [], []

    segs = tl["segments"]
    g = greeting_segment(segs, channel)
    if g is None:
        err.append(f"không thấy lời chào '{channel}' trong 4 đoạn đầu")
    elif g == 0:
        err.append("câu đầu tiên là lời chào kênh — phải mở bằng CẢNH SỐC rồi mới chào")
    else:
        cold = segs[g - 1]["end"]
        print(f"Cảnh sốc: 0-{cold:.1f}s | chào kênh: {segs[g]['start']:.1f}-{segs[g]['end']:.1f}s")
        if cold > COLD_MAX:
            err.append(f"cảnh sốc dài {cold:.1f}s, tối đa {COLD_MAX:.0f}s")
    chapters = tl.get("chapters") or []
    if not chapters:
        err.append('chưa có {"chapter": ...} nào để đánh dấu lúc vào truyện')
    else:
        c = chapters[0]["start"]
        print(f"Vào truyện (chương đầu): giây {c:.1f}")
        if c > STORY_MAX:
            err.append(f"chương đầu bắt đầu ở giây {c:.0f}, phải trước giây {STORY_MAX:.0f}")

    title = a.tieu_de or script.get("youtube_title") or script.get("title") or ""
    if not re.search(r"(?<!\w)(tôi|tui)(?!\w)", title, re.I):
        warn.append(f"tiêu đề chưa có người kể 'tôi': {title}")
    if len(title) > TITLE_MAX:
        warn.append(f"tiêu đề {len(title)} ký tự, nên ≤ {TITLE_MAX}")
    if "|" in title:
        warn.append("tiêu đề còn đuôi sau dấu '|' — chuyển từ khóa xuống mô tả/hashtag")

    k = script.get("kieu_ke")
    if k not in KIEU_KE:
        warn.append(f"script.json chưa có \"kieu_ke\" hợp lệ ({', '.join(sorted(KIEU_KE))})")
    else:
        prev = previous_style(a.project)
        if prev and prev[1] == k:
            warn.append(f"kiểu kể '{k}' trùng tập gần nhất ({prev[0]}) — đổi kiểu để kênh không lặp khuôn")

    for name, items in (("LỖI", err), ("CẢNH BÁO", warn)):
        if items:
            print(f"\n{name} ({len(items)}):")
            for x in items:
                print("  -", x)
    if not err and not warn:
        print("Phần mở, tiêu đề, kiểu kể đều đạt.")
    return 1 if err else 0


if __name__ == "__main__":
    raise SystemExit(main())
