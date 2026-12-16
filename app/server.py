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
from urllib.parse import quote

import cv2
import numpy as np
from fastapi import Body, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from . import auth, core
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
LOGIN = Path(__file__).parent / "login"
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


# ================================================================ login
@app.middleware("http")
async def auth_gate(request: Request, call_next):
    """Login required once an account exists (open while no account exists yet, so the
    tool still works out of the box). The login page and its API stay open."""
    path = request.url.path
    if path == "/login" or path.startswith("/login/") or path.startswith("/api/auth/") or path == "/favicon.ico":
        return await call_next(request)
    if auth.user_count() == 0:
        return await call_next(request)
    user = auth.session_user(request.cookies.get(auth.COOKIE) or "")
    if user:
        request.state.user = user
        return await call_next(request)
    if request.cookies.get(auth.GUEST) == "1":  # the person chose to use it without an account
        return await call_next(request)
    if request.method in ("GET", "HEAD") and "text/html" in (request.headers.get("accept") or ""):
        return RedirectResponse(f"/login/?next={quote(path)}", status_code=303)
    return JSONResponse({"detail": "Chưa đăng nhập"}, status_code=401)


def _with_login(resp: JSONResponse, token: str):
    resp.set_cookie(auth.COOKIE, token, max_age=auth.SESSION_DAYS * 86400, httponly=True, samesite="lax", path="/")
    return resp


@app.get("/api/auth/status")
def auth_status():
    return {"setup": auth.user_count() == 0}


@app.get("/api/auth/me")
def auth_me(request: Request):
    return {"user": auth.session_user(request.cookies.get(auth.COOKIE) or ""),
            "guest": request.cookies.get(auth.GUEST) == "1",
            "setup": auth.user_count() == 0}


@app.post("/api/auth/register")
def auth_register(body: dict = Body(...)):
    """The first account (the login page offers it while the database has no user)."""
    if auth.user_count() > 0:
        raise HTTPException(403, "Đã có tài khoản: hãy đăng nhập, hoặc tạo thêm bằng: python -m app.auth add <tên>")
    try:
        u = auth.create_user(body.get("username", ""), body.get("password", ""), body.get("display_name", ""))
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    return _with_login(JSONResponse({"ok": True, "user": u}), auth.new_session(u["id"]))


@app.post("/api/auth/login")
def auth_login(body: dict = Body(...)):
    u = auth.verify_login(body.get("username", ""), body.get("password", ""))
    if not u:
        raise HTTPException(401, "Sai tên đăng nhập hoặc mật khẩu")
    return _with_login(JSONResponse({"ok": True, "user": u}), auth.new_session(u["id"]))


@app.post("/api/auth/guest")
def auth_guest():
    """Use the tool without an account: remembered in this browser for 30 days."""
    resp = JSONResponse({"ok": True})
    resp.set_cookie(auth.GUEST, "1", max_age=auth.SESSION_DAYS * 86400, httponly=True, samesite="lax", path="/")
    return resp


@app.post("/api/auth/logout")
def auth_logout(request: Request):
    auth.drop_session(request.cookies.get(auth.COOKIE) or "")
    resp = JSONResponse({"ok": True})
    resp.delete_cookie(auth.COOKIE, path="/")
    resp.delete_cookie(auth.GUEST, path="/")
    return resp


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
        for k in ("shots_src", "hv_src"):
            p.pop(k, None)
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
    if provider == "html":
        if proj.get("kind") == "text":  # a story project has no source picture at all
            return do_restyle_html(job, ctx, {**opts, "vision": False, "fresh": True}, targets, settings)
        is_fresh = any(s.get("fresh") for s in proj["shots"])
        if opts.get("html_source", "story") == "story":
            whole = not opts.get("shot_ids") and not only_missing
            if whole and (not is_fresh or opts.get("recut")):
                return do_fresh(job, ctx, opts)
            return do_restyle_html(job, ctx, {**opts, "vision": False, "fresh": True}, targets, settings)
        if is_fresh and proj.get("shots_src"):  # back to the source cut before following its layout
            restore_source_cut(job)
            ctx.log("Trả lại cách chia cảnh của video gốc để vẽ theo bố cục gốc")
            proj = job.load()
            shots = {s["id"]: s for s in proj["shots"]}
            targets = [s for s in proj["shots"] if not s.get("custom") and (not opts.get("shot_ids") or s["id"] in opts["shot_ids"])]
        return do_restyle_html(job, ctx, opts, targets, settings)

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
                    by[sid].pop("html", None)  # no longer an HTML scene

            job.mutate(upd)
            done += 1
            ctx.progress(done / len(jobs), f"Đã vẽ {done}/{len(jobs)}")
    if errors and done == 0:
        raise RuntimeError(errors[0])
    if errors:
        ctx.log(f"Hoàn tất với {len(errors)} lỗi")


