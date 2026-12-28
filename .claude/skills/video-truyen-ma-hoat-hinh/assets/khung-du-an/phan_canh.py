# -*- coding: utf-8 -*-
"""Ngôn ngữ phân cảnh: mỗi đoạn lời đọc mang sẵn danh sách khung hình, tiếng động và nhạc.

  noi(n, "nhanvat", "boicanh", ...)  A-ROLL  người nói/phản ứng, khung ngực, phông nhoè
  B(n, "b_can_canh", ...)            B-ROLL  cận cảnh chèn, không có người đứng
  S(n, "boicanh", A(...), ...)       CẢNH DIỄN  toàn/trung cảnh có hành động

n = số câu; được chia lẻ (S(.4), B(.6) = hai khung trong một câu), tổng của đoạn phải bằng số câu.
sfx (chuỗi hoặc danh sách): "chuong_xe" đầu khung | "chuong_xe@.8" sau 0.8 s | "don_tram@$" đỉnh rơi đúng cuối khung
    | "don_cang@^.3" đỉnh rơi ở 0.3 s | thêm ":-9" để đặt độ to (dB so với giọng). "" = khung im.
nhac= trong seg(): nhạc nền từ đoạn này tới khi có giá trị khác; "" = tắt nhạc (im lặng cũng là hiệu ứng)."""
from __future__ import annotations
import json, re

SEGS: list[dict] = []
TRE_EM: set[str] = set()  # nhân vật nhỏ con: tự phóng to khi quay ngực


def A(cast, x, expr="neutral", arms="auto", look=0, pose="stand", size=1.0, action="idle", depth=0.0, **k):
    """k: to (đích của walk/run), rim, sil, blur, glow, fade=[từ,tới,trễ], op, top (đỉnh đầu, 0-1)."""
    return dict(cast=cast, x=x, expr=expr, arms=arms, look=look, pose=pose, size=size, action=action, depth=depth, **k)


CU_CHI = {  # cử chỉ tự gán theo cảm xúc khi kịch bản không ghi arms/action (tránh nhân vật đứng im)
    "scared": (("face", "tremble"), ("auto", "tremble"), ("hold", "tremble")), "surprised": (("face", "idle"), ("up", "tremble"), ("auto", "nod")),
    "crying": (("face", "tremble"), ("auto", "bow"), ("hold", "tremble")), "sad": (("auto", "bow"), ("hold", "nod"), ("auto", "nod")),
    "worried": (("hold", "nod"), ("face", "idle"), ("auto", "nod")), "angry": (("point", "nod"), ("akimbo", "nod"), ("akimbo", "tremble")),
    "happy": (("auto", "nod"), ("wave", "idle"), ("akimbo", "nod")), "neutral": (("auto", "nod"), ("akimbo", "idle"), ("hold", "nod")), "smirk": (("akimbo", "nod"),)}
_DEM: dict[str, int] = {}


def _cu_chi(a):
    """Ghi arms="down" để giữ nhân vật đứng im có chủ ý."""
    if a["arms"] == "auto" and a["action"] == "idle" and a["pose"] == "stand" and not a.get("sil") and a.get("op", 1) == 1 and a["expr"] in CU_CHI:
        i = _DEM.get(a["expr"], 0); _DEM[a["expr"]] = i + 1; ds = CU_CHI[a["expr"]]; a["arms"], a["action"] = ds[i % len(ds)]
    return a


def S(n, set_, *actors, fx=("vignette",), cam="push_in", focus=None, at=None, amt=1.0, sfx=(), loai=None, **k):
    """k: tr (fade|cut|black|flash|whip), blur, dim, torch, lampx, handheld, delay, near."""
    kind = loai or ("C" if actors else "T")
    for a in actors[:1] if kind == "A" else actors: _cu_chi(a)  # người nghe nhoè phía trước (A-roll) giữ yên
    return dict(n=n, set=set_, actors=list(actors), fx=list(fx), cam=cam, focus=focus, at=at, amt=amt, sfx=[sfx] if isinstance(sfx, str) else list(sfx), loai=kind, k=k)


