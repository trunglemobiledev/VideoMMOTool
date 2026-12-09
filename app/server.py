"""VideoMMO Studio – FastAPI server. Run: python -m app.server  (or run.ps1)"""
from __future__ import annotations

import hashlib
import uuid
import re
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import cv2
import numpy as np
from fastapi import Body, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from . import core
from .core import Job, TaskCtx, jdump, load_settings, start_task
from .pipeline import analysis as ai
from .pipeline import restyle as rs
from .pipeline import shots as sh
from .pipeline import transcript as tr
from .pipeline import voice as vc

for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

STATIC = Path(__file__).parent / "static"
app = FastAPI(title="VideoMMO Studio")

YT_RE = re.compile(r"(?:youtu\.be/|v=|/shorts/|/embed/|/live/)([A-Za-z0-9_-]{11})")


def _job(jid: str) -> Job:
    try:
        j = Job(jid)
    except ValueError:
        raise HTTPException(400, "id không hợp lệ")
    if not j.exists():
        raise HTTPException(404, "Không tìm thấy dự án")
    return j


def _start(jid: str, name: str, fn):
    try:
        return start_task(jid, name, fn).as_dict()
    except RuntimeError as e:
        raise HTTPException(409, str(e))


# ================================================================ pipeline steps
def assign_text(proj: dict) -> None:
    """Attach the narration that overlaps each shot (for prompts and the UI)."""
    segs = proj.get("segments") or []
    for s in proj.get("shots", []):
        parts = [g["text"] for g in segs if g["end"] > s["start"] + 0.15 and g["start"] < s["end"] - 0.15]
        s["text"] = " ".join(parts)


def do_analyze(job: Job, ctx: TaskCtx, opts: dict, redownload: bool = True) -> None:
    proj = job.load()
    if redownload or not proj.get("source", {}).get("video"):
        from .pipeline.ingest import fetch
        res = fetch(job, proj["url"], opts.get("sub_lang", "vi"), int(opts.get("max_height", 720)), ctx,
                    on_meta=lambda m: job.mutate(lambda p: p.update(meta=m)))
        job.mutate(lambda p: p.update(res, stage="downloaded"))
        proj = job.load()

    # transcript
    src = proj["source"]
    if src.get("subs"):
        ctx.progress(0.64, "Tách câu từ phụ đề…")
        chunks = tr.parse_vtt(job.p(src["subs"]))
        src_kind = "youtube-" + (src.get("subs_kind") or "subs")
    else:
        ctx.progress(0.64, "Nhận dạng giọng nói bằng Whisper (chậm)…")
        s = load_settings()
        chunks = tr.whisper_chunks(job.p(src["audio"]), s["whisper_model"], opts.get("sub_lang", "vi"), ctx)
        src_kind = "whisper"
    segments = tr.to_segments(chunks)
    ctx.log(f"Transcript: {len(segments)} câu")
    (job.p("source", "transcript.txt")).write_text("\n".join(s["text"] for s in segments), encoding="utf-8")
    (job.p("source", "transcript.srt")).write_text(tr.to_srt(segments), encoding="utf-8")

    # shots
    do_shots(job, ctx, opts, segments=segments, transcript_source=src_kind)

    # AI analysis (optional, never fails the video analysis)
    settings = load_settings()
    if opts.get("ai", settings.get("llm_auto")) and settings.get("llm_api_key"):
        try:
            do_ai(job, ctx, {})
        except core.Cancelled:
            raise
        except Exception as e:  # noqa: BLE001
            ctx.log(f"Phân tích AI lỗi (video vẫn dùng được, có thể chạy lại ở tab Dữ liệu): {e}")


