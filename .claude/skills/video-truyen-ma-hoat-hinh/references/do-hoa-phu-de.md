# Đồ họa, nhịp cảnh & phụ đề kiểu "truyện ma hoạt hình 2D"

## 1. Tinh thần hình ảnh

Hoạt hình **vector phẳng kiểu cutout**, thô mà có thần: viền nâu đen đậm, nhân vật đầu tròn lớn,
mắt chấm/tròn, thân khối chữ nhật bo góc, tay chân ngắn; bối cảnh ít chi tiết nhưng đúng chất Nam
Bộ xưa. Ngày thì sáng dịu (trời xanh, ruộng xanh rêu, đất nâu); đêm thì xanh đen + đèn vàng ấm +
vignette nặng. Không dùng ảnh thật, không texture gạch đá cầu kỳ, không 3D.

Người xem phần lớn **nghe** (ban đêm, tai nghe, có khi tắt màn hình), nên hình ảnh chỉ cần: đúng
cảnh — đúng nhân vật — đủ rõ để không nhàm chán, đổi cảnh đều tay và phụ đề chính xác.

## 2. Bảng màu gợi ý

| Nhóm | Màu | Hex |
|---|---|---|
| Nền tối / đêm | xanh tím đen, đen nâu | `#111420`, `#1a1618`, `#232b45` |
| Da nhân vật | vàng nâu ấm, hồng nhạt | `#d9a679`, `#e2b48c`, `#c98f66` |
| Nhà ban ngày | tường be, tường xanh ngọc | `#e6dcc4`, `#8fb0a8`, `#6d9992` |
| Ban đêm trong nhà | xanh rêu tối, nâu gỗ tối | `#1f2a2e`, `#2f3a3a`, `#3a2a22` |
| Gỗ, đồ vật | nâu đậm, nâu đỏ | `#7b4b32`, `#5a3524`, `#a35c3a` |
| Mái nhà, đất | đỏ gạch, nâu vàng | `#934b3a`, `#a9825a`, `#8a6b4c` |
| Cây cối | xanh rêu, xanh ánh vàng | `#3f6b45`, `#5c8a4a`, `#7fa35a` |
| Ánh đèn dầu / đèn thờ | vàng cam, kem | `#f7b955`, `#ffd98a`, `#f3d9a4` |
| Trang phục | áo xám xanh, áo bà ba tím than, quần đen | `#93a4b5`, `#7464a0`, `#2d3340` |
| Nhấn / chữ thoại | vàng nghệ | `#ffd54f`, `#f6c453` |
| Chữ phụ đề | trắng / viền đen | `#ffffff` / `#000000` |

- **Ban ngày:** trời gradient xanh nhạt → trắng ngà ở chân trời, vài đám mây trắng bẹt; cây dừa,
  hàng cau, vườn mãng cầu; ánh sáng dịu, bóng đổ mềm.
- **Ban đêm:** nền bão hoà thấp, tối dần vào 4 góc (**vignette 30-55%**), nguồn sáng duy nhất là
  đèn dầu/đèn bàn thờ/trăng (quầng vàng cam bán kính 120-220 px, lập loè ±5%); sương khói mờ.
- **Cảnh kinh dị (xác đứng dậy, mèo nhảy):** tăng tương phản, chuyển sắc xanh lạnh; có thể chuyển
  sang **đen trắng/xanh xám** một nhịp ngắn khi tả cái xác.

## 3. Tạo hình nhân vật (dùng lại được cả series)

| Vai | Tạo hình gợi ý |
|---|---|
| Người kể `Duy` (12 tuổi) | đầu tròn, tóc cắt ngắn có mái, áo sơ mi xám xanh, quần đùi; khi lớn (27 tuổi) áo sơ mi cộc tay |
| Ông Bảy (ông nội) | già 78, tóc bạc có khăn rằn/quấn khăn trắng, áo bà ba xanh lá sẫm, da sạm, nét mặt phúc hậu |
| Bà nội | bà lão đầu búi trắng có búi cao, khăn trắng quấn đầu, áo bà ba tím xám, đồi mồi, nếp nhăn mắt, mồm móm |
| Chú Út | đàn ông 40-55, tóc ngắn hơi dựng, quần đen áo xám bạc màu, quầng mắt đậm, hay nhìn né |
| Cô Tư | nữ 60, tóc búi gọn sau đầu, áo bà ba hồng nâu, mặt hiền lo âu |
| Thầy cúng Ẩn | lão 93, râu bạc dài, áo thầy cúng xanh đậm/áo dài, lưng hơi còng, tay cầm quạt/chung trà |
| Con Mun | mèo đen ngồi/đi dáng uyển chuyển, mắt vàng óng có đồng tử dọc, viền lông nâu xám |
| Nhân vật phụ | dùng bộ `app/hv/chars.js` có sẵn (kiểu tóc, tuổi, áo bà ba, áo dài, khăn rằn, râu, nếp nhăn) |