def B(n, set_, cam="push_in", at=(.5, .5), fx=("vignette",), tr="cut", **k):
    return S(n, set_, cam=cam, at=at, fx=fx, tr=tr, loai="B", **k)


def noi(n, cast, set_, expr="neutral", x=.5, look=0, arms="auto", size=2.9, top=.13, blur=9, dim=.72, fx=("motes", "vignette"), them=(), tr="cut", cam="aroll", rim=True, **k):
    """A-roll. them: nhân vật thứ hai (A(...)), ví dụ vai người nghe nhoè phía trước."""
    if cast in TRE_EM: size *= 1.3
    ks = {q: k.pop(q) for q in ("action", "glow", "fade", "op", "sil", "gesture", "rim_side") if q in k}
    return S(n, set_, A(cast, x, expr=expr, look=look, arms=arms, size=size, top=top, rim=rim, **ks), *them, cam=cam, focus=cast, blur=blur, dim=dim, fx=fx, tr=tr, loai="A", **k)


def ch(title):
    SEGS.append({"chapter": title})


def _chia(shots, n):
    """Tổng n của các khung lệch số câu thì co giãn lại cho khớp, mốc nào gần đầu câu thì kéo về đúng đầu câu."""
    t = sum(q["n"] for q in shots)
    if not shots or abs(t - n) < .01: return
    u, m = 0., [0.]
    for q in shots: u += q["n"] * n / t; m.append(u)
    for i in range(1, len(m) - 1):
        r = round(m[i])
        if abs(m[i] - r) <= .24 and m[i - 1] + .28 < r < m[i + 1] - .28: m[i] = float(r)
    m[-1] = float(n)
    for q, a, b in zip(shots, m, m[1:]): q["n"] = b - a


def seg(speaker, text, *shots, pause=0.55, label=None, id=None, nhac=None):
    _chia(shots, dem_cau(" ".join(text.split())))
    SEGS.append({"speaker": speaker, "text": " ".join(text.split()), "pause": pause, "shots": list(shots), "label": label, "key": id, "nhac": nhac})


def dem_cau(t):
    return len(re.split(r"(?<=[.!?…])\s+", t.strip()))


def KEYS():
    return {s["key"]: i for i, s in enumerate(q for q in SEGS if "text" in q) if s["key"]}


def script(title, location, voices, label, cau=.34, doan=.55, kieu="mot-mach", yt=""):
    out = []
    for s in SEGS:
        if "chapter" in s: out.append(s); continue
        d = {"speaker": s["speaker"], "text": s["text"], "pause": s["pause"]}
        if s["label"] or label.get(s["speaker"]): d["label"] = s["label"] or label[s["speaker"]]
        out.append(d)
    return {"title": title, "kieu_ke": kieu, "youtube_title": yt or title, "location": location, "voices": voices, "sentence_silence": cau, "paragraph_silence": doan, "segments": out}


def xuat(path, sc):
    """Ghi script.json và soát: lệch số câu, còn chữ số, tên bối cảnh/nhân vật đã dùng."""
    path.write_text(json.dumps(sc, ensure_ascii=False, indent=1), encoding="utf-8"); T = [s for s in SEGS if "text" in s]
    n = sum(len(s["text"]) for s in T); sh = [q for s in T for q in s["shots"]]
    print(f"{n} ky tu ~ {n/13.6/60:.1f} phut | {len(T)} doan | {sum(1 for s in sc['segments'] if s.get('label'))} thoai | {len(sh)} khung")
    print("LECH SO CAU:", [(round(sum(q["n"] for q in s["shots"]), 2), dem_cau(s["text"]), s["text"][:60]) for s in T if abs(sum(q["n"] for q in s["shots"]) - dem_cau(s["text"])) > .01])
    print("CON CHU SO:", [s["text"][:60] for s in T if re.search(r"\d", s["text"])])
    print("boi canh:", sorted({q["set"] for q in sh})); print("nhan vat:", sorted({a["cast"] for q in sh for a in q["actors"]}))
