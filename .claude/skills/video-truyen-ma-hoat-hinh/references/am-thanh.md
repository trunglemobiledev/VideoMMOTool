# Thiết kế âm thanh: nền drone trầm + tiếng động chọn lọc

Mọi số đo lấy từ video mẫu (xem `phan-tich-video-mau.md`): giọng khô nổi trội, nền trầm rất
khẽ dưới giọng ~18-20 dB, gần như mono, loudness phẳng lì (-21,3 LUFS, LRA 1,9 LU), ít tiếng
động nhưng đúng chỗ.

## 1. Công thức trộn

| Thành phần | Mức trong video mẫu | Việc cần làm |
|---|---|---|
| Giọng đọc | RMS khi nói ~-18 đến -21 dBFS; đỉnh ~-1 dBFS | Ưu tiên số 1, luôn rõ từng chữ; chuẩn hoá đỉnh file `narration.wav` |
| Nhạc nền (bed) | RMS trong khoảng lặng ~-35 đến -44 dBFS (trung vị -39,5) — dưới giọng khi nói **~19 dB** | `audio_design.py` tự lấy `bed_db = -19` so với RMS khi nói |
| Stinger/riser | Thỉnh thoảng, trước câu sốc/lật mặt; ngắn 1,2-2,5 s | Đặt 3-8 cue/video bằng `cues.json`, đỉnh thấp hơn giọng 10-16 dB |
| Hiệu ứng cảnh | Rất khẽ, đúng cảnh (mèo kêu, chân trần, đồ bể, sấm, cửa) | Chỉ thêm khi tranh kể tới hành động đó; đừng rải khắp nơi |
| Stereo | Side-mid ~-38 đến -44 dB (dual-mono) | Xuất stereo dual-mono là an toàn nhất cho điện thoại/tai nghe |
| Loudness tổng | -21,3 LUFS, LRA 1,9 LU | Không cần nhạc to; mục tiêu "nghe đêm khuya" êm tai, không giật |

**Không dùng:** nhạc có beat, nhạc vui, tiếng cười, tiếng "bùm" hài, nhạc nổi gần bằng giọng.
Nếu muốn hay hơn nữa ở đoạn cao trào: tăng bed +2-3 dB trong 20-40 giây rồi trả về -19 dB.

## 2. Dàn âm thanh có sẵn: `scripts/audio_design.py`

Script sinh hoàn toàn bằng numpy/scipy (không file mẫu, không bản quyền):

```bash
PY=.venv/Scripts/python.exe
S=.claude/skills/video-truyen-ma-hoat-hinh
$PY -X utf8 $S/scripts/audio_design.py workspace/ten/.build \
    --cues workspace/ten/cues.json -o workspace/ten/.build/mix.wav
```

- Đọc `.build/timeline.json` + `.build/narration.wav`; nếu không có `cues.json` thì tự đặt **gong
  nhẹ (-18 dB) ở đầu mỗi chương** (trừ chương 0) và **riser 2,2 s ngay trước đó (-22 dB)**.
- `bed_db` mặc định -19 dB; đổi bằng `--bed-db -18` hoặc trường `"bed_db"` trong `cues.json`.
- In mức giọng cao hơn nền của từng câu và nêu câu nào dưới 9 dB; danh sách đó phải rỗng.
- Ghi `mix.wav` 44,1 kHz stereo dual-mono, chuẩn hoá đỉnh -1 dBFS.

### Thư viện cue tự sinh

| `type` | Nghe như | Dùng khi nào | Gợi ý `gain_db` |
|---|---|---|---|
| `riser` | tiếng gió/rít quét tần số tăng dần (mặc định 2,2 s) | trước câu chốt gây sốc: "và ông tôi đã đứng dậy", "nó nhảy qua xác" | -14 đến -20 |
| `hit` | tiếng dội trầm sâu ~1,4 s | ngay khoảnh khắc lật mở (xác ngồi dậy, chú Út nhận tội) | -10 đến -14 |
| `gong` | chiêng dài 4,5 s, âm bồi tự nhiên | chuyển chương, mở màn | -14 đến -18 |
| `thunder` | sấm xa 4 s | cảnh mưa/đêm lũ, báo điềm dữ | -14 đến -18 |
| `heartbeat` | nhịp tim đôi ~64 bpm, `dur` 2-6 s | lúc hồi hộp trước kết quả | -12 đến -16 |
| `wind` | gió đêm rừng, `dur` 4-8 s | mở cảnh ngoài trời tối | -16 đến -20 |
| `whisper` | tiếng thì thầm lạ, `dur` 2-3 s | cảnh bóng ma xuất hiện | -18 đến -22 |
| `footsteps` | chân trần lẹp xẹp trên gạch, `dur` 2-4 s | lúc cái xác đi lại / ai đó rình | -14 đến -18 |