def do_shots(job: Job, ctx: TaskCtx, opts: dict, segments=None, transcript_source=None) -> None:
    proj = job.load()
    video = job.p(proj["source"]["video"])
    thr = float(opts.get("threshold", 12))
    min_shot = float(opts.get("min_shot", 2.0))
    mode = opts.get("clean_mode", "inpaint")
    ctx.progress(0.66, "Dò cảnh…")
    shots, stats = sh.detect(video, thr, min_shot, ctx=ctx)
    ctx.log(f"Phát hiện {stats['count']} cảnh, trung bình {stats.get('avg')} s")
    for d in ("frames", "clean", "thumbs", "styled"):
        shutil.rmtree(job.p(d), ignore_errors=True)
    sh.extract_keyframes(video, shots, job.p("frames"), ctx)
    sh.process_frames(job.dir, shots, mode, ctx)
    ctx.progress(0.98, "Lưu dự án…")

    def upd(p):
        if segments is not None:
            p["segments"] = segments
            p["transcript_source"] = transcript_source
            p.pop("timeline", None)
        p["shots"] = shots
        if p.get("ai"):
            p["ai"]["prompts_done"] = 0
        p["analysis"] = {"threshold": thr, "min_shot": min_shot, "clean_mode": mode, "stats": stats,
                         "groups": len({s["group"] for s in shots})}
        assign_text(p)
        p["stage"] = "analyzed"

    job.mutate(upd)
    ctx.log("Phân tích xong")


def do_restyle(job: Job, ctx: TaskCtx, opts: dict) -> None:
    settings = load_settings()
    proj = job.load()
    provider = opts.get("provider", "local")
    style = opts.get("style", "cartoon")
    use_ref = bool(opts.get("use_ref", True))
    mirror = bool(opts.get("mirror", False))
    dedupe = bool(opts.get("dedupe", True))
    extra = opts.get("extra_prompt", "")
    use_ai = bool(opts.get("use_ai_prompt", True))
    style_text = opts.get("custom_style") or rs.AI_STYLES.get(style, style)
    ids = opts.get("shot_ids") or [s["id"] for s in proj["shots"]]
    only_missing = bool(opts.get("only_missing", False))
    shots = {s["id"]: s for s in proj["shots"]}
    targets = [shots[i] for i in ids if i in shots and not (only_missing and shots[i].get("styled"))]
    targets = [s for s in targets if not s.get("custom")]

    # one render per similar-frame group
    work: dict[object, list[dict]] = {}
    for s in targets:
        key = ("g", s.get("group")) if dedupe else ("s", s["id"])
        work.setdefault(key, []).append(s)
    jobs = list(work.values())
    ctx.log(f"Làm lại {len(targets)} cảnh → {len(jobs)} ảnh cần tạo ({provider}/{style})")
    job.mutate(lambda p: p.update(graphics={**opts, "provider": provider, "style": style}))
    job.p("styled").mkdir(exist_ok=True)
    job.p("thumbs").mkdir(exist_ok=True)

    def one(group: list[dict]):
        rep = max(group, key=lambda s: len(s.get("ai_prompt") or s.get("text") or ""))
        scene = " ".join(dict.fromkeys(s.get("text", "") for s in group))[:400]
        scene_en = rep.get("ai_prompt") if use_ai else None
        prompt = rs.build_prompt(style_text, scene, use_ref, extra, scene_en) if provider != "local" else ""
        img = rs.restyle_one(job.p(rep["clean"]), provider, style, prompt, settings, use_ref, mirror)
        v = int(time.time() * 1000) % 10**9
        out = []
        for s in group:
            name = f"shot_{s['id']:04d}.jpg"
            cv2.imwrite(str(job.p("styled", name)), img, [cv2.IMWRITE_JPEG_QUALITY, 93])
            sh.thumb(job.p("styled", name), job.p("thumbs", "st_" + name))
            out.append((s["id"], f"styled/{name}", f"thumbs/st_{name}", v, prompt))
        return out

    workers = 8 if provider == "local" else 3
    done, errors = 0, []
    with ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(one, g) for g in jobs]
        for f in as_completed(futs):
            ctx.check()
            try:
                res = f.result()
            except Exception as e:  # noqa: BLE001
                errors.append(str(e))
                ctx.log(f"Lỗi: {e}")
                if len(errors) >= 5 and done == 0:
                    for x in futs:
                        x.cancel()
                    raise RuntimeError(errors[0])
                continue

            def upd(p, res=res):
                by = {s["id"]: s for s in p["shots"]}
                for sid, styled, th, v, prompt in res:
                    by[sid].update(styled=styled, styled_thumb=th, v=v, prompt=prompt)

            job.mutate(upd)
            done += 1
            ctx.progress(done / len(jobs), f"Đã vẽ {done}/{len(jobs)}")
    if errors and done == 0:
        raise RuntimeError(errors[0])
    if errors:
        ctx.log(f"Hoàn tất với {len(errors)} lỗi")


