"""Standalone OmniVoice worker for a GPU machine or Google Colab.

    pip install omnivoice fastapi uvicorn soundfile
    python omnivoice_server.py --port 8001          # then expose it (cloudflared / ngrok)

In VideoMMO Studio → Cài đặt → "OmniVoice URL" paste the public URL.
Self-contained on purpose: copy just this file to the GPU box.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import tempfile
import threading

import soundfile as sf
import torch
from fastapi import Body, FastAPI, HTTPException
from fastapi.responses import Response
from omnivoice import OmniVoice
from omnivoice.models.omnivoice import OmniVoiceGenerationConfig

app = FastAPI(title="OmniVoice worker")
MODEL = None
PROMPTS: dict[str, object] = {}
LOCK = threading.Lock()


@app.get("/health")
def health():
    return {"ok": MODEL is not None, "device": str(next(MODEL.parameters()).device) if MODEL else None}


@app.post("/tts")
def tts(body: dict = Body(...)):
    text = (body.get("text") or "").strip()
    if not text:
        raise HTTPException(400, "text required")
    kw = {"text": text, "language": body.get("language") or None,
          "generation_config": OmniVoiceGenerationConfig(num_step=int(body.get("num_step") or 32))}
    if body.get("ref_audio_b64"):
        raw = base64.b64decode(body["ref_audio_b64"])
        key = hashlib.sha1(raw + (body.get("ref_text") or "").encode()).hexdigest()
        if key not in PROMPTS:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                f.write(raw)
            PROMPTS[key] = MODEL.create_voice_clone_prompt(ref_audio=f.name, ref_text=body.get("ref_text") or None)
        kw["voice_clone_prompt"] = PROMPTS[key]
    elif body.get("instruct"):
        kw["instruct"] = body["instruct"]
    if body.get("duration"):
        kw["duration"] = float(body["duration"])
    elif body.get("speed") and abs(float(body["speed"]) - 1) > 1e-3:
        kw["speed"] = float(body["speed"])
    with LOCK:
        audio = MODEL.generate(**kw)[0]
    buf = io.BytesIO()
    sf.write(buf, audio, 24000, format="WAV", subtype="PCM_16")
    return Response(buf.getvalue(), media_type="audio/wav")


def main():
    global MODEL
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="k2-fsa/OmniVoice")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8001)
    a = ap.parse_args()
    dev = "cuda:0" if torch.cuda.is_available() else "cpu"
    MODEL = OmniVoice.from_pretrained(a.model, device_map=dev,
                                      dtype=torch.float16 if dev.startswith("cuda") else torch.float32)
    import uvicorn
    print(f"OmniVoice worker on {dev} → http://{a.host}:{a.port}", flush=True)
    uvicorn.run(app, host=a.host, port=a.port)


if __name__ == "__main__":
    main()
