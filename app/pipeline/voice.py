"""Step 4 – narration with OmniVoice (k2-fsa/OmniVoice): local engine or remote server,
Vietnamese text normalisation, per-segment caching and timeline re-timing."""
from __future__ import annotations

import base64
import hashlib
import html
import io
import os
import re
import threading
from pathlib import Path

import numpy as np
import requests
import soundfile as sf

SR = 24000
NONVERBAL = {"[laughter]", "[sigh]"}
INSTRUCT_ITEMS = {
    "gender": ["male", "female"],
    "age": ["child", "teenager", "young adult", "middle-aged", "elderly"],
    "pitch": ["very low pitch", "low pitch", "moderate pitch", "high pitch", "very high pitch"],
    "style": ["whisper"],
}


# ------------------------------------------------------------ text
def _num_vi(n: int) -> str:
    try:
        from num2words import num2words
        return num2words(n, lang="vi")
    except Exception:  # noqa: BLE001
        return str(n)


def normalize_vi(text: str) -> str:
    t = html.unescape(text or "")
    # keep supported non-verbal tags, drop other [...] tags
    t = re.sub(r"\[[^\]]{1,30}\]", lambda m: m.group(0) if m.group(0).lower() in NONVERBAL else " ", t)
    t = t.replace(">>", " ").replace("“", "").replace("”", "").replace('"', "")
    t = re.sub(r"(\d+)\s*%", lambda m: m.group(1) + " phần trăm", t)

    def dec(m):
        a, b = m.group(1), m.group(2)
        return f"{_num_vi(int(a))} phẩy {' '.join(_num_vi(int(c)) for c in b) if b.startswith('0') else _num_vi(int(b))}"

    t = re.sub(r"\b(\d{1,3}(?:\.\d{3})+)\b", lambda m: m.group(1).replace(".", ""), t)  # 1.000.000
    t = re.sub(r"\b(\d+),(\d+)\b", dec, t)
    t = re.sub(r"\d+", lambda m: _num_vi(int(m.group(0))), t)
    return re.sub(r"\s+", " ", t).strip()


PERCENT = {"th": " เปอร์เซ็นต์", "en": " percent"}


def normalize(text: str, lang: str = "vi") -> str:
    """Text → what OmniVoice reads, for the language of the new video."""
    if (lang or "vi") == "vi":
        return normalize_vi(text)
    t = html.unescape(text or "")
    t = re.sub(r"\[[^\]]{1,30}\]", lambda m: m.group(0) if m.group(0).lower() in NONVERBAL else " ", t)
    t = t.replace(">>", " ").replace("“", "").replace("”", "").replace('"', "")
    t = re.sub(r"(\d+)\s*%", lambda m: m.group(1) + PERCENT.get(lang, " %"), t)
    t = re.sub(r"(?<=\d)[.,](?=\d{3}\b)", "", t)  # 1,000,000

    def num(m):
        try:
            from num2words import num2words
            return " " + num2words(int(m.group(0)), lang=lang) + " "
        except Exception:  # noqa: BLE001 - unsupported language: OmniVoice reads the digits
            return m.group(0)

    t = re.sub(r"\d+", num, t)
    return re.sub(r"\s+", " ", t).strip()