def do_restyle_html(job: Job, ctx: TaskCtx, opts: dict, targets: list[dict], settings: dict) -> None:
    """Provider "html": AI reads each shot, codes a new animated SVG scene, Chrome captures the still."""
    from .pipeline import html_scene
    if not targets:
        ctx.log("Không có cảnh nào cần làm lại")
        return
    llm = None
    if opts.get("html_ai", True) and settings.get("llm_api_key"):
        llm = ai_client(job, ctx)
    elif opts.get("html_ai", True):
        ctx.log("Chưa có API key AI phân tích → dựng cảnh HTML từ bối cảnh mẫu (không AI code)")
    job.mutate(lambda p: p.update(graphics={**opts, "provider": "html", "style": opts.get("style", "flat")}))
    job.p("styled").mkdir(exist_ok=True)
    job.p("thumbs").mkdir(exist_ok=True)
    t0 = time.time()
    res = html_scene.remake(job, ctx, opts, targets, settings, llm)

    def upd(p):
        by = {s["id"]: s for s in p["shots"]}
        for sid, styled, th, v, prompt in res:
            by[sid].update(styled=styled, styled_thumb=th, v=v, prompt=prompt, html=True)
        p.setdefault("render", {})["engine"] = "html"  # export plays the motion of the coded scenes

    job.mutate(upd)
    msg = f"Đã làm lại {len(res)}/{len(targets)} cảnh bằng HTML sau {time.time() - t0:.0f}s"
    if llm is not None:
        u = llm.usage
        msg += f" · AI {u['calls']} lượt, {u['prompt_tokens']:,}→{u['completion_tokens']:,} token"
    ctx.log(msg + ". Xuất video sẽ dùng chế độ “Cảnh HTML chuyển động”.")


def restore_source_cut(job: Job) -> None:
    """Undo a "fresh" cut: the source video's shots and direction come back (their pictures must be redrawn,
    the new scenes reused the same file names)."""
    def upd(p):
        if not p.get("shots_src"):
            return
        p["shots"] = p.pop("shots_src")
        hv = p.pop("hv_src", None)
        if hv:
            p["hv"] = hv
        else:
            p.pop("hv", None)
        for s in p["shots"]:
            if not s.get("custom"):
                for k in ("styled", "styled_thumb", "prompt", "html", "v"):
                    s.pop(k, None)
        assign_text(p)
        p.setdefault("analysis", {})["groups"] = len({s.get("group") for s in p["shots"]})
    job.mutate(upd)


