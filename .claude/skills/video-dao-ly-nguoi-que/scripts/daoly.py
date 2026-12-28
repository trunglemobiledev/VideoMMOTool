"""Dựng video đạo lý người que: kịch bản JSON -> lời đọc Piper -> hình động -> MP4.

    PY=.venv/Scripts/python.exe ; D=.claude/skills/video-dao-ly-nguoi-que/scripts/daoly.py
    $PY -X utf8 $D check  workspace/ten/ngan.json      bảng cảnh, thời lượng, lỗi
    $PY -X utf8 $D stills workspace/ten/ngan.json      mỗi cảnh một ảnh -> .build/<tên>/sheet_*.jpg
    $PY -X utf8 $D nghe   workspace/ten/ngan.json      chép lại lời đọc bằng Whisper để bắt chữ bị nuốt
    $PY -X utf8 $D render workspace/ten/ngan.json      MP4 cuối
    $PY -X utf8 $D kho                                 vẽ lại kho hình mẫu (references/kho-hinh)
    $PY -X utf8 $D prompts workspace/ten/ngan.json     prompt tạo ảnh AI cho từng cảnh
"""
from __future__ import annotations

import argparse
import base64
import copy
import hashlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
import am_thanh as at  # noqa: E402

SR = at.SR
KET_CAU = ".!?…"
CHUYEN = ["cat", "chop", "vut", "zoom", "den", "xu", "tron", "mo", "rung", "lat"]
TIENG_CHUYEN = {"cat": ("luot", .3), "chop": ("dap", .55), "vut": ("vut", .6), "zoom": ("vut_manh", .6), "den": ("dap_manh", .45), "xu": ("vut_manh", .5),
                "tron": ("vut", .5), "mo": (None, 0), "rung": ("dap_manh", .7), "lat": ("giay", .6)}
TU_NOI = set("và mà để là của thì nhưng vì trên cho với bằng khi trong đến không chỉ hãy đang sẽ đã cũng lại chẳng còn rồi từ về tới những một người bạn mình họ".split())
MAY = ["vao", "ra", "trai", "phai", "len", "xuong", "yen"]
KHUNG = {"ngan": (1080, 1920), "dai": (1920, 1080)}


def log(*a):
    print(*a, flush=True)


def loi(msg):
    raise SystemExit("LỖI: " + msg)


def goc_du_an() -> Path:
    for p in [Path.cwd(), *Path.cwd().parents, *SKILL.parents]:
        if (p / "data" / "piper").is_dir():
            return p
    try:                                                   # đang ở worktree: giọng nằm ở checkout chính
        r = subprocess.run(["git", "-C", str(SKILL), "worktree", "list", "--porcelain"], capture_output=True, text=True).stdout
        return Path(r.splitlines()[0].split(" ", 1)[1])
    except Exception:  # noqa: BLE001
        return SKILL.parents[2]


# ------------------------------------------------------------- kịch bản
def tach(noi: str):
    """'Trong [10 năm|mười năm] nữa' -> (chữ hiện, chữ đọc)."""
    return re.sub(r"\[([^|\]]+)\|([^\]]+)\]", r"\1", noi), re.sub(r"\[([^|\]]+)\|([^\]]+)\]", r"\2", noi)


def chuan(s: str) -> str:
    return re.sub(r"[^\w\s]", "", s.lower()).strip()


def doc_kich_ban(f: Path) -> dict:
    kb = json.loads(f.read_text(encoding="utf-8"))
    kb.setdefault("dang", "ngan")
    if kb["dang"] not in KHUNG:
        loi(f'"dang" phải là "ngan" hoặc "dai", đang là {kb["dang"]!r}')
    td = kb.get("tieu_de") or ["", ""]
    kb["tieu_de"] = (td.split("|") if isinstance(td, str) else list(td)) + [""]
    kb["tieu_de"] = [s.strip().upper() for s in kb["tieu_de"][:2]]
    mau = json.loads((SKILL / "assets" / "mau-canh.json").read_text(encoding="utf-8"))
    goc = {}
    if kb.get("goc"):
        for i, c in enumerate(json.loads((f.parent / kb["goc"]).read_text(encoding="utf-8"))["canh"]):
            goc[c.get("id") or f"c{i + 1:03d}"] = c
    ra, ids = [], set()
    for i, c in enumerate(kb["canh"]):
        c = copy.deepcopy(c)
        c["id"] = str(c.get("id") or f"c{i + 1:03d}")
        if c["id"] in ids:
            loi(f'trùng id cảnh {c["id"]}')
        ids.add(c["id"])
        if c.get("tu"):                                    # mượn hình của bản dài
            if c["tu"] not in goc:
                loi(f'cảnh {c["id"]}: không có cảnh "{c["tu"]}" trong {kb.get("goc")}')
            for k, v in goc[c["tu"]].items():
                if k not in ("id", "noi", "chuong", "nghi", "chuyen", "tieng"):
                    c.setdefault(k, copy.deepcopy(v))
            c["_muon"] = True
        if c.get("mau"):
            if c["mau"] not in mau:
                loi(f'cảnh {c["id"]}: không có mẫu "{c["mau"]}". Có: {", ".join(mau)}')
            m = copy.deepcopy(mau[c["mau"]])
            vat = m.pop("vat")
            for k, v in m.items():
                if k != "y":
                    c.setdefault(k, v)
            for k, v in (c.get("doi") or {}).items():
                vat[int(k)].update(v)
            bo = set(c.get("bo") or [])
            c["vat"] = [v for k, v in enumerate(vat) if k not in bo] + (c.get("vat") or []) + (c.get("them") or [])
        c.setdefault("vat", [])
        for v in c["vat"]:
            if v.get("t") not in ("fx",) and "x" not in v:
                loi(f'cảnh {c["id"]}: vật "{v.get("t")}" thiếu x')
        if c.get("anh"):
            p = (f.parent / c["anh"]).resolve()
            if not p.exists():
                log(f'  thiếu ảnh {c["anh"]} ở cảnh {c["id"]}, dùng hình vẽ thay')
                c.pop("anh")
            else:
                c["anh"] = p.as_uri()
        for v in c["vat"]:
            if v.get("t") == "anh":
                v["src"] = (f.parent / v["src"]).resolve().as_uri()
        if c.get("chuyen", "cat") not in CHUYEN:
            loi(f'cảnh {c["id"]}: chuyển cảnh "{c["chuyen"]}" không có. Có: {", ".join(CHUYEN)}')
        if c.get("may", "vao") not in MAY:
            loi(f'cảnh {c["id"]}: máy quay "{c["may"]}" không có. Có: {", ".join(MAY)}')
        c["noi"] = re.sub(r"\s+", " ", c.get("noi", "")).strip()
        ra.append(c)
    kb["canh"] = ra
    if "kenh" not in kb:
        kb["kenh"] = json.loads((SKILL / "assets" / "brand.json").read_text(encoding="utf-8")).get("kenh", "")
    return kb