# ------------------------------------------------------------ engines
class LocalEngine:
    _inst: "LocalEngine | None" = None
    _guard = threading.Lock()

    def __init__(self, model_id: str, device: str, log=print):
        import torch
        from omnivoice import OmniVoice

        if device == "auto":
            ok = torch.cuda.is_available() and torch.cuda.get_device_properties(0).total_memory > 6e9
            device = "cuda:0" if ok else "cpu"
        elif device == "cuda":
            device = "cuda:0"
        self.device = device
        self.key = (model_id, device)
        if device == "cpu":
            torch.set_num_threads(max(1, (os.cpu_count() or 4) - 2))
        dtype = torch.float16 if device.startswith("cuda") else torch.float32
        log(f"Nạp OmniVoice {model_id} trên {device} (lần đầu tải ~3,3 GB)…")
        self.model = OmniVoice.from_pretrained(model_id, device_map=device, dtype=dtype)
        self.prompts: dict[str, object] = {}
        self.lock = threading.Lock()
        log("OmniVoice sẵn sàng")

    @classmethod
    def get(cls, model_id: str, device: str, log=print) -> "LocalEngine":
        with cls._guard:
            want = (model_id, "cuda:0" if device == "cuda" else device)
            if cls._inst is None or (device != "auto" and cls._inst.key != want) or cls._inst.key[0] != model_id:
                cls._inst = None
                cls._inst = LocalEngine(model_id, device, log)
            return cls._inst

    def _prompt(self, ref_audio: str, ref_text: str | None):
        h = hashlib.sha1(Path(ref_audio).read_bytes() + (ref_text or "").encode()).hexdigest()
        if h not in self.prompts:
            self.prompts[h] = self.model.create_voice_clone_prompt(ref_audio=ref_audio, ref_text=ref_text or None)
        return self.prompts[h]

    def tts(self, text: str, *, ref_audio=None, ref_text=None, instruct=None, language="vi",
            num_step=32, speed=1.0, duration=None) -> np.ndarray:
        from omnivoice.models.omnivoice import OmniVoiceGenerationConfig

        kw = {"text": text, "language": language or None,
              "generation_config": OmniVoiceGenerationConfig(num_step=int(num_step))}
        if ref_audio:
            kw["voice_clone_prompt"] = self._prompt(ref_audio, ref_text)
        elif instruct:
            kw["instruct"] = instruct
        if duration:
            kw["duration"] = float(duration)
        elif speed and abs(float(speed) - 1.0) > 1e-3:
            kw["speed"] = float(speed)
        with self.lock:
            out = self.model.generate(**kw)
        return np.asarray(out[0], dtype=np.float32)


class RemoteEngine:
    """Talks to app/omnivoice_server.py running on a GPU box / Colab."""

    def __init__(self, url: str):
        self.url = url.rstrip("/")
        self.device = f"remote {self.url}"

    def tts(self, text: str, *, ref_audio=None, ref_text=None, instruct=None, language="vi",
            num_step=32, speed=1.0, duration=None) -> np.ndarray:
        payload = {"text": text, "language": language, "num_step": num_step, "speed": speed,
                   "duration": duration, "instruct": instruct, "ref_text": ref_text}
        if ref_audio:
            payload["ref_audio_b64"] = base64.b64encode(Path(ref_audio).read_bytes()).decode()
        r = requests.post(self.url + "/tts", json=payload, timeout=600)
        if not r.ok:
            raise RuntimeError(f"OmniVoice server lỗi {r.status_code}: {r.text[:300]}")
        audio, sr = sf.read(io.BytesIO(r.content), dtype="float32")
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        if sr != SR:
            import librosa
            audio = librosa.resample(audio, orig_sr=sr, target_sr=SR)
        return audio


def get_engine(settings: dict, log=print):
    if settings.get("omnivoice_url"):
        return RemoteEngine(settings["omnivoice_url"])
    return LocalEngine.get(settings.get("omnivoice_model") or "k2-fsa/OmniVoice",
                           settings.get("omnivoice_device") or "auto", log)


# ------------------------------------------------------------ helpers
def voice_signature(v: dict, job_dir: Path) -> str:
    """Identity of the current voice, so cached segment audio is reused only when valid."""
    h = hashlib.sha1()
    if v.get("ref_audio") and (job_dir / v["ref_audio"]).exists():
        h.update((job_dir / v["ref_audio"]).read_bytes())
        h.update((v.get("ref_text") or "").encode())
    else:
        h.update(("instruct:" + (v.get("instruct") or "auto")).encode())
    h.update(f"{v.get('num_step', 32)}|{v.get('speed', 1.0)}|{v.get('language', 'vi')}".encode())
    return h.hexdigest()[:16]