def do_fresh(job: Job, ctx: TaskCtx, opts: dict) -> None:
    """HTML scenes from the narration only: the script is cut into NEW shots (own cut points, places, time of day,
    camera), the cast and sets are designed from the story text, and every background is coded without looking at
    the source video — no frame, colour, layout or character look is taken from it."""
    from .pipeline import html_scene, storyboard as sb
    settings = load_settings()
    proj = job.load()
    t0 = time.time()
    lines, used = sb.lines_from_segments(proj.get("segments") or [])
    if not lines:
        raise RuntimeError("Chưa có lời kể để dựng cảnh mới. Hãy tách lời kể ở bước Dữ liệu trước.")
    llm = ai_client(job, ctx) if opts.get("html_ai", True) and settings.get("llm_api_key") else None
    ctx.log(f"Dựng cảnh mới hoàn toàn từ lời kể ({len(lines)} câu), không dùng hình, màu hay bố cục của video gốc")

    # 1. story bible from the text only (the analysis may have described the source pictures: those parts are dropped)
    story = (proj.get("ai") or {}).get("story")
    if llm is not None and not story:
        ctx.progress(0.02, "AI đọc lời kể…")
        try:
            title = ((proj.get("meta") or {}).get("title") or "").strip()
            story = sb.read_story(llm, title, lines, sb.detect_lang(" ".join(x["text"] for x in lines[:80])), ctx)
            for b in story.get("beats") or []:
                b["start"] = round(used[b["line"]]["start"], 2)
            job.mutate(lambda p: p.setdefault("ai", {}).update(story=story, updated=time.time(), model=llm.model))
        except core.Cancelled:
            raise
        except Exception as e:  # noqa: BLE001
            ctx.log(f"AI đọc lời kể lỗi ({e}) → thiết kế theo từ khóa")
            story = None
    design = sb.plain_story(story or sb.local_story(lines, ""))

    # 2. a new cut of the video: places, time of day, camera, who is on screen
    if llm is not None:
        speakers, sb_shots = sb.direct_lines(llm, lines, design, ctx, progress=(0.04, 0.2))
    else:
        ctx.log("Chưa có API key AI → chia cảnh mới tự động (2 câu một cảnh), bối cảnh mẫu")
        speakers, sb_shots = sb.local_direct(lines)
    duration = max((proj.get("meta") or {}).get("duration") or 0, proj["shots"][-1]["end"] if proj.get("shots") else 0)
    new = sb.retime_shots(sb_shots, used, duration, design)
    names = [c.get("name") for c in design.get("characters") or [] if c.get("name")]

    def cut(p):
        if not any(s.get("fresh") for s in p["shots"]):  # keep the source cut to come back to
            p["shots_src"] = p["shots"]
            p["hv_src"] = p.get("hv")
        p["shots"] = new
        p.pop("hv", None)
        pos = {u.get("id"): k for k, u in enumerate(used)}
        for g in p.get("segments") or []:  # who speaks: fill in lines the analysis left without a speaker
            sp = speakers.get(pos.get(g.get("id"), -1))
            if "speaker" not in g and sp and sp.lower() not in ("narrator", "người kể"):
                g["speaker"] = sb.match_name(sp, names)
        assign_text(p)
        an = p.setdefault("analysis", {})
        an["stats"] = {**(an.get("stats") or {}), "count": len(new), "avg": round(duration / max(1, len(new)), 1)}
        an["groups"] = len({s["group"] for s in new})

    job.mutate(cut)
    ctx.log(f"Chia cảnh mới: {len(new)} cảnh (video gốc {len(proj.get('shots_src') or proj['shots'])} cảnh), {len({s['group'] for s in new})} bối cảnh")

    try:
        # 3. cast + direction designed from the story, speakers placed in their shots
        span = _Span(ctx, 0.2, 0.3)
        hv = html_scene.ensure_direction(job, span, llm, False, design, fresh=True)
        segs = job.load()["segments"]
        talk = [{"start": g["start"], "speaker": g.get("speaker") or "",
                 "kind": "dialog" if (g.get("speaker") or "narrator") not in ("narrator", "mixed") else "narr"} for g in segs]
        added = sb.ensure_speakers(hv, new, talk)
        job.mutate(lambda p: p.update(hv=hv))
        if added:
            ctx.log(f"Thêm {added} nhân vật vào cảnh có lời thoại của họ")

        # 4. backgrounds coded from the story, captured by Chrome
        gopts = {**opts, "provider": "html", "html_source": "story", "vision": False, "fresh": True, "dedupe": True}
        gopts.pop("recut", None)
        do_restyle_html(job, _Span(ctx, 0.3, 1.0), gopts, job.load()["shots"], settings)
    except Exception:
        restore_source_cut(job)  # nothing half-made: the source cut comes back
        raise

    def pictured(p):
        last = next((s for s in p["shots"] if s.get("styled")), None)
        for s in p["shots"]:  # the new picture is also the shot's base picture (nothing comes from the source)
            if s.get("styled"):
                last = s
            src = s if s.get("styled") else last  # a scene that failed shows its neighbour, never the source
            if src:
                s["frame"] = s["clean"] = src["styled"]
                s["thumb"] = src.get("styled_thumb") or src["styled"]
    job.mutate(pictured)
    rebuild_timeline(job)
    ctx.log(f"Xong cảnh mới sau {(time.time() - t0) / 60:.1f} phút. Video gốc chỉ còn đóng góp lời kể.")


