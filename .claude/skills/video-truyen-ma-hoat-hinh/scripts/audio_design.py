"""Thiết kế âm thanh cho video truyện ma hoạt hình 2D (kiểu Bách Quỷ Dân Gian):
nền drone trầm ám ảnh + stinger/riser + vài hiệu ứng tự sinh (không cần file mẫu,
không vướng bản quyền) rồi trộn đều với lời đọc Piper.

Đầu vào : .build/timeline.json (từ piper_timeline.py) + tuỳ chọn cues.json
Đầu ra  : .build/mix.wav (44.1 kHz, stereo, giọng ở giữa, nền trầm dưới giọng ~18-19 dB)

Chạy:
    .venv\\Scripts\\python.exe -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/audio_design.py ^
        workspace/ten-video/.build --cues workspace/ten-video/cues.json -o workspace/ten-video/.build/mix.wav

cues.json (tuỳ chọn):
{
  "bed_db": -19,
  "cues": [
    {"type": "riser", "at": 22.5, "dur": 2.0, "gain_db": -14},
    {"type": "hit",   "at": 24.8, "gain_db": -10},
    {"type": "gong",  "at": 60.8, "gain_db": -16},
    {"type": "thunder","at": 95.0, "gain_db": -14},
    {"type": "heartbeat","at": 200.0, "dur": 4.0, "gain_db": -12},
    {"type": "wind",  "at": 300.0, "dur": 6.0, "gain_db": -18}
  ]
}
at = giây bắt đầu (tuyệt đối theo timeline); gain_db = đỉnh cue so với RMS lời đọc
(vd -12 dB = nhỏ hơn giọng 12 dB, không lấn tiếng). Không có cues.json thì script
tự đặt gong nhẹ ở đầu mỗi chương (trừ chương 0) và riser 2.2 s ngay trước đó.

Ngoài các tiếng tự sinh, "type" có thể là tên một file CC0 trong assets/sounds/am-thanh.json
(xem references/thu-vien-am-thanh.md):
    {"type": "nhac_bong_toi", "at": 120, "to": 165, "gain_db": -15}   nhạc: gain theo RMS, tự nối vòng
    {"type": "don_sau_tram", "peak_at": 133.2, "gain_db": -8}         đỉnh tiếng rơi đúng giây này
"bed": "nen_hang_dong" ở cấp ngoài cùng thay nền drone tự sinh.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

SR = 44100
SOUNDS_DIR = Path(__file__).resolve().parents[1] / "assets" / "sounds"


def rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


def fade(x: np.ndarray, sr: int, fin: float = 0.8, fout: float = 1.2) -> np.ndarray:
    n = len(x)
    a = min(n, int(fin * sr))
    b = min(n, int(fout * sr))
    y = x.copy()
    if a > 0:
        y[:a] *= np.linspace(0, 1, a) ** 1.5
    if b > 0:
        y[-b:] *= np.linspace(1, 0, b) ** 1.5
    return y


def bandpass(x: np.ndarray, lo: float, hi: float, sr: int = SR, order: int = 2) -> np.ndarray:
    sos = signal.butter(order, [lo / (sr / 2), hi / (sr / 2)], btype="band", output="sos")
    return signal.sosfilt(sos, x)


def lowpass(x: np.ndarray, cut: float, sr: int = SR, order: int = 2) -> np.ndarray:
    sos = signal.butter(order, cut / (sr / 2), btype="low", output="sos")
    return signal.sosfilt(sos, x)


# ------------------------------------------------------------------ generators
def gen_bed(duration: float, seed: int = 7) -> np.ndarray:
    """Nền drone trầm tối, gần như đơn kênh: các sine thấp chồng nhẹ, lfo chậm
    + tiếng gió rừng lọc. RMS chuẩn hoá về 1.0 (script tự đặt mức theo giọng)."""
    n = int(duration * SR)
    t = np.arange(n) / SR
    r = rng(seed)
    y = np.zeros(n, dtype=np.float64)
    # vòng hòa âm thấp: A1 (55) + E2 (82.5) + A2 (110) + E3 (165) hơi lệch tần số
    base = [(55.0, 0.50), (82.4, 0.28), (110.0, 0.20), (164.8, 0.10), (220.0, 0.05)]
    for i, (f, g) in enumerate(base):
        det = 1 + (r.random() - 0.5) * 0.006
        ph = r.random() * 2 * math.pi
        lfo = 0.78 + 0.22 * np.sin(2 * math.pi * (0.035 + 0.017 * i) * t + ph)
        y += g * lfo * (np.sin(2 * math.pi * f * det * t + ph) + 0.45 * np.sin(2 * math.pi * f * det * 1.503 * t))
    # gió đêm: brown noise lọc thấp, lfo rất chậm
    noise = r.standard_normal(n)
    brown = np.cumsum(noise) / 60.0
    brown = brown - np.mean(brown)
    wind = bandpass(brown, 90, 650, order=2)
    w_lfo = 0.55 + 0.45 * np.sin(2 * math.pi * 0.021 * t + 1.3) * np.sin(2 * math.pi * 0.008 * t + 0.2)
    y += 1.7 * wind * w_lfo
    # airy hiss rất nhẹ tạo chiều sâu
    y += 0.025 * bandpass(r.standard_normal(n), 1200, 5200, order=1)
    # bộ lọc thấp tổng để giữ đúng chất "nền trầm dưới 300 Hz"
    y = lowpass(y, 420, order=2)
    y -= np.mean(y)
    y = fade(y, SR, fin=1.5, fout=2.5)
    rms = np.sqrt(np.mean(y ** 2)) or 1.0
    return (y / rms).astype(np.float32)


def gen_riser(dur: float = 2.2, seed: int = 11) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / max(dur, 1e-3)
    r = rng(seed)
    noise = r.standard_normal(n)
    # quét dải tần tăng dần bằng cách trộn nhiều băng lọc chồng nhau
    out = np.zeros(n)
    for k, (lo, hi) in enumerate([(180, 600), (400, 1400), (900, 3200), (1800, 6000)]):
        seg = bandpass(noise, lo, hi, order=2)
        w = np.exp(-((u - (0.2 + 0.22 * k)) ** 2) / 0.045)
        out += seg * w
    sweep = np.sin(2 * math.pi * np.cumsum(70 + 260 * u ** 2) / SR) * 0.4 * u
    env = (u ** 2.2) * np.clip((1 - u) * 14, 0, 1)
    y = (out * 0.5 + sweep) * env
    y = y / (np.abs(y).max() or 1.0)
    return y.astype(np.float32)


def gen_hit(seed: int = 21) -> np.ndarray:
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    r = rng(seed)
    f = 68 * np.exp(-t * 6.0) + 33
    boom = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 5.2)
    click = lowpass(r.standard_normal(n), 1600, order=2) * np.exp(-t * 60) * 0.45
    tail = lowpass(r.standard_normal(n), 220, order=2) * np.exp(-t * 3.2) * 0.25
    y = boom + click + tail
    y = y / (np.abs(y).max() or 1.0)
    return fade(y, SR, 0.002, 0.3).astype(np.float32)


def gen_gong(f0: float = 98.0, seed: int = 31) -> np.ndarray:
    n = int(4.5 * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for ratio, amp, dec in [(1.0, 0.7, 1.1), (1.52, 0.45, 1.4), (2.06, 0.35, 1.9),
                            (2.74, 0.22, 2.6), (3.51, 0.15, 3.4), (4.6, 0.08, 4.5)]:
        y += amp * np.sin(2 * math.pi * f0 * ratio * t) * np.exp(-t * dec)
    attack = np.clip(t / 0.015, 0, 1)
    y = y * attack * np.exp(-t * 0.45)
    y = y / (np.abs(y).max() or 1.0)
    return y.astype(np.float32)


def gen_thunder(dur: float = 4.0, seed: int = 41) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    r = rng(seed)
    brown = np.cumsum(r.standard_normal(n)) / 40.0
    brown -= np.mean(brown)
    rumble = lowpass(brown, 140, order=2)
    mod = 0.55 + 0.45 * np.sin(2 * math.pi * 0.7 * t + 0.4) * np.exp(-t * 0.4)
    crack = bandpass(r.standard_normal(n), 300, 1800, order=1) * np.exp(-t * 22) * 0.5
    env = np.clip(t / 0.06, 0, 1) * np.exp(-t * 0.85)
    y = (rumble * mod * 1.0 + crack) * env
    y = y / (np.abs(y).max() or 1.0)
    return fade(y, SR, 0.05, 0.8).astype(np.float32)


def gen_heartbeat(dur: float = 4.0, bpm: float = 64, seed: int = 51) -> np.ndarray:
    n = int(dur * SR)
    y = np.zeros(n)
    beat = 60.0 / bpm
    tt = 0.0
    while tt < dur - 0.35:
        for off, amp in [(0.0, 1.0), (0.16, 0.72)]:
            m = int(0.26 * SR)
            t = np.arange(m) / SR
            f = 58 * np.exp(-t * 16) + 34
            thump = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 19) * amp
            s = int((tt + off) * SR)
            if s + m < n:
                y[s:s + m] += thump
        tt += beat
    y = y / (np.abs(y).max() or 1.0)
    return y.astype(np.float32)


def gen_wind(dur: float = 6.0, seed: int = 61) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    r = rng(seed)
    white = r.standard_normal(n)
    y = bandpass(white, 160, 1300, order=2) * (0.35 + 0.65 * np.sin(2 * math.pi * 0.11 * t + 0.7) ** 2)
    y += 0.3 * bandpass(r.standard_normal(n), 600, 2800, order=1) * (0.5 + 0.5 * np.sin(2 * math.pi * 0.19 * t) ** 2)
    y = fade(y, SR, 1.2, 1.6)
    y = y / (np.abs(y).max() or 1.0)
    return y.astype(np.float32)


def gen_whisper(dur: float = 2.4, seed: int = 71) -> np.ndarray:
    """Tiếng thì thầm rất khẽ (nhiễu băng hẹp ngắt quãng) — dùng low gain."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    r = rng(seed)
    src = r.standard_normal(n)
    out = np.zeros(n)
    for k, (lo, hi) in enumerate([(900, 1800), (1500, 2800), (2200, 3600)]):
        out += bandpass(src, lo, hi, order=2) * (0.4 + 0.6 * np.sin(2 * math.pi * (2.3 + k) * t + k) ** 2)
    syll = np.maximum(0, np.sin(2 * math.pi * 1.3 * t)) ** 0.5
    env = syll * np.sin(math.pi * np.clip(t / dur, 0, 1)) ** 0.6
    y = out * env
    y = fade(y, SR, 0.4, 0.5)
    return (y / (np.abs(y).max() or 1.0)).astype(np.float32)


