# Hình ảnh cho video cắt dán

Chất của thể loại là **ảnh chụp cũ bị cắt bằng kéo**: người đen trắng có hạt in, đồ vật màu phai, viền giấy trắng dày, bóng đổ cứng. Video mẫu có ba loại hình:

| Loại | Trong video mẫu | Cách dùng trong storyboard |
|---|---|---|
| Người cắt viền | hai thanh niên, ảnh đen trắng nửa người, cử chỉ rõ; một người giữ màu xanh ở áo | `cutout`, ảnh xử lý `cut: "bw"` hoặc `"spot"` |
| Đồ vật cắt viền | xe hơi đỏ, căn nhà, ly cà phê, máy tính cũ, bàn tay chỉ | `cutout`, `cut: "color"` |
| Ảnh nền tràn khung | quán cà phê tường vàng; cái xô đỏ trong căn bếp xanh xám | `bg: {"photo": …, "tint": …}` |

Phần còn lại (vé số, điện thoại, đồng hồ, ô số, tờ ghi chú, mũi tên) là đồ vẽ bằng code, có sẵn, không cần ảnh.

## Lấy ảnh từ đâu

Ảnh thật làm video sinh động hơn hẳn hình giấy vẽ sẵn, nên **có chủ đề là chủ động đi tìm ảnh**, không đợi người dùng đưa. Thứ tự:

1. **Ảnh của người dùng**: họ đưa thư mục hay file thì dùng trước (mục "Ảnh người dùng đưa" bên dưới).
2. **Tìm trên mạng** bằng `scripts/images.py search`: Openverse và Wikimedia Commons (không cần key), thêm Pexels/Pixabay nếu có `PEXELS_API_KEY`/`PIXABAY_API_KEY` (biến môi trường hoặc `pexels_api_key`/`pixabay_api_key` trong `settings.json` của app). Script chỉ nhận ảnh dùng được trong video kiếm tiền và được cắt sửa: CC0, public domain, CC BY, giấy phép Pexels/Pixabay; bỏ NC, ND, và BY-SA (thêm `--allow-sa` chỉ khi người dùng chấp nhận). Tốt nhất cho đồ vật và ảnh nền.
3. **Công cụ tạo ảnh đang có trong phiên** (một kết nối tạo ảnh, hoặc key Gemini/OpenAI trong `settings.json` của app VideoMMO: `gemini_image(prompt, None, key, model)` và `openai_image(prompt, None, key, base_url, model)` trong `app/pipeline/restyle.py` trả về bytes ảnh; hai hàm này chưa từng được thử với key thật). Công cụ tính phí thì hỏi người dùng trước khi gọi, nêu số ảnh định tạo. Hợp nhất cho **nhân vật chính** (cần cùng một người qua nhiều biểu cảm, điều ảnh mạng không cho được).
4. **Không có gì hợp**: dùng đồ vẽ sẵn (`figure`, `emoji`, `ticket`, `phone`, `clock`, `tiles`, `paper`) để video dựng được ngay, ghi prompt vào `img/PROMPTS.md`, và **xin người dùng đúng tấm còn thiếu** ("cần một ảnh cái ví da cũ, nền trơn; thả vào img/ tên `vat_vi.jpg`").

Người dùng dặn không tải gì thêm thì bỏ bước 2, nói rõ trong báo cáo.

**Ảnh người trên mạng**: chỉ dùng người lạ trong ảnh stock/tư liệu có giấy phép ở trên, ở vai trung tính hoặc tích cực (người đi đường, khách quán, đám đông, ảnh tư liệu xưa). Không dùng người nổi tiếng, ảnh báo chí, ảnh trẻ em nhận ra mặt, và không đặt mặt người thật vào vai xấu (lừa đảo, nợ nần, phạm tội, bệnh tật): những vai đó dùng ảnh tạo ra hoặc `figure`. Nhân vật "bạn" xuyên suốt cũng nên là ảnh tạo hoặc `figure`, vì ảnh mạng không giữ được cùng một người.

### Tìm ảnh trên mạng

```bash
I=.claude/skills/video-cat-dan-giay/scripts/images.py
$PY -X utf8 $I needs  workspace/ten/storyboard.json        # liệt kê ảnh storyboard gọi mà chưa có + đồ thế chỗ thay được → img/can-tim.json
$PY -X utf8 $I search workspace/ten/img                    # tìm mọi mục trong can-tim.json đã có "query"
$PY -X utf8 $I search workspace/ten/img --id xe --q "red vintage car" --kind object --n 8   # tìm một mục lẻ
$PY -X utf8 $I pick   workspace/ten/img xe 3 --desc "xe hơi đỏ cũ, nhìn chéo"             # chọn ứng viên số 3 → img/xe.jpg + nhãn
$PY -X utf8 $I assets workspace/ten/storyboard.json        # nhãn → khối "assets" của storyboard + img/NGUON-ANH.md
```

