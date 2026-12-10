"""Editor API for the Studio UI (app/studio).

Timeline edits on the picture track (split / merge / trim / delete, per-shot motion,
reusing another shot's picture) with undo/redo, render settings that persist without
rendering, per-segment voice status and waveform peaks.

Kept in its own module on purpose; call ``attach(app)`` BEFORE the static mounts.
"""
from __future__ import annotations

import copy
import hashlib
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
from fastapi import APIRouter, Body, HTTPException
from fastapi.staticfiles import StaticFiles

from . import core
from .core import FFMPEG, Job, run
from .pipeline import shots as sh
from .pipeline import voice as vc

router = APIRouter(prefix="/api/jobs/{jid}/editor", tags=["editor"])
STUDIO = Path(__file__).parent / "studio"

MIN_SHOT = 0.3  # seconds, on the original timeline
MOTIONS = ("in", "right", "out", "left", "still")
RENDER_KEYS = ("resolution", "fps", "kenburns", "xfade", "subtitles", "sub_size", "watermark",
               "bgm_volume", "ducking", "encoder", "engine", "dialog_style")
STYLED_KEYS = ("styled", "styled_thumb", "custom", "prompt", "html")
BLOCKING_TASKS = ("analyze", "shots", "restyle", "translate", "text")

# jid -> {"undo": [shots], "redo": [shots], "stamp": float}
_HIST: dict[str, dict] = {}
_PEAKS: dict[tuple, dict] = {}


class _StudioFiles(StaticFiles):
    """Always revalidate, so UI updates show up without a hard refresh."""

    def file_response(self, *args, **kwargs):
        resp = super().file_response(*args, **kwargs)
        resp.headers["Cache-Control"] = "no-cache"
        return resp


_hooks: dict = {}


def attach(app, mount_path: str = "/studio", assign_text=None) -> None:
    """Register the editor API and serve the Studio UI (app/studio) at `mount_path`.

    `assign_text` is server.assign_text, passed in so this module never has to import the server
    (which runs as __main__ under `python -m app.server` and would otherwise be loaded twice)."""
    if assign_text is not None:
        _hooks["assign_text"] = assign_text
    app.include_router(router)
    if STUDIO.is_dir():
        add_slash_redirect(app, mount_path)
        app.mount(mount_path, _StudioFiles(directory=str(STUDIO), html=True), name="studio")


def add_slash_redirect(app, path: str) -> None:
    """/studio → /studio/ (a mount only matches the path with the trailing slash)."""
    from starlette.responses import RedirectResponse

    app.add_api_route(path, lambda: RedirectResponse(path + "/"), include_in_schema=False)


def mount_root(app) -> bool:
    """Serve the Studio UI as the site's default page. Call last: a "/" mount catches every path."""
    if not STUDIO.is_dir():
        return False
    app.mount("/", _StudioFiles(directory=str(STUDIO), html=True), name="studio-root")
    return True


# ---------------------------------------------------------------- helpers
def _job(jid: str) -> Job:
    try:
        j = Job(jid)
    except ValueError:
        raise HTTPException(400, "id không hợp lệ")
    if not j.exists():
        raise HTTPException(404, "Không tìm thấy dự án")
    return j


def _assign_text(proj: dict) -> None:
    fn = _hooks.get("assign_text")
    if fn is None:
        from . import server  # fallback when attached without the hook
        fn = server.assign_text
    fn(proj)


def _guard_idle(jid: str) -> None:
    t = core.TASKS.get(jid)
    if t and t.state == "running" and t.name in BLOCKING_TASKS:
        raise HTTPException(409, "Đang phân tích/vẽ lại cảnh, hãy đợi xong rồi chỉnh timeline.")


def _stamp(job: Job) -> float:
    """Changes whenever the shots are re-detected (frames are rewritten) → history is void."""
    f = job.p("frames", "shot_0000.jpg")
    return f.stat().st_mtime if f.exists() else 0.0


def _hist(job: Job) -> dict:
    h = _HIST.setdefault(job.id, {"undo": [], "redo": [], "stamp": None})
    st = _stamp(job)
    if h["stamp"] != st:
        h.update(undo=[], redo=[], stamp=st)
    return h