AI_STEPS = ("story", "script", "prompts", "voice")


def ai_client(job: Job, ctx: TaskCtx | None = None):
    from .pipeline.llm import LLM
    proj = job.load()
    sess = proj.get("llm_session")
    if not sess:
        sess = str(uuid.uuid4())
        job.mutate(lambda p: p.update(llm_session=sess))
    return LLM(load_settings(), session=sess, log=(ctx.log if ctx else print))


def do_ai(job: Job, ctx: TaskCtx, opts: dict) -> None:
    settings = load_settings()
    steps = [s for s in (opts.get("steps") or AI_STEPS) if s in AI_STEPS]
    vision = bool(opts.get("vision", settings.get("llm_vision", True)))
    llm = ai_client(job, ctx)
    ctx.log(f"AI phân tích bằng {llm.model} · các bước: {', '.join(steps)}")
    proj = job.load()
    story = (proj.get("ai") or {}).get("story")
    t0 = time.time()

    def save_usage(extra=None):
        def upd(p):
            a = p.setdefault("ai", {})
            u = a.setdefault("usage", {})
            for k, v in llm.usage.items():
                u[k] = round((u.get(k) or 0) + v, 6)
            a.update(model=llm.model, updated=time.time(), **(extra or {}))
        job.mutate(upd)
        for k in llm.usage:
            llm.usage[k] = 0 if isinstance(llm.usage[k], int) else 0.0

    if "story" in steps:
        ctx.progress(0.02, "AI đang đọc toàn bộ truyện…")
        story = ai.analyze_story(llm, proj, job.dir, vision, ctx)
        save_usage({"story": story})
        ctx.log(f"Truyện: {story.get('logline', '')[:120]}")
        ctx.log(f"{len(story.get('characters', []))} nhân vật · {len(story.get('locations', []))} bối cảnh · "
                f"{len(story.get('beats', []))} nhịp")

    if "script" in steps:
        proj = job.load()
        results, rejected = ai.clean_script(llm, proj, story, ctx, progress=(0.25, 0.55))
        changed = 0

        def upd(p):
            nonlocal changed
            by = {r["id"]: r for r in results}
            for sg in p["segments"]:
                r = by.get(sg["id"])
                if not r:
                    continue
                sg["ai_text"] = r["text"]
                sg["speaker"] = r["speaker"]
                untouched = (sg.get("text") or "") == sg["orig_text"]
                if untouched and r["text"] != sg["orig_text"]:
                    sg["text"] = r["text"]
                    changed += 1
            assign_text(p)

        job.mutate(upd)
        save_usage({"script_done": len(results), "script_changed": changed, "script_rejected": rejected})
        ctx.log(f"Kịch bản: sửa {changed} câu, bỏ qua {rejected} câu AI viết lệch nghĩa")
        if job.load().get("timeline"):
            rebuild_timeline(job)

    if "prompts" in steps:
        proj = job.load()
        res = ai.shot_prompts(llm, proj, story, job.dir, vision, ctx, progress=(0.55, 0.97))
        by = {}
        for x in res:
            try:
                by[int(x["id"])] = x
            except (KeyError, TypeError, ValueError):
                pass

        def upd(p):
            for sh_ in p["shots"]:
                x = by.get(sh_["id"])
                if x and x.get("prompt_en"):
                    sh_["ai_prompt"] = x["prompt_en"].strip()
                    sh_["ai_meta"] = {k: x.get(k) for k in ("characters", "location", "mood", "camera") if x.get(k)}

        job.mutate(upd)
        save_usage({"prompts_done": len(by)})
        ctx.log(f"Prompt cảnh: {len(by)}/{len(proj['shots'])}")

    if "voice" in steps and story:
        sug = ai.voice_suggestion(story)

        def upd(p):
            v = p.setdefault("voice", {})
            v["suggested"] = sug
            if not v.get("locked"):
                v["instruct"] = sug["instruct"]
                v["speed"] = sug["speed"]

        job.mutate(upd)
        ctx.log(f"Gợi ý giọng: {sug['instruct']} · tốc độ {sug['speed']}")

    u = (job.load().get("ai") or {}).get("usage", {})
    ctx.log(f"AI xong sau {time.time() - t0:.0f}s · tổng {u.get('calls', 0)} lượt gọi, "
            f"{u.get('prompt_tokens', 0):,} token vào / {u.get('completion_tokens', 0):,} token ra"
            + (f", hạn mức Go đã dùng ${u.get('allowance', 0):.3f}" if u.get("allowance") else ""))


