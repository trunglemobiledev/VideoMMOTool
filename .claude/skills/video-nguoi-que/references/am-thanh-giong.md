# Giọng, nhạc, tiếng động

## Giọng Piper

Giọng nằm ở `data/piper/<tên>.onnx` kèm `<tên>.onnx.json` (thư mục này không đưa lên git). Có thể thêm một thư mục nữa bằng biến môi trường `PIPER_VOICES`.

| Giọng | Chất | Dùng cho |
|---|---|---|
| `ngoc_huyen` | nữ, rõ, lanh, ~17 ký tự/s | mặc định, gần giọng video mẫu nhất |
| `hong_hanh` | nữ, chậm hơn một chút | chuyện nhẹ, ấm |

Giọng khác trong thư mục vẫn dùng được qua `voice.name`; đọc thử một câu trước. Máy mới chưa có giọng thì lệnh sẽ liệt kê giọng đang có; chép file `.onnx` và `.onnx.json` vào `data/piper`.

- `speed`: 1.0-1.08. Bản ngắn 1.08, bản dài 1.0-1.03. Trên 1.15 nghe hụt chữ.
- Số, phần trăm, tiền, `km`, `kg` tự đổi thành lời. Từ khó thì `pronounce: {"Walmart": "Oan-mát"}`; chữ trên hình không đổi.
- Lời đọc được giữ lại theo từng câu, sửa câu nào chỉ đọc lại câu đó.

Lệnh `nghe` cho Whisper chép lại lời rồi so với kịch bản. Chữ thường bị lệch thì sửa thật (đổi từ hoặc `pronounce`). Tên nước ngoài bị lệch thường do Whisper viết khác, không phải đọc sai. Lần đầu chạy có thể phải tải mô hình khoảng 1,6 GB.

## Tiếng động

Khi `auto_sfx` bật, máy đã lo: vút khi đổi bối cảnh, vút mạnh khi có `trans`, "bụp" khi đồ vật `enter: "bung"`, tiếng đếm khi LED chạy số, tiếng giấy khi chồng giấy cao lên, bước chân. Chỉ tự thêm ở **điểm nhấn**, khoảng 1 trong 3-4 cảnh:

| Lúc | Tiếng |
|---|---|
| nảy ra ý | `a_ha`, `ding` |
| đúng / sai | `dung` / `sai`, `that_bai` |
| tiền | `tien` |
| bất ngờ, hụt hẫng | `bong`, `rung`, `thit` |
| thời gian | `dong_ho` |
| dẫn tới cú lật | `len_giong` |
| kết quả tốt | `chien_thang`, `vo_tay` |
| đồ vật | `chuong, xe, go_phim, chup, dong_dau, giay, bip, dien, mua, tim, phep, ong` |

`db` mặc định -9; tiếng chói (`sai`, `chuong`) để -13. Lời đọc luôn phải nghe rõ hơn.

## Nhạc

Nhạc tổng hợp tại chỗ nên không vướng bản quyền: `to_mo` (tò mò, mặc định), `vui`, `am` (ấm), `cang` (căng), `none`. Nhạc tự hạ khi có lời. Muốn y như video mẫu thì `none`.

Bản trộn cuối: -14 LUFS, đỉnh khoảng -1,3 dB, đúng mức các nền tảng.
