# storyboard.json

Một file JSON mô tả cả video. Script đọc nó, tính thời gian theo lời đọc, rồi dựng từng khung.

Mục lục: [Khung file](#khung-file) · [Cảnh](#cảnh) · [Thời điểm](#thời-điểm-at-cue-out) · [Phần tử](#phần-tử) · [Hiệu ứng vào](#hiệu-ứng-vào-in) · [Chuyển cảnh](#chuyển-cảnh-enter) · [Nền và máy quay](#nền-và-máy-quay) · [Giọng, nhạc, tiếng động](#giọng-nhạc-tiếng-động) · [Công thức bố cục](#công-thức-bố-cục) · [Lỗi hay gặp](#lỗi-hay-gặp)

## Khung file

```json
{
  "title": "Tên video",
  "size": [1280, 720],
  "fps": 30,
  "chapter_word": "HỒI",
  "voice": { "speed": 1.12 },
  "assets": { "ban": { "src": "img/ban.png", "cut": "bw" } },
  "scenes": [ { "id": "mo-1", "say": "…", "items": [ … ] } ]
}
```

| Khóa | Ý nghĩa |
|---|---|
| `size` | `[1280, 720]` ngang, `[720, 1280]` dọc. Vị trí và cỡ chữ đều tính theo % khung, nên bố cục không phụ thuộc số điểm ảnh. Bản nét hơn: thêm `--scale 1.5` khi `render` (→ 1920x1080 hoặc 1080x1920), hoặc ghi thẳng `[1920, 1080]` ở đây |
| `fps` | 30 (mặc định). `--preview` tự dùng 15 |
| `chapter_word` | chữ trước số hồi: `HỒI`, `PHẦN`, `CHƯƠNG` |
| `theme` | đổi màu/phông: `bg` `bg2` `red` `yellow` `cream` `ink` `green` (mã màu), `fonts` (danh sách phông ưu tiên) |
| `assets` | tên → ảnh, xem `hinh-anh.md` |
| `music`, `sfx`, `sfx_volume`, `outro` | nhạc nền (đường dẫn), tắt tiếng động (`false`), âm lượng tiếng động (0,5), số giây giữ cảnh cuối (0,6) |

Phông chữ: trình phát tự chọn phông đậm đầu tiên **có đủ dấu tiếng Việt** trong máy (Anton, UTM Impact, …, cuối cùng là Segoe UI Black ép hẹp). `stills` in ra phông đang dùng.

## Cảnh

Mỗi cảnh thường là **một câu đọc**.

| Khóa | Ý nghĩa |
|---|---|
| `id` | tên ngắn không dấu, duy nhất (`tin-1`). Dùng trong cảnh báo và tên file giọng |
| `say` | câu đọc. Cảnh dài bằng câu này + 0,4 giây. Video không lời vẫn cần nó để tính độ dài cảnh và `cue` |
| `dur` | độ dài tối thiểu (giây). Cần cho cảnh không có `say` |
| `pause` | giây cộng thêm sau câu, để một hình "thở" (0,4–1) |
| `chapter` | tên hồi bắt đầu từ cảnh này; số hồi tự đánh. Nhãn hồi hiện 6 giây (`chapter_show`) |
| `enter` | cách vào cảnh: `cut` (mặc định), `zip`, `swipe`, `push` |
| `wipe` | vật quét ngang khi `enter: "swipe"` |
| `bg`, `cam`, `decor` | nền, máy quay, tắt họa tiết góc (`false`) |
| `items` | các phần tử trên hình |

## Thời điểm (`at`, `cue`, `out`)

Tính từ đầu cảnh.

| Viết | Nghĩa |
|---|---|
| `"cue": "200 triệu"` | xuất hiện đúng lúc cụm từ này được đọc. **Cách nên dùng.** Cụm từ phải có nguyên văn trong `say` của cảnh |
| `"at": 0.3` | 0,3 giây sau khi cảnh bắt đầu (hình nền, đạo cụ có mặt từ đầu) |
| `"at": "+0.4"` | 0,4 giây sau phần tử đứng ngay trước nó trong danh sách |
| `"at": "50%"` | giữa cảnh |
| `"out": 2.5` hoặc `"out": "@cụm từ"` | biến mất lúc đó (nhãn `???` nhường chỗ cho câu trả lời) |

Không ghi gì thì phần tử có mặt từ giây 0. `cue` tính theo vị trí cụm từ trong câu nên vẫn đúng khi đổi giọng; sai số khoảng 0,2 giây.

Cụm từ được đọc nhiều lần trong câu ("…một tờ… rồi một tờ nữa"): phần tử đầu tiên ghi `cue` đó ăn theo lần đọc đầu, phần tử kế tiếp ghi lại đúng `cue` đó ăn theo lần đọc sau. Với dãy đếm tăng dần, cứ ghi nguyên văn từng mốc (`"10 tờ"`, `"20 tờ"`, `"40 tờ"`), mỗi mốc có thời điểm riêng.

`check` in dưới mỗi cảnh một dòng `↳ 0.1 🏠 · 0.5 Nợ 3 tháng · 1.5 12 triệu`: thời điểm thật của từng phần tử. Nhìn dòng đó để biết nhịp có đều không.

## Phần tử

Chung cho mọi loại: `x`, `y` là **tâm** phần tử tính bằng % khung (0,0 = góc trên trái); `w` là bề rộng tính bằng % bề rộng khung; `rot` độ nghiêng; `z` lớp (số lớn nằm trên); `in` hiệu ứng vào; `scale`; `grow` (0,06 = phóng chậm thêm 6% suốt cảnh); `float: false` tắt rung nhẹ; `sfx: false` tắt tiếng động của nó.

### `label` — nhãn giấy xé (loại mặc định)
```json
{ "type": "label", "text": "10 tỷ", "color": "red", "size": "xxl", "x": 61, "y": 62, "rot": -2, "cue": "10 tỷ" }
```
- `color`: `yellow` (chữ đen), `red` (chữ kem), `cream` (chữ đen), `black` (chữ kem), `blackyellow` (nền đen chữ vàng), `green`.
- `size`: `xs` `s` `m` `l` `xl` `xxl`, hoặc một số (cỡ chữ tính bằng % bề rộng khung).
- Chữ tự in hoa; chữ `đ` ngay sau số giữ nguyên (`5.000đ`). `raw: true` để giữ nguyên hoa/thường.
- `count`: số chạy lên, `{ "from": 0, "to": 200000000, "dur": 0.9, "prefix": "+", "suffix": "đ" }`.

Sức chứa một dòng trên khung ngang (phông hẹp): `xxl` ≈ 10 ký tự, `xl` ≈ 16, `l` ≈ 24, `m` ≈ 36. Dài hơn thì tách hai nhãn xếp chồng, lệch nhau một chút.

### `text` — chữ trần, không nền
```json
{ "type": "text", "text": "Con gửi ba\ntiền mổ tim.", "font": "plain", "size": "m", "color": "black", "in": "type" }
```
`font`: `heavy` (mặc định, in hoa), `plain` (chữ thường, cho tin nhắn/ghi chú), `mono` (máy chữ, cho phép tính). `\n` để xuống dòng. `color`: `black` `red` `yellow` `cream` `green`.

### `tiles` — ô số, mỗi ký tự một ô
```json
{ "type": "tiles", "text": "280516", "color": "yellow", "size": "l", "cue": "trùng cả 6" }
```
Các ô bật ra lần lượt. Dùng cho dãy số, số tài khoản, `???`. `color`: `yellow` `cream` `red` `black`.

### `ticket` — tờ vé/phiếu có viền hoa văn
```json
{ "type": "ticket", "number": "280516", "title": "XỔ SỐ", "w": 44, "color": "#c8232b", "color2": "#3f8a4f" }
```

### `phone` và `paper` — vật chứa
```json
{ "type": "phone", "x": 30, "y": 72, "w": 36, "h": 170, "in": "up", "items": [
    { "type": "label", "text": "Ngân hàng", "color": "black", "size": "s", "x": 50, "y": 15 },
    { "type": "text",  "text": "Báo có", "color": "green", "size": "m", "x": 50, "y": 27, "cue": "báo có" } ] }
```
- `h` tính bằng % chiều cao khung (bỏ trống thì theo tỉ lệ mặc định). `h` lớn hơn 100 và `y` > 60 cho kiểu điện thoại khổng lồ tràn đáy như video mẫu.
- Phần tử con dùng `x`, `y`, `w`, `h` theo **% của màn hình điện thoại / tờ giấy** (`w: 80` = rộng bằng 80% vật chứa); cỡ chữ (`size`) thì vẫn theo khung hình. Thời điểm vẫn tính theo cảnh.
- `paper` thêm `color` (`cream` `yellow` `red` `black` `white` hoặc mã màu `#7a4526`): tờ ghi chú, hóa đơn, mảnh giấy.
- Phần tử con có `z` âm nằm **sau** tờ giấy và thò ra ngoài mép. Nhờ vậy ghép được đạo cụ riêng từ vài mảnh giấy (cái ví, phong bì, khung ảnh): xem "Tự ghép đạo cụ" trong `hinh-anh.md`.
- Bề rộng màn hình điện thoại chỉ khoảng 90% của `w`: nhãn bên trong nên từ `m` trở xuống.

### `cutout` và `photo` — ảnh
```json
{ "type": "cutout", "src": "ban", "x": 16, "y": 68, "w": 34, "flip": true, "at": 0 }
{ "type": "photo",  "src": "nha", "x": 70, "y": 50, "w": 30, "ratio": 1.25 }
```
`cutout`: hình cắt viền (ảnh khai báo trong `assets`). `photo`: ảnh chữ nhật trong khung giấy xé, cho ảnh không tách được nền. Thiếu ảnh thì hiện ô sọc đỏ và `stills` cảnh báo.

### `figure`, `emoji`, `clock`, `arrow` — đồ vẽ sẵn
```json
{ "type": "figure", "hair": "short", "glasses": true, "mood": "wow", "shirt": "plain", "flip": false, "w": 30 }
{ "type": "emoji",  "char": "🏠", "w": 26 }
{ "type": "clock",  "time": "08:12", "w": 28 }
{ "type": "arrow",  "color": "yellow", "w": 13, "rot": 180 }
```
`figure`: `hair` `short|long|bun|bald`, `mood` `smile|wow|sad|neutral`, `shirt` `plain|dark|pattern`. `arrow` chỉ sang phải khi `rot: 0`. Bỏ trống `w` thì: `figure` 26, `ticket` 36, `cutout`/`photo`/`phone`/`paper` 30, `clock` 18, `emoji` 14, `arrow` 12.

## Hiệu ứng vào (`in`)

| `in` | Trông thế nào | Mặc định cho |
|---|---|---|
| `slam` | đập xuống từ to về vừa, nhòe 0,2 giây; nhãn `l` trở lên làm rung khung | `label` |
| `pop` | bật ra có nảy | `tiles`, `text`, `emoji`, `clock` |
| `left` `right` `up` `down` | trượt vào từ mép đó, hơi xoay | hình và đạo cụ (tự chọn trái/phải theo vị trí) |
| `drop` | rơi từ trên xuống | |
| `fade` | hiện dần | |
| `type` | gõ từng chữ, có tiếng gõ | tin nhắn trong `phone` |
| `none` | có sẵn | vật nối tiếp từ cảnh trước |

Khi hai cảnh liền nhau cùng có một vật ở cùng vị trí (cái điện thoại), cho vật đó `"in": "none", "at": 0` ở cảnh sau để nó không bay vào lại.

## Chuyển cảnh (`enter`)

| `enter` | Trông thế nào | Dùng khi |
|---|---|---|
| `cut` | cắt thẳng | câu tiếp theo trong cùng một nhịp |
| `zip` | đường xé răng cưa quét từ trái sang, có tiếng xé giấy | mở một hồi mới |
| `swipe` | một vật to bay chéo che kín màn hình | nhảy thời gian/địa điểm; dùng đạo cụ chính của truyện |
| `push` | cảnh cũ trượt ra, cảnh mới trượt vào | cùng chỗ, đổi góc nhìn |

`wipe` cho `swipe`: một phần tử, ví dụ `{ "type": "ticket", "number": "280516" }`, hoặc tên một ảnh trong `assets`.

Cảnh mới lộ ra từ **giữa** chuyển cảnh (khoảng 0,15–0,25 giây đầu của nó diễn ra khi vật quét còn trên màn hình). Vì vậy hình hoặc đạo cụ chính của cảnh có `enter` nên có `at` từ 0 tới 0.12; để 0.3 là thấy một nhịp nền trơn.

## Nền và máy quay

```json
"bg": "paper"
"bg": "yellow"
"bg": { "photo": "quan", "tint": "warm", "zoom": [1.0, 1.08], "pos": "50% 40%" }
"cam": { "zoom": [1.0, 1.08], "pan": [0, 0, -3, 0] }
```
- Nền giấy: `paper` (xanh, mặc định), `red`, `yellow`, `cream`, `black`, hoặc mã màu `#…`. Giữ nền xanh cho hầu hết video; đổi màu nền một hai lần ở chỗ cao trào hoặc đoạn kết để đánh dấu.
- Ảnh nền: `tint` `warm` `green` `bw` `dark` `none`.
- `cam.zoom`: phóng từ … tới … suốt cảnh (mặc định 1 → 1,045, đủ để hình không đứng chết). `cam.pan`: trượt từ (x0, y0) tới (x1, y1), tính bằng % khung.

## Giọng, nhạc, tiếng động

```json
"voice": { "speed": 1.12, "num_step": 16 }
"voice": { "instruct": "female, young adult, moderate pitch", "speed": 1.12 }
"voice": { "ref_audio": "voice/mau.wav", "ref_text": "lời trong file mẫu", "speed": 1.1 }
"voice": { "files": "voice" }
"voice": false
```
- **Không ghi `instruct` lẫn `ref_audio`** (dòng đầu, cũng là khi bỏ hẳn khóa `voice`): dùng **giọng mặc định của skill**, file `assets/voice/giong-mac-dinh.wav`. Đó là giọng nam trẻ của video ví dụ 42 giây, do máy tạo ra chứ không phải giọng người thật. Mọi video dùng chung file này nên giọng giống hệt nhau từ video này sang video khác. Đây là lựa chọn thường ngày; ba dòng dưới chỉ dùng khi người dùng yêu cầu giọng khác.
- `instruct`: tạo một giọng **mới** theo mô tả. Giới tính `male|female`; tuổi `child|teenager|young adult|middle-aged|elderly`; cao độ `very low pitch|low pitch|moderate pitch|high pitch|very high pitch`. Script tạo một câu mẫu bằng mô tả này rồi dùng nó làm giọng chuẩn cho mọi câu, nên giọng không đổi giữa các cảnh.
- `ref_audio` + `ref_text`: dùng giọng mẫu 3–10 giây của người dùng (chỉ giọng họ có quyền dùng).
- `speed` 1,1–1,15 cho nhịp nhanh của thể loại; `num_step` 16 nhanh, 32 mượt hơn.
- `files`: thư mục chứa `<id cảnh>.wav|mp3|m4a`. Khoảng lặng đầu/cuối tự cắt.
- Câu đọc lưu theo từng câu; sửa một câu thì chỉ câu đó đọc lại.
- Tiếng động tự sinh theo hình: nhãn đập → "thụp", vật trượt → "vút", `zip` → tiếng xé, ô số → "tách", gõ chữ → tiếng gõ.
- Nhạc: `"music": "nhac.mp3"` hoặc `--music`; tự lặp, tự hạ khi có lời, tắt dần ở cuối.

## Công thức bố cục

Tọa độ cho khung ngang; đổi trái/phải tùy ý.

**Mở đầu: người + con số** (móc câu)
```json
{ "type": "cutout", "src": "ban", "x": 17, "y": 68, "w": 34 },
{ "type": "label", "text": "Nếu bạn trúng số", "color": "yellow", "size": "m", "x": 44, "y": 16, "rot": -4, "cue": "trúng số" },
{ "type": "ticket", "number": "280516", "x": 66, "y": 32, "w": 46, "at": 0.2 },
{ "type": "label", "text": "10 tỷ", "color": "red", "size": "xxl", "x": 62, "y": 64, "cue": "10 tỷ" }
```

**Điện thoại + lời giải thích**: điện thoại `x` 28–32, `y` 72, `w` 36–40, `h` 170; hai ba nhãn bên phải ở `x` 66–76, `y` 30 / 54 / 72.

**Danh sách khoản tiền**: hình đồ vật bên trái (`x` 22, `w` 26–30), nhãn tên `cream` `m` ở (63, 30), nhãn số `red` `xl` ở (64, 58).

**Hai lựa chọn**: nhãn dẫn `cream` `m` ở (50, 18); lựa chọn A `yellow` `xl` ở (27, 50) nghiêng -4; lựa chọn B `red` `xl` ở (74, 56) nghiêng 3; ô `?` ở (50, 84).

**Đối thoại**: hai người ở (15, 68) và (85, 68) (người phải `flip`), nhãn thoại `yellow` `l` ở (50, 24), đạo cụ ở (50, 80). Hợp với ảnh nền.

**Phép tính**: `paper` bên trái có dòng `mono` gõ từng chữ và nhãn kết quả; bên phải nhãn `cream` + con số `red` `xl`.

**Khung dọc**: nhãn dẫn (48, 13) → con số lớn (48, 27) → hình (50, 55, `w` 70) → câu hỏi (46, 76). Chữ cần đọc nằm trong `x` 6–86, `y` 9–80 (ngoài vùng đó là giao diện TikTok/Reels/Shorts). Một dòng chứa ít hơn khung ngang: `xxl` ≈ 6–7 ký tự, `xl` ≈ 11, `l` ≈ 17, `m` ≈ 26. Điện thoại khung dọc: `w` 80, `h` 100, `y` 78, chữ bên trong cỡ `m`.

## Lỗi hay gặp

| Cảnh báo | Sửa |
|---|---|
| `chữ … tràn khung` | giảm một cỡ `size`, rút chữ, hoặc dời `x` vào trong |
| `chữ … và … đè lên nhau` | cách nhau ít nhất 16 đơn vị `y` với cỡ `l`, 22 với `xl` |
| `cue … không có trong câu đọc` | `cue` phải trùng nguyên văn một đoạn của `say` (kể cả số viết bằng số) |
| `… s đầu cảnh chỉ có nền trống` | cho hình/đạo cụ chính `"at": 0.1` thay vì `cue`; nhãn vẫn theo `cue` |
| `… s liền không có gì mới trên hình` | thêm một nhãn có `cue` trong khoảng đó, cho một hình vào muộn hơn, hoặc tách câu thành hai cảnh |
| `chưa có ảnh … trong assets` | khai báo trong `assets`, hoặc tạm thay bằng `figure`/`emoji` |
| `KHÔNG CÓ LỜI ĐỌC` | xem mục Lời đọc trong SKILL.md |
| Cảnh quá ngắn (dưới 1,5 giây) | gộp câu với cảnh bên cạnh hoặc thêm `pause` |
| Nhãn xuất hiện sát cuối cảnh rồi mất ngay | cụm từ nằm cuối câu: thêm `pause: 0.5` cho cảnh |
