# Đồ họa, nhịp cảnh & phụ đề TIẾNG THÁI — bối cảnh Thái Lan (อีสาน)

## 1. Tinh thần hình ảnh

Hoạt hình **vector phẳng kiểu cutout**, thô mà có thần: viền nâu đen đậm, nhân vật đầu tròn lớn,
mắt chấm/tròn, thân khối chữ nhật bo góc, tay chân ngắn; bối cảnh ít chi tiết nhưng đúng chất
**อีสาน / Thái Lan quê**: บ้านใต้ถุนสูง (nhà sàn mái dốc), cột gỗ, วัดกับเจดีย์, ป่าช้า, ทุ่งนา và trâu,
ต้นตาล/ต้นกล้วย, ศาลพระภูมิ, ตุง, โอ่งน้ำ, ครกตำข้าว. Ngày sáng dịu (trời xanh, ruộng xanh, đất vàng
nâu); đêm xanh đen + đèn dầu/หิ้งพระ vàng ấm + vignette nặng. Không ảnh thật, không texture cầu kỳ,
không 3D. Người xem phần lớn **nghe** (đêm khuya, tai nghe) nên hình chỉ cần đúng cảnh — đúng người —
đủ rõ và đổi cảnh đều tay; phụ đề phải chính xác.

## 2. Bảng màu

Giữ nguyên bảng màu bản gốc (dễ đọc trên nền tối) nhưng đổi sắc trang phục/ánh sáng cho Thái:

| Nhóm | Màu | Hex |
|---|---|---|
| Nền tối / đêm | xanh tím đen, đen nâu | `#111420`, `#1a1618`, `#232b45` |
| Da nhân vật (Thái/อีสาน sạm nắng) | nâu vàng ấm, nâu đỏ nhạt | `#b9825a`, `#c99a6e`, `#a9744c` |
| Tường nhà ban ngày | be, gỗ nâu, vách mây tre | `#c7b394`, `#bfa98a`, `#8a6a48` |
| Ban đêm trong nhà | nâu gỗ tối, xanh rêu tối | `#2a2520`, `#1f2a2e`, `#3a2f26` |
| Mái nhà | đỏ gạch / đỏ sẫm | `#8a3b2a`, `#9b3f2a`, `#a24a34` |
| Gỗ, đồ vật | nâu đậm, nâu vàng | `#7a5434`, `#5a4030`, `#8a6a44` |
| Cây cối | xanh rêu, xanh ánh vàng | `#3f7a3c`, `#6f8f6a`, `#7fae4e` |
| Ánh đèn dầu / หิ้งพระ | vàng cam, kem | `#ffcf7a`, `#f7b955`, `#f3d9a4` |
| Trang phục | ผ้าถุง xanh/ tím/ đỏ; เสื้อคอกลม kem; robe nhà sư cam | `#2f4a5e`, `#6e6a9a`, `#b5533f`, `#efe8d4`, `#d98a2b` |
| Vàng chùa / chedi | vàng nghệ | `#d9a93a`, `#f6d76e`, `#caa25a` |
| Nhấn / chữ thoại | vàng nghệ | `#ffd54f`, `#f6c453` |
| Chữ phụ đề | trắng / viền đen | `#ffffff` / `#000000` |

- **Ban ngày:** trời gradient xanh nhạt → trắng ngà, mây bẹt, hàng ตาล/กล้วย, đồng lúa.
- **Ban đêm:** nền bão hoà thấp, tối vào 4 góc (vignette 30–55 %), nguồn sáng duy nhất là đèn dầu /
  đènในหิ้งพระ / trăng (quầng vàng cam 120–220 px, lập loè ±5 %), sương khói mờ.
- **Cảnh kinh dị** (ผีปอบ/กระสือ xuất hiện, xác động đậy): tăng tương phản, ánh xanh lạnh, 1 nhịp ngắn
  đen trắng/xanh xám.

## 3. Bộ bối cảnh Thái sẵn có: `scripts/boi_canh_thai.py`

```python
import sys; sys.path.insert(0, r".claude/skills/video-truyen-ma-thai/scripts")
import boi_canh_thai as bt
plan["sets"].update(bt.thai_sets())     # {tên_set: {"svg": "<svg 1920×1080>", "floor", "scale"}}
plan["cast"].update(bt.thai_cast())     # nhân vật mẫu (màu tóc/áo/skin)
```

