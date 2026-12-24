# Storyboard JSON

Một file = một video. Tên file thành tên video (`dai.json` → `dai.mp4`). Danh sách tên hợp lệ luôn lấy bằng lệnh `ten`, đừng đoán. Hai ví dụ chạy được: `assets/example/ngan.json` (dọc 55 giây) và `assets/example/dai.json` (ngang gần 5 phút).

## Cấp ngoài cùng

```json
{
  "title": "Ông này phát minh xe đẩy, rồi phải thuê người đóng giả khách",
  "format": "doc",
  "target": 55,
  "voice": {"name": "ngoc_huyen", "speed": 1.08, "gap": 0.24},
  "music": "to_mo",
  "pronounce": {"Goldman": "Gôn-men"},
  "cast": {"goldman": {"base": "ong_chu"}, "an": {"base": "chang_trai", "shirt": "#2f86d6"}},
  "shots": []
}
```

| Khóa | Nghĩa | Mặc định |
|---|---|---|
| `format` | `ngang` 1920×1080 hoặc `doc` 1080×1920 | ngang |
| `target` | thời lượng muốn có, giây; `kiem` báo lệch bao nhiêu ký tự | không |
| `voice` | `name`, `speed`, `gap` (nghỉ giữa câu) | ngoc_huyen, 1.08, 0.24 |
| `music` | `to_mo`, `vui`, `am`, `cang`, `none` | to_mo |
| `music_db`, `ambience_db` | so với giọng | -21, -31 |
| `auto_sfx` | tự thêm tiếng vút, bật, đếm số, bước chân | true |
| `captions` | in phụ đề lên hình (file `.srt` luôn có) | false |
| `watermark` | tên kênh góc phải trên | trống |
| `tail`, `fade_out` | giây lặng cuối video, giây mờ dần | 0.8, 0 |
| `cast` | nhân vật riêng, thừa kế từ mẫu qua `base` | |

Khóa của một nhân vật: `base, shirt, hair, hairC, hat, hatC, outfit, tie, glasses, face_hair, body, kid, skin`.

## Một cảnh

```json
{
  "say": "Gắn bánh xe vào giỏ, vậy là ông có chiếc xe đẩy đầu tiên.",
  "set": {"name": "nha_may"},
  "actors": [{"id": "g", "who": "goldman", "at": [-0.7, 0], "pose": "hold", "hold": "wrench", "face": "smug",
              "acts": [{"t": "@chiếc xe", "pose": "open", "face": "happy", "hold": "none"}]}],
  "props": [{"id": "xe", "type": "cart", "at": [0.9, 0, 0], "enter": "bung", "t0": "@chiếc xe"}],
  "cam": {"shot": "toan", "on": ["g", "xe"], "move": "vao"},
  "sfx": [{"name": "a_ha", "t": "@chiếc xe"}]
}
```

- `say`: lời đọc. Kết thúc **không** có `. ! ? …` thì đọc liền hơi sang cảnh sau. Cảnh câm: bỏ `say`, đặt `dur`.
- `lead` / `pause`: lặng trước / sau lời của cảnh, giây.
- `trans`: chuyển **vào** cảnh này: `cat` (mặc định), `vut_trai`, `vut_phai`, `zoom`, `chop` (chớp trắng), `mo`, `den`. Dùng cho dưới 1/6 số cảnh, để đánh dấu sang phần mới.
- `title`: chữ lớn phủ màn hình `{"text", "y": 0.12, "t": 0.1, "t1": "@từ"}`; `y` tính theo chiều cao khung. Biển hiệu trong nhà tự ẩn khi có tiêu đề ở mép trên.
- `shake`: danh sách mốc rung máy. `sfx`: `{"name", "t", "db": -9}`.