class _Span:
    """Task context whose progress 0..1 maps onto [a, b] of the parent task (for steps run inside a bigger task)."""

    def __init__(self, ctx: TaskCtx, a: float, b: float):
        self._ctx, self._a, self._b = ctx, a, b

    def progress(self, frac: float, msg: str | None = None) -> None:
        self._ctx.progress(self._a + (self._b - self._a) * max(0.0, min(1.0, float(frac))), msg)

    def __getattr__(self, k):
        return getattr(self._ctx, k)


def do_text(job: Job, ctx: TaskCtx, opts: dict) -> None:
    """Story text → finished video: AI storyboard → HTML scenes → (voice) → render with speech bubbles."""
    from .pipeline import storyboard as sb
    settings = load_settings()
    proj = job.load()
    t0 = time.time()
    tops = {**(proj.get("text_opts") or {}), **opts}
    src = job.p("source", "story.txt").read_text(encoding="utf-8")
    lang = proj.get("story_lang") or sb.detect_lang(src)
    lines = sb.split_story(src)
    if not lines:
        raise RuntimeError("Truyện trống — hãy dán nội dung truyện")
    voice_mode = tops.get("voice_mode") if tops.get("voice_mode") in sb.VOICE_MODES else "narration"
    title = ((proj.get("meta") or {}).get("title") or "").strip()
    ctx.log(f"Truyện: {len(lines)} câu, {sum(1 for x in lines if x['kind'] == 'dialog')} câu thoại "
            f"({'đọc lời kể, thoại hiện chữ' if voice_mode == 'narration' else 'đọc tất cả' if voice_mode == 'all' else 'không giọng đọc, chỉ chữ'})")
    llm = ai_client(job, ctx) if settings.get("llm_api_key") else None
    if llm is None:
        ctx.log("Chưa có API key AI → chia cảnh tự động, bối cảnh mẫu (nhập key ở Cài đặt để AI đọc truyện và vẽ cảnh)")

    # 1. story bible + who says what + shots
    story = None
    if llm is not None:
        ctx.progress(0.02, "AI đang đọc toàn bộ truyện…")
        try:
            story = sb.read_story(llm, title, lines, lang, ctx)
        except core.Cancelled:
            raise
        except Exception as e:  # noqa: BLE001
            ctx.log(f"AI đọc truyện lỗi ({e}) → chia chương tự động")
    story = story or sb.local_story(lines, title)
    if llm is not None:
        speakers, shots = sb.direct_lines(llm, lines, story, ctx, progress=(0.1, 0.24))
    else:
        speakers, shots = sb.local_direct(lines)
    segs, shot_list, total = sb.layout(lines, speakers, shots, story, lang, voice_mode)
    title = title or next(iter(story.get("title_ideas") or []), "") or lines[0]["text"][:70]

    def save_story(p):
        p["segments"] = segs
        p["shots"] = shot_list
        p["transcript_source"] = "text"
        p["lang"] = lang
        p.setdefault("meta", {}).update(title=title, duration=total)
        a = p.setdefault("ai", {})
        a.update(story=story, updated=time.time(), **({"model": llm.model} if llm else {}))
        p["analysis"] = {"stats": {"count": len(shot_list), "avg": round(total / max(1, len(shot_list)), 1)},
                         "groups": len({x["group"] for x in shot_list})}
        for k in ("timeline", "hv", "translation"):
            p.pop(k, None)
        v = p.setdefault("voice", {})
        v["language"] = lang
        if story.get("narrator") and not v.get("locked"):
            sug = ai.voice_suggestion(story)
            v.update(suggested=sug, instruct=sug["instruct"], speed=sug["speed"])
        assign_text(p)
        p["stage"] = "new"  # pictures still to come (App.analyzed waits for "analyzed")

    job.mutate(save_story)
    (job.p("source", "transcript.txt")).write_text("\n".join(x["text"] for x in segs), encoding="utf-8")
    (job.p("source", "transcript.srt")).write_text(tr.to_srt(segs), encoding="utf-8")
    nd = sum(1 for x in segs if x["kind"] == "dialog")
    ctx.log(f"Phân cảnh: {len(shot_list)} cảnh, {len({x['group'] for x in shot_list})} bối cảnh, {nd} câu thoại · "
            f"{len(story.get('characters') or [])} nhân vật · dài khoảng {total / 60:.1f} phút")

    # 2. translation (the Vietnamese story becomes a Thai / English video)
    target = proj.get("target_lang") or "vi"
    if llm is not None and target != lang and lang == "vi":
        ctx.progress(0.25, "AI dịch truyện…")
        try:
            do_translate(job, _Span(ctx, 0.25, 0.4), {"lang": target})
        except core.Cancelled:
            raise
        except Exception as e:  # noqa: BLE001
            ctx.log(f"Dịch lỗi (có thể dịch lại ở tab AI phân tích): {e}")

    # 3. pictures: AI-coded animated backgrounds + the cast, captured by Chrome
    from .pipeline import html_scene
    span = _Span(ctx, 0.4, 0.8)
    hv = html_scene.ensure_direction(job, span, llm, False)
    proj = job.load()
    added = sb.ensure_speakers(hv, proj["shots"], proj["segments"])
    job.mutate(lambda p: p.update(hv=hv))
    if added:
        ctx.log(f"Thêm {added} nhân vật vào cảnh có lời thoại của họ")
    gopts = {"provider": "html", "style": tops.get("style") or "flat", "custom_style": tops.get("custom_style") or "",
             "extra_prompt": tops.get("extra_prompt") or "", "html_ai": True, "vision": False, "fresh": True, "html_per": "group",
             "html_actors": True, "dedupe": True}
    do_restyle_html(job, span, gopts, job.load()["shots"], settings)

    def pictured(p):
        for x in p["shots"]:
            if x.get("styled"):  # the remade picture is also this shot's "original" (there is no source video)
                x["frame"] = x["clean"] = x["styled"]
                x["thumb"] = x.get("styled_thumb") or x["styled"]
        p["stage"] = "analyzed"

    job.mutate(pictured)
    first = next((x for x in job.load()["shots"] if x.get("styled")), None)
    if first:
        shutil.copyfile(job.p(first["styled"]), job.p("source", "thumb.jpg"))

    # 4. voice (narration and/or dialogue) — text-only lines hold for their reading time
    rebuild_timeline(job)
    if voice_mode != "none" and tops.get("auto_voice", True):
        try:
            do_voice(job, _Span(ctx, 0.8, 0.92), {})
        except core.Cancelled:
            raise
        except Exception as e:  # noqa: BLE001
            ctx.log(f"Lồng tiếng chưa được ({e}) → video tạm hiện chữ theo tốc độ đọc. Lồng tiếng lại ở bước Giọng đọc.")

    # 5. finished video
    if tops.get("auto_render", True):
        ctx.progress(0.92, "Dựng video thành phẩm…")
        do_render(job, _Span(ctx, 0.92, 1.0), {"engine": "html", "studio": True})
        out = (job.load().get("render") or {}).get("output") or {}
        ctx.log(f"Xong video {out.get('duration', 0) / 60:.1f} phút sau {(time.time() - t0) / 60:.1f} phút → {out.get('file')}")
    else:
        ctx.log(f"Đã dựng xong cảnh sau {(time.time() - t0) / 60:.1f} phút. Xem lại ở Biên tập rồi Xuất video.")


