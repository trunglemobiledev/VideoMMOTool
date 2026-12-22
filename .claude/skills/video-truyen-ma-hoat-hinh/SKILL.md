---
name: video-truyen-ma-hoat-hinh
description: Công thức làm video "truyện ma hoạt hình 2D" cho kênh Bách Quỷ Dạ Hành (15-25 phút, ngang 16:9; học theo phong cách mẫu của kênh Bách Quỷ Dân Gian): đầu video đọc tên kênh + tên truyện sắp kể, mở bằng luật dân gian rồi kể vụ án tâm linh qua nhiều lời kể nhân chứng, lật mặt ở lời kể cuối, kết bằng câu hỏi cho khán giả, cảm ơn và kêu gọi gửi truyện/video; đồ họa vector phẳng tối, watermark BÁCH QUỶ DẠ HÀNH góc phải trên, phụ đề trắng karaoke có nhãn tên nhân vật màu vàng; giọng kể nam trầm + đổi giọng nữ cho chương của nhân chứng (Piper TTS cài sẵn trong data/piper), nhạc nền drone trầm rất khẽ và tiếng động rải rác. Dùng skill này khi người dùng muốn viết kịch bản, tạo giọng đọc, thiết kế âm thanh/hiệu ứng, làm phụ đề hay sản xuất video truyện ma hoạt hình 2D dạng nhiều góc nhìn; khi họ đưa một video mẫu kiểu này và nói "làm video giống vậy"; hoặc khi cần nối tiếp/hoàn thiện một series truyện ma dân gian. Không dùng cho truyện kể ngắn cắt dán giấy (video-cat-dan-giay) hay video giải thích khoa học/đời sống.
---

# Video truyện ma hoạt hình 2D — định dạng "nhiều lời kể + lật mặt"

Skill được đúc kết từ việc bóc một video mẫu 24 phút của kênh **Bách Quỷ Dân Gian**:
*"Đêm canh xác ông nội, con mèo đen nhảy qua quan tài — Quỷ nhập tràng kỳ truyện"*
(23:59, 1280×720, 30 fps, ~137.000 lượt xem). Số đo chi tiết nằm ở
`references/phan-tich-video-mau.md`.

> **Thương hiệu kênh áp dụng:** **BÁCH QUỶ DẠ HÀNH** (`assets/brand.json` — tên kênh, watermark,
> email, mẫu câu mở/đóng). Mọi video mới đều: đầu video **đọc tên kênh + tên truyện sắp kể**;
> watermark `BÁCH QUỶ DẠ HÀNH` góc phải trên; cuối video **cảm ơn + kêu gọi khán giả gửi truyện /
> video kỳ lạ** (email hoặc bình luận).

## ADN của format

0. **Mở đầu: chào kênh + đọc tên truyện sắp kể (nhịp 0, ~10-14 giây):**
   - Câu mở đầu do narrator đọc, trước khi vào luật dân gian: *"Bách Quỷ Dạ Hành. Hôm nay, chúng
     tôi kể bạn nghe chuyện [Tên truyện]."* (biến thể: *"Chào bạn, đến với Bách Quỷ Dạ Hành. Đêm
     nay là chuyện [Tên truyện]."*). Nghỉ 0,8-1,0 s rồi mới cắt sang luật/lore.
   - Song song trên hình, 1,3-5,6 s đầu hiện khối tiêu đề góc trái trên gồm 3 dòng: kicker
     `BÁCH QUỶ DẠ HÀNH` (vàng, nhỏ) → **tên truyện** (kem, lớn) → địa danh + năm (trắng, giãn
     chữ). Sinh tự động bằng `scripts/lam_tieu_de.py` từ `assets/brand.json`.
   - **Watermark góc phải trên suốt video: `BÁCH QUỶ DẠ HÀNH`** (in hoa, trắng 55-65%, đậm).

1. **Kiểu truyện: "Rashomon dân gian"** — một biến cố kỳ dị xảy ra trong một đêm, kể đi kể lại
   qua 4-5 nhân chứng. Mỗi người chỉ giữ một mảnh; nguyên nhân và động cơ thật chỉ lộ ra ở
   **lời kể cuối cùng** (thường là người lớn tuổi nhất / gần nhân vật chính nhất). Thủ phạm
   không phải ma mà là người sống; con ma lại là một thế lực "có lý", có tình.