**Mốc thời gian** (`t`, `t0`, `t1`, `delay`): số giây tính từ đầu cảnh, `"@từ"` (lúc đọc tới từ đó trong `say`), `"@từ+0.2"`, `"50%"`, `"het-0.5"`. Ưu tiên `@từ`: đổi giọng hay sửa lời thì hình vẫn khớp. Chữ sau `@` phải viết y như trong `say`.

## `keep`: cắt máy trong cùng một chỗ

`"keep": true` giữ bối cảnh, nhân vật và đồ vật ở trạng thái cuối của cảnh trước; chỉ ghi phần thay đổi. Đây là cách cắt từ toàn sang cận.

- `actors` ghép theo `id`; nhân vật không nhắc tới vẫn đứng đó.
- Có ghi `props` thì đồ cũ **mất hết**; muốn giữ và thêm thì đặt `"keep_props": true`. `"props": []` để dọn sạch.
- Phải đổi `cam`, không thì cắt cảnh trông như giật hình.

## Tọa độ

Đơn vị mét. `x` trái âm phải dương, `y` lên cao, `z` dương là tới gần máy. Nhân vật cao khoảng 1,9 (đầu ở 1,5; trẻ con ×0,85) và `at` là `[x, z]`. Đồ vật `at` là `[x, y, z]` với `y` là **đáy** vật.

| Cỡ cảnh | Dùng khi | Nửa bề ngang thấy được: ngang / dọc |
|---|---|---|
| `rong` | cả không gian, đám đông | 4,1 / 1,5 |
| `toan` | nhân vật từ đầu tới chân | 2,7 / 0,85 |
| `trung` | từ đùi lên | 1,8 / 0,58 |
| `can` | mặt và tay | 1,2 / 0,38 |
| `dac_ta` | chỉ khuôn mặt | 0,7 / 0,22 |

Khung dọc rất hẹp. Vật phụ để **trên đầu** nhân vật, hoặc cho `id` của nó vào `cam.on` để máy tự lùi cho vừa. Hai người trong khung dọc: đặt x ở -0.65 và 0.65.

## Máy quay `cam`

`{"shot", "on", "move", "amt", "angle", "yaw", "h", "dx", "dy", "follow", "to"}`

- `on`: id, danh sách id (tự nới cho đủ mọi thứ), hoặc điểm `[x, y, z]`.
- `move`: `vao, ra, trai, phai, len, xuong, vong_trai, vong_phai, vao_nhanh, ra_nhanh, lac, dung`. Cảnh thường dùng `vao` hoặc `ra`; `vao_nhanh` cho câu móc và cú sốc. Đừng để ba cảnh liền cùng một kiểu.
- `h`: ép chiều cao khung (mét) khi muốn nới hay siết; `dx`, `dy` lệch tâm theo tỉ lệ khung.
- `angle`: `ngang, cao, thap, tren` hoặc số độ.
- `to`: `{"shot", "on", "t": "@từ", "dur": 0.6}` lia sang chỗ khác giữa cảnh. Rất hợp để lật ra tấm bảng hoặc khuôn mặt.
- `follow: true` khi nhân vật đi.

## Nhân vật

`{"id", "who", "at", "flip", "scale", "pose", "face", "look", "hold", "hold2", "talk", "lean", "tilt", "enter", "t0", "t1", "acts", "move"}`

- `acts`: đổi trạng thái giữa cảnh, `[{"t", "pose", "face", "hold", "look", "hop", "shake", "fall"}]`. Mỗi cảnh trên 2 giây nên có ít nhất một `acts` hoặc một đồ vật xuất hiện, không thì hình chết.
- `look`: số -1 (trái) tới 1 (phải). Hai người nói chuyện thì nhìn vào nhau.
- `move`: `[{"t", "to": [x, z], "dur": 1.5 | "het", "jump", "slide"}]`, tự bước chân.
- `hold`: tên có sẵn hoặc bất kỳ emoji nào. `"none"` để buông.
- `talk: true`: mấp máy miệng theo lời đọc. Chỉ bật khi nhân vật đang "nói" câu đó.

