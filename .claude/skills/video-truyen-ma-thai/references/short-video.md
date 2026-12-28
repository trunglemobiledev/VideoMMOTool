# Short dọc TIẾNG THÁI (kéo khách sang video dài) — kênh ร้อยผีราตรี

Mỗi lần xuất video dài **luôn xuất kèm 1 short dọc 9:16** (`short.mp4`, ≤ 60 s) lấy từ đoạn cuốn nhất
của chính truyện, để kéo người lướt Shorts/TikTok/Reels sang xem video dài. Short không kể hết: **mở
bằng 1 câu hỏi móc** (người xem phải ở lại để biết đáp án), **cắt ngay trước khi lộ đáp án**, rồi
**chỉ thẳng sang video dài**.

## 1. Cấu trúc short (45–59 s)

| Phần | Thời lượng | Nội dung |
|---|---|---|
| **Câu hỏi móc** | 2–5 s | Narrator (Piper tiếng Thái, giọng narrator của `script.json`) đọc **1 câu hỏi nghịch lý** ngay từ khung đầu (lặng 0,08 s); nền là khung hình cao trào đứng, zoom chậm; dưới có riser căng dần, "đập" sang đoạn chính. Câu hỏi hiện thành phụ đề; bản rút gọn in hoa/ngắn gọn nằm trên đầu khung suốt short. |
| **Đoạn chính** | 25–46 s | Một đoạn **liền mạch** quanh cao trào, bám mép câu, có tiếng động/nhạc như bản dài. **Trả lời dở dang** câu hỏi móc (cho thấy chuyện lạ) nhưng không giải thích. Kết ở **câu chốt/câu lửng** (cliffhanger). |
| **Thẻ cuối** | 5–9 s | Màn tối + gong trầm; narrator hỏi lửng 1–2 câu + *"ฟังเรื่อง [ชื่อเรื่อง] แบบเต็มๆ ได้ที่ช่องร้อยผีราตรี"*; chữ `ดูเรื่องเต็ม` / tên truyện / `ที่ช่อง` / `ร้อยผีราตรี` / handle. |

Khung 1080×1920 (từ trên xuống, sinh bởi `scripts/lam_short.py`): kicker vàng tên kênh (~y 236) →
**chữ móc màu kem** 2–3 dòng (~y 330–480, nằm suốt short) → hình 16:9 phóng 1,25 lần (y 560–1258,
đã bỏ dải trên chứa watermark của video dài) → **phụ đề karaoke chữ to** (Kanit SemiBold 58 px, ~21 ký
tự hiển thị/dòng, nhãn vàng cho lời thoại) từ y 1310 → đáy để trống cho giao diện Shorts/TikTok.
Nền là chính cảnh đó phóng to, làm mờ và tối. Âm thanh chuẩn hoá ~-15 LUFS (to hơn bản dài ~-21 LUFS).

## 2. Chọn đoạn nào

`scripts/lam_short.py --goi-y` tự chấm điểm mọi cửa sổ 25–46 s và in 3 đoạn tốt nhất. Điểm cao khi:
- dày **từ khoá sợ tiếng Thái** (`STRONG`: ผี, ปอบ, กระสือ, ศพ, ตาย, หลอน, ขนลุก, ลุกขึ้น, นั่งขึ้น,
  วิญญาณ, เปรต, คำสาป, เลือด, หายตัว, สิง…) và **câu ngắn dọa** (≤ ~12 âm tiết); có lời thoại trực
  tiếp (nhãn);
- trùng các **cue hiệu ứng mạnh** trong `cues.json` (gong, hit, thunder, don_cao, giat_minh, no_xa…)
  hoặc cue căng (heartbeat, hồn ma, riser);
- **mở đúng đầu chương/đầu ý** (không mở bằng แล้ว…/แต่…/และ…) và **kết bằng câu chốt**;
- nằm ở 15–70 % câu chuyện (đoạn vỡ òa, các lời kể).

Luôn loại: câu chào kênh, chương "จบ", và mọi thứ sau `spoiler_from` (mặc định 76 % thời lượng = đoạn
**lật mặt**). **Không bao giờ để short lộ thủ phạm/đáp án** — lộ rồi không ai bấm sang bản dài.

Sau khi có gợi ý, **người làm phải đọc lại 3 đoạn** và chọn theo cảm giác người xem: đoạn tự hiểu
được không cần bối cảnh trước, có hình ảnh rõ (cái bóng dướiใต้ถุน, con quạ trên mái, ผ้าถุง trắng
trong vườn chuối), kết ở câu khiến người ta phải hỏi "แล้วไงต่อ?". Gợi ý máy chỉ là điểm xuất phát;
có thể sửa `start`/`end` trong `short.json` (script tự bám mép câu).

## 3. Viết câu hỏi móc và câu kết (bắt buộc viết riêng cho từng truyện, bằng tiếng Thái)

