"""Nghe lại lời Piper bằng Whisper (GPU nếu có) rồi chỉ ra chữ bị đọc lệch so với kịch bản."""
from __future__ import annotations

import difflib
import re
import unicodedata

import numpy as np

MODEL = "openai/whisper-large-v3-turbo"


def _tu(s): return re.findall(r"\w+", unicodedata.normalize("NFC", s).lower())


def nghe(cau, chuan_hoa, sr):
    """cau: [(giây bắt đầu, lời đã chuẩn hoá, sóng âm)]. In các chỗ nghe lệch, trả về số chỗ lệch."""
    import torch
    from scipy.signal import resample_poly
    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    dv = "cuda" if torch.cuda.is_available() and torch.cuda.mem_get_info()[0] > 4.5e9 else "cpu"  # card đang bận thì chạy CPU còn hơn tràn bộ nhớ
    # float32: card T1000 / GTX 16 chạy float16 ra toàn NaN
    pr, m = WhisperProcessor.from_pretrained(MODEL), WhisperForConditionalGeneration.from_pretrained(MODEL, dtype=torch.float32).to(dv).eval()
    lo, cur, d = [], [], 0.0  # gom câu thành khúc dưới 25 giây: đủ ngữ cảnh mà ít lượt chạy
    for c in cau:
        n = len(c[2]) / sr + .35
        if cur and d + n > 25: lo.append(cur); cur, d = [], 0.0
        cur.append(c); d += n
    lo.append(cur); tong = lech = 0; print(f"Whisper chạy trên {dv}, {len(lo)} khúc", flush=True)
    for q in lo:
        x = resample_poly(np.concatenate([np.concatenate([a, np.zeros(int(.35 * sr))]) for _, _, a in q]), 16000, sr); f = pr(x, sampling_rate=16000, return_tensors="pt", return_attention_mask=True)
        with torch.inference_mode(): o = m.generate(f.input_features.to(dv, torch.float32), attention_mask=f.attention_mask.to(dv), language="vi", task="transcribe", max_new_tokens=300)
        a, cu = [], []
        for t, loi, _ in q: w = _tu(loi); a += w; cu += [t] * len(w)
        b = _tu(chuan_hoa(pr.batch_decode(o, skip_special_tokens=True)[0])); tong += len(a)
        for op, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op == "equal" or "".join(a[i:j]) == "".join(b[k:l]): continue
            lech += 1; t = cu[min(i, len(cu) - 1)]; print(f"  {int(t // 60)}:{t % 60:04.1f}  viết: {' '.join(a[max(0, i - 2):j + 2])!r:<44} nghe ra: {' '.join(b[max(0, k - 2):l + 2])!r}", flush=True)
    print(f"{len(cau)} câu, {tong} chữ, {lech} chỗ lệch. Tên riêng và chữ cùng âm (dì/gì, xôi/sôi) hay lệch do Whisper viết khác, không phải đọc sai."); return lech
