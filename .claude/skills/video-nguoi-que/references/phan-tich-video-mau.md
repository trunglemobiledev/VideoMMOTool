# Phân tích video mẫu (người que, chuyện hành lý sân bay)

Đo từ một video dọc 58,1 giây người dùng đưa. Các con số này là mốc để so khi video mới "chưa giống".

## Hình

| Thông số | Đo được | Skill đang làm |
|---|---|---|
| Khung | 720×1280, 30 fps | 1080×1920 (ngắn), 1920×1080 (dài), 30 fps |
| Số cảnh | 20 cảnh / 58,1 s, trung bình 2,9 s | 2,5-3,2 s/cảnh; `kiem` nhắc khi trung bình quá 4,6 s |
| Chuyển cảnh | cắt thẳng toàn bộ | mặc định cắt thẳng; `vut_*`, `zoom`, `chop` để sang phần mới |
| Máy quay | không cảnh nào đứng yên: tiến, lùi, lia, vòng nhẹ | mỗi cảnh một `cam.move`, có rung tay rất nhẹ |
| Phụ đề | không có | mặc định tắt, bật bằng `captions: true` |
| Chữ trong hình | biển hiệu, bảng LED đếm số, nhãn | `sign`, `led`, `text`, `bars` |

Chất hình: phòng và đồ vật là khối 3D có đèn, bóng đổ, lóe sáng nhẹ. Nhân vật là hình 2D phẳng viền dày (đầu tròn, thân hạt đậu, tay chân là nét que) dựng đứng trong không gian 3D và vẫn đổ bóng. Sự lệch 2D/3D đó chính là nét riêng, đừng làm nhân vật thành 3D.

## Tiếng

| Thông số | Đo được | Skill đang làm |
|---|---|---|
| Giọng | nữ, khoảng 181 Hz, ~18 ký tự/s | `ngoc_huyen` tốc độ 1.0-1.08, ~16-17 ký tự/s |
| Nghỉ giữa câu | 0,3-0,4 s | `gap` 0.24 + đuôi câu, ra khoảng 0,3 s |
| Độ lớn | -14,5 LUFS, dải động LRA 1,2 | -14 LUFS, nén nhẹ |
| Nền | rất khẽ, khoảng -41 dB so với giọng -15 dB | ồn nền theo bối cảnh -31 dB, nhạc -21 dB và tự hạ khi có giọng |
| Tiếng động | tiếng "vút" stereo ở khoảng nửa số lần cắt | tự thêm khi đổi bối cảnh, cộng tiếng đồ vật bật ra, đếm số, bước chân |

Mẫu gần như không nghe thấy nhạc. Muốn giống hệt mẫu thì đặt `"music": "none"`. Mặc định có nhạc vì video dài 5-10 phút mà không có nhạc thì rất trống.

## Kịch bản mẫu, tách từng nhịp

1. **Câu móc nghịch lý:** sân bay chữa bệnh khách chờ hành lý lâu bằng cách bắt khách đi bộ xa gấp sáu lần.
2. **Bối cảnh:** "Chuyện là..." khách phàn nàn dồn dập.
3. **Cách hiển nhiên:** thuê thêm người bốc xếp, còn tám phút, khách vẫn kêu.
4. **Người trong nghề đưa ý ngược đời**, có người cãi lại.
5. **Làm thử, có kết quả:** gần như hết lời phàn nàn.
6. **"Vậy sao...?"** một phút ngồi không dài hơn một phút bận bịu.
7. **Ví dụ đời thường:** đứng nhìn nồi nước chờ sôi.
8. **Quay lại chi tiết còn treo:** hành lý vẫn ra chậm y như cũ.
9. **Câu chốt cười ra nước mắt:** thứ duy nhất nhanh hơn là lúc khách quên mình đang chờ.

Sức hút nằm ở nhịp 1 (người xem phải hỏi "sao lại thế?") và nhịp 9 (thưởng cho người xem tới cuối). Thiếu một trong hai thì hình đẹp mấy cũng nhạt.
