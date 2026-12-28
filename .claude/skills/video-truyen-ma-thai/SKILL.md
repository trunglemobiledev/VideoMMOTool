---
name: video-truyen-ma-thai
description: >-
  Làm video truyện ma hoạt hình 2D bằng tiếng Thái cho kênh ร้อยผีราตรี, bối cảnh Isan
  (อีสาน). Dùng khi cần viết kịch bản truyện ma Thái, tạo giọng đọc Piper, thiết kế âm
  thanh, làm phụ đề karaoke, dàn cảnh, xuất video ngang 16:9 và Short dọc 9:16. Video
  dài của kênh 20–28 phút, mở bằng tên kênh và tên truyện, tiếp đến luật dân gian Thái, lời kể của nhiều
  nhân chứng và cú lật mặt. Short tối đa 60 giây, mở bằng câu hỏi và dừng trước khi
  lộ đáp án. Dùng video-truyen-ma-hoat-hinh cho truyện ma tiếng Việt.
---

# Truyện ma hoạt hình 2D — bản TIẾNG THÁI (kênh ร้อยผีราตรี)

Bản clone của `video-truyen-ma-hoat-hinh`, chuyển toàn bộ ngôn ngữ, giọng đọc, chữ viết, bối cảnh,
trang phục và phong tục sang **Thái Lan (vùng อีสาน — Đông Bắc)**. Công thức kể (mở màn luật dân
gian → nhiều lời kể → lật mặt → CTA → cảm ơn + kêu gọi gửi truyện) giữ nguyên; mọi thứ khác là Thái.

> **Thương hiệu kênh (`assets/brand.json`):** tên kênh đã chốt là **ร้อยผีราตรี** ("trăm chuyện ma đêm").
> Bộ nhận diện và bản thu giới thiệu kênh nằm trong `workspace/truyenthailan/`.
> Mọi mẫu câu mở/đóng/CTA/short/mô tả lấy từ `assets/brand.json`, không viết cứng. Lưu ý: giọng
> Piper tiếng Thái (kiểu MMS) **không đọc được chữ Latin**, nên lời đọc chỉ nói "ทางอีเมลที่อยู่ใต้คลิป
> / ทิ้งไว้ในช่องคอมเมนต์", còn địa chỉ email hiện bằng chữ trong mô tả video + thẻ cuối short.

## ADN của format (tiếng Thái)

0. **Nhịp 0 — chào kênh + đọc tên truyện (~10-15 s):** narrator đọc mẫu `opening_template`
   (`"ร้อยผีราตรี คืนนี้ เราจะเล่าเรื่อง {title} ให้คุณฟัง"` hoặc `opening_template_alt`) ở đoạn đầu
   của `script.json`, với `{title}` là tên truyện tiếng Thái, rồi nghỉ 0,8-1,0 s. Bản thu giới thiệu
   kênh `workspace/truyenthailan/gioi-thieu-kenh.wav` lấy lời từ `opening_channel`. Song song hiện
   khối tiêu đề đầu video: kicker tên kênh (vàng) → tên truyện (kem, lớn)
   → địa danh + năm Phật lịch (trắng; vd `บ้านหนองแวง จ.ขอนแก่น — พ.ศ. 2526`), sinh bằng
   `scripts/lam_tieu_de.py`. Watermark tên kênh (`watermark` trong brand.json) góc phải trên suốt video.
1. **Kiểu truyện "Rashomon dân gian Thái":** biến cố kỳ dị trong một đêm, kể lại qua 4-5 nhân chứng,
   lật mặt ở lời kể cuối; thủ phạm là người sống, hồn ma chỉ thi hành luật trời/công bằng.
   **Cái sợ Thái dùng được:** ผีปอบ (ma ăn nội tạng, ẩn trong người sống), กระสือ (đầu bay với
   ruột gan lúc đêm), ผีตายทั้งกลม (hồn người chết mang thai), ผีพราย/ผีน้ำ, ผีบ้านผีเรือน, เปรต
   (quỷ khổng lồ miệng nhỏ), ผีโป่งค่าง, คำสาป/ของขลัง, หมอผี/หมอขวัญ, วัด + พระ, ฝังศพ/เผาศพ ở
   ป่าช้า, ศาลพระภูมิ, ผ้าบังสุกุล, ตุง, ข้าวเหนียว/ปลาร้า, หมาก (trầu).