def set_dialog_voice(job: Job, mode: str) -> None:
    """Which lines are read aloud: narration (dialogue as text only) / all / none (text-only video)."""
    def upd(p):
        for s in p.get("segments") or []:
            dlg = (s.get("speaker") or "narrator") not in ("narrator", "mixed", "")
            s["kind"] = "dialog" if dlg else "narr"
            s["mute"] = mode == "none" or (mode == "narration" and dlg)
        p.setdefault("text_opts", {})["voice_mode"] = mode

    job.mutate(upd)
    p = job.load()
    if any(s.get("mute") for s in p.get("segments") or []) or p.get("timeline"):
        rebuild_timeline(job)


def do_translate(job: Job, ctx: TaskCtx, opts: dict) -> None:
    from .pipeline import translate as trl
    settings = load_settings()
    lang = opts.get("lang") or "th"
    llm = ai_client(job, ctx, model=(settings.get("tr_model") or "").strip() or None)
    trl.run(job, ctx, llm, lang, opts)
    u = llm.usage
    ctx.log(f"AI dịch: {u['calls']} lượt, {u['prompt_tokens']:,}→{u['completion_tokens']:,} token"
            + (f", hạn mức Go ${u['allowance']:.3f}" if u.get("allowance") else ""))
    if job.load().get("timeline"):
        ctx.log("Lời kể đã đổi ngôn ngữ → bấm “Lồng tiếng” ở bước Giọng đọc để đọc lại các câu")