Quy tắc: **mỗi nhân vật 1 bảng chuyển sắc cố định** (quần áo/tóc/da) để khán giả nhận ra ngay ở
cảnh tối; trẻ em đầu to gấp rưỡi người lớn (theo phong cách hoạt hình); mắt 2 chấm tròn hoặc
chấm viền trắng, miệng bầu dục nhỏ — khi nói chỉ cần đổi sang miệng mở O/mép; khi sợ mắt mở to,
đồng tử co nhỏ; khi buồn mắt nhắm/miệng xệ.

### Lỗi "1 con mắt" của `look` (bắt buộc nhớ)

Trong engine `app/hv/chars.js`, `look` là **số**: `-1` nhìn trái, `0` nhìn thẳng, `+1` nhìn phải
(`lx = look * 4`). Nếu truyền chuỗi kiểu `look: "right"` thì `"right" * 4 = NaN`, toạ độ hai mắt
thành `NaN` → **cả hai mắt không vẽ được**; cái còn lại giữa mặt chỉ là miệng mở (ô bầu dục) cộng
lông mày, nhìn như nhân vật có **một con mắt độc nhãn**. Đã chặn trong `chars.js` (look không phải
số hữu hạn thì tự về 0) nhưng khi tự viết `make_plan.py`/storyboard vẫn phải:

- Luôn ghi `"look": 0` (hoặc `-1`/`1`), **không bao giờ** ghi `"left"/"right"/"center"`.
- Khi tạo actor bằng helper: `def A(..., look=0)` — đừng đặt mặc định `look="right"`.
- Chạy kiểm tra tự động trước khi render:
  ```bash
  $PY -X utf8 $S/scripts/kiem_tra_plan.py workspace/ten-video/.build/plan.json
  ```
  Script báo lỗi ngay nếu `look` là chuỗi, `cast`/`set`/`expr`/`pose` sai.
- Khi soi ảnh thế, soi **cận mặt** ít nhất 1 cảnh mỗi nhân vật: thấy đủ 2 chấm mắt (hoặc 2 nét
  nhắm khi `happy`/`crying`/`sleepy`), không chấp nhận mặt chỉ có lông mày + một ô giữa mặt.

## 4. Bối cảnh dùng lại (vẽ 1 lần, đổi trạng thái ngày/đêm)

- `nha_gian_giua` — nhà lá/ nhà ngói gian giữa: bộ ván gỗ, bàn thờ có di ảnh + bình hoa + đèn dầu,
  kệ trên có hũ rượu thuốc; cửa buồng gỗ bên phải; nền gạch đỏ. Biến thể: ban ngày, đêm đèn thờ
  chập chờn, có người nằm trên ván phủ vải trắng + chén cơm đôi đũa dưới chân.
- `vuon_nha` — vườn cây ăn trái (mãng cầu, chanh, cây me già, bụi chuối), hàng rào, trời xanh ngày
  hoặc tím-đen đêm.
- `buong_ngu` — buồng sau tối, cửa gỗ gài then, rương/tủ, 5 đứa trẻ ngồi nép góc.
- `ngoai_san_dem` — sân đất, cổng, hàng cau, trăng mờ; dùng cho cảnh chú Út cột/treo lồng mèo.
- `chua/nha_thay_cung` — bậc thềm chùa, sân gạch, cây bồ đề; nơi chú Út sống sau khi ra tù.
- `ho_so/song_rac` — bến sông, bụi rậm, con đò cho cảnh hồi tưởng.
- `dong_lua/canh_dong` — đồng lúa, đường mòn, bầu trời rộng (cảnh kết bình yên).

Dùng cùng hệ toạ độ 1920×1080 (kể cả khi xuất 1280×720): chân nhân vật ở đường `floor` của từng
set; nhân vật đặt theo `x%`, `scale` để có lớp trước/sau.

