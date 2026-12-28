"""Dựng video người que từ storyboard JSON.

  python -X utf8 nguoi_que.py ten                      # liệt kê mọi tên dùng được (bối cảnh, đạo cụ, tư thế...)
  python -X utf8 nguoi_que.py kiem  <storyboard.json>  # soát lỗi + thời lượng thật (có tạo giọng)
  python -X utf8 nguoi_que.py anh   <storyboard.json> [--chon 3,7-9]   # ảnh duyệt từng cảnh
  python -X utf8 nguoi_que.py nghe  <storyboard.json>  # Whisper nghe lại, báo chữ Piper đọc lệch
  python -X utf8 nguoi_que.py xuat  <storyboard.json> [--nhap]         # xuất <storyboard>.mp4 + .srt
Mọi file trung gian nằm ở .build-<tên storyboard>/ cạnh storyboard; cảnh không đổi thì không render lại.
"""
from __future__ import annotations

import argparse
import asyncio
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
import unicodedata
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import am_thanh as A  # noqa: E402

SKILL = Path(__file__).resolve().parents[1]
ENGINE = SKILL / "assets" / "engine"
REPO = Path(__file__).resolve().parents[4]
SIZE = {"ngang": (1920, 1080), "doc": (1080, 1920)}
SR = A.SR

# ------------------------------------------------------------------ giọng đọc
D1 = "không một hai ba bốn năm sáu bảy tám chín".split()


def _doc3(n, full):
    tr, ch, dv = n // 100, n // 10 % 10, n % 10; o = []
    if tr or full: o += [D1[tr], "trăm"]
    if ch > 1: o += [D1[ch], "mươi"]
    elif ch == 1: o.append("mười")
    elif dv and (tr or full): o.append("lẻ")
    if dv: o.append("mốt" if dv == 1 and ch > 1 else "lăm" if dv == 5 and ch else D1[dv])
    return o


def doc_so(n: int) -> str:
    if n == 0: return "không"
    g = []
    while n: g.append(n % 1000); n //= 1000
    o = []
    for i in range(len(g) - 1, -1, -1):
        if g[i]: o += _doc3(g[i], i < len(g) - 1) + ([["", "nghìn", "triệu", "tỷ"][i]] if i else [])
    return " ".join(o)


def chuan_hoa(s: str, tu_dien: dict | None = None) -> str:
    for k, v in (tu_dien or {}).items(): s = re.sub(rf"(?<!\w){re.escape(k)}(?!\w)", v, s)
    s = re.sub(r"(\d+)\s*[-–]\s*(\d+)", r"\1 đến \2", s)
    s = re.sub(r"\d{1,3}(?:\.\d{3})+", lambda m: m[0].replace(".", ""), s)
    s = re.sub(r"(\d+),(\d+)", lambda m: doc_so(int(m[1])) + " phẩy " + " ".join(D1[int(c)] for c in m[2]), s)
    s = re.sub(r"\d+", lambda m: doc_so(int(m[0])), s)
    for a, b in (("%", " phần trăm"), ("&", " và "), ("°C", " độ xê"), ("$", " đô la"), ("…", "."), ("“", ""), ("”", ""), ('"', ""), ("(", ", "), (")", ", "), ("—", ", "), ("–", ", "), (" km", " ki lô mét"), (" kg", " ki lô gam")): s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def tim_giong(name: str) -> Path:
    ds = [REPO / "data" / "piper"] + ([Path(os.environ["PIPER_VOICES"])] if os.environ.get("PIPER_VOICES") else [])
    for d in ds:
        p = d / f"{name}.onnx"
        if p.exists() and Path(str(p) + ".json").exists(): return p
    co = sorted({p.stem for d in ds if d.exists() for p in d.glob("*.onnx")})
    sys.exit(f"Không thấy giọng Piper '{name}'. Đang có: {', '.join(co) or 'chưa có giọng nào'} trong {ds[0]} (xem references/am-thanh-giong.md).")


class Giong:
    def __init__(self, cfg, build):
        self.p = tim_giong(cfg.get("name", "ngoc_huyen")); self.ls = 1 / float(cfg.get("speed", 1.08)); self.v = None; self.dir = build / "giong"; self.dir.mkdir(parents=True, exist_ok=True)

    def doc(self, text) -> np.ndarray:
        """Trả về lời đọc 48 kHz đã cắt lặng hai đầu."""
        f = self.dir / (hashlib.sha1(f"{self.p.stem}|{self.ls:.3f}|{text}".encode()).hexdigest()[:16] + ".wav")
        if not f.exists():
            try: from piper_tts import PiperVoice, SynthesisConfig
            except ImportError: from piper import PiperVoice, SynthesisConfig
            if not self.v: self.v = PiperVoice.load(str(self.p))
            with wave.open(str(f), "wb") as w: self.v.synthesize_wav(text, w, syn_config=SynthesisConfig(length_scale=self.ls))
        with wave.open(str(f)) as w: sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
        i = np.where(np.abs(x) > .012)[0]
        if len(i): x = x[max(0, i[0] - int(.02 * sr)):i[-1] + int(.05 * sr)]
        return A.signal.resample_poly(x, SR, sr)