AI_STEPS = ("story", "script", "prompts", "voice")


def ai_client(job: Job, ctx: TaskCtx | None = None, model: str | None = None):
    from .pipeline.llm import LLM
    proj = job.load()
    sess = proj.get("llm_session")
    if not sess:
        sess = str(uuid.uuid4())
        job.mutate(lambda p: p.update(llm_session=sess))
    settings = load_settings()
    if model:
        settings = {**settings, "llm_model": model}
    return LLM(settings, session=sess, log=(ctx.log if ctx else print))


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
        if sh.ensure_looks(job.dir, proj["shots"]):  # older projects: measure palette/light once
            looks = {s_["id"]: s_["look"] for s_ in proj["shots"]}
            job.mutate(lambda p: [s_.update(look=looks.get(s_["id"]) or s_.get("look")) for s_ in p["shots"]])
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
                    sh_["ai_meta"] = {k: x.get(k) for k in ("characters", "location", "mood", "camera", "time", "layout") if x.get(k)}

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

    target = job.load().get("target_lang")
    if target and target != "vi" and "script" in steps and not opts.get("no_translate"):
        try:
            do_translate(job, ctx, {"lang": target})
        except core.Cancelled:
            raise
        except Exception as e:  # noqa: BLE001
            ctx.log(f"Dịch lỗi (có thể chạy lại ở tab AI phân tích → Dịch video): {e}")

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
        if not text or s.get("mute") or (ids and s["id"] not in ids):
            continue  # "mute": shown as text only (speech bubble / caption), never read aloud
        norm = vc.normalize(text, v.get("language") or "vi")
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
    voiced = [s for s in proj["segments"] if not s.get("mute") and s.get("tts") and job.p(s["tts"]["file"]).exists()]
    if not voiced and not any(s.get("mute") for s in proj["segments"]):
        return None
    # nothing read aloud yet → every line holds for its reading time (text-only video);
    # otherwise lines that are neither read nor marked text-only stay out, as before
    segs = proj["segments"] if not voiced else [s for s in proj["segments"] if s.get("mute") or s in voiced]
    tl = vc.build_timeline(segs, dur, v.get("timing", "natural"), float(v.get("pause_scale", 1.0)),
                           v.get("language") or "vi", read_unvoiced=not voiced)
    job.p("voice").mkdir(exist_ok=True)
    vc.mix_narration(job.dir, proj["segments"], tl, job.p("voice", "narration.wav"))

    def upd(p):
        p["timeline"] = tl
        if voiced:
            p["stage"] = "voiced"
    job.mutate(upd)
    return tl