def do_voice(job: Job, ctx: TaskCtx, opts: dict) -> None:
    settings = load_settings()
    proj = job.load()
    v = {**proj.get("voice", {}), **{k: opts[k] for k in ("num_step", "speed", "timing", "pause_scale") if k in opts}}
    job.mutate(lambda p: p.update(voice=v))
    sig = vc.voice_signature(v, job.dir)
    args = vc.synth_args(v, job.dir)
    if not args["ref_audio"]:
        ctx.log("Chưa chốt giọng: mỗi câu có thể ra giọng khác nhau. Nên 'Nghe thử' rồi 'Chốt giọng' trước.")
    timing = v.get("timing", "natural")
    ids = set(opts.get("segment_ids") or [])
    todo = []
    for s in proj["segments"]:
        text = (s.get("text") or "").strip()
        if not text or (ids and s["id"] not in ids):
            continue
        norm = vc.normalize_vi(text)
        target = round(s["end"] - s["start"], 2) if timing == "match" else None
        h = hashlib.sha1(f"{sig}|{norm}|{target}".encode()).hexdigest()[:16]
        tts = s.get("tts") or {}
        if tts.get("hash") == h and job.p(tts.get("file", "x")).exists() and not opts.get("force"):
            continue
        todo.append((s["id"], norm, target, h))
    ctx.log(f"Cần đọc {len(todo)} câu (bỏ qua câu đã có)")
    engine = vc.get_engine(settings, ctx.log) if todo else None
    t0 = time.time()
    audio_sec = 0.0
    for k, (sid, norm, target, h) in enumerate(todo):
        ctx.check()
        audio = engine.tts(norm, duration=target, **args)
        f = job.p("voice", f"seg_{sid:04d}.wav")
        dur = vc.save_wav(f, audio)
        audio_sec += dur

        def upd(p, sid=sid, dur=dur, h=h):
            for s in p["segments"]:
                if s["id"] == sid:
                    s["tts"] = {"file": f"voice/seg_{sid:04d}.wav", "dur": dur, "hash": h, "v": int(time.time())}

        job.mutate(upd)
        el = time.time() - t0
        eta = el / (k + 1) * (len(todo) - k - 1)
        ctx.progress((k + 1) / max(len(todo), 1) * 0.97,
                     f"Đọc câu {k + 1}/{len(todo)} · RTF {el / max(audio_sec, 0.01):.2f} · còn ~{eta / 60:.1f} phút")
    rebuild_timeline(job)
    ctx.log("Đã ghép lời đọc")


