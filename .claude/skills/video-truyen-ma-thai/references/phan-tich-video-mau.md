# Số đo tham chiếu: video mẫu gốc (Việt) vs bản Thái đã đo

## 1. Video mẫu gốc dùng để bóc công thức

Bản gốc tiếng Việt của kênh Bách Quỷ Dân Gian (*"Đêm canh xác ông nội, con mèo đen nhảy qua quan tài
— Quỷ nhập tràng kỳ truyện"*, 23:59, 1280×720, 30 fps, ~137.000 lượt xem). Số đo chi tiết nằm trong:
`.claude/skills/video-truyen-ma-hoat-hinh/references/phan-tich-video-mau.md` (bản gốc).

Tóm tắt số đo bản gốc:

| Chỉ số | Giá trị |
|---|---|
| Thời lượng | 23:59 (~24 phút) |
| Lời đọc | ~22.400 ký tự tiếng Việt (~4.000–4.300 chữ) |
| Tốc độ đọc | ~15–16,5 ký tự/giây (~900–1.000 ký tự/phút) |
| Lời đọc chiếm | ~76 % thời lượng |
| Khoảng lặng giữa câu | trung vị 0,37 s, hiếm khi > 1 s |
| Cảnh | 150–190 cảnh / 24 phút (~8–9 s/cảnh) |
| Âm thanh | giọng khô rõ; nền drone ~-19 dB dưới giọng; -21,3 LUFS, LRA 1,9 LU; riser/gong chuyển chương; ít tiếng động |
| Cấu trúc | nhịp 0 (chào kênh + đọc tên truyện) → mở màn luật dân gian → dựng truyện → biến cố → vỡ òa → 4 lời kể → lật mặt → kết/CTA → cảm ơn + kêu gọi gửi truyện |
| Short | 9:16, ≤ 60 s, cắt trước lật mặt, mở bằng câu hỏi móc |

## 2. Đối chiếu bản Thái (đo trên ví dụ 97 s, 3 giọng)

File: `assets/example/script.json` ("ปอบบ้านหนองแวง"), 9 đoạn, 22 câu; giọng `mms_male_narrator`
(length_scale 1,05, noise 0,4/0,5) + `tsync2` (0,95 và 1,08); pipeline chạy thật:
`piper_timeline.py` → `audio_design.py` → `lam_phu_de.py` → `lam_tieu_de.py` → `lam_short.py`.

| Chỉ số | Bản Thái đo được |
|---|---|
| Thời lượng | 97,7 s (1,63 phút) |
| Lời đọc | 22 câu, 355 âm tiết, ~1.100 ký tự Thái (hiển thị ~950) |
| Tốc độ khi đang nói | narrator 4,31 âm tiết/s (~16–17 ký tự hiển thị/s); `tsync2` 0,95 → 3,47 âm tiết/s; `tsync2` 1,08 → 3,35 âm tiết/s |
| Tốc độ tính cả khoảng lặng | 3,63 âm tiết/s |
| Lời đọc chiếm | 90 % thời lượng (khoảng lặng tiếng Thái ngắn) |
| Trộn âm | bed -19 dB dưới giọng (RMS nền -33,5 dBFS); 4 cue tự sinh (gong chương + riser); mix 44,1 kHz stereo, đỉnh -1,0 dBFS |
| Phụ đề | `subs.ass`: 22 dòng; Kanit SemiBold 34 px (720p); karaoke theo từng từ Thái (PyThaiNLP), 2 dòng cân; nhãn vàng `| ป้านวล`, `| ยาย` + ngoặc kép |
| Tiêu đề | `titles.ass`: kicker `ร้อยผีราตรี` vàng + `ปอบบ้านหนองแวง` kem + `บ้านหนองแวง จ.ขอนแก่น — พ.ศ. 2526` trắng, hiện 1,0–4,9 s |
| Short | 58,7 s, 1080×1920, 30 fps; móc 3,4 s + đoạn chính 45,6 s + thẻ cuối 9,7 s; hook `แมวดำกระโดดข้ามศพ ทำไมคนตายถึงลุกขึ้นนั่ง?`; thẻ `ดูเรื่องเต็ม / ปอบบ้านหนองแวง / ที่ช่อง / ร้อยผีราตรี` |
| Whisper từng câu | `tsync2` ~0,97; `mms_male_narrator` (noise 0,4/0,5) ~0,83/câu khó; MMS khác 0,42–0,53 |

Quy đổi thời lượng cho kịch bản Thái (tính cả khoảng lặng):
- narrator nam MMS (~4,3 âm tiết/s khi nói, ~90 % lời đọc): **~3,9 âm tiết/giây tổng** → 15 phút ≈
  3.500 âm tiết; 24 phút ≈ 5.600 âm tiết.
- nhân chứng `tsync2` (ls 0,95–1,08): ~3,2–3,5 âm tiết/s khi nói → tính tổng ~2,9–3,1 âm tiết/s.
- Ký tự hiển thị tiếng Thái ≈ 3,8–4,0 ký tự / âm tiết (do dấu trên/dưới không chiếm ngang).

Ghi chú: các con số trên là đo thật từ pipeline trong skill (không phải ước lượng); khi làm video
mới, luôn đo lại `timeline.json` và đối chiếu trước khi chốt độ dài kịch bản.
