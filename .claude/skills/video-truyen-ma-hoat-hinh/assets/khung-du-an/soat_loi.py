"""Nghe lại lời đọc bằng Whisper, so từng đoạn (cả đoạn, không chỉ câu đầu). argv: phần i / n"""
import json, sys, re, difflib, torch, numpy as np, soundfile as sf, librosa
from transformers import pipeline
i, n = int(sys.argv[1]), int(sys.argv[2]); torch.set_num_threads(5)
tl = json.load(open(".build/timeline.json", encoding="utf-8")); x, sr = sf.read(".build/narration.wav", dtype="float32")
asr = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device=-1)
norm = lambda s: re.sub(r"[^\w\s]", "", s.lower()).split()
out = []
for g in tl["segments"][i::n]:
    # gom câu thành khúc <= 27 s
    cur = []; parts = []
    for s in g["sentences"]:
        if cur and s["end"] - cur[0]["start"] > 27: parts.append(cur); cur = []
        cur.append(s)
    parts.append(cur); hyp = ""
    for p in parts:
        y = librosa.resample(x[int(p[0]["start"]*sr):int((p[-1]["end"]+.1)*sr)], orig_sr=sr, target_sr=16000)
        hyp += " " + asr({"raw": y, "sampling_rate": 16000}, generate_kwargs={"language": "vi", "task": "transcribe"})["text"]
    a, b = norm(g["text"]), norm(hyp); m = difflib.SequenceMatcher(None, a, b, autojunk=False)
    if m.ratio() < .6:  # Whisper hay bịa khi khúc quá ngắn hoặc không có khoảng lặng: đệm lặng, nghe từng câu
        L = np.zeros(8000, "float32"); hyp = " ".join(asr({"raw": np.concatenate([L, librosa.resample(x[int(s["start"]*sr):int((s["end"]+.08)*sr)], orig_sr=sr, target_sr=16000), L]), "sampling_rate": 16000}, generate_kwargs={"language": "vi", "task": "transcribe"})["text"] for s in g["sentences"])
        b2 = norm(hyp); m2 = difflib.SequenceMatcher(None, a, b2, autojunk=False)
        if m2.ratio() > m.ratio(): b, m = b2, m2
    diff = [f"{' '.join(a[p:q])} -> {' '.join(b[r:s])}" for t, p, q, r, s in m.get_opcodes() if t != "equal"]
    out.append({"id": g["id"], "ratio": round(m.ratio(), 3), "diff": diff})
    print(g["id"], round(m.ratio(), 3), diff, flush=True)
json.dump(out, open(f".build/asr_{i}.json", "w", encoding="utf-8"), ensure_ascii=False)