# ------------------------------------------------------------- lời đọc
class Giong:
    def __init__(self, kb):
        m = json.loads((SKILL / "assets" / "voices.json").read_text(encoding="utf-8"))
        g = kb.get("giong") or {}
        g = {"ten": g} if isinstance(g, str) else g
        self.ten = g.get("ten") or m["mac_dinh"]
        v = m["voices"].get(self.ten, {})
        self.model = goc_du_an() / "data" / "piper" / v.get("file", self.ten + ".onnx")
        ls = v.get("length_scale", 1.1)
        self.ls = float(g.get("length_scale") or (ls[kb["dang"]] if isinstance(ls, dict) else ls))
        self.nghi = float(g.get("nghi", .24 if kb["dang"] == "ngan" else .4))
        self._v = None

    def co(self):
        return self.model.exists() and Path(str(self.model) + ".json").exists()

    def _nap(self):
        """Mở thêm đầu ra 'thời lượng từng âm' của mô hình ngay trong bộ nhớ (file giọng giữ nguyên, không cần gói onnx).
        Protobuf cho nối thêm một mẩu graph vào cuối file: nó tự gộp vào graph có sẵn."""
        try:
            from piper_tts import PiperVoice, SynthesisConfig
        except ImportError:
            from piper import PiperVoice, SynthesisConfig
        self._v, self._c = PiperVoice.load(str(self.model)), SynthesisConfig
        ten, d = b"/Ceil_output_0", self.model.read_bytes()
        if ten in d:
            import onnxruntime
            v = bytes([0x0A, len(ten)]) + ten
            o = bytes([0x62, len(v)]) + v
            try:
                self._v.session = onnxruntime.InferenceSession(d + bytes([0x3A, len(o)]) + o, providers=["CPUExecutionProvider"])
            except Exception as e:                         # giọng lạ: vẫn đọc được, chỉ phải ước mốc chữ
                log(f"không lấy được mốc âm của giọng {self.ten}: {str(e)[:120]}")

    def doc(self, text: str, cache: Path):
        """Trả về (tiếng, mốc đầu từng chữ tính bằng giây hoặc None)."""
        import soundfile as sf
        f = cache / (hashlib.sha1(f"m2|{self.ten}|{self.ls}|{text}".encode()).hexdigest()[:18] + ".wav")
        if not f.exists():
            if self._v is None:
                self._nap()
            ch = list(self._v.synthesize(text, syn_config=self._c(length_scale=self.ls), include_alignments=True))
            a = np.concatenate([c.audio_float_array for c in ch]) if ch else np.zeros(2205, np.float32)
            sr0 = ch[0].sample_rate if ch else 22050
            moc, n0 = [], 0                                # chữ = nhóm âm giữa hai dấu cách
            for c in ch:
                n, moi = n0, True
                for p in c.phoneme_alignments or []:
                    if p.phoneme == " ":
                        moi = True
                    elif moi and p.phoneme not in "^$_,.;:!?":
                        moc.append(n)
                        moi = False
                    n += p.num_samples
                n0 += len(c.audio_float_array)
            k = np.where(np.abs(a) > .006)[0]
            if len(k):
                dau = max(0, k[0] - 500)
                a = a[dau: k[-1] + 1500]
                moc = [max(0, m - dau) for m in moc]
            f.with_suffix(".json").parent.mkdir(parents=True, exist_ok=True)
            f.with_suffix(".json").write_text(json.dumps([round(m / sr0, 3) for m in moc]), encoding="utf-8")
            cache.mkdir(parents=True, exist_ok=True)
            sf.write(str(f), a, ch[0].sample_rate if ch else 22050, subtype="PCM_16")
        a, sr = sf.read(str(f), dtype="float32")
        from math import gcd

        from scipy.signal import resample_poly
        g = gcd(SR, sr)
        moc = json.loads(f.with_suffix(".json").read_text(encoding="utf-8"))
        return resample_poly(a, SR // g, sr // g).astype(np.float32), moc if len(moc) == len(text.split()) else None


def khoang_lang(a):
    n = SR // 100
    k = len(a) // n
    if k < 10:
        return []
    db = 20 * np.log10(np.sqrt((a[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-6)
    s, ra, i = db < np.percentile(db, 92) - 26, [], 0
    while i < k:
        if s[i]:
            j = i
            while j < k and s[j]:
                j += 1
            if j - i >= 5 and i > 3 and j < k - 3:
                ra.append((i / 100, j / 100))
            i = j
        else:
            i += 1
    return ra


def lap_thoi_gian(kb, thu_muc: Path, co_giong=True):
    """Đọc cả câu liền mạch dù câu trải qua nhiều cảnh, rồi chia mốc từng chữ theo âm tiết và chỗ ngắt hơi thật."""
    gi = Giong(kb)
    if co_giong and not gi.co():
        log(f"KHÔNG CÓ GIỌNG: thiếu {gi.model}. Dựng theo thời lượng ước tính.")
        co_giong = False
    tk = []                                                # mỗi chữ: cảnh, hiện, đọc
    for i, c in enumerate(kb["canh"]):
        hien, doc = tach(c["noi"])
        c["_hien"], c["_doc"] = hien, doc
        for w in re.findall(r"\[[^\]]+\|[^\]]+\]\S*|\S+", c["noi"]):
            h, d = tach(w)
            tk.append({"c": i, "h": h, "d": d, "w": max(1, len(d.split()))})
        if not c["noi"]:
            tk.append({"c": i, "im": float(c.get("dai", 1.5))})
    t, clips, cau, uoc = .12, [], [], []

    def dong(ds):
        nonlocal t
        if not ds:
            return
        text = " ".join(x["d"] for x in ds)
        tw = [x["w"] + (.55 if x["h"][-1] in ",;:" else 0) for x in ds]
        if co_giong:
            a, that = gi.doc(text, thu_muc / "cache")
            L = len(a) / SR
            clips.append((t, a))
        else:
            a, that, L = None, None, sum(tw) * .222 * gi.ls / 1.1 + .1
        tong, moc, cong = sum(tw), [(0., .02)], 0.
        lang = khoang_lang(a) if a is not None else []
        neo = []
        for x, w in zip(ds, tw):
            cong += w
            if x["h"][-1] in ",;:" and x is not ds[-1]:
                te = L * cong / tong
                g = [q for q in lang if abs((q[0] + q[1]) / 2 - te) < .55 and (not neo or q[0] > neo[-1][1] + .1)]
                if g:
                    q = min(g, key=lambda q: abs((q[0] + q[1]) / 2 - te) - 1.2 * (q[1] - q[0]))
                    neo.append((cong, q[1]))
        moc += neo + [(tong, L - .05)]
        cong = 0.

        def tai(w):
            for (w0, t0), (w1, t1) in zip(moc, moc[1:]):
                if w <= w1:
                    return t0 + (t1 - t0) * (w - w0) / max(1e-6, w1 - w0)
            return moc[-1][1]
        if that:                                           # mốc thật do Piper báo
            j = 0
            for x in ds:
                x["a"], j = t + that[j], j + x["w"]
                x["b"] = t + (that[j] if j < len(that) else L - .05)
        else:                                              # không khớp số chữ thì ước theo âm tiết
            if co_giong:
                uoc.append(text)
            for x, w in zip(ds, tw):
                x["a"] = t + tai(cong)
                cong += w
                x["b"] = t + tai(cong)
        cau.append({"text": text, "a": t, "b": t + L})
        c = kb["canh"][ds[-1]["c"]]
        het_canh = ds[-1] is [y for y in tk if y["c"] == ds[-1]["c"]][-1]
        t += L + gi.nghi + (float(c.get("nghi", 0)) if het_canh else 0)
    ds = []
    for x in tk:
        if "im" in x:
            dong(ds)
            ds = []
            x["a"], x["b"] = t, t + x["im"]
            t += x["im"]
            continue
        ds.append(x)
        if x["h"].rstrip("\"'”’)")[-1:] in KET_CAU:
            dong(ds)
            ds = []
    dong(ds)
    het = t + (.9 if kb["dang"] == "ngan" else 1.6)
    C = kb["canh"]
    for i, c in enumerate(C):
        c["_tk"] = [x for x in tk if x["c"] == i]
        c["bat_dau"] = 0. if i == 0 else max(0., c["_tk"][0]["a"] - .07)
    for i, c in enumerate(C):
        c["dai"] = (C[i + 1]["bat_dau"] if i + 1 < len(C) else het) - c["bat_dau"]
    return {"het": het, "clips": clips, "cau": cau, "giong": gi, "co_giong": co_giong, "uoc": uoc}


def moc_vat(v, c, i, canh_bao):
    """'at' là giây trong cảnh hoặc một cụm chữ có trong lời đọc của cảnh."""
    for k in ("at", "het"):
        q = v.get(k)
        if not isinstance(q, str):
            continue
        ws, tim = [chuan(x.get("h", "")) for x in c["_tk"]], chuan(q).split()
        chu = " ".join(ws).split()
        chi_so = [j for j, w in enumerate(ws) for _ in w.split()]
        for j in range(len(chu) - len(tim) + 1):
            if tim and chu[j:j + len(tim)] == tim:
                v[k] = round(max(0., c["_tk"][chi_so[j]]["a"] - c["bat_dau"] - .05), 3)
                break
        else:
            if not c.get("_muon"):
                canh_bao.append(f'{c["id"]}: cụm "{q}" không có trong lời đọc')
            v[k] = round(min(.35 * i, c["dai"] * .5), 2) if k == "at" else c["dai"]


def chia_phu_de(kb):
    mx, ra = (33, 46)[kb["dang"] == "dai"], []
    for c in kb["canh"]:
        ds = [x for x in c["_tk"] if "h" in x]
        cum, cur = [], []
        for x in ds:                                       # 1) ngắt theo dấu câu
            cur.append(x)
            if x["h"][-1] in ",;:" + KET_CAU:
                cum.append(cur)
                cur = []
        if cur:
            cum.append(cur)

        def dai(q):
            return len(" ".join(x["h"] for x in q))
        k = 0
        while k < len(cum) - 1:                            # 2) gộp mẩu quá ngắn
            if (len(cum[k]) < 3 or len(cum[k + 1]) < 2) and dai(cum[k]) + dai(cum[k + 1]) < mx:
                cum[k:k + 2] = [cum[k] + cum[k + 1]]
            else:
                k += 1
        for q in cum:                                      # 3) cụm dài thì chia đều
            n = math.ceil(dai(q) / mx)
            phan, con = [], q
            for m in range(n, 1, -1):                      # ưu tiên ngắt trước từ nối, tránh xẻ từ ghép
                dich = dai(con) / m
                j = min(range(1, len(con)), key=lambda j: abs(dai(con[:j]) - dich) - 7 * (chuan(con[j]["h"]) in TU_NOI) + 50 * (dai(con[:j]) > mx))
                phan.append(con[:j])
                con = con[j:]
            phan.append(con)
            for z in phan:
                ra.append({"s": " ".join(x["h"] for x in z), "a": round(z[0]["a"] - .04, 3), "b": round(z[-1]["b"] + .16, 3)})
    for a, b in zip(ra, ra[1:]):
        if b["a"] - a["b"] < .22:
            a["b"] = b["a"]
    return ra


def lap_plan(kb, tg):
    cb = []
    for c in kb["canh"]:
        for i, v in enumerate(c["vat"]):
            moc_vat(v, c, i, cb)
            v.setdefault("seed", i * 1.7 + (len(c["id"]) + sum(map(ord, c["id"]))) % 9)
    the = [{"nho": c["chuong"][0].upper(), "lon": c["chuong"][1].upper(), "a": c["bat_dau"] + .1, "dai": min(4.2, max(2.6, c["dai"] + .8))} for c in kb["canh"] if c.get("chuong")]
    mo = None
    if kb["dang"] == "dai" and kb["tieu_de"][0]:
        c = next((c for c in kb["canh"] if c.get("hien_tieu_de")), None)
        if c:
            mo = {"a": c["bat_dau"] + .05, "dai": max(1.8, c["dai"] - .1)}
    giu = ("id", "boi_canh", "den", "gio", "vat", "anh", "may", "toc_do", "tam", "rung", "chuyen", "bat_dau", "dai")
    return {"dang": kb["dang"], "tieu_de": kb["tieu_de"], "kenh": kb["kenh"], "dai": round(tg["het"], 3), "phu_de": chia_phu_de(kb), "the_chuong": the, "the_mo": mo,
            "canh": [{k: c[k] for k in giu if k in c} for c in kb["canh"]]}, cb


# ------------------------------------------------------------- âm thanh
def su_kien_tieng(kb):
    ev = []
    for i, c in enumerate(kb["canh"]):
        t0 = c["bat_dau"]
        if i:
            ten, g = TIENG_CHUYEN[c.get("chuyen", "cat")]
            if ten:
                ev.append((t0 - (.12 if ten.startswith("vut") else .03), ten, g))
        gan = -9.
        for v in sorted(c["vat"], key=lambda v: v.get("at", 0) or 0):
            q, m = float(v.get("at", 0) or 0), v.get("vao")
            if v.get("im") or q - gan < .12:
                continue
            e = None
            if v["t"] in ("xu", "tien", "chong_xu", "bac_xu", "cup") and m:
                e = ("xu", .32, 0)
            elif v["t"] == "fx" and v.get("kieu") == "xu_roi":
                e = ("xu_roi", .4, 0)
            elif v["t"] == "xich" and v.get("dut"):
                e = ("gay", .6, 0)
            elif m == "roi":
                e = ("dap", .6, .3)
            elif m == "dap":
                e = ("dap_manh", .5, .1)
            elif m in ("nay", "moc"):
                e = ("pop", .32, 0)
            elif m in ("trai", "phai"):
                e = ("vut", .3, 0)
            if e:
                ev.append((t0 + q + e[2], e[0], e[1]))
                gan = q
        for x in c.get("tieng") or []:
            x = [x] if isinstance(x, str) else x
            v = {"at": x[1] if len(x) > 1 else 0}
            moc_vat(v, c, 0, [])
            if x[0] not in at.TEN_TIENG:
                loi(f'cảnh {c["id"]}: tiếng "{x[0]}" không có. Có: {", ".join(at.TEN_TIENG)}')
            ev.append((t0 + v["at"] - (1.5 if x[0] == "dang" else 0), x[0], float(x[2]) if len(x) > 2 else .6))
    return ev


def tron_am(kb, tg, ra: Path, f_kb: Path):
    import soundfile as sf
    from scipy.ndimage import uniform_filter1d
    n = int(tg["het"] * SR)
    loi_doc = np.zeros(n, np.float32)
    for t, a in tg["clips"]:
        i = int(t * SR)
        loi_doc[i:i + len(a)] += a[: max(0, n - i)]
    rms = np.sqrt((loi_doc[np.abs(loi_doc) > .01] ** 2).mean()) if tg["clips"] else 1
    loi_doc *= .13 / rms                                   # lời đọc về cùng một mức
    loi_doc = np.tanh(loi_doc * 1.15) / 1.15
    tieng = np.zeros(n, np.float32)
    for t, ten, g in su_kien_tieng(kb):
        a, i = at.tieng(ten), max(0, int(t * SR))
        a = a[: max(0, n - i)]
        tieng[i:i + len(a)] += a * g * .34
    tieng *= float(kb.get("tieng_dong", 1))
    nh = kb.get("nhac", {})
    nh = {"sac_thai": nh} if isinstance(nh, str) else nh
    if nh is False or nh.get("tat"):
        nhac = np.zeros((n, 2), np.float32)
    elif nh.get("file"):
        r = subprocess.run(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-i", str(f_kb.parent / nh["file"]), "-t", str(tg["het"]), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
        nhac = np.zeros((n, 2), np.float32)
        z = np.frombuffer(r.stdout, np.float32).reshape(-1, 2)[:n]
        nhac[:len(z)] = z / (np.sqrt((z ** 2).mean()) + 1e-9)
    else:
        nhac = at.nhac(n / SR + .01, nh.get("sac_thai", "suy_tu"), int(nh.get("seed", 1)))[:n]
    e = np.sqrt(uniform_filter1d(loi_doc.astype(np.float64) ** 2, int(.35 * SR)).clip(0))
    ha = 1 - .38 * np.clip(e / .08, 0, 1)                  # nhạc lùi xuống khi có lời
    nhac = nhac * (.034 * float(nh.get("am_luong", 1)) * ha)[:, None]
    mix = nhac + (loi_doc + tieng)[:, None]
    mix[-int(.7 * SR):] *= np.linspace(1, 0, int(.7 * SR))[:, None]
    sf.write(str(ra), np.clip(mix, -1, 1), SR, subtype="PCM_16")


# ------------------------------------------------------------- trình duyệt
def mo_trinh_duyet(p, plan, w, h):
    loi_cuoi = None
    for ch in ("chrome", "msedge"):
        try:
            b = p.chromium.launch(channel=ch, headless=True, args=["--allow-file-access-from-files", "--disable-background-timer-throttling", "--disable-renderer-backgrounding"])
            break
        except Exception as e:  # noqa: BLE001
            loi_cuoi = e
    else:
        loi(f"không mở được Chrome/Edge: {loi_cuoi}")
    pg = b.new_page(viewport={"width": 640, "height": 360})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto((SKILL / "assets" / "engine" / "stage.html").as_uri())
    info = pg.evaluate("([p,w,h]) => Stage.load(p,w,h)", [plan, w, h])
    return b, pg, info, errs


def chup(plan, moc, w, h):
    """moc: [(nhãn, giây)] -> [(nhãn, ảnh PIL)], chia cho 3 trình duyệt chạy cùng lúc."""
    from PIL import Image
    from playwright.sync_api import sync_playwright
    ra, info0, sai, k = [None] * len(moc), {}, [], min(3, max(1, len(moc) // 6))

    def viec(j):
        try:
            with sync_playwright() as p:
                b, pg, info, errs = mo_trinh_duyet(p, plan, w, h)
                info0.update(info)
                for i in range(j, len(moc), k):
                    ra[i] = (moc[i][0], Image.open(io.BytesIO(base64.b64decode(pg.evaluate("t => Stage.shot(t)", moc[i][1])))))
                sai.extend(errs)
                b.close()
        except BaseException as e:  # noqa: BLE001
            sai.append(str(e))
    th = [threading.Thread(target=viec, args=(j,)) for j in range(k)]
    [x.start() for x in th]
    [x.join() for x in th]
    if sai:
        loi("JS: " + sai[0][:600])
    return ra, info0


def ghep_to(anh, ra: Path, cot, dong, w, ten="sheet"):
    from PIL import Image, ImageDraw, ImageFont
    fo = ImageFont.truetype(str(SKILL / "assets/fonts/BeVietnamPro-ExtraBold.ttf"), 17)
    for f in ra.glob(f"{ten}_*.jpg"):
        f.unlink()
    out, per = [], cot * dong
    for s in range(0, len(anh), per):
        lo = anh[s:s + per]
        h = round(w * lo[0][1].height / lo[0][1].width)
        im = Image.new("RGB", (cot * (w + 6), math.ceil(len(lo) / cot) * (h + 28)), "#15181e")
        d = ImageDraw.Draw(im)
        for i, (nh, a) in enumerate(lo):
            x, y = (i % cot) * (w + 6), (i // cot) * (h + 28)
            im.paste(a.resize((w, h), Image.LANCZOS), (x, y + 24))
            d.text((x + 4, y + 1), nh[: w // 9], font=fo, fill="#ffd65a")
        f = ra / f"{ten}_{s // per + 1:02d}.jpg"
        im.save(f, quality=88)
        out.append(f)
    return out


# ------------------------------------------------------------- lệnh
def bao_cao(kb, tg, plan, cb):
    ngan, C = kb["dang"] == "ngan", kb["canh"]
    log(f'{"ID":<7}{"bắt đầu":>8}{"dài":>6}  {"chuyển":<7}{"hình":<14}lời')
    for c in C:
        log(f'{c["id"]:<7}{c["bat_dau"]:>8.2f}{c["dai"]:>6.2f}  {c.get("chuyen", "cat"):<7}{(c.get("mau") or c.get("tu") or c.get("boi_canh") or ("ảnh" if c.get("anh") else "toi"))[:13]:<14}{c["_hien"][:90]}')
    het, mt = tg["het"], kb.get("muc_tieu_giay")
    kt = sum(len(c["_hien"]) for c in C)
    log(f'\nTổng {het:.1f} s ({int(het // 60)}:{int(het % 60):02d}), {len(C)} cảnh, trung bình {het / len(C):.2f} s/cảnh, {kt} ký tự ({kt / het:.1f} ký tự/s), giọng {tg["giong"].ten if tg["co_giong"] else "ước tính"}')
    if mt and abs(het - mt) / mt > .1:
        cb.append(f"thời lượng {het:.0f} s lệch mục tiêu {mt} s: {'thêm' if het < mt else 'bớt'} khoảng {abs(het - mt) * kt / het:.0f} ký tự lời đọc")
    mx = 5.6 if ngan else 8.
    for c in C:
        if c["dai"] > mx:
            cb.append(f'{c["id"]}: dài {c["dai"]:.1f} s, nên tách thành 2 hình (tối đa {mx} s)')
        if c["dai"] < 1.1:
            cb.append(f'{c["id"]}: chỉ {c["dai"]:.1f} s, người xem chưa kịp nhìn')
        if not c["vat"] and not c.get("anh"):
            cb.append(f'{c["id"]}: chưa có hình')
        muon = [v.get("at", 0) for v in c["vat"] if v["t"] != "fx"]
        if muon and min(muon) > .5:
            cb.append(f'{c["id"]}: nửa giây đầu trống, cần một vật có mặt ngay (bỏ "at")')
    for a, b in zip(C, C[1:]):
        if a.get("mau") and a.get("mau") == b.get("mau"):
            cb.append(f'{a["id"]} và {b["id"]}: cùng mẫu cảnh "{a["mau"]}" liền nhau')
    dem = {}
    for c in C:
        if c.get("mau"):
            dem[c["mau"]] = dem.get(c["mau"], 0) + 1
    cb += [f'mẫu "{m}" dùng {n} lần, nên đổi bớt' for m, n in dem.items() if n > (1 if ngan else 3)]
    lien = 1
    for a, b in zip(C, C[1:]):
        lien = lien + 1 if a.get("boi_canh", "toi") == b.get("boi_canh", "toi") else 1
        if lien == 5:
            cb.append(f'{b["id"]}: 5 cảnh liền cùng bối cảnh "{b.get("boi_canh", "toi")}"')
    if ngan and C and len(C[0]["_hien"]) > 70:
        cb.append("cảnh đầu quá dài lời: câu móc nên dưới 70 ký tự ở hình đầu tiên")
    if ngan and not all(kb["tieu_de"]):
        cb.append("bản ngắn cần tiêu đề 2 dòng")
    if not kb["kenh"]:
        cb.append('chưa có tên kênh (đặt "kenh" trong assets/brand.json hoặc trong kịch bản)')
    if cb:
        log("\nCẦN XEM LẠI:")
        [log("  -", x) for x in cb]


def lenh_kho(ra: Path):
    ra.mkdir(parents=True, exist_ok=True)
    js = (SKILL / "assets" / "engine")
    kv = re.findall(r"^  ([a-z_]+): \{ h: (\d+)", (js / "do_vat.js").read_text(encoding="utf-8"), re.M)
    dang = re.findall(r"^  ([a-z_]+): t =>", (js / "nguoi.js").read_text(encoding="utf-8"), re.M)
    bc = re.findall(r"^  ([a-z_]+): \(p", (js / "boi_canh.js").read_text(encoding="utf-8"), re.M)
    mats = "vui cuoi buon khoc gian lo soc met nham quyet mia nghi noi thuong".split()
    tocs = "vai_soi troc ngan gia ba_gia bui duoi_ngua dai xoan mu len tot_nghiep".split()
    mau = json.loads((SKILL / "assets/mau-canh.json").read_text(encoding="utf-8"))
    do_them = {"bien_bao": {"trai": "TRÁI", "phai": "PHẢI"}, "bong_thoai": {"chu": "Lời|thoại"}, "chu": {"chu": "CHỮ"}, "can": {"trai": "xu", "phai": "trai_tim"}, "den_tran": {"y": 30}, "cau": {"y": 60}, "guong": {"soi": {"mat": "buon"}}, "vuc": {"h": 20, "y": 55}, "lich": {"so": 9}, "da": {"chu": "ĐÁ"}, "xich": {"dut": True}}

    def bo(ten, ds, cot, dong, w=300):
        canh = [{"id": n[:20], "bat_dau": i * 3., "dai": 3., "may": "yen", **c} for i, (n, c) in enumerate(ds)]
        plan = {"dang": "dai", "tieu_de": ["", ""], "kenh": "", "dai": len(ds) * 3. + 5, "phu_de": [], "the_chuong": [], "the_mo": None, "canh": canh}
        anh, info = chup(plan, [(n, i * 3. + 1.7) for i, (n, _) in enumerate(ds)], 640, 360)
        if info.get("chua"):
            log("  lỗi:", info["chua"])
        log("  ", *[f.name for f in ghep_to(anh, ra, cot, dong, w, ten)])
    bo("dang", [(d, {"boi_canh": "toi", "vat": [{"t": "nguoi", "x": 50, "h": 76, "dang": d, "seed": 1}]}) for d in dang], 7, 6, 250)
    bo("mat-toc", [("mặt " + m, {"boi_canh": "toi", "vat": [{"t": "nguoi", "x": 48, "y": 150, "h": 160, "mat": m, "seed": .5}]}) for m in mats]
       + [("tóc " + m, {"boi_canh": "toi", "vat": [{"t": "nguoi", "x": 48, "y": 150, "h": 160, "mat": "vui", "toc": m, "seed": .5}]}) for m in tocs]
       + [("áo " + m, {"boi_canh": "toi", "vat": [{"t": "nguoi", "x": 50, "h": 78, "trang_phuc": m, "ao": a}]}) for m, a in (("hoodie", "#1f6cd8"), ("ao", "#d98a2e"), ("vest", "#3a3f4b"), ("vay", "#8a5aa8"), ("tap_de", "#d9b25a"))], 7, 5, 250)
    bo("do-vat", [(n, {"boi_canh": "toi", "vat": [{"t": n, "x": 50, "y": 82, "h": 62, "seed": 1, **do_them.get(n, {})}]}) for n, _ in kv], 8, 6, 220)
    bo("boi-canh", [(n, {"boi_canh": n, "vat": [{"t": "nguoi", "x": 50, "dang": "dung", "mat": "vui"}]}) for n in bc], 4, 6, 420)
    bo("mau", [(n, {k: v for k, v in c.items() if k != "y"} | {"may": "yen"}) for n, c in mau.items()], 4, 5, 440)


def so_chu(s):
    try:
        from num2words import num2words
        return re.sub(r"\d+", lambda m: num2words(int(m.group()), lang="vi"), s.replace("%", " phần trăm"))
    except Exception:  # noqa: BLE001
        return s


def lenh_nghe(kb, tg):
    """Whisper chép lại từng câu; in câu lệch. Chạy số thực 32-bit vì vài card (T1000/16xx) hỏng ở 16-bit."""
    import difflib

    import torch
    from scipy.signal import resample_poly
    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    n = "openai/whisper-large-v3-turbo"
    dv = "cuda" if torch.cuda.is_available() else "cpu"
    pr, m = WhisperProcessor.from_pretrained(n), WhisperForConditionalGeneration.from_pretrained(n, dtype=torch.float32).to(dv).eval()
    lo, cur, L = [], [], 0.
    for (t, a), c in zip(tg["clips"], tg["cau"]):          # gom câu thành khúc dưới 26 giây
        d = len(a) / SR + .35
        if cur and L + d > 26:
            lo.append(cur)
            cur, L = [], 0.
        cur.append((a, c["text"]))
        L += d
    lo.append(cur)
    lech = 0
    for i in range(0, len(lo), 2):
        nhom = lo[i:i + 2]
        x = [resample_poly(np.concatenate([np.concatenate([a, np.zeros(int(.35 * SR), np.float32)]) for a, _ in q]), 1, 3) for q in nhom]
        f = pr(x, sampling_rate=16000, return_tensors="pt").input_features.to(dv)
        with torch.inference_mode():
            o = m.generate(f, language="vi", task="transcribe", max_new_tokens=230)
        for q, h in zip(nhom, pr.batch_decode(o, skip_special_tokens=True)):
            A, B = chuan(so_chu(" ".join(s for _, s in q))).split(), chuan(so_chu(h)).split()
            for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
                if op != "equal":
                    lech += 1
                    log(f'  kịch bản: {" ".join(A[max(0, a0 - 2):a1 + 2])!r:<46} nghe ra: {" ".join(B[max(0, b0 - 2):b1 + 2])!r}')
    log(f"{lech} chỗ lệch trên {sum(len(c['text'].split()) for c in tg['cau'])} chữ. Lệch gần âm (ch/tr, d/gi) thường do máy chép; mất hẳn chữ, hoặc cùng một dấu bị sai lặp lại nhiều chỗ, mới là lỗi đọc.")


PHONG_CACH = ("2D cartoon stick-figure illustration, 16:9. Main character: round plain white head with a few short hair strands, small black oval eyes, blue hoodie with white drawstrings, thin black legs, white sneakers, red wristwatch. "
              "Thick black outlines, flat colours with soft shading. Dark slate-blue background, soft spotlight from above, warm gold accents, background people dimmed to grey. No text, no watermark.")


def lenh_prompts(kb, f: Path):
    mau = json.loads((SKILL / "assets/mau-canh.json").read_text(encoding="utf-8"))
    L = [f"# Prompt ảnh cho {f.name}", "", "Lưu ảnh vào `img/<id>.png` rồi thêm `\"anh\": \"img/<id>.png\"` vào cảnh. Phong cách chung:", "", "> " + PHONG_CACH, ""]
    for c in kb["canh"]:
        L.append(f'- **{c["id"]}**: {c.get("y") or mau.get(c.get("mau"), {}).get("y") or "Minh họa ý của câu"}. Lời đọc: "{c["noi"]}"')
    o = f.parent / f"PROMPTS-{f.stem}.md"
    o.write_text("\n".join(L), encoding="utf-8")
    log("Đã viết", o)


def lenh_render(kb, tg, plan, bd: Path, f: Path, a):
    from playwright.sync_api import sync_playwright
    fps, t0 = a.fps, time.time()
    w, h = KHUNG[kb["dang"]]
    if a.nhap:
        w, h, fps = w // 2, h // 2, 15
    N = int(tg["het"] * fps)
    k = a.luong or max(1, min(4, (os.cpu_count() or 4) // 3, math.ceil(N / (fps * 8))))
    br = int((5e6 if kb["dang"] == "ngan" else 4.5e6) * (.25 if a.nhap else 1))
    # chia việc ở ranh giới khung bội 4 giây cho gọn khung khóa
    cat = [round(i * N / k) for i in range(k + 1)]
    log(f"Dựng {N} khung {w}x{h}@{fps} bằng {k} trình duyệt…")
    tam, dem, sai = bd / "tam", [0] * k, []
    shutil.rmtree(tam, ignore_errors=True)
    tam.mkdir(parents=True)
    am = bd / "am-thanh.wav"
    th = [threading.Thread(target=tron_am, args=(kb, tg, am, f))]

    def viec(j):
        try:
            with sync_playwright() as p, open(tam / f"{j:02d}.h264", "wb") as o:
                b, pg, _i, errs = mo_trinh_duyet(p, plan, w, h)
                pg.expose_function("nhanKhung", lambda s: o.write(base64.b64decode(s)) and None)
                pg.expose_function("baoTienDo", lambda n: dem.__setitem__(j, n))
                pg.set_default_timeout(0)
                pg.evaluate("([a,b,f,r]) => Stage.encode(a,b,f,r)", [cat[j], cat[j + 1], fps, br])
                dem[j] = cat[j + 1] - cat[j]
                sai.extend(errs)
                b.close()
        except BaseException as e:  # noqa: BLE001
            sai.append(f"{type(e).__name__}: {e}")
    th += [threading.Thread(target=viec, args=(j,), daemon=True) for j in range(k)]
    [x.start() for x in th]
    moc = time.time()
    while any(x.is_alive() for x in th):
        time.sleep(.5)
        if time.time() - moc > 15:
            moc = time.time()
            log(f"  {sum(dem)}/{N} khung, {sum(dem) / (moc - t0):.0f} khung/s")
    if sai:
        loi("dựng hình: " + sai[0][:800])
    if not am.exists():
        loi("trộn âm thanh hỏng, xem lỗi phía trên")
    hinh = tam / "tat_ca.h264"
    with open(hinh, "wb") as o:
        for j in range(k):
            o.write((tam / f"{j:02d}.h264").read_bytes())
    ra = Path(a.ra) if a.ra else f.with_name(f.stem + ("-nhap" if a.nhap else "") + ".mp4")
    # chuẩn hóa độ lớn 2 lượt về -14 LUFS như video mẫu
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(am), "-af", "loudnorm=I=-14:TP=-1.2:LRA=7:print_format=json", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    d = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    af = f'loudnorm=I=-14:TP=-1.2:LRA=7:measured_I={d["input_i"]}:measured_TP={d["input_tp"]}:measured_LRA={d["input_lra"]}:measured_thresh={d["input_thresh"]}:offset={d["target_offset"]}'
    # gói H.264 thô vào MP4 trước cho có mốc thời gian, ghép thẳng với tiếng thì ffmpeg làm rơi mất tiếng
    goi = tam / "hinh.mp4"
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-r", str(fps), "-f", "h264", "-i", str(hinh), "-c", "copy", str(goi)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        loi("đóng gói hình: " + r.stderr[-800:])
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(goi), "-i", str(am), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-t", f"{N / fps:.3f}", str(ra)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        loi("ghép: " + r.stderr[-800:])
    shutil.rmtree(tam, ignore_errors=True)
    q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,width,height,nb_frames,duration", "-of", "json", str(ra)], capture_output=True, text=True).stdout)
    v = next(s for s in q["streams"] if s["codec_type"] == "video")
    au = next((s for s in q["streams"] if s["codec_type"] == "audio"), None)
    if not au or abs(float(au["duration"]) - N / fps) > .5 or int(v["nb_frames"]) != N:
        loi(f"file ra hỏng: {q['streams']} (cần {N} khung và tiếng dài {N / fps:.1f} s)")
    vol = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(ra), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    do = re.findall(r"I:\s+(-?[\d.]+) LUFS", vol)
    log(f"Âm thanh: {do[-1] if do else '?'} LUFS")
    log(f'Xong: {ra} ({v["width"]}x{v["height"]}, {float(q["format"]["duration"]):.1f} s, {int(q["format"]["size"]) / 1e6:.1f} MB, dựng mất {time.time() - t0:.0f} s)')


def main():
    ap = argparse.ArgumentParser(description="Video đạo lý người que")
    ap.add_argument("lenh", choices=["check", "stills", "render", "nghe", "kho", "prompts"])
    ap.add_argument("kich_ban", nargs="?", type=Path)
    ap.add_argument("--khong-giong", action="store_true", help="không đọc, ước thời lượng (viết kịch bản cho nhanh)")
    ap.add_argument("--giay", default="", help="stills: soi đúng các giây này, vd 1.8,1.9,2.0")
    ap.add_argument("--canh", default="", help="stills: chỉ các cảnh này, vd c003,c010")
    ap.add_argument("--nhap", action="store_true", help="render: bản nháp nửa cỡ, 15 khung/giây")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--luong", type=int, default=0, help="render: số trình duyệt chạy cùng lúc")
    ap.add_argument("--ra", default="", help="render: file ra")
    a = ap.parse_args()
    if a.lenh == "kho":
        return lenh_kho(SKILL / "references" / "kho-hinh")
    if not a.kich_ban or not a.kich_ban.exists():
        loi("cần đường dẫn file kịch bản .json")
    f = a.kich_ban.resolve()
    kb = doc_kich_ban(f)
    if a.lenh == "prompts":
        return lenh_prompts(kb, f)
    bd = f.parent / ".build" / f.stem
    bd.mkdir(parents=True, exist_ok=True)
    tg = lap_thoi_gian(kb, bd, not a.khong_giong)
    plan, cb = lap_plan(kb, tg)
    (bd / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.lenh == "check":
        return bao_cao(kb, tg, plan, cb)
    if a.lenh == "nghe":
        return lenh_nghe(kb, tg)
    if a.lenh == "stills":
        w, h = KHUNG[kb["dang"]]
        if a.giay:
            moc, ten = [(f"{float(x):.2f}s", float(x)) for x in a.giay.split(",")], "soi"
        else:
            chon = set(filter(None, a.canh.split(",")))
            moc = [(f'{c["id"]} {c["_hien"]}', c["bat_dau"] + max(c["dai"] * .82, min(.7, c["dai"] * .9))) for c in kb["canh"] if not chon or c["id"] in chon]
            ten = "canh" if chon else "sheet"
        ngan = kb["dang"] == "ngan"
        anh, info = chup(plan, moc, w * 5 // 9, h * 5 // 9)
        for k, nh in (("chua", "không có"), ("miss", "không mở được ảnh")):
            [log(f"  {nh}: {x}") for x in info.get(k, [])]
        for x in ghep_to(anh, bd, 6 if ngan else 4, 2 if ngan else 5, 300 if ngan else 460, ten):
            log(x)
        return None
    return lenh_render(kb, tg, plan, bd, f, a)


if __name__ == "__main__":
    main()
