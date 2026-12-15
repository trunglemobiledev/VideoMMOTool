"""Paper-collage video builder: storyboard.json -> MP4.

    python -X utf8 collage.py check   story.json           timing table + problems, no rendering
    python -X utf8 collage.py stills  story.json           one picture per scene (contact sheets) + layout warnings
    python -X utf8 collage.py voice   story.json           narration only (cached per sentence)
    python -X utf8 collage.py render  story.json [--out x.mp4] [--preview] [--no-voice] [--from 0 --to 20]
    python -X utf8 collage.py preview story.json           .build/preview.html with a scrub bar

Everything it makes goes to <storyboard folder>/.build/ (safe to delete).
Needs: ffmpeg in PATH, Chrome or Edge, python packages playwright numpy pillow soundfile
(opencv-python for photo cut-outs, the VideoMMO app + omnivoice for narration).
"""
from __future__ import annotations

import argparse
import base64
import hashlib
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

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "assets" / "engine"
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
SR = 24000
SPEECH_RATE = 4.6   # syllables per second of the reference video's narrator (fast, short-form)
LEAD, TAIL = 0.12, 0.28   # silence before / after each scene's sentence


def log(*a):
    print(*a, flush=True)


def jload(p: Path):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def jdump(p: Path, obj):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


# ------------------------------------------------------------------ text / timing
def syllables(text: str) -> int:
    """Vietnamese: one written word = one syllable. Digits count as the words they are read as."""
    n = 0
    for w in re.findall(r"[^\s]+", text or ""):
        parts = re.findall(r"\d+", w.replace(".", "") if re.fullmatch(r"\D*\d{1,3}(\.\d{3})+\D*", w) else w)
        if parts:
            n += sum(_num_syllables(p) for p in parts) + (1 if re.search(r"\d[:h]\d", w) else 0)   # 08:12 = "tám giờ mười hai"
        elif re.search(r"\w", w):
            n += 1
    return n


def _num_syllables(digits: str) -> int:
    """How many words a number takes when read: 6 → 1, 47 → 3, 200 → 2, 5000 → 2, 280516 → 9."""
    try:
        from num2words import num2words
        return len(num2words(int(digits), lang="vi").split())
    except Exception:  # noqa: BLE001 - package missing: every non-zero digit is "digit + unit", the last one just "digit"
        d = digits.lstrip("0") or "0"
        return max(1, sum((1 if i == len(d) - 1 else 2) for i, c in enumerate(d) if c != "0"))


def speech_len(text: str) -> float:
    return max(0.6, syllables(text) / SPEECH_RATE)


def _norm(s: str) -> str:
    """Lower-case, and stretch numbers to the length they take when read aloud ("200" = "hai trăm")."""
    s = re.sub(r"\d[\d.,:]*\d|\d", lambda m: m.group(0) + "~" * max(0, syllables(m.group(0)) * 4 - len(m.group(0))), (s or "").lower())
    return re.sub(r"\s+", " ", s).strip()


def cue_fraction(say: str, phrase: str, start: int = 0) -> float | None:
    """Where in the sentence a phrase is spoken, as 0..1 (letters before it / all letters).
    A phrase said more than once resolves to its first occurrence from character `start`, so cues
    listed in reading order ("số… số… số") each land on the next one."""
    a, b = _norm(say), _norm(phrase)
    if not a or not b:
        return None
    i = a.find(b, min(len(a), start))
    if i < 0:
        i = a.find(b)
    return None if i < 0 else i / len(a)


def resolve_time(v, sc: dict, prev: float, where: str, warn: list, st: dict | None = None) -> float:
    """at / out value -> seconds from the start of the scene."""
    dur, sp, lead = sc["dur"], sc["_speech"], sc["_lead"]
    if v is None:
        return 0.0
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if s.startswith("+"):
        return prev + float(s[1:])
    if s.endswith("%"):
        return dur * float(s[:-1]) / 100
    if s.startswith("@"):
        st = st if st is not None else {}
        f = cue_fraction(sc.get("say", ""), s[1:], st.get(s, 0))
        if f is not None:   # the same phrase cued again → its next occurrence in the sentence
            st[s] = int(round(f * len(_norm(sc.get("say", ""))))) + 1
        if f is None:
            warn.append(f"{where}: cue \"{s[1:]}\" không có trong câu đọc của cảnh → đặt ở 0 s")
            return 0.0
        return max(0.0, lead + f * sp - 0.08)   # lands a hair before the word
    try:
        return float(s)
    except ValueError:
        warn.append(f"{where}: không hiểu thời điểm {v!r}")
        return 0.0


