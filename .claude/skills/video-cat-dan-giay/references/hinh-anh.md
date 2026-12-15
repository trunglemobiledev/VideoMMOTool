# Hình ảnh cho video cắt dán

Chất của thể loại là **ảnh chụp cũ bị cắt bằng kéo**: người đen trắng có hạt in, đồ vật màu phai, viền giấy trắng dày, bóng đổ cứng. Video mẫu có ba loại hình:

| Loại | Trong video mẫu | Cách dùng trong storyboard |
|---|---|---|
| Người cắt viền | hai thanh niên, ảnh đen trắng nửa người, cử chỉ rõ; một người giữ màu xanh ở áo | `cutout`, ảnh xử lý `cut: "bw"` hoặc `"spot"` |
| Đồ vật cắt viền | xe hơi đỏ, căn nhà, ly cà phê, máy tính cũ, bàn tay chỉ | `cutout`, `cut: "color"` |
| Ảnh nền tràn khung | quán cà phê tường vàng; cái xô đỏ trong căn bếp xanh xám | `bg: {"photo": …, "tint": …}` |

Phần còn lại (vé số, điện thoại, đồng hồ, ô số, tờ ghi chú, mũi tên) là đồ vẽ bằng code, có sẵn, không cần ảnh.

## Lấy ảnh từ đâu (theo thứ tự ưu tiên)

1. **Ảnh của người dùng**: họ đưa thư mục ảnh thì dùng trước.
2. **Công cụ tạo ảnh đang có trong phiên** (một kết nối tạo ảnh, hoặc key Gemini/OpenAI trong `settings.json` của app VideoMMO: `gemini_image(prompt, None, key, model)` và `openai_image(prompt, None, key, base_url, model)` trong `app/pipeline/restyle.py` trả về bytes ảnh; hai hàm này chưa từng được thử với key thật). Công cụ tính phí thì hỏi người dùng trước khi gọi, nêu số ảnh định tạo.
3. **Không có gì**: dùng đồ vẽ sẵn (`figure`, `emoji`, `ticket`, `phone`, `clock`, `tiles`, `paper`) để video dựng được ngay, đồng thời ghi các prompt bên dưới vào `img/PROMPTS.md` trong thư mục video để người dùng tự tạo ảnh ở công cụ họ thích. Khi họ thả ảnh vào `img/`, chỉ cần khai báo trong `assets` và đổi `figure`/`emoji` thành `cutout`.

Đừng lấy ảnh người thật trên mạng: vừa vướng quyền hình ảnh, vừa không đồng bộ phong cách.

## Prompt tạo ảnh

Giữ **một đoạn mô tả nhân vật cố định** và dán y nguyên vào mọi prompt có người đó, chỉ đổi cử chỉ. Nền trắng trơn là điều kiện để cắt nền sạch.

**Người** (rồi cắt bằng `cut: "bw"`):
```
Vintage 1970s Vietnamese black-and-white photograph, [young man, short neat hair, round glasses, light short-sleeve shirt],
waist-up, [leaning forward, both hands open, surprised happy face], sharp focus, visible film grain, soft studio light,
isolated on a plain pure white background, no shadow on the background, no text.
```
Tạo mỗi nhân vật 2–3 biểu cảm (ngạc nhiên, cười, lo) để các hồi có hình khác nhau.

**Đồ vật** (`cut: "color"`):
```
Vintage colour product photo of [a red sedan car, three-quarter view], slightly faded 1970s print colours, soft even light,
the whole object in frame, isolated on a plain pure white background, no shadow, no text.
```

**Vật nhấn một màu** (`cut: "spot"`, `keep: "red"`): cùng prompt đồ vật, nói rõ màu chủ đạo ("a bright red plastic bucket"). Script giữ màu đó, phần còn lại thành đen trắng.

**Ảnh nền tràn khung** (không cắt):
```
Vintage colour photograph of [an old Saigon street-corner cafe, yellow weathered wall, green shutters, striped awning,
small metal tables and red plastic stools], eye level, empty of people, warm afternoon light, slightly faded 1970s film colours,
16:9, no text, no watermark.
```
Chừa khoảng trống ở nửa dưới vì người và nhãn sẽ đặt lên đó. Với khung dọc, xin tỉ lệ 9:16.

## Khai báo và cắt ảnh

Trong storyboard:
```json
"assets": {
  "ban":   { "src": "img/ban-ngac-nhien.png", "cut": "bw" },
  "than":  { "src": "img/ban-than-cuoi.png",  "cut": "spot", "keep": "green" },
  "xe":    { "src": "img/xe.png",             "cut": "color" },
  "quan":  "img/quan-ca-phe.jpg"
}
```
Có `cut` thì script tự tách nền, làm hiệu ứng in và thêm viền giấy, lưu vào `.build/assets/` (chỉ làm lại khi file gốc đổi). Không có `cut` thì ảnh dùng nguyên, hợp cho ảnh nền.

| `cut` | Kết quả |
|---|---|
| `bw` | đen trắng ngả ấm, hạt in, viền giấy |
| `spot` + `keep` (`red`/`green`/`yellow`/`blue`) | đen trắng, giữ một họ màu |
| `color` | màu phai kiểu ảnh in cũ |
| `keep` | chỉ tách nền và thêm viền |