# ------------------------------------------------------------------ mốc thời gian
CAU = []  # (giây, lời đã chuẩn hoá, sóng âm) để lệnh 'nghe' dùng


def _w(s): return sum(3.2 if c in ",;:" else 5 if c in ".!?" else 1 for c in s)
def _phang(s): return unicodedata.normalize("NFC", s).lower()


class Loi(list):
    def add(self, i, m): self.append(f"cảnh {i + 1}: {m}")


def moc(v, sh, err, i, dflt=0.0):
    """Đổi '@từ', '@từ+0.2', '50%', 'het-0.5' hoặc số -> giây tính từ đầu cảnh."""
    if v is None: return dflt
    if isinstance(v, (int, float)): return float(v)
    m = re.match(r"^(.*?)([+-]\d+(?:\.\d+)?)?$", str(v).strip()); k, off = m[1].strip(), float(m[2] or 0)
    if k.endswith("%"): return sh["dur"] * float(k[:-1]) / 100 + off
    if k == "het": return sh["dur"] + off
    if k.startswith("@"):
        hit = re.search(rf"(?<!\w){re.escape(_phang(k[1:]))}", _phang(sh.get("say", "")))
        if not hit: err.add(i, f"không thấy từ '{k[1:]}' trong lời đọc"); return dflt
        j = hit.start()
        for a, b, ta, tb in sh["_spans"]:
            if a <= j < b: return max(0, ta + (tb - ta) * _w(sh["say"][a:j]) / max(1, _w(sh["say"][a:b])) + off)
        return max(0, off)
    try: return float(k) + off
    except ValueError: err.add(i, f"mốc thời gian không hiểu: {v}"); return dflt


def ke_thua(prev):
    """Trạng thái cuối của cảnh trước để cảnh 'keep' nối tiếp."""
    acts = copy.deepcopy(prev.get("actors", [])); props = copy.deepcopy(prev.get("props", []))
    for a in acts:
        for e in a.pop("acts", []): a.update({{"holdC": "holdColor"}.get(k, k): v for k, v in e.items() if k not in ("t", "fx", "hop", "shake", "fall")})
        for m in a.pop("move", []): a["at"] = m["to"]; a["y"] = m.get("y", a.get("y", 0))
        a.pop("enter", None); a.pop("t0", None)
    acts = [a for a in acts if a.get("t1") is None]; props = [p for p in props if p.get("t1") is None]
    for p in props:
        p.pop("enter", None); p.pop("t0", None)
        if p.get("grow"): p["h"] = p.pop("grow")[1]
        if p.get("count"): p["count"] = [p["count"][1]] * 2
        for m in p.pop("move", []): p["at"] = m["to"]
        if p["type"] in ("bars", "coins"): p["delay"] = -9
    return acts, props


