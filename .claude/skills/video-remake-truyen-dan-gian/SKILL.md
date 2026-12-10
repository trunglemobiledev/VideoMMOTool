---
name: video-remake-truyen-dan-gian
description: Công thức sản xuất và remake video "truyện kể dân gian/tâm linh" dạng hoạt hình 2D + giọng kể (kiểu kênh truyện audio 20–25 phút), kèm quy trình dùng tool VideoMMO Studio (nhập link YouTube → tách transcript/cảnh/khung hình → làm lại đồ họa → lồng tiếng OmniVoice → xuất video; hoặc dán truyện chữ → video thành phẩm có bong bóng thoại; dịch sang tiếng Thái). Dùng khi người dùng muốn phân tích một video truyện kể, viết truyện/kịch bản/storyboard cùng thể loại, viết prompt vẽ lại cảnh, chọn giọng OmniVoice, hoặc vận hành tool trong thư mục này. Sửa/thêm tính năng cho chính tool thì dùng skill videommo-app-dev.
---

# Video truyện kể dân gian — công thức & quy trình remake

Skill này được đúc kết từ việc phân tích một video mẫu thể loại *truyện tâm linh miền Tây kể ngôi thứ nhất* (≈23,6 phút, 1080p, ~5.000 âm tiết lời kể, 7 chương) và gói lại thành quy trình làm việc với tool **VideoMMO Studio** (`app/`, chạy bằng `run.ps1`).

## 1. "ADN" của format

### Cấu trúc câu chuyện (7 nhịp, tỷ lệ theo thời lượng)
| Nhịp | Vị trí | Vai trò |
|---|---|---|
| 1. Lore mở màn | 0 – 3,5% | Giới thiệu tín ngưỡng/tục lệ có thật (vd: đầu thai, dấu nhọ nồi). Kết bằng 1 câu gây tò mò. |
| 2. Biến cố | 3,5 – 22% | Câu thoại gây sốc (chính là câu trong tiêu đề), giới thiệu "tôi", gia đình, ngôi nhà, đồ vật then chốt. |
| 3. Leo thang | 22 – 45% | Dấu hiệu lạ lặp lại, người lớn tuổi bắt đầu tin; tiết lộ một cái tên/bí mật bị giấu nhiều năm. |
| 4. Người giải mã | 45 – 55% | Thầy/người hiểu chuyện xuất hiện, chỉ ra vật chứng. |
| 5. Vật chứng | 55 – 66% | Thư/đồ vật cũ đọc lên từng đoạn (cảnh cận, giữ lâu 20–45 s). |
| 6. Hành trình | 66 – 82% | Đi tìm người còn sống liên quan tới quá khứ. |
| 7. Giải tỏa | 82 – 100% | Lời xin lỗi/nhận nhau; kinh dị chuyển thành cảm động. Khép lại bằng lore ở nhịp 1. |

Điểm mấu chốt: **mở bằng sợ hãi, kết bằng nước mắt**. Bí mật gia đình + một câu nói "đợi cả một kiếp" là lõi cảm xúc.

### Tiêu đề, mô tả, chương
- Tiêu đề: `[Tình huống đời thường], một ngày nó nói: "[câu thoại gây sốc]" - [Tên series]`.
- Mô tả: 3 đoạn tóm tắt (lore → biến cố → lời hứa cảm xúc), danh sách **chương có mốc thời gian** (tên chương là trích thoại), dòng miễn trừ "truyện hư cấu, lấy cảm hứng từ tín ngưỡng dân gian", câu "nên nghe bằng tai nghe, vào ban đêm", lời kêu gọi đăng ký.