- **`hook_voice` = CÂU HỎI MÓC:** 1 câu hỏi, ~8–16 âm tiết, đọc ≤ 4–5 s, **kết thúc bằng `?`** (script
  cảnh báo nếu thiếu). Công thức: **[sự thật đời thường] + [điều không thể] + ทำไม/ใคร/กล้าดูแลไหม?**
  - *"แมวดำกระโดดข้ามศพ ทำไมคนตายถึงลุกขึ้นนั่ง?"*
  - *"ปู่ตายสามปีแล้ว ใครยังจุดธูปในหิ้งพระทุกคืน?"*
  - *"ห่อข้าวเหนียววางใต้ต้นตาลทุกคืน ใครเป็นคนเอาไปกิน?"*
  - *"ถ้าคืนนี้คุณเห็นเงาใต้ถุนบ้านตัวเอง คุณจะลงไปดูไหม?"* (dạng "nếu là bạn")
  Câu hỏi phải **được đoạn chính trả lời dở dang** (người xem thấy chuyện lạ xảy ra) và **được video
  dài trả lời trọn**. Tránh câu chung chung (*"คุณเชื่อเรื่องผีไหม?"*), câu đã lộ đáp án, câu dài 2 vế.
  (Tuỳ chọn khác: `"clip"` = phát lại câu `hook_at` của video dài; `""` = bỏ móc.)
- **`hook_at`:** mốc giây lấy khung hình nền cho câu hỏi — khung hình ảnh mạnh nhất của đoạn, không lộ
  đáp án.
- **`hook_text`** = câu hỏi rút gọn, **2 dòng, mỗi dòng ≤ ~18 ký tự hiển thị**, xuống dòng bằng `\n`:
  `แมวดำข้ามศพ\nทำไมคนตายลุก?`, `ปู่ตายสามปี\nใครจุดธูป?`, `ห่อข้าวใต้ตาล\nใครเอาไปกิน?`.
  Tiếng Thái không có chữ hoa nên giữ nguyên chữ; không emoji; không lộ đáp án. `lam_short.py` tự ngắt
  dòng nếu quá ~18 ký tự hiển thị/dòng.
- **`outro_voice`:** 1–2 câu hỏi lửng **mới** (không lặp nguyên câu hỏi móc) xoáy sâu thêm + câu dẫn
  kênh: *"แล้วใครเป็นคนบอกทั้งหมู่บ้านว่าเขาเป็นปอบ? ฟังเรื่อง ปอบบ้านหนองแวง แบบเต็มๆ ได้ที่ช่องร้อยผีราตรี"*.
  Số viết bằng chữ Thái, không ký hiệu lạ, không chữ Latin/URL.
- **`outro_card`**: mặc định lấy từ `brand.json`: `["ดูเรื่องเต็ม", "<ชื่อเรื่อง>", "ที่ช่อง", "ร้อยผีราตรี", "<handle>"]`.
- **`long_url`**: link video dài khi đã đăng — ghi vào `short-mo-ta.txt`.

## 4. Lệnh

```bash
PY=.venv/Scripts/python.exe
S=.claude/skills/video-truyen-ma-thai
# 1) gợi ý 3 đoạn + ghi nháp short.json (chưa có thì mới ghi; --ghi-de để làm lại)
$PY -X utf8 $S/scripts/lam_short.py workspace/ten --goi-y
# 2) sửa hook_text / hook_voice / outro_voice / start-end trong short.json, rồi xuất
$PY -X utf8 $S/scripts/lam_short.py workspace/ten
#    -> workspace/ten/short.mp4 (1080x1920, 30 fps, H.264/AAC) + workspace/ten/short-mo-ta.txt
# thử nhanh 1 đoạn khác không sửa file: --start 418.8 --end 444.6
# short thứ 2 từ "_goi_y_khac": --config workspace/ten/short2.json -o workspace/ten/short2.mp4
```

Cần trong `.build/`: `timeline.json`, `mix.wav`, `narration.wav`, **`picture.mp4`** (hình chưa burn phụ
đề). File trung gian ở `.build/short/` (`short.ass`, `short_audio.wav`, `hook.png`, `end.png`, cache giọng
outro). Font Kanit trong `.build/short/fonts/` tự copy. Render ~30 s cho 1 short.

## 5. Đăng short (ghi sẵn trong `short-mo-ta.txt`, tiếng Thái)

- Tiêu đề: `[<string móc ngắn>] | [ชื่อเรื่อง] #shorts` (≤ 100 ký tự).
- YouTube Studio → short → **วิดีโอที่เกี่ยวข้อง** = video dài (hiện nút bấm sang bản dài); ghim bình
  luận *"ฉบับเต็ม: <ลิงก์>"*.
- Đăng short trong 24–48 giờ sau video dài; cùng lúc TikTok/Reels/Facebook. Muốn thêm short thì dùng
  `_goi_y_khac` trong `short.json` (mỗi video dài nên có 1–3 short, không trùng đoạn).

## 6. Soát trước khi giao

- [ ] Xem contact-sheet 5–6 khung: chữ móc không tràn 3 dòng, chữ Thái đủ dấu, phụ đề không chạm
      hình/không bị đẩy lệch, không còn watermark cụt, thẻ cuối đọc rõ (`ดูเรื่องเต็ม` + tên truyện + `ร้อยผีราตรี`).
- [ ] Short mở bằng **câu hỏi móc** (kết thúc `?`, ≤ 5 s, vào tiếng ngay khung đầu); `hook_text` là bản
      rút gọn của câu hỏi.
- [ ] Short ≤ 60 s; đoạn chính kết ở câu chốt, **không lộ lật mặt**.
- [ ] Nghe đoạn nối móc → đoạn chính → thẻ cuối: không vấp tiếng, giọng outro cùng mức giọng chính.
- [ ] `short-mo-ta.txt` đã thay `[DÁN LINK VIDEO DÀI]` khi có link; chữ Thái trong mô tả đúng chính tả.
