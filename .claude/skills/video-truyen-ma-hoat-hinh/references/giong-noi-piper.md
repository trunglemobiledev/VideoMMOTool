# Giọng đọc Piper cho truyện ma hoạt hình

Engine: `piper-tts 1.9.2` + `onnxruntime 1.32` (CPU) trong `D:\AI\VideoMMO\.venv`.
Model + manifest: `D:\AI\VideoMMO\data\piper\` (`voices.json`). CLI mặc định (giọng `ngoc_huyen`)
có sẵn ở wrapper `C:\Users\PC\.local\bin\piper.cmd`.

Piper chạy CPU rất nhanh (25 giây tiếng đọc ≈ 1,5-2 s) — không cần GPU.

## 1. Dàn giọng đã cài (đo trên câu test tiếng Việt ~440 ký tự)

| Giọng | File | Giới tính | f0 | length_scale khuyến nghị | Tốc độ đạt được | Vai trong truyện ma |
|---|---|---|---|---|---|---|
| **ngocngan3701** | `data/piper/ngocngan3701.onnx` | nam | 128 Hz | **0,98** | 16,0 ký tự/s | **Narrator chính (mặc định)** — giọng nam ấm, chậm rãi: mở đầu, dẫn truyện, nhân chứng nam, tổng kết, CTA, cảm ơn |
| **taian2** | `data/piper/taian2.onnx` | nam | 120 Hz | **1,19** | 16,6 ký tự/s | Narrator **thay thế** (nam trầm, gần giọng video mẫu) — khi muốn đổi chất giọng kể |
| **duyoryx3175** | `data/piper/duyoryx3175.onnx` | nam | 94 Hz | **1,40** | 16,2 ký tự/s | Nam **siêu trầm** — thay narrator ở đoạn kinh dị/nặng, hoặc kể toàn bộ truyện kiểu "giọng ma" |
| **mytam2** | `data/piper/mytam2.onnx` | nữ | 210 Hz | **1,11** | 15,1 ký tự/s | Nữ **miền Nam** (espeak `vi-vn-x-south`) — cô Tư/nữ trung niên kể chuyện |
| **vietthao3886** | `data/piper/vietthao3886.onnx` | nữ | 165 Hz | **1,39** | 15,7 ký tự/s | Nữ trầm, chậm — **bà nội**/người kể lớn tuổi |
| **ngoc_huyen** | `data/piper/ngoc_huyen.onnx` | nữ | 223 Hz | **1,29** | 15,6 ký tự/s | Nữ trẻ/trung niên dự phòng; cũng là giọng mặc định của lệnh `piper` |

Nguồn model: `hoangquocviet/PIPER_MODELS` (trừ `ngoc_huyen` lấy bản trùng hash với
`goodaisss/Model-Piper`). Bản `ngoc_huyen` trên `phamhaiphu/ngochuyen` bị hỏng (file mã hoá `ENC`)
— đừng tải lại từ đó.

## 2. Bảng gán vai cho video mẫu

| Vai | Giọng | length_scale | Ghi chú |
|---|---|---|---|
| `narrator` (mở màn, dẫn truyện, ông Ẩn/chú Út, kết, CTA, cảm ơn) — **mặc định** | **`ngocngan3701`** | **0,98** | giữ nhịp ~16,0 ký tự/s |
| `narrator_thay` (tuỳ chọn — đổi chất giọng kể) | `taian2` | 1,19 | nam trầm hơn, ~16,6 ký tự/s |
| `co_tu` (cô Tư Hồng — con gái) | `mytam2` | 1,11 | đổi hẳn giọng cho cả chương; tốc độ ~15,1 ký tự/s |
| `ba_noi` (bà nội — lật mặt) | `vietthao3886` | 1,39 | chậm hơn, xen câu hỏi `narrator` |
| `ong_an` (tuỳ chọn — nhân chứng nam khác) | `taian2` | 1,19 | nếu muốn tách giọng nhân chứng khỏi narrator |
| `narrator_mua` (tuỳ chọn — đoạn nặng/kinh dị) | `duyoryx3175` | 1,40 | cùng đoạn có thể đổi qua lại trong script |

Quy tắc xen giọng như video mẫu:
- Mở truyện, dựng truyện, "Lời kể ông Ẩn", "Lời kể chú Út" → **cùng narrator nam**.
- "Lời kể cô Tư" → **toàn bộ giọng nữ trung niên** (có thể chèn 1-2 câu hỏi ngắn của narrator nam
  nếu kịch bản có phỏng vấn).
- "Lời kể bà nội" → **nữ lớn tuổi**, cắt qua lại với narrator nam mỗi khi narrator hỏi/chen lời
  bình. Sau lời kể cuối, narrator nam đọc tổng kết + CTA + **lời cảm ơn và kêu gọi gửi truyện /
  video** theo `assets/brand.json`; có thể để bà nội buông 1 câu cuối trước phần CTA.
- **Đầu video:** cảnh sốc (≤ 10 s, đọc chậm, khô) rồi câu chào; narrator chính (mặc định `ngocngan3701`, `length_scale` 0,98) đọc câu mở *"Bách Quỷ Dạ Hành. Hôm nay, chúng tôi
  kể bạn nghe chuyện [Tên truyện]."* (hoặc mẫu alt trong `assets/brand.json`), rồi nghỉ ~0,9 s
  mới vào luật dân gian. Không đổi sang giọng nhân chứng ở câu chào/tên truyện.
- Không lồng tiếng riêng cho từng câu thoại trong lời kể: ai đang kể thì giọng đó đọc thoại.

## 3. Cách sinh lời đọc + timeline

```bash
PY=.venv/Scripts/python.exe
S=.claude/skills/video-truyen-ma-hoat-hinh
$PY -X utf8 $S/scripts/piper_timeline.py workspace/ten-video/script.json -o workspace/ten-video/.build
```

Sản phẩm trong `.build/`:
- `clips/segXXXX_sYY.wav` — từng câu (22.050 Hz mono) để dựng phụ đề / cảnh.
- `narration.wav` — lời đọc liền mạch, đã chèn khoảng lặng.
- `timeline.json` — `total_duration`, `chapters[{title,start}]`, `segments[{id,speaker,voice,
  start,end,chars,label?,sentences[{text,start,end,dur,clip}]}]`.
- `cache/` — cache theo (giọng, length_scale, câu); sửa câu nào chỉ câu đó sinh lại (xoá cache
  hoặc `--no-cache` nếu đổi model).

`"label"` trong segment chỉ chuyển tiếp vào `timeline.json` cho `lam_phu_de.py`, không đọc lên.

Tuỳ chọn hữu ích: `--only 0,1,5` (thử nhanh vài đoạn), `--from-segment N --to-segment M`,
`--voices-dir <thư mục khác>`, `--no-cache`.

Canh tốc độ: tốc độ ≈ tỉ lệ nghịch với `length_scale` (không hoàn toàn tuyến tính). Công thức
nháp: `ls_mới = ls_cũ × (tốc_độ_đo / tốc_độ_muốn)`. Đo lại bằng:
```bash
$PY -X utf8 -c "import json;t=json.load(open('workspace/ten/.build/timeline.json',encoding='utf-8'));print(round(t['counts']['chars']/t['total_duration'],1),'ky tu/s')"
```
Đích: narrator 16,0-16,5; cô Tư ~15,1; bà nội 14,6-15,2 ký tự/s (tính cả khoảng lặng).
Muốn bản đọc chậm hơn 5-8% cho cảnh dọa thì tăng length_scale của riêng đoạn đó lên 0,08-0,12
(ví dụ `duyoryx3175` 1,40 → 1,48).

## 4. Khoảng lặng (đo từ video mẫu)

- Giữa 2 câu cùng đoạn: **0,32 s** (mặc định `sentence_silence`; câu dài có thể 0,35-0,4).
- Hết đoạn kể: **0,55 s** (mặc định `paragraph_silence`).
- Trước/sau câu chốt gây sốc, cuối chương: **0,8–1,1 s** (`"pause": 0.9`).
- Chuyển chương: **1,0–1,4 s** (đặt `"pause": 1.2` ở đoạn cuối chương trước).
- Tổng thể lời đọc nên chiếm **72-78%** thời lượng; nếu đo được < 68% là chậm quá, > 82% là dồn
  quá, điều chỉnh `length_scale` / khoảng lặng.

## 5. Viết text cho Piper đọc chuẩn

- **Số:** viết bằng chữ. `12 tuổi` → `mười hai tuổi`; `1 tỷ` → `một tỷ`; `4:00` → `bốn giờ
  sáng`; `50 năm` → `năm chục năm` (hoặc `năm mươi năm`).
- **Tên riêng khó đọc:** thêm dấu gạch nối âm tiết nếu TTS đọc sai (`Quỷ nhập tràng` thử trước;
  `Mun` có thể bị đọc "mun" đúng; `Cần Giuộc` → `Cần Giuộc`; nếu `Giuộc` bị đọc sai, thử `Giu-ộc`
  hoặc đổi tên đất). `TP.HCM`, `UBND` → viết đủ chữ.
- **Tránh ký hiệu:** `%`, `&`, `/`, `…`, `-->`, emoji, markdown (`**`, `#`). Dấu ba chấm → dấu
  chấm hoặc phẩy. Ngoặc kép `"..."` giữ được (không đọc thành chữ "ngoặc kép").
