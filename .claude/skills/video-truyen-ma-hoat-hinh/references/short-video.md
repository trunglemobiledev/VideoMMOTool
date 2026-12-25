# Short kéo khách — hai short cho mỗi video dài

| | Kiểu A | Kiểu B |
|---|---|---|
| File | `short.json` → `short.mp4` | `short2.json` → `short2.mp4` |
| Dài | 45-59 s | 25-30 s |
| Mở | Narrator đọc câu hỏi móc trên hình đang chuyển động | Vào thẳng câu đầu của cao trào |
| Kết | Lời hỏi lửng + thẻ cuối | Chỉ thẻ cuối 5 s, không lời |
| Đăng | Tối cùng ngày, sau video dài | Trưa hôm sau |

Cả hai **cắt trước khi lộ đáp án**, lấy hai đoạn khác nhau, và phải gắn "Video liên quan".

**Vì sao có kiểu B:** đo ngày 25/12/2026, short "Mèo mun" kiểu A có 72,7% người xem lướt qua, trong
khi short 28 giây "Má chết ba năm" vẫn đạt 821 lượt. Đây mới là gợi ý từ rất ít dữ liệu, nên phải
đo: sau 14 ngày so "Ở lại xem" trung bình của hai kiểu, giữ kiểu thắng cho cả hai suất.

## 1. Cấu trúc short kiểu A (45-59 giây)

| Phần | Thời lượng | Nội dung |
|---|---|---|
| **Câu hỏi móc** | 2-5 s | Narrator (Piper, giọng kể chính) đọc **1 câu hỏi nghịch lý** ngay từ khung đầu (lặng 0,08 s); nền là đoạn hình cao trào **đang chuyển động**, zoom chậm; dưới có riser căng dần, đập "bùm" sang đoạn chính. Câu hỏi hiện thành phụ đề, bản rút gọn in hoa nằm trên đầu khung suốt short. |
| **Đoạn chính** | 25-46 s | Một đoạn **liền mạch** quanh cao trào, bám mép câu, có tiếng động/nhạc như bản dài. **Trả lời dở dang** câu hỏi móc (cho thấy chuyện lạ) nhưng không giải thích. Kết ở **câu chốt/câu lửng** (cliffhanger). |
| **Thẻ cuối** | 5-9 s | Màn tối + gong trầm; narrator hỏi lửng 1-2 câu + *"Xem trọn chuyện [Tên truyện] trên kênh Bách Quỷ Dạ Hành."*; chữ `XEM TRỌN TRUYỆN` / tên truyện / `BÁCH QUỶ DẠ HÀNH` / handle. |

Khung 1080×1920 (từ trên xuống): kicker vàng `BÁCH QUỶ DẠ HÀNH` (~y 236) → **chữ móc in hoa
màu kem** 2-3 dòng (~y 330-480, nằm suốt short) → hình 16:9 phóng 1,25 lần (y 560-1258, đã bỏ dải
trên chứa watermark của video dài) → **phụ đề karaoke chữ to** (62 px, ≤ 24 ký tự/dòng, nhãn vàng
cho lời thoại) từ y 1310 → đáy để trống cho giao diện Shorts/TikTok. Nền là chính cảnh đó phóng
to, làm mờ và tối. Âm thanh chuẩn hoá ~-15 LUFS (to hơn bản dài -21 LUFS vì xem trên điện thoại).

## 2. Chọn đoạn nào

`scripts/lam_short.py --goi-y` tự chấm điểm mọi cửa sổ 25-46 s và in 3 đoạn tốt nhất. Điểm cao khi:
- dày **từ khoá sợ** (ma, quỷ, xác, hồn, máu, chết, hét, đứng dậy, không có ai, biến mất, tóc gáy…)
  và **câu ngắn dọa** ≤ 6 chữ; có lời thoại trực tiếp (nhãn);
- trùng các **cue hiệu ứng mạnh** trong `cues.json` (đòn trầm, giật mình, sấm, hit, gong) hoặc cue
  căng (tim đập, hơi thở ma, riser);