## Đồ vật

Chung: `id, at, rot, tilt, scale, enter, t0, t1, move, float, swing, pulse, spin, shake, on: {"actor": id}`. `enter`: `bung, trai, phai, duoi, tren, mo`.

| Loại | Khóa riêng |
|---|---|
| `sign` bảng chữ | `text, sub, size: [rộng, cao], bg, fg, subC, border, glow, pole` |
| `led` bảng số | `text` hoặc `count: [từ, đến], dur, pre, suf, dec`; `sub, size, fg, pole` |
| `text` chữ nổi | `text, h, fg` |
| `icon` | `icon` (emoji bất kỳ), `size` |
| `bottle` chai nước | `size, color` |
| `bubble` lời/ý nghĩ | `text, w, h, think` |
| `bars` biểu đồ | `values, labels, show, colors, h, w, delay` |
| `stack` chồng giấy | `grow: [từ, đến], dur, w, text` |
| `phone`, `tv`, `whiteboard`, `blackboard`, `computer` | `text, sub, bg, fg`, cỡ `h` / `w` / `size` |
| `crowd` đám đông | `n, w, deep, seed, pose: [...], face: [...], hold, acts, enter` |
| `cart` xe đẩy | `fill, seed, color` |
| `trafficlight` đèn giao thông | `on_color: do/vang/xanh`, `blink` |
| `roadsign` biển báo | `kind: cam/lenh/nguy`, `text`, `h` |
| `fountain` đài phun nước | |
| `arrow`, `cross`, `check` | `size, color, dir` |
| `box` | `size: [r, c, s], color, text` |
| `group` khối tự ghép | `parts: [{"shape": "box", "p", "size", "color"}]` |
| `svg` | `svg` (mã SVG), `w` |
| `rain, snow, confetti, moneyrain, smoke, fire, spot` | hiệu ứng |

Thiếu đồ vật nào: tìm emoji trước, rồi `box`/`group`, cuối cùng mới vẽ `svg` (viền `#1c1922`, nét dày cho hợp kiểu).

**Đẩy xe sang phải:** nhân vật `pose: "push"`, xe `{"type": "cart", "on": {"actor": "a"}, "at": [1.2, 0, 0.05]}`. Sang trái: nhân vật thêm `flip: true`, xe `at: [-1.2, 0, 0.05], rot: 180`.

**Ngồi bàn giấy:** nhân vật `at: [0, -0.55]`, bàn `{"type": "desk", "at": [0, 0, 0], "text": "GIÁM ĐỐC"}`.

## Bối cảnh `set`

Tên trơn hoặc `{"name", "sign", "color", "bg", "light", "night", "seed", "mirror"}`. `sign` đổi chữ biển, `false` để bỏ. Riêng `duong_pho` có thêm `shift` (dời dãy nhà, mét), `shop` 0-3 (đổi tiệm), `lamp` (vị trí cột đèn đường): video nhiều cảnh phố thì đặt mỗi nơi một bộ khác nhau, cột đèn đừng để ngay sau đầu nhân vật. `trong` + `color` là phông trơn: dùng cho con số, so sánh, ý trừu tượng; đừng quá 1/4 số cảnh.

## Lỗi hay gặp

| Thấy | Sửa |
|---|---|
| `bị mép khung cắt` | hạ `y`, thu nhỏ, hoặc tăng `cam.h` |
| `nằm ngoài khung hình` | cho id vào `cam.on`, hoặc kéo `x` vào |
| `không thấy từ` | chữ sau `@` khác chữ trong `say` |
| chữ nổi đè lên mặt | mặt chiếm y từ 1,2 tới 1,85: đặt chữ trên 1,95 hoặc lệch sang bên |
| biển hiệu chữ bị cắt đôi | bình thường ở cảnh cận; chữ cần đọc thì dùng `sign` riêng |
