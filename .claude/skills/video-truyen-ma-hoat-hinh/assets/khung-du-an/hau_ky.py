# -*- coding: utf-8 -*-
"""Sau lam_phu_de/lam_tieu_de: cắt dòng phụ đề chồng nhau, dời tựa về lúc đọc tên kênh, chữ nhãn to hơn, hiện email cuối phim."""
import json, re
from kich_ban import KEYS as _K; KEYS = _K() if callable(_K) else _K
T = json.load(open(".build/timeline.json", encoding="utf-8")); G = {g["id"]: g["sentences"] for g in T["segments"]}
giay = lambda s: sum(float(v) * k for v, k in zip(s.split(":"), (3600, 60, 1)))
chu = lambda t: f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
CO = G[KEYS["cam_on"]]
# 1) phụ đề
p = ".build/subs.ass"; L = open(p, encoding="utf-8").read().split("\n"); D = [i for i, l in enumerate(L) if l.startswith("Dialogue:")]; n = 0
for i, j in zip(D, D[1:]):
    a = L[i].split(",", 9); b = L[j].split(",", 9)
    if giay(a[2]) > giay(b[1]) - .01:
        a[2] = chu(giay(b[1]) - .02); L[i] = ",".join(a); n += 1
open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L))
loi = [L[i][:40] for i, j in zip(D, D[1:]) if giay(L[i].split(",")[2]) > giay(L[j].split(",")[1])]
# 2) tựa: bắt đầu lúc đọc tên kênh, hết khi đọc xong tên truyện
p = ".build/titles.ass"; s = open(p, encoding="utf-8").read(); L = s.rstrip("\n").split("\n"); D = [i for i, l in enumerate(L) if l.startswith("Dialogue:")]
b0, e0 = G[KEYS["ten"]][0]["start"] - .1, G[KEYS["ten"]][-1]["end"] + .15
for k, i in enumerate(D):
    a = L[i].split(",", 9); a[1] = chu(b0 + (0, .15, .35)[k]); a[2] = chu(e0); a[9] = a[9].replace("\\fs15", "\\fs22").replace("\\pos(68,42)", "\\pos(68,36)"); L[i] = ",".join(a)
em = next(q for q in CO if "email" in q["text"])
L.append(f"Dialogue: 0,{chu(em['start'] + .4)},{chu(CO[-1]['end'] + 1.2)},Brand,,0,0,0,,{{\\an8\\pos(640,70)\\fs22\\fsp2\\c&H00FFFFFF&\\bord2.4\\shad1.4\\fad(350,450)}}GỬI CHUYỆN CỦA BẠN VỀ")
L.append(f"Dialogue: 0,{chu(em['start'] + .4)},{chu(CO[-1]['end'] + 1.2)},Brand,,0,0,0,,{{\\an8\\pos(640,104)\\fs40\\c&H004FD5FF&\\bord3.2\\shad1.4\\fad(350,450)}}steventran9697@gmail.com")
open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
print("cat", n, "dong chong; con chong:", loi, "| tua", round(b0, 2), round(e0, 2), "| email", em["start"], em["text"])
print("\n".join(L[-5:]))