def _find(shots: list[dict], sid) -> dict:
    for s in shots:
        if s["id"] == sid:
            return s
    raise HTTPException(404, f"Không có cảnh #{sid}")


def _state(job: Job) -> dict:
    h = _hist(job)
    return {"undo": len(h["undo"]), "redo": len(h["redo"])}


def _v() -> int:
    return int(time.time() * 1000) % 10**9


# ---------------------------------------------------------------- shot operations
def _new_shot_pictures(job: Job, proj: dict, a: dict, b: dict) -> None:
    """Give the right half of a split its own keyframe (so both halves stay independent)."""
    name = f"shot_{b['id']:04d}.jpg"
    for d in ("frames", "clean", "thumbs"):
        job.p(d).mkdir(exist_ok=True)
    video = (proj.get("source") or {}).get("video")
    mode = (proj.get("analysis") or {}).get("clean_mode", "inpaint")
    ok = False
    if video and job.p(video).exists():
        try:
            tk = sh._key_time(b)
            run([FFMPEG, "-y", "-v", "error", "-ss", f"{tk:.3f}", "-i", str(job.p(video)),
                 "-frames:v", "1", "-q:v", "2", str(job.p("frames", name))])
            sh.clean_frame(job.p("frames", name), job.p("clean", name), mode)
            sh.thumb(job.p("clean", name), job.p("thumbs", name))
            b["t_key"] = tk
            ok = job.p("thumbs", name).exists()
        except Exception:  # noqa: BLE001 - fall back to the left half's picture
            ok = False
    if not ok:
        for d, key in (("frames", "frame"), ("clean", "clean"), ("thumbs", "thumb")):
            src = job.p(a.get(key) or "missing")
            if src.exists():
                shutil.copy(src, job.p(d, name))
    b.update(frame=f"frames/{name}", clean=f"clean/{name}", thumb=f"thumbs/{name}")

    same = True
    try:
        hb = sh.dhash(job.p("clean", name))
        b["hash"] = format(hb, "064x")
        same = bool(a.get("hash")) and bin(int(a["hash"], 16) ^ hb).count("1") <= 22
    except Exception:  # noqa: BLE001
        pass
    if same:
        b["group"] = a.get("group")
        if a.get("styled") and job.p(a["styled"]).exists():  # keep the new look on both halves
            job.p("styled").mkdir(exist_ok=True)
            shutil.copy(job.p(a["styled"]), job.p("styled", name))
            sh.thumb(job.p("styled", name), job.p("thumbs", "st_" + name))
            b.update(styled=f"styled/{name}", styled_thumb=f"thumbs/st_{name}", v=_v())
            for k in ("custom", "prompt"):
                if a.get(k):
                    b[k] = a[k]
    else:
        b["group"] = max((s.get("group") or 0) for s in proj["shots"]) + 1


def _op_split(job: Job, p: dict, body: dict) -> dict:
    shots = p["shots"]
    a = _find(shots, body.get("id"))
    t = round(float(body.get("t", -1)), 3)
    if not (a["start"] + MIN_SHOT <= t <= a["end"] - MIN_SHOT):
        raise HTTPException(400, "Điểm tách quá sát mép cảnh")
    nid = max(max(s["id"] for s in shots) + 1, int(p.get("next_shot_id") or 0))
    p["next_shot_id"] = nid + 1
    b = {"id": nid, "start": t, "end": a["end"]}
    if a.get("motion"):
        b["motion"] = a["motion"]
    a["end"] = t
    _new_shot_pictures(job, p, a, b)
    shots.insert(shots.index(a) + 1, b)
    return {"new_id": nid}


def _op_merge(job: Job, p: dict, body: dict) -> dict:
    shots = p["shots"]
    a = _find(shots, body.get("id"))
    i = shots.index(a)
    if i + 1 >= len(shots):
        raise HTTPException(400, "Không có cảnh phía sau để gộp")
    a["end"] = shots[i + 1]["end"]
    del shots[i + 1]
    return {}


