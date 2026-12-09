"""Step 3 – redraw each shot: offline OpenCV looks, or AI image models (Gemini / OpenAI-compatible)."""
from __future__ import annotations

import base64
import time
from pathlib import Path

import cv2
import numpy as np
import requests

LOCAL_STYLES = {
    "cartoon": "Hoạt hình nét đậm",
    "watercolor": "Màu nước",
    "pencil": "Chì màu",
    "vintage": "Cổ điển sepia",
    "horror": "U tối kinh dị",
    "pop": "Màu rực pop-art",
    "ink": "Mực tàu đen trắng",
}

AI_STYLES = {
    "inkwash": "Vietnamese folk-horror ink-wash illustration, muted earth tones, rice-paper texture, soft brush strokes",
    "storybook": "cozy hand-painted 2D storybook illustration, warm lantern light, Mekong delta countryside, gouache texture",
    "anime": "moody anime background art, cinematic lighting, volumetric fog, detailed environment, cel-shaded characters",
    "puppet": "paper-cut shadow puppet theatre, layered silhouettes, candle glow, textured paper",
    "oil": "classical oil painting, visible brush strokes, chiaroscuro lighting, rich deep colors",
    "3d": "stylized 3D animated film look, soft global illumination, expressive characters, shallow depth of field",
    "lacquer": "Vietnamese lacquer painting (sơn mài) style, gold leaf highlights, deep red and black, eggshell texture",
}


# ------------------------------------------------------------ local looks
def _vignette(img: np.ndarray, strength: float) -> np.ndarray:
    h, w = img.shape[:2]
    y, x = np.ogrid[:h, :w]
    d = ((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2
    mask = np.clip(1 - strength * d, 0, 1)[..., None]
    return (img * mask).astype(np.uint8)


def _grain(img: np.ndarray, amount: float) -> np.ndarray:
    n = np.random.default_rng(0).normal(0, amount, img.shape[:2])[..., None]
    return np.clip(img.astype(np.float32) + n, 0, 255).astype(np.uint8)


def _edges(img: np.ndarray, block: int = 9, c: int = 4) -> np.ndarray:
    gray = cv2.medianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 7)
    return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, block, c)


def _quantize(img: np.ndarray, k: int = 12) -> np.ndarray:
    small = cv2.resize(img, (img.shape[1] // 4, img.shape[0] // 4), interpolation=cv2.INTER_AREA)
    data = small.reshape(-1, 3).astype(np.float32)
    _, labels, centers = cv2.kmeans(data, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0),
                                    2, cv2.KMEANS_PP_CENTERS)
    centers = centers.astype(np.uint8)
    # map full-res pixels to nearest centre via a 32-level LUT cube (fast)
    grid = np.stack(np.meshgrid(*[np.arange(4, 256, 8)] * 3, indexing="ij"), -1).reshape(-1, 3).astype(np.float32)
    nearest = np.argmin(((grid[:, None, :] - centers[None].astype(np.float32)) ** 2).sum(-1), axis=1)
    lut = centers[nearest].reshape(32, 32, 32, 3)
    q = (img // 8).astype(np.intp)
    return lut[q[..., 0], q[..., 1], q[..., 2]]


def local_style(img: np.ndarray, style: str, mirror: bool = False) -> np.ndarray:
    if mirror:
        img = cv2.flip(img, 1)
    if style == "cartoon":
        color = img
        for _ in range(4):
            color = cv2.bilateralFilter(color, 9, 60, 9)
        color = _quantize(color, 14)
        return cv2.bitwise_and(color, color, mask=_edges(img, 9, 5))
    if style == "watercolor":
        out = cv2.stylization(img, sigma_s=80, sigma_r=0.5)
        paper = cv2.GaussianBlur(np.random.default_rng(1).integers(225, 256, img.shape[:2], dtype=np.uint8), (0, 0), 2)
        out = (out.astype(np.float32) * (paper[..., None] / 255.0)).astype(np.uint8)
        return cv2.addWeighted(out, 0.92, np.full_like(out, 245), 0.08, 0)
    if style == "pencil":
        _, colored = cv2.pencilSketch(img, sigma_s=60, sigma_r=0.07, shade_factor=0.04)
        return colored
    if style == "ink":
        gray, _ = cv2.pencilSketch(img, sigma_s=50, sigma_r=0.08, shade_factor=0.03)
        dark = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        out = cv2.min(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.add(dark, 70))
        tint = np.array([200, 225, 240], np.float32) / 255
        return _grain((out * tint).astype(np.uint8), 5)
    if style == "vintage":
        k = np.array([[0.272, 0.534, 0.131], [0.349, 0.686, 0.168], [0.393, 0.769, 0.189]])
        out = cv2.transform(img, k)
        return _grain(_vignette(np.clip(out, 0, 255).astype(np.uint8), 0.45), 9)
    if style == "horror":
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[..., 1] *= 0.35
        hsv[..., 2] = np.clip((hsv[..., 2] - 20) * 0.85, 0, 255)
        out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        out[..., 0] *= 1.12  # cold blue-green shadows
        out[..., 1] *= 1.04
        out[..., 2] *= 0.88
        return _grain(_vignette(np.clip(out, 0, 255).astype(np.uint8), 0.75), 12)
    if style == "pop":
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[..., 1] = np.clip(hsv[..., 1] * 1.7, 0, 255)
        out = _quantize(cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR), 8)
        e = cv2.erode(255 - _edges(img, 11, 6), np.ones((2, 2), np.uint8))
        out[e > 0] = (20, 20, 20)
        return out
    return img


# ------------------------------------------------------------ prompts
def build_prompt(style_text: str, scene_text: str, use_ref: bool, extra: str = "", scene_en: str | None = None) -> str:
    scene = (scene_text or "").strip()[:400]
    if scene_en:  # storyboard description written by the analysis LLM (consistent character looks)
        ctx = f" Scene: {scene_en.strip()[:900]}"
    else:
        ctx = f' Scene context (Vietnamese narration): "{scene}".' if scene else ""
    tail = " No text, no letters, no subtitles, no captions, no watermark, no logo. Wide 16:9 frame."
    if use_ref:
        return (f"Redraw this image as {style_text}. Keep the same composition, camera angle, setting, "
                f"number of characters and their poses, but completely change the art style.{ctx} {extra}{tail}")
    return (f"{style_text}. An illustration for this moment of a Vietnamese folk story.{ctx} "
            f"Cinematic composition. {extra}{tail}")


# ------------------------------------------------------------ AI providers
def _retry(fn, tries=4):
    last = None
    for i in range(tries):
        try:
            return fn()
        except RuntimeError as e:
            last = e
            msg = str(e)
            if any(code in msg for code in ("429", "500", "502", "503", "504", "timeout")):
                time.sleep(5 * (i + 1))
                continue
            raise
    raise last


def gemini_image(prompt: str, ref_jpg: bytes | None, key: str, model: str) -> bytes:
    if not key:
        raise RuntimeError("Chưa nhập Gemini API key trong Cài đặt")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    parts: list[dict] = [{"text": prompt}]
    if ref_jpg:
        parts.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(ref_jpg).decode()}})
    body = {"contents": [{"parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9"}}}

    def call():
        try:
            r = requests.post(url, headers={"x-goog-api-key": key}, json=body, timeout=240)
        except requests.RequestException as e:
            raise RuntimeError(f"timeout/network: {e}") from e
        if not r.ok:
            raise RuntimeError(f"Gemini {r.status_code}: {r.text[:400]}")
        for cand in r.json().get("candidates", []):
            for part in cand.get("content", {}).get("parts", []):
                data = part.get("inlineData") or part.get("inline_data")
                if data and data.get("data"):
                    return base64.b64decode(data["data"])
        raise RuntimeError(f"Gemini không trả ảnh: {r.text[:300]}")

    return _retry(call)