def rebuild_timeline(job: Job) -> dict | None:
    proj = job.load()
    v = proj.get("voice", {})
    dur = proj["meta"].get("duration") or (proj["shots"][-1]["end"] if proj.get("shots") else 0)
    segs = [s for s in proj["segments"] if s.get("tts") and job.p(s["tts"]["file"]).exists()]
    if not segs:
        return None
    tl = vc.build_timeline(proj["segments"], dur, v.get("timing", "natural"), float(v.get("pause_scale", 1.0)))
    vc.mix_narration(job.dir, proj["segments"], tl, job.p("voice", "narration.wav"))
    job.mutate(lambda p: p.update(timeline=tl, stage="voiced"))
    return tl


def do_render(job: Job, ctx: TaskCtx, opts: dict) -> None:
    from .pipeline.render import render
    job.mutate(lambda p: p.setdefault("render", {}).update({k: v for k, v in opts.items() if k not in ("preview", "engine")}))
    proj = job.load()
    if (opts.get("engine") or proj.get("render", {}).get("engine")) == "html":  # scenes coded in HTML/SVG (app/hv)
        from .pipeline.hv_render import render_html
        res = render_html(job.dir, proj, {**proj.get("render", {}), **opts}, ctx)
    else:
        res = render(job.dir, proj, opts, ctx)
    key = "preview" if res["preview"] else "output"

    def upd(p):
        p.setdefault("render", {})[key] = {**res, "v": int(time.time())}
        if not res["preview"]:
            p["stage"] = "rendered"

    job.mutate(upd)


# ================================================================ API
@app.get("/api/settings")
def get_settings():
    return {**core.public_settings(), "local_styles": rs.LOCAL_STYLES, "ai_styles": rs.AI_STYLES,
            "instruct_items": vc.INSTRUCT_ITEMS}


@app.post("/api/settings")
def set_settings(patch: dict = Body(...)):
    core.save_settings(patch)
    return core.public_settings()


@app.get("/api/jobs")
def jobs():
    return core.list_jobs()


@app.post("/api/jobs")
def create_job(body: dict = Body(...)):
    url = (body.get("url") or "").strip()
    m = YT_RE.search(url)
    if not m:
        raise HTTPException(400, "Link YouTube không hợp lệ")
    vid = m.group(1)
    jid = f"{vid}-{time.strftime('%Y%m%d-%H%M%S')}"
    job = Job(jid)
    job.dir.mkdir(parents=True)
    job.save({"id": jid, "url": f"https://www.youtube.com/watch?v={vid}", "created": time.time(), "stage": "new",
              "meta": {"video_id": vid}, "shots": [], "segments": [],
              "voice": {"mode": "design", "instruct": "male, middle-aged, low pitch", "num_step": 32, "speed": 0.95,
                        "timing": "natural", "pause_scale": 1.0, "language": "vi"},
              "render": {"resolution": "1080", "fps": 25, "kenburns": 0.08, "xfade": 0.4, "subtitles": True,
                         "watermark": "", "bgm_volume": 0.18, "ducking": True}})
    opts = {k: body.get(k) for k in ("sub_lang", "max_height", "threshold", "min_shot", "clean_mode", "ai")
            if body.get(k) is not None}
    _start(jid, "analyze", lambda ctx: do_analyze(job, ctx, opts))
    return {"id": jid}


@app.get("/api/jobs/{jid}")
def get_job(jid: str):
    job = _job(jid)
    return {"project": job.load(), "task": core.task_status(jid)}


@app.delete("/api/jobs/{jid}")
def delete_job(jid: str):
    job = _job(jid)
    if (core.TASKS.get(jid) and core.TASKS[jid].state == "running"):
        raise HTTPException(409, "Đang chạy tác vụ")
    shutil.rmtree(job.dir)
    return {"ok": True}


