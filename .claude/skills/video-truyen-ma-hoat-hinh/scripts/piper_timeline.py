"""Sinh lời đọc nhiều giọng Piper cho video truyện ma hoạt hình.

Đọc một file script JSON (các đoạn theo speaker) -> cắt câu, tổng hợp từng câu
bằng Piper trong cùng tiến trình (nạp model 1 lần / giọng), chèn khoảng lặng
giữa câu và giữa đoạn, ghi ra:
    <build>/clips/<id>.wav        từng câu
    <build>/narration.wav         lời đọc hoàn chỉnh (22.050 Hz, mono)
    <build>/timeline.json         mốc thời gian từng câu / đoạn / chương

Cách dùng (luôn -X utf8):
    .venv\\Scripts\\python.exe -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/piper_timeline.py ^
        workspace/ten-video/script.json -o workspace/ten-video/.build

Định dạng script.json:
{
  "title": "Quỷ nhập tràng",
  "voices": {
    "narrator": {"voice": "ngocngan3701", "length_scale": 0.98},
    "co_tu":    {"voice": "mytam2", "length_scale": 1.11},
    "ba_noi":   {"voice": "vietthao3886", "length_scale": 1.39}
  },
  "sentence_silence": 0.32,     // tuỳ chọn: nghỉ giữa 2 câu trong cùng 1 đoạn
  "paragraph_silence": 0.55,    // tuỳ chọn: nghỉ sau mỗi đoạn (nếu không ghi "pause")
  "segments": [
    {"speaker": "narrator", "text": "Ở quê tôi, nhà nào có người mất..."},
    {"chapter": "Lời kể cô Tư"},
    {"speaker": "co_tu", "text": "Lúc con la, cô đang ở trong buồng sau...", "pause": 0.8}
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
    import soundfile as sf
    import numpy as np
except Exception as exc:  # noqa: BLE001
    sys.exit(f"Thieu goi soundfile/numpy trong .venv: {exc}")

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_VOICES_DIR = ROOT / "data" / "piper"
if not DEFAULT_VOICES_DIR.exists() and ROOT.parent.name == "worktrees":  # git worktree: giọng chỉ có ở bản chính
    DEFAULT_VOICES_DIR = ROOT.parents[2] / "data" / "piper"

_SENT_END = re.compile(r"(?<=[.!?…])\s+|\n+")


def split_sentences(text: str) -> list[str]:
    text = re.sub(r"[ \t]+", " ", (text or "").strip())
    if not text:
        return []
    parts = [p.strip() for p in _SENT_END.split(text)]
    out: list[str] = []
    for p in parts:
        if not p:
            continue
        # gộp mảnh quá ngắn vào câu trước (vd: số thứ tự, viết tắt bị cắt lầm)
        if out and len(p) < 3:
            out[-1] = (out[-1] + " " + p).strip()
        else:
            out.append(p)
    return out


def load_manifest(voices_dir: Path) -> dict:
    p = voices_dir / "voices.json"
    if not p.exists():
        # bản mẫu đi kèm skill (giúp clone repo mới vẫn có cấu hình giọng)
        p = Path(__file__).resolve().parents[1] / "assets" / "voices.json"
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8")).get("voices", {})
        except Exception:  # noqa: BLE001
            pass
    return {}


def resolve_voice(spec, manifest: dict, voices_dir: Path) -> tuple[Path, float, str]:
    """spec: 'taian2' | {'voice':'taian2','length_scale':1.2} | đường dẫn .onnx"""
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
        raise SystemExit(f"Khong tim thay model: {model}")
    if ls is None:
        ls = 1.15
    return model, float(ls), model.stem


def trim_silence(x: np.ndarray, sr: int, thr: float = 0.004, pad: float = 0.03) -> np.ndarray:
    if x.size == 0:
        return x
    a = np.abs(x)
    idx = np.where(a > thr)[0]
    if idx.size == 0:
        return x
    lo = max(0, idx[0] - int(pad * sr))
    hi = min(len(x), idx[-1] + int(pad * sr))
    return x[lo:hi]


def loc_giong(x: np.ndarray, sr: int, kieu: str) -> np.ndarray:
    """Giọng qua loa sắt ("loa") hoặc vọng xa ("vong"). Khai trong VOICES: {"voice":…, "loc":"loa"}."""
    y = np.concatenate([x, np.zeros(int(sr * .22), dtype=np.float32)])
    if kieu == "loa":
        f = np.fft.rfftfreq(len(y), 1 / sr); lo, hi = 380.0, 3600.0
        g = 1 / (1 + (lo / np.maximum(f, 1)) ** 6) ** .5 / (1 + (f / hi) ** 6) ** .5 * (1 + 1.1 * np.exp(-((f - 1700) / 700) ** 2))
        y = np.fft.irfft(np.fft.rfft(y) * g, len(y)); y = np.tanh(y / (np.abs(y).max() + 1e-6) * 2.2)
    r = y.copy()
    for tre, muc in ((.085, .26), (.15, .13)) if kieu == "loa" else ((.11, .4), (.21, .24)):
        d = int(sr * tre); r[d:] += y[:-d] * muc
    e = lambda v: float(np.sqrt(np.mean(v[np.abs(v) > .02] ** 2))) if (np.abs(v) > .02).any() else 1.0
    r = r / e(r) * e(x)
    return np.clip(r, -.97, .97).astype(np.float32)


def main() -> int:
    ap = argparse.ArgumentParser(description="Piper multi-voice timeline builder")
    ap.add_argument("script", type=Path, help="script.json (segments theo speaker)")
    ap.add_argument("-o", "--out", type=Path, default=None, help="thư mục build (mặc định <script_dir>/.build)")
    ap.add_argument("--voices-dir", type=Path, default=DEFAULT_VOICES_DIR)
    ap.add_argument("--only", default="", help="chỉ sinh các đoạn có số thứ tự này, vd 0,1,5")
    ap.add_argument("--from-segment", type=int, default=None)
    ap.add_argument("--to-segment", type=int, default=None)
    ap.add_argument("--no-cache", action="store_true")
    args = ap.parse_args()

    script = json.loads(args.script.read_text(encoding="utf-8"))
    out = args.out or (args.script.parent / ".build")
    clips_dir = out / "clips"
    cache_dir = out / "cache"
    clips_dir.mkdir(parents=True, exist_ok=True)
    if not args.no_cache:
        cache_dir.mkdir(parents=True, exist_ok=True)

    manifest = load_manifest(args.voices_dir)
    voices_spec = script.get("voices") or {"narrator": {"voice": "ngocngan3701"}}
    voices_cfg: dict[str, dict] = {}
    for role, spec in voices_spec.items():
        model, ls, voice_name = resolve_voice(spec, manifest, args.voices_dir)
        voices_cfg[role] = {"model": model, "length_scale": ls, "voice_name": voice_name, "loc": spec.get("loc") if isinstance(spec, dict) else None}

    sent_gap = float(script.get("sentence_silence", 0.32))
    para_gap = float(script.get("paragraph_silence", 0.55))
    default_role = next(iter(voices_cfg))

    # nạp model lười (chỉ giọng nào dùng tới mới nạp)
    loaded: dict[str, object] = {}

    def get_voice(role: str):
        cfg = voices_cfg[role]
        key = str(cfg["model"])
        if key not in loaded:
            try:
                from piper_tts import PiperVoice
            except Exception as exc:  # noqa: BLE001
                raise SystemExit(f"Chua co piper-tts trong .venv (pip install piper-tts): {exc}")
            loaded[key] = PiperVoice.load(str(cfg["model"]))
        return loaded[key]

    segs_raw = script.get("segments") or []
    only = {int(x) for x in args.only.split(",") if x.strip() != ""} if args.only else None
    timeline_segments: list[dict] = []
    chapters: list[dict] = []
    pieces: list[np.ndarray] = []
    cursor = 0.0
    sr_out = 22050
    sent_counter = 0
    seg_counter = 0

    def emit_silence(sec: float):
        nonlocal cursor
        if sec > 0:
            pieces.append(np.zeros(int(round(sec * sr_out)), dtype=np.float32))
            cursor += sec

    for raw in segs_raw:
        if "chapter" in raw and "text" not in raw:
            chapters.append({"title": raw["chapter"], "start": round(cursor, 3)})
            continue
        text = (raw.get("text") or raw.get("say") or "").strip()
        if not text:
            continue
        idx = seg_counter
        seg_counter += 1
        if args.from_segment is not None and idx < args.from_segment:
            # vẫn cần thời lượng để timeline không lệch -> sinh rồi bỏ? đơn giản: vẫn sinh
            pass
        sk_role = raw.get("speaker") or default_role
        if sk_role not in voices_cfg:
            raise SystemExit(f"Speaker '{sk_role}' khong co trong voices (co: {', '.join(voices_cfg)})")
        if only is not None and idx not in only and args.from_segment is None:
            # chỉ dựng các đoạn được chọn (dùng để thử nhanh) -> bỏ qua khỏi timeline
            continue
        cfg = voices_cfg[sk_role]
        sents = raw.get("sentences") or split_sentences(text)
        seg_start = cursor
        seg_sents: list[dict] = []

        for si, sent in enumerate(sents):
            s_start = cursor
            cache_key = hashlib.sha1(f"{cfg['model']}|{cfg['length_scale']}|{sent}".encode("utf-8")).hexdigest()[:16]
            cache_wav = cache_dir / f"{cache_key}.wav"
            if not args.no_cache and cache_wav.exists() and cache_wav.stat().st_size > 1000:
                audio, sr = sf.read(str(cache_wav), dtype="float32")
                if audio.ndim > 1:
                    audio = audio.mean(axis=1)
            else:
                from piper_tts import SynthesisConfig
                voice = get_voice(sk_role)
                syn = SynthesisConfig(length_scale=cfg["length_scale"], normalize_audio=True)
                chunks = [c.audio_float_array.astype(np.float32) for c in voice.synthesize(sent, syn_config=syn)]
                if not chunks:
                    continue
                audio = np.concatenate(chunks)
                sr = sr_out
                audio = trim_silence(audio, sr)
                if not args.no_cache:
                    sf.write(str(cache_wav), audio, sr, subtype="PCM_16")
            if cfg.get("loc"): audio = loc_giong(audio, sr, cfg["loc"])
            dur = len(audio) / sr
            sent_counter += 1
            clip_name = f"seg{idx:04d}_s{si + 1:02d}.wav"
            sf.write(str(clips_dir / clip_name), audio, sr, subtype="PCM_16")
            # đệm 0 nếu sr lệch (hiếm) — đa số là 22050
            pieces.append(audio)
            cursor += dur
            seg_sents.append({"text": sent, "start": round(s_start, 3), "end": round(cursor, 3),
                              "dur": round(dur, 3), "clip": clip_name})
            if si < len(sents) - 1:
                emit_silence(sent_gap)

        end_pause = raw.get("pause")
        if end_pause is None:
            end_pause = para_gap
        seg_end = cursor
        seg_meta = {}
        if raw.get("label"):
            seg_meta["label"] = raw["label"]
        if "quotes" in raw:
            seg_meta["quotes"] = bool(raw["quotes"])
        timeline_segments.append({
            "id": idx, "speaker": sk_role, "voice": cfg["voice_name"], "text": text,
            "start": round(seg_start, 3), "end": round(seg_end, 3),
            "dur": round(seg_end - seg_start, 3), "chars": len(text),
            "pause_after": round(float(end_pause), 3), "sentences": seg_sents, **seg_meta,
        })
        emit_silence(float(end_pause))

    if not pieces:
        raise SystemExit("Khong sinh duoc doan am thanh nao.")
    full = np.concatenate(pieces)
    peak = float(np.abs(full).max()) if full.size else 0.0
    if peak > 0.98:
        full = full * (0.98 / peak)
    narration = out / "narration.wav"
    sf.write(str(narration), full, sr_out, subtype="PCM_16")
    total = round(len(full) / sr_out, 3)
    timeline = {
        "title": script.get("title", ""),
        "sample_rate": sr_out,
        "total_duration": total,
        "narration": narration.name,
        "chapters": chapters,
        "segments": timeline_segments,
        "counts": {"segments": len(timeline_segments),
                   "sentences": sum(len(s["sentences"]) for s in timeline_segments),
                   "chars": sum(s["chars"] for s in timeline_segments)},
    }
    (out / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK {narration}  {total:.1f}s = {total/60:.2f} min | {len(timeline_segments)} doan, "
          f"{timeline['counts']['sentences']} cau, {timeline['counts']['chars']} ky tu, "
          f"{timeline['counts']['chars']/max(total,1):.1f} ky tu/s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