### Nhịp hình ảnh (đo trên video mẫu)
- Chuyển cảnh mờ dần (crossfade), không cắt cứng → bộ dò cảnh mặc định của ffmpeg (`scene>0.3`) **không bắt được**; phải dùng so sánh trễ 1 giây (tool đã làm).
- ~260–350 cảnh / 23,6 phút → **trung bình 4–5 s/cảnh**, trung vị ~3,8 s; cảnh vật chứng (lá thư) giữ tới ~45 s.
- Hình 2D phẳng, nhân vật đầu to kiểu "búp bê giấy", ít bối cảnh dùng lại nhiều lần (gian thờ, bếp, sân vườn, viện dưỡng lão). Cảnh ma: hạ sáng + vignette đậm. Chi tiết quan trọng: cận cảnh (gáy có vết bớt, lá thư).
- Phụ đề cứng trắng ở dải **86–93% chiều cao**; lời thoại có **nhãn tên nhân vật màu vàng** ngay trên; watermark tên kênh góc trên phải.

### Âm thanh
- Một giọng kể (ngôi thứ nhất), chậm, trầm; **~212 âm tiết/phút**. Nhạc nền ambient nhỏ, nổi lên ở chỗ ngắt chương (≈46 điểm nhạc trong video mẫu).

## 2. Quy trình remake bằng VideoMMO Studio

Chạy: `./run.ps1` rồi mở http://127.0.0.1:8780

1. **Nguồn** – dán link YouTube, chọn ngôn ngữ phụ đề (mặc định `vi`) và độ phân giải (720p là đủ để vẽ lại).
   Tool tải video + phụ đề, nếu không có phụ đề thì nhận dạng giọng nói bằng Whisper (chậm trên CPU).
2. **Dữ liệu** – xem metadata, chương, transcript tách câu có mốc thời gian, danh sách cảnh + khung hình chính.
   - Độ nhạy dò cảnh: 12 (mặc định). Giảm → nhiều cảnh hơn. Cảnh tối thiểu 2 s.
   - Làm sạch khung hình: `inpaint` xóa phụ đề cứng + watermark (dải 78–98% chiều cao, góc phải trên); `crop` cắt bỏ dải dưới rồi phóng to.
   - **Phân tích AI** (OpenCode Go `deepseek-v4.1-flash`, key trong Cài đặt): truyện + nhân vật/bối cảnh có `look_en` cố định, nhịp truyện + tên chương mới,
     sửa lỗi nhận dạng trong kịch bản + đánh dấu lời thoại, mô tả tiếng Anh cho từng cảnh, gợi ý giọng kể. Nên chạy trước khi vẽ lại/lồng tiếng.
3. **Đồ họa** – làm lại hình cho từng cảnh:
   - `local` (miễn phí, offline): cartoon / màu nước / chì màu / cổ điển / u tối. Chỉ đổi "chất liệu", bố cục giữ nguyên.
   - `gemini` / `openai` (cần API key): vẽ lại hẳn theo prompt, có thể dùng khung gốc làm tham chiếu bố cục hoặc vẽ mới chỉ từ lời kể.
   - **Gộp cảnh giống nhau** chỉ gộp các khung gần như trùng (cùng phông, cùng nhân vật, cùng tư thế) → tiết kiệm API một ít (video mẫu 276 → 251 ảnh). Không gộp theo "cùng bối cảnh" vì sẽ làm mất nhân vật.
   - Có thể tải ảnh của bạn lên thay từng cảnh.
4. **Giọng đọc OmniVoice**
   - Chọn nguồn giọng: *Thiết kế giọng* (giới tính/tuổi/cao độ), *Giọng mẫu của bạn* (3–10 s, cùng ngôn ngữ, có lời thoại khớp) hoặc *Ngẫu nhiên*.
   - **Nghe thử → Chốt giọng**: tool lưu câu thử làm giọng tham chiếu để mọi đoạn sau đọc cùng một giọng.
   - Sửa kịch bản trực tiếp ở bảng câu (để trống = bỏ câu). Chỉ những câu đã đổi mới bị đọc lại.
   - Nhịp: `natural` (đọc tự nhiên, hình tự co giãn theo lời) hoặc `match` (ép mỗi câu bằng thời lượng gốc).
