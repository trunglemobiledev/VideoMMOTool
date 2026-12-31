# Bim Beauty • Vì sao chiếc lồng bàn xuất hiện hai lần?

[Video TikTok của @bimbeauty.vn](https://www.tiktok.com/@bimbeauty.vn/video/7724965108044139783) · Đăng 30/12/2026, 12 giờ 30 theo giờ Việt Nam · P/S Ultra White

**Điểm đáng học nhất là cách câu chuyện tự tạo chỗ cho sản phẩm.** Trong phim, thế hệ trước muốn răng đen, thế hệ sau muốn răng trắng. Hai người đều làm cùng một động tác “phủ”. Vừa cho khán giả nhìn thấy hai màu cạnh nhau, người dựng đã đặt lồng bàn vào giữa rồi nhấc lên, để lộ tuýp kem. Cuối phim, chính cái lồng ấy lại úp xuống che nụ cười chói mắt. Nhờ đổi công dụng đạo cụ, phim có một câu chốt riêng sau khi đã mời mua hàng.

## Số đo lại bằng `phan_tich_canh.py`, đối chiếu mắt

**Đây là phim rối 2D nhiều lớp, không phải ảnh tĩnh có zoom.** Cùng nhân vật đổi tay, miệng khớp giọng kể, đạo cụ chuyển động thật, cùng bối cảnh đổi đèn. 25 cảnh, cảnh giữa 2,43 giây, máy đứng yên 36 %, mức động 4,35, đoạn bất động dài nhất 0,50 giây. Vào cảnh: 19 cắt, 3 chớp, 2 quật.

| Giây | Chuyển cảnh | Trong bộ dựng |
|---|---|---|
| 12,9–13,6 | "Ngược": xoay kèm phóng, nhòe vòng, tung bụi | `xoay` hoặc máy `lat` |
| khoảng 18 | Chớp trắng 0,2 giây khi chụp, ảnh lớn dần, người nhỏ lại | `chop`, `thu_vao` |
| 21,4 vàng · 34,2 xanh | Lao vào chi tiết 0,27 giây, ngập màu 2 khung, bong bóng kính nở 0,2 giây | `bong_bong` có `mau`, `diem` |
| 25,3 | Cùng bối cảnh, chiều sang ngày | `gio` |
| 27,9 · 32 | Khăn trượt qua bàn, lồng bàn nhấc lên lộ hàng | `vat` có `lam` |
| 28,9–31 · 46,4 | Lia giữa hai người 0,35 giây trong một cảnh | `theo` |
| 41,3 | Bong bóng không ngập màu | `bong_bong` bỏ `mau` |
| 42 | Hộp quay 90 độ lộ mặt bên | `hop` có `quay` |
| 44,6 | Quật dọc 0,25 giây | `quat_len` |
| 52,3 → 52,7 | Rơi khỏi đáy khung, rơi vào cảnh sau từ trên, tung bụi | `ra:'roi'`, `vao:'roi'` |

## Sáu đoạn nên xem chậm

| Giây | Chuyện gì xảy ra | Kỹ thuật có thể dùng lại |
|---|---|---|
| 0–12,23 | Nụ cười phát sáng, hàng xóm che mắt. Chàng trai bị nhuộm răng, phun lửa, môi phồng. Trời sáng tối liên tục khi cầm bát cháo. | Mở bằng hậu quả vô lý. Tăng dần mức phóng đại. Dùng đổi ánh sáng để nén thời gian. |
| 12,23–21,57 | Cảnh thành phố lộn ngược rồi xoay về đúng chiều. Nhân vật chụp ảnh, tô răng trên ảnh, nhờ bạn chà. | Dựng cảnh theo nghĩa đen của một từ trong lời dẫn. Thay biến cố lớn bằng một thói quen nhỏ mà người xem nhận ra. |
| 21,57–32,00 | Phần bên trong chiếc răng được vẽ như đang ngủ. Nhân vật thời xưa trở lại. Hai mô hình được phủ đen và trắng. | Sau khi cách xử lý cũ thất bại, đặt một câu hỏi. Đưa người cũ trở lại để gợi lời giải bằng hành động. |
| 32,00–44,67 | Lồng bàn che tuýp kem. Đáy tuýp bắt đầu lộ khoảng 32,30, tên rõ ở 32,90. Máy tiến vào tường lục giác rồi chuyển qua mô hình răng và màn hình điện thoại. | Để người và vật hai bên nhường tâm khung hình cho sản phẩm. Chuyển màu nền khi bước vào phần giải thích. Tách minh họa với thông tin trên nhãn. |
| 44,67–52,70 | Bát cháo quay lại cạnh bàn chải. Hai giỏ treo so sánh tuýp kem với hai ly trà sữa. Lời mời mua bắt đầu ở 51,12, nút cam bật lên khoảng 51,23. | Nhắc lại đoạn đầu bằng hình trước khi nói giá. Nút mua chỉ xuất hiện ở đoạn cần hành động. |
| 52,70–58,90 | Trở lại sân làng đêm. Nhân vật bị chụp lồng bàn lên đầu, lồng bật lên, hai tay che miệng phát sáng. | Dành hơn sáu giây sau lời mời mua cho một kết thúc hài. Cắt khớp tư thế cuối với đầu để xem vòng lặp. |

## Tách lớp khi sản xuất

**Tạo hình.** Nhân vật có mắt lớn, má ửng, tóc chia lọn, khối mềm và nền có chiều sâu. Chàng trai mặc áo ba lỗ sáng màu, quần xanh hoa, nhận ra được dù đổi từ làng quê sang thành phố. Người phụ nữ trùm khăn tối màu là dấu hiệu nhận biết thời xưa. Khi làm tập mới, thiết kế nhân vật riêng và giữ hai hoặc ba dấu hiệu nhận dạng qua mọi cảnh.

**Chuyển động.** Có cả tay diễn, mặt biến dạng hài, đạo cụ bay, đổi ánh sáng, thay góc và các lớp nhãn. Ở giây 12,23, xoay cả khung hình hợp lý vì đang kể về sự đảo ngược. Ở giây 32,30, để khung gần như đứng yên cho mắt đọc nhãn. Đừng dùng cùng một chuyển động máy cho mọi câu.

**Màu và chữ.** Sân làng đêm xanh tím, thành phố lúc chiều hồng cam, đoạn lục giác xanh lạnh. Dòng thoại nằm gần 1/6 chiều cao tính từ trên, chữ tròn đậm viền tối, từ đang đọc chuyển vàng. Bên dưới có nhãn ngắn tô nền, thường hơi nghiêng. Nhãn và dòng thoại làm hai việc khác nhau. Một lớp bám giọng, lớp kia chốt trò đùa hoặc gọi tên khái niệm. Nên ghép riêng hai lớp khi dựng.

**Âm thanh.** Giọng nam kể tự nhiên, câu ngắn, ngắt rõ trước màn bật mí. Có tiếng chuyển cảnh, tiếng cọ xát và âm báo sáng. Có thể nghe riêng đoạn 19–21 giây để bắt nhịp chà, 30–34 giây để bắt nhịp đổi màu và xuất hiện sản phẩm, 55–59 giây để thấy khoảng nghỉ trước câu đùa. Bản phụ đề TikTok có 24 đoạn và khoảng 208 đơn vị cách nhau bằng dấu cách, xấp xỉ 3,5 đơn vị/giây tính cả khoảng nghỉ. Phụ đề tự động nhận sai một số chữ, chẳng hạn tên Blue HAP. Dùng hình và tiếng để kiểm tra cách viết.

**Điều có thể xác nhận.** Bản tải có nhãn “AI-generated” cùng watermark @bimbeauty.vn. Không xác định được phần mềm, mô hình tạo ảnh hoặc nguồn giọng chỉ từ video. Các giai thoại, so sánh giá, mô tả cơ chế và mức làm trắng là nội dung trong quảng cáo. Chưa kiểm chứng độc lập các chi tiết đó. Khi chuyển sang sản phẩm khác, chỉ giữ cấu trúc kể và thay phần công dụng bằng thông tin đã đối chiếu.

## Dữ liệu tham chiếu

Bản MP4 lấy qua TikWM, đối chiếu ID 7724965108044139783 với TikTok. Hình H.264 dọc 576 × 1024, 30 fps, 1.767 khung, 58,90 giây. Âm thanh AAC dài 58,88 giây. Dữ liệu bài đăng lúc kiểm tra 30/12/2026 ghi 7.991 lượt xem, 524 thích, 4 bình luận, 10 chia sẻ, 34 lưu. Một mẫu không cho biết tỷ lệ giữ chân, doanh số hay cách làm của toàn kênh.

Bảng phân đoạn chia theo 25 thay đổi về hành động hoặc mục đích kể chuyện, tính từ khung số 0. Một số chuyển cảnh diễn ra trong nhiều khung. Các mốc là điểm thuận tiện để xem lại, không phải số lần cắt tuyệt đối.