- **Câu quá ngắn** ("Tao.") dễ bị cắt cụt/nuốt: gộp ý hoặc thêm trợ từ ("Tao. Tao thả nó ra.").
- **Từ tiếng Anh/viết tắt** trong lời kể: phiên âm Việt hoá (`mắm`, `ghe`, `cà phê`).
- Chia đoạn vừa 2-5 câu (khoảng 250-450 ký tự) để dễ sửa từng đoạn và đặt pause riêng.
- Không dùng phiên âm IPA, không thêm `[cười]`, `[thở dài]` (Piper sẽ đọc thành chữ hoặc bỏ).

## 6. Soát lỗi giọng đọc (bắt buộc trước khi dựng hình)

Piper thỉnh thoảng **nuốt chữ/sai dấu**, hay gặp ở số, tên riêng, câu quá ngắn. Dùng Whisper
(`openai/whisper-large-v3-turbo`, đã có cache trong máy) nhận dạng lại từng đoạn rồi so với text:

```python
# soat_loi.py — chạy bằng .venv python -X utf8
import json, difflib, os, sys
from transformers import pipeline
build = sys.argv[1]
tl = json.load(open(os.path.join(build, "timeline.json"), encoding="utf-8"))
asr = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device=-1)
for seg in tl["segments"]:
    if seg["dur"] < 2.5:   # câu quá ngắn để ASR chính xác, nghe tay
        continue
    wav = os.path.join(build, "clips", seg["sentences"][0]["clip"])  # hoặc ghép các câu của đoạn
    hyp = asr(wav, generate_kwargs={"language": "vi", "task": "transcribe"})["text"].strip().lower()
    ref = seg["text"].lower()
    ratio = difflib.SequenceMatcher(None, ref, hyp).ratio()
    if ratio < 0.78:
        print(f"[soat] seg {seg['id']} (ratio {ratio:.2f})\n  kịch bản: {seg['text']}\n  nghe được: {hyp}")
```

