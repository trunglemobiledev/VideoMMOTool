"""OpenAI-compatible chat client tuned for OpenCode Go (default model deepseek-v4.1-flash).

- Sends its own User-Agent and a stable x-opencode-session per project (OpenCode uses it
  for routing and prompt caching).
- structured(): asks for JSON via response_format=json_schema, falls back to a function
  tool call, then to plain JSON in the reply; remembers which mode the endpoint accepts.
- Retries 429/5xx with back-off, tracks tokens, cost and Go allowance.
"""
from __future__ import annotations

import base64
import json
import re
import threading
import time
import uuid
from collections import OrderedDict
from pathlib import Path

import requests

UA = "VideoMMO-Studio/1.0"
DEFAULT_BASE = "https://opencode.ai/inference/go/openai/v1"
DEFAULT_MODEL = "deepseek-v4.1-flash"


class LLMError(RuntimeError):
    def __init__(self, msg: str, status: int | None = None):
        super().__init__(msg)
        self.status = status


def parse_json(text: str):
    t = (text or "").strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t, flags=re.S)
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        pass
    a, b = t.find("{"), t.rfind("}")
    if a < 0 or b <= a:
        raise ValueError("không thấy JSON trong câu trả lời")
    chunk = re.sub(r",\s*([}\]])", r"\1", t[a:b + 1])  # trailing commas
    return json.loads(chunk)


_IMG_CACHE: "OrderedDict[tuple, str]" = OrderedDict()
_IMG_LOCK = threading.Lock()


def image_url(path: Path | str, max_side: int = 512, quality: int = 78) -> str:
    """Small JPEG data URL of an image for vision models. Cached per (file, mtime, size) so a
    keyframe sent in several requests (story, shot prompts, scene direction, HTML remake) is
    decoded and encoded only once; large frames are decoded at half resolution."""
    import cv2
    p = Path(path)
    st = p.stat()
    key = (str(p), st.st_mtime_ns, st.st_size, max_side, quality)
    with _IMG_LOCK:
        hit = _IMG_CACHE.get(key)
        if hit:
            _IMG_CACHE.move_to_end(key)
            return hit
    img = cv2.imread(str(p), cv2.IMREAD_REDUCED_COLOR_2)
    if img is None or max(img.shape[:2]) < max_side:
        img = cv2.imread(str(p))
    if img is None:
        raise ValueError(f"không đọc được ảnh {p.name}")
    h, w = img.shape[:2]
    s = min(1.0, max_side / max(h, w))
    if s < 1:
        img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    data = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, quality])[1].tobytes()
    url = "data:image/jpeg;base64," + base64.b64encode(data).decode()
    with _IMG_LOCK:
        _IMG_CACHE[key] = url
        while len(_IMG_CACHE) > 400:
            _IMG_CACHE.popitem(last=False)
    return url


def image_part(path: Path | str, max_side: int = 512) -> dict:
    """Image content part (OpenAI chat format) for vision models."""
    return {"type": "image_url", "image_url": {"url": image_url(path, max_side)}}