def gen_footsteps(dur: float = 2.0, step: float = 0.62, seed: int = 81) -> np.ndarray:
    """Tiếng chân trần lẹp xẹp trên gạch (dùng kèm hình ảnh bước đi)."""
    n = int(dur * SR)
    r = rng(seed)
    y = np.zeros(n)
    tt = 0.0
    while tt < dur - 0.25:
        m = int(0.16 * SR)
        t = np.arange(m) / SR
        thud = np.sin(2 * math.pi * (90 * np.exp(-t * 14) + 48) * t) * np.exp(-t * 26) * 0.7
        slap = bandpass(r.standard_normal(m), 400, 2200, order=1) * np.exp(-t * 42) * 0.35
        s = int(tt * SR)
        y[s:s + m] += thud + slap
        tt += step
    y = y / (np.abs(y).max() or 1.0)
    return y.astype(np.float32)


GENERATORS = {
    "riser": lambda dur=None: gen_riser(dur or 2.2),
    "hit": lambda dur=None: gen_hit(),
    "gong": lambda dur=None: gen_gong(),
    "thunder": lambda dur=None: gen_thunder(dur or 4.0),
    "heartbeat": lambda dur=None: gen_heartbeat(dur or 4.0),
    "wind": lambda dur=None: gen_wind(dur or 6.0),
    "whisper": lambda dur=None: gen_whisper(dur or 2.4),
    "footsteps": lambda dur=None: gen_footsteps(dur or 2.0),
}