Tùy chọn thêm: `"outline": 18` (độ dày viền, px), `"tol": 40` (nền không thật trắng thì tăng), `"bg": "grabcut"` (ép cách tách nền).

Chạy riêng để xem kết quả một ảnh:
```bash
$PY -X utf8 .claude/skills/video-cat-dan-giay/scripts/cutout.py img/ban.png thu.png --mode bw
```

Script in ra cách nó tách nền. Hãy mở ảnh kết quả (hoặc ảnh `stills`) mà nhìn:
- *"tách nền phẳng"*: nền trơn, thường sạch.
- *"dùng nền trong suốt có sẵn"*: PNG đã tách nền.
- *"GrabCut"*: nền phức tạp, viền hay lem. Nếu xấu thì tạo lại ảnh trên nền trắng, hoặc dùng ảnh đó làm `photo` (khung giấy chữ nhật) thay vì `cutout`.

PNG đã trong suốt mà không muốn xử lý gì thì khai báo dạng chuỗi và thêm `"outline": true` ở phần tử `cutout` để trình phát tự vẽ viền giấy.

## Ảnh nền

```json
"bg": { "photo": "quan", "tint": "warm", "zoom": [1.0, 1.08], "pos": "50% 40%" }
```
`tint`: `warm` (vàng ấm, cảnh đời thường), `green` (xanh xám, cảnh buồn/hồi tưởng), `bw`, `dark` (tối, để chữ nổi), `none`. Ảnh nền tự phóng chậm. Trên ảnh nền, đặt người ở hai góc dưới và nhãn ở trên; đừng phủ quá nửa ảnh.

## Khi chưa có ảnh: đồ vẽ sẵn

- `figure`: tượng bán thân giấy có chấm in. Đổi `hair` (`short`/`long`/`bun`/`bald`), `glasses`, `mood` (`smile`/`wow`/`sad`/`neutral`), `shirt` (`plain`/`dark`/`pattern`), `flip` để phân biệt nhân vật. Giữ nguyên bộ thông số cho một nhân vật suốt video.
- `emoji`: một emoji in kiểu sticker (🏠 🛵 🚗 ☕ 💍 📦…). Đủ để gợi đồ vật; emoji ký hiệu trừu tượng thì trông lạc tông, nên dùng nhãn chữ.
- Kể bằng chữ và đạo cụ: nhiều cảnh trong video mẫu chỉ có điện thoại + nhãn, hoặc vé + ô số. Thiếu ảnh thì nghiêng về các cảnh như vậy.

Luôn nói với người dùng rằng hình người đang là hình thế chỗ và video sẽ giống mẫu hơn khi có ảnh cắt dán thật.

## Tự ghép đạo cụ từ giấy

Truyện cần một vật chưa có sẵn (cái ví, phong bì, khung ảnh, tấm thẻ)? Ghép nó từ một `paper` màu tùy ý và vài phần tử con. Con có `z` âm thì nằm sau tờ giấy và thò ra ngoài; `"in": "none", "float": false` để cả cụm chuyển động như một khối. Kích thước con tính theo % của tờ giấy mẹ, nên đổi `w` của mẹ là cả cụm to nhỏ theo.

Cái ví có tiền thò ra:
```json
{ "type": "paper", "color": "#7a4526", "x": 27, "y": 56, "w": 34, "h": 36, "rot": -5, "at": 0.1, "in": "left", "items": [
  { "type": "ticket", "number": "500.000", "title": "TIỀN MẶT", "color": "#1d6a72", "color2": "#2f8f86", "x": 42, "y": -2, "w": 84, "rot": -7, "z": -1, "in": "none", "float": false },
  { "type": "ticket", "number": "500.000", "title": "TIỀN MẶT", "color": "#1d6a72", "color2": "#2f8f86", "x": 55, "y": 8, "w": 84, "rot": 4, "z": -1, "in": "none", "float": false },
  { "type": "paper", "color": "#5c3118", "x": 50, "y": 18, "w": 101, "h": 33, "shadow": false, "in": "none", "float": false },
  { "type": "paper", "color": "#d6a23a", "x": 50, "y": 36, "w": 8, "h": 15, "in": "none", "float": false } ] }
```

Tấm ảnh gia đình (khung trắng, nền ảnh nhạt, ba hình người):
```json
{ "type": "paper", "color": "white", "x": 73, "y": 52, "w": 32, "h": 62, "rot": 4, "cue": "một tấm ảnh", "items": [
  { "type": "paper", "color": "#a9c1b4", "x": 50, "y": 44, "w": 88, "h": 74, "shadow": false, "in": "none", "float": false },
  { "type": "figure", "hair": "short", "shirt": "dark", "mood": "smile", "x": 30, "y": 56, "w": 42, "in": "none", "float": false },
  { "type": "figure", "hair": "long", "shirt": "pattern", "mood": "smile", "flip": true, "x": 70, "y": 56, "w": 42, "in": "none", "float": false },
  { "type": "figure", "hair": "bun", "mood": "smile", "x": 50, "y": 66, "w": 28, "in": "none", "float": false } ] }
```

Tờ `ticket` đổi `title`, `number`, `color` là thành tờ tiền, phiếu thu, vé xe. Ghép xong nhớ nhìn ảnh thử: đạo cụ ghép dễ lệch tỉ lệ hơn đồ vẽ sẵn.