| Set | Trạng thái | Nội dung | Dùng cho |
|---|---|---|---|
| `ban_isaan_ngay` / `chieu` / `dem` | ngày/chiều/đêm | làng อีสาน: 2 nhà sàn mái dốc đỏ, hàng rào tre, ต้นตาล/กล้วย, ตุง, ศาลพระภูมิ, đường đất | establishing, đi tìm, đêm bóng ma |
| `tai_thun_ngay` / `dem` | ngày/đêm | gầm nhà sàn: cột gỗ, โอ่งน้ำ đôi, ครก+สาก, bánh xe bò, ไซดักปลา, đèn dầu | nơi giấu xác/lời khai, hồi hộp |
| `nai_ruen_ngay` / `dem` | ngày/đêm | trong nhà sàn: sàn gỗ, vách, หิ้งพระ+ธูป, cửa sổ trăng, เสื่อ, khay cơm, khung cửi | canh xác, bà kể chuyện, kết |
| `wat_thai_ngay` / `chieu` / `dem` | ngày/chiều/đêm | อุโบสถ mái 2 tầng + chedi vàng + bồ đề có tua vải + bước thềm gạch | cầu an, hỏa táng, nhà sư, thề |
| `pa_chaa_dem` | đêm | ป่าช้า: 4 nấm mồ, giàn thiêu + vải trắng, ธงผี, cây cao, trăng, ánh lam | chôn cất, hồn hiện, lật mặt |
| `thung_na_ngay` / `chieu` / `dem` | ngày/chiều/đêm | đồng lúa: nước phản chiếu trời, đống rơm, 2 con trâu, hàng ตาล, đường mòn | hồi tưởng, kết bình yên |
| `sala_ngay` / `dem` | ngày/đêm | ศาลา mái 2 tầng, cột gỗ, bậc thềm, ghế dài, đèn | nơi người làng họp/nghe kể |
| `san_phra_phum_chieu` / `dem` | chiều/đêm | ขึ้น ศาลพระภูมิ trên bệ, hương, trầu cau, 2 cây bên cạnh | mở màn, lời nguyền, kết |

- Preview nhanh toàn bộ set + cast (chụp ảnh thế bằng Chrome/Playwright, 9 ảnh):
  `python -X utf8 scripts/boi_canh_thai.py preview <thư-mục>` → `thai_0_...png` … (`JS ok` là chạy được).
- Muốn tự vẽ set mới: giữ canvas **1920×1080**, trả `{"svg": ..., "floor": y, "scale": ...}`; tham khảo
  hàm `_ban()` (nhà sàn), `set_wat_thai`, `set_pa_chaa_night` trong `boi_canh_thai.py` để vẽ cùng nét
  (viền `rgba(30,18,10,.5)`, stroke 3.4).
- Set gốc Việt trong `app/hv/sets.js` (`room`, `ward`, `village`, `temple`, `field`…) vẫn dùng được
  nếu cần cảnh trung tính (bệnh viện, đường phố); nhưng truyện อีสาน nên ưu tiên set Thái ở trên.

## 4. Nhân vật & trang phục Thái (mở rộng của engine `app/hv/chars.js`)

`HV.TOPS` đã thêm 2 kiểu (additive, không ảnh hưởng bản Việt):
- **`thai_blouse`** — เสื้อคอกลม + สไบเฉียง (dải sasab màu sáng hơn áo từ vai trái chéo hông phải) +
  hàng cúc; nam/nữ đều mặc được (áo của หมอผี màu trắng).
- **`pha_sin`** — เสื้อ + ผ้าถุง: thân trên là `top_color`, **`bottom_color` là màu ผ้าถุง**; tự vẽ váy
  ống có dải gấu dệt màu sáng + cạp váy; dáng ngồi cũng đúng.
- `robe` (màu `#d98a2b` / `#c47a24`) + `hair: "bald"` = **nhà sư** (พระ); `top: "plaid"` = ชาวบ้าน,
  `tshirt` = trẻ làng, `dress` (màu nhạt, `hair: "long"`, `extras: ["ghost"]`) = hồn ma nữ.

Bảng mẫu `thai_cast()` (đổi tên/màu tuỳ truyện):

| Key | Vai | Tạo hình gợi ý |
|---|---|---|
| `phu_kam` | bé trai kể chuyện (12 tuổi) | đầu tròn, tóc `short` đen, `shirt` trắng ngà, `bottom_color` `#2f4260`, da `#b9825a` |
| `lung_khwan` | chú/lung | `plaid` xanh, `stubble`+`mustache`, da sạm |
| `pho_si_thai` | หมอผี / thầy cúng | già, tóc bạc `short`, `shirt` trắng kem `#efe8d4`, `long_beard`+`wrinkles` |
| `phra_tham` | nhà sư | `hair: "bald"`, `robe` cam `#d98a2b`, da `#9a6a44` |
| `pa_nuan` | ป้า (nữ trung niên) | `bun`, `pha_sin` áo `#b5533f`, ผ้าถุง `#2f4a5e`, `earrings` |
| `yai_bua` | ยาย (bà) | tóc `bun` bạc `#cfc9bc`, `thai_blouse` tím `#6e6a9a`, ผ้าถุง `#3d5a4c`, `wrinkles` |
| `nang_phi` | hồn ma nữ | `long`, `thai_blouse` trắng ngà `#d8d2c4`, skin `#cfd8e0`, `extras: ["ghost"]` |
| `ai_kham` | bạn học | `shirt` trắng `#f2f2f2`, quần `#1f2c44` |
| `ta_khong` | ông lão đi rừng | `tshirt` xanh rêu, `wrinkles`+`mustache`, da nâu đậm |