## 5. Nhịp cảnh & chuyển động

> Video mới dựng theo `references/a-roll-b-roll.md` (2,5-4 giây/khung). Mục này là số đo của video mẫu.

- Tỉ lệ: **150-190 cảnh / 24 phút** (~8-9 giây/cảnh); 15 phút ≈ 105-125 cảnh; 10 phút ≈ 70-85
  cảnh. Trung bình **mỗi cảnh 1-3 câu** trong `timeline.json`; cắt sang cảnh mới khi đổi bối cảnh,
  đổi người nói, đổi hành động; riêng đoạn cao trào cắt nhanh 2-4 giây/cảnh.
- **Loại cảnh hay dùng:**
  1. Establishing rộng (vườn/nhà) — 2-3 s, ít người hoặc người nhỏ ở giữa khung.
  2. Trung cảnh 2 người đối thoại — người nói ở 1/3 phải/trái, người nghe hơi mờ phía sau.
  3. Cận mặt nhân vật (mặt chiếm 25-35% khung, nền tối mờ) — lúc kể tội, lúc sợ.
  4. Cận đồ vật (hũ rượu, con mèo trên xà, chung trà, bàn tay bà nội có sẹo) — để giới thiệu/trả payoff.
  5. Cảnh kỳ dị (xác ngồi dậy, mắt mèo sáng trong tối) — nền tối gần đặc, 1 chi tiết sáng duy nhất.
- **Chuyển động tối thiểu nên có:** nhấp nháy mắt 3-5 s/lần; miệng mấp máy đúng lúc speaker nói;
  máy **push-in chậm** (1.0 → 1.10-1.15) hoặc lia ngang rất nhẹ; đèn lập loè; khói hương bay,
  tiền vàng bay; mèo ngồi bất động chỉ động đuôi/mắt; cảnh bà nội cuối truyện push-in chậm tới
  cận mặt.
- **Không để nhân vật đứng im (đo được):** 7/11 tập đầu có 100% cảnh không ai cử động tay hay hành
  động, nên các tập nhìn giống hệt nhau. Mỗi cảnh hỏi: *nhân vật đang LÀM gì?* rồi đặt vào `plan.json`:

  | Lời đọc | `arms` / `action` / `pose` |
  |---|---|
  | chỉ, dặn, cấm, tố cáo | `point`, `akimbo` |
  | cầm đèn, chén, thư, áo | `hold` |
  | sợ, giật mình, khóc | `face`, `up` + `tremble` |
  | cúng, xin, thề | `pray`, `bow` |
  | tới, bỏ đi, đuổi theo | `walk_in_left`, `walk_out_right`… |
  | nghe kể, đồng ý, ăn cơm | `nod`, `pose: "sit"` |
  | hồn ma | `float` |

  Mức cần đạt: **≥ 35% cảnh có cử chỉ/hành động, không cỡ cảnh nào > 45%, sương ≤ 35% cảnh**.
  `kiem_tra_plan.py` in ba số này và cảnh báo khi lệch. Mỗi phút có ít nhất một cảnh `wide` và một
  cảnh `close`. Không đặt cùng một `set` + cùng vị trí nhân vật cho hai cảnh liền nhau.
- **Cảnh sốc:** 1 khung chuyển sắc bất thường (trắng đen, tối sầm), máy giật nhẹ 1-2 px 2-3 khung,
  thêm ánh chớp; cắt ra cảnh tĩnh lặng ngay sau để nhấc cảm xúc.
- **Nhịp vàng:** cảnh bình ~7-10 s; đoạn kể lời khai ~6-8 s; đoạn dọa/cao trào ~2-5 s; khoảng
  10-15% cảnh được giữ >12 s (để người xem thở).

## 6. Chữ trên hình (bắt buộc giống mẫu + thương hiệu Bách Quỷ Dạ Hành)

**Khối tiêu đề mở đầu (hiện đúng lúc narrator đọc câu chào kênh, sau cảnh sốc):** góc trái trên, cách
mép ~3-4% ngang / ~6-10% dọc, sinh tự động bằng `scripts/lam_tieu_de.py` (`titles.ass`):
- Kicker nhỏ trên cùng: `BÁCH QUỶ DẠ HÀNH` — vàng nghệ `#ffd54f`, 15-16 px (720p), đậm, giãn chữ
  3-4 px.