def _op_delete(job: Job, p: dict, body: dict) -> dict:
    shots = p["shots"]
    s = _find(shots, body.get("id"))
    if len(shots) < 2:
        raise HTTPException(400, "Phải còn ít nhất một cảnh")
    i = shots.index(s)
    if i > 0:
        shots[i - 1]["end"] = s["end"]
        keep = shots[i - 1]["id"]
    else:
        shots[1]["start"] = s["start"]
        keep = shots[1]["id"]
    del shots[i]
    return {"select": keep}


def _op_move(job: Job, p: dict, body: dict) -> dict:
    """Move the cut at the start of shot `id` (shared with the previous shot's end)."""
    shots = p["shots"]
    s = _find(shots, body.get("id"))
    i = shots.index(s)
    if i == 0:
        raise HTTPException(400, "Cảnh đầu tiên luôn bắt đầu từ 0")
    prev = shots[i - 1]
    lo, hi = prev["start"] + MIN_SHOT, s["end"] - MIN_SHOT
    if lo > hi:
        raise HTTPException(400, "Hai cảnh quá ngắn để dời điểm cắt")
    t = round(min(max(float(body.get("start", s["start"])), lo), hi), 3)
    prev["end"] = s["start"] = t
    return {}


def _op_set(job: Job, p: dict, body: dict) -> dict:
    s = _find(p["shots"], body.get("id"))
    m = body.get("motion")
    if m in MOTIONS:
        s["motion"] = m
    else:
        s.pop("motion", None)
    return {}


OPS = {"split": _op_split, "merge": _op_merge, "delete": _op_delete, "move": _op_move, "set": _op_set}


@router.get("/state")
def editor_state(jid: str):
    return _state(_job(jid))


@router.post("/shots")
def shot_op(jid: str, body: dict = Body(...)):
    """body: {"op": "split"|"merge"|"delete"|"move"|"set", "id": <shot id>, ...}"""
    job = _job(jid)
    fn = OPS.get(body.get("op"))
    if not fn:
        raise HTTPException(400, "op?")
    _guard_idle(jid)
    with job.lock:
        p = job.load()
        if not p.get("shots"):
            raise HTTPException(400, "Dự án chưa có cảnh")
        before = copy.deepcopy(p["shots"])
        out = fn(job, p, body)
        p["shots"].sort(key=lambda s: s["start"])
        _assign_text(p)
        job.save(p)
        h = _hist(job)
        h["undo"].append(before)
        del h["undo"][:-80]
        h["redo"].clear()
    return {"ok": True, **out, **_state(job)}


def _restore(job: Job, p: dict, snap: list[dict]) -> None:
    """Bring back the cut structure of a snapshot but keep the pictures shots have *now*
    (restyles / uploads done since the snapshot must survive an undo)."""
    cur = {s["id"]: s for s in p["shots"]}
    out = []
    for old in snap:
        s = cur.get(old["id"])
        if s is None:
            s = dict(old)
            if s.get("styled") and not job.p(s["styled"]).exists():
                for k in STYLED_KEYS:
                    s.pop(k, None)
        else:
            s = dict(s)
        s["start"], s["end"] = old["start"], old["end"]
        if old.get("motion"):
            s["motion"] = old["motion"]
        else:
            s.pop("motion", None)
        out.append(s)
    p["shots"] = out


def _step(jid: str, src: str, dst: str):
    job = _job(jid)
    _guard_idle(jid)
    with job.lock:
        h = _hist(job)
        if not h[src]:
            raise HTTPException(400, "Không còn bước nào")
        p = job.load()
        h[dst].append(copy.deepcopy(p["shots"]))
        _restore(job, p, h[src].pop())
        _assign_text(p)
        job.save(p)
    return {"ok": True, **_state(job)}


@router.post("/undo")
def undo(jid: str):
    return _step(jid, "undo", "redo")


@router.post("/redo")
def redo(jid: str):
    return _step(jid, "redo", "undo")