@app.get("/api/jobs/{jid}/task")
def get_task(jid: str):
    return core.task_status(jid) or {}


@app.post("/api/jobs/{jid}/cancel")
def cancel(jid: str):
    return {"ok": core.cancel_task(jid)}


@app.post("/api/jobs/{jid}/analyze")
def reanalyze(jid: str, body: dict = Body(default={})):
    job = _job(jid)
    full = bool(body.get("redownload"))
    if full:
        return _start(jid, "analyze", lambda ctx: do_analyze(job, ctx, body, redownload=True))
    if not job.load().get("source", {}).get("video"):
        return _start(jid, "analyze", lambda ctx: do_analyze(job, ctx, body, redownload=True))
    return _start(jid, "shots", lambda ctx: do_shots(job, ctx, body))


@app.post("/api/jobs/{jid}/ai")
def run_ai(jid: str, body: dict = Body(default={})):
    job = _job(jid)
    if not load_settings().get("llm_api_key"):
        raise HTTPException(400, "Chưa nhập API key cho AI phân tích (Cài đặt → AI phân tích)")
    return _start(jid, "ai", lambda ctx: do_ai(job, ctx, body))


@app.post("/api/settings/test-llm")
def test_llm():
    from .pipeline.llm import LLM, LLMError
    try:
        llm = LLM(load_settings(), log=lambda *_: None)
        t0 = time.time()
        reply = llm.ping()
        return {"ok": True, "model": llm.model, "reply": reply[:80], "ms": int((time.time() - t0) * 1000),
                "usage": llm.usage}
    except LLMError as e:
        return {"ok": False, "error": str(e)}


@app.post("/api/jobs/{jid}/segments")
def save_segments(jid: str, body: dict = Body(...)):
    """body: {"edits": {"<id>": "new text", ...}} or {"reset": true}"""
    job = _job(jid)

    def upd(p):
        if body.get("reset"):
            for s in p["segments"]:
                s["text"] = s["orig_text"]
        for k, txt in (body.get("edits") or {}).items():
            for s in p["segments"]:
                if s["id"] == int(k):
                    s["text"] = (txt or "").strip()
        assign_text(p)

    job.mutate(upd)
    if job.load().get("timeline"):
        rebuild_timeline(job)
    return {"ok": True}


@app.post("/api/jobs/{jid}/restyle")
def restyle(jid: str, body: dict = Body(...)):
    job = _job(jid)
    return _start(jid, "restyle", lambda ctx: do_restyle(job, ctx, body))


@app.post("/api/jobs/{jid}/shots/{sid}/image")
async def upload_shot_image(jid: str, sid: int, file: UploadFile = File(...)):
    job = _job(jid)
    data = await file.read()
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(400, "Ảnh không hợp lệ")
    img = rs.fit_169(img)
    name = f"shot_{sid:04d}.jpg"
    job.p("styled").mkdir(exist_ok=True)
    cv2.imwrite(str(job.p("styled", name)), img, [cv2.IMWRITE_JPEG_QUALITY, 93])
    sh.thumb(job.p("styled", name), job.p("thumbs", "st_" + name))

    def upd(p):
        for s in p["shots"]:
            if s["id"] == sid:
                s.update(styled=f"styled/{name}", styled_thumb=f"thumbs/st_{name}", custom=True, v=int(time.time()))

    job.mutate(upd)
    return {"ok": True}


@app.post("/api/jobs/{jid}/shots/{sid}/reset")
def reset_shot(jid: str, sid: int):
    job = _job(jid)

    def upd(p):
        for s in p["shots"]:
            if s["id"] == sid:
                for k in ("styled", "styled_thumb", "custom", "prompt"):
                    s.pop(k, None)

    job.mutate(upd)
    return {"ok": True}