def do_render(job: Job, ctx: TaskCtx, opts: dict) -> None:
    from .pipeline.render import render
    job.mutate(lambda p: p.setdefault("render", {}).update({k: v for k, v in opts.items() if k not in ("preview", "engine", "studio", "preview_seconds")}))
    proj = job.load()
    if (opts.get("engine") or proj.get("render", {}).get("engine")) == "html":  # scenes coded in HTML/SVG (app/hv)
        from .pipeline.hv_render import render_html
        # from the Studio: HTML-remade shots play their animated scene, other shots their picture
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
    from .pipeline.html_scene import HTML_STYLES
    from .pipeline.translate import LANGS, SAMPLES
    return {**core.public_settings(), "local_styles": rs.LOCAL_STYLES, "ai_styles": rs.AI_STYLES,
            "html_styles": {k: v[0] for k, v in HTML_STYLES.items()}, "instruct_items": vc.INSTRUCT_ITEMS,
            "langs": {k: v[0] for k, v in LANGS.items()}, "voice_samples": SAMPLES}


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
                         "watermark": "", "bgm_volume": 0.18, "ducking": True},
              "target_lang": body.get("target_lang") if body.get("target_lang") in ("th", "en") else "vi"})
    opts = {k: body.get(k) for k in ("sub_lang", "max_height", "threshold", "min_shot", "clean_mode", "ai")
            if body.get(k) is not None}
    _start(jid, "analyze", lambda ctx: do_analyze(job, ctx, opts))
    return {"id": jid}


@app.post("/api/jobs/text")
def create_text_job(body: dict = Body(...)):
    """Story text → video. body: {text, title, story_lang, target_lang, voice_mode, dialog_style, style,
    custom_style, extra_prompt, auto_voice, auto_render, resolution}"""
    from .pipeline import storyboard as sb
    text = (body.get("text") or "").strip()
    if len(text) < 40:
        raise HTTPException(400, "Truyện quá ngắn — dán ít nhất vài câu")
    if len(text) > sb.MAX_CHARS:
        raise HTTPException(400, f"Truyện quá dài (tối đa {sb.MAX_CHARS:,} ký tự) — hãy chia thành nhiều phần")
    lang = body.get("story_lang") if body.get("story_lang") in ("vi", "th", "en") else sb.detect_lang(text)
    target = body.get("target_lang") if body.get("target_lang") in ("vi", "th", "en") else lang
    if lang != "vi":
        target = lang  # translation works from Vietnamese only
    title = (body.get("title") or "").strip()[:150]
    jid = f"txt{hashlib.sha1(text.encode()).hexdigest()[:8]}-{time.strftime('%Y%m%d-%H%M%S')}"
    job = Job(jid)
    job.dir.mkdir(parents=True)
    job.p("source").mkdir()
    job.p("source", "story.txt").write_text(text, encoding="utf-8")
    vm = body.get("voice_mode") if body.get("voice_mode") in sb.VOICE_MODES else "narration"
    ds = body.get("dialog_style") if body.get("dialog_style") in sb.DIALOG_STYLES else "bubble"
    job.save({"id": jid, "kind": "text", "created": time.time(), "stage": "new",
              "meta": {"title": title, "channel": "Truyện chữ"}, "shots": [], "segments": [],
              "story_lang": lang, "target_lang": target,
              "text_opts": {"voice_mode": vm, "style": body.get("style") or "flat",
                            "custom_style": (body.get("custom_style") or "").strip()[:400],
                            "extra_prompt": (body.get("extra_prompt") or "").strip()[:400],
                            "auto_voice": bool(body.get("auto_voice", True)), "auto_render": bool(body.get("auto_render", True)),
                            "chars": len(text)},
              "voice": {"mode": "design", "instruct": "male, middle-aged, low pitch", "num_step": 32, "speed": 0.95,
                        "timing": "natural", "pause_scale": 1.0, "language": lang},
              "render": {"resolution": "720" if str(body.get("resolution")) == "720" else "1080", "fps": 25,
                         "kenburns": 0.08, "xfade": 0.5, "subtitles": True, "watermark": "", "bgm_volume": 0.18,
                         "ducking": True, "engine": "html", "dialog_style": ds}})
    _start(jid, "text", lambda ctx: do_text(job, ctx, {}))
    return {"id": jid}


