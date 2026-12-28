# Giọng đọc Piper tiếng Thái cho truyện ma hoạt hình (kênh ร้อยผีราตรี)

Engine: `piper-tts 1.9.2` + `onnxruntime` (CPU) trong `D:\AI\VideoMMO\.venv`.
Model: `D:\AI\VideoMMO\data\piper-th\` (`voices.json`). Script mặc định tìm ở đó; có thể truyền
`--voices-dir`.

> **Giấy phép — đọc trước khi phát hành:** **cả 6 giọng đều là CC BY-NC (phi thương mại)**.
> - `tsync2` (Piper chính thức, `rhasspy/piper-voices`) — CC BY-NC-SA 3.0, corpus NECTEC TSync2.
> - 4 giọng `mms_*` (`tranhuyluyen/piper-voices-thai`, chuyển định dạng từ VIZINTZOR/MMS-TTS-THAI-*)
>   — CC BY-NC 4.0; README tác giả ghi các bản này được fine-tune từ tiếng ghi âm của Play.ht.
> Bật kiếm tiền YouTube bị xem là dùng thương mại → phải báo người dùng trước khi dùng. Chưa có giọng
> Piper tiếng Thái nào giấy phép thương mại.

## 1. Dàn giọng đã đo (cùng đoạn mở màn truyện ma ~330 ký tự; Whisper `large-v3-turbo`, `language="th"`)

| Tên trong `voices.json` | File (data/piper-th) | Giới tính | f0 | sr | Kiểu phoneme | `length_scale` | Whisper khớp | Vai |
|---|---|---|---|---|---|---|---|---|
| **`mms_male_narrator`** | `th_TH-mms_male_narrator-medium.onnx` | nam | 127 Hz | 16 kHz | `text` (từng ký tự) | **1,05** | 0,75 → ~0,83 (*) | **Narrator chính mặc định** |
| **`tsync2`** | `th_TH-tsync2-medium.onnx` | nữ | 243 Hz | 22,05 kHz | `thai` (Piper tự đọc âm) | **0,95** (nữ trung niên) / **1,08-1,15** (bà, ยาย) | **0,97/câu** | Nhân chứng nữ, bà, và là ứng viên narrator nếu muốn đọc thật rõ |
| `mms_male` | `th_TH-mms_male-medium.onnx` | nam | 118 Hz | 22,05 kHz | `text` | 1,0 | 0,52 | Nam dự phòng (câu ngắn của nhân vật phụ) |
| `mms_male_v2` | `th_TH-mms_male_v2-medium.onnx` | nam | 118 Hz | 16 kHz | `text` | 1,0 | 0,42 | Không khuyên dùng |
| `mms_female` | `th_TH-mms_female-medium.onnx` | nữ | 220 Hz | 22,05 kHz | `text` | 1,0 | 0,48 | Nữ dự phòng (khi cần giọng nữ thứ hai) |
| `mms_female_v1` | `th_TH-mms_female_v1-medium.onnx` | nữ | 216 Hz | 16 kHz | `text` | 1,0 | 0,53 | Nữ dự phòng thứ hai |

(*) Với 4 giọng MMS (kiểu `text`): **hạ `noise_scale` = 0,4 và `noise_w_scale` = 0,5** (mặc định trong
file `.onnx.json` là 0,667 / 0,8) giúp đọc rõ hơn hẳn: đo trên 7 câu khó, trung bình Whisper khớp
0,77 → 0,83. Hai tham số này nằm trong `data/piper-th/voices.json`, có thể ghi đè ngay trong `voices`
của `script.json` (vd `{"voice": "mms_male", "length_scale": 1.0, "noise_scale": 0.4, "noise_w": 0.5}` —
khoá `noise_w` trong script.json tương ứng `noise_w_scale`). `tsync2` không cần đổi noise (đã ~0,97).

- `tsync2` khớp 0,93–1,00 cho mọi câu tiếng Thái tự nhiên, tự đọc số (`12` → สิบสอง) và `ๆ` đúng
  bằng bộ đọc âm TLTK + `unicode-rbnf` của Piper — nhưng vẫn khai triển số kiểu Thái cho đồng nhất,
  và đọc chậm hơn nam MMS (khi nói 3,2–3,5 âm tiết/s so với 4,2–4,4).
- Giọng MMS (kiểu `text`, vocab 71 ký tự): **không có `ๆ` và hầu hết chữ số** (chỉ 0,1,2,4) → script
  tự khai triển `ๆ` và số trước khi đọc; ký tự ngoài vocab bị bỏ (script in cảnh báo `! doan ...`).
  `mms_*` cũng bỏ `?` `!` (không có trong vocab) — dấu câu vẫn còn trong phụ đề.
- Không có giọng nam/nữ trầm kiểu bản Việt: muốn vai bà già thì dùng `tsync2` tăng `length_scale`
  (1,08–1,15). Muốn đổi chất giọng nam thì chỉ còn `mms_male` (kém rõ hơn narrator).

## 2. Bảng gán vai (mặc định)

| Vai | Giọng | length_scale | Ghi chú |
|---|---|---|---|
| `narrator` (mở đầu, dẫn truyện, nhân chứng nam, lật mặt, CTA, cảm ơn) | `mms_male_narrator` | 1,05 | ~4,3 âm tiết/s khi nói |
| `pa_nuan` / `co_…` (nữ trung niên) | `tsync2` | 0,95 | ~3,4 âm tiết/s |
| `yai` / `ba_…` (bà, ยาย lớn tuổi) | `tsync2` | 1,08–1,15 | ~3,2 âm tiết/s |
| `narrator_nu` (nếu chọn nữ làm narrator) | `tsync2` | 0,95 | Thay hẳn narrator nam; nhân chứng nam có thể dùng `mms_male_narrator` |
| `nhan_chung_nam_phu` (tuỳ chọn) | `mms_male` | 1,0 | Câu thoại ngắn, phụ |

- Xen giọng như bản gốc: mở đầu/dẫn truyện/nhân chứng nam → narrator; chương nhân chứng nữ → đổi hẳn
  `tsync2`; chương bà → `tsync2` chậm; narrator hỏi/trả lời bằng giọng nam (`mms_male_narrator`).
- Lời thoại trong truyện: ai đang kể thì giọng đó đọc luôn (không lồng tiếng riêng).

## 3. Cách sinh lời đọc + timeline

```bash
PY=.venv/Scripts/python.exe
S=.claude/skills/video-truyen-ma-thai
$PY -X utf8 $S/scripts/piper_timeline.py workspace/ten-video/script.json -o workspace/ten-video/.build
```

Sản phẩm trong `.build/`: `clips/segXXXX_sYY.wav` (22.050 Hz mono — mọi giọng 16 kHz được `resample_poly`
về 22.050 Hz), `narration.wav`, `timeline.json`:
`total_duration`, `chapters[{title,start}]`, `segments[{id,speaker,voice,text,start,end,dur,chars,
syl,label?,quotes?,sentences[{text,spoken,start,end,dur,clip,syl}]}]`, `counts{syllables,…}`,
`syl_per_sec`, `syl_per_sec_speaking{speaker:…}`, `speech_ratio`. `cache/` theo (model, length_scale,
noise, câu): sửa câu nào chỉ câu đó sinh lại (`--no-cache` nếu đổi model).
Tuỳ chọn: `--only 0,1,5`, `--max-chars 58`, `--voices-dir`, `--no-cache`.

Canh tốc độ: tốc độ ≈ tỉ lệ nghịch với `length_scale` (không hoàn toàn tuyến tính). Muốn chậm
5–8 % thì tăng `length_scale` 0,06–0,10 cho riêng vai/đoạn đó (vd `tsync2` 0,95 → 1,03 cho đoạn dọa).
Đo lại: `timeline.json["syl_per_sec_speaking"]`.

## 4. Khoảng lặng (đo trên bản Thái 97 s)

- Hết câu (xuống dòng hoặc `. ! ?`): **0,32 s** (`sentence_silence`).
- Hết vế giữa câu (ngắt bằng khoảng trắng — tiếng Thái viết liền): **0,2 s** (`clause_silence`).
- Hết đoạn kể: **0,55 s** (`paragraph_silence`), cuối đoạn gây sốc/chuyển chương `"pause": 0.8-1.2`.
- Tổng thể lời đọc chiếm ~80–92 % thời lượng ở tiếng Thái (khoảng lặng ngắn hơn bản Việt).

## 5. Viết text cho Piper Thái đọc chuẩn

- **Không có dấu chấm câu như tiếng Việt:** ngắt vế bằng khoảng trắng, xuống dòng khi đổi câu/cảnh.
  `thai_text.split_sentences()` gom các vế ≤ 58 ký tự hiển thị thành một câu đọc (nghỉ `sentence_silence`
  khi hết dòng/`. ! ?`, `clause_silence` giữa các vế).
- **Số viết bằng chữ Thái** trong kịch bản cho chắc (script vẫn tự đổi chữ số Ả Rập/เลขไทย → chữ Thái
  bằng `unicode_rbnf`: `12` → `สิบสอง`, `2526` → `สองพันห้าร้อยยี่สิบหก`, `3.5` → `สามจุดห้า`,
  `50%` → `ห้าสิบเปอร์เซ็นต์`). Năm ghi **พ.ศ.** (dương lịch + 543); `พ.ศ. 2526` đọc thành
  `ปี พ.ศ. สองพันห้าร้อยยี่สิบหก` — nếu nghe lạ, viết `ปีสองพันห้าร้อยยี่สิบหก` (bỏ chữ viết tắt).
- **`ๆ` (mai yamok):** script tự khai triển `ช้าๆ` → `ช้าช้า`, `เด็ก ๆ` → `เด็กเด็ก` (lặp đúng từ cuối
  phía trước bằng bộ tách từ PyThaiNLP) cho cả giọng MMS lẫn tsync2.
- **Không để chữ Latin trong lời đọc** (tên kênh, email, URL, hashtag, `VDO`, `OK`…): giọng Thái bỏ
  qua hoặc đọc sai; script in cảnh báo `! doan N: co chu Latin (...)` khi sinh giọng. Viết tên kênh
  bằng chữ Thái (`ร้อยผีราตรี`); email/URL chỉ để trên hình + mô tả. Không gạch nối tách âm tiết kiểu
  tiếng Việt.
- **Ký hiệu:** script tự bỏ `" " “ ” ( ) [ ] % & / \ = + * # _ ~ ^ | < > @ … — –`; `ๆ` và số được
  khai triển; `ฯ` (paiyannoi) bị bỏ. Không emoji, không markdown, không `[cười]`.