5. **Xuất video** – 1080p/25fps, Ken Burns, crossfade 0,4 s, phụ đề mới (font Arial/Segoe hỗ trợ tiếng Việt), watermark của bạn, nhạc nền của bạn (tự hạ nhạc khi có lời).
6. **Cảnh HTML** (`/hv/`) – cách làm sát nhất với format gốc: hình vector phẳng được **code** bằng HTML/CSS/SVG rồi chụp từng khung thành video. Không cần AI vẽ ảnh nên nhân vật giữ nguyên ở mọi cảnh.
   - **Nhân vật**: định nghĩa bằng thông số (giới, tuổi, tóc, áo, màu, phụ kiện). Mẹo theo thể loại:
     - thầy cúng: khăn đóng, áo dài đen, râu dài;
     - bà/mẹ: áo bà ba, búi tóc;
     - đứa bé: áo thun vàng;
     - hồn ma: thêm `ghost` (mờ, chân tan dần).
   - **Bối cảnh**: chọn mẫu + giờ + đồ vật; hoặc tick "AI tự code bối cảnh SVG".
   - **Mỗi cảnh**: bối cảnh, tối đa 4 nhân vật (vị trí, nét mặt, hành động, ngồi/đứng, tay), máy quay, hiệu ứng.
     - Hồi tưởng → `sepia`; đêm → `night` hoặc `lamp`; bàn thờ → `smoke`; đoạn rùng rợn → `flicker` hoặc `red`.
   - **Dàn tự động** theo từ khóa (miễn phí), hoặc **AI dàn cảnh** (cần đã chạy Phân tích AI; AI xem khung gốc + lời kể).
   - Lồng tiếng đủ trước khi xuất, vì cảnh tự co giãn theo giọng mới.
   - Xuất: xem trước 45 s trước, rồi xuất đầy đủ. Hoặc đặt *Engine xuất = HTML* để nút xuất ở Studio dùng cảnh HTML.
7. **Khác hẳn video gốc** (Đồ họa → Cảnh HTML động → *Ý tưởng hình lấy từ: Chỉ lời kể*, mặc định).
   - AI chia video thành cảnh mới chỉ từ lời kể: điểm cắt, nơi chốn, giờ trong ngày, góc máy đều mới.
   - AI tự thiết kế nhân vật và bối cảnh, rồi code từng bối cảnh. Nó không xem khung hình, màu, bố cục hay ngoại hình nhân vật của video gốc.
   - Muốn vẽ sát bố cục gốc thì chọn *Bố cục video gốc*. Tool trả lại cách chia cảnh gốc và vẽ lại toàn bộ.
   - Hình mới không còn là bản sao, nhưng **lời kể vẫn là truyện của kênh gốc**. Muốn an toàn bản quyền thì viết lại truyện (đổi tình tiết, tên, lời văn) hoặc dùng truyện của bạn qua tab *Từ truyện chữ*.

### 2b. Truyện chữ → video thành phẩm

Ở trang chủ, chọn tab **Từ truyện chữ**, dán truyện hoặc mở file `.txt`, rồi bấm **Dựng video**.

Tool tự làm các bước sau:
1. AI đọc truyện.
2. Chia cảnh, mỗi cảnh 1–3 câu.
3. Gán người nói cho từng câu thoại.
4. Vẽ bối cảnh HTML có chuyển động, đặt nhân vật vào cảnh.
5. Lồng tiếng.
6. Xuất MP4.

- **Viết truyện để tool nhận đúng lời thoại**:
  - thoại đặt trong ngoặc kép `“…”` hoặc ở đầu dòng có gạch ngang `- …`;
  - ghi tên người nói ngay trước hoặc sau câu, ví dụ `- Con về đi. - Bà nói.`;
  - mỗi đoạn văn một ý.
- **Giọng đọc**, chọn một trong ba chế độ:
  - *Đọc lời kể, thoại hiện chữ* (mặc định): kiểu truyện tranh động;
  - *Đọc tất cả*;
  - *Không đọc, chỉ chữ*: chữ hiện theo tốc độ đọc khoảng 15 ký tự/giây, mỗi khung phụ đề hiện tối đa 7 giây.

  Có thể đổi chế độ sau khi dựng, ở mục **Giọng đọc → Lời thoại**.
