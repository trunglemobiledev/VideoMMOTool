"""Sinh lời đọc TIẾNG THÁI nhiều giọng Piper cho video truyện ma hoạt hình (kênh Thái).

Đọc script.json (các đoạn theo speaker) -> cắt câu/vế tiếng Thái, chuẩn hoá chữ cho từng loại
giọng (số -> chữ Thái, khai triển ๆ, lọc ký tự model không có), tổng hợp từng câu bằng Piper
(nạp model 1 lần / giọng), đưa mọi giọng về 22.050 Hz, chèn khoảng lặng, ghi ra:
    <build>/clips/<id>.wav        từng câu
    <build>/narration.wav         lời đọc hoàn chỉnh (22.050 Hz, mono)
    <build>/timeline.json         mốc thời gian từng câu / đoạn / chương (+ tốc độ âm tiết/giây)

Cách dùng (luôn -X utf8):
    .venv\\Scripts\\python.exe -X utf8 .claude/skills/video-truyen-ma-thai/scripts/piper_timeline.py ^
        workspace/ten-video/script.json -o workspace/ten-video/.build

script.json:
{
  "title": "แมวดำข้ามศพ",
  "voices": {
    "narrator": {"voice": "mms_male_narrator", "length_scale": 1.0},
    "pa_nuan":  {"voice": "tsync2", "length_scale": 1.0},
    "yai":      {"voice": "tsync2", "length_scale": 1.12}
  },
  "sentence_silence": 0.32,     // nghỉ sau câu kết thúc bằng xuống dòng / . ! ?
  "clause_silence": 0.2,        // nghỉ sau vế ngắt bằng khoảng trắng (kiểu viết tiếng Thái)
  "paragraph_silence": 0.55,    // nghỉ sau mỗi đoạn (nếu không ghi "pause")
  "segments": [
    {"speaker": "narrator", "text": "ที่หมู่บ้านของผม ..."},
    {"chapter": "คำเล่าของป้านวล"},
    {"speaker": "pa_nuan", "label": "ป้านวล", "text": "...", "pause": 0.8}
  ]
}
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

try:
    import numpy as np
    import soundfile as sf
except Exception as exc:  # noqa: BLE001
    sys.exit(f"Thieu goi soundfile/numpy trong .venv: {exc}")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thai_text import LATIN_RE, split_sentences, syllables, tts_text, vlen  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_VOICES_DIR = ROOT / "data" / "piper-th"
SR_OUT = 22050
DEFAULT_NARRATOR = {"voice": "mms_male_narrator", "length_scale": 1.0}


def load_manifest(voices_dir: Path) -> dict:
    p = voices_dir / "voices.json"
    if not p.exists():
        p = Path(__file__).resolve().parents[1] / "assets" / "voices.json"
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8")).get("voices", {})
        except Exception:  # noqa: BLE001
            pass
    return {}


def resolve_voice(spec, manifest: dict, voices_dir: Path) -> tuple[Path, float, str]:
    """spec: 'tsync2' | {'voice':'tsync2','length_scale':1.1} | đường dẫn .onnx"""
    ls = None
    if isinstance(spec, dict):
        name = spec.get("voice") or spec.get("model") or spec.get("name")
        ls = spec.get("length_scale")
    else:
        name = str(spec)
    model = Path(name)
    if not model.is_absolute():
        if name in manifest:
            model = voices_dir / manifest[name]["file"]
            if ls is None:
                ls = manifest[name].get("length_scale")
        else:
            model = voices_dir / (name if name.endswith(".onnx") else name + ".onnx")
    if not model.exists():
        raise SystemExit(f"Khong tim thay model: {model}  (tai giong: references/giong-noi-piper.md muc 7)")
    if ls is None:
        ls = 1.0
    return model, float(ls), model.stem


def voice_noise(spec, manifest: dict) -> dict:
    """noise_scale / noise_w của giọng: ưu tiên script.json, rồi voices.json, rồi mặc định của model.
    Với giọng MMS hạ noise (0,4 / 0,5) giúp đọc rõ hơn hẳn (Whisper khớp 0,77 -> 0,83)."""
    name = spec.get("voice") if isinstance(spec, dict) else str(spec)
    base = manifest.get(name, {}) if isinstance(name, str) else {}
    out = {}
    for key, src in (("noise_scale", "noise_scale"), ("noise_w_scale", "noise_w")):
        val = (spec.get(src) if isinstance(spec, dict) else None)
        if val is None:
            val = base.get(src)
        if val is not None:
            out[key] = float(val)
    return out


def model_info(model: Path) -> dict:
    cfg = json.loads(Path(str(model) + ".json").read_text(encoding="utf-8"))
    ptype = cfg.get("phoneme_type", "espeak")
    allowed = set(cfg.get("phoneme_id_map", {})) if ptype == "text" else None
    return {"sr": int(cfg.get("audio", {}).get("sample_rate", SR_OUT)), "ptype": ptype, "allowed": allowed}


def resample(x: np.ndarray, sr: int, target: int = SR_OUT) -> np.ndarray:
    if sr == target or x.size == 0:
        return x.astype(np.float32)
    from math import gcd
    from scipy.signal import resample_poly
    g = gcd(sr, target)
    return resample_poly(x, target // g, sr // g).astype(np.float32)


def trim_silence(x: np.ndarray, sr: int, thr: float = 0.004, pad: float = 0.03) -> np.ndarray:
    if x.size == 0:
        return x
    idx = np.where(np.abs(x) > thr)[0]
    if idx.size == 0:
        return x
    lo = max(0, idx[0] - int(pad * sr))
    hi = min(len(x), idx[-1] + int(pad * sr))
    return x[lo:hi]


def main() -> int:
    ap = argparse.ArgumentParser(description="Piper multi-voice timeline builder (Thai)")
    ap.add_argument("script", type=Path, help="script.json (segments theo speaker)")
    ap.add_argument("-o", "--out", type=Path, default=None, help="thư mục build (mặc định <script_dir>/.build)")
    ap.add_argument("--voices-dir", type=Path, default=DEFAULT_VOICES_DIR)
    ap.add_argument("--only", default="", help="chỉ sinh các đoạn có số thứ tự này, vd 0,1,5")
    ap.add_argument("--max-chars", type=int, default=58, help="độ dài tối đa 1 câu/vế (ký tự hiển thị)")
    ap.add_argument("--no-cache", action="store_true")
    args = ap.parse_args()

    script = json.loads(args.script.read_text(encoding="utf-8"))
    out = args.out or (args.script.parent / ".build")
    clips_dir, cache_dir = out / "clips", out / "cache"
    clips_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    manifest = load_manifest(args.voices_dir)
    voices_cfg: dict[str, dict] = {}
    for role, spec in (script.get("voices") or {"narrator": DEFAULT_NARRATOR}).items():
        model, ls, vname = resolve_voice(spec, manifest, args.voices_dir)
        voices_cfg[role] = {"model": model, "length_scale": ls, "voice_name": vname,
                            "noise": voice_noise(spec, manifest), **model_info(model)}

    sent_gap = float(script.get("sentence_silence", 0.32))
    clause_gap = float(script.get("clause_silence", 0.2))
    para_gap = float(script.get("paragraph_silence", 0.55))
    default_role = next(iter(voices_cfg))
    loaded: dict[str, object] = {}

    def get_voice(cfg: dict):
        key = str(cfg["model"])
        if key not in loaded:
            try:
                from piper_tts import PiperVoice
            except Exception as exc:  # noqa: BLE001
                raise SystemExit(f"Chua co piper-tts trong .venv (pip install piper-tts): {exc}")
            loaded[key] = PiperVoice.load(key)
        return loaded[key]

    only = {int(x) for x in args.only.split(",") if x.strip()} if args.only else None
    segs, chapters, pieces = [], [], []
    warnings: list[str] = []
    cursor = 0.0
    seg_counter = 0

    def silence(sec: float):
        nonlocal cursor
        if sec > 0:
            pieces.append(np.zeros(int(round(sec * SR_OUT)), dtype=np.float32))
            cursor += sec

    for raw in script.get("segments") or []:
        if "chapter" in raw and "text" not in raw:
            chapters.append({"title": raw["chapter"], "start": round(cursor, 3)})
            continue
        text = (raw.get("text") or raw.get("say") or "").strip()
        if not text:
            continue
        idx = seg_counter
        seg_counter += 1
        role = raw.get("speaker") or default_role
        if role not in voices_cfg:
            raise SystemExit(f"Speaker '{role}' khong co trong voices (co: {', '.join(voices_cfg)})")
        if only is not None and idx not in only:
            continue
        if LATIN_RE.search(text):
            warnings.append(f"doan {idx}: co chu Latin ({', '.join(sorted(set(re.findall(r'[A-Za-z][A-Za-z0-9.@_-]*', text))))[:80]}) "
                            "— giong Thai khong doc duoc, hay viet bang chu Thai hoac dua len man hinh")
        cfg = voices_cfg[role]
        if raw.get("sentences"):
            sents = [(s, True) for s in raw["sentences"]]
        else:
            sents = split_sentences(text, args.max_chars)
        seg_start = cursor
        seg_sents = []
        for si, (sent, hard) in enumerate(sents):
            # KHÔNG tách từ sẵn cho tsync2: đã thử, Whisper khớp tụt 0,96 -> 0,60
            spoken, dropped = tts_text(sent, cfg["allowed"])
            if dropped:
                warnings.append(f"doan {idx} cau {si + 1}: bo ky tu model khong co: {dropped!r}")
            if not spoken:
                continue
            s_start = cursor
            ck = hashlib.sha1(f"{cfg['model']}|{cfg['length_scale']}|{sorted(cfg['noise'].items())}|{spoken}"
                              .encode("utf-8")).hexdigest()[:16]
            cw = cache_dir / f"{ck}.wav"
            if not args.no_cache and cw.exists() and cw.stat().st_size > 1000:
                audio, sr = sf.read(str(cw), dtype="float32")
                if audio.ndim > 1:
                    audio = audio.mean(axis=1)
            else:
                from piper_tts import SynthesisConfig
                syn = SynthesisConfig(length_scale=cfg["length_scale"], normalize_audio=True, **cfg["noise"])
                chunks = [c.audio_float_array.astype(np.float32) for c in get_voice(cfg).synthesize(spoken, syn_config=syn)]
                if not chunks:
                    continue
                audio = resample(trim_silence(np.concatenate(chunks), cfg["sr"]), cfg["sr"])
                sr = SR_OUT
                if not args.no_cache:
                    sf.write(str(cw), audio, sr, subtype="PCM_16")
            if sr != SR_OUT:
                audio = resample(audio, sr)
            dur = len(audio) / SR_OUT
            clip = f"seg{idx:04d}_s{si + 1:02d}.wav"
            sf.write(str(clips_dir / clip), audio, SR_OUT, subtype="PCM_16")
            pieces.append(audio)
            cursor += dur
            seg_sents.append({"text": sent, "spoken": spoken, "start": round(s_start, 3), "end": round(cursor, 3),
                              "dur": round(dur, 3), "clip": clip, "syl": syllables(sent)})
            if si < len(sents) - 1:
                silence(sent_gap if hard else clause_gap)
        end_pause = raw.get("pause")
        if end_pause is None:
            end_pause = para_gap
        meta = {}
        if raw.get("label"):
            meta["label"] = raw["label"]
        if "quotes" in raw:
            meta["quotes"] = bool(raw["quotes"])
        segs.append({"id": idx, "speaker": role, "voice": cfg["voice_name"], "text": text,
                     "start": round(seg_start, 3), "end": round(cursor, 3), "dur": round(cursor - seg_start, 3),
                     "chars": vlen(text), "syl": sum(s["syl"] for s in seg_sents),
                     "pause_after": round(float(end_pause), 3), "sentences": seg_sents, **meta})
        silence(float(end_pause))

    if not pieces:
        raise SystemExit("Khong sinh duoc doan am thanh nao.")
    full = np.concatenate(pieces)
    peak = float(np.abs(full).max()) if full.size else 0.0
    if peak > 0.98:
        full = full * (0.98 / peak)
    narration = out / "narration.wav"
    sf.write(str(narration), full, SR_OUT, subtype="PCM_16")
    total = round(len(full) / SR_OUT, 3)
    speech = sum(s["dur"] for seg in segs for s in seg["sentences"])
    counts = {"segments": len(segs), "sentences": sum(len(s["sentences"]) for s in segs),
              "chars": sum(s["chars"] for s in segs), "syllables": sum(s["syl"] for s in segs)}
    per_voice: dict[str, dict] = {}
    for seg in segs:
        d = per_voice.setdefault(seg["speaker"], {"syl": 0, "speech": 0.0})
        d["syl"] += seg["syl"]
        d["speech"] += sum(s["dur"] for s in seg["sentences"])
    rates = {k: round(v["syl"] / max(v["speech"], 0.1), 2) for k, v in per_voice.items()}
    timeline = {"title": script.get("title", ""), "language": "th", "sample_rate": SR_OUT,
                "total_duration": total, "narration": narration.name, "chapters": chapters, "segments": segs,
                "counts": counts, "speech_ratio": round(speech / max(total, 0.1), 3),
                "syl_per_sec": round(counts["syllables"] / max(total, 0.1), 2),
                "syl_per_sec_speaking": rates}
    (out / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    for w in warnings[:30]:
        print("! " + w)
    print(f"OK {narration}  {total:.1f}s = {total / 60:.2f} min | {counts['segments']} doan, {counts['sentences']} cau, "
          f"{counts['syllables']} am tiet, {timeline['syl_per_sec']} am tiet/s (ca khoang lang), "
          f"loi doc {timeline['speech_ratio'] * 100:.0f}% | khi noi: {rates}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