def build_plan(sb: dict, base: Path, build: Path, voice: dict | None, assets: dict, size=None, fps=None) -> tuple[dict, list]:
    warn: list[str] = []
    W, H = size or sb.get("size") or [1280, 720]
    plan = {"width": W, "height": H, "fps": fps or sb.get("fps") or 30, "theme": sb.get("theme") or {},
            "assets": assets, "grain": (ENGINE / "tex" / "paper.jpg").as_uri(), "scenes": [], "chapters": []}
    t, chap_no, word = 0.0, 0, sb.get("chapter_word", "HỒI")
    ids = set()
    for i, src in enumerate(sb.get("scenes") or []):
        sc = json.loads(json.dumps(src))
        sc["id"] = str(sc.get("id") or f"s{i + 1:02d}")
        if sc["id"] in ids:
            warn.append(f"trùng id cảnh {sc['id']}")
            sc["id"] += f"_{i}"
        ids.add(sc["id"])
        say = (sc.get("say") or "").strip()
        clip = (voice or {}).get(sc["id"])
        sp = clip["dur"] if clip else (speech_len(say) if say else 0.0)
        need = (LEAD + sp + TAIL) if say else 0.0
        dur = max(float(sc.get("dur") or 0), need) + float(sc.get("pause") or 0)
        if dur <= 0:
            dur = 2.5
        sc.update(start=round(t, 3), dur=round(dur, 3), _speech=sp, _lead=LEAD)
        if i and sc.get("enter") is None:
            sc["enter"] = "cut"

        def fix(items, where):
            prev, st = 0.0, {}
            for k, it in enumerate(items or []):
                w = f"{sc['id']}[{k}] {it.get('type', 'label')} {str(it.get('text') or it.get('src') or '')[:24]}"
                at = resolve_time(it.get("cue") and "@" + it["cue"] or it.get("at"), sc, prev, w, warn, st)
                it["at"] = round(min(at, max(0.0, dur - 0.3)), 3)
                prev = it["at"]
                it.pop("cue", None)
                if it.get("out") is not None:
                    it["out"] = round(resolve_time(it["out"], sc, prev, w, warn), 3)
                if it.get("items"):
                    fix(it["items"], w)
                for key in ("src",):
                    if it.get("type") in ("cutout", "photo") and it.get(key) not in assets:
                        warn.append(f"{w}: chưa có ảnh \"{it.get(key)}\" trong assets")
        fix(sc.get("items"), sc["id"])
        if sc.get("chapter"):
            chap_no += 1
            plan["chapters"].append({"no": chap_no, "label": f"{word} {chap_no:02d}", "title": sc["chapter"], "start": sc["start"],
                                     "show": float(sc.get("chapter_show") or 6)})
        if not sc.get("items") and not (isinstance(sc.get("bg"), dict) and sc["bg"].get("photo")):
            warn.append(f"{sc['id']}: cảnh trống (không có items)")
        ats = sorted(set(item_times(sc.get("items"))))
        if ats and ats[0] > 0.25 and not (isinstance(sc.get("bg"), dict) and sc["bg"].get("photo")):
            warn.append(f"{sc['id']}: {ats[0]:.1f} s đầu cảnh chỉ có nền trống → cho một hình/đạo cụ \"at\": 0–0.12")
        for a0, a1 in zip(ats, ats[1:] + [dur]):
            if a1 - a0 > 2.6:
                warn.append(f"{sc['id']}: {a1 - a0:.1f} s liền không có gì mới trên hình (từ giây {a0:.1f}) → thêm nhãn/cue hoặc tách cảnh")
        plan["scenes"].append(sc)
        t += dur
    for c, nxt in zip(plan["chapters"], plan["chapters"][1:] + [{"start": t}]):
        c["show"] = min(c["show"], nxt["start"] - c["start"])
    plan["duration"] = round(t + float(sb.get("outro", 0.6)), 3)
    if not plan["scenes"]:
        warn.append("storyboard không có cảnh nào")
    return plan, warn


def item_times(items) -> list[float]:
    out = []
    for it in items or []:
        out.append(float(it.get("at", 0)))
        out += item_times(it.get("items"))
    return out


def item_line(items) -> str:
    rows = []

    def walk(its):
        for it in its or []:
            rows.append((it.get("at", 0), str(it.get("text") or it.get("number") or it.get("src") or it.get("char") or it.get("type", "label"))[:18]))
            walk(it.get("items"))
    walk(items)
    return " · ".join(f"{t:.1f} {n}" for t, n in sorted(rows))