- **mở đúng đầu chương/đầu ý** (không mở bằng "Rồi…", "Nhưng…") và **kết bằng câu chốt**;
- nằm ở 15-70% câu chuyện (đoạn vỡ òa, các lời kể).

Luôn loại: câu chào kênh, chương "Kết", và mọi thứ sau `spoiler_from` (mặc định 76% thời lượng =
đoạn **lật mặt**). **Không bao giờ để short lộ hung thủ/đáp án** — lộ rồi thì không ai bấm sang bản dài.

Sau khi có gợi ý, **người làm (Claude) phải đọc lại 3 đoạn** và chọn theo cảm giác người xem:
đoạn tự hiểu được mà không cần bối cảnh trước, có hình ảnh rõ (cái xác ngồi dậy, con mèo trên xà,
con gà trắng mắt đỏ), kết ở câu khiến người ta phải hỏi "rồi sao nữa?". Gợi ý máy chỉ là điểm xuất
phát; có thể sửa `start`/`end` trong `short.json` (script tự bám mép câu).

## 3. Viết câu hỏi móc và câu kết (bắt buộc tự viết riêng cho từng truyện)

- **`hook_voice` = CÂU HỎI MÓC** (mặc định của skill): 1 câu hỏi, 8-16 chữ, đọc ≤ 4-5 s, kết thúc
  bằng `?`. Công thức: **[sự thật đời thường] + [điều không thể] + vì sao/ai/có dám?**
  - *"Con gà đã chết, vì sao nửa đêm nó vẫn gáy ba tiếng?"*
  - *"Chở sáu người qua sông, vì sao cập bến lại thành bảy?"*
  - *"Má mất ba năm rồi, vậy ai đêm nào cũng nấu cơm dưới bếp?"*
  - *"Nếu xác ông nội bạn ngồi dậy giữa đêm canh, bạn có dám ở lại không?"* (dạng "nếu là bạn")
  Câu hỏi phải **được đoạn chính trả lời dở dang** (người xem thấy chuyện lạ xảy ra) và **được video
  dài trả lời trọn**. Tránh: câu hỏi chung chung (*"Bạn có tin có ma không?"*), câu hỏi đã lộ đáp án,
  câu hỏi dài 2 vế, số viết bằng chữ số. Script cảnh báo nếu câu không kết thúc bằng `?`. Bản nháp
  `short.json` chỉ có câu hỏi mẫu chung chung từ `brand.json` — **luôn viết lại**.
  (Tuỳ chọn khác: `"clip"` = phát lại câu đáng sợ nhất ở `hook_at` của video dài; `""` = bỏ móc.)
- **`hook_at`**: mốc giây bắt đầu đoạn hình nền cho câu hỏi — chọn chỗ có hành động mạnh nhất của đoạn
  (người đàn bà trong bếp, bóng áo xanh ở mũi ghe), không chọn khung lộ đáp án.
- **`hook_text`** = câu hỏi rút gọn, in hoa, 2 dòng × ≤ 18 ký tự (xuống dòng bằng `\n`), nằm trên
  đầu khung suốt short: `GÀ ĐÃ CHẾT\nSAO CÒN GÁY?`, `CHỞ SÁU NGƯỜI\nSAO THÀNH BẢY?`,
  `MÁ MẤT BA NĂM\nAI NẤU CƠM?`. Không emoji, không lộ đáp án.
- **`outro_voice`**: 1-2 câu hỏi lửng **mới** (không lặp nguyên câu hỏi móc) xoáy sâu hơn vào bí ẩn
  + câu dẫn kênh. Vd: *"Ba tiếng gáy đó gọi tên ai? Và ông Bảy đã giấu chuyện gì? Xem trọn chuyện
  Tiếng gáy lúc nửa đêm trên kênh Bách Quỷ Dạ Hành."* Số viết bằng chữ, không ký hiệu lạ (Piper đọc).