Quy tắc chung: mỗi nhân vật **1 bảng màu cố định** (áo/tóc/da) để nhận ra ngay ở cảnh tối; trẻ em đầu
to gấp rưỡi; mắt 2 chấm tròn — khi sợ mắt mở to, khi nói miệng mấp máy. **`look` luôn là số** `-1/0/+1`,
không bao giờ là chuỗi `"right"/"left"` (sẽ làm mất 2 mắt → "1 con mắt"), xem mục 5.

### Lỗi "1 con mắt" của `look` (bắt buộc)
`look` truyền chuỗi → `"right" * 4 = NaN` → không vẽ được 2 mắt, chỉ còn miệng ở giữa. Luôn ghi
`"look": 0` (hoặc `-1`/`+1`) và chạy `scripts/kiem_tra_plan.py plan.json` trước khi render — script
báo lỗi ngay nếu `look` là chuỗi, thiếu cast/set, `expr`/`pose`/`action` sai, watermark khác brand.

## 5. Bố cục, nhịp cảnh & chuyển động

- Tỉ lệ: **150–190 cảnh / 24 phút** (~8–9 giây/cảnh); 15 phút ≈ 105–125 cảnh; 10 phút ≈ 70–85 cảnh.
  Mỗi cảnh 1–3 câu trong `timeline.json`; đổi cảnh khi đổi bối cảnh/người nói/hành động; cao trào
  2–4 giây/cảnh.
- Loại cảnh hay dùng: establishing rộng (làng/đồng/วัด) → trung cảnh đối thoại → cận mặt khi sợ →
  cận đồ vật (โอ่ง, ห่อใบตอง, ครก, ศาลพระภูมิ, bàn tay có sẹo) → cảnh kỳ dị (nền tối gần đặc, 1 chi
  tiết sáng duy nhất: mắt vàng trong bóng, ผ้าถุง trắng dưới cây…).
- Chuyển động tối thiểu: nhấp mắt, miệng nói đúng lúc `talk`, push-in chậm 1,0 → 1,10–1,15, đèn dầu
  lập loè, khói hương, ตุง bay nhẹ, đuôi trâu/mắt trâu đứng yên. Cảnh sốc: 1 khung đổi sắc + rung nhẹ.
- Nhịp vàng: cảnh bình 7–10 s, hồi tưởng 6–8 s, dọa/cao trào 2–5 s, ~10–15 % cảnh giữ > 12 s.

## 6. Chữ trên hình (bắt buộc)

**Khối tiêu đề đầu video** — `scripts/lam_tieu_de.py` sinh `titles.ass`, hiện ~1,0 → hết câu đọc tên
truyện + 0,6 s (tối đa 7 s), font **Kanit** (`assets/fonts/`):
- kicker trên cùng: tên kênh (`title_kicker` trong `brand.json`, mặc định `ร้อยผีราตรี`) — vàng
  `#ffd54f` (BGR `&H004FD5FF&`), Kanit SemiBold 26 px (720p), giãn chữ.
- dòng lớn giữa: **tên truyện** (vd `ปอบบ้านหนองแวง`) — kem `#f3d9a4`, Kanit ExtraBold 52 px.
- dòng nhỏ dưới: địa danh + năm **พ.ศ.** viết hoa (tiếng Thái không có hoa/thường), vd
  `บ้านหนองแวง จ.ขอนแก่น — พ.ศ. 2526`, trắng, 26 px.
- fade in/out mềm 0,35–0,45 s.
- **Không gõ dấu tiếng Thái bằng font thiếu glyph:** chỉ dùng Kanit (hoặc Noto Sans Thai / Leelawadee
  UI của Windows); kiểm tra ảnh thế: nguyên âm/dấu thanh phải nằm đúng trên/dưới phụ âm, không lệch,
  không hiện ô vuông.

**Watermark góc phải trên:** `watermark` trong `brand.json` (`ร้อยผีราตรี`), trắng 55–65 %, suốt video;
trong `plan.json` đặt `"watermark": "ร้อยผีราตรี"` (`kiem_tra_plan.py` cảnh báo nếu khác).