# ------------------------------------------------------------------ assets
def prepare_assets(sb: dict, base: Path, build: Path) -> tuple[dict, list]:
    out, warn = {}, []
    for name, spec in (sb.get("assets") or {}).items():
        if isinstance(spec, str):
            spec = {"src": spec}
        src = (base / spec["src"]).resolve()
        if not src.exists():
            warn.append(f"assets.{name}: không thấy file {spec['src']}")
            continue
        mode = spec.get("cut")
        if not mode:
            out[name] = {"url": src.as_uri(), "outline": None}
            continue
        sig = hashlib.sha1(json.dumps([str(src), src.stat().st_mtime_ns, src.stat().st_size, spec], sort_keys=True).encode()).hexdigest()[:12]
        dst = build / "assets" / f"{name}_{sig}.png"
        if not dst.exists():
            sys.path.insert(0, str(HERE))
            import cutout
            log(f"  cắt ảnh {name} ({mode})…")
            try:
                how = cutout.make(src, dst, mode=mode, outline=spec.get("outline"), keep=spec.get("keep"), tol=spec.get("tol", 30), bg=spec.get("bg", "auto"))
                log(f"    → {how}")
            except Exception as e:  # noqa: BLE001 - a bad picture must not stop the whole build
                warn.append(f"assets.{name}: cắt ảnh lỗi ({e})")
                continue
        out[name] = {"url": dst.as_uri(), "outline": True}
    return out, warn


# ------------------------------------------------------------------ narration (OmniVoice through the VideoMMO app)
def find_app() -> Path | None:
    seen = [os.environ.get("VIDEOMMO_ROOT"), *HERE.parents, Path.cwd(), *Path.cwd().parents]
    for p in seen:
        if p and (Path(p) / "app" / "pipeline" / "voice.py").exists():
            return Path(p)
    return None


def trim_silence(a, thr=0.012, keep=0.04):
    import numpy as np
    idx = np.nonzero(np.abs(a) > thr)[0]
    if len(idx) == 0:
        return a
    k = int(keep * SR)
    return a[max(0, idx[0] - k): idx[-1] + k]


class VoiceMissing(RuntimeError):
    pass


# The default narrator. A storyboard gets another voice only by asking for one (voice.instruct / voice.ref_audio).
HOUSE_VOICE = ENGINE.parent / "voice" / "giong-mac-dinh.wav"
HOUSE_INSTRUCT = "male, young adult, moderate pitch"


def voice_model_ready(settings: dict) -> bool:
    """True when narration can start without downloading anything."""
    if settings.get("omnivoice_url"):
        return True
    mid = settings.get("omnivoice_model") or "k2-fsa/OmniVoice"
    if Path(mid).exists():
        return True
    try:
        from huggingface_hub import snapshot_download
        snapshot_download(mid, local_files_only=True)
        return True
    except Exception:  # noqa: BLE001
        return False