def lap_ke_hoach(path: Path, build: Path, nhap=False):
    sb = json.loads(path.read_text(encoding="utf-8")); fps = sb.get("fps", 30); err, warn = Loi(), Loi(); shots = copy.deepcopy(sb["shots"]); voice = sb.get("voice", {}); g = Giong(voice, build); gap = voice.get("gap", .24)
    # 1. gom lời: câu chưa hết ở cảnh này thì nối sang cảnh sau, đọc liền một hơi
    groups, cur = [], []
    for i, s in enumerate(shots):
        s["say"] = unicodedata.normalize("NFC", re.sub(r"\s+", " ", s.get("say", "")).strip()); s["_spans"] = []
        if not s["say"]:
            if cur: groups.append(cur); cur = []
            groups.append([i]); continue
        cur.append(i)
        if s["say"][-1] in ".!?…": groups.append(cur); cur = []
    if cur: groups.append(cur)
    nar = []; t = 0.0; subs = []; tu_dien = sb.get("pronounce", {})
    for gr in groups:
        if not shots[gr[0]]["say"]:
            s = shots[gr[0]]; s["start"] = t; s["_end"] = t = t + float(s.get("dur", 1.5)); continue
        # các câu trong nhóm; mỗi câu biết nó gồm những đoạn (cảnh, a, b)
        sents, buf = [], []
        for i in gr:
            tx = shots[i]["say"]; a = 0
            for m in list(re.finditer(r"[.!?…]+(?=\s|$)", tx)) + [None]:
                b = m.end() if m else len(tx)
                if tx[a:b].strip(): buf.append((i, a, b))
                if m and buf: sents.append(buf); buf = []
                a = b
        if buf: sents.append(buf)
        t += float(shots[gr[0]].get("lead", 0)); shots[gr[0]]["start"] = t - float(shots[gr[0]].get("lead", 0))
        for si, parts in enumerate(sents):
            full = " ".join(shots[i]["say"][a:b].strip() for i, a, b in parts); loi = chuan_hoa(full, tu_dien); x = g.doc(loi); d = len(x) / SR; nar.append((t, x)); CAU.append((t, loi, x)); W = sum(_w(shots[i]["say"][a:b]) for i, a, b in parts); acc = 0
            for n, (i, a, b) in enumerate(parts):
                t0 = t + d * acc / W; acc += _w(shots[i]["say"][a:b]); t1 = t + d * acc / W
                if n < len(parts) - 1:  # dời điểm cắt tới chỗ giọng lặng nhất quanh đó
                    c = int((t1 - t) * SR); r = int(.28 * SR); h = SR // 100; best = min(range(max(h, c - r), min(len(x) - h, c + r), h), key=lambda q: np.abs(x[q - h:q + h]).mean() + abs(q - c) / r * .004, default=c); t1 = t + best / SR
                    acc = (t1 - t) / d * W
                if shots[i].get("start") is None: shots[i]["start"] = t0
                shots[i]["_spans"].append([a, b, t0, t1]); subs.append({"start": t0, "end": t1, "text": shots[i]["say"][a:b].strip()}); shots[i]["_end"] = t1
            last = parts[-1][0]; end = si == len(sents) - 1 or sents[si + 1][0][0] != last; t += d + (float(shots[last].get("pause", gap + .06)) if end else gap); shots[last]["_end"] = t
    total = t + float(sb.get("tail", .8)); shots[-1]["_end"] = total; q = lambda x: round(x * fps) / fps
    for i, s in enumerate(shots): s["start"] = q(max(0, s["start"] - (.05 if i else 0)))
    shots[0]["start"] = 0.0; total = q(total)
    for i, s in enumerate(shots):
        s["dur"] = round((shots[i + 1]["start"] if i + 1 < len(shots) else total) - s["start"], 4)
        s["_spans"] = [[a, b, ta - s["start"], tb - s["start"]] for a, b, ta, tb in s["_spans"]]
    # 2. kế thừa + quy đổi mốc
    for i, s in enumerate(shots):
        if s.pop("keep", False) and i:
            pa, pp = ke_thua(shots[i - 1]); new = {a.get("id"): a for a in s.get("actors", [])}; s.setdefault("set", shots[i - 1].get("set")); s["_keep"] = True
            s["actors"] = [{**a, **new.pop(a.get("id"), {})} if a.get("id") else a for a in pa] + [a for a in s.get("actors", []) if a.get("id") in new]
            if "props" not in s or s.pop("keep_props", False): s["props"] = pp + s.get("props", [])
        s.setdefault("set", shots[i - 1].get("set") if i else "trong"); s.setdefault("actors", []); s.setdefault("props", []); s.setdefault("cam", {})
        for o in s["actors"] + s["props"]:
            for k in ("t0", "t1"):
                if k in o: o[k] = moc(o[k], s, err, i)
            for e in o.get("acts", []) + o.get("move", []): e["t"] = moc(e.get("t"), s, err, i)
            if "acts" in o: o["acts"].sort(key=lambda e: e["t"])
            if "delay" in o: o["delay"] = max(-9, moc(o["delay"], s, err, i) - o.get("t0", 0))
            if o.get("dur") == "het": o["dur"] = max(.3, s["dur"] - o.get("t0", 0) - o.get("delay", 0))
            for m in o.get("move", []):
                if m.get("dur") == "het": m["dur"] = max(.3, s["dur"] - m["t"])
        for a in s["actors"]: a.setdefault("id", a.get("who"))
        if s["cam"].get("to"): s["cam"]["to"]["t"] = moc(s["cam"]["to"].get("t", "45%"), s, err, i)
        if s.get("title"): s["title"].update(t=moc(s["title"].get("t"), s, err, i), t1=moc(s["title"].get("t1", "het"), s, err, i))
        s["shake"] = [moc(x, s, err, i) for x in s.get("shake", [])]; s["sfx"] = [{**(e if isinstance(e, dict) else {"name": e}), "t": moc(e.get("t") if isinstance(e, dict) else 0, s, err, i)} for e in s.get("sfx", [])]
        s.pop("_end", None)
    W, H = SIZE[sb.get("format", "ngang")]
    if nhap: W, H = W * 2 // 3 // 2 * 2, H * 2 // 3 // 2 * 2
    plan = {"title": sb.get("title", ""), "width": W, "height": H, "fps": fps, "total": total, "cast": sb.get("cast", {}), "captions": bool(sb.get("captions")), "watermark": sb.get("watermark", ""), "fadeOut": sb.get("fade_out", 0), "subs": [{**x, "start": round(x["start"], 3), "end": round(x["end"], 3)} for x in subs], "shots": shots}
    n = np.zeros(int(total * SR) + SR)
    for at, x in nar: i = int(at * SR); n[i:i + len(x)] += x[:len(n) - i]
    n = n[:int(total * SR)]; hop = SR // fps; e = np.array([np.sqrt((n[k * hop:(k + 1) * hop] ** 2).mean()) for k in range(int(total * fps))]); ref = np.percentile(e[e > .01], 88) if (e > .01).any() else 1; env = np.clip((e / ref - .12) * 1.15, 0, 1)
    return sb, plan, n, [round(float(v), 2) for v in env], err, warn


