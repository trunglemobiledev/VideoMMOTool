# -*- coding: utf-8 -*-
"""timeline.json + phân cảnh -> .build/plan.json (hình) và .build/cues.json (nhạc, nền, tiếng động khớp từng khung).
Dự án khai báo trong kich_ban.py: SEGS, và trong boi_canh.py: SETS, CAST, ROLE, AM_NEN."""
from __future__ import annotations
import json, re
from pathlib import Path
from kich_ban import SEGS
from boi_canh import SETS, CAST, ROLE, AM_NEN

HERE = Path(__file__).resolve().parent; BUILD = HERE / ".build"
KHO = next(p / "assets" / "sounds" for p in [Path(json.loads((HERE / "du_an.json").read_text(encoding="utf-8"))["skill"])])
LIB = json.loads((KHO / "am-thanh.json").read_text(encoding="utf-8"))["am_thanh"]
SINH = {"riser", "hit", "gong", "thunder", "heartbeat", "wind", "whisper", "footsteps"}
tl = json.loads((BUILD / "timeline.json").read_text(encoding="utf-8")); total = tl["total_duration"]
texts = [s for s in SEGS if "text" in s]; assert len(texts) == len(tl["segments"]), (len(texts), len(tl["segments"]))

raw, segat = [], []  # (khung, người nói, đoạn, bắt đầu)
for s, g in zip(texts, tl["segments"]):
    C = g["sentences"]; u = 0.0; assert abs(sum(q["n"] for q in s["shots"]) - len(C)) < .01, (g["id"], s["text"][:50])
    segat.append((s, C[0]["start"], C[-1]["end"]))
    for q in s["shots"]:
        i = min(int(u + 1e-6), len(C) - 1); f = max(0., u - i); f = 0 if f < .01 else f
        raw.append((q, s["speaker"], C, C[i]["start"] + f * (C[i]["end"] - C[i]["start"]) if f else C[i]["start"] - .28)); u += q["n"]
st = [0.0] + [round(r[3], 3) for r in raw[1:]]
for k in range(1, len(st)): assert st[k] > st[k - 1], ("khung chong nhau", k, raw[k][0]["set"], st[k - 1], st[k])

scenes, cues, bad = [], [], set()
def cue(t, at=None, g=-14, **k):
    if t not in LIB and t not in SINH: bad.add(t); return
    cues.append(dict({"type": t, "gain_db": g}, **({"at": round(max(0, at), 2)} if at is not None else {}), **{a: (round(b, 2) if isinstance(b, float) else b) for a, b in k.items()}))
MAC = {"don_sau_tram": -9, "don_tram": -11, "don_cang": -10, "don_cao": -11, "don_vua": -12, "giat_minh": -10, "tram_sut": -9, "dan_rit": -14, "hut_nguoc": -13, "vut_qua": -20, "gong": -17, "riser": -17}
for k, (q, spk, C, a) in enumerate(raw):
    a, b = st[k], st[k + 1] if k + 1 < len(raw) else round(total, 3); acts = []
    for x in q["actors"]:
        x = dict(x)
        if x["cast"] in ROLE.get(spk, ()) and "sepia" not in q["fx"]: x["talk"] = [[max(t["start"], a), min(t["end"], b)] for t in C if t["end"] > a and t["start"] < b]
        acts.append(x)
        if x["action"] in ("walk", "run") and not any("buoc" in f or "chay" in f for f in q["sfx"]) and x.get("tieng", 1): cue("chay_dat" if x["action"] == "run" else "buoc_dat", a, -21, to=b, fade_in=.1, fade_out=.3)
    cam = {"preset": q["cam"], "amount": q["amt"]}; e = dict(q["k"])
    for z in ("handheld", "delay"):
        if z in e: cam[z] = e.pop(z)
    if q["focus"]: cam["focus"] = q["focus"]
    if q["at"]: cam["at"] = list(q["at"])
    if q["cam"] == "crash" or e.get("tr") == "whip": cue("vut_qua", a + cam.get("delay", 0) - .1, -20)
    scenes.append({"id": f"sc{k:03d}", "loai": q["loai"], "start": a, "end": b, "set": q["set"], "actors": acts, "fx": q["fx"], "camera": cam, **e})
    for f in q["sfx"]:
        m = re.fullmatch(r"([a-z_0-9]+)(?:@(\$|\^)?(-?[\d.]+)?)?(?::(-?\d+(?:\.\d+)?))?", f); assert m, f
        t, kieu, off, g = m[1], m[2], float(m[3] or 0), float(m[4]) if m[4] else MAC.get(m[1], -15)
        if kieu: # đỉnh rơi vào mốc
            p = (b if kieu == "$" else a) + off; d = LIB[t]["dinh"] if t in LIB else 0; cue(t, max(0, p - d), g)
        else: cue(t, a + off, g)
# âm nền theo bối cảnh: khung liền nhau cùng nền thì nối thành một dải
def dai(ds, gl, neo):  # ds: (tên, a, b, gain)
    o = []
    for t, a, b, g in ds:
        c = next((c for c in reversed(o) if c[0] == t and c[3] == g and a - c[2] < gl), None)
        if c: c[2] = b
        else: o.append([t, a, b, g])
    for t, a, b, g in o: cue(t, a - .2, g, to=min(b + .3, total), fade_in=.5 if neo else 1.6, fade_out=.8 if neo else 2.4, **({"neo": "rms"} if neo else {}))
nen = []
for s in scenes:
    for pre, v in AM_NEN.items():
        if re.fullmatch(pre, s["set"]): nen += [(t, s["start"], s["end"], g) for t, g in v]; break
dai(nen, 5.0, True)
nh, cur = [], None
for k, (s, a, b) in enumerate(segat):
    if s["nhac"] is not None: cur = s["nhac"]
    e = segat[k + 1][1] if k + 1 < len(segat) else total
    if cur: t, _, g = cur.partition(":"); nh.append((t, a, e, float(g or -19)))
dai(nh, 1.0, False)
assert not bad, ("khong co am thanh", bad)
miss = {s["set"] for s in scenes} - set(SETS); assert not miss, ("thieu boi canh", miss)
miss = {a["cast"] for s in scenes for a in s["actors"]} - set(CAST); assert not miss, ("thieu nhan vat", miss)
used = {s["set"] for s in scenes}
plan = {"duration": round(total, 3), "voiced": True, "xfade": .3, "watermark": "BÁCH QUỶ DẠ HÀNH", "style": {"sub_size": .046}, "sets": {k: v for k, v in SETS.items() if k in used}, "cast": CAST, "scenes": scenes, "cues": [], "cards": []}
(BUILD / "plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
cues.sort(key=lambda c: c["at"]); (HERE / "cues.json").write_text(json.dumps({"bed_db": -25, "duck_db": 3.5, "cues": cues}, ensure_ascii=False, indent=0), encoding="utf-8")
print("khong dung:", sorted(set(SETS) - used))
import kiem_tra_nhip  # noqa: E402,F401