# ---------------------------------------------------------------- voice
@app.post("/api/jobs/{jid}/voice/config")
def voice_config(jid: str, body: dict = Body(...)):
    job = _job(jid)
    allowed = ("mode", "instruct", "num_step", "speed", "timing", "pause_scale", "language", "ref_text")
    job.mutate(lambda p: p.setdefault("voice", {}).update({k: body[k] for k in allowed if k in body}))
    if job.load().get("timeline") and ("timing" in body or "pause_scale" in body):
        rebuild_timeline(job)
    return job.load()["voice"]


@app.post("/api/jobs/{jid}/voice/ref")
async def voice_ref(jid: str, file: UploadFile = File(...), ref_text: str = Form("")):
    job = _job(jid)
    job.p("voice").mkdir(exist_ok=True)
    raw = job.p("voice", "upload_" + re.sub(r"[^\w.]", "_", file.filename or "ref"))
    raw.write_bytes(await file.read())
    dur = vc.to_ref_wav(raw, job.p("voice", "ref.wav"))
    job.mutate(lambda p: p.setdefault("voice", {}).update(
        mode="clone", ref_audio="voice/ref.wav", ref_text=ref_text.strip(), ref_dur=dur, locked=True,
        ref_origin="upload", v=int(time.time())))
    return {"ok": True, "duration": dur, "warning": "Nên dùng đoạn 3–10 giây" if dur > 12 or dur < 2.5 else None}


@app.post("/api/jobs/{jid}/voice/preview")
def voice_preview(jid: str, body: dict = Body(...)):
    """Generate a sample with the current (unlocked) voice settings."""
    job = _job(jid)

    def run(ctx: TaskCtx):
        settings = load_settings()
        proj = job.load()
        v = {**proj.get("voice", {}), **body}
        mode = v.get("mode", "design")
        text = vc.normalize_vi(body.get("text") or "Người già ở quê tôi tin rằng người chết sẽ đầu thai.")
        engine = vc.get_engine(settings, ctx.log)
        ctx.progress(0.3, "Đang đọc thử…")
        kw = {"language": v.get("language", "vi"), "num_step": int(v.get("num_step", 32)),
              "speed": float(v.get("speed", 1.0))}
        if mode == "clone" and v.get("ref_audio") and job.p(v["ref_audio"]).exists():
            kw.update(ref_audio=str(job.p(v["ref_audio"])), ref_text=v.get("ref_text") or None)
        elif mode == "design":
            kw["instruct"] = v.get("instruct") or None
        t0 = time.time()
        audio = engine.tts(text, **kw)
        name = f"voice/preview_{int(time.time())}.wav"
        dur = vc.save_wav(job.p(name), audio)
        ctx.log(f"Đọc thử {dur}s mất {time.time() - t0:.1f}s ({engine.device})")
        job.mutate(lambda p: p.setdefault("voice", {}).update(
            last_preview={"file": name, "text": text, "mode": mode, "instruct": kw.get("instruct"), "dur": dur}))

    return _start(jid, "preview", run)


@app.post("/api/jobs/{jid}/voice/lock")
def voice_lock(jid: str):
    """Freeze the last preview as the reference voice → every segment uses the same timbre."""
    job = _job(jid)
    proj = job.load()
    lp = proj.get("voice", {}).get("last_preview")
    if not lp or not job.p(lp["file"]).exists():
        raise HTTPException(400, "Hãy nghe thử trước")
    shutil.copy(job.p(lp["file"]), job.p("voice", "ref.wav"))
    job.mutate(lambda p: p["voice"].update(mode="clone", ref_audio="voice/ref.wav", ref_text=lp["text"],
                                           ref_dur=lp["dur"], locked=True, ref_origin=lp.get("mode"),
                                           v=int(time.time())))
    return job.load()["voice"]


@app.post("/api/jobs/{jid}/voice/unlock")
def voice_unlock(jid: str):
    job = _job(jid)
    job.mutate(lambda p: p["voice"].update(mode="design", locked=False, ref_audio=None))
    return job.load()["voice"]