**Phụ đề karaoke** — `scripts/lam_phu_de.py` sinh `subs.ass` từ `timeline.json`:
- Font `Kanit SemiBold` 34 px (720p; tự nhân theo chiều cao), trắng `#ffffff`, viền đen ~4,4 px + bóng.
  Canh giữa đáy, `MarginV` 46 (720p) — chữ nằm trong vùng an toàn, tối đa **2 dòng**, mỗi dòng ~40 ký
  tự hiển thị (dấu trên/dưới không tính chiều ngang).
- **Karaoke theo TỪNG TỪ tiếng Thái:** tách từ bằng PyThaiNLP `word_tokenize(newmm)`, chia thời lượng
  theo **số âm tiết** của từng từ (`\kf`), chữ chưa đọc xám 65 %, đang đọc trắng 100 %. Không tách
  phụ âm khỏi nguyên âm/dấu thanh khi xuống dòng (chỉ cắt ở ranh giới từ; `wrap_lines`/`words`).
- **Nhãn lời thoại:** đoạn có `"label": "ป้านวล"` trong `script.json` → hiện `| ป้านวล` màu vàng
  `#ffd54f` phía trên + lời thoại đặt trong ngoặc kép tiếng Thái “…” (`quotes` mặc định true). Lời dẫn
  narrator không nhãn, không ngoặc kép.
- Burn vào video (nhớ `fontsdir`, chạy trong thư mục có `fonts/` để tránh lỗi dấu `:` ổ đĩa):
  ```bash
  ffmpeg -i picture.mp4 -i mix.wav -filter_complex "[0:v]ass=subs.ass:fontsdir=fonts,ass=titles.ass:fontsdir=fonts,fade=t=in:st=0:d=0.6,fade=t=out:st=<total-1.2>:d=1.0[v]" -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart video.mp4
  ```
- Không đặt phụ đề đè watermark/tiêu đề; vị trí phụ đề cố định cả video.

## 7. Quy trình dựng hình

1. Sinh `timeline.json` (Piper) → sinh `subs.ass` (`lam_phu_de.py`), `audio_design.py` → `mix.wav`.
2. Dựng `plan.json` cho engine HTML `app/hv`: `cast` (từ `thai_cast()` + chỉnh), `sets` (từ `thai_sets()`),
   `scenes[{id,start,end,set,actors[{cast,x,pose,expr,talk,look,size,depth}],fx,camera}]`,
   `watermark` = tên kênh Thái. Mẫu code dựng `make_plan.py` của các dự án cũ (workspace/*) có thể chép
   rồi thay set/cast sang Thái; nhớ **start/end bám mốc câu** trong `timeline.json`.
3. Chụp ảnh thế & render bằng Playwright (Chrome/Edge headless) qua `app/hv/render.html` →
   `picture.mp4` (1280×720 hoặc 1920×1080, 30 fps, H.264 yuv420p, **chưa** burn phụ đề — short cần).
4. Sinh `titles.ass`, burn `subs.ass` + `titles.ass` (fonts Kanit) + ghép `mix.wav` → `video.mp4`.
5. Xuất `short.mp4` bằng `scripts/lam_short.py` (dùng `picture.mp4` + `mix.wav` + `timeline.json`).

## 8. Kiểm tra trước khi xuất bản

- [ ] Chạy `kiem_tra_plan.py plan.json` → "Không có lỗi cấu trúc đồ họa".
- [ ] Contact sheet mỗi 30–60 s: cảnh không trống, đúng nhân vật; **cận mặt từng nhân vật đủ 2 mắt**
      (hoặc 2 nét nhắm khi `happy`/`crying`/`sleepy`), không "1 con mắt" giữa mặt.
- [ ] Chữ Thái không vỡ dấu/nguyên âm, không tràn 2 dòng, không tách phụ âm–nguyên âm khi xuống dòng;
      glyph hiển thị đúng (Kanit), nhãn vàng đúng người nói, ngoặc kép ôm trọn lời thoại.
- [ ] Tiêu đề + địa danh + kicker `ร้อยผีราตรี` hiện đúng ~1–5,6 s, tắt trước khi hết câu đọc tên
      truyện; watermark `ร้อยผีราตรี` góc phải trên suốt video, không đè mặt nhân vật.
- [ ] Đầu video narrator đọc tên kênh + tên truyện; cuối video sau CTA có cảm ơn + kêu gọi gửi truyện
      (email hiện trên thẻ/chữ + mô tả, không đọc chữ Latin) và vẫn còn watermark.
- [ ] Phát thử 1 đoạn có tiếng: miệng nói khớp tiếng, chuyển cảnh trùng câu.
- [ ] Đã xuất `short.mp4` 9:16 (`references/short-video.md`), soi 5–6 khung: chữ móc ≤ 3 dòng, phụ đề
      không đè, thẻ cuối `ดูเรื่องเต็ม` rõ.