- Chấp nhận lệch chính tả dấu/ch–tr, r/d-gi; **lệch nghĩa hoặc mất số** mới sửa:
  viết lại số bằng chữ, đổi cách viết tên, thêm 1 trợ từ cho câu ngắn, giảm `length_scale` 0,05
  cho câu khó đọc, hoặc tách câu đó thành đoạn riêng rồi chạy lại `--only <id đoạn>`.
- Ghi lại các câu đã sửa vào báo cáo cuối; đừng bịa là "nghe ổn" nếu chưa soát.
- Nghe thử tay 1 lần file `narration.wav` (hoặc `mix.wav`) trước khi giao, đặc biệt các đoạn đổi
  giọng ở chuyển chương.

## 7. Cài lại dàn giọng trên máy mới

Model `.onnx` + `.onnx.json` (~60 MB/giọng) nằm trong `D:\AI\VideoMMO\data\piper\` (thư mục
`data/` bị gitignore nên không lên repo). Cấu hình giọng mẫu đã đi kèm skill ở
`assets/voices.json`.

```powershell
# 1) engine Piper vào .venv của dự án
.venv\Scripts\python.exe -m pip install piper-tts
# 2) tạo data/piper và copy cấu hình mẫu
New-Item -ItemType Directory data\piper -Force | Out-Null
Copy-Item .claude\skills\video-truyen-ma-hoat-hinh\assets\voices.json data\piper\voices.json
# 3) tải model (nguồn hoangquocviet/PIPER_MODELS trên Hugging Face)
$base = "https://huggingface.co/hoangquocviet/PIPER_MODELS/resolve/main"
foreach ($v in "taian2","duyoryx3175","ngocngan3701","mytam2","vietthao3886") {
  foreach ($ext in ".onnx", ".onnx.json") {
    curl.exe -L --fail -o "data\piper\$v$ext" "$base/$v$ext"
  }
}
# ngoc_huyen: tải ngochuyen.onnx / ngochuyen.onnx.json rồi đặt tên ngoc_huyen.*
foreach ($ext in ".onnx", ".onnx.json") {
  curl.exe -L --fail -o "data\piper\ngoc_huyen$ext" "$base/ngochuyen$ext"
}
```

Nguồn model: `https://huggingface.co/hoangquocviet/PIPER_MODELS` (riêng `ngoc_huyen` tương
đương `ngochuyen` ở repo đó, hoặc `goodaisss/Model-Piper`). Sau khi tải, đặt đúng tên file ghi
trong `voices.json` (vd `taian2.onnx` + `taian2.onnx.json`). Không tải từ
`phamhaiphu/ngochuyen` (file `.onnx`/`.json` ở đó bị hỏng/mã hoá).

## 8. Thêm giọng mới

Model Piper tiếng Việt cần cặp `<tên>.onnx` + `<tên>.onnx.json` (cấu hình `phoneme_type: espeak`,
`espeak.voice: vi` hoặc `vi-vn-x-south`, `sample_rate: 22050`). Tải về `data/piper/`, thêm mục vào
`voices.json` (file, gender, f0_hz, length_scale, chars_per_sec, role, source). Đo lại f0 + tốc độ
trên câu test bằng `.venv` (`soundfile`, `librosa`) rồi mới ghi vào bảng. Không tin tên file có sẵn:
repo cộng đồng hay lỗi/tải thiếu file `.json`.