class LLM:
    _modes: dict[tuple, str] = {}  # (base, model) -> working structured mode
    _no_vision: set[tuple] = set()

    def __init__(self, settings: dict, session: str | None = None, log=print):
        base = (settings.get("llm_base_url") or DEFAULT_BASE).strip().rstrip("/")
        if base.endswith("/chat/completions"):
            base = base[: -len("/chat/completions")]
        self.base = base
        self.key = (settings.get("llm_api_key") or "").strip()
        self.model = (settings.get("llm_model") or DEFAULT_MODEL).strip()
        self.session = session or str(uuid.uuid4())
        self.log = log
        self.drop: set[str] = set()
        self.usage = {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "cost": 0.0,
                      "list_cost": 0.0, "allowance": 0.0}
        self._lock = threading.Lock()
        if not self.key:
            raise LLMError("Chưa nhập API key cho AI phân tích (Cài đặt → AI phân tích).")

    @property
    def vision(self) -> bool:
        return (self.base, self.model) not in LLM._no_vision

    # ------------------------------------------------------------ transport
    def _post(self, body: dict, timeout: int = 600) -> dict:
        headers = {
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": UA,
            "x-opencode-session": self.session,
        }
        last: Exception | None = None
        for attempt in range(6):
            payload = {k: v for k, v in body.items() if k not in self.drop}
            try:
                r = requests.post(self.base + "/chat/completions", headers=headers, timeout=timeout,
                                  data=json.dumps(payload, ensure_ascii=False).encode("utf-8"))
            except requests.RequestException as e:
                last = LLMError(f"Mạng/timeout khi gọi AI: {e}")
                time.sleep(4 * (attempt + 1))
                continue
            if r.status_code in (408, 409, 425, 429, 500, 502, 503, 504, 529):
                last = LLMError(f"AI tạm lỗi {r.status_code}: {r.text[:200]}", r.status_code)
                try:
                    wait = float(r.headers.get("retry-after") or 0)
                except ValueError:
                    wait = 0
                time.sleep(min(max(wait, 5 * (attempt + 1)), 60))
                continue
            if r.status_code == 400:
                low = r.text.lower()
                dropped = False
                for p in ("reasoning_effort", "temperature", "max_tokens"):
                    if p in payload and p.replace("_", " ") in low.replace("_", " "):
                        self.drop.add(p)
                        dropped = True
                if dropped:
                    continue
            if not r.ok:
                raise LLMError(self._explain(r), r.status_code)
            try:
                data = r.json()
            except ValueError:
                raise LLMError(f"AI trả về dữ liệu không phải JSON: {r.text[:200]}")
            self._account(data)
            return data
        raise last or LLMError("AI không phản hồi")

    def _explain(self, r: requests.Response) -> str:
        t = r.text[:400]
        if r.status_code == 401:
            return "API key không hợp lệ hoặc hết hạn (401)."
        if r.status_code == 402:
            return f"Hết hạn mức/thiếu credit trên OpenCode (402): {t}"
        if r.status_code == 403:
            return (f"Không được dùng model {self.model} (403). Với DeepSeek trên OpenCode Go, chủ workspace cần vào "
                    f"Settings › Privacy và chọn Regions → Global. Chi tiết: {t}")
        if r.status_code == 404:
            return f"Sai Base URL hoặc tên model (404): {t}"
        return f"AI lỗi {r.status_code}: {t}"

    def _account(self, data: dict) -> None:
        u = data.get("usage") or {}
        oc = u.get("opencode") or {}
        with self._lock:
            self.usage["calls"] += 1
            self.usage["prompt_tokens"] += int(u.get("prompt_tokens") or 0)
            self.usage["completion_tokens"] += int(u.get("completion_tokens") or 0)
            for k, v in (("cost", u.get("cost")), ("list_cost", oc.get("list_cost")), ("allowance", oc.get("allowance"))):
                try:
                    self.usage[k] += float(v or 0)
                except (TypeError, ValueError):
                    pass

    # ------------------------------------------------------------ api
    def chat(self, messages: list[dict], effort: str | None = "low", temperature: float | None = 0.3,
             **extra) -> dict:
        body = {"model": self.model, "messages": messages, **extra}
        if effort:
            body["reasoning_effort"] = effort
        if temperature is not None:
            body["temperature"] = temperature
        data = self._post(body)
        try:
            return data["choices"][0]["message"]
        except (KeyError, IndexError):
            raise LLMError(f"AI trả về rỗng: {json.dumps(data)[:300]}")

    def ping(self) -> str:
        msg = self.chat([{"role": "user", "content": "Trả lời đúng một từ: OK"}], effort="low", temperature=0)
        return (msg.get("content") or "").strip()

    def structured(self, messages: list[dict], name: str, schema: dict, description: str = "",
                   effort: str = "low", temperature: float = 0.3, check=None) -> dict:
        """Return a dict matching `schema`. `check(obj)` may raise ValueError to force a retry."""
        key = (self.base, self.model)
        order = ["json_schema", "tool", "text"]
        if key in LLM._modes:
            order.remove(LLM._modes[key])
            order.insert(0, LLM._modes[key])
        errors = []
        for mode in order:
            for attempt in range(2):
                try:
                    obj = self._structured_once(mode, messages, name, schema, description, effort, temperature)
                    if check:
                        check(obj)
                    LLM._modes[key] = mode
                    return obj
                except LLMError as e:
                    if e.status == 400 and self._is_image_error(str(e)) and self.vision:
                        LLM._no_vision.add(key)
                        messages = strip_images(messages)
                        self.log("Model không nhận ảnh → chuyển sang chỉ dùng chữ")
                        continue
                    if e.status not in (400, 422):
                        raise
                    errors.append(f"{mode}: {e}")
                    break  # endpoint rejects this mode → next mode
                except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
                    errors.append(f"{mode}: {e}")
                    continue  # malformed output → retry same mode once
        raise LLMError("AI không trả kết quả đúng định dạng. " + " | ".join(errors)[-600:])

    @staticmethod
    def _is_image_error(msg: str) -> bool:
        m = msg.lower()
        return "image" in m and any(w in m for w in ("support", "invalid", "not allowed", "modalit"))

    def _structured_once(self, mode, messages, name, schema, description, effort, temperature) -> dict:
        if mode == "json_schema":
            msg = self.chat(messages, effort, temperature,
                            response_format={"type": "json_schema",
                                             "json_schema": {"name": name, "schema": schema, "strict": False}})
            return parse_json(msg.get("content") or "")
        if mode == "tool":
            tools = [{"type": "function", "function": {"name": name, "description": description or name,
                                                       "parameters": schema}}]
            msgs = messages + [{"role": "user", "content": f"Gọi hàm {name} với kết quả đầy đủ."}]
            msg = self.chat(msgs, effort, temperature, tools=tools, tool_choice="auto")
            calls = msg.get("tool_calls") or []
            for c in calls:
                if c.get("function", {}).get("name") == name:
                    args = c["function"].get("arguments") or "{}"
                    return args if isinstance(args, dict) else parse_json(args)
            if msg.get("content"):
                return parse_json(msg["content"])
            raise ValueError("AI không gọi hàm")
        msgs = messages + [{"role": "user", "content": "Chỉ trả về MỘT đối tượng JSON hợp lệ theo schema sau, "
                                                       "không giải thích:\n" + json.dumps(schema, ensure_ascii=False)}]
        msg = self.chat(msgs, effort, temperature)
        return parse_json(msg.get("content") or "")


def strip_images(messages: list[dict]) -> list[dict]:
    out = []
    for m in messages:
        c = m.get("content")
        if isinstance(c, list):
            c = [p for p in c if p.get("type") != "image_url"]
            if all(p.get("type") == "text" for p in c):
                c = "\n".join(p["text"] for p in c)
        out.append({**m, "content": c})
    return out