@router.post("/shots/{sid}/use-image")
def use_image(jid: str, sid: int, body: dict = Body(...)):
    """Reuse another shot's current picture for this shot. body: {"from": <shot id>}"""
    job = _job(jid)
    _guard_idle(jid)
    with job.lock:
        p = job.load()
        dst = _find(p["shots"], sid)
        src = _find(p["shots"], body.get("from"))
        pic = job.p(src.get("styled") or src.get("clean") or "missing")
        if not pic.exists():
            raise HTTPException(400, "Cảnh nguồn chưa có hình")
        name = f"shot_{sid:04d}.jpg"
        job.p("styled").mkdir(exist_ok=True)
        job.p("thumbs").mkdir(exist_ok=True)
        if pic.resolve() != job.p("styled", name).resolve():
            shutil.copy(pic, job.p("styled", name))
        sh.thumb(job.p("styled", name), job.p("thumbs", "st_" + name))
        dst.update(styled=f"styled/{name}", styled_thumb=f"thumbs/st_{name}", custom=True, v=_v())
        job.save(p)
    return {"ok": True}


# ---------------------------------------------------------------- render settings
@router.post("/render-config")
def render_config(jid: str, body: dict = Body(...)):
    job = _job(jid)
    patch = {k: body[k] for k in RENDER_KEYS if k in body}
    if "engine" in patch and patch["engine"] not in ("image", "html"):
        raise HTTPException(400, "engine?")
    if "dialog_style" in patch and patch["dialog_style"] not in ("bubble", "box", "sub"):
        raise HTTPException(400, "dialog_style?")
    return job.mutate(lambda p: (p.setdefault("render", {}).update(patch), p["render"])[1])


# ---------------------------------------------------------------- voice status
@router.get("/voice-status")
def voice_status(jid: str):
    """Per segment: ok | stale (text or voice changed since it was read) | missing | skip."""
    job = _job(jid)
    p = job.load()
    v = p.get("voice") or {}
    sig = vc.voice_signature(v, job.dir)
    timing = v.get("timing", "natural")
    status: dict[int, str] = {}
    for s in p.get("segments") or []:
        text = (s.get("text") or "").strip()
        tts = s.get("tts") or {}
        if not text:
            status[s["id"]] = "skip"
        elif s.get("mute"):
            status[s["id"]] = "mute"  # text only: speech bubble / caption, not read aloud
        elif not tts.get("file") or not job.p(tts["file"]).exists():
            status[s["id"]] = "missing"
        else:
            target = round(s["end"] - s["start"], 2) if timing == "match" else None
            h = hashlib.sha1(f"{sig}|{vc.normalize(text, v.get('language') or 'vi')}|{target}".encode()).hexdigest()[:16]
            status[s["id"]] = "ok" if tts.get("hash") == h else "stale"
    counts = {k: sum(1 for x in status.values() if x == k) for k in ("ok", "stale", "missing", "skip", "mute")}
    return {"status": status, "counts": counts}


# ---------------------------------------------------------------- waveform peaks
@router.get("/peaks")
def peaks(jid: str, src: str = "narration", n: int = 2000):
    job = _job(jid)
    p = job.load()
    rel = {"narration": "voice/narration.wav",
           "original": (p.get("source") or {}).get("audio"),
           "bgm": (p.get("render") or {}).get("bgm")}.get(src)
    if not rel or not job.p(rel).exists():
        raise HTTPException(404, "Chưa có âm thanh")
    path = job.p(rel)
    n = max(50, min(int(n), 12000))
    key = (str(path), path.stat().st_mtime_ns, n)
    if key in _PEAKS:
        return _PEAKS[key]
    proc = subprocess.run([FFMPEG, "-v", "error", "-i", str(path), "-ac", "1", "-ar", "4000", "-f", "s16le", "-"],
                          capture_output=True)
    a = np.abs(np.frombuffer(proc.stdout[: len(proc.stdout) // 2 * 2], np.int16).astype(np.int32))
    if len(a) == 0:
        return {"peaks": [], "duration": 0}
    edges = np.linspace(0, len(a), n, endpoint=False).astype(np.int64)
    pk = np.maximum.reduceat(a, edges)
    out = {"peaks": np.round(pk / max(int(pk.max()), 1) * 100).astype(int).tolist(),
           "duration": round(len(a) / 4000, 3)}
    if len(_PEAKS) > 24:
        _PEAKS.clear()
    _PEAKS[key] = out
    return out