- **Lời thoại hiện thành** (đổi lại được ở Xuất video):
  - *bong bóng* cạnh nhân vật, đuôi chỉ vào người nói;
  - *khung thoại* có tên, kiểu visual novel;
  - *phụ đề vàng*.
- Truyện tiếng Việt có thể chọn **Dịch sang tiếng Thái (AI DeepSeek)** ngay khi tạo. Truyện viết sẵn bằng tiếng Thái hoặc tiếng Anh thì giữ nguyên ngôn ngữ. Chữ Thái được vẽ bằng Chrome nên không lỗi font.
- Chưa có API key thì tool vẫn dựng được video, nhưng chia cảnh theo đoạn văn và dùng bối cảnh mẫu. Có key DeepSeek thì AI tự viết code bối cảnh theo từng địa điểm và giờ trong ngày.
- Thời lượng ước tính: khoảng 1 phút video cho mỗi 700–900 ký tự truyện.

## 3. Prompt vẽ lại cảnh

Khung prompt (tool tự ghép, có thể sửa):
```
Redraw this scene as {style}. Keep the same composition, camera angle, number of characters and their poses.
Scene context (Vietnamese narration): "{câu kể của cảnh}".
No text, no subtitles, no watermark, no logo. 16:9.
```
Gợi ý phong cách hợp thể loại:
- `Vietnamese folk horror ink-wash illustration, muted earth tones, soft paper texture`
- `cozy 2D storybook illustration, warm lantern light, Mekong delta countryside`
- `dark anime background art, moody rim light, volumetric fog`
- `paper-cut shadow puppet theatre, layered silhouettes, candle glow`
Giữ **một** phong cách cho cả video; dùng ảnh nhân vật đầu tiên làm chuẩn khi sửa tay.

## 4. Mẹo OmniVoice (k2-fsa/OmniVoice)

- Clone giọng là chế độ ổn định nhất; thiết kế giọng chỉ được huấn luyện cho tiếng Trung/Anh nên với tiếng Việt hãy *thiết kế → chốt → clone*.
- Giọng tham chiếu 3–10 s, cùng ngôn ngữ, nhập đúng lời thoại (bỏ trống sẽ phải tải Whisper, rất chậm trên CPU).
- Số được tool đổi sang chữ (`num2words`, tiếng Việt) trước khi đọc. Có thể chèn `[sigh]` cho tiếng thở dài.
- `num_step`: 16 (nhanh) / 32 (đẹp). `speed` 0,9–0,95 cho giọng kể chuyện ma.
- Máy không có GPU ≥ 6 GB: chạy CPU (chậm, ~ vài lần thời gian thực) hoặc chạy `app/omnivoice_server.py` trên máy GPU/Colab và điền `OmniVoice URL` trong Cài đặt.
- Model có thể đổi sang bản fine-tune tiếng Việt (ví dụ `termanteus/omnivoice-vietnamese`) trong Cài đặt.

## 5. Kiểm tra trước khi đăng

- [ ] Kịch bản đã được viết lại/đổi đủ nhiều (tên nhân vật, địa danh, chi tiết) — tool chỉ xử lý kỹ thuật, không thay bạn sáng tạo.
- [ ] Hình mới không còn phụ đề/watermark của kênh gốc.
- [ ] Giọng đọc là giọng thiết kế hoặc giọng bạn có quyền dùng — **không clone giọng người khác khi chưa được đồng ý** (điều khoản của OmniVoice cấm).
- [ ] Nhạc nền là nhạc bạn có giấy phép.
- [ ] Tiêu đề/mô tả/chương viết mới theo công thức ở mục 1.

> Lưu ý bản quyền: đăng lại câu chuyện, hình hoặc âm thanh của kênh khác (kể cả đã đổi hình, đổi giọng) vẫn có thể bị YouTube xử lý theo chính sách "nội dung dùng lại" và khiếu nại bản quyền. Dùng tool cho nội dung của chính bạn, nội dung đã xin phép, hoặc để học format rồi viết truyện mới.
