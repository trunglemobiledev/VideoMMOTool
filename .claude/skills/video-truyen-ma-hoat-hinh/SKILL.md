---
name: video-truyen-ma-hoat-hinh
description: Công thức làm video "truyện ma hoạt hình 2D" cho kênh Bách Quỷ Dạ Hành (8-25 phút, ngang 16:9; học theo phong cách mẫu của kênh Bách Quỷ Dân Gian): mở bằng cảnh sốc dưới 10 giây rồi mới chào kênh + tên truyện, vào truyện trước giây 40, luân phiên 4 kiểu kể (nhiều nhân chứng, một mạch, điều tra, hỏi đáp), lật mặt ở cuối, kết bằng câu hỏi cho khán giả, cảm ơn và kêu gọi gửi truyện/video; dựng hình xen A-roll/B-roll nhiều chi tiết, hơn 100 tiếng động không bản quyền; đồ họa vector phẳng tối, watermark BÁCH QUỶ DẠ HÀNH góc phải trên, phụ đề trắng karaoke có nhãn tên nhân vật màu vàng; giọng kể nam trầm + đổi giọng nữ cho chương của nhân chứng (Piper TTS cài sẵn trong data/piper), nhạc nền drone trầm rất khẽ và tiếng động rải rác; mỗi lần xuất video dài luôn kèm thumbnail tối đa 4 chữ và 2 short dọc 9:16 (kiểu A có câu hỏi móc, kiểu B vào thẳng cao trào), dừng trước khi lộ đáp án. Dùng skill này khi người dùng muốn viết kịch bản, tạo giọng đọc, thiết kế âm thanh/hiệu ứng, làm phụ đề, đặt tiêu đề, làm thumbnail, cắt short hay sản xuất video truyện ma hoạt hình 2D cho kênh này; khi họ đưa một video mẫu kiểu này và nói "làm video giống vậy"; hoặc khi cần nối tiếp/hoàn thiện một series truyện ma dân gian. Không dùng cho truyện kể ngắn cắt dán giấy (video-cat-dan-giay) hay video giải thích khoa học/đời sống.
---

# Video truyện ma hoạt hình 2D — "tôi kể + lật mặt"

Skill được đúc kết từ việc bóc một video mẫu 24 phút của kênh **Bách Quỷ Dân Gian**:
*"Đêm canh xác ông nội, con mèo đen nhảy qua quan tài — Quỷ nhập tràng kỳ truyện"*
(23:59, 1280×720, 30 fps, ~137.000 lượt xem). Số đo chi tiết nằm ở
`references/phan-tich-video-mau.md`.

> **Thương hiệu kênh áp dụng:** **BÁCH QUỶ DẠ HÀNH** (`assets/brand.json` — tên kênh, watermark,
> email, mẫu câu mở/đóng). Mọi video mới đều: mở bằng **cảnh sốc ≤ 10 s**, rồi **đọc tên kênh + tên truyện**;
> watermark `BÁCH QUỶ DẠ HÀNH` góc phải trên; cuối video **cảm ơn + kêu gọi khán giả gửi truyện /
> video kỳ lạ** (email hoặc bình luận).

## ADN của format

0. **Mở đầu: cảnh sốc → chào kênh → vào truyện (bắt buộc đúng thứ tự):**
   - **0-10 s, cảnh sốc:** 1-2 câu, là khoảnh khắc đáng sợ nhất của truyện nhưng chưa giải thích
     (*"Đêm đó, cái xác ngồi dậy. Nó đi ngang qua cả nhà, rồi đặt tay lên đầu tôi."*). Hình là đúng
     cảnh đó, có chuyển động. Không chào hỏi, không luật dân gian trước câu này.
   - **Chào kênh ~5 s:** *"Bách Quỷ Dạ Hành. Hôm nay, chúng tôi kể bạn nghe chuyện [Tên truyện]."*
     Cùng lúc hiện khối tiêu đề góc trái trên: kicker `BÁCH QUỶ DẠ HÀNH` (vàng) → tên truyện (kem,
     lớn) → địa danh + năm. `scripts/lam_tieu_de.py` tự bám mốc câu chào trong `timeline.json`.
   - **Luật dân gian tối đa ~20 s**, rồi `{"chapter": ...}` đầu tiên **trước giây 40**.
   - Lý do: 7 tập đầu vào truyện ở giây 44-113 và người xem chỉ ở lại dưới 20% video (25/12/2026).
   - **Watermark góc phải trên suốt video: `BÁCH QUỶ DẠ HÀNH`** (in hoa, trắng 55-65%, đậm).