def openai_image(prompt: str, ref_png: bytes | None, key: str, base_url: str, model: str) -> bytes:
    if not key:
        raise RuntimeError("Chưa nhập OpenAI API key trong Cài đặt")
    base = base_url.rstrip("/")
    headers = {"Authorization": f"Bearer {key}"}

    def call():
        try:
            if ref_png:
                r = requests.post(f"{base}/images/edits", headers=headers, timeout=300,
                                  files={"image": ("frame.png", ref_png, "image/png")},
                                  data={"model": model, "prompt": prompt, "size": "1536x1024", "n": "1"})
            else:
                r = requests.post(f"{base}/images/generations", headers=headers, timeout=300,
                                  json={"model": model, "prompt": prompt, "size": "1536x1024", "n": 1})
        except requests.RequestException as e:
            raise RuntimeError(f"timeout/network: {e}") from e
        if not r.ok:
            raise RuntimeError(f"OpenAI {r.status_code}: {r.text[:400]}")
        d = r.json()["data"][0]
        if d.get("b64_json"):
            return base64.b64decode(d["b64_json"])
        return requests.get(d["url"], timeout=120).content

    return _retry(call)


def fit_169(data: bytes | np.ndarray, width: int = 1920) -> np.ndarray:
    img = data if isinstance(data, np.ndarray) else cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise RuntimeError("Ảnh trả về không hợp lệ")
    h, w = img.shape[:2]
    H = int(width * 9 / 16)
    s = max(width / w, H / h)
    img = cv2.resize(img, (int(w * s + 0.5), int(h * s + 0.5)), interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
    y0, x0 = (img.shape[0] - H) // 2, (img.shape[1] - width) // 2
    return img[y0:y0 + H, x0:x0 + width]


def restyle_one(src: Path, provider: str, style: str, prompt: str, settings: dict,
                use_ref: bool = True, mirror: bool = False) -> np.ndarray:
    img = cv2.imread(str(src))
    if img is None:
        raise RuntimeError(f"Không đọc được {src}")
    if provider == "local":
        return fit_169(local_style(img, style, mirror))
    if mirror:
        img = cv2.flip(img, 1)
    if provider == "gemini":
        ref = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tobytes() if use_ref else None
        return fit_169(gemini_image(prompt, ref, settings.get("gemini_api_key", ""), settings.get("gemini_model")))
    if provider == "openai":
        ref = cv2.imencode(".png", img)[1].tobytes() if use_ref else None
        return fit_169(openai_image(prompt, ref, settings.get("openai_api_key", ""),
                                    settings.get("openai_base_url"), settings.get("openai_model")))
    raise RuntimeError(f"Provider không hỗ trợ: {provider}")