# ------------------------------------------------------------------ soát
def soat(sb, plan, N, err, warn):
    cast = set(N["cast"]) | set(plan["cast"]); S = plan["shots"]
    def chk(i, v, ds, what):
        for x in (v if isinstance(v, list) else [v]):
            if x is not None and x not in ds: err.add(i, f"{what} '{x}' không có")
    for k, c in plan["cast"].items():
        for f in ("hair", "hat", "outfit", "body"):
            if c.get(f) and c[f] not in N[f] + ["none"]: err.append(f"cast {k}: {f} '{c[f]}' không có")
        if c.get("base") and c["base"] not in N["cast"]: err.append(f"cast {k}: base '{c['base']}' không có")
    for i, s in enumerate(S):
        q = s["set"] if isinstance(s["set"], dict) else {"name": s["set"]}; chk(i, q.get("name"), N["sets"], "bối cảnh"); chk(i, q.get("light"), N["lights"], "ánh sáng"); chk(i, s.get("trans"), N["trans"], "chuyển cảnh"); c = s["cam"]
        for cc in [c] + ([c["to"]] if c.get("to") else []):
            chk(i, cc.get("shot"), N["shots"], "cỡ cảnh"); chk(i, cc.get("move"), N["moves"], "chuyển động máy"); on = cc.get("on"); ids = {o.get("id") for o in s["actors"] + s["props"]}
            for x in ([on] if isinstance(on, str) else on or []):
                if isinstance(x, str) and x not in ids: err.add(i, f"camera nhìn vào '{x}' nhưng không có id đó")
        for a in s["actors"]:
            chk(i, a.get("who"), cast, "nhân vật")
            if "at" in a and len(a["at"]) != 2: err.add(i, f"'at' của nhân vật {a.get('who')} phải là [x, z]")
            for e in [a] + a.get("acts", []):
                chk(i, e.get("pose"), N["poses"], "tư thế"); chk(i, e.get("face"), N["faces"], "nét mặt"); h = e.get("hold")
                if h and h.isascii() and h not in N["holds"] + ["none"]: err.add(i, f"đồ cầm '{h}' không có (dùng emoji cũng được)")
                if e.get("look") is not None and not isinstance(e["look"], (int, float)): err.add(i, "'look' phải là số -1..1")
        for p in s["props"]:
            chk(i, p.get("type"), N["props"], "đạo cụ"); chk(i, p.get("enter"), N["enters"], "kiểu xuất hiện")
            if p.get("at") and len(p["at"]) != 3: err.add(i, f"'at' của đạo cụ {p.get('type')} phải là [x, y, z]")
            if p.get("type") == "crowd": chk(i, p.get("pose"), N["poses"], "tư thế"); chk(i, p.get("face"), N["faces"], "nét mặt")
        for e in s["sfx"]:
            if A.ALIAS.get(e["name"], e["name"]) not in A.SFX: err.add(i, f"hiệu ứng tiếng '{e['name']}' không có")
        if s["dur"] > 7: warn.add(i, f"dài {s['dur']:.1f}s, nên tách thành 2 cảnh")
        if s["dur"] < .9: warn.add(i, f"chỉ {s['dur']:.1f}s, dễ bị giật")
        if i and json.dumps(s["cam"], sort_keys=True) == json.dumps(S[i - 1]["cam"], sort_keys=True) and s["set"] == S[i - 1]["set"]: warn.add(i, "cùng bối cảnh và cùng máy quay với cảnh trước, cắt sẽ như bị giật")
        if not s["actors"] and not s["props"]: warn.add(i, "cảnh trống, không có gì để nhìn")
    T = plan["total"]; tg = sb.get("target")
    if tg and not .88 * tg <= T <= 1.12 * tg: warn.append(f"thời lượng {T:.0f}s lệch mục tiêu {tg}s (cần {'thêm' if T < tg else 'bớt'} khoảng {abs(T - tg) * 16.5:.0f} ký tự lời đọc)")
    if sb.get("format") == "doc" and plan["subs"]:
        d = plan["subs"][0]["end"]
        if plan["subs"][0]["start"] > .3: warn.append("video ngắn phải có tiếng ngay từ khung đầu")
        if d > 7: warn.append(f"câu hook dài {d:.1f}s, nên dưới 6s")
    av = T / len(S); kt = sum(len(s["say"]) for s in S); print(f"{plan['title']}: {T:.1f}s = {int(T // 60)}:{int(T % 60):02d} | {len(S)} cảnh, trung bình {av:.1f}s | {kt} ký tự, {kt / T:.1f} ký tự/s")
    if av > 4.6: warn.append(f"trung bình {av:.1f}s/cảnh, mẫu là ~3s; nên cắt dày hơn")
    for w in warn: print("  lưu ý:", w)
    for e in err: print("  LỖI:", e)
    return not err