def make_voice(sb: dict, base: Path, build: Path, allow_download: bool = False) -> dict:
    """Synthesise every scene's `say` (cached). Returns {scene id: {file, dur}}."""
    import numpy as np
    import soundfile as sf

    v0 = sb.get("voice") or {}
    if v0.get("files"):
        return voice_from_files(sb, base, build, v0["files"])
    root = find_app()
    if not root:
        raise RuntimeError("Không tìm thấy app VideoMMO (app/pipeline/voice.py). Đặt biến VIDEOMMO_ROOT hoặc chạy với --no-voice.")
    sys.path.insert(0, str(root))
    from app import core
    from app.pipeline import voice as vc

    if not allow_download and not voice_model_ready(core.load_settings()):
        raise VoiceMissing("mô hình giọng đọc OmniVoice chưa có trên máy (phải tải khoảng 3,3 GB). "
                           "Hỏi người dùng trước; nếu đồng ý thì chạy lại với --allow-download. "
                           "Cách khác: --no-voice, hoặc đưa file ghi âm qua voice.files")
    v = dict(sb.get("voice") or {})
    lang = v.get("language", "vi")
    num_step, speed = int(v.get("num_step", 16)), float(v.get("speed", 1.12))
    vdir = build / "voice"
    vdir.mkdir(parents=True, exist_ok=True)
    lines = [(str(s.get("id") or f"s{i + 1:02d}"), (s.get("say") or "").strip()) for i, s in enumerate(sb.get("scenes") or [])]
    lines = [(i, t) for i, t in lines if t]
    if not lines:
        return {}
    engine = [None]

    def eng():
        if engine[0] is None:
            engine[0] = vc.get_engine(core.load_settings(), log)
        return engine[0]

    ref_audio, ref_text = v.get("ref_audio"), v.get("ref_text")
    instruct = (v.get("instruct") or "").strip()
    if ref_audio:
        ref_audio = str((base / ref_audio).resolve())
    elif instruct in ("", HOUSE_INSTRUCT) and HOUSE_VOICE.exists() and lang == "vi":
        # the house narrator: the sample clip of the 42-second example video, so every video sounds the same
        ref_audio, ref_text = str(HOUSE_VOICE), HOUSE_VOICE.with_suffix(".txt").read_text(encoding="utf-8").strip()
        log("Giọng đọc: giọng mặc định của skill (assets/voice/giong-mac-dinh.wav)")
    else:
        # a different voice was asked for: design it once, then clone it for every line so the narrator never changes
        instruct = instruct or HOUSE_INSTRUCT
        seed_text = vc.normalize(max((t for _, t in lines), key=lambda t: min(len(t), 110)), lang)[:160]
        sig = hashlib.sha1(f"{instruct}|{seed_text}|{num_step}".encode()).hexdigest()[:12]
        ref = vdir / f"ref_{sig}.wav"
        if not ref.exists():
            log(f"Tạo giọng mẫu ({instruct})…")
            vc.save_wav(ref, eng().tts(seed_text, instruct=instruct, language=lang, num_step=max(num_step, 24)))
        ref_audio, ref_text = str(ref), seed_text
    vsig = hashlib.sha1(f"{Path(ref_audio).read_bytes()[:200000]!r}|{ref_text}|{num_step}|{speed}|{lang}".encode()).hexdigest()[:10]
    out, t0 = {}, time.time()
    for n, (sid, text) in enumerate(lines, 1):
        norm = vc.normalize(text, lang)
        f = vdir / f"{hashlib.sha1((vsig + norm).encode()).hexdigest()[:16]}.wav"
        if not f.exists():
            log(f"  đọc {n}/{len(lines)} [{sid}] {text[:60]}")
            a = eng().tts(norm, ref_audio=ref_audio, ref_text=ref_text, language=lang, num_step=num_step, speed=speed)
            a = trim_silence(np.asarray(a, dtype=np.float32))
            sf.write(str(f), np.clip(a, -1, 1), SR, subtype="PCM_16")
        info = sf.info(str(f))
        out[sid] = {"file": str(f), "dur": round(info.frames / info.samplerate, 3)}
    jdump(build / "voice.json", out)
    log(f"Giọng đọc: {len(out)} câu, {sum(c['dur'] for c in out.values()):.1f} s ({time.time() - t0:.0f} s)")
    return out


def voice_from_files(sb: dict, base: Path, build: Path, folder: str) -> dict:
    """Narration recorded or generated elsewhere: one audio file per scene, named after the scene id."""
    import soundfile as sf
    src, vdir, out = (base / folder).resolve(), build / "voice", {}
    vdir.mkdir(parents=True, exist_ok=True)
    for i, sc in enumerate(sb.get("scenes") or []):
        sid = str(sc.get("id") or f"s{i + 1:02d}")
        hit = next((p for ext in ("wav", "mp3", "m4a", "ogg", "flac") if (p := src / f"{sid}.{ext}").exists()), None)
        if not hit:
            if (sc.get("say") or "").strip():
                log(f"  thiếu file giọng cho cảnh {sid} trong {src} → cảnh này không có lời")
            continue
        dst = vdir / f"file_{sid}_{hit.stat().st_mtime_ns}.wav"
        if not dst.exists():
            subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(hit), "-ac", "1", "-ar", str(SR),
                            "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse",
                            str(dst)], check=True)
        info = sf.info(str(dst))
        out[sid] = {"file": str(dst), "dur": round(info.frames / info.samplerate, 3)}
    jdump(build / "voice.json", out)
    log(f"Giọng đọc từ file: {len(out)} cảnh, {sum(c['dur'] for c in out.values()):.1f} s")
    return out