2. **Mở màn 60 giây là luật Thái:** câu đầu là tục lệ/điều kiêng kỵ nghe như thật (ở quê tôi, khi có
   người chết bất thường người ta không gọi bác sĩ mà gọi หมอผี; khi đêm xuống phải giấu ผ้าถุง
   / đồ của người mất; không được để con mèo đen nhảy qua mặt người chết…), tả cái sợ cụ thể, rồi
   kẹp lời khai cá nhân ("ปีที่ผมอายุ 12 ขวบ …") và lời hẹn nhiều lời kể ("ผมได้ฟังครบทั้งห้าคน
   และคำเล่าของคนสุดท้าย ทำให้ผมนอนไม่หลับไปทั้งสัปดาห์").
3. **Chi tiết quê Thái:** เรือนไทย/บ้านใต้ถุนสูง, โอ่งน้ำ, ครกตำข้าว, ไซดักปลา, แคร่, เสื่อ, หิ้งพระ,
   บาตร, ผ้าไหม, ผ้าถุง, เสื้อคอกลม+สไบ, ลายขิด, ตะกร้า, ควาย, นา, ต้นตาล, ต้นกล้วย, วัดกับเจดีย์,
   ป่าช้า, ศาลพระภูมิ, ตุง, ไฟฉาย, รถอีแต๋น. Chọn 2-3 **đồ vật chứng** xuất hiện ở mở màn → trả lại
   ở lật mặt. Năm dùng **Phật lịch** (พ.ศ. = năm dương + 543; 2026 → พ.ศ. 2569), địa danh thật
   vùng อีสาน (ขอนแก่น, อุดรธานี, สกลนคร, ร้อยเอ็ด, อุบลราชธานี, เลย…) hoặc tên làng hư cấu rõ ràng.
4. **Giọng đọc (xem `references/giong-noi-piper.md`):**
   - `narrator` — **`mms_male_narrator`** (nam 127 Hz, `length_scale` 1,05, `noise_scale` 0,4,
     `noise_w_scale` 0,5): mở đầu, dẫn chuyện, nhân chứng nam, lật mặt, CTA, cảm ơn, short.
   - Nhân chứng nữ / vai bà: **`tsync2`** (nữ 243 Hz — giọng ĐỌC RÕ nhất trong 6 giọng, Piper chính
     thức; `length_scale` 0,95 cho nữ trung niên, 1,08-1,15 cho bà/ยาย lớn tuổi). Muốn nghe rõ hơn
     nữa có thể dùng `tsync2` làm narrator chính (xem mục Mặc định).
   - Nhân vật phụ nam (nếu cần tách giọng, câu ngắn): `mms_male`; nữ phụ: `mms_female`.
   - Lời thoại không lồng tiếng riêng: ai đang kể thì giọng đó đọc; đoạn có `"label": "ยาย"` →
     phụ đề hiện nhãn vàng `| ยาย` + ngoặc kép “…”.
   - **Không bao giờ để chữ Latin trong lời đọc** (tên kênh, email, hashtag): Piper Thái sẽ bỏ qua
     hoặc đọc sai. Tên kênh viết bằng chữ Thái; email/URL chỉ để trên hình + mô tả.
5. **Nhịp tiếng Thái:** chữ Thái viết liền không có khoảng trắng giữa từ, **không dùng dấu chấm câu
   cuối câu** — người viết ngắt vế bằng **khoảng trắng** và xuống dòng. Tốc độ đo trên ví dụ: narrator
   ~4,3 âm tiết/giây khi đang nói (~16,5 ký tự hiển thị/s), `tsync2` ~3,2-3,4 âm tiết/s; lời đọc
   chiếm ~80-90 % thời lượng (khoảng lặng tiếng Thái ngắn). Thời lượng ước lượng: 15 phút ≈
   **3.500-3.900 âm tiết** (~16.000-18.000 ký tự Thái), 24 phút ≈ 5.700-6.200 âm tiết; luôn đo lại
   `timeline.json` sau khi sinh giọng. Cấu trúc nhịp 0 → mở màn → dựng truyện → 3-5 lời kể → lật mặt
   → kết/CTA → cảm ơn + kêu gọi gửi truyện.
6. **Âm thanh:** y như bản gốc — drone/ambient trầm cực khẽ (~-19 dB dưới giọng), riser trước câu
   sốc, gong/hit ở chuyển chương, tiếng động ít mà đúng chỗ; thư viện CC0 34 file trong
   `assets/sounds/` dùng lại nguyên. Xem `references/am-thanh.md`, `references/thu-vien-am-thanh.md`.
7. **Hình ảnh — bối cảnh Thái (xem `references/do-hoa-phu-de.md`):**
   - Vector phẳng kiểu cutout, viền đậm, đầu tròn, mắt chấm/tròn. Ban ngày sáng dịu, ban đêm tối
     om + đèn dầu/đèn bàn thờ vàng + vignette.
   - **Bộ set Thái sẵn trong `scripts/boi_canh_thai.py`** (`thai_sets()`): `ban_isaan_*`, `tai_thun_*`,
     `nai_ruen_*`, `wat_thai_*`, `pa_chaa_dem`, `thung_na_*`, `sala_*`, `san_phra_phum_*` — chèn
     thẳng vào `plan.json["sets"]` (cùng hệ toạ độ 1920×1080, engine `app/hv`).
   - **Bảng nhân vật Thái** (`thai_cast()`): dùng `top: "pha_sin"` (áo + ผ้าถุง, `bottom_color` là màu
     ผ้าถุง) và `top: "thai_blouse"` (áo + สไบ) đã thêm vào `app/hv/chars.js`, `top: "robe"` màu
     #d98a2b cho nhà sư, `hair: "bald"`; còn lại dùng nguyên từ vựng cũ.
   - Phụ đề karaoke chữ trắng đậm, viền đen, đáy khung, tối đa 2 dòng, sáng dần **theo từng TỪ tiếng
     Thái** (tách từ bằng PyThaiNLP); font **Kanit** (SemiBold cho phụ đề, ExtraBold cho tiêu đề/thẻ
     short, `assets/fonts/Kanit-*.ttf`); nhãn tên vàng `| ชื่อ` cho lời thoại.
8. **Kết:** hình đời thường bình yên (ngôi nhà sàn, khói bếp, ผ้าถุง phơi, trâu về chuồng) → câu hỏi
   đạo đức cho khán giả (`cta_question_template` trong brand.json, 2-3 lựa chọn, không giải đáp) →
   `ending_thanks_template` + `ending_contribution_template` (cảm ơn + kêu gọi gửi truyện qua email
   hiện trên hình/mô tả + bình luận). Nhạc giữ nhẹ, fade out 2-3 s.
9. **Short kéo khách (bắt buộc mỗi lần xuất video dài):** 1080×1920, 45-59 s, cắt đoạn cuốn nhất
   **trước lật mặt**; mở bằng **câu hỏi móc tiếng Thái** kết thúc bằng `?` (vd `"แมวดำกระโดดข้ามศพ
   ทำไมคนตายถึงลุกขึ้นนั่ง?"`), `hook_text` 2 dòng in hoa/ngắn gọn, kết ở câu lửng, thẻ cuối `ดูเรื่องเต็ม`
   + tên truyện + `ที่ช่อง` + tên kênh. Chi tiết `references/short-video.md`.

## Quy trình sản xuất

Mỗi tập của ร้อยผีราตรี là thư mục riêng trong `workspace/truyenthailan/`, chứa `script.json`, `cues.json`, `.build/`,
`plan.json`, `picture.mp4`, `video.mp4`, `short.mp4`, `short.json`, `short-mo-ta.txt`.
Luôn chạy Python trong `.venv` kèm `-X utf8`. `S=.claude/skills/video-truyen-ma-thai`.

1. **Chốt đề bài nhanh** (thiếu mới hỏi): thời lượng 20–28 phút với series ร้อยผีราตรี, 16:9, tiếng Thái, địa danh
   อีสาน cụ thể + năm พ.ศ., loại ma (ปอบ/กระสือ/ผีตายทั้งกลม/…), 4 lời kể.
2. **Viết kịch bản** (`references/kich-ban.md`, mẫu `assets/example/script.json`): nhịp 0 đọc tên
   kênh + tên truyện; mỗi đoạn `{"speaker", "text"}`, tuỳ chọn `"label": "ป้านวล"`, `"pause"`.
   **Viết text kiểu Thái, không có dấu chấm cuối câu:** ngắt vế bằng khoảng trắng, xuống dòng để
   ngắt câu/cảnh; **không viết số bằng chữ số** (script tự đổi 12 → สิบสอง nhưng nên viết chữ Thái
   cho chắc, nhất là năm พ.ศ.); tránh `ๆ` dính sau từ script tự khai triển; không ngoặc kép/emoji
   trong lời đọc; nhân vật nào nói thì gán `speaker` của nhân vật đó (tên speaker khai báo trong
   `voices`, trỏ tới giọng trong `data/piper-th`).
3. **Sinh lời đọc Piper Thái:**
   ```bash
   $PY -X utf8 $S/scripts/piper_timeline.py workspace/<ten-video>/script.json -o workspace/<ten-video>/.build
   ```
   → `.build/clips/`, `narration.wav` (22.050 Hz), `timeline.json` (mốc câu, `syl` âm tiết,
   `syl_per_sec`, cảnh báo chữ Latin).
4. **Âm thanh:** `scripts/audio_design.py` như cũ (tự sinh bed/cue hoặc thư viện CC0 qua `cues.json`).
5. **Dàn cảnh, phụ đề, tiêu đề, xuất hình** (`references/do-hoa-phu-de.md`):
   - Dựng `plan.json` cho engine `app/hv` (mẫu nhanh: `python -X utf8 $S/scripts/boi_canh_thai.py preview <thư-mục>` để xem bộ set + cast Thái).
   - `"watermark"` trong `plan.json` = `watermark` trong `assets/brand.json` (mặc định `ร้อยผีราตรี`).
   - Phụ đề: `$PY -X utf8 $S/scripts/lam_phu_de.py workspace/<ten-video>/.build -o workspace/<ten-video>/.build/subs.ass`
   - Tiêu đề: `$PY -X utf8 $S/scripts/lam_tieu_de.py workspace/<ten-video>/.build --title "ปอบบ้านหนองแวง" --location "บ้านหนองแวง จ.ขอนแก่น — พ.ศ. 2526"`
   - Render hình `picture.mp4` (chưa burn phụ đề — giữ lại cho short), burn `subs.ass` + `titles.ass`
     với `fontsdir=$S/assets/fonts`, ghép `mix.wav` → `video.mp4` (1280×720 hoặc 1920×1080, 30 fps).
6. **Short:** `lam_short.py workspace/<ten-video> --goi-y` → đọc 3 gợi ý, viết lại `hook_voice` /
   `hook_text` / `outro_voice` tiếng Thái → `lam_short.py workspace/<ten-video>`.
7. **Soát trước khi giao:** `scripts/kiem_tra_plan.py plan.json` (lỗi `look` chuỗi làm mất 2 mắt…);
   xem contact-sheet ảnh thế (**cận mặt từng nhân vật đủ 2 mắt**, chữ Thái không vỡ dấu, xuống dòng
   không tách phụ âm khỏi nguyên âm/dấu thanh); đo tốc độ trong `timeline.json`; nghe thử giọng
   bằng Whisper (`language="th"`, xem `references/giong-noi-piper.md` mục 6); kiểm short ≤ 60 s,
   không lộ đáp án. **Báo đường dẫn `video.mp4` + `short.mp4`, thời lượng, đoạn cắt short, phần còn thiếu.**

## Lệnh hay dùng

```bash
PY=<repo>/.venv/Scripts/python.exe
S=.claude/skills/video-truyen-ma-thai

$PY -X utf8 $S/scripts/piper_timeline.py workspace/ten/script.json -o workspace/ten/.build
$PY -X utf8 $S/scripts/audio_design.py workspace/ten/.build --cues workspace/ten/cues.json -o workspace/ten/.build/mix.wav
$PY -X utf8 $S/scripts/lam_phu_de.py workspace/ten/.build -o workspace/ten/.build/subs.ass
$PY -X utf8 $S/scripts/lam_tieu_de.py workspace/ten/.build --title "ชื่อเรื่อง" --location "บ้าน... จ.ขอนแก่น — พ.ศ. 2526"
$PY -X utf8 $S/scripts/lam_short.py workspace/ten --goi-y
$PY -X utf8 $S/scripts/lam_short.py workspace/ten
$PY -X utf8 $S/scripts/kiem_tra_plan.py workspace/ten/.build/plan.json
$PY -X utf8 $S/scripts/boi_canh_thai.py list
$PY -X utf8 $S/scripts/boi_canh_thai.py preview workspace/ten/anh-the
```

Ví dụ nhanh 97 giây, 3 giọng: copy `assets/example/script.json` vào workspace mới rồi chạy các lệnh trên
(chưa có `picture.mp4` thì sinh video nền màu bằng ffmpeg để thử).

## Mặc định của skill

- **Giọng kể chính:** `mms_male_narrator` (nam, 127 Hz, `length_scale` 1,05, `noise_scale` 0,4,
  `noise_w_scale` 0,5) — đã đo: hạ noise giúp Whisper khớp từ 0,77 lên ~0,82-0,83/câu. Đổi bằng
  `tsync2` (`length_scale` 0,95) nếu ưu tiên nghe rõ tuyệt đối (0,97/câu) — khi đó nhân chứng nam
  có thể dùng `mms_male_narrator` hoặc `mms_male`. Có thể đổi giọng ngay trong `script.json` (`voices`) hoặc `data/piper-th/voices.json`.
- **Giọng nữ:** `tsync2` (nữ, 243 Hz) cho nhân chứng nữ trung niên (0,95) và bà/ยาย lớn tuổi (1,08-1,15);
  `mms_female` dự phòng khi cần giọng nữ thứ hai. Không có giọng nữ trầm: vai bà già = `tsync2` đọc chậm lại.
- **Nhịp / khoảng lặng:** `sentence_silence` 0,32 (hết câu do xuống dòng/. ! ?), `clause_silence` 0,2
  (hết vế do khoảng trắng — tiếng Thái viết liền), `paragraph_silence` 0,55; chuyển chương 0,8-1,2 s.
- **Độ dài câu/vế:** ≤ 58 ký tự hiển thị (mặc định `--max-chars`); phụ đề ≤ 2 dòng × ~40 ký tự.
- **Phụ đề:** font `Kanit SemiBold` 34 px (720p) / nhân theo chiều cao; nhãn vàng `| Tên`; ngoặc kép
  tiếng Thái “…” cho lời thoại.
- **Tiêu đề video:** `[Tình huống kỳ dị tiếng Thái], [chi tiết chí mạng] - [Tên truyện]` (in Thái,
  có thể kèm 1 từ khoá như #เรื่องผี). Mô tả tiếng Thái: tóm tắt 3 đoạn + `⏱ ตอน` kèm mốc chương
  thật + dòng `🎧 ฟังด้วยหูฟัง ตอนกลางคืน` + kêu gọiติดตาม/ส่งเรื่อง + **1 dòng nhỏ cuối** disclaimer
  trong `brand.json` (`disclaimer`).
- **Bản quyền giọng:** cả 6 giọng Piper Thái trong `data/piper-th` đều **CC BY-NC (phi thương mại)**;
  4 giọng `mms_*` theo tác giả được fine-tune từ Play.ht. Bật kiếm tiền YouTube = dùng thương mại →
  phải báo người dùng và cân nhắc giọng khác có giấy phép rõ ràng.
- **Watermark + tiêu đề + short:** lấy từ `assets/brand.json`; đổi tên kênh/handle/email ở đó là cả
  hệ thống đổi theo (lưu ý: `handle` hiện đang trống, `email` đang giữ email cũ — chốt lại trước khi đăng).

## Đọc trước khi làm

| File | Nội dung |
|---|---|
| `references/kich-ban.md` | Công thức viết kịch bản tiếng Thái: nhịp 0, 4 lời kể, lật mặt, CTA, văn phong, mẫu `script.json` |
| `references/giong-noi-piper.md` | Dàn giọng Piper tiếng Thái, bảng vai, cài lại giọng (`tltk`, `unicode-rbnf`, `pythainlp`), canh tốc độ, viết text cho TTS Thái, soát lỗi bằng Whisper (`language="th"`) |
| `references/am-thanh.md` | Nhạc nền/hiệu ứng, mức trộn, `cues.json` (dùng chung số đo với bản gốc, đã kiểm trên bản Thái) |
| `references/thu-vien-am-thanh.md` | 34 nhạc nền/hiệu ứng CC0 trong `assets/sounds/` |
| `references/do-hoa-phu-de.md` | Bảng màu, bộ bối cảnh Thái/อีสาน, nhân vật Thái, phụ đề tiếng Thái, quy trình dựng hình |
| `references/short-video.md` | Short dọc 9:16 tiếng Thái: cấu trúc móc → đoạn chính → thẻ cuối, `short.json`, đăng short |
| `references/phan-tich-video-mau.md` | Số đo công thức từ video mẫu gốc + đối chiếu với bản Thái đã đo (97 s ví dụ) |
| `assets/brand.json` | Nhận diện kênh Thái: tên, watermark, mẫu câu mở/đóng/CTA/short, mô tả (cần chốt handle/email) |
| `assets/voices.json` | Dàn giọng Piper Thái + `length_scale`, `noise_scale`, giấy phép |
| `assets/fonts/` | Kanit SemiBold / Bold / ExtraBold (OFL) + `OFL.txt` |
| `assets/sounds/` | 34 file CC0 + `am-thanh.json` + trang nghe thử |
| `assets/example/script.json` | Ví dụ 97 giây, 3 giọng (`mms_male_narrator` + 2× `tsync2`), có nhãn `ป้านวล`, `ยาย` |
| `scripts/thai_text.py` | Tách từ/âm tiết Thái (PyThaiNLP), chuẩn hoá số/ๆ/ký tự cho Piper, cắt câu, xuống dòng |
| `scripts/piper_timeline.py` | Sinh lời đọc nhiều giọng Piper Thái + `timeline.json` |
| `scripts/audio_design.py` | Nhạc nền drone + hiệu ứng tự sinh + thư viện CC0, trộn `mix.wav` |
| `scripts/lam_phu_de.py` | `subs.ass` karaoke tiếng Thái (từng từ, nhãn vàng) |
| `scripts/lam_tieu_de.py` | `titles.ass` khối tiêu đề đầu video tiếng Thái (Kanit) |
| `scripts/lam_short.py` | Gợi ý đoạn cuốn nhất (`--goi-y`) + xuất `short.mp4` 1080×1920 + `short-mo-ta.txt` tiếng Thái |
| `scripts/boi_canh_thai.py` | Bộ set SVG Thái/อีสาน (`thai_sets()`), bảng nhân vật Thái (`thai_cast()`), `preview` chụp ảnh thử |
| `scripts/kiem_tra_plan.py` | Soát `plan.json` trước render (lỗi `look`, thiếu cast/set, watermark khác brand) |
| `../video-truyen-ma-hoat-hinh/` | Bản gốc tiếng Việt (chỉ để đối chiếu khi cần) |

## Ranh giới

- Không sao chép lời kể/tên nhân vật riêng của video mẫu gốc; truyện Thái là truyện mới (hoặc dịch
  lại truyện người dùng cung cấp). Chỉ dùng chi tiết đời thường có thật, tránh gán tội cho người
  thật/tên thật (nhất là tên nhà sư, หมอผี, người mất…); năm พ.ศ. và địa danh chỉ để tạo bối cảnh.
- Cuối mô tả luôn có 1 dòng nhỏ ghi rõ hư cấu từ lời kể dân gian (mẫu `disclaimer` trong brand.json).
- **Giấy phép giọng phi thương mại (CC BY-NC / CC BY-NC-SA)** — báo rõ trước khi dùng cho kênh bật kiếm tiền.
- Kết thúc luôn báo sự thật: video đã xuất chưa, thời lượng thật, đâu còn là ảnh thế/placeholder.