# ------------------------------------------------------------------ trộn tiếng
def tron(sb, plan, nar, out: Path):
    T = plan["total"]; L = int(T * SR); S = plan["shots"]; fx = np.zeros((L, 2)); rms = lambda x: np.sqrt((x[np.abs(x) > .01] ** 2).mean()) if (np.abs(x) > .01).any() else .1
    v = A._hp(nar, 85); v = v + .28 * A._bp(v, 2500, 6500) + .1 * A._bp(v, 120, 260); v /= rms(v) / .14; e = np.sqrt(A._lp(v ** 2, 14).clip(0)); v = v * np.minimum(1, (.16 / np.maximum(e, 1e-4)) ** .45); v = np.tanh(v * 1.1) / 1.1; vr = rms(v)
    def add(name, at, db=-9):
        x = A.sfx(name); i = int(max(0, at) * SR); x = x[:max(0, L - i)]; fx[i:i + len(x)] += x * vr * 3.2 * 10 ** (db / 20)
    auto = sb.get("auto_sfx", True); prev = None; same = lambda s: json.dumps(s["set"], sort_keys=True)
    for i, s in enumerate(S):
        t = s["start"]; tr = s.get("trans", "cat")
        if tr in ("vut_trai", "vut_phai", "zoom"): add("vut_nhanh", t - .14, -7)
        elif auto and i and same(s) != prev: add(["vut_nhe", "vut"][i % 2], t - .08, -17)
        prev = same(s)
        for x in s["sfx"]: add(x["name"], t + x["t"], x.get("db", -9))
        if not auto: continue
        for o in s["actors"] + s["props"]:
            t0 = t + o.get("t0", 0)
            if o.get("enter") == "bung": add("bung", t0, -13)
            elif o.get("enter") in ("trai", "phai", "tren", "duoi"): add("vut_nhanh", t0, -17)
            if o.get("grow"): [add("giay", t0 + o.get("delay", 0) + k * .5, -15) for k in range(int(o.get("dur", 2) / .5))]
            if o.get("count") and o["count"][0] != o["count"][1]: add("dem_so", t0 + o.get("delay", 0), -19)
            for m in o.get("move", []):
                if "who" in o and not m.get("slide"): [add("buoc_chan", t + m["t"] + k, -19) for k in np.arange(0, max(.5, m.get("dur", 1.5) - .5), 1.08)]
    amb = np.zeros((L, 2)); i = 0
    while i < len(S):  # tiếng nền theo từng chặng cùng bối cảnh
        j = i; nm = lambda s: s["set"]["name"] if isinstance(s["set"], dict) else s["set"]
        while j + 1 < len(S) and nm(S[j + 1]) == nm(S[i]): j += 1
        a, b = int(S[i]["start"] * SR), min(L, int((S[j]["start"] + S[j]["dur"]) * SR)); q = S[i]["set"] if isinstance(S[i]["set"], dict) else {}; x = A.ambience("dem" if q.get("night") else A.AMB.get(nm(S[i]), "phong"), (b - a) / SR, i)[:b - a]; f = min(len(x) // 2, SR // 25)
        if f: x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        amb[a:a + len(x)] += x; i = j + 1
    y = np.stack([v, v], 1) + fx + amb * vr * 10 ** (sb.get("ambience_db", -31) / 20); mood = sb.get("music", "to_mo")
    if mood and mood != "none":
        m = A.music(mood, T)[:L]; duck = 1 - .45 * np.clip(A._lp(np.abs(v), 3) / vr, 0, 1); f = int(1.2 * SR); m[-f:] *= np.linspace(1, 0, f)[:, None]; y[:len(m)] += m * duck[:len(m), None] * vr * 10 ** (sb.get("music_db", -21) / 20)
    y = y / max(1, np.abs(y).max() / .98); raw = out.with_suffix(".raw.wav")
    with wave.open(str(raw), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.2:LRA=7:print_format=json", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace"); j = json.loads(p.stderr[p.stderr.rindex("{"):p.stderr.rindex("}") + 1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", f"volume={-14 - float(j['input_i']):.2f}dB,alimiter=limit=0.86:attack=3:release=60:level=disabled", "-ar", str(SR), str(out)], check=True); raw.unlink()


# ------------------------------------------------------------------ dựng hình
class May:
    """Máy chủ nội bộ: phát engine và nhận khung hình JPEG đúng thứ tự."""
    def __init__(self):
        me = self; self.sink = {}; self.lock = threading.Lock()

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def log_message(self, *a): pass
            def _ok(self, b=b"", ct="text/plain"): self.send_response(200); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            def do_GET(self):
                f = ENGINE / (self.path.split("?")[0].strip("/") or "stage.html")
                if f.parent != ENGINE or not f.is_file(): self.send_error(404); return
                self._ok(f.read_bytes(), {".html": "text/html", ".js": "text/javascript", ".ttf": "font/ttf"}.get(f.suffix, "application/octet-stream"))
            def do_POST(self):
                b = self.rfile.read(int(self.headers["Content-Length"])); k, f = self.path[1:].split("?f="); me.sink[k].put(int(f), b); self._ok()
        S = type("S", (ThreadingHTTPServer,), {"request_queue_size": 128, "daemon_threads": True}); bo = []
        while (v := S(("127.0.0.1", 0), H)).server_port < 10100: bo.append(v)  # Chromium chặn vài cổng thấp (4045, 6000, 10080...)
        for x in bo: x.server_close()
        self.s = v;  # hàng đợi mặc định 5 làm rớt file khi nhiều trang mở cùng lúc
        self.url = f"http://127.0.0.1:{self.s.server_port}"; threading.Thread(target=self.s.serve_forever, daemon=True).start()


class Ong:
    """Ống ghi khung hình vào ffmpeg, tự xếp lại thứ tự. Luồng GPU đã là bt709 nhưng không ghi nhãn: phải setparams, không thì ffmpeg tưởng bt601 và đổi màu lần nữa."""
    def __init__(self, first, fps, out, crf, preset, hw=False):
        self.n, self.wait, self.l = first, {}, threading.Lock(); self.out = out; self.tmp = out.with_name("tmp_" + out.name)
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", *(["-f", "h264", "-framerate", str(fps), "-i", "-", "-vf", "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p"] if hw else ["-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps), "-i", "-", "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p"]), "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-g", str(fps * 2), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-threads", "3", str(self.tmp)], stdin=subprocess.PIPE)
    def put(self, f, b):
        with self.l:
            self.wait[f] = b
            while self.n in self.wait: self.p.stdin.write(self.wait.pop(self.n)); self.n += 1
    def close(self):
        self.p.stdin.close(); assert self.p.wait() == 0, "ffmpeg lỗi"; self.tmp.replace(self.out)