@app.post("/api/jobs/{jid}/dialog-voice")
def dialog_voice(jid: str, body: dict = Body(...)):
    """body: {"mode": "narration" | "all" | "none"}"""
    from .pipeline import storyboard as sb
    job = _job(jid)
    mode = body.get("mode")
    if mode not in sb.VOICE_MODES:
        raise HTTPException(400, "Chế độ không hợp lệ")
    if core.TASKS.get(jid) and core.TASKS[jid].state == "running":
        raise HTTPException(409, "Đang chạy tác vụ, hãy đợi xong")
    set_dialog_voice(job, mode)
    return {"ok": True, "project": job.load()}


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
    if job.load().get("kind") == "text":  # story-text project: run the storyboard again
        return _start(jid, "text", lambda ctx: do_text(job, ctx, {k: body[k] for k in ("auto_voice", "auto_render") if k in body}))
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
        lang = p.get("lang") or "vi"
        if body.get("reset"):
            for s in p["segments"]:
                s["text"] = (s.get("tr") or {}).get(lang) if lang != "vi" and (s.get("tr") or {}).get(lang) else s["orig_text"]
        for k, txt in (body.get("edits") or {}).items():
            for s in p["segments"]:
                if s["id"] == int(k):
                    s["text"] = (txt or "").strip()
                    if lang != "vi":
                        s.setdefault("tr", {})[lang] = s["text"]
                    else:
                        s["src_text"] = s["text"]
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
                s.pop("html", None)

    job.mutate(upd)
    return {"ok": True}


@app.post("/api/jobs/{jid}/shots/{sid}/reset")
def reset_shot(jid: str, sid: int):
    job = _job(jid)

    def upd(p):
        for s in p["shots"]:
            if s["id"] == sid:
                for k in ("styled", "styled_thumb", "custom", "prompt", "html"):
                    s.pop(k, None)

    job.mutate(upd)
    return {"ok": True}


# ---------------------------------------------------------------- translation
@app.post("/api/jobs/{jid}/translate")
def translate_job(jid: str, body: dict = Body(default={})):
    """body: {lang: "th", only_missing?: bool} → AI translates the script + YouTube kit and switches to it."""
    job = _job(jid)
    from .pipeline.translate import LANGS
    if (body.get("lang") or "th") not in LANGS or (body.get("lang") or "th") == "vi":
        raise HTTPException(400, "Ngôn ngữ không hỗ trợ")
    if not load_settings().get("llm_api_key"):
        raise HTTPException(400, "Chưa nhập API key cho AI (Cài đặt → AI phân tích) để dịch")
    job.mutate(lambda p: p.update(target_lang=body.get("lang") or "th"))
    return _start(jid, "translate", lambda ctx: do_translate(job, ctx, body))


@app.post("/api/jobs/{jid}/lang")
def set_lang(jid: str, body: dict = Body(...)):
    """Switch the new video between Vietnamese and an already made translation (no AI call)."""
    job = _job(jid)
    from .pipeline import translate as trl
    lang = body.get("lang") or "vi"
    if lang not in trl.LANGS:
        raise HTTPException(400, "Ngôn ngữ không hỗ trợ")
    proj = job.load()
    if lang != "vi" and not (proj.get("translation") or {}).get(lang):
        raise HTTPException(400, "Chưa có bản dịch cho ngôn ngữ này")
    out = {}

    def upd(p):
        out["missing"] = trl.apply_lang(p, lang)
        p["target_lang"] = lang
        assign_text(p)

    job.mutate(upd)
    if job.load().get("timeline"):
        rebuild_timeline(job)
    return {"lang": lang, **out}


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
        from .pipeline.translate import SAMPLES
        lang = v.get("language") or "vi"
        text = vc.normalize(body.get("text") or SAMPLES.get(lang, SAMPLES["vi"]), lang)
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

# Login page (/login/) – kept before the catch-all mounts; the auth gate in auth_gate() lets it through.
if LOGIN.is_dir():
    app.mount("/login", StaticFiles(directory=str(LOGIN), html=True), name="login")

# HTML-video scenes (/api/jobs/{jid}/hv/..., editor page at /hv/) – see app/hv_api.py.
from . import hv_api  # noqa: E402

hv_api.attach(app, job=_job, start=_start, llm=ai_client, do_render=do_render)

# Paper-collage videos (/api/collage/..., engine files at /collage-engine/) – see app/collage_api.py.
from . import collage_api  # noqa: E402

collage_api.attach(app, job=_job, start=_start, llm=ai_client)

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