@app.post("/api/jobs/{jid}/voice/generate")
def voice_generate(jid: str, body: dict = Body(default={})):
    job = _job(jid)
    return _start(jid, "voice", lambda ctx: do_voice(job, ctx, body))


# ---------------------------------------------------------------- render
@app.post("/api/jobs/{jid}/bgm")
async def upload_bgm(jid: str, file: UploadFile = File(...)):
    job = _job(jid)
    job.p("assets").mkdir(exist_ok=True)
    ext = Path(file.filename or "bgm.mp3").suffix.lower() or ".mp3"
    if ext not in (".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"):
        raise HTTPException(400, "Định dạng nhạc không hỗ trợ")
    dst = job.p("assets", "bgm" + ext)
    for old in job.p("assets").glob("bgm.*"):
        old.unlink()
    dst.write_bytes(await file.read())
    job.mutate(lambda p: p.setdefault("render", {}).update(bgm=f"assets/{dst.name}", bgm_name=file.filename))
    return {"ok": True}


@app.delete("/api/jobs/{jid}/bgm")
def delete_bgm(jid: str):
    job = _job(jid)
    job.mutate(lambda p: [p.setdefault("render", {}).pop(k, None) for k in ("bgm", "bgm_name")])
    return {"ok": True}


@app.post("/api/jobs/{jid}/render")
def render_video(jid: str, body: dict = Body(default={})):
    job = _job(jid)
    return _start(jid, "render", lambda ctx: do_render(job, ctx, body))


@app.get("/api/jobs/{jid}/frames.zip")
def frames_zip(jid: str, kind: str = "clean"):
    job = _job(jid)
    if kind not in ("frames", "clean", "styled"):
        raise HTTPException(400, "kind?")
    out = job.p("output", f"{kind}.zip")
    out.parent.mkdir(exist_ok=True)
    shutil.make_archive(str(out.with_suffix("")), "zip", job.p(kind))
    return FileResponse(out, filename=f"{jid}-{kind}.zip")


@app.exception_handler(Exception)
async def all_errors(_, exc: Exception):
    return JSONResponse({"detail": f"{type(exc).__name__}: {exc}"}, status_code=500)


app.mount("/ws", StaticFiles(directory=str(core.WORK)), name="ws")

# HTML-video scenes (/api/jobs/{jid}/hv/..., editor page at /hv/) – see app/hv_api.py.
from . import hv_api  # noqa: E402

hv_api.attach(app, job=_job, start=_start, llm=ai_client, do_render=do_render)

# Timeline editor API (/api/jobs/{jid}/editor/...) + the Studio UI (app/studio).
# Studio is the default page at "/" (also reachable at /studio/); the first UI (app/static) lives at /classic/.
# The catch-all "/" mount has to come last.
from . import editor_api  # noqa: E402

editor_api.attach(app, assign_text=assign_text)
if editor_api.STUDIO.is_dir():
    editor_api.add_slash_redirect(app, "/classic")
    app.mount("/classic", StaticFiles(directory=str(STATIC), html=True), name="static")
    editor_api.mount_root(app)
else:
    app.mount("/", StaticFiles(directory=str(STATIC), html=True), name="static")


def main():
    import argparse

    import uvicorn
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8780)
    ap.add_argument("--open", action="store_true", help="open the browser once the server is up")
    a = ap.parse_args()
    url = f"http://{'127.0.0.1' if a.host in ('0.0.0.0', '::') else a.host}:{a.port}"
    print(f"VideoMMO Studio → {url}", flush=True)
    if a.open:
        import threading
        import webbrowser
        threading.Timer(2.0, lambda: webbrowser.open(url)).start()
    uvicorn.run(app, host=a.host, port=a.port, log_level="warning")


if __name__ == "__main__":
    main()