- Dòng lớn giữa: **tên truyện** (vd `Dấu tay trên ngực`), màu kem vàng `#f3d9a4`, đậm, 46-52 px
  (720p).
- Dòng nhỏ dưới: địa danh + năm viết hoa giãn chữ (vd `CÂY DỪA, LONG HỒ, VĨNH LONG — NĂM 1983`),
  trắng 90%, 15-16 px, letter-spacing 4 px.
- Fade in/out mềm (~0,4 s), tắt trước khi hết câu chào kênh + tên truyện.

**Watermark góc phải trên (mark kênh):** in hoa **`BÁCH QUỶ DẠ HÀNH`** (lấy từ `assets/brand.json`),
trắng 55-65%, đậm, giãn chữ nhẹ, cỡ ~16-18 px (720p); canh phải tới ~97% khung, cách mép trên
~3-4%; hiện suốt video (kể cả phần mở/đóng). Trong `plan.json` đặt `"watermark": "BÁCH QUỶ DẠ
HÀNH"` — `kiem_tra_plan.py` sẽ cảnh báo nếu khác tên này. Có thể thêm `@BachQuyDaHanh2D` nhỏ bên
dưới nếu tự vẽ overlay; engine mặc định 1 dòng.

**Phụ đề (karaoke, luôn hiện):**
- Font: sans đậm **bo tròn** — ưu tiên `Baloo 2 ExtraBold` / `Be Vietnam Pro ExtraBold` /
  `Nunito ExtraBold` / `Fredoka SemiBold` (có dấu tiếng Việt đầy đủ). Ở 720p: cỡ 30-34 px; 1080p:
  44-50 px.
- Màu: `#ffffff`, viền đen `stroke 5-6 px` (720p) + `text-shadow 0 3px 6px rgba(0,0,0,.75)`.
  Nền không dùng hộp mờ (video mẫu không có hộp nền).
- Vị trí: canh giữa, tâm chữ ở **~88-91% chiều cao** khung; chừa lề dưới 4-5%; tối đa 2 dòng,
  mỗi dòng ≤ 42 ký tự (tự ngắt dòng theo cụm từ, không cắt giữa từ).
- **Sinh tự động:** `scripts/lam_phu_de.py` đọc `timeline.json` và xuất `subs.ass` (karaoke
  `\kf` sáng dần từng chữ, chữ chưa đọc xám, viền đen + bóng, nhãn vàng `| Tên` + ngoặc kép cho
  đoạn có `"label"`, tự ngắt dòng 2 dòng cân). Font đã kèm sẵn trong skill:
  `assets/fonts/BeVietnamPro-ExtraBold.ttf` (tên family `Be Vietnam Pro ExtraBold`, hỗ trợ tiếng
  Việt đầy đủ) và `Baloo2` (variable). Chạy:
  ```bash
  $PY -X utf8 $S/scripts/lam_phu_de.py workspace/ten/.build -o workspace/ten/.build/subs.ass
  # xuất 1080p: thêm --width 1920 --height 1080 (cỡ chữ, lề tự nhân theo chiều cao)
  ```
  Burn vào video (truyền `fontsdir` để libass dùng đúng font trong skill, không cần cài font Windows):
  ```bash
  ffmpeg -i picture.mp4 -vf "ass=.build/subs.ass:fontsdir=.claude/skills/video-truyen-ma-hoat-hinh/assets/fonts" \
      -i .build/mix.wav -c:v libx264 -crf 22 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k \
      -shortest -movflags +faststart video.mp4
  ```
  (Đường dẫn trong `fontsdir` tính theo thư mục đang đứng khi chạy ffmpeg; Windows có thể cần
  escape dấu `:` của ổ đĩa, hoặc cd vào thư mục dự án và dùng đường dẫn tương đối như trên.)
- **Font & cỡ chữ:** ưu tiên `Be Vietnam Pro ExtraBold` (bo tròn mềm, dấu tiếng Việt chắc) —
  ảnh render thử đã đạt kiểu chữ trắng đậm bo tròn + nhãn vàng như mẫu. Nếu tự làm bằng CSS/HTML:
  font-family `"Be Vietnam Pro ExtraBold"`, 34 px (720p) / 48 px (1080p), `-webkit-text-stroke:
  4-5px #000` (hoặc SVG paint-order stroke) + `text-shadow: 0 3px 6px rgba(0,0,0,.75)`; chữ chưa
  đọc `color:#fff; opacity:.62`, đã đọc `opacity:1`.