async def mo_trang(pw, url, plan, env):
    args = ["--use-angle=d3d11" if os.name == "nt" else "--use-angle=gl", "--enable-gpu", "--ignore-gpu-blocklist", "--disable-gpu-vsync", "--force-device-scale-factor=1"]; b = None
    for ch in ("chrome", "msedge", "chromium"):  # ưu tiên trình duyệt có sẵn trong máy, đều chạy ẩn với hồ sơ tạm
        try: b = await pw.chromium.launch(channel=ch, headless=True, args=args); break
        except Exception as e: last = e
    if not b: raise SystemExit(f"Không mở được Chrome/Edge/Chromium: {last}")
    pg = await b.new_page(viewport={"width": 640, "height": 640}); bad = []
    pg.on("console", lambda m: m.type == "error" and "favicon" not in m.text and "404" not in m.text and bad.append(m.text)); pg.on("pageerror", lambda e: bad.append(str(e))); pg.bad = bad
    for k in range(4):  # nạp lại nếu có file script chưa tới nơi
        bad.clear(); await pg.goto(url + "/stage.html")
        if await pg.evaluate("typeof NAMES==='function'"): break
        if k == 3: raise SystemExit("Trang dựng hình không nạp được: " + "; ".join(bad))
        await asyncio.sleep(.5)
    names = await pg.evaluate("NAMES()")
    if plan: pg.gpu = await pg.evaluate("([p,e])=>boot(p,e)", [plan, env])
    return b, pg, names