2. **Mở màn 60 giây là luật:** câu đầu nêu tục lệ/luật dân gian có mùi thật ("Ở quê tôi, nhà nào
   có người mất, việc đầu tiên người ta làm không phải là khóc, mà là nhốt mèo."), tả cái sợ
   cụ thể, rồi kẹp ngay lời khai cá nhân: *"Năm tôi 12 tuổi, ông nội tôi mất… và ông tôi đã đứng
   dậy."* Kết bằng lời hứa có nhiều lời kể: *"Tôi đã nghe đủ năm lời kể. Lời kể cuối cùng làm tôi
   không ngủ được suốt một tuần."*
3. **Chắt chiu chi tiết quê miền Tây:** bộ ván, hũ rượu thuốc, một chân cơm cắm đôi đũa, áo bà ba,
   khăn rằn, cây mãng cầu, con mèo Mun, rượu thuốc ông uống mỗi tối, hai mẫu vườn. Một đồ vật
   "chứng" xuất hiện ở mở đầu thì trả lại ở cuối (chung rượu, con mèo, cái hũ).
4. **Giọng đọc và cách xen giọng:**
   - **Giọng kể chính (nam trầm ~110 Hz):** đọc lời dẫn chuyện, chương 1-4, lời kể ông Ẩn &
     chú Út, đoạn lật mặt và câu hỏi cuối. Ngôi thứ nhất "tôi", câu ngắn, nhịp chậm.
   - **Đổi giọng xưng danh cho chương nhân chứng:** chương "Lời kể cô Tư" đổi hẳn sang giọng
     nữ (~193 Hz); chương "Lời kể bà nội" thành cuộc đối đáp **nữ lớn tuổi (~175 Hz)** ↔ nam
     kể chính (bà nội nói, tôi hỏi/chen bình). Hết chương nhân chứng, giọng nam kể chính quay lại.
   - **Lời thoại trong truyện:** không tách thêm diễn viên lồng tiếng; nhân vật nào đang kể thì
     giọng đó đọc luôn câu thoại. Khi lên phụ đề, câu thoại có **nhãn tên vàng** ở trên và đặt
     trong ngoặc kép; lời dẫn không có nhãn.
5. **Nhịp:** 15-16,5 ký tự/giây (≈ 900-1000 ký tự/phút), ~76% thời lượng là lời đọc; khoảng lặng
   giữa câu rất ngắn (trung vị 0,37 s; hiếm khi quá 1 s). 24 phút ≈ 22.400 ký tự (~4.000-4.300
   chữ) chia 1 mở màn + 3-4 nhịp dựng truyện + 4 chương lời kể + kết 2 phút.
6. **Âm thanh:** giọng khô, rõ, nổi trội; nền là **drone/ambient trầm cực khẽ (~-19 dB dưới
   giọng), gần như không giai điệu**; thỉnh thoảng có **riser/whoosh** trước khi lộ chi tiết
   gây sốc và **gong/hit trầm** ở chuyển chương; tiếng động thật thà, ít (mèo kêu, chân trần lẹp
   xẹp, sấm mưa, tiếng đồng hồ, tiếng cửa). Toàn bộ gần như mono-compatible, độ lớn rất đều
   (-21,3 LUFS, LRA 1,9 LU).
7. **Hình ảnh:** hoạt hình vector phẳng kiểu cắt dán, viền đậm, nhân vật đầu tròn, mắt chấm,
   tay chân ngắn; ban ngày tươi, ban đêm nhà tối om chỉ có đèn dầu/đèn bàn thờ vàng ấm + vignette
   nặng. ~150-190 cảnh trong 24 phút (≈ 8-9 giây/cảnh), cảnh bám câu/ý trong lời đọc; cắt dứt
   khoát, cận mặt nhân vật khi nói, cận đồ vật khi quan trọng. Mở đầu có tiêu đề + tỉnh/thành
   ở góc trái trên; watermark kênh góc phải trên; phụ đề chữ trắng đậm bo tròn, viền đen, đáy
   khung, sáng dần theo từng chữ (karaoke), tối đa 2 dòng.
8. **Kết (CTA + cảm ơn + kêu gọi đóng góp):** khép lại bằng hình ảnh đời thường bình yên đầy
   ám ảnh (bà nội nuôi con mèo đen mới), rồi **câu hỏi đạo đức gửi khán giả** ("Nếu bạn là bà nội,
   bạn sẽ làm gì? Báo công an, im lặng, hay làm như bà? Để lại câu trả lời ở phần bình luận
   nhé.") — không giải đáp. **Sau câu hỏi CTA là lời cảm ơn + kêu gọi đóng góp**, vẫn giọng
   narrator chính:
   - *"Cảm ơn bạn đã nghe hết chuyện [Tên truyện]."*
   - *"Nếu bạn từng gặp chuyện kỳ lạ ở quê mình, hoặc có video, câu chuyện muốn gửi, hãy kể lại
     cho Bách Quỷ Dạ Hành qua email steventran9697@gmail.com, hoặc để lại ở phần bình luận. Biết
     đâu chuyện của bạn sẽ là tập tiếp theo."*
   - Nhạc nền giữ nhẹ -19 dB và fade out 2-3 s cuối; hình có thể giữ cảnh tối bình yên + fade đen.

## Quy trình sản xuất

Mỗi video là một thư mục `workspace/<ten-video>/` chứa `script.json`, `cues.json` (tuỳ chọn),
`.build/`, `storyboard.json`, `video.mp4`. Luôn chạy Python trong `.venv` kèm `-X utf8`.

1. **Chốt đề bài nhanh** (nếu thiếu mới hỏi, còn không tự quyết): 10-24 phút, 16:9, tiếng Việt,
   địa phương cụ thể (Đồng Tháp, Cần Giuộc–Long An, Sóc Trăng…), mốc thời gian (năm 1973,
   thập niên 1970, hôm nay…), 4 lời kể. Ghi rõ bối cảnh lịch sử chỉ 1-2 câu trong lời mở.
2. **Viết kịch bản** theo `references/kich-ban.md`: mở script bằng **nhịp 0** — narrator đọc
   tên kênh + tên truyện sắp kể theo mẫu `assets/brand.json` (`"Bách Quỷ Dạ Hành. Hôm nay,
   chúng tôi kể bạn nghe chuyện …"`, pause 0,9 s) rồi mới vào luật dân gian. Chọn cái sợ dân
   gian (quỷ nhập tràng, ma dấu tâm, ma da, ma giấu, bóng đè, cô hồn bến đò…), thiết kế đồ vật
   chứng, chia mục tiêu ký tự theo thời lượng (10 phút ≈ 9.700 ký tự; 15 phút ≈ 14.500; 24 phút
   ≈ 22.500 — đã tính ~150 ký tự mở/đóng), định rõ speaker từng đoạn: `narrator`, `co_tu`,
   `ba_noi`… Viết câu thoại có ngoặc kép, số viết bằng chữ cho Piper. **Kết script** sau câu hỏi
   CTA phải có lời **cảm ơn + kêu gọi khán giả gửi truyện/video đóng góp** (email + bình luận)
   theo `assets/brand.json`.
3. **Sinh lời đọc bằng Piper** (`references/giong-noi-piper.md`): chọn dàn giọng trong
   `data/piper/voices.json` (đã cài sẵn: **narrator mặc định `ngocngan3701`**; thay thế `taian2`;
   chuyên đoạn siêu trầm `duyoryx3175`; nữ `mytam2`, `vietthao3886`, `ngoc_huyen`), rồi chạy:
   ```bash
   $PY -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/piper_timeline.py \
       workspace/<ten-video>/script.json -o workspace/<ten-video>/.build
   ```
   Script cắt câu, tổng hợp từng câu (cache), chèn khoảng lặng 0,32 s / 0,55 s, sinh
   `.build/clips/`, `.build/narration.wav`, `.build/timeline.json` (mốc từng câu, từng đoạn,
   từng chương). Soát lỗi bằng Whisper (`references/giong-noi-piper.md` mục "Soát lỗi").
4. **Thiết kế âm thanh** (`references/am-thanh.md`): chạy:
   ```bash
   $PY -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/audio_design.py \
       workspace/<ten-video>/.build --cues workspace/<ten-video>/cues.json \
       -o workspace/<ten-video>/.build/mix.wav
   ```
   Script sinh nền drone trầm + riser/hit/gong/thunder/heartbeat/wind/whisper/footsteps tự sinh
   (không bản quyền) và trộn dưới giọng ~19 dB. Không có `cues.json` thì tự đặt gong+riser ở
   chuyển chương; muốn đúng chất video mẫu hãy tự đánh dấu thêm 3-6 cue lên các câu gây sốc.
5. **Dàn cảnh, phụ đề, mark kênh & xuất hình** (`references/do-hoa-phu-de.md`):
   - `plan.json` luôn có `"watermark": "BÁCH QUỶ DẠ HÀNH"` (mark kênh góc phải trên suốt video).
   - Sinh phụ đề karaoke từ `timeline.json` bằng `scripts/lam_phu_de.py` (chữ trắng sáng dần,
     nhãn tên vàng khi đoạn có `"label"`).
   - Sinh khối tiêu đề đầu video bằng `scripts/lam_tieu_de.py` (kicker `BÁCH QUỶ DẠ HÀNH` + tên
     truyện + địa danh, hiện ~1,3-5,6 s đầu — đúng lúc narrator đọc tên chuyện).
   - Dựng từng cảnh vector phẳng 6-10 giây khớp mốc câu; ghép `mix.wav` với hình; burn
     `subs.ass` + `titles.ass` (fontsdir skill) rồi fade mở/đóng; xuất 1280×720 (hoặc 1920×1080),
     30 fps, H.264/AAC, âm thanh dual-mono.
6. **Soát trước khi giao:** chạy `scripts/kiem_tra_plan.py` trên `plan.json` (bắt lỗi `look` là
   chuỗi làm mất 2 mắt nhân vật, thiếu cast/set, sai expr/pose…); xem contact-sheet ảnh thế (mỗi
   1-2 phút/cảnh) **nhất là cận mặt từng nhân vật phải đủ 2 mắt**; nghe/kiểm lời đọc, đối chiếu
   mốc chương trong mô tả video, kiểm tra phụ đề không tràn 2 dòng, nhãn tên đúng người nói, nhạc
   không lấn giọng. Báo đường dẫn file, thời lượng, những gì còn thiếu.

## Lệnh hay dùng

```bash
PY=<repo>/.venv/Scripts/python.exe
S=.claude/skills/video-truyen-ma-hoat-hinh

# 1) Lời đọc nhiều giọng + timeline (thử nhanh vài đoạn: --only 0,1,5)
$PY -X utf8 $S/scripts/piper_timeline.py workspace/ten/script.json -o workspace/ten/.build
# 2) Nền + hiệu ứng + trộn
$PY -X utf8 $S/scripts/audio_design.py workspace/ten/.build --cues workspace/ten/cues.json
# 3) Phụ đề ASS karaoke (nhãn vàng cho đoạn có "label")
$PY -X utf8 $S/scripts/lam_phu_de.py workspace/ten/.build -o workspace/ten/.build/subs.ass
# 3b) Khối tiêu đề đầu video (kicker BÁCH QUỶ DẠ HÀNH + tên truyện + địa danh)
$PY -X utf8 $S/scripts/lam_tieu_de.py workspace/ten/.build --title "Dấu tay trên ngực" --location "CÂY DỪA, LONG HỒ, VĨNH LONG — NĂM 1983"
# 4) Xem nhanh timeline (thời lượng, số câu, chương)
$PY -X utf8 -c "import json;t=json.load(open('workspace/ten/.build/timeline.json',encoding='utf-8'));print(t['total_duration'],t['chapters'],t['counts'])"
```

Thử nhanh toàn bộ chuỗi bằng ví dụ mẫu: `assets/example/script.json` (55 giây, 3 giọng, có
chuyển chương).

## Mặc định của skill

- **Giọng kể chính (mặc định):** **`ngocngan3701`** — giọng nam ấm, chậm rãi, hợp kể truyện ma,
  `length_scale` **0,98** (128 Hz, ~16,0 ký tự/s); dùng cho mở đầu, dẫn chuyện, toàn bộ lời kể của
  nhân chứng nam (ông Ẩn/chú Út…), tổng kết, CTA, cảm ơn + kêu gọi gửi truyện. **Thay thế:**
  `taian2` (nam trầm 120 Hz, 16,6 ký tự/s ở `length_scale` 1,19 — khi muốn đổi chất giọng kể);
  `duyoryx3175` (nam siêu trầm 94 Hz, `length_scale` 1,40) cho đoạn kinh dị/nặng.
- **Giọng nữ:** `mytam2` (espeak `vi-vn-x-south`, 210 Hz, 15,1 ký tự/s) cho cô Tư/nữ trung niên;
  `vietthao3886` (nữ trầm 165 Hz, chậm) cho bà nội/nữ lớn tuổi; `ngoc_huyen` dự phòng.
- **Nhịp:** câu 8-18 chữ, 1 câu = 1 cảnh nhỏ hoặc nửa cảnh; nhịp đọc ~15-16,5 ký tự/s; lặng
  giữa câu 0,28-0,4 s, hết đoạn 0,55-0,8 s, trước/sau chương 0,9-1,4 s.
- **Nhạc nền:** drone trầm < 300 Hz, gần như đơn kênh, -18 đến -20 dB dưới giọng, không giai
  điệu rõ; cue tăng dần trước câu sốc (riser 1,5-2,5 s) + hit/gong trầm; không dùng nhạc vui,
  không beat.
- **Hình:** 16:9; ban ngày sáng dịu, ban đêm xanh đen + đèn vàng; vignette 30-50%; viền nhân vật
  nâu đen 3-5 px; không texture thật, không phong cách 3D.
- **Actor trên engine HTML-video:** trường `look` luôn là **số** `-1` (trái) / `0` (giữa) / `+1`
  (phải); truyền chuỗi `"right"` sẽ thành `NaN` và làm nhân vật **mất cả 2 mắt** (trông như có 1
  con mắt giữa mặt). Trước khi render luôn chạy `scripts/kiem_tra_plan.py` trên `plan.json`.
- **Phụ đề:** trắng đậm, viền đen 5-6 px + bóng mờ, đặt giữa đáy (đáy chữ ở ~88-91% chiều cao),
  tối đa 2 dòng, mỗi dòng ≤ 42 ký tự; chữ chưa đọc mờ 55-65%, chữ đang đọc trắng 100%; lời
  thoại thêm nhãn `| Tên nhân vật` màu vàng ngay trên và ngoặc kép; watermark tên kênh góc phải
  trên; tiêu đề + tỉnh/thành hiện 1,5-5 s đầu.
- **Thương hiệu Bách Quỷ Dạ Hành (mặc định):** watermark `BÁCH QUỶ DẠ HÀNH` góc phải trên suốt
  video; đầu video narrator đọc *"Bách Quỷ Dạ Hành. Hôm nay, chúng tôi kể bạn nghe chuyện
  [Tên truyện]."* và overlay kicker `BÁCH QUỶ DẠ HÀNH` + tên truyện + địa danh khoảng
  1,3-5,6 s; cuối video sau câu hỏi CTA là *"Cảm ơn bạn đã nghe hết chuyện [Tên truyện]."* +
  kêu gọi gửi truyện/video về `steventran9697@gmail.com` hoặc bình luận. Toàn bộ mẫu câu, email,
  handle nằm trong `assets/brand.json`.
- **Tiêu đề & mô tả:** tiêu đề `[Tình huống kỳ dị], [chi tiết chí mạng] - [Tên truyện/series]`;
  mô tả 3 đoạn tóm tắt lừa được người đọc + danh sách CHƯƠNG có mốc thời gian + **1 dòng miễn
  trừ hư cấu ngắn, cỡ nhỏ cuối mô tả** (*"📌 Truyện hư cấu từ lời kể dân gian, thêm tình tiết
  cho hấp dẫn — không ám chỉ ai."* — không viết đoạn pháp lý dài dòng) + "nên nghe bằng tai
  nghe, vào ban đêm" + kêu gọi đăng ký / gửi truyện.

## Đọc trước khi làm

| File | Nội dung |
|---|---|
| `references/phan-tich-video-mau.md` | Bảng đo video mẫu: chương, tốc độ đọc, khoảng lặng, giọng, âm thanh, nhịp cảnh |
| `references/kich-ban.md` | Công thức nhịp 0 (đọc tên kênh + truyện) + 4 lời kể + mở màn + lật mặt + CTA + cảm ơn/kêu gọi gửi truyện; văn phong; biểu mẫu `script.json`; checklist |
| `references/giong-noi-piper.md` | Dàn giọng Piper đã cài, bảng vai, cách canh tốc độ, cách viết text cho TTS, soát lỗi |
| `references/am-thanh.md` | Thiết kế nhạc nền/hiệu ứng, mức trộn, mẫu `cues.json`, quy ước âm lượng |
| `references/do-hoa-phu-de.md` | Bộ màu, tạo hình nhân vật/bối cảnh, nhịp cảnh, phụ đề karaoke/nhãn tên, quy trình dựng hình |
| `scripts/piper_timeline.py` | Sinh lời đọc nhiều giọng + `timeline.json` từ `script.json` |
| `scripts/audio_design.py` | Sinh nhạc nền drone + hiệu ứng tự sinh, trộn `mix.wav` |
| `scripts/lam_phu_de.py` | Sinh `subs.ass` karaoke + nhãn tên vàng từ `timeline.json` |
| `scripts/lam_tieu_de.py` | Sinh `titles.ass` khối tiêu đề đầu video: kicker BÁCH QUỶ DẠ HÀNH + tên truyện + địa danh, hiện ~1,3-5,6 s |
| `assets/brand.json` | Nhận diện kênh **Bách Quỷ Dạ Hành**: tên kênh, watermark `BÁCH QUỶ DẠ HÀNH`, handle, email, mẫu câu mở (đọc tên kênh + truyện) và đóng (cảm ơn + kêu gọi đóng góp) |
| `scripts/kiem_tra_plan.py` | Soát `plan.json` trước khi render: bắt lỗi `look` dạng chuỗi gây mất 2 mắt, thiếu cast/set, expr/pose/talk sai, cảnh báo watermark không phải BÁCH QUỶ DẠ HÀNH |
| `assets/fonts/` | Font bo tròn đậm có dấu tiếng Việt: `BeVietnamPro-ExtraBold.ttf` (khuyên dùng), `Baloo2` |
| `assets/example/script.json` | Ví dụ script 3 giọng (narrator mặc định `ngocngan3701` 0,98) có nhịp 0 đọc tên kênh + truyện và đuôi cảm ơn + kêu gọi gửi truyện (~89 giây, kèm đoạn có nhãn "Bà nội") |

## Ranh giới

- Không sao chép lời kể, tên nhân vật, tình tiết riêng của kênh gốc; video mẫu chỉ để học công
  thức. Viết truyện mới, nhân vật mới, hoặc dựng lại từ truyện người dùng cung cấp.
- Chỉ dùng những chi tiết đời thường có thật mà bản thân chắc chắn (tránh "liệt sĩ bịa tên",
  tránh gán tội cho người thật); cuối mô tả luôn có 1 dòng nhỏ ghi rõ truyện hư cấu từ lời kể
  dân gian, thêm tình tiết cho hấp dẫn, không ám chỉ ai (mẫu trong `assets/brand.json`).
- Với giọng Piper clone từ tên người nổi tiếng (Mỹ Tâm, Ngọc Ngạn…): nên hỏi lại người dùng nếu
  video dùng thương mại; ưu tiên giọng không gắn tên thật (`taian2`, `duyoryx3175`, `mytam2`,
  `vietthao3886`, `ngoc_huyen`) khi phát hành công khai.
- Kết thúc luôn báo sự thật: video đã xuất chưa, thời lượng thật, chỗ nào còn là ảnh thế/placeholder.
