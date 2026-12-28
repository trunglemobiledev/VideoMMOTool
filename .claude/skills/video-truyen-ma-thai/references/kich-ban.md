# Viết kịch bản truyện ma nhiều lời kể — TIẾNG THÁI (kênh ร้อยผีราตรี)

## 1. Chọn "cái sợ" Thái và thời lượng

| Thời lượng | Âm tiết lời đọc (đo trên ví dụ) | Số lời kể | Công thức |
|---|---|---|---|
| 10 phút | ~2.400 – 2.700 âm tiết | 3-4 lời kể | chào kênh + tên truyện 10-15 s → mở màn 45 s → dựng truyện 2 phút → 3 lời kể × 1,8-2,2 phút → lật mặt 1,8 phút → kết 40 s → cảm ơn + kêu gọi 25-35 s |
| 15 phút | ~3.500 – 3.900 âm tiết | 4 lời kể | chào kênh 10-15 s → mở màn 1 phút → dựng 3 phút → 4 lời kể × 2-2,5 phút → lật mặt 2,2 phút → kết 1 phút → cảm ơn 30 s |
| 24 phút | ~5.700 – 6.200 âm tiết | 4-5 lời kể | chào kênh 10-15 s → mở màn 1 phút → dựng 4 phút → 4 lời kể × 3,8-4,3 phút → chương lật mặt 6-7 phút → kết 2 phút → cảm ơn 30 s |

Tốc độ khi đang nói (đo trên 97 s ví dụ): `mms_male_narrator` length_scale 1,05 ≈ **4,3 âm tiết/s**
(~16-17 ký tự hiển thị/s); `tsync2` ls 0,95 ≈ 3,5 âm tiết/s; `tsync2` ls 1,08 ≈ 3,3 âm tiết/s.
Lời đọc chiếm ~80-92 % thời lượng (khoảng lặng tiếng Thái ngắn) — đừng cộng thêm dư nhiều.
Luôn đo thật bằng `timeline.json` sau khi sinh giọng; lệch quá ±8 % thì cắt/thêm đoạn.

**Cái sợ Thái dùng được (chọn 1, không trộn nhiều):**
- **ผีปอบ** — hồn tham ăn ẩn trong một người sống trong làng; đêm ra ăn nội tạng người khác (tương
  đương "quỷ nhập tràng" nhưng thuần Thái/อีสาน). Người bị vu làปอบ thường là người cô thế, nel
  làng hay nghi kỵ → kéo dài thành án oan + lật mặt rất mạnh.
- **กระสือ** — đàn bà có "ดวง" lạ, ban đêm đầu lìa thân bay đi ăn đồ dơ; sáng về nhập lại. Sợ đêm,
  sợ ngọn lửa xanh trong vườn chuối, sợ hàng xóm nhìn trộm.
- **ผีตายทั้งกลม** — hồn người mẹ chết khi mang thai; hay đứng dưới cây, xin người đỡ đẻ, đêm khuya
  có tiếng trẻ khóc.
- **ผีพราย / ผีน้ำ** — hồn dưới nước ở bến sông/หนอง; kéo người tắm đêm.
- **เปรต** — quỷ thân cao lớn miệng nhỏ như lỗ kim; gắn với báo ứng, tội bất hiếu, phạm của chùa.
- **ผีบ้านผีเรือน / เจ้าที่ / ศาลพระภูมิ** — thần giữ nhà, báo mộng khi có người phá nhà, đào đất.
- **ของขลัง / คำสาป / หมอผี** — bùa ngải, ghim kim vào hình nộm, chôn đồ dưới ngưỡng cửa.

## 2. Khung 8 nhịp (nhịp 0 + 7 nhịp)

0. **Nhịp 0 — chào kênh + đọc tên truyện (10-15 s):** narrator đọc mẫu trong `assets/brand.json`:
   - `"ร้อยผีราตรี คืนนี้ เราจะเล่าเรื่อง [ชื่อเรื่อง] ให้คุณฟัง"`
   - hoặc `"สวัสดีครับ ยินดีต้อนรับสู่ร้อยผีราตรี คืนนี้ คือเรื่อง [ชื่อเรื่อง]"`
   Nghỉ 0,8-1,0 s (`"pause": 0.9`) rồi mới qua nhịp 1. Trên hình hiện tiêu đề + địa danh/năm พ.ศ.
   (kicker tên kênh vàng, tên truyện kem, địa danh trắng); watermark tên kênh góc phải trên suốt video.
