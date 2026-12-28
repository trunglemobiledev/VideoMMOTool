"""Kiểm tra plan.json (engine HTML-video app/hv) trước khi render để bắt lỗi đồ họa
kiểu "nhân vật mất 2 mắt chỉ còn 1 con mắt".

Chạy:
    .venv\\Scripts\\python.exe -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/kiem_tra_plan.py \
        workspace/ten-video/.build/plan.json

Lỗi kinh điển bị bắt:
  - actor.look là CHUỖI ("right", "left"...) thay vì số -1/0/+1 -> trong chars.js
    look * 4 = NaN, hai mắt biến mất, còn cái miệng mở ở giữa trông như "1 con mắt".
  - cast không có trong plan.cast, set không có trong plan.sets, expr/pose/action lạ,
    khoảng talk [[start,end]] vượt ra ngoài cảnh.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

EXPRS = {"neutral", "happy", "sad", "angry", "scared", "surprised", "worried", "crying", "sleepy", "smirk"}
POSES = {"stand", "sit"}
ACTIONS = {"idle", "nod", "tremble", "jump", "bow", "sway", "float", "walk_in_left", "walk_in_right",
           "walk_out_left", "walk_out_right", "walk", "run", "shake"}
ARMS = {"auto", "down", "hold", "face", "up", "point", "akimbo", "pray", "wave"}
FX = {"night", "lamp", "red", "cold", "sepia", "dark", "fog", "rain", "smoke", "dust", "flicker",
      "lightning", "rays", "glow", "vignette", "grain", "shake", "letterbox", "moon", "warm", "torch", "bw", "heart",
      "embers", "fireflies", "leaves", "ash", "splash", "motes", "handheld"}
CAMS = {"push_in", "pull_out", "pan_left", "pan_right", "wide", "medium", "close", "tilt_up", "static", "shake",
        "tilt_down", "dolly", "crash", "dutch", "aroll", "slide_left", "slide_right", "drop"}


def check(plan_path: Path) -> int:
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    errors: list[str] = []
    warns: list[str] = []
    cast = plan.get("cast") or {}
    sets = plan.get("sets") or {}
    scenes = plan.get("scenes") or []
    # --- thương hiệu kênh: watermark phải là BÁCH QUỶ DẠ HÀNH
    brand_path = Path(__file__).resolve().parents[1] / "assets" / "brand.json"
    brand = {}
    if brand_path.exists():
        try:
            brand = json.loads(brand_path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            brand = {}
    wm_expected = brand.get("watermark") or "BÁCH QUỶ DẠ HÀNH"
    wm = (plan.get("watermark") or "").strip()
    if not wm:
        warns.append(f"plan.watermark trống — phải là '{wm_expected}' (mark kênh góc phải trên)")
    elif wm != wm_expected:
        warns.append(f"plan.watermark='{wm}' khác mặc định kênh '{wm_expected}'")
    if not scenes:
        errors.append("plan không có scenes")
    total = plan.get("duration") or (max((s.get("end", 0) for s in scenes), default=0))
    prev_end = -1.0
    n_actors = 0
    for si, sc in enumerate(scenes):
        sid = sc.get("id", f"scene{si}")
        if sc.get("set") not in sets:
            errors.append(f"{sid}: set '{sc.get('set')}' không có trong plan.sets")
        a, b = float(sc.get("start", 0)), float(sc.get("end", 0))
        if b <= a:
            errors.append(f"{sid}: start {a} >= end {b}")
        if a < prev_end - 0.05:
            warns.append(f"{sid}: start {a:.2f} chồng lên cảnh trước ({prev_end:.2f})")
        prev_end = max(prev_end, b)
        if not sc.get("actors") and sc.get("loai") is None:
            warns.append(f"{sid}: cảnh trống, không có nhân vật")
        fx = sc.get("fx") or []
        for f in fx:
            if f not in FX:
                errors.append(f"{sid}: fx lạ '{f}'")
        cam = (sc.get("camera") or {}).get("preset")
        if cam and cam not in CAMS:
            errors.append(f"{sid}: camera preset lạ '{cam}'")
        for ai, act in enumerate(sc.get("actors") or []):
            n_actors += 1
            tag = f"{sid}.actor[{ai}] {act.get('cast')}"
            if act.get("cast") not in cast:
                errors.append(f"{tag}: cast không có trong plan.cast")
            if "look" in act:
                v = act["look"]
                if isinstance(v, bool) or not isinstance(v, (int, float)):
                    errors.append(f"{tag}: look={v!r} phải là SỐ -1/0/+1 (chuỗi 'right'/'left' gây NaN -> MẤT 2 MẮT!)")
                elif not (-1 <= v <= 1):
                    warns.append(f"{tag}: look={v} ngoài [-1,1]")
            expr = act.get("expr", "neutral")
            if expr not in EXPRS:
                errors.append(f"{tag}: expr lạ '{expr}'")
            pose = act.get("pose", "stand")
            if pose not in POSES:
                errors.append(f"{tag}: pose lạ '{pose}'")
            action = act.get("action", "idle")
            if action not in ACTIONS:
                errors.append(f"{tag}: action lạ '{action}'")
            arms = act.get("arms", "auto")
            if arms not in ARMS:
                errors.append(f"{tag}: arms lạ '{arms}'")
            for key in ("size", "depth", "x"):
                if key in act and (isinstance(act[key], bool) or not isinstance(act[key], (int, float))):
                    errors.append(f"{tag}: {key}={act[key]!r} phải là số")
            x = act.get("x", 0.5)
            if isinstance(x, (int, float)) and not (-0.05 <= x <= 1.05):
                warns.append(f"{tag}: x={x} ngoài khung")
            for iv in act.get("talk") or []:
                try:
                    ta, tb = float(iv[0]), float(iv[1])
                except Exception:  # noqa: BLE001
                    errors.append(f"{tag}: talk interval sai định dạng {iv!r}")
                    continue
                if tb <= ta:
                    errors.append(f"{tag}: talk [{ta},{tb}] sai thứ tự")
                if ta < a - 0.3 or tb > b + 0.3:
                    warns.append(f"{tag}: talk [{ta:.1f},{tb:.1f}] lấn ngoài cảnh [{a:.1f},{b:.1f}]")
    print(f"plan: {plan_path}")
    # --- chống "nhân vật đứng im nhìn thẳng": đo cử chỉ, cỡ cảnh, sương
    if scenes:
        co_nguoi = [s for s in scenes if s.get("actors")] or scenes; n = len(scenes)
        moving = sum(any(a.get("arms", "auto") not in ("auto", "down") or a.get("action", "idle") != "idle"
                         for a in s.get("actors") or []) for s in co_nguoi) / len(co_nguoi)  # B-roll không người không tính
        cams: dict = {}
        for s in scenes:
            c = (s.get("camera") or {}).get("preset") or "static"
            cams[c] = cams.get(c, 0) + 1
        top, cnt = max(cams.items(), key=lambda kv: kv[1])
        fog = sum("fog" in (s.get("fx") or []) for s in scenes) / n
        print(f"nhịp hình: {moving:.0%} cảnh có người có cử chỉ/hành động | cỡ cảnh nhiều nhất '{top}' {cnt / n:.0%} | sương {fog:.0%}")
        if moving < 0.35:
            warns.insert(0, f"chỉ {moving:.0%} cảnh có cử chỉ/hành động (cần ≥ 35%): dùng arms point/hold/face/up/pray/wave/akimbo, "
                            "action nod/tremble/bow/walk_*/float")
        if cnt / n > 0.45:
            warns.insert(0, f"{cnt / n:.0%} cảnh cùng cỡ '{top}' (nên ≤ 45%): xen wide, close, push_in, pan")
        if fog > 0.35:
            warns.insert(0, f"{fog:.0%} cảnh có sương (nên ≤ 35%): sương làm mờ nhân vật, chỉ dùng khi ma hiện/ngoài trời đêm")
    print(f"plan: {plan_path}")
    print(f"  {len(scenes)} cảnh, {n_actors} actor, {len(cast)} cast, {len(sets)} set, {total:.1f}s")
    if errors:
        print(f"\nLỖI ({len(errors)}):")
        for e in errors[:40]:
            print("  -", e)
    else:
        print("  Không có lỗi cấu trúc đồ họa.")
    if warns:
        print(f"\nCẢNH BÁO ({len(warns)}):")
        for w in warns[:20]:
            print("  -", w)
    print("\nNhớ nhìn ảnh thế cận mặt: mỗi nhân vật phải có ĐỦ 2 MẮT (hoặc 2 nét nhắm khi 'sleepy'/" +
          "'happy'/'crying'), không được chỉ còn cái miệng ở giữa.")
    return 1 if errors else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", type=Path)
    args = ap.parse_args()
    return check(args.plan)


if __name__ == "__main__":
    raise SystemExit(main())
