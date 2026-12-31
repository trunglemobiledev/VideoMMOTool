# Đạo diễn hình: máy, chuyển cảnh, diễn, hiệu ứng, tiếng

Mốc `[…]` là số đo từ phim mẫu Bim Beauty (59 giây, 25 cảnh, cảnh giữa 2,4 giây).

## Máy quay

Phim mẫu để máy **đứng yên 36 % thời gian**. Rối đã diễn thì máy không cần chạy; máy chạy suốt là dấu hiệu phim ghép từ ảnh.

| Kiểu | Dùng khi | Thời lượng, độ phóng |
|---|---|---|
| `dung` | Nhân vật đang diễn, cần đọc nhãn | — |
| `day_cham` | Lo dần, suy nghĩ | cả cảnh, 1,02→1,12 |
| `lui_cham` | Buông, kết luận, thở | cả cảnh, 1,15→1,02 |
| `giat_vao` | Từ gây cười, sốc | 0,12–0,2 giây, tới 1,4–1,75 |
| `giat_ra` | Lộ điều nằm ngoài khung | 0,3 giây, 1,5–1,7→1,03 |
| `bac_thang` | Ba từ dồn dập | mỗi từ một nấc 0,12 giây |
| `lia` / `theo` | Hai người đối đáp trong một cảnh | 0,3–0,38 giây [0,35] |
| `lao_vao` | Sắp chuyển vào chi tiết | 0,3 giây, tới 2,3 |
| `nghieng` | Sai sai, say, xấu hổ | 5–8 độ |
| `chong_mat` | Choáng: người giữ nguyên, nền dãn | 0,8 giây |
| `lat` | Đảo ngược thật sự | 0,55 giây |

- Đặt cú giật vào **đúng đầu từ**, sớm hơn 0,05 giây. Dùng mốc `'từ:…-0.05'`.
- Một cảnh tối đa ba nhịp máy: đặt khung → bước chính → giữ.
- Đỉnh phóng 1,3–1,5 với hai người, tới 1,75 với một mặt hoặc một vật. Quá nữa thì mất đầu hoặc dính phụ đề; luôn soi bảng khung.
- `tay: .5` thêm rung nhẹ cầm tay cho cảnh lo lắng.

## Chuyển cảnh

Mặc định cắt thẳng [19/25]. Chuyển khi có **lý do kể chuyện**:

| Kiểu | Lý do | Mẫu đo được |
|---|---|---|
| `cat` + đổi `gio` | Nén thời gian | cùng bối cảnh, đổi ngày/đêm |
| `chop` | Bấm máy, giật mình, đổi ý | [trắng 0,2 giây] |
| `bong_bong` + `mau`, `diem` | Đi vào trong, vào giấc mơ, vào giải thích | [lao 0,27 → ngập màu 2 khung → bong bóng nở 0,2 giây] |
| `xoay` | "Ngược", hỏng, tỉnh ra | [0,7 giây, nhòe theo vòng] |
| `quat_len/xuong/trai/phai` | Cùng lúc ở nơi khác, đẩy nhịp | [0,25 giây, nhòe] |
| `mo_ra` / `thu_vao` + `khung` | Từ hình trong hình bước vào, hoặc lùi ra thành tấm ảnh | 0,46 / 0,6 giây |
| `lao_qua` | Xuyên qua cửa, màn hình | 0,42 giây |
| `co_ve` | Tô, quét, chà, sơn | 0,55 giây |
| `nhoe` | Nhớ lại, buồn ngủ | 0,45 giây |

Nối bằng vật còn hay hơn: nắp mở để lộ hàng, khăn trải ra, người **rơi khỏi đáy khung** (`ra:'roi'`) rồi **rơi vào** cảnh sau (`vao:'roi'`, tự có bụi và rung). Màu của `bong_bong` lấy từ chi tiết được lao vào.

## Diễn xuất

- Mỗi cảnh 2 giây cần ít nhất ba mốc diễn cho người nói, hai mốc cho người nghe. Người nghe phải phản ứng, chậm hơn 0,1–0,2 giây.
- Thứ tự: mắt (`nx`,`ny`) → đầu (`quay`,`nghieng`) → tay. Đặt mốc mắt trước mốc tay 0,1 giây.
- Tay trái và tay phải khác nhau. Hai tay giống nhau chỉ dùng cho sốc, mừng, ôm đầu.
- Tương phản làm nên hài: mặt `cuoi_to` rồi gục `nham`; người này `soc` thì người kia `khoai`.
- Gục, ngủ: `nhay: 180–210`, `nghieng: ±20`, kiểu `roi`.
- Vật cũng diễn: lắc trước khi mở, nhảy khi bị chỉ mặt, nở bằng `dan_hoi`.
- Vấn đề vô hình phải thành nhân vật có mắt (như `cuc_nhay`), rồi cho nó đổi trạng thái thay vì tả bằng chữ.

## Chữ

- Phụ đề ở 1/6 trên, một dòng, tối đa hai. Từ đang đọc vàng. `*nhấn*` hoặc `[tên riêng]` giữ màu vàng.
- Nhãn đùa nghiêng −3 độ, dưới phụ đề (y từ 430), 2–4 từ in hoa, **nói điều phụ đề không nói**. Mỗi cảnh một nhãn chính.
- Màu có nghĩa: đỏ sai/cấm, vàng nhấn, xanh lá mẹo/an toàn, xanh dương thành phần, trắng thông tin.
- Đáy từ y 1560 bị nút và lời chú của app che. Mép phải từ x 940 bị cột nút che.

## Hiệu ứng

Một hiệu ứng cho một ý. Gắn vào người bằng `theo:'ten'` để đi theo đầu.

`mo_hoi` lo · `dau_hoi` thắc mắc · `zzz` ngủ · `tim` êm ấm · `no` va chạm · `lua` cay, giận · `loe` sạch, mới · `tia` + `manh` lộ hàng · `vong`, `mui_ten` chỉ chỗ · `toi` dồn mắt · `toc_do` hối hả · `la` làng quê · `rung` 12–22 cho cú sập.

## Tiếng

Nhãn, người rơi, chuyển cảnh, hiệu ứng tự có tiếng. Thêm tiếng riêng của vật bằng `tieng_dong`. Tiếng chuyển cảnh bắt đầu trước hình. `im_nhac` tắt nhạc ngay trước câu gãy: im lặng là hiệu ứng mạnh nhất. Muốn thay tiếng nào thì đặt `tieng-dong/<ten>.wav` trong dự án.

## Chỉ số đối chiếu

| | Phim mẫu | Durex ly mì | Ghép từ ảnh (tránh) |
|---|---|---|---|
| Mức động | 4,35 | 4,41 | 2,66 |
| Máy đứng yên | 36 % | 13 % | 6 % |
| Bất động dài nhất | 0,50 giây | 0,70 giây | 1,70 giây |

Phim Durex còn cho máy chạy nhiều hơn mẫu. Phim sau nên thêm cảnh `dung`.