async def lay_ten(plan=None):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b, pg, n = await mo_trang(pw, May().url, None, None); out = []
        if plan:
            try: await pg.evaluate("p=>boot(p,null)", plan); out = await pg.evaluate("outOfFrame()")
            except Exception as e: print("  (bỏ qua kiểm khung hình:", str(e)[:160], ")")
        await b.close(); return (n, out) if plan else n


async def chup(plan, env, chon, out: Path):
    from playwright.async_api import async_playwright
    from PIL import Image, ImageDraw
    import base64, io
    m = May(); S = plan["shots"]; W, H = plan["width"], plan["height"]; tw = 300 if W < H else 460; th = tw * H // W; per = 3; sheets = []
    async with async_playwright() as pw:
        b, pg, _ = await mo_trang(pw, m.url, plan, env); ims = []
        for i in chon:
            s = S[i]; row = Image.new("RGB", (tw * per, th + 34), "#fff"); d = ImageDraw.Draw(row); d.text((6, 3), f"#{i + 1}  {s['start']:.1f}s +{s['dur']:.1f}", fill="#c00"); d.text((6, 17), unicodedata.normalize("NFD", s["say"]).encode("ascii", "ignore").decode()[:tw * per // 6], fill="#000")
            for k, f in enumerate((.04, .5, .96)):
                T = round((s["start"] + s["dur"] * f) * plan["fps"]) / plan["fps"]; x = await pg.evaluate("async T=>{const b=await grab(T,.9);const a=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<a.length;i+=8192)s+=String.fromCharCode(...a.subarray(i,i+8192));return btoa(s)}", T); row.paste(Image.open(io.BytesIO(base64.b64decode(x))).resize((tw, th), Image.LANCZOS), (k * tw, 34))
            ims.append(row)
        print("GPU:", pg.gpu); [print("  LỖI trang:", e) for e in pg.bad]; await b.close()
    cols = 2; n = 6 if W < H else 10
    for k in range(0, len(ims), n):
        g = ims[k:k + n]; r = -(-len(g) // cols); sh = Image.new("RGB", (cols * (tw * per + 8), r * (th + 36)), "#fff"); [sh.paste(x, (j % cols * (tw * per + 8), j // cols * (th + 36))) for j, x in enumerate(g)]; p = out / f"duyet-{chon[k] + 1:03d}.jpg"; sh.save(p, quality=86); sheets.append(p)
    return sheets


async def dung(plan, env, build: Path, workers, crf, preset, jpeg=False):
    from playwright.async_api import async_playwright
    m = May(); fps = plan["fps"]; S = plan["shots"]; seg = build / "canh"; seg.mkdir(exist_ok=True); eng = b"".join((ENGINE / f).read_bytes() for f in ("gl.js", "chars.js", "sets.js", "stage.js")); files, todo = [], []; glob = [plan[k] for k in ("width", "height", "fps", "cast", "captions", "watermark", "fadeOut")]
    for i, s in enumerate(S):
        a, b = round(s["start"] * fps), round((s["start"] + s["dur"]) * fps); clean = {k: v for k, v in s.items() if k not in ("start", "say", "sfx", "_spans")}; near = [round(plan["total"] - s["start"], 3)] if plan["fadeOut"] and i == len(S) - 1 else []; cap = [x for x in plan["subs"] if x["end"] > s["start"] and x["start"] < s["start"] + s["dur"]] if plan["captions"] else []; cap = [[round(x["start"] - s["start"], 2), round(x["end"] - s["start"], 2), x["text"]] for x in cap]
        h = hashlib.sha1(eng + json.dumps([clean, S[i + 1].get("trans") if i + 1 < len(S) else 0, env[a:b], glob, near, cap, crf, preset, "mau-2"], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]; f = seg / f"{h}.mp4"; files.append(f)
        if not f.exists() and f not in [x[2] for x in todo]: todo.append((a, b, f))
    todo.sort(key=lambda x: x[0] - x[1]); tot = sum(b - a for a, b, _ in todo); done = 0; t0 = time.time(); print(f"Dựng {len(todo)}/{len(S)} cảnh ({tot} khung), {workers} luồng", flush=True)
    async with async_playwright() as pw:
        async def tho(w):
            nonlocal done
            if not todo: return
            b, pg, _ = await mo_trang(pw, m.url, plan, env)
            hw = None if jpeg else await pg.evaluate("f=>canHW(f)", fps)
            if w == 0: print("GPU:", pg.gpu, "| mã hoá", "GPU" if hw else "JPEG (chậm hơn)", flush=True)
            while todo:
                a, z, f = todo.pop(0); o = Ong(0 if hw else a, fps, f, crf, preset, bool(hw)); m.sink[f"w{w}"] = o; await pg.evaluate("([a,b,f,u,c])=>c?sendHW(a,b,f,u,c):sendRange(a,b,f,u)", [a, z, fps, f"{m.url}/w{w}", hw]); await asyncio.to_thread(o.close); done += z - a; el = time.time() - t0; print(f"  {done}/{tot} khung, {done / el:.0f} khung/s, còn ~{(tot - done) / (done / el):.0f}s", flush=True)
                if pg.bad: raise RuntimeError("Lỗi trang: " + pg.bad[0])
            await b.close()
        await asyncio.gather(*(tho(w) for w in range(min(workers, len(todo)))))
    return files


def srt(plan, p: Path):
    f = lambda t: f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(t * 1000 % 1000):03d}"
    p.write_text("\n".join(f"{i}\n{f(s['start'])} --> {f(s['end'])}\n{s['text']}\n" for i, s in enumerate(plan["subs"], 1)), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("lenh", choices=["ten", "kiem", "anh", "xuat", "tieng", "nghe"]); ap.add_argument("sb", type=Path, nargs="?"); ap.add_argument("--chon", help="số cảnh, ví dụ 1,4-6"); ap.add_argument("--nhap", action="store_true", help="bản nháp 720p, nhanh hơn"); ap.add_argument("--luong", type=int, default=3); ap.add_argument("--jpeg", action="store_true", help="không dùng bộ mã hoá GPU"); ap.add_argument("-o", type=Path); a = ap.parse_args()
    if a.lenh == "ten":
        for k, v in asyncio.run(lay_ten()).items(): print(f"{k}: {', '.join(v)}")
        print("sfx:", ", ".join(A.SFX)); print("music:", ", ".join(A.MOODS), "none"); return 0
    if not a.sb: ap.error("thiếu storyboard")
    build = a.sb.parent / f".build-{a.sb.stem}"; build.mkdir(parents=True, exist_ok=True); sb, plan, nar, env, err, warn = lap_ke_hoach(a.sb, build, a.nhap)
    if a.lenh == "nghe":
        from nghe import nghe
        nghe(CAU, chuan_hoa, SR); return 0
    names, ngoai = asyncio.run(lay_ten(plan)); [warn.add(z[0], f"'{z[1]}' bị mép khung cắt khoảng {z[2]}% - hạ thấp, thu nhỏ hoặc nới cam.h" if len(z) > 2 else f"'{z[1]}' nằm ngoài khung hình suốt cảnh") for z in ngoai if (len(z) > 2 and z[3] or not plan["shots"][z[0]].get("_keep")) and not z[1].startswith(("desk", "shop"))]
    if not soat(sb, plan, names, err, warn): return 1
    (build / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.lenh == "kiem": return 0
    if a.lenh == "anh":
        ch = list(range(len(plan["shots"])))
        if a.chon: ch = [i - 1 for x in a.chon.split(",") for i in (range(int(x.split("-")[0]), int(x.split("-")[-1]) + 1))]
        if not a.chon: [f.unlink() for f in build.glob("duyet-*.jpg")]
        for p in asyncio.run(chup(plan, env, ch, build)): print(p)
        return 0
    wav = build / "tieng.wav"; th = threading.Thread(target=tron, args=(sb, plan, nar, wav)); th.start()
    if a.lenh == "tieng": th.join(); print(wav); return 0
    files = asyncio.run(dung(plan, env, build, a.luong, 23 if a.nhap else 18, "veryfast", a.jpeg)); th.join(); lst = build / "noi.txt"; lst.write_text("".join(f"file 'canh/{f.name}'\n" for f in files), encoding="utf-8"); out = a.o or a.sb.with_name(a.sb.stem + ("-nhap" if a.nhap else "") + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-metadata", f"title={plan['title']}", str(out)], check=True); srt(plan, out.with_suffix(".srt"))
    if not a.nhap:  # dọn đoạn cũ không còn dùng
        keep = {f.name for f in files}; [f.unlink() for f in (build / "canh").glob("*.mp4") if f.name not in keep]
    print(f"XONG {out} ({out.stat().st_size / 1e6:.1f} MB)"); return 0


if __name__ == "__main__": sys.exit(main())