1. **Mở màn — luật dân gian (0 – ~4 %):** câu đầu là tục lệ nghe như thật, kể bằng câu ngắn:
   *"ที่หมู่บ้านของผม ถ้ามีคนตายแบบไม่รู้สาเหตุ สิ่งแรกที่คนเฒ่าคนแก่ทำ ไม่ใช่การไปหาหมอ แต่คือการไปตามหมอผี"*
   → tả cái sợ bằng động từ cụ thể (ผีจะออกไปกินตับไตไส้พุง, ศพจะลุกขึ้นมาเดิน, เสียงเท้าเปล่า…) →
   lời khai cá nhân *"ปีที่ผมอายุ 12 ขวบ ปู่ของผมตายกลางดึก"* → lời hẹn nhiều lời kể
   *"ผมได้ฟังเรื่องนี้ครบทั้งห้าคน และคำเล่าของคนสุดท้าย ทำให้ผมนอนไม่หลับไปทั้งสัปดาห์"*.
2. **Bối cảnh — người, vật, món nợ (~4 – 18 %):** giới thiệu người sắp chết/nhân vật chính, **đồ vật
   chứng** (ห่อใบตอง, ผ้าถุง, ขวาน, สร้อยข้อมือ, หม้อข้าว, ตุง, รูปถ่าย), **xung đột lợi ích** (ที่นา,
   มรดก, หนี้, đất ở, ความแค้น). Bối cảnh lịch sử chỉ 1-2 câu gắn với nghề/thu nhập (vd ปี พ.ศ. 2526,
   หมู่บ้านยังไม่มีไฟฟ้า ใช้ตะเกียงน้ำมัน).
3. **Biến cố (~18 – 22 %):** cái chết bất thường (ท้องบวมเป่ง, ริมฝีปากเขียวคล้ำ, ตัวเย็นผิดปกติ),
   งานศพ/การเผาที่ป่าช้า, คำด่า/คำสาปของหมอผี. Cài **lời tiên tri** sẽ ứng nghiệm ở nhịp 4
   (*"ถ้าเอาผ้าถุงของคนตายไปซักในคืนเดียวกัน ผีจะตามกลับมาบ้าน"*).
4. **Vỡ òa (~22 – 28 %):** đêm canh xác/đêm đầu tang; tiếng động lạ; sự vật ứng nghiệm. Tả chậm từng
   bước: ngọnตะเกียงวูบ, เสียงเท้าเปล่าบนพื้นเรือน, mành vải động, bóng người đứng dướiใต้ถุน. Kết
   nhịp bằng tiếng hét hoặc câu cụt ("ผมวิ่งออกจากบ้านไปเลย").
5. **Các lời kể (28 – 78 %):** mỗi chương mở 2-4 câu giới thiệu nhân chứng (tuổi, nghề, nơi ở, chi
   tiết ngồi uốngชา/เคี้ยวหมาก) rồi để nhân chứng kể. Mỗi lời kể phải có:
   - thông tin mới không trùng người trước;
   - một **chi tiết giác quan lạ** (กลิ่น, tiếng, lạnh sống lưng, vết bùn, mùiข้าว burnt…);
   - một **mâu thuẫn/che giấu** làm người nghe nghi;
   - kết bằng câu tăng căng thẳng (*"ถึงตรงนั้นผมก็ไม่กล้าฟันธงแล้วครับ"*).
   Thứ tự căng tăng: người ngoài → người trong nhà → người có tội → người biết hết.
   Giọng: người nữ trung niên → `tsync2` ls 0,95 (có thể xen 1-2 câu hỏi ngắn của narrator nam);
   người già → `tsync2` ls 1,08-1,15; nhân chứng nam → `mms_male_narrator` (hoặc `mms_male`).