- **Hiệu ứng chữ:** hiện theo câu rồi **sáng dần theo từng chữ** (video mẫu); nếu không có
  word-timing thì chia thời lượng theo số âm tiết từng từ (script làm sẵn). Từ đang đọc có thể
  to hơn 2-4% hoặc sáng hơn.
- **Phụ đề lời thoại:** nếu đoạn đang là lời thoại trực tiếp của nhân vật, hiện **nhãn vàng** phía
  trên dòng phụ đề: `| Ông Ẩn`, `| Cô Tư`, `| Chú Út`, `| Bà nội` — màu vàng nghệ `#ffd54f`, đậm,
  có vạch đứng `|` trước tên, nền tối mờ nhỏ hoặc viền đen; dòng dưới là lời thoại đặt trong
  ngoặc kép tiếng Việt `“...”`. Lời dẫn chuyện: **không nhãn, không ngoặc kép**.
  Trong một đoạn narrator có câu thoại của chính mình (vd "Tôi hỏi: ..."), vẫn có thể gắn nhãn
  `| Người kể` hoặc để trơn — nhất quán cả video.
- Không đặt phụ đề đè watermark hay tiêu đề; khi nhân vật nói ở nửa dưới khung thì phụ đề vẫn giữ
  vị trí cố định (người xem quen mắt).

## 7. Quy trình dựng hình thực tế (gợi ý chọn cách)

> Mặc định dùng khung có sẵn `assets/khung-du-an/`, xem `references/a-roll-b-roll.md`.

**Đường nhanh — "cảnh tĩnh + chuyển động nhẹ" (khuyến nghị vì đúng chất mẫu, nhanh gấp 5-10 lần):**
1. Đọc `timeline.json`: lấy mốc câu; gom mỗi 1-3 câu thành 1 cảnh (gộp đoạn ngắn < 2 s vào câu kế;
   tách trước câu chốt/cảnh đổi nơi).
2. Viết `storyboard.json` mỗi cảnh: `id, from, to, set, time (day|night|dusk), cast[{who,x,scale,
   pose,expr,talk}], props, camera {push_in|pan|still}, mood, subtitle_speaker`.
3. Vẽ bộ **set + nhân vật** một lần bằng SVG/HTML (có thể dùng `app/hv/` của VideoMMO: `chars.js`
   có sẵn 10 biểu cảm, kiểu tóc, áo bà ba/áo dài/khăn rằn/râu/nếp nhăn/ghost; `sets.js` có nhà
   quê, sân vườn, buồng, đình chùa, đồng lúa; `/hv/` có editor). Xuất mỗi cảnh thành ảnh nền
   `still_XX.png` 1280×720 (hoặc 1920×1080).
4. Biến ảnh tĩnh thành clip có cử động: `ffmpeg -zoompan` (push-in/pan chậm 8-12 s/cảnh, 30 fps),
   cộng thêm lớp động rất nhẹ nếu cần (đèn lập loè bằng overlay vàng alpha; mưa hạt mảnh; khói
   hương chuyển động; mắt mèo sáng nháy) — có thể làm bằng filter hoặc vài sprite PNG chồng.
   Miệng nhân vật nói: chồng 2 trạng thái miệng (mở/đóng) nhỏ đúng vùng miệng khi speaker đang đọc,
   đổi theo nhịp 0,18-0,25 s, hoặc tạo ảnh alternate `still_XX_talk.png`.
5. Ghép các clip theo thứ tự -> `picture.mp4` (H.264, yuv420p, 30 fps, 1280×720).
6. **Phụ đề:** sinh từ `timeline.json` thành file `.ass` (libass) hoặc chèn bằng HTML overlay rồi
   chụp cùng khung:
   - `\kf`/`\k` cho karaoke từng chữ, hoặc chèn từng từ bằng thẻ `\t` alpha; nhãn tên vàng là một
     dòng riêng phía trên (dùng `\N` + `{\c&H4FD5FF&}` với màu BGR; hoặc 2 sự kiện chồng nhau).
   - Phụ đề cứng (burn-in) + khối tiêu đề vào video như mẫu:
  `ffmpeg -i picture.mp4 -i mix.wav -filter_complex "[0:v]ass=subs.ass:fontsdir=fonts,ass=titles.ass:fontsdir=fonts,fade=t=in:st=0:d=0.6,fade=t=out:st=<total-1.2>:d=1.0[v]" -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart video.mp4`
  (chạy trong thư mục `.build/` có `fonts/`, `subs.ass`, `titles.ass`; `titles.ass` sinh từ `scripts/lam_tieu_de.py`).