- **Câu quá ngắn** (1-2 từ) dễ bị nuốt: thêm trợ từ (`ผมวิ่งออกไปเลย`).
- Chia đoạn 2-5 câu (~200-450 ký tự) để dễ sửa và đặt `pause` riêng.
- Thử nhanh vài đoạn: `--only 0,3,7` rồi nghe.

## 6. Soát lỗi giọng đọc (bắt buộc trước khi dựng hình)

Whisper đã có cache trong máy (`openai/whisper-large-v3-turbo`, CPU). Chấm từng câu trong `timeline.json`,
khớp bình quân mong đợi: **`tsync2` ≥ 0,90; `mms_male_narrator` ≥ 0,80** (câu ngắn có thể thấp hơn
chút — nghe tay). Mẫu:

```python
# soat_loi_th.py — .venv\Scripts\python.exe -X utf8
import json, difflib, re, sys
from pathlib import Path
import numpy as np, soundfile as sf, librosa
from transformers import pipeline
sys.path.insert(0, r".claude/skills/video-truyen-ma-thai/scripts")
from thai_text import tts_text
build = Path(sys.argv[1])
norm = lambda s: re.sub(r"[\s.,!?\"“”()]", "", tts_text(s)[0])
tl = json.loads((build / "timeline.json").read_text(encoding="utf-8"))
asr = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device=-1)
for seg in tl["segments"]:
    for s in seg["sentences"]:
        a, sr = sf.read(str(build / "clips" / s["clip"]), dtype="float32")
        a = librosa.resample(a, orig_sr=sr, target_sr=16000)
        hyp = asr({"raw": a, "sampling_rate": 16000}, generate_kwargs={"language": "th", "task": "transcribe"},
                  return_timestamps=True)["text"]
        r = difflib.SequenceMatcher(None, norm(s["text"]), norm(hyp)).ratio()
        if r < 0.8:
            print(f"[soat] seg {seg['id']} ({seg['voice']}) {r:.2f}\n  kịch bản: {s['text']}\n  nghe được: {hyp}")
```

