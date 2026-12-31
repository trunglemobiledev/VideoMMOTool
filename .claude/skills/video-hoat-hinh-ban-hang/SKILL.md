---
name: video-hoat-hinh-ban-hang
description: Viết và dựng trọn video dọc quảng cáo sản phẩm bằng hoạt hình hài tiếng Việt kiểu Bim Beauty, từ ý tưởng tới MP4 - nhân vật rối 2D có khớp biết diễn và nhép miệng, bối cảnh nhiều lớp đổi ngày đêm, máy quay phóng/giật/lia, chuyển cảnh bong bóng kính/xoay/quật, phụ đề nhảy theo lời, nhãn đùa, tiếng động và nhạc tự sinh. Có kho câu mở theo trend, miếng bẻ lái và ba cách ra sản phẩm (kể cả cho sản phẩm ra trước), ghép thành nhiều bản từ một phim. Dùng khi cần làm clip bán hàng/quảng cáo TikTok, Reels, Shorts kiểu kể chuyện hài có sản phẩm, viết hoặc đổi câu mở/hook gây tò mò hay tranh cãi, làm nhiều bản hook để thử, viết kịch bản chốt đơn, phân tích cảnh quay của một video mẫu, hoặc sửa hiệu ứng, zoom, chuyển cảnh, animation cho loại phim này.
---

# Phim hoạt hình hài có sản phẩm

Mỗi phim là một câu chuyện cười tự tạo ra chỗ trống vừa khít sản phẩm. Hình là **rối 2D có khớp**, không phải ảnh tĩnh phóng to thu nhỏ: tay đổi tư thế, miệng khớp tiếng, đạo cụ chuyển động thật.

| Đọc khi | Tệp |
|---|---|
| Viết ý tưởng, câu mở, lời thoại | [viet-noi-dung.md](references/viet-noi-dung.md) |
| Đổi câu mở theo trend, bẻ lái, cho sản phẩm ra trước, làm nhiều bản | [cau-mo-va-mieng.md](references/cau-mo-va-mieng.md) |
| Chọn máy quay, chuyển cảnh, diễn xuất, hiệu ứng, tiếng | [dao-dien-hinh.md](references/dao-dien-hinh.md) |
| Viết `phim.js` | [dong-co.md](references/dong-co.md) và ví dụ [durex-mi-ly](assets/vi-du/durex-mi-ly/phim.js) |
| Bám phong cách phim mẫu | [phan-tich-mau.md](references/phan-tich-mau.md) |
| Viết lời mời mua, đọc số liệu | [chot-va-do.md](references/chot-va-do.md) |
| Dùng ảnh/video AI hoặc quay thật thay cho rối | [dung-a-b.md](references/dung-a-b.md), [kich-ban-mau.md](references/kich-ban-mau.md) |

## Quy trình