def resample_to(x: np.ndarray, sr_in: int, sr_out: int = SR) -> np.ndarray:
    if sr_in == sr_out:
        return x.astype(np.float32)
    g = math.gcd(sr_in, sr_out)
    return signal.resample_poly(x, sr_out // g, sr_in // g).astype(np.float32)


def load_library() -> dict:
    p = SOUNDS_DIR / "am-thanh.json"
    return json.loads(p.read_text(encoding="utf-8"))["am_thanh"] if p.exists() else {}


def cue_span(c: dict, meta: dict | None) -> tuple[float, float]:
    """(bắt đầu, kết thúc) của cue; peak_at đặt đỉnh của file đúng vào giây đó."""
    if "peak_at" in c and not meta:
        raise SystemExit(f"peak_at chi dung cho am thanh trong thu vien, khong dung cho '{c.get('type')}'")
    at = max(0.0, float(c["peak_at"]) - meta["dinh"]) if "peak_at" in c else float(c.get("at", 0))
    if "to" in c:
        end = float(c["to"])
        if end <= at:
            raise SystemExit(f"cue {c.get('type')}: 'to' phai lon hon 'at'")
        return at, end
    return at, at + float(c.get("dur") or (meta["thoi_luong"] if meta else 0))


def loop_to(x: np.ndarray, n: int, cross: float) -> np.ndarray:
    """Nối vòng x cho đủ n mẫu, chỗ nối chồng mờ cross giây."""
    c = min(int(cross * SR), len(x) // 3)
    if len(x) >= n:
        return x[:n].copy()
    up = np.sqrt(np.linspace(0, 1, c, dtype=np.float32))
    out = np.zeros(n + len(x), dtype=np.float32)
    s = 0
    while s < n:
        y = x.copy()
        if s and c:
            y[:c] *= up
        if c:
            y[-c:] *= up[::-1]
        out[s:s + len(x)] += y
        s += len(x) - c
    return out[:n]


def load_sound(meta: dict, dur: float | None = None) -> np.ndarray:
    x, sr = sf.read(str(SOUNDS_DIR / meta["file"]), dtype="float32", always_2d=True)
    x = resample_to(x.mean(axis=1), sr)
    if dur is None:
        return x
    n = int(dur * SR)
    return loop_to(x, n, meta["noi_vong"]) if meta["noi_vong"] else x[:n].copy()


def main() -> int:
    ap = argparse.ArgumentParser(description="Ambient bed + SFX mixer cho video truyện ma 2D")
    ap.add_argument("timeline", type=Path, help=".build/timeline.json hoặc thư mục build")
    ap.add_argument("--cues", type=Path, default=None, help="cues.json (tuỳ chọn)")
    ap.add_argument("-o", "--out", type=Path, default=None, help="file mix.wav")
    ap.add_argument("--bed-db", type=float, default=None, help="nền dưới giọng bao nhiêu dB RMS (mặc định -19)")
    ap.add_argument("--no-bed", action="store_true", help="chỉ ghép cue, không tạo nền")
    args = ap.parse_args()

    tl_path = args.timeline / "timeline.json" if args.timeline.is_dir() else args.timeline
    build = tl_path.parent
    tl = json.loads(tl_path.read_text(encoding="utf-8"))
    narration_path = build / tl.get("narration", "narration.wav")
    if not narration_path.exists():
        raise SystemExit(f"Khong tim thay loi doc: {narration_path}")

    voice, sr_v = sf.read(str(narration_path), dtype="float32")
    if voice.ndim > 1:
        voice = voice.mean(axis=1)
    voice = resample_to(voice, sr_v)
    total = len(voice) / SR

    cfg = {}
    if args.cues and args.cues.exists():
        cfg = json.loads(args.cues.read_text(encoding="utf-8"))
    bed_db = args.bed_db if args.bed_db is not None else float(cfg.get("bed_db", -19.0))

    # RMS giọng khi đang nói (bỏ khoảng lặng) để neo mức nền/cue
    frame = int(0.05 * SR)
    nfr = len(voice) // frame
    fr_rms = np.sqrt(np.mean(voice[: nfr * frame].reshape(nfr, frame) ** 2, axis=1) + 1e-12)
    active = fr_rms[fr_rms > max(fr_rms.max() * 0.08, 1e-4)]
    voice_rms = float(np.sqrt(np.mean(active ** 2))) if active.size else float(np.sqrt(np.mean(voice ** 2) + 1e-12))
    print(f"voice active RMS = {20*math.log10(voice_rms+1e-9):.1f} dBFS")

    mix = np.zeros(len(voice), dtype=np.float32)  # nền + nhạc + tiếng động; giọng cộng vào sau cùng

    library = load_library()
    cues = list(cfg.get("cues") or [])
    unknown = sorted({str(c.get("type")) for c in cues} - set(GENERATORS) - set(library))
    bed_name = cfg.get("bed")
    if bed_name and bed_name not in library:
        unknown.append(bed_name)
    if unknown:
        raise SystemExit(f"Khong co am thanh: {', '.join(unknown)}. Xem ten trong {SOUNDS_DIR / 'am-thanh.json'}")

    if not args.no_bed:
        bed = fade(load_sound(library[bed_name], total), SR, 1.5, 2.5) if bed_name else gen_bed(total)
        if len(bed) < len(mix):
            bed = np.pad(bed, (0, len(mix) - len(bed)))
        # hạ nền 8 dB trong lúc có nhạc để hai lớp không chồng đục
        duck = np.zeros(len(bed) // 441 + 1, dtype=np.float32)
        for c in cues:
            if library.get(c["type"], {}).get("loai") == "nhac":
                a, b = cue_span(c, library[c["type"]])
                duck[max(0, int(a * 100)):max(0, int(b * 100))] = 1
        if duck.any():
            duck = np.convolve(duck, np.ones(150, dtype=np.float32) / 150, mode="same")
            env = np.interp(np.arange(len(bed)) / 441, np.arange(len(duck)), duck)
            bed = bed * (10 ** (-8 * env / 20)).astype(np.float32)
        bed_rms = float(np.sqrt(np.mean(bed ** 2)) + 1e-9)
        scale = (voice_rms * (10 ** (bed_db / 20.0))) / bed_rms
        mix += bed[: len(mix)] * scale
        print(f"bed {bed_db:.1f} dB duoi giong (RMS nen = {20*math.log10(bed_rms*scale+1e-9):.1f} dBFS)")

    if not cues and not args.no_bed:
        # mặc định: gong nhẹ + riser trước mỗi chương (trừ chương đầu)
        for ch in tl.get("chapters", []):
            at = float(ch.get("start", 0))
            if at < 1.0:
                continue
            cues.append({"type": "gong", "at": at, "gain_db": -18})
            cues.append({"type": "riser", "at": max(0.0, at - 2.2), "dur": 2.2, "gain_db": -22})

    for c in cues:
        kind = c.get("type")
        meta = library.get(kind)
        music = bool(meta) and meta["loai"] == "nhac"
        at, end = cue_span(c, meta)
        dur = end - at if "to" in c else c.get("dur")
        if meta:
            cue = load_sound(meta, dur)
            if music or dur:
                f_in, f_out = (2.0, 3.0) if music else (0.01, 0.4)
                cue = fade(cue, SR, float(c.get("fade_in", f_in)), float(c.get("fade_out", f_out)))
        else:
            cue = GENERATORS[kind](dur)
        cue = resample_to(cue, SR)
        gain_db = float(c.get("gain_db", -16 if music else -14))
        amp = voice_rms * (10 ** (gain_db / 20.0))
        # nhạc neo theo RMS (như nền), hiệu ứng neo theo đỉnh
        # "neo": "rms" cho âm nền rải dài (mưa, ếch nhái, chợ), "dinh" cho tiếng động
        neo = c.get("neo") or ("rms" if music else "dinh")
        pk = float(np.sqrt(np.mean(cue ** 2)) if neo == "rms" else np.abs(cue).max()) or 1.0
        s = int(at * SR)
        if s < 0 or s >= len(mix):
            print(f"! cue {kind}@{c.get('at')} nam ngoai timeline ({total:.1f}s)")
            continue
        e = min(len(mix), s + len(cue))
        mix[s:e] += cue[: e - s] * (amp / pk)

    # khoảng nghỉ của giọng: nền tự nổi lên `duck_db` dB cho có không gian, giọng vào thì lùi lại
    duck_db = float(cfg.get("duck_db", 0))
    if duck_db:
        ev = np.convolve((fr_rms > max(fr_rms.max() * 0.06, 1e-4)).astype(np.float32), np.ones(9) / 9, mode="same").clip(0, 1)
        env = np.interp(np.arange(len(mix)) / frame, np.arange(len(ev)) + .5, ev)
        mix *= (10 ** (duck_db * (1 - env) / 20)).astype(np.float32)
    bg = mix.copy()
    mix = mix + voice
    q = np.abs(mix)  # hãm mềm đỉnh nhọn, không kéo nhỏ cả bài
    mix = np.where(q > .75, np.sign(mix) * (.75 + .14 * np.tanh((q - .75) / .14)), mix).astype(np.float32)
    ds = []
    for g in tl.get("segments", []):
        for x in g.get("sentences", []):
            i, j = int(x["start"] * SR), int(x["end"] * SR)
            if j - i > 4410:
                ds.append((20 * math.log10((np.sqrt(np.mean(voice[i:j] ** 2)) + 1e-9) / (np.sqrt(np.mean(bg[i:j] ** 2)) + 1e-9)), x["start"], x["text"][:44]))
    if ds:
        print(f"giong cao hon nen: tb {sum(d[0] for d in ds)/len(ds):.1f} dB, thap nhat {min(ds)[0]:.1f} dB; cau duoi 9 dB: {[(round(a, 1), round(b, 1), t) for a, b, t in ds if a < 9]}")
    # mono-compatible như video mẫu: ghi stereo dual-mono
    stereo = np.stack([mix, mix], axis=1)
    out = args.out or (build / "mix.wav")
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out), stereo, SR, subtype="PCM_16")
    print(f"OK {out} | {total:.1f}s = {total/60:.2f} min | peak {20*math.log10(float(np.abs(mix).max())+1e-9):.1f} dBFS | {len(cues)} cue")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