def mix_tracks(plan: dict, voice: dict | None, sb: dict, build: Path) -> tuple[Path | None, Path | None]:
    """narration.wav (sentences placed on the timeline) and sfx.wav (whooshes, thuds, tears)."""
    import numpy as np
    import soundfile as sf
    n = int(plan["duration"] * SR) + SR
    narr = None
    if voice:
        buf = np.zeros(n, dtype=np.float32)
        for sc in plan["scenes"]:
            c = voice.get(sc["id"])
            if not c:
                continue
            a, _ = sf.read(c["file"], dtype="float32")
            i = int((sc["start"] + LEAD) * SR)
            buf[i:i + len(a)] += a[: max(0, n - i)]
        peak = float(np.abs(buf).max()) or 1.0
        narr = build / "narration.wav"
        sf.write(str(narr), np.clip(buf * (0.89 / peak), -1, 1), SR, subtype="PCM_16")
    sfx = None
    if sb.get("sfx", True):
        sys.path.insert(0, str(HERE))
        import sfx as fx
        buf = np.zeros(n, dtype=np.float32)
        for t, kind, gain in sfx_events(plan):
            a = fx.sound(kind, SR)
            i = int(max(0.0, t) * SR)
            if i < n:
                buf[i:i + len(a)] += a[: n - i] * gain
        sfx = build / "sfx.wav"
        sf.write(str(sfx), np.clip(buf * float(sb.get("sfx_volume", 0.5)), -1, 1), SR, subtype="PCM_16")
    return narr, sfx


def sfx_events(plan: dict):
    ev = []
    for sc in plan["scenes"]:
        tr = sc.get("enter")
        if tr == "zip":
            ev.append((sc["start"], "rip", 0.9))
        elif tr in ("swipe", "push"):
            ev.append((sc["start"] + 0.04, "whoosh_big", 0.9))

        def walk(items):
            for it in items or []:
                typ, anim = it.get("type", "label"), it.get("in")
                t = sc["start"] + it.get("at", 0)
                if it.get("sfx") is False:
                    pass
                elif anim == "type":
                    for k in range(0, len(str(it.get("text") or "")), 2):
                        ev.append((t + k * 0.045, "tick", 0.5))
                elif typ == "label" and anim in (None, "slam"):
                    ev.append((t + 0.1, "thud", 0.55 if it.get("size") in ("xl", "xxl", "l") else 0.3))
                elif anim in ("pop",) or typ in ("tiles", "emoji", "text", "clock"):
                    ev.append((t, "pop", 0.45))
                elif anim != "none" and anim != "fade":
                    ev.append((t, "whoosh", 0.5))
                walk(it.get("items"))
        walk(sc.get("items"))
    return ev


# ------------------------------------------------------------------ browser
def launch(p):
    last = None
    for ch in ("chrome", "msedge", None):
        try:
            kw = {"headless": True, "args": ["--allow-file-access-from-files", "--hide-scrollbars", "--mute-audio", "--font-render-hinting=none",
                                             "--disable-background-timer-throttling", "--disable-renderer-backgrounding"]}
            if ch:
                kw["channel"] = ch
            return p.chromium.launch(**kw)
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"Không mở được Chrome/Edge headless: {last}")


def open_stage(p, plan, scale=1.0):
    browser = launch(p)
    page = browser.new_page(viewport={"width": plan["width"], "height": plan["height"]}, device_scale_factor=scale)
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto((ENGINE / "stage.html").as_uri())
    info = page.evaluate("p => Stage.load(p)", plan)
    return browser, page, info, errs