`at` = giây tuyệt đối bắt đầu cue (theo `timeline.json`); `dur` chỉ dùng cho wind/heartbeat/
thunder/whisper/footsteps; `gain_db` = đỉnh cue so với RMS lời đọc (-12 dB = nhỏ hơn giọng 12 dB).

### Mẫu `cues.json`

```json
{
  "bed_db": -19,
  "cues": [
    {"type": "riser",     "at": 22.5, "dur": 2.0, "gain_db": -15},
    {"type": "hit",       "at": 24.8, "gain_db": -11},
    {"type": "gong",      "at": 60.8, "gain_db": -17},
    {"type": "whisper",   "at": 88.0, "dur": 2.4, "gain_db": -20},
    {"type": "heartbeat", "at": 258.0, "dur": 4.0, "gain_db": -13},
    {"type": "thunder",   "at": 286.0, "dur": 4.0, "gain_db": -15},
    {"type": "footsteps", "at": 420.0, "dur": 3.0, "gain_db": -16},
    {"type": "riser",     "at": 545.0, "dur": 2.2, "gain_db": -17},
    {"type": "gong",      "at": 547.2, "gain_db": -16},
    {"type": "whisper",   "at": 1029.0, "dur": 2.0, "gain_db": -21},
    {"type": "hit",       "at": 1300.0, "gain_db": -12}
  ]
}
```

Cách đặt cue ăn điểm (bám câu chốt):
- **Riser** kết thúc đúng từ đầu của câu sốc (đặt `at = mốc câu - dur`), **hit** ngay sau riser
  0,05-0,2 s. Ví dụ ứng với chương "Con mèo nhảy": riser kết trước câu "con Mun đã nhảy", hit
  đúng câu "Nó nhảy từ trên xà xuống…".
- **Gong** ở ranh giới chương (cách 0,1-0,3 s sau câu cuối chương trước); có thể kèm riser nhẹ
  trước gong.
- **Heartbeat** cho đoạn nhân vật nín thở trốn trong buồng / lúc chờ xác đứng dậy.
- **Thunder/wind** cho cảnh đêm mưa, thổi lửa, lũ; **footsteps** cho cảnh xác đi trong nhà;
  **whisper** rất khẽ khi có bóng người/tiếng gọi.
- Dựng kiểu A-roll/B-roll (mặc định mới): theo mật độ trong `thu-vien-am-thanh.md`. Riêng kiểu tĩnh như video mẫu: **8-15 cue / 24 phút** (tương đương 37 nhãn `[âm nhạc]` trong phụ đề tự động của
  video mẫu nếu tính cả bed swell). Đừng nhồi cue mỗi 10 giây làm mất không khí tĩnh lặng.
- Một số cảnh nên thêm **tiếng động thật** nếu có sẵn (ghi âm mèo kêu, gà gáy, đồ bể, cửa kẽo
  kẹt) — chèn thủ công vào `mix.wav` sau khi chạy script hoặc trộn trong editor; giữ dưới giọng
  10-16 dB.

## 3. Quy ước âm thanh khác

- **Nhạc thuê/YouTube:** không dùng nhạc có bản quyền; nếu dùng nhạc free phải tải về và ghi nguồn.
  Bed tự sinh của script là an toàn; người dùng có file drone riêng thì thay `narration` mix.
- **Fade:** bed fade-in 1,5 s đầu, fade-out 2,5 s cuối; trước CTA cuối cùng có thể giảm bed -2 dB.
  Lời **cảm ơn + kêu gọi gửi truyện/video** sau CTA vẫn đọc trên nền bed -19 dB rồi mới fade out
  ở 2,5-3 s cuối (không cắt tiếng đột ngột, không tắt bed trước khi hết lời).
- **Đo kiểm cuối:**
  - Khoảng lặng giữa các câu: RMS nền phải thấp hơn giọng ~18-20 dB (dùng Python/soundfile hoặc
    `ffmpeg -af ebur128`).
  - Loudness tổng gần -20 đến -22 LUFS (video mẫu -21,3). Nếu xuất cho YouTube bình thường có thể
    nâng lên -16 LUFS, nhưng với truyện ma nghe đêm thì giữ ~-19 đến -21 LUFS là đúng chất.
  - Nghe thử 1 đoạn chuyển chương và 1 đoạn cao trào: không vỡ tiếng, không bị cue đè giọng.
- **Xuất video:** giữ audio AAC 128-192 kbps 44,1 kHz stereo (dual-mono); đừng để auto-normalize
  của editor kéo nhỏ giọng.