7. Ghép tiếng: `ffmpeg -i picture.mp4 -i .build/mix.wav -c:v libx264 -crf 22 -preset medium -c:a aac
   -b:a 160k -shortest -movflags +faststart video.mp4`. Kiểm tra đúng độ dài với audio (video ngắn
   hơn audio 1-2 s thì kéo cảnh cuối bằng `tpad`; audio ngắn hơn thì `apad`).

**Đường mượt — engine HTML-video (`app/hv/` hoặc tự viết):**
- Mỗi cảnh = một trang HTML/SVG chạy hàm `seek(t)`; Playwright (Chrome/Edge sẵn có, không cần tải
  browser) chụp từng khung 15-30 fps rồi ffmpeg ghép. Ưu điểm: miệng nhấp nháy, mắt chớp, máy
  lia mượt, cùng một bộ nhân vật dùng mọi cảnh. Nhược: 24 phút × 30 fps = 43.200 khung, nên chụp
  720p, cân nhắc 15 fps hoặc chỉ render động các cảnh thật cần; dùng `app/hv` nếu đã quen.
- Dù đi đường nào, **phụ đề nên nằm trong pipeline** (ASS/lớp HTML) để khớp mốc câu trong
  `timeline.json`; đừng gõ tay lại thời gian.

## 8. Kiểm tra trước khi xuất bản (nhìn ảnh thật)

- [ ] Contact sheet mỗi 30-60 s: cảnh không bị trống trơn, nhân vật đúng người, không lỗi font
      dấu tiếng Việt, ảnh không bị tối đen mất chi tiết quá 20% khung.
- [ ] **Soi cận mặt từng nhân vật: phải có đủ 2 mắt** (2 chấm hoặc 2 viền trắng; 2 nét nhắm khi
      ngủ/cười/khóc). Nếu thấy lông mày + một ô bầu dục giữa mặt như "một con mắt" thì gần như
      chắc `look` bị truyền dạng chuỗi (`"right"`) → chạy `kiem_tra_plan.py` để bắt lỗi.
- [ ] Chạy `kiem_tra_plan.py` báo "Không có lỗi cấu trúc đồ họa" trước khi render.
- [ ] Cận cảnh thoại: nhãn vàng đúng tên người nói, dấu ngoặc kép ôm trọn lời thoại, không tràn
      quá 2 dòng, chữ nằm trong vùng an toàn (cách đáy ≥ 4%).
- [ ] Kiểm tra 3-5 khung liên tiếp ở cảnh có chuyển động: chữ karaoke sáng dần đúng nhịp, không
      nhảy giật; miệng khớp lúc speaker nói.
- [ ] Tiêu đề + địa danh + kicker `BÁCH QUỶ DẠ HÀNH` hiện đúng câu chào kênh, không đè lên
      cảnh sốc; watermark `BÁCH QUỶ DẠ HÀNH` góc phải trên suốt video,
      không đè mặt nhân vật.
- [ ] Đầu video là cảnh sốc ≤ 10 s có chuyển động, rồi mới đọc tên kênh + tên truyện; cuối video sau CTA có cảm
      ơn + kêu gọi gửi truyện/video (email + bình luận) và vẫn hiện watermark kênh.
- [ ] Cảnh kết CTA: chữ hỏi rõ 3 lựa chọn, nền tối giữ được không khí (như mắt mèo vàng trong
      phòng tối), không chèn banner rực rỡ.
- [ ] Phát thử 1 đoạn có tiếng để chắc hình không lệch tiếng (miệng nói, chuyển cảnh trùng câu).
- [ ] `kiem_tra_plan.py` không còn cảnh báo đứng im / lặp cỡ cảnh / nhiều sương.
- [ ] `thumbnail-nho.png`: nhận ra vật chính và đọc được chữ ở cỡ 168×94.
- [ ] Đã xuất `short.mp4` và `short2.mp4` 9:16 bằng `scripts/lam_short.py` (bố cục, chữ móc, thẻ cuối: xem
      `references/short-video.md`); soi 5-6 khung: chữ móc ≤ 3 dòng, phụ đề không lệch chỗ, không
      còn watermark bị cắt cụt, thẻ cuối rõ chữ.