- **`outro_card`**: mặc định lấy từ `assets/brand.json` (`XEM TRỌN TRUYỆN`, tên truyện, `trên kênh`,
  `BÁCH QUỶ DẠ HÀNH`, handle); dòng nào viết hoa sẽ hiện vàng.
- **`long_url`**: link video dài khi đã đăng — ghi vào `short-mo-ta.txt`.

## 4. Lệnh

```bash
PY=.venv/Scripts/python.exe
S=.claude/skills/video-truyen-ma-hoat-hinh
# 1) gợi ý 3 đoạn + ghi nháp workspace/ten/short.json (chưa có thì mới ghi; --ghi-de để làm lại)
$PY -X utf8 $S/scripts/lam_short.py workspace/ten --goi-y
# 2) sửa hook_text / outro_voice / start-end trong short.json, rồi xuất
$PY -X utf8 $S/scripts/lam_short.py workspace/ten
#    -> workspace/ten/short.mp4 (1080x1920, 30 fps, H.264/AAC) + workspace/ten/short-mo-ta.txt
# thử nhanh 1 đoạn khác không sửa file: --start 418.8 --end 444.6
# 3) short B: ghi nháp short2.json (tự tránh đoạn của short A), viết lại hook_text, rồi xuất
$PY -X utf8 $S/scripts/lam_short.py workspace/ten --kieu-b
$PY -X utf8 $S/scripts/lam_short.py workspace/ten --config workspace/ten/short2.json -o workspace/ten/short2.mp4
# 4) video dài đã công khai: ghi link vào cả hai mô tả, không render lại
$PY -X utf8 $S/scripts/lam_short.py workspace/ten --link https://youtu.be/XXXX
```

Cần sẵn trong `.build/`: `timeline.json`, `mix.wav`, `narration.wav` và **`picture.mp4`** (hình chưa
burn phụ đề — giữ lại sau khi xuất video dài, đừng xoá). Không có `picture.mp4` thì script dùng
`video.mp4` và cắt bỏ dải phụ đề cũ ở đáy (kém hơn). File trung gian nằm ở `.build/short/`
(`short.ass`, `short_audio.wav`, `end.png`, cache giọng outro). Render ~30 s cho 1 short.

## 5. Đăng short (ghi sẵn trong `short-mo-ta.txt`, `short2-mo-ta.txt`)

- Tiêu đề: chỉ câu hỏi móc + `#shorts`. Không ghép tên video dài, không dùng lại nguyên tiêu đề và mô
  tả của video dài.
- **Bắt buộc:** Studio → chỉnh short → **Video liên quan** = video dài. Đây là đường chính dẫn sang
  bản dài; short có 831 lượt mà video dài chỉ 3 lượt (25/12/2026), nên đừng trông vào link trong mô tả.
- Chưa có link thì file mô tả **không có dòng link**. Có link rồi chạy `--link`; tuyệt đối không đăng
  mô tả còn chữ giữ chỗ trong ngoặc vuông.
- Ghim bình luận *"Bản đầy đủ: <link>"*. Video dài phải công khai trước short.

## 6. Soát trước khi giao

- [ ] Xem contact-sheet 5-6 khung: chữ móc không tràn 3 dòng, phụ đề không chạm hình/không bị đẩy
      lệch, khung hình không còn watermark cụt, thẻ cuối đọc rõ.
- [ ] Short A mở bằng **câu hỏi móc** (kết thúc `?`, ≤ 5 s, vào tiếng ngay khung đầu); `hook_text` là
      bản rút gọn của câu hỏi.
- [ ] Short A ≤ 60 s, short B 25-30 s và không trùng đoạn của A; đoạn chính kết ở câu chốt, **không lộ lật mặt**.
- [ ] Nghe đoạn nối móc → đoạn chính → thẻ cuối: không vấp tiếng, giọng outro cùng mức giọng chính.
- [ ] Đã chạy `--link` sau khi video dài công khai; mô tả không còn dấu ngoặc vuông nào.
- [ ] Đã gắn "Video liên quan" cho cả hai short.
