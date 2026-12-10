"""Shared plumbing: paths, settings, project store and background task runner."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
import time
import traceback
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "workspace"
WORK.mkdir(exist_ok=True)
SETTINGS_FILE = ROOT / "settings.json"

DEFAULT_SETTINGS: dict[str, Any] = {
    "omnivoice_model": "k2-fsa/OmniVoice",
    "omnivoice_device": "auto",  # auto | cpu | cuda
    "omnivoice_url": "",  # remote omnivoice_server.py, e.g. https://xxxx.trycloudflare.com
    "gemini_api_key": "",
    "gemini_model": "gemini-2.5-flash-image",
    "openai_api_key": "",
    "openai_base_url": "https://api.openai.com/v1",
    "openai_model": "gpt-image-1",
    "whisper_model": "openai/whisper-large-v3-turbo",
    # AI analysis (any OpenAI-compatible chat API; default OpenCode Go)
    "llm_base_url": "https://opencode.ai/inference/go/openai/v1",
    "llm_api_key": "",
    "llm_model": "deepseek-v4.1-flash",
    "llm_vision": True,  # let the model look at keyframes
    "llm_auto": True,  # run AI analysis right after video analysis
    "tr_model": "",  # model for translation (empty = llm_model, DeepSeek by default)
}
SECRET_KEYS = ("gemini_api_key", "openai_api_key", "llm_api_key")
ENV_ALIASES = {"llm_api_key": ("LLM_API_KEY", "OPENCODE_API_KEY")}

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"


# ---------------------------------------------------------------- json utils
def jload(path: Path, default: Any = None) -> Any:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def jdump(path: Path, obj: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, path)


# ---------------------------------------------------------------- settings
def load_settings() -> dict:
    s = dict(DEFAULT_SETTINGS)
    s.update(jload(SETTINGS_FILE, {}) or {})
    for k in SECRET_KEYS:  # env vars fill in when the UI field is empty
        for name in ENV_ALIASES.get(k, (k.upper(),)):
            env = os.environ.get(name)
            if env and not s.get(k):
                s[k] = env
    return s


def save_settings(patch: dict) -> dict:
    cur = jload(SETTINGS_FILE, {}) or {}
    for k, v in patch.items():
        if k not in DEFAULT_SETTINGS:
            continue
        if k in SECRET_KEYS and isinstance(v, str) and v.startswith("••"):
            continue  # masked value echoed back from the UI: keep stored key
        cur[k] = v
    jdump(SETTINGS_FILE, cur)
    return load_settings()


def public_settings() -> dict:
    s = load_settings()
    for k in SECRET_KEYS:
        if s.get(k):
            s[k] = "••••" + s[k][-4:]
    return s


# ---------------------------------------------------------------- projects
_job_locks: dict[str, threading.RLock] = {}
_job_locks_guard = threading.Lock()


def _lock_for(jid: str) -> threading.RLock:
    with _job_locks_guard:
        return _job_locks.setdefault(jid, threading.RLock())


class Job:
    def __init__(self, jid: str):
        if not jid or "/" in jid or "\\" in jid or ".." in jid:
            raise ValueError("bad job id")
        self.id = jid
        self.dir = WORK / jid
        self.file = self.dir / "project.json"
        self.lock = _lock_for(jid)

    def exists(self) -> bool:
        return self.file.exists()

    def p(self, *parts: str) -> Path:
        return self.dir.joinpath(*parts)

    def rel(self, path: Path | str) -> str:
        return Path(path).resolve().relative_to(self.dir.resolve()).as_posix()

    def load(self) -> dict:
        with self.lock:
            return jload(self.file, {}) or {}

    def save(self, data: dict) -> None:
        with self.lock:
            data["updated"] = time.time()
            jdump(self.file, data)

    def mutate(self, fn: Callable[[dict], Any]) -> Any:
        """Load, apply fn(project), save — atomically w.r.t. other mutations."""
        with self.lock:
            data = self.load()
            out = fn(data)
            self.save(data)
            return out


def list_jobs() -> list[dict]:
    out = []
    for d in sorted(WORK.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        pj = jload(d / "project.json")
        if not pj:
            continue
        m = pj.get("meta", {})
        out.append({
            "id": d.name,
            "title": m.get("title") or pj.get("url"),
            "channel": m.get("channel"),
            "duration": m.get("duration"),
            "thumb": f"/ws/{d.name}/source/thumb.jpg" if (d / "source" / "thumb.jpg").exists() else None,
            "created": pj.get("created"),
            "stage": pj.get("stage"),
        })
    return out


# ---------------------------------------------------------------- tasks
class Cancelled(Exception):
    pass


class TaskCtx:
    def __init__(self, jid: str, name: str):
        self.jid = jid
        self.name = name
        self.state = "running"
        self.progress_value = 0.0
        self.message = ""
        self.logs: list[str] = []
        self.error: str | None = None
        self.started = time.time()
        self.ended: float | None = None
        self.cancel_flag = False
        self.result: Any = None

    def progress(self, frac: float, msg: str | None = None) -> None:
        self.progress_value = max(0.0, min(1.0, float(frac)))
        if msg:
            self.message = msg
        if self.cancel_flag:
            raise Cancelled()

    def log(self, msg: str) -> None:
        line = time.strftime("%H:%M:%S ") + str(msg)
        self.logs.append(line)
        del self.logs[:-300]
        self.message = str(msg)
        print(f"[{self.jid}:{self.name}] {msg}", flush=True)

    def check(self) -> None:
        if self.cancel_flag:
            raise Cancelled()

    def as_dict(self) -> dict:
        return {
            "name": self.name,
            "state": self.state,
            "progress": round(self.progress_value, 4),
            "message": self.message,
            "logs": self.logs[-40:],
            "error": self.error,
            "started": self.started,
            "ended": self.ended,
            "elapsed": round((self.ended or time.time()) - self.started, 1),
        }


TASKS: dict[str, TaskCtx] = {}
_tasks_guard = threading.Lock()


def start_task(jid: str, name: str, fn: Callable[[TaskCtx], Any]) -> TaskCtx:
    with _tasks_guard:
        cur = TASKS.get(jid)
        if cur and cur.state == "running":
            raise RuntimeError(f"Đang chạy tác vụ '{cur.name}', hãy đợi hoặc hủy trước.")
        ctx = TaskCtx(jid, name)
        TASKS[jid] = ctx

    def runner():
        try:
            ctx.result = fn(ctx)
            ctx.state = "done"
            ctx.progress_value = 1.0
            ctx.message = ctx.message or "Xong"
        except Cancelled:
            ctx.state = "cancelled"
            ctx.message = "Đã hủy"
        except Exception as e:  # noqa: BLE001 - surface every failure to the UI
            ctx.state = "error"
            ctx.error = f"{type(e).__name__}: {e}"
            ctx.logs.append(traceback.format_exc())
            print(traceback.format_exc(), flush=True)
        finally:
            ctx.ended = time.time()

    threading.Thread(target=runner, name=f"task-{jid}-{name}", daemon=True).start()
    return ctx


def task_status(jid: str) -> dict | None:
    t = TASKS.get(jid)
    return t.as_dict() if t else None


def cancel_task(jid: str) -> bool:
    t = TASKS.get(jid)
    if t and t.state == "running":
        t.cancel_flag = True
        return True
    return False


# ---------------------------------------------------------------- ffmpeg
def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    kw.setdefault("capture_output", True)
    r = subprocess.run(cmd, **kw)
    if r.returncode != 0:
        err = (r.stderr or b"")
        if isinstance(err, bytes):
            err = err.decode("utf-8", "replace")
        raise RuntimeError(f"{Path(cmd[0]).name} lỗi ({r.returncode}): {err[-1500:]}")
    return r


def probe_duration(path: Path) -> float:
    r = run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)])
    return float(r.stdout.decode().strip() or 0)