Cách làm:

- **Lên danh sách trước khi tìm.** Đọc lời đọc, mỗi cảnh chọn một vật hoặc một bối cảnh cụ thể nhìn thấy được (cái ví, tờ hóa đơn, quán cà phê, bến xe), đặt id cho nó trong storyboard (`cutout`/`photo`/`bg.photo`), rồi chạy `needs`. Mở `img/can-tim.json`, điền `query` cho từng mục. `needs` cũng liệt kê các `figure`/`emoji` hiện có: cái nào là một vật cụ thể thì đáng thay bằng ảnh thật.
- **Từ khóa tiếng Anh, 2–4 từ, danh từ cụ thể**: `leather wallet`, `vietnam street cafe`, `old banknotes`, `alarm clock`. Thêm `vintage`/`old` khi muốn chất cũ. Công cụ tìm kiếm đòi khớp mọi từ, nên script tự nới từ khóa dài (bỏ chữ "isolated", "background", rồi bớt từ cuối) và in từ khóa nó đã dùng.
- **Nhìn tờ ứng viên** (`img/_ung-vien/<id>/sheet.jpg`) bằng Read trước khi chọn. Mỗi ô ghi kích thước, "nền trơn"/"nền rối"/"PNG trong", giấy phép, tên ảnh. Đồ vật để cắt: chọn ảnh **nền trơn**, cả vật nằm trọn trong khung, không có thước đo hay chữ (ảnh bảo tàng trên Commons hay kèm thước). Ảnh nền: chọn ảnh ngang, chừa khoảng trống để đặt nhãn, không có chữ/logo to. Không tấm nào hợp thì tìm lại với từ khóa khác (`--redo`), đừng chọn đại.
- `pick` chép ảnh thành `img/<id>.jpg`, ghi nhãn kèm nguồn, tác giả, giấy phép. Ảnh nền rối mà dùng làm `cutout` thì script đánh dấu để bạn nhìn lại kết quả cắt; xấu thì đổi sang `photo` (khung chữ nhật có viền trắng, vẫn đúng chất cắt dán).
- Ứng viên không chọn nằm trong `img/_ung-vien/`, xóa được khi xong video.
- **Ghi công**: `assets` viết `img/NGUON-ANH.md`. Ảnh CC BY bắt buộc ghi tác giả và giấy phép: đưa phần "Ghi công" cho người dùng dán vào mô tả video, và nói điều đó trong báo cáo cuối.

### Ảnh người dùng đưa, và dán nhãn

Mọi ảnh của một video có nhãn trong `img/nhan.json`; storyboard gọi ảnh bằng id ở đó. Một nhãn:

```json
"vi": { "file": "vi.jpg", "kind": "object", "desc": "hai cái ví da đen, nền trắng", "tags": ["ví", "tiền"],
        "cut": "color", "keep": null, "plain_bg": true, "labeled_by": "claude",
        "source": { "site": "openverse/flickr", "page": "https://…", "author": "…", "license": "CC BY 2.0", "attribution_required": true } }
```

`kind`: `person` / `object` / `background` / `texture`. `labeled_by`: `user` (người dùng đặt), `claude` (bạn đã nhìn và ghi), `auto` (script đoán, chưa ai xem).

Ba cách dán nhãn, dùng được lẫn nhau:

- **Người dùng tự đặt bằng tên file**: tiền tố `nguoi_`, `vat_`, `nen_` cho biết loại, phần sau là id (`nguoi_ban-cuoi.png` → id `ban-cuoi`, loại người). Hoặc họ nói trong chat ("ảnh IMG_2041 là tiệm net, dùng làm nền"): ghi lại bằng `label … --by user`.
- **Script đoán**: `scan img/` đọc mọi ảnh chưa có nhãn, đoán loại (nền trong suốt/trơn → đồ vật để cắt; ảnh ngang nền rối → ảnh nền), kiểu cắt (người → `bw`, có mảng đỏ/xanh lá nổi → `spot`), và làm tờ xem `img/_sheet.jpg` có id trên từng ô.
- **Bạn tự dán**: mở `_sheet.jpg` bằng Read, với mỗi ảnh còn `auto` hoặc chưa có mô tả thì nhìn rồi ghi: `label img <id hoặc tên file> desc="…" kind=person cut=spot keep=green tags=a,b id=ten-moi`. Mô tả ngắn cái gì trong ảnh, góc nhìn, biểu cảm (với người), màu chủ đạo: đó là thứ bạn dùng để chọn ảnh cho từng cảnh mà không phải mở lại ảnh.

Nhãn người dùng đặt thì giữ nguyên, chỉ bổ sung phần trống. Xong thì `assets` để đưa vào storyboard. Ảnh có nhãn mà chưa cảnh nào dùng được in ra cuối lệnh `assets`: xem có cảnh nào đang dùng `figure`/`emoji` thay được bằng nó không.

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
