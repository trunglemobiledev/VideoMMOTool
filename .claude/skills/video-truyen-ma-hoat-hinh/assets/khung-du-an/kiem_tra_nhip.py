# -*- coding: utf-8 -*-
"""Đo nhịp dựng: tỉ lệ A-roll/B-roll, khung quá dài, bối cảnh lặp, số tiếng động mỗi phút. Chạy riêng hoặc tự chạy sau make_plan."""
import json
from collections import Counter
P = json.load(open(".build/plan.json", encoding="utf-8")); Q = json.load(open("cues.json", encoding="utf-8"))["cues"]; S = P["scenes"]; D = P["duration"]
L = lambda s: s["end"] - s["start"]; t = Counter()
for s in S: t[s["loai"]] += L(s)
print(f"{len(S)} khung / {D/60:.1f} phut | tb {D/len(S):.1f}s | " + " ".join(f"{n} {t[k]/D:.0%}" for k, n in (("A", "A-roll"), ("B", "B-roll"), ("C", "canh dien"), ("T", "toan canh"))))
ngan = [c for c in Q if "to" not in c]; print(f"tieng dong {len(ngan)} ({len(ngan)/D*60:.1f}/phut), {len({c['type'] for c in Q})} loai khac nhau; dai nen/nhac {len(Q)-len(ngan)}")
print("may quay:", dict(Counter(s["camera"]["preset"] for s in S).most_common())); print("chuyen canh:", dict(Counter(s.get("tr", "fade") for s in S)))
W = []
W += [f"khung dai {L(s):.1f}s: {s['id']} {s['set']}" for s in S if L(s) > 7.5]; W += [f"khung qua ngan {L(s):.1f}s: {s['id']} {s['set']}" for s in S if L(s) < .8]
W += [f"trung boi canh lien tiep: {a['id']} {a['set']}" for a, b in zip(S, S[1:]) if a["set"] == b["set"] and a["camera"]["preset"] == b["camera"]["preset"] and a["loai"] == b["loai"] != "A"]
W += [f"lap {n} lan: {k}" for k, n in Counter(s["set"] for s in S if s["loai"] == "B").items() if n > 4]
at = sorted(c["at"] for c in ngan); W += [f"khong co tieng dong {b-a:.0f}s tu {a:.0f}s" for a, b in zip([0] + at, at + [D]) if b - a > 25]
if not .18 <= t["A"] / D <= .42: W.append(f"A-roll {t['A']/D:.0%}: nen 18-42%")
if not .22 <= t["B"] / D <= .48: W.append(f"B-roll {t['B']/D:.0%}: nen 22-48%")
if D / len(S) > 5: W.append("khung trung binh dai hon 5s")
print("CAN XEM:" if W else "NHIP DAT", *W, sep="\n  ")
