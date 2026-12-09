"""HTML-video ("Cảnh HTML") API + editor page at /hv/.

Kept in its own module; server.py calls attach(...) before its catch-all static mount."""
from __future__ import annotations

import time
from pathlib import Path

from fastapi import APIRouter, Body, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from .core import load_settings
from .pipeline import hv_plan as hp

HV_DIR = Path(__file__).parent / "hv"
router = APIRouter(prefix="/api/jobs/{jid}/hv", tags=["html-video"])
_deps: dict = {}


def attach(app: FastAPI, *, job, start, llm, do_render) -> None:
    _deps.update(job=job, start=start, llm=llm, do_render=do_render)
    from starlette.responses import RedirectResponse
    app.include_router(router)
    app.add_api_route("/hv", lambda: RedirectResponse("/hv/"), include_in_schema=False)
    app.mount("/hv", StaticFiles(directory=str(HV_DIR), html=True), name="hv")


def _ensure(job) -> dict:
    proj = job.load()
    if not proj.get("shots"):
        raise HTTPException(400, "Dự án chưa phân tích xong")
    if not (proj.get("hv") or {}).get("shots"):
        cast, sets = hp.auto_design(proj)
        hv = {"cast": cast, "sets": sets, "shots": hp.auto_direct(proj, cast, sets), "source": "auto", "updated": time.time()}
        job.mutate(lambda p: p.update(hv=hv))
        proj["hv"] = hv
    return proj


@router.get("")
def get_hv(jid: str):
    job = _deps["job"](jid)
    proj = _ensure(job)
    hv = proj["hv"]
    shots = [{"id": s["id"], "start": s["start"], "end": s["end"], "text": s.get("text", ""), "thumb": s.get("thumb"),
              "styled_thumb": s.get("styled_thumb")} for s in proj["shots"]]
    return {"hv": hv, "stats": hp.plan_stats(hv), "vocab": hp.VOCAB, "shots": shots,
            "engine": (proj.get("render") or {}).get("engine", "image"), "has_llm": bool(load_settings().get("llm_api_key")),
            "has_story": bool((proj.get("ai") or {}).get("story")), "title": (proj.get("meta") or {}).get("title", jid),
            "render": {k: v for k, v in (proj.get("render") or {}).items() if k in ("output", "preview", "watermark", "resolution")}}


@router.get("/plan")
def get_plan(jid: str, preview: int = 0):
    job = _deps["job"](jid)
    proj = _ensure(job)
    r = proj.get("render") or {}
    opts = {**r, "preview": bool(preview)}
    plan = hp.build_plan(job.dir, proj, opts, lambda rel: f"/ws/{jid}/{rel}")
    narr = job.p("voice", "narration.wav")
    plan["audio"] = f"/ws/{jid}/voice/narration.wav?v={int(narr.stat().st_mtime)}" if plan["voiced"] and narr.exists() else None
    plan["coverage"] = [len((proj.get("timeline") or {}).get("segments") or []) if plan["voiced"] else 0,
                        sum(1 for s in proj["segments"] if (s.get("text") or "").strip())]
    return plan


@router.post("/direct")
def direct(jid: str, body: dict = Body(default={})):
    job = _deps["job"](jid)
    mode = body.get("mode", "ai")
    if mode == "ai" and not load_settings().get("llm_api_key"):
        raise HTTPException(400, "Chưa nhập API key AI phân tích (Cài đặt)")

    def run(ctx):
        llm = _deps["llm"](job, ctx) if mode == "ai" else None
        st = hp.direct(job, ctx, body, llm)
        if llm is not None:
            u = llm.usage
            ctx.log(f"AI: {u['calls']} lượt, {u['prompt_tokens']:,}→{u['completion_tokens']:,} token"
                    + (f", hạn mức Go ${u['allowance']:.3f}" if u.get("allowance") else ""))
        return st

    return _deps["start"](jid, "hv", run)


def _mut(jid: str, fn):
    job = _deps["job"](jid)
    _ensure(job)

    def upd(p):
        fn(p["hv"])
        p["hv"]["updated"] = time.time()

    job.mutate(upd)
    return {"ok": True}


@router.put("/shots/{sid}")
def put_shot(jid: str, sid: int, body: dict = Body(...)):
    def fn(hv):
        d = hp.clean_directions({sid: {**body, "camera": (body.get("camera") or {}).get("preset") if isinstance(body.get("camera"), dict) else body.get("camera"),
                                       "focus": (body.get("camera") or {}).get("focus") if isinstance(body.get("camera"), dict) else body.get("focus")}},
                                [{"id": sid}], hv["cast"], {**hv["sets"], "image": {"template": "image"}})[str(sid)]
        if body.get("set") == "image":
            d["set"] = "image"
        hv["shots"][str(sid)] = d
    return _mut(jid, fn)


@router.post("/shots/{sid}/copy-prev")
def copy_prev(jid: str, sid: int):
    def fn(hv):
        keys = sorted((int(k) for k in hv["shots"]), key=int)
        prev = max((k for k in keys if k < sid), default=None)
        if prev is not None:
            import copy
            hv["shots"][str(sid)] = copy.deepcopy(hv["shots"][str(prev)])
    return _mut(jid, fn)


@router.put("/cast/{cid}")
def put_cast(jid: str, cid: str, body: dict = Body(...)):
    cid = hp.slug(cid)

    def fn(hv):
        cur = hv["cast"].get(cid, {})
        spec = {**cur, **{k: v for k, v in body.items() if k in ("name", "gender", "age", "skin", "hair", "hair_color", "top",
                                                              "top_color", "bottom_color", "extras")}}
        spec["extras"] = [x for x in spec.get("extras") or [] if x in hp.EXTRAS]
        spec.setdefault("keys", [hp.low(spec.get("name", cid))])
        hv["cast"][cid] = spec
    return _mut(jid, fn)


@router.delete("/cast/{cid}")
def del_cast(jid: str, cid: str):
    def fn(hv):
        hv["cast"].pop(cid, None)
        for d in hv["shots"].values():
            d["actors"] = [a for a in d.get("actors", []) if a.get("cast") != cid]
    return _mut(jid, fn)


@router.put("/sets/{set_id}")
def put_set(jid: str, set_id: str, body: dict = Body(...)):
    set_id = hp.slug(set_id)

    def fn(hv):
        cur = hv["sets"].get(set_id, {"name": set_id, "template": "room", "params": {}})
        if body.get("template") in hp.TEMPLATES and body["template"] != "image":
            cur["template"] = body["template"]
        if isinstance(body.get("params"), dict):
            p = body["params"]
            cur["params"] = {k: v for k, v in {"time": p.get("time") if p.get("time") in hp.TIMES else None,
                                                "props": [x for x in p.get("props") or [] if x in hp.PROPS] or None,
                                                "wall": p.get("wall"), "floor": p.get("floor")}.items() if v}
        for k in ("name", "use_svg"):
            if k in body:
                cur[k] = body[k]
        hv["sets"][set_id] = cur
    return _mut(jid, fn)


@router.post("/engine")
def set_engine(jid: str, body: dict = Body(...)):
    job = _deps["job"](jid)
    eng = "html" if body.get("engine") == "html" else "image"
    job.mutate(lambda p: p.setdefault("render", {}).update(engine=eng))
    return {"engine": eng}


@router.post("/render")
def render(jid: str, body: dict = Body(default={})):
    job = _deps["job"](jid)
    _ensure(job)
    opts = {**body, "engine": "html"}
    return _deps["start"](jid, "render", lambda ctx: _deps["do_render"](job, ctx, opts))