1. **Kiểu kể: luân phiên 4 kiểu, không làm hai tập liền cùng kiểu** (ghi `"kieu_ke"` trong
   `script.json`; chi tiết ở `references/kich-ban.md` mục 2b):
   `4-loi-ke` (Rashomon dân gian, 4 nhân chứng) · `mot-mach` ("tôi" kể thẳng một mạch) ·
   `dieu-tra` (lần theo một đồ vật) · `hoi-dap` (hai người đối chất). Điểm chung giữ nguyên: sự thật
   chỉ lộ ở cuối, người có lỗi là người sống, con ma có lý và có tình.
2. **Phần luật ngắn gọn:** sau câu chào, 1-2 câu tục lệ có mùi thật (*"Ở quê tôi, nhà nào có người
   mất, việc đầu tiên người ta làm không phải là khóc, mà là nhốt mèo."*), rồi lời khai cá nhân
   (*"Năm tôi mười hai tuổi, ông nội tôi mất."*) và vào truyện ngay. Chi tiết luật còn lại rải
   vào thân truyện, đúng lúc nhân vật phạm phải.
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
7. **Cách dựng mặc định: A-roll + B-roll + cảnh diễn** (`references/a-roll-b-roll.md`): 2,5-4 giây/khung,
   người nói quay khung ngực, chèn cận đồ vật, bối cảnh ba lớp nhiều chi tiết. Phần dưới là số đo video mẫu.
   **Hình ảnh:** hoạt hình vector phẳng kiểu cắt dán, viền đậm, nhân vật đầu tròn, mắt chấm,
   tay chân ngắn; ban ngày tươi, ban đêm nhà tối om chỉ có đèn dầu/đèn bàn thờ vàng ấm + vignette
   nặng. **Nhân vật phải cử động:** ít nhất 35% cảnh có cử chỉ (`arms`: point/hold/face/up/pray/wave)
   hoặc hành động (`action`: nod/tremble/bow/walk…), không để cả tập đứng thẳng buông tay. Không cỡ
   cảnh nào quá 45%, sương không quá 35% số cảnh. ~150-190 cảnh trong 24 phút (≈ 8-9 giây/cảnh), cảnh bám câu/ý trong lời đọc; cắt dứt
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
9. **Hai short cho mỗi video dài** (`references/short-video.md`):
   - **Kiểu A** (`short.json` → `short.mp4`, 45-59 s): câu hỏi móc trên **hình đang chuyển động** →
     đoạn cao trào dở dang → thẻ cuối dẫn sang kênh. Đăng tối cùng ngày, sau video dài.
   - **Kiểu B** (`short2.json` → `short2.mp4`, 25-30 s): **vào thẳng cao trào**, không câu hỏi đọc,
     không lời kết; lấy đoạn khác kiểu A. Đăng trưa hôm sau.
   - Cả hai không lộ lật mặt và phải gắn **"Video liên quan"** = video dài. So tỉ lệ "Ở lại xem" của
     hai kiểu sau 14 ngày rồi giữ kiểu thắng.
10. **Tiêu đề và thumbnail quyết định người ta có bấm hay không:** tiêu đề kể ở ngôi "tôi" + điều
    không thể; thumbnail tối đa 4 chữ + một vật sáng rõ (mục "Mặc định của skill").

## Quy trình sản xuất

Mỗi video là một thư mục `workspace/<ten-video>/` chứa `script.json`, `cues.json` (tuỳ chọn),
`.build/`, `storyboard.json`, `video.mp4`, `thumbnail.jpg` và hai short: **`short.mp4` + `short2.mp4`**
(kèm `short.json`, `short2.json`, `short-mo-ta.txt`, `short2-mo-ta.txt`). Luôn chạy Python trong `.venv` kèm `-X utf8`.

1. **Chốt đề bài nhanh** (nếu thiếu mới hỏi, còn không tự quyết): 10-24 phút, 16:9, tiếng Việt,
   địa phương cụ thể (Đồng Tháp, Cần Giuộc–Long An, Sóc Trăng…), mốc thời gian (năm 1973,
   thập niên 1970, hôm nay…), kiểu kể khác tập trước, tiêu đề và chữ thumbnail **chốt ngay lúc này**.
   Có `kenh-bach-quy-da-hanh/lich-60-ngay.xlsx` thì lấy đề bài của ngày đó trong lịch. Ghi rõ bối cảnh lịch sử chỉ 1-2 câu trong lời mở.
2. **Viết kịch bản** theo `references/kich-ban.md`: đoạn 1 = **cảnh sốc** (≤ 150 ký tự), đoạn 2 =
   câu chào kênh theo mẫu `assets/brand.json` (pause 0,9 s), đoạn 3 = luật + lời khai (≤ 300 ký tự),
   rồi `{"chapter": ...}` đầu tiên. Ghi `"kieu_ke"` và `"youtube_title"` vào `script.json`. Chọn cái sợ dân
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
   **Rồi soát phần mở, tiêu đề, kiểu kể; còn LỖI thì sửa kịch bản trước khi dựng hình:**
   ```bash
   $PY -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/kiem_tra_kich_ban.py workspace/<ten-video>
   ```
4. **Thiết kế âm thanh** (`references/am-thanh.md`): chạy:
   ```bash
   $PY -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/audio_design.py \
       workspace/<ten-video>/.build --cues workspace/<ten-video>/cues.json \
       -o workspace/<ten-video>/.build/mix.wav
   ```
   Script sinh nền drone trầm + riser/hit/gong/thunder/heartbeat/wind/whisper/footsteps tự sinh
   (không bản quyền) và trộn dưới giọng ~19 dB. Không có `cues.json` thì tự đặt gong+riser ở
   chuyển chương; muốn đúng chất video mẫu hãy tự đánh dấu thêm 3-6 cue lên các câu gây sốc.
5. **Dàn cảnh, phụ đề, mark kênh & xuất hình** (`references/quy-trinh-mot-video.md`, `references/a-roll-b-roll.md`, `references/do-hoa-phu-de.md`):
   - Tạo dự án bằng `scripts/tao_du_an.py`; lời, khung hình và tiếng động viết chung trong `kich_ban.py`,
     bối cảnh trong `boi_canh.py`. Mẫu đầy đủ: `assets/example/xe-tu-queo/`.
   - `thu.py` dựng thử (vài phút, xem ảnh) → sửa → `tron.py` xuất trọn bộ và nghe soát lời.
   - `plan.json` luôn có `"watermark": "BÁCH QUỶ DẠ HÀNH"` (mark kênh góc phải trên suốt video).
   - Sinh phụ đề karaoke từ `timeline.json` bằng `scripts/lam_phu_de.py` (chữ trắng sáng dần,
     nhãn tên vàng khi đoạn có `"label"`).
   - Sinh khối tiêu đề đầu video bằng `scripts/lam_tieu_de.py` (kicker `BÁCH QUỶ DẠ HÀNH` + tên
     truyện + địa danh, tự hiện đúng lúc narrator đọc câu chào, sau cảnh sốc).
   - Dựng từng cảnh vector phẳng 6-10 giây khớp mốc câu; ghép `mix.wav` với hình; burn
     `subs.ass` + `titles.ass` (fontsdir skill) rồi fade mở/đóng; xuất 1280×720 (hoặc 1920×1080),
     30 fps, H.264/AAC, âm thanh dual-mono. **Giữ lại `.build/picture.mp4`** (hình chưa burn phụ
     đề) — bước short cần nó.
6. **Thumbnail + hai short — bắt buộc mỗi lần xuất video dài**:
   ```bash
   # thumbnail của dự án khung mới: `lam_thumbnail.py` trong dự án vẽ 3 phương án (xem `references/tua-thumbnail.md`).
   # thumbnail cắt từ khung video: ≤ 4 chữ, một vật chính; mở thumbnail-nho.png, không nhận ra vật thì đổi khung
   $PY -X utf8 $S/scripts/lam_thumbnail.py workspace/<ten-video> --text "ĐỪNG MỞ|BUỒNG SAU" --at 186 --focus 0.6,0.5 --zoom 1.8
   # short A: đọc 3 gợi ý, chọn đoạn tự hiểu được, viết lại hook_voice / hook_text / outro_voice
   $PY -X utf8 $S/scripts/lam_short.py workspace/<ten-video> --goi-y
   $PY -X utf8 $S/scripts/lam_short.py workspace/<ten-video>
   # short B: vào thẳng cao trào, tự tránh đoạn của short A; viết lại hook_text
   $PY -X utf8 $S/scripts/lam_short.py workspace/<ten-video> --kieu-b
   $PY -X utf8 $S/scripts/lam_short.py workspace/<ten-video> --config workspace/<ten-video>/short2.json -o workspace/<ten-video>/short2.mp4
   # video dài đã công khai: ghi link vào mô tả của cả hai short (không render lại)
   $PY -X utf8 $S/scripts/lam_short.py workspace/<ten-video> --link https://youtu.be/XXXX
   ```
   Soi contact-sheet 5-6 khung mỗi short trước khi giao.
7. **Soát trước khi giao:** chạy `scripts/kiem_tra_plan.py` trên `plan.json` (bắt lỗi `look` là
   chuỗi làm mất 2 mắt nhân vật, thiếu cast/set, sai expr/pose…, và **cảnh báo nhân vật đứng im, một
   cỡ cảnh lặp quá nhiều, quá nhiều sương** — sửa plan tới khi hết ba cảnh báo này); xem contact-sheet ảnh thế (mỗi
   1-2 phút/cảnh) **nhất là cận mặt từng nhân vật phải đủ 2 mắt**; nghe/kiểm lời đọc, đối chiếu
   mốc chương trong mô tả video, kiểm tra phụ đề không tràn 2 dòng, nhãn tên đúng người nói, nhạc
   không lấn giọng; short ≤ 60 s, không lộ đáp án, thẻ cuối đọc rõ. Báo đường dẫn **cả
   `video.mp4`, `thumbnail.jpg`, `short.mp4`, `short2.mp4`**, thời lượng, đoạn đã cắt làm short, những gì còn thiếu.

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
# 3c) Short dọc 9:16 kéo khách: gợi ý đoạn + nháp short.json, rồi xuất short.mp4 + short-mo-ta.txt
$PY -X utf8 $S/scripts/lam_short.py workspace/ten --goi-y      # nháp short A
$PY -X utf8 $S/scripts/lam_short.py workspace/ten
$PY -X utf8 $S/scripts/lam_short.py workspace/ten --kieu-b     # nháp short B (short2.json)
$PY -X utf8 $S/scripts/lam_short.py workspace/ten --config workspace/ten/short2.json -o workspace/ten/short2.mp4
# 3d) Soát phần mở + tiêu đề + kiểu kể (chạy ngay sau bước 1)
$PY -X utf8 $S/scripts/kiem_tra_kich_ban.py workspace/ten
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
  trên; tiêu đề + tỉnh/thành hiện lúc đọc câu chào kênh.
- **Thương hiệu Bách Quỷ Dạ Hành (mặc định):** watermark `BÁCH QUỶ DẠ HÀNH` góc phải trên suốt
  video; sau cảnh sốc mở đầu, narrator đọc *"Bách Quỷ Dạ Hành. Hôm nay, chúng tôi kể bạn nghe chuyện
  [Tên truyện]."* và overlay kicker `BÁCH QUỶ DẠ HÀNH` + tên truyện + địa danh hiện đúng
  lúc đó; cuối video sau câu hỏi CTA là *"Cảm ơn bạn đã nghe hết chuyện [Tên truyện]."* +
  kêu gọi gửi truyện/video về `steventran9697@gmail.com` hoặc bình luận. Toàn bộ mẫu câu, email,
  handle nằm trong `assets/brand.json`.
- **Short:** 1080×1920, 30 fps, ~-15 LUFS, câu hỏi rút gọn in hoa trên đầu khung, phụ đề karaoke 62 px
  ≤ 24 ký tự/dòng, đoạn chính nằm trong 15-76% câu chuyện. Kiểu A 45-59 s, kiểu B 25-30 s.
  Nhịp đăng: video dài 19:30 → short A 21:00 → short B 11:30 hôm sau (giờ là giả định, đổi khi Studio
  có dữ liệu "Thời điểm khán giả xem YouTube").
- **Nhịp kênh:** 1 video dài + 2 short mỗi ngày. Không làm 3 video dài mỗi ngày cùng một khuôn:
  YouTube không cho kiếm tiền với cốt truyện theo khuôn lặp lại. Thiếu thời gian thì bớt video dài,
  không bớt chất lượng hình và kịch bản.
- **Thumbnail:** tối đa 4 chữ trong 2 dòng, một vật hoặc một gương mặt chiếm nửa khung còn lại, sáng
  rõ khi thu nhỏ. Không dòng phụ, không sương phủ vật chính, không nhân vật đứng xa.
- **Tựa ngắn 2-3 chữ** (người dùng yêu cầu 2026-12): `TỰA 2-3 CHỮ | câu ngôi "tôi"`; bìa in đúng tựa ngắn (`references/tua-thumbnail.md`).
- **Tiêu đề & mô tả:** câu ngôi "tôi" ≤ 75 ký tự, ngôi "tôi": `[người thân/nghề của tôi] + [con số hoặc thói
  quen] + [điều không thể]` (*"Ba tôi đóng hòm hai mươi năm, có một cái không ai đặt"*); bỏ đuôi
  `| Truyện ma miền Tây | Hoạt hình 2D`, đưa từ khóa xuống mô tả và hashtag;
  mô tả 3 đoạn tóm tắt lừa được người đọc + danh sách CHƯƠNG có mốc thời gian + **1 dòng miễn
  trừ hư cấu ngắn, cỡ nhỏ cuối mô tả** (*"📌 Truyện hư cấu từ lời kể dân gian, thêm tình tiết
  cho hấp dẫn — không ám chỉ ai."* — không viết đoạn pháp lý dài dòng) + "nên nghe bằng tai
  nghe, vào ban đêm" + kêu gọi đăng ký / gửi truyện.

## Đọc trước khi làm

| File | Nội dung |
|---|---|
| `references/phan-tich-video-mau.md` | Bảng đo video mẫu: chương, tốc độ đọc, khoảng lặng, giọng, âm thanh, nhịp cảnh |
| `references/kich-ban.md` | Cảnh sốc + chào kênh + 4 kiểu kể + lật mặt + tiêu đề/thumbnail + CTA + cảm ơn/kêu gọi gửi truyện; văn phong; biểu mẫu `script.json`; checklist |
| `references/giong-noi-piper.md` | Dàn giọng Piper đã cài, bảng vai, cách canh tốc độ, cách viết text cho TTS, soát lỗi |
| `references/am-thanh.md` | Thiết kế nhạc nền/hiệu ứng, mức trộn, mẫu `cues.json`, quy ước âm lượng |
| `references/quy-trinh-mot-video.md` | **Đọc đầu tiên khi làm video mới:** các lệnh theo thứ tự, giá trị hợp lệ, lỗi hay gặp, mức âm |
| `references/a-roll-b-roll.md` | **Đọc trước khi dựng hình:** ba loại khung, tỉ lệ, cách làm cảnh chi tiết, máy quay |
| `references/tua-thumbnail.md` | Công thức tựa và ảnh bìa 2-3 chữ |
| `assets/khung-du-an/` | Khung dự án: máy dựng hình `hv/`, hàm vẽ `boi_canh_chung.py`, `phan_canh.py`, `thu.py`, `tron.py`, `soat_cuoi.py`, `mo_ta.py`… |
| `assets/example/xe-tu-queo/` | Ví dụ đầy đủ một video dựng A-roll/B-roll |
| `scripts/tao_du_an.py`, `scripts/tao_am_thanh.py` | Tạo dự án mới từ khung; sinh lại các tiếng tự tạo |
| `references/thu-vien-am-thanh.md` | 34 nhạc nền/hiệu ứng CC0 + 75 tiếng tự tạo trong `assets/sounds/`, chọn theo tình huống kịch tính, cách chèn bằng `cues.json`; đọc trước khi viết cues |
| `references/do-hoa-phu-de.md` | Bộ màu, tạo hình nhân vật/bối cảnh, nhịp cảnh, phụ đề karaoke/nhãn tên, quy trình dựng hình |
| `references/short-video.md` | Short dọc 9:16 kéo khách: cấu trúc móc → đoạn chính → thẻ cuối, cách chọn đoạn (không lộ lật mặt), viết chữ móc/câu kết, `short.json`, đăng short |
| `scripts/lam_short.py` | Gợi ý 3 đoạn cuốn nhất (`--goi-y`), short B (`--kieu-b`), ghi link (`--link`); xuất short 1080×1920 + `*-mo-ta.txt` từ `picture.mp4` + `mix.wav` + `timeline.json` |
| `scripts/piper_timeline.py` | Sinh lời đọc nhiều giọng + `timeline.json` từ `script.json` |
| `scripts/audio_design.py` | Sinh nhạc nền drone + hiệu ứng tự sinh, trộn `mix.wav` |
| `scripts/lam_phu_de.py` | Sinh `subs.ass` karaoke + nhãn tên vàng từ `timeline.json` |
| `scripts/lam_tieu_de.py` | Sinh `titles.ass` khối tiêu đề đầu video: kicker BÁCH QUỶ DẠ HÀNH + tên truyện + địa danh, tự bám câu chào kênh |
| `scripts/kiem_tra_kich_ban.py` | Soát cảnh sốc ≤ 10 s, câu chào đứng sau, vào truyện trước giây 40, tiêu đề ngôi "tôi", kiểu kể không trùng tập trước |
| `scripts/lam_thumbnail.py` | Thumbnail 1280×720: chặn quá 4 chữ, phóng to một vật chính, kèm ảnh thử cỡ điện thoại |
| `assets/brand.json` | Nhận diện kênh **Bách Quỷ Dạ Hành**: tên kênh, watermark `BÁCH QUỶ DẠ HÀNH`, handle, email, mẫu câu mở (đọc tên kênh + truyện) và đóng (cảm ơn + kêu gọi đóng góp) |
| `scripts/kiem_tra_plan.py` | Soát `plan.json` trước khi render: bắt lỗi `look` dạng chuỗi gây mất 2 mắt, thiếu cast/set, expr/pose/talk sai, cảnh báo watermark không phải BÁCH QUỶ DẠ HÀNH |
| `assets/fonts/` | Font bo tròn đậm có dấu tiếng Việt: `BeVietnamPro-ExtraBold.ttf` (khuyên dùng), `Baloo2` |
| `assets/example/script.json` | Ví dụ script 3 giọng (narrator mặc định `ngocngan3701` 0,98) có cảnh sốc, câu chào kênh và đuôi cảm ơn + kêu gọi gửi truyện (~95 giây, kèm đoạn có nhãn "Bà nội") |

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
