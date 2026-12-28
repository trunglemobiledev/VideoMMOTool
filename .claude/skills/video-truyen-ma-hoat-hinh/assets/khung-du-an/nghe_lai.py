# -*- coding: utf-8 -*-
"""Nghe riêng từng câu của vài đoạn (Whisper, có đệm lặng) khi soat_loi báo lệch. argv: số đoạn, vd 51 42"""
import json, sys, numpy as np, soundfile as sf, librosa, torch
from transformers import pipeline
torch.set_num_threads(6); a = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device=-1)
x, sr = sf.read(".build/narration.wav", dtype="float32"); L = np.zeros(sr // 2, "float32"); g = json.load(open(".build/timeline.json", encoding="utf-8"))["segments"]
for k in map(int, sys.argv[1:]):
    s = next(q for q in g if q["id"] == k)["sentences"]
    for u in [(q["start"], q["end"], q["text"]) for q in s]:
        y = np.concatenate([L, x[int((u[0] - .05) * sr):int((u[1] + .1) * sr)], L])
        print(k, u[2], "=>", a({"raw": librosa.resample(y, orig_sr=sr, target_sr=16000), "sampling_rate": 16000}, generate_kwargs={"language": "vi", "task": "transcribe"})["text"], flush=True)