def do_stills(plan: dict, build: Path, times: list[float] | None = None) -> list[str]:
    from PIL import Image, ImageDraw, ImageFont
    from playwright.sync_api import sync_playwright
    warn = []
    out = build / ("stills_times" if times else "stills")   # spot checks never wipe the per-scene sheets
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.jpg"):
        f.unlink()
    shots = []
    with sync_playwright() as p:
        browser, page, info, errs = open_stage(p, plan)
        log(f"Font chữ: {info['font']}")
        if info["font"] in ("Arial", "Bahnschrift"):
            warn.append(f"font đậm có dấu tiếng Việt không có sẵn → đang dùng {info['font']} (cài font Anton hoặc UTM Impact để giống mẫu)")
        for m in info["missing"]:
            warn.append(f"thiếu ảnh: {m}")
        pts = [(f"t={t:.1f}s", t) for t in times] if times else [(f"{sc['id']} {sc['start']:.1f}–{sc['start'] + sc['dur']:.1f}s", sc["start"] + sc["dur"] - 0.06) for sc in plan["scenes"]]
        for k, (name, t) in enumerate(pts):
            page.evaluate("t => Stage.seek(t)", t)
            f = out / f"{k + 1:03d}.jpg"
            page.screenshot(path=str(f), type="jpeg", quality=88)
            shots.append((name, f))
        lay = page.evaluate("() => Stage.layout()")
        browser.close()
    warn += [f"JS: {e}" for e in errs[:3]] + layout_warnings(lay)
    # contact sheets, 3 x 3
    cols, tw = 3, 640
    th = round(tw * plan["height"] / plan["width"])
    try:
        font = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    per = cols * (3 if plan["width"] >= plan["height"] else 2)
    for s in range(0, len(shots), per):
        part = shots[s:s + per]
        rows = math.ceil(len(part) / cols)
        sheet = Image.new("RGB", (cols * tw, rows * (th + 30)), "#111")
        d = ImageDraw.Draw(sheet)
        for k, (name, f) in enumerate(part):
            x, y = (k % cols) * tw, (k // cols) * (th + 30)
            sheet.paste(Image.open(f).resize((tw, th)), (x, y + 30))
            d.text((x + 8, y + 3), name, fill="#ffd84a", font=font)
        dst = out / f"sheet_{s // per + 1:02d}.jpg"
        sheet.save(dst, quality=86)
        log(f"Ảnh kiểm tra: {dst}")
    return warn


def layout_warnings(lay: list[dict]) -> list[str]:
    warn = []
    texty = ("label", "text", "tiles")
    by: dict[str, list] = {}
    for b in lay:
        by.setdefault(b["scene"], []).append(b)
        if b["type"] in texty and not b["inside"] and (b["x0"] < -1.5 or b["y0"] < -1.5 or b["x1"] > 101.5 or b["y1"] > 101.5):
            warn.append(f"{b['scene']}: chữ \"{b['text']}\" tràn khung ({b['x0']:.0f}..{b['x1']:.0f}% ngang, {b['y0']:.0f}..{b['y1']:.0f}% dọc)")
    for sid, bs in by.items():
        ls = [b for b in bs if b["type"] in texty]
        for i, a in enumerate(ls):
            for b in ls[i + 1:]:
                if a["inside"] != b["inside"]:
                    continue
                ix, iy = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"]), min(a["y1"], b["y1"]) - max(a["y0"], b["y0"])
                if ix > 0 and iy > 0:
                    small = min((a["x1"] - a["x0"]) * (a["y1"] - a["y0"]), (b["x1"] - b["x0"]) * (b["y1"] - b["y0"]))
                    if small > 0 and ix * iy / small > 0.3:
                        warn.append(f"{sid}: chữ \"{a['text']}\" và \"{b['text']}\" đè lên nhau {ix * iy / small * 100:.0f}%")
    return warn


def do_render(plan: dict, build: Path, out: Path, narr: Path | None, sfx: Path | None, music: Path | None, a: argparse.Namespace):
    from playwright.sync_api import sync_playwright
    fps, W, H = plan["fps"], plan["width"], plan["height"]
    scale = float(a.scale or 1)
    t0, t1 = float(a.t_from or 0), min(float(a.t_to or plan["duration"]), plan["duration"])
    N = int(math.ceil((t1 - t0) * fps))
    workers = int(a.workers or max(2, min(6, (os.cpu_count() or 4) // 3)))
    workers = max(1, min(workers, math.ceil(N / (fps * 3))))
    chunk = math.ceil(N / workers)
    tmp = build / "render_tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    log(f"Dựng {N} khung {round(W * scale)}x{round(H * scale)}@{fps} bằng {workers} trình duyệt…")
    done, lock, errors, stop, start = [0], threading.Lock(), [], threading.Event(), time.time()

    def work(k: int):
        f0, f1 = k * chunk, min(N, (k + 1) * chunk)
        if f0 >= f1:
            return
        seg = tmp / f"seg_{k:02d}.mp4"
        cmd = [FFMPEG, "-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps), "-i", "-",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(fps), str(seg)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            with sync_playwright() as p:
                browser, page, _info, errs = open_stage(p, plan, scale)
                cdp = page.context.new_cdp_session(page)
                for f in range(f0, f1):
                    if stop.is_set():
                        return
                    page.evaluate("t => Stage.seek(t)", t0 + f / fps)
                    shot = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 93, "optimizeForSpeed": True,
                                                               "clip": {"x": 0, "y": 0, "width": W, "height": H, "scale": scale}})
                    proc.stdin.write(base64.b64decode(shot["data"]))
                    with lock:
                        done[0] += 1
                browser.close()
                errors.extend(f"JS: {e}" for e in errs[:2])
            proc.stdin.close()
            if proc.wait() != 0:
                raise RuntimeError("ffmpeg: " + proc.stderr.read().decode(errors="replace")[-600:])
        except BaseException as e:  # noqa: BLE001
            stop.set()
            proc.kill()
            errors.append(f"{type(e).__name__}: {e}")

    threads = [threading.Thread(target=work, args=(k,), daemon=True) for k in range(workers)]
    for t in threads:
        t.start()
    last = 0
    while any(t.is_alive() for t in threads):
        time.sleep(1)
        if time.time() - last > 10:
            last = time.time()
            log(f"  khung {done[0]}/{N}")
    real = [e for e in errors if not e.startswith("JS:")]
    if real:
        raise RuntimeError(real[0])
    for e in errors:
        log("Cảnh báo:", e)
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in sorted(tmp.glob("seg_*.mp4"))), encoding="utf-8")
    total = t1 - t0
    cmd = [FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst)]
    fmt, n, fc, voice_in = "aformat=sample_rates=48000:channel_layouts=stereo", 1, [], []
    for f in (narr, sfx):
        if f:
            cmd += ["-ss", f"{t0:.3f}", "-i", str(f)]
            fc.append(f"[{n}:a]{fmt}[v{n}]")
            voice_in.append(f"[v{n}]")
            n += 1
    if music:
        cmd += ["-stream_loop", "-1", "-i", str(music)]
    if voice_in:
        fc.append(f"{''.join(voice_in)}amix=inputs={len(voice_in)}:duration=longest:normalize=0[vo]")
    fade = f"afade=t=out:st={max(total - 1.5, 0):.2f}:d=1.5"
    if music and voice_in:
        mv = float(a.music_volume)
        fc.append(f"[vo]asplit=2[vo1][vo2];[{n}:a]{fmt},volume={mv}[bg];[bg][vo1]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=600[dk];"
                  f"[dk][vo2]amix=inputs=2:duration=longest:normalize=0,{fade}[a]")
    elif music:
        fc.append(f"[{n}:a]{fmt},volume={float(a.music_volume) * 2},{fade}[a]")
    elif voice_in:
        fc.append("[vo]apad[a]")
    if fc:
        cmd += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-an"]
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd += ["-c:v", "copy", "-movflags", "+faststart", "-t", f"{total:.3f}", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffmpeg ghép lỗi: " + r.stderr[-1000:])
    shutil.rmtree(tmp, ignore_errors=True)
    probe = subprocess.run([shutil.which("ffprobe") or "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0:s=x", str(out)], capture_output=True, text=True).stdout.strip()
    log(f"Xong: {out}  ({probe}, {total:.1f} s, dựng mất {time.time() - start:.0f} s)")


def write_preview(plan: dict, build: Path, audio: Path | None) -> Path:
    html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Xem thử</title>
<link rel="stylesheet" href="{(ENGINE / 'stage.css').as_uri()}">
<style>body{{background:#111;color:#eee;font:14px Arial}}#wrap{{transform-origin:0 0}}#bar{{position:fixed;left:0;right:0;bottom:0;padding:8px 12px;background:#000c;display:flex;gap:10px;align-items:center}}#bar input{{flex:1}}</style></head>
<body><div id="wrap"><div id="stage"></div></div>
<div id="bar"><button id="pl">▶</button><input id="sl" type="range" min="0" max="{plan['duration']}" step="0.01" value="0"><span id="tm">0.0</span></div>
{f'<audio id="au" src="{audio.as_uri()}"></audio>' if audio else ''}
<script src="{(ENGINE / 'stage.js').as_uri()}"></script>
<script>const PLAN={json.dumps(plan, ensure_ascii=False)};
Stage.load(PLAN).then(()=>{{const sl=document.getElementById('sl'),tm=document.getElementById('tm'),au=document.getElementById('au'),w=document.getElementById('wrap');
const fit=()=>{{w.style.transform='scale('+Math.min(innerWidth/PLAN.width,(innerHeight-50)/PLAN.height)+')'}};fit();onresize=fit;
let on=false,t0=0,base=0;const show=t=>{{Stage.seek(t);sl.value=t;tm.textContent=t.toFixed(1)+' / '+PLAN.duration.toFixed(1)+' s'}};
sl.oninput=()=>{{on=false;if(au)au.pause();show(+sl.value)}};
document.getElementById('pl').onclick=()=>{{on=!on;base=+sl.value;t0=performance.now();if(au){{au.currentTime=base;on?au.play():au.pause()}}
const step=()=>{{if(!on)return;const t=base+(performance.now()-t0)/1000;if(t>=PLAN.duration){{on=false;return}}show(t);requestAnimationFrame(step)}};step()}};show(0)}});</script></body></html>"""
    f = build / "preview.html"
    f.write_text(html, encoding="utf-8")
    return f


# ------------------------------------------------------------------ cli
def main():
    ap = argparse.ArgumentParser(description="Video cắt dán giấy: storyboard.json → MP4")
    ap.add_argument("cmd", choices=["check", "stills", "voice", "render", "preview"])
    ap.add_argument("storyboard")
    ap.add_argument("--out")
    ap.add_argument("--no-voice", action="store_true", help="không lồng tiếng, cảnh dài theo ước lượng tốc độ đọc")
    ap.add_argument("--allow-download", action="store_true", help="cho phép tải mô hình giọng đọc OmniVoice (~3,3 GB) nếu máy chưa có")
    ap.add_argument("--preview", action="store_true", help="bản xem nhanh: 15 khung/giây")
    ap.add_argument("--scale", help="1.5 → 1920x1080 từ khung 1280x720")
    ap.add_argument("--fps", type=int)
    ap.add_argument("--from", dest="t_from")
    ap.add_argument("--to", dest="t_to")
    ap.add_argument("--workers")
    ap.add_argument("--music")
    ap.add_argument("--music-volume", default="0.16")
    ap.add_argument("--times", help="stills: chụp tại các giây này, cách nhau dấu phẩy")
    a = ap.parse_args()

    path = Path(a.storyboard).resolve()
    sb, base = jload(path), path.parent
    build = base / ".build"
    build.mkdir(exist_ok=True)
    assets, warn = prepare_assets(sb, base, build)

    voice = None
    want_voice = not a.no_voice and sb.get("voice") is not False and any((s.get("say") or "").strip() for s in sb.get("scenes") or [])
    if a.cmd in ("voice", "render") and want_voice:
        try:
            voice = make_voice(sb, base, build, a.allow_download)
        except Exception as e:  # noqa: BLE001
            if a.cmd == "voice" and not isinstance(e, VoiceMissing):
                raise
            warn.append(f"KHÔNG CÓ LỜI ĐỌC: {e}")
            if a.cmd == "voice":
                voice = None
    elif want_voice and (build / "voice.json").exists():
        cached = jload(build / "voice.json")
        if all(Path(c["file"]).exists() for c in cached.values()):
            voice = cached   # reuse the last narration so check/stills show real timing

    fps = a.fps or (15 if a.preview else None)
    plan, w2 = build_plan(sb, base, build, voice, assets, fps=fps)
    warn += w2
    jdump(build / "plan.json", plan)

    if a.cmd in ("check", "stills", "voice"):
        log(f"\n{'cảnh':<14}{'bắt đầu':>8}{'dài':>7}  chuyển   lời đọc")
        for sc in plan["scenes"]:
            log(f"{sc['id']:<14}{sc['start']:>8.2f}{sc['dur']:>7.2f}  {str(sc.get('enter') or '-'):<8} {(sc.get('say') or '')[:58]}")
            if a.cmd == "check":
                log(f"{'':<14}  ↳ {item_line(sc.get('items'))}")
        say = " ".join(s.get("say") or "" for s in plan["scenes"])
        log(f"\nTổng: {plan['duration']:.1f} s · {len(plan['scenes'])} cảnh · {syllables(say)} âm tiết lời đọc · {'thời lượng theo giọng thật' if voice else 'thời lượng ƯỚC LƯỢNG (chưa lồng tiếng)'}")
    if a.cmd == "stills":
        times = [float(x) for x in a.times.split(",")] if a.times else None
        warn += do_stills(plan, build, times)
    if a.cmd == "preview":
        mixed = build / "narration.wav"
        log(f"Mở file này bằng Chrome: {write_preview(plan, build, mixed if mixed.exists() else None)}")
    if a.cmd == "render":
        narr, sfx = mix_tracks(plan, voice, sb, build)
        music = a.music or sb.get("music")
        music = (base / music).resolve() if music else None
        if music and not music.exists():
            warn.append(f"không thấy file nhạc {music}")
            music = None
        out = Path(a.out).resolve() if a.out else base / ("preview.mp4" if a.preview else "video.mp4")
        do_render(plan, build, out, narr, sfx, music, a)
    if warn:
        log("\nCẦN XEM LẠI:")
        for w in dict.fromkeys(warn):
            log("  - " + w)
    elif a.cmd in ("check", "stills"):
        log("\nKhông có cảnh báo.")


if __name__ == "__main__":
    main()