def synth_args(v: dict, job_dir: Path) -> dict:
    ref = v.get("ref_audio")
    return {
        "ref_audio": str(job_dir / ref) if ref and (job_dir / ref).exists() else None,
        "ref_text": v.get("ref_text") or None,
        "instruct": v.get("instruct") or None,
        "language": v.get("language") or "vi",
        "num_step": int(v.get("num_step") or 32),
        "speed": float(v.get("speed") or 1.0),
    }


def save_wav(path: Path | str, audio: np.ndarray) -> float:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    audio = np.clip(audio, -1, 1)
    sf.write(str(path), audio, SR, subtype="PCM_16")
    return round(len(audio) / SR, 3)


def to_ref_wav(src: Path, dst: Path, max_sec: float = 15.0) -> float:
    """Convert any uploaded audio to 24 kHz mono wav (trimmed)."""
    from ..core import FFMPEG, run
    run([FFMPEG, "-y", "-v", "error", "-i", str(src), "-t", str(max_sec), "-ac", "1", "-ar", str(SR), str(dst)])
    info = sf.info(str(dst))
    return round(info.frames / info.samplerate, 2)


# ------------------------------------------------------------ timeline
def build_timeline(segments: list[dict], duration: float, timing: str = "natural",
                   pause_scale: float = 1.0, lang: str = "vi", read_unvoiced: bool = False) -> dict:
    """Place every voiced segment on a new timeline and return anchor pairs so the
    picture track can be warped to stay in sync (np.interp(orig_t, orig, new))."""
    def voiced(s):
        return not s.get("mute") and s.get("tts") and s["tts"].get("dur")

    def length(s):  # text-only lines ("mute": shown as captions / speech bubbles) hold for their reading time
        if voiced(s):
            return s["tts"]["dur"]
        from .storyboard import read_secs
        return read_secs(s.get("text") or "", s.get("kind") or "narr", lang)

    active = [s for s in sorted(segments, key=lambda s: s["start"])
              if (s.get("text") or "").strip() and (voiced(s) or s.get("mute") or read_unvoiced)]
    orig, new = [0.0], [0.0]
    t_new, prev_end = 0.0, 0.0
    placed = []
    for i, s in enumerate(active):
        o_start = max(s["start"], prev_end)
        gap = o_start - prev_end
        if timing == "match":
            g = gap
        elif i == 0:
            g = min(gap, 2.0)
        else:
            g = min(max(gap * pause_scale, 0.15), 3.0)
        start = t_new + g
        dur = length(s)
        o_end = max(s["end"], o_start + 0.05)
        orig += [o_start, o_end]
        new += [start, start + dur]
        placed.append({"id": s["id"], "start": round(start, 3), "end": round(start + dur, 3)})
        t_new, prev_end = start + dur, o_end
    tail = max(duration - prev_end, 0.0)
    total = t_new + (tail if timing == "match" else min(max(tail, 0.6), 4.0))
    orig.append(max(duration, prev_end + 0.01))
    new.append(total)
    return {"orig": orig, "new": new, "segments": placed, "total": round(total, 3)}


def warp(t: float, tl: dict) -> float:
    return float(np.interp(t, tl["orig"], tl["new"]))


def mix_narration(job_dir: Path, segments: list[dict], tl: dict, out: Path) -> None:
    buf = np.zeros(int(tl["total"] * SR) + SR, dtype=np.float32)
    by_id = {s["id"]: s for s in segments}
    for p in tl["segments"]:
        s = by_id[p["id"]]
        if s.get("mute") or not (s.get("tts") or {}).get("file") or not (job_dir / s["tts"]["file"]).exists():
            continue  # text-only line (or not read yet): silence while it is on screen
        f = job_dir / s["tts"]["file"]
        a, sr = sf.read(str(f), dtype="float32")
        i = int(p["start"] * SR)
        buf[i:i + len(a)] += a[: max(0, len(buf) - i)]
    peak = float(np.abs(buf).max() or 1.0)
    if peak > 0.98:
        buf *= 0.98 / peak
    sf.write(str(out), buf[: int(tl["total"] * SR)], SR, subtype="PCM_16")