6. **Lật mặt (~78 – 92 %):** chương cuối (bà/ยาย/người gần nhất) kể lại đêm đó từ góc nhìn khác, lộ
   **người sống là thủ phạm thật** (vu oan cho người bị gọi làปอบ, hoặc kẻ tham đất đã giết người rồi
   đổ cho ma), còn **hồn ma chỉ thi hành công bằng / về báo mộng / cứu người vô tội**. Lời giải phải
   khớp mọi chi tiết đã rải (mùi lạ, vết bùn, động vật, lời tiên tri).
7. **Kết, CTA, cảm ơn & kêu gọi đóng góp (~92 – 100 %):** narrator tổng kết, trả lại hình bình yên
   (nhà sàn, khói bếp, trâu về chuồng, đènหน้าหิ้งพระ) → câu hỏi đạo đức cho khán giả (mẫu
   `cta_question_template` trong brand.json, ví dụ: *"ถ้าคุณเป็นยาย คุณจะทำอย่างไร จะแจ้งตำรวจ
   จะเงียบไว้ หรือจะทำแบบที่ยายทำ ทิ้งคำตอบไว้ในช่องคอมเมนต์นะครับ"*) → `ending_thanks_template`
   (*"ขอบคุณที่ฟังเรื่อง … จนจบนะครับ"*) → `ending_contribution_template` (cảm ơn + kêu gọi gửi
   truyện/clip: "ทางอีเมลที่อยู่ใต้คลิป หรือทิ้งไว้ในช่องคอมเมนต์" — **không đọc địa chỉ email/URL
   bằng chữ Latin**; email/tên kênh viết Thái hiện trên hình/mô tả theo `ending_card` + brand.json).

## 3. Văn phong & quy tắc viết tiếng Thái cho TTS

- Ngôi thứ nhất "ผม/ฉัน"; người kể là người sau này đi hỏi lại từng nhân chứng (15-20 năm sau).
- Chất อีสาน: `ข่อย/ผม, ป้า, ยาย, ลุง, พ่อใหญ่, หมอผี, หมอขวัญ, เณร, วัด, ป่าช้า, นา, ควาย, เฮือน,
  คันแท (bờ ruộng), โอ่ง, ครก, ปลาร้า, ข้าวเหนียว, หมาก, ผ้าถุง, สไบ, ผ้าไหม, ตุง, บั้งไฟ`. Dùng vừa
  tay; có thể dùng tiếng Thái trung tính để nghe rộng khán giả toàn Thái, đôi chỗ một từ อีสาน cho mùi.
- Câu ngắn, mỗi câu một ý. Xen câu 2-5 từ để dọa: "ไม่ใช่ผี" "เขาเดินมาหาเรา" "บ้านเงียบสนิท".
- **KHÔNG dùng dấu chấm cuối câu** kiểu tiếng Việt: tiếng Thái ngắt vế bằng **khoảng trắng**, xuống
  dòng để ngắt câu/cảnh. `scripts/thai_text.py` tự gom các vế ≤ 58 ký tự hiển thị làm một câu đọc
  (`sentence_silence` khi hết dòng/. ! ?, `clause_silence` ngắn hơn giữa các vế cách nhau bằng space).
  Dấu `. ! ?` chỉ thêm khi thật cần (câu hỏi trong `hook_voice` short vẫn cần `?` theo luật short —
  Piper sẽ bỏ dấu này khi đọc nhưng phụ đề/mô tả vẫn có).
- **Số viết bằng chữ Thái** (cho chắc, dù script tự đổi được chữ số Ả Rập): `12` → `สิบสอง`,
  `2526` → `สองพันห้าร้อยยี่สิบหก`, `ห้า` … Năm dùng **พ.ศ.** (`พ.ศ. 2526` viết `ปี พ.ศ. สองพันห้าร้อยยี่สิบหก`
  nếu đọc; trên hình viết số).
- **ๆ (mai yamok):** script tự khai triển (`ช้าๆ` → `ช้าช้า`) cho giọng MMS; với `tsync2` cũng được
  khai triển luôn cho đồng nhất — tránh viết `ๆ` dính vào từ Latin.
- **Không để chữ Latin/emoji/markdown/ký hiệu lạ trong `text`:** tên kênh viết `ร้อยผีราตรี`, email
  chỉ nói `ทางอีเมลที่อยู่ใต้คลิป` (hoặc `ที่อยู่ในคำอธิบาย`), `%` → `เปอร์เซ็นต์`, không ngoặc kép
  (`" "`) trong lời đọc. Script in cảnh báo `! doan ... co chu Latin` khi sinh giọng.
- Tên riêng khó đọc: viết đủ nguyên âm/dấu, tránh viết tắt (`จ.ขอนแก่น` → `จังหวัดขอนแก่น`,
  `พ.ศ.` → `ปีพุทธศักราช` hoặc đọc chữ số theo năm).
- Một chi tiết đắt dùng lại: hũ nước/ห่อใบตอง, con quạ, cáiครก, câyตาล, câu "ข่อยฮู้ทันที" (tôi biết
  ngay lúc đó) — trả lại ở lật mặt và kết.

## 4. Cách nói từng chương

- **Narrator:** dẫn chuyện + giới thiệu nhân chứng + chen câu ngắn + kết.
- **Chương nhân chứng nữ (`tsync2`):** nữ trung niên (ls 0,95) — câu cảm xúc (*"ป้าเรียกไม่เป็นเลย"*,
  *"ป้าเก็บเด็กทั้งห้าคนมากอดไว้"*). Có thể xen câu hỏi của narrator nam nếu muốn nhịp phỏng vấn.
- **Chương lật mặt (bà/ยาย):** `tsync2` ls 1,08-1,15, câu ngắn, nói trống không, nhiều từ địa phương
  (*"ข้อยเอง ข้อยเป็นคนปล่อยมันไป"*), xen với câu hỏi của narrator nam (`mms_male_narrator`).
- **Nhân vật ác:** cùng giọng người kể, câu ngập ngừng, tự thú.

## 5. Định dạng `script.json`

```json
{
  "title": "ปอบบ้านหนองแวง",
  "voices": {
    "narrator": {"voice": "mms_male_narrator", "length_scale": 1.05},
    "pa_nuan": {"voice": "tsync2", "length_scale": 0.95},
    "yai": {"voice": "tsync2", "length_scale": 1.08}
  },
  "sentence_silence": 0.32,
  "clause_silence": 0.2,
  "paragraph_silence": 0.55,
  "segments": [
    {"speaker": "narrator", "text": "ร้อยผีราตรี คืนนี้ เราจะเล่าเรื่อง ปอบบ้านหนองแวง ให้คุณฟัง", "pause": 0.9},
    {"speaker": "narrator", "text": "ที่หมู่บ้านของผมในอีสาน ถ้ามีคนตายแบบไม่รู้สาเหตุ สิ่งแรกที่คนเฒ่าคนแก่ทำ"},
    {"chapter": "คำเล่าของป้านวล"},
    {"speaker": "pa_nuan", "label": "ป้านวล", "text": "คืนนั้น ป้าได้ยินเสียงคนเดินอยู่บนนอกชานบ้านปู่", "pause": 0.7},
    {"speaker": "narrator", "text": "ขอบคุณที่ฟังเรื่องปอบบ้านหนองแวงจนจบนะครับ ถ้าคุณเคยเจอเรื่องแปลกๆ ที่บ้านเกิดของคุณ ทางอีเมลที่อยู่ใต้คลิป หรือทิ้งไว้ในช่องคอมเมนต์"}
  ]
}
```

- `{"chapter": "..."}` chỉ ghi mốc chương vào `timeline.json` (đặt gong/chia mô tả), không đọc.
- `"label": "ชื่อ"` → phụ đề hiện nhãn vàng `| ชื่อ` + ngoặc kép cho lời thoại của đoạn đó (tuỳ chọn
  `"quotes": false`).
- `"pause"` sau đoạn là khoảng lặng; mặc định `paragraph_silence` 0,55.
- Mỗi đoạn 2-5 câu, ~200-450 ký tự để dễ sửa/canh tốc độ từng đoạn.
- `voices` có thể thêm bất kỳ vai nào; speaker trong đoạn phải khớp tên vai. Giọng tham chiếu tên file
  trong `data/piper-th` (`mms_male_narrator`, `tsync2`, `mms_male`, `mms_female`, …).

## 6. Tiêu đề, mô tả, thumbnail

- **Tiêu đề:** `[Tình huống kỳ dị tiếng Thái], [chi tiết chí mạng] - [Tên truyện]`
  vd `"...ผีปอบเคาะประตูตอนตีสาม ... - ปอบบ้านหนองแวง เรื่องผีอีสาน"`. Có thể thêm `#เรื่องผี`.
- **Mô tả:** 3 đoạn ngắn tiếng Thái (luật/điềm báo → biến cố cá nhân + hẹn nhiều lời kể → 3-4 dòng
  gạch đầu dòng "linh hồn của truyện": nhân vật, đồ vật, chủ đề) → `⏱ ตอน` kèm mốc thời gian thật từ
  `timeline.json` → `🎧 ฟังด้วยหูฟัง ตอนกลางคืน` → kêu gọiกดติดตาม/ส่งเรื่อง → **1 dòng nhỏ cuối**
  `📌 {disclaimer}` (lấy từ brand.json, không viết đoạn pháp lý dài).
- **Thumbnail:** nền tối gần đặc, 1 nhân vật/vật chủ chốt rõ ở nửa phải (ผีปอบ / กระสือ / ศพ / แมวดำ),
  chữ tiêu đề 2-4 từ Thái đậm cỡ lớn (trắng/kem) ở trái, chấm sáng ấm quanh chi tiết chính.

## 7. Chuẩn bị đoạn short ngay khi viết kịch bản

- Chừa sẵn 1 đoạn 30-45 s tự đứng được ở nhịp 4 hoặc trong một lời kể: câu đầu đủ ngữ cảnh (không mở
  bằng "แล้ว/แต่"), có 1 **câu đinh ≤ 12 âm tiết**, kết bằng **câu lửng** chưa lộ đáp án; đánh dấu 1-2
  cue hiệu ứng mạnh trong `cues.json` ở đoạn này.
- Ghi sẵn **câu hỏi móc** ≤ 16 âm tiết, kết thúc `?` (vd *"แมวดำกระโดดข้ามศพ ทำไมคนตายถึงลุกขึ้นนั่ง?"*),
  bản rút gọn 2 dòng ≤ 18 ký tự hiển thị/dòng cho đầu khung (vd `แมวดำข้ามศพ\nทำไมคนตายลุก?`), và câu
  lửng cho thẻ cuối.

## 8. Checklist trước khi sinh giọng

- [ ] Nhịp 0 narrator đọc tên kênh `ร้อยผีราตรี` + tên truyện, pause ~0,9 s.
- [ ] Mở màn luật dân gian Thái + lời khai cá nhân + hẹn nhiều lời kể trong 45-60 s đầu.
- [ ] ≥ 3 đồ vật chứng xuyên suốt, đều trả lại ở chương lật mặt.
- [ ] Mỗi lời kể lộ ≥ 1 thông tin mới; không lặp lại y nguyên lời trước.
- [ ] Lật mặt giải thích được mùi/vết lạ, hành vi kỳ dị, động cơ hung thủ, lý do hồn ma không hại
      người vô tội.
- [ ] Kết có câu hỏi CTA 2-3 lựa chọn, giọng narrator; sau đó là cảm ơn + kêu gọi gửi truyện (nhắc
      email hiện trên hình/mô tả + bình luận), không đọc chữ Latin.
- [ ] Chữ viết thuần Thái trong `text` (không Latin/emoji); số viết bằng chữ Thái; `ๆ` đã khai triển
      hoặc để script tự làm; tên speaker khớp `voices`.
- [ ] Đủ âm tiết theo thời lượng; có đoạn short tự đứng được trước chương lật mặt.
- [ ] Disclaimer 1 dòng nhỏ cuối mô tả theo brand.json; không dùng tên người thật/tổ chức thật theo
      cách bôi nhọ.