- Chấp nhận lệch chính tả nhỏ; **lệch nghĩa, sai tên riêng, mất từ** mới sửa: viết lại số/từ, đổi tên
  khó đọc, thêm trợ từ cho câu ngắn, tăng/giảm `length_scale` 0,05 cho câu đó, hoặc tách câu đó thành
  đoạn riêng; với giọng MMS thử `noise_scale` 0,3–0,45.
- Ghi lại các câu đã sửa vào báo cáo cuối; không bịa "nghe ổn" nếu chưa soát. Nghe tay 1 lần
  `narration.wav`/`mix.wav`, nhất là chỗ đổi giọng.

## 7. Cài lại dàn giọng trên máy mới

Model ở `D:\AI\VideoMMO\data\piper-th\` (~63 MB giọng `tsync2`, ~114 MB mỗi giọng MMS). Cấu hình mẫu
trong `assets/voices.json` (script cũng tự đọc file này nếu `data/piper-th/voices.json` chưa có).

```powershell
.venv\Scripts\python.exe -m pip install piper-tts tltk unicode-rbnf pythainlp
New-Item -ItemType Directory data\piper-th -Force | Out-Null
Copy-Item .claude\skills\video-truyen-ma-thai\assets\voices.json data\piper-th\voices.json
# tsync2 — Piper chính thức (cần tltk + unicode-rbnf để Piper có bộ đọc âm tiếng Thái)
$o = "https://huggingface.co/rhasspy/piper-voices/resolve/main/th/th_TH/tsync2/medium"
foreach ($e in ".onnx", ".onnx.json") { curl.exe -sL --fail -o "data\piper-th\th_TH-tsync2-medium$e" "$o/th_TH-tsync2-medium$e" }
# 5 giọng MMS cộng đồng (file .onnx.json có phoneme_type "text")
$c = "https://huggingface.co/tranhuyluyen/piper-voices-thai/resolve/main"
foreach ($v in "mms_male_narrator", "mms_male", "mms_male_v2", "mms_female", "mms_female_v1") {
  foreach ($e in ".onnx", ".onnx.json") { curl.exe -sL --fail -o "data\piper-th\th_TH-$v-medium$e" "$c/th_TH-$v-medium$e" }
}
```

Ghi chú gói: `tltk` (MIT) — Piper gọi trong `phonemize_thai.py`; `unicode-rbnf` (MIT) — đọc số tiếng
Thái cho `tsync2`; `pythainlp` (Apache-2.0) — tách từ/âm tiết cho `thai_text.py` (không bắt buộc cho
Piper nhưng cần cho karaoke/số âm tiết). Kiểm tra `tsync2` chạy được: script gọi `PiperVoice.load(...)`
với model `.onnx`; nếu thiếu gói sẽ báo `ModuleNotFoundError` khi phonemize.

## 8. Thêm giọng tiếng Thái mới

Model Piper tiếng Thái cần cặp `<tên>.onnx` + `<tên>.onnx.json`. Có 2 kiểu:
- `phoneme_type: "thai"` (Piper tự đọc âm qua TLTK) — chỉ thêm file vào thư mục + mục `voices.json`.
- `phoneme_type: "text"` (mỗi ký tự = 1 phoneme, MMS) — script lọc ký tự ngoài `phoneme_id_map` của
  model (hỏi luôn bộ `voices.json` để ghi chú thiếu `ๆ`/chữ số).
Sau khi tải: đo f0 (`librosa.pyin`), tốc độ khi nói (`syl / giây` bằng `timeline.json`), chấm Whisper
như mục 1 rồi mới ghi vào bảng/`voices.json`. Ghi rõ giấy phép — tránh giọng chỉ cho phép phi thương
mại mà quên cảnh báo.