1. **Có video mẫu thì xem trước.** Chạy `phan_tich_canh.py`, mở `bang-canh.jpg`, rồi xem lại 10–15 khung/giây ở các chỗ chuyển. Máy chỉ đo được cắt và phóng; tự ghi thêm ai làm gì, vật gì xuất hiện hai lần.
2. **Tra sản phẩm.** Tên đúng, dạng hộp, thành phần, điều được phép nói, ai không nên dùng, ảnh mặt hộp thật. Ghi nguồn. Thiếu thì bỏ khỏi lời, không đoán.
3. **Viết.** Ba ý tưởng, chấm điểm, chọn một. Viết câu mở, câu trả miếng và đạo cụ lặp lại trước, phần giữa sau. Người dùng muốn nhiều câu mở hoặc sản phẩm ra trước thì tra trend mới và ghép bản bằng `kho`, `ban`.
4. **Viết `phim.js`** trong `D:\AI\VideoMMO\workspace\<ten-phim>\` cùng ảnh sản phẩm.
5. **Thu tiếng, soi, sửa.** Xem bảng khung trước khi xuất; phần lớn lỗi lộ ra ở đây.
6. **Xuất và soát** theo mục cuối.

```bash
PY="D:/AI/VideoMMO/.venv/Scripts/python.exe -X utf8"; S=<thư mục skill>/scripts; P=D:/AI/VideoMMO/workspace/<ten-phim>
$PY $S/phan_tich_canh.py mau.mp4 --ra phan-tich     # soi video mẫu, hoặc so phim vừa dựng với mẫu
$PY $S/thu_giong.py $P [id_canh ...]                # lời đọc Piper kèm mốc thật từng từ
$PY $S/kiem_tra.py $P                               # soát nhịp, máy, chữ, lời hứa
$PY $S/dung_phim.py xem $P [--canh id] [--moi 4] [--giay 2.3,2.4,2.5]   # bảng khung hình
$PY $S/dung_phim.py dung $P --nhap                  # bản nháp 540×960, khoảng 20 giây
$PY $S/dung_phim.py dung $P --ban ten|a,b|het       # xuất các bản đổi câu mở; xem và kiem_tra cũng nhận tên bản
$PY $S/dung_phim.py dung $P                         # 1080×1920, khoảng 1–2 phút, kèm .srt
```

Có giọng thu thật thì đặt `tieng/<id>.wav`; thiếu `.json` cùng tên thì mốc từ là ước lượng, phải nghe lại.

## Khung một phim 35–45 giây

Đây là bản sản phẩm giữa phim. Ba thứ tự khác, có sản phẩm ngay khung đầu, ở [cau-mo-va-mieng.md](references/cau-mo-va-mieng.md).

| Giây | Việc | Dấu hiệu làm đúng |
|---|---|---|
| 0–3,5 | Kết quả vô lý, đạo cụ có ngay khung đầu | Tắt tiếng vẫn thấy có chuyện lạ |
| 3,5–10 | Hai phe cãi nhau, hậu quả tăng dần | Mỗi câu nặng đô hơn câu trước |
| 10–17 | Thử cách ngớ ngẩn, thất bại trông thấy | Tiếng cười lớn nhất trước sản phẩm |
| 17–21 | Gọi tên nguyên nhân thật, biến nó thành nhân vật | Người xem nghĩ "à, ra vậy" |
| 21–24 | Động từ giải quyết, sản phẩm chui ra từ đạo cụ đầu phim | Bỏ sản phẩm đi thì truyện gãy |
| 24–33 | Cơ chế một câu, giới hạn một câu | Không hứa quá điều đã tra |
| 33–37 | Một hành động mua | Tên đúng, một nơi, một nút |
| 37–hết | Đạo cụ quay lại với công dụng ngược, nối về khung đầu | Xem vòng hai không thấy vết nối |

## Luật cứng

- Cảnh kề nhau khác kiểu máy. Chuyển cảnh cầu kỳ dưới 40 %, mỗi cái phải có lý do trong câu chuyện.
- Lúc đọc tên sản phẩm, hộp rõ nét và máy đã dừng. Mặt hộp là ảnh thật; cảnh cơ chế có nhãn "Hình minh họa".
- Không hứa chữa khỏi, số phút, số lần, "tốt nhất", đánh giá hay giá tự bịa. Có điều kiện sử dụng quan trọng thì nói thành lời.
- Hàng nhạy cảm (bao cao su, thuốc, đồ lót, giảm cân): nhân vật là người lớn, kể bằng ẩn dụ đồ vật, không cảnh thân mật, không chê bai người có vấn đề. Tra quy định quảng cáo của nền tảng và báo lại cho người dùng trước khi đăng.
- Nhân vật tự thiết kế, không chép nhân vật của kênh mẫu.
- Không đăng nếu chưa được yêu cầu.

## Soát trước khi giao

1. `kiem_tra.py` sạch, hoặc giải thích được từng cảnh báo.
2. `phan_tich_canh.py` trên MP4: mức động khoảng 4–5, đoạn bất động dài nhất dưới 0,8 giây.
3. Xem khung liền nhau ở mọi chỗ chuyển cảnh và lúc hộp xuất hiện. Phóng một khung cỡ thật để soi chữ và tay.
4. Khung cuối khớp khung đầu (hoặc có `noi_vong`), không sót phụ đề hay hiệu ứng.
5. Độ to khoảng −14 LUFS, đỉnh dưới −1 dB. Nói rõ nếu chưa ai nghe lại giọng đọc tên riêng.
6. Báo người dùng: nguồn của từng thông tin, phần chưa kiểm chứng, điều kiện khi đăng.
