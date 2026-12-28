# Viết file kịch bản JSON

## Khung file

```json
{
  "dang": "dai",
  "tieu_de": ["Đừng sống", "cho vừa mắt người khác"],
  "muc_tieu_giay": 300,
  "nhac": {"sac_thai": "suy_tu", "am_luong": 1.0},
  "canh": [ ... ]
}
```

| Khóa | Ý nghĩa |
|---|---|
| `dang` | `"ngan"` (dọc) hoặc `"dai"` (ngang) |
| `goc` | bản ngắn: `"dai.json"`, để cảnh mượn hình bằng `tu` |
| `giong` | bỏ trống là giọng mặc định; hoặc `{"ten", "length_scale", "nghi"}` |
| `nhac` | `sac_thai`: `suy_tu`, `buon`, `hy_vong`, `cang`; hoặc `{"file": "nhac.mp3"}`; hoặc `false` |
| `tieng_dong` | hệ số âm lượng tiếng động, mặc định 1, tắt là 0 |
| `kenh` | tên trang cho riêng video này (mặc định lấy từ `assets/brand.json`) |

## Một cảnh

```json
{"id": "c7", "noi": "còn món nợ thì theo bạn suốt mấy năm trời.",
 "boi_canh": "duong_doi", "chuyen": "cat", "may": "vao",
 "vat": [
   {"t": "qua_ta", "x": 24, "y": 93, "h": 28, "chu": "NỢ", "di": [8, 0]},
   {"t": "nguoi", "x": 54, "y": 92, "h": 60, "dang": "day", "mat": "met", "di": [8, 0]}
 ],
 "tieng": [["dap_manh", 0.3, 0.5]]}
```

| Khóa | Ý nghĩa |
|---|---|
| `noi` | lời đọc của cảnh; có thể là nửa câu. Bỏ trống thì cần `dai` (giây) |
| `mau` | dùng mẫu dựng sẵn; `doi`: `{"1": {"mat": "khoc"}}` sửa vật số 1, `bo`: `[3]` bỏ vật, `them`: `[...]` thêm vật |
| `tu` | mượn hình cảnh khác trong file `goc` |
| `anh` | dùng ảnh riêng làm nền (`"img/c7.png"`), vẫn phóng và chuyển cảnh như thường |
| `boi_canh` | tên bối cảnh, mặc định `toi`; `den` là vị trí x của chùm đèn, `gio` là `ngay`/`chieu`/`dem` cho cửa sổ |
| `may` | `vao` (mặc định), `ra`, `trai`, `phai`, `len`, `xuong`, `yen`; `tam`: `[x, y]` tâm phóng; `toc_do` |
| `rung` | `true` rung máy suốt cảnh |
| `chuyen` | hiệu ứng vào cảnh, xem dưới |
| `chuong` | `["Điều thứ nhất", "Tên ý"]`, thẻ chương bản dài |
| `hien_tieu_de` | `true` ở đúng một cảnh bản dài |
| `nghi` | giây nghỉ thêm sau cảnh |
| `tieng` | tiếng động thêm: `"tên"` hoặc `["tên", lúc nào, to nhỏ]` |

### Một vật

`x`, `y` tính theo phần trăm khung tranh, `(x, y)` là **điểm giữa đáy** (chân người, đáy đồ vật). `h` là chiều cao theo phần trăm.

- Người đứng: `y` 88-93, `h` 55-70. Người phía sau: `y` 80-84, `h` 44-48, `"mo": true`.
- Mặt bàn (`ban`, `y` 93, `h` 31) nằm ở `y` 62.5: đặt đồ lên bàn thì cho `y` 62.5. Người ngồi bàn: `ghe` cùng `x`, `dang: "ngoi_ban"`, `h` 72, `y` 91, viết **trước** `ban` để bàn che chân.
- Cận mặt: `h` 150, `y` 140.
- Viết trước nằm dưới, viết sau nằm trên. Mặt quay sang phải; `"lat": true` để quay trái.
- Bản dài có dải đen dưới `y` 94 và cắt khoảng 5% ở đỉnh: đừng đặt thứ quan trọng ở đó.

| Khóa | Ý nghĩa |
|---|---|
| `at` | lúc xuất hiện: số giây, hoặc **cụm chữ trong `noi`** (nên dùng, tự khớp khi đổi giọng) |
| `het` | lúc biến mất, cùng cú pháp |
| `vao` | `nay` (nảy ra), `roi` (rơi xuống), `moc` (mọc lên), `trai`, `phai` (trượt vào), `dap` (đập mạnh), `mo` (hiện dần) |
| `di` | `[dx, dy]` đi chuyển suốt cảnh; `bac`: số bậc khi leo cầu thang; `di_nhanh` |
| `lo`, `rung` | bay lơ lửng; rung (số, cỡ 3-6) |
| `mo`, `a`, `xoay_do` | tối đi (`true` hoặc 0-1), độ trong, góc nghiêng |

Riêng `nguoi`: `dang`, `mat`, `toc`, `ao` (màu), `trang_phuc` (`hoodie`, `ao`, `vest`, `vay`, `tap_de`), `cam` (đồ cầm tay) + `cam_h`, `mo_hoi`, `kinh`, `nhin` (-1, 0, 1), `tay_n`/`tay_f` (tọa độ tay gần/xa nếu cần tự đặt).

Nhân vật chính luôn mặc định: hoodie xanh, tóc vài sợi. Khi "bạn" về già thì `"toc": "gia"`, giữ áo xanh.

## Chuyển cảnh

Khoảng 70% là `cat`. Hiệu ứng chỉ có nghĩa khi hiếm:

| Tên | Dùng khi |
|---|---|
| `cat` | mặc định, trong cùng mạch ý |
| `xu` | đồng tiền vàng lăn qua, mở ý mới (dấu hiệu riêng của kênh) |
| `chop` | lóe sáng, sự thật bất ngờ |
| `rung` | đập rung, câu nặng nhất |
| `vut` | trượt ngang, nhảy sang nơi khác |
| `zoom` | lao vào, "nhưng sự thật là" |
| `lat` | quét chéo, so sánh hai kiểu người |
| `tron` | mở vòng tròn, bước ngoặt tích cực |
| `mo` | hòa hình, chuyển sang bình yên hoặc hồi tưởng |
| `den` | qua đen, vào phần kết |

Tiếng cho chuyển cảnh và cho `vao` tự có. Chỉ thêm `tieng` ở 1/4 số cảnh.

Tiếng có sẵn: `luot vut vut_manh pop xu xu_roi dap dap_manh dang chuong tich_tac tim_dap gay giay buoc cua mua sam vo_tay sang`. `dang` là tiếng dâng, tự kết thúc đúng lúc ghi.

## Kho tên

**Dáng**: dung di chay ngoi ngoi_ban met_ban ngoi_nga chong_gay nghi chi gio_tay khoanh_tay om_dau buon ngoi_dat day mang dua bat_tay chong_nanh vo_tay keo xem_dt doc leo quy om thien nhay vay bo_vai nam

**Mặt**: vui cuoi buon khoc gian lo soc met nham quyet mia nghi noi thuong

**Tóc**: vai_soi (mặc định) troc ngan gia ba_gia bui duoi_ngua dai xoan mu len tot_nghiep

**Bối cảnh**: toi den_kit pho_toi pho_dem mua phong bep van_phong lop_hoc thu_vien cho cong_vien duong_doi nga_ba binh_minh ngay bien dem_sao benh_vien san_khau

**Đồ vật**
- Tiền: xu chong_xu bac_xu lo_xu (`muc`, `day`, `roi`) tien coc_tien ruong can (`trai`, `phai`, `lech`)
- Thời gian: dong_ho (`nhanh`) dong_ho_cat lich (`so`, `chu`) pin (`muc`)
- Gánh nặng: qua_ta (`chu`) xich (`so`, `dut`) da (`chu`) vong_quay long_chim (`mo_cua`) hop (`chu`) mat_na (`buon`) mang_nhin khoa (`mo_khoa`)
- Tiến lên: bac_thang thang nui mui_ten (`xuong`) bieu_do (`xuong`) cup buc (`chu`) bia_ngam chia_khoa khien banh_rang mam_cay (`lon`, `sang`) cay (`tro_la`, `mau`)
- Đời sống: ban (`rong`) ghe ghe_vp sofa giuong chan bat (`day`) giay_to den_ban den_tran den_duong nen cua (`dong`) cua_so guong (`soi`: tả người trong gương, `vo`) nha cua_hang (`chu`) xe_day xe_hoi vali thung_do chau_cay qua dien_thoai (`chu`) laptop man_hinh sach sach_mo (`sang`) chong_sach
- Thiên nhiên: hoa (`mau`) chim meo cho may (`mua`, `set`) lua thuyen vuc cau (`xay`) day_leo
- Ký hiệu: bong_den trai_tim (`vo`) bong_thoai (`chu`, xuống dòng bằng `|`, `duoi`: trai/phai) nghi_ngo (`chu` hoặc `icon`) hoi than tick sai loa bien_bao (`trai`, `phai`) la_ban ban_do domino (`do`)
- Chữ: chu (`chu`, `mau`) so_chay (`tu`, `den`, `lau`, `truoc`, `sau`)

**Hiệu ứng** `{"t": "fx", "kieu": ...}`: tia sang lap_lanh mua tuyet la xu_roi phao toc_do bui toi_dan dong_xu (`tu`, `den`)

**Mẫu cảnh**: xem `kho-hinh/mau_01.jpg`, `mau_02.jpg`. Bản dài dùng mỗi mẫu tối đa 3 lần và phải `doi` khác đi; ít nhất nửa số cảnh nên tự ghép.

## Từ ý trừu tượng sang hình

| Ý | Hình |
|---|---|
| dư luận, miệng đời | `mang_nhin`, hai cái `loa` hướng vào, nhiều `bong_thoai` |
| mắc kẹt, lặp lại | `vong_quay`, `long_chim` |
| nợ, trách nhiệm, quá khứ | `qua_ta` có chữ + `xich` |
| giả vờ | `mat_na`, `guong` soi mặt khác |
| thời gian trôi | `dong_ho_cat`, `lich`, cùng một người đổi sang tóc `gia` |
| kiên trì | `mam_cay` lớn dần, rồi `cay` ở cảnh sau |
| lựa chọn | bối cảnh `nga_ba`, `can` |
| tự do | `cua` sáng, `chim` bay, `binh_minh` |
| hậu quả dây chuyền | `domino` |

## Dùng ảnh AI thay hình vẽ

Người dùng muốn giống hệt tranh trong video mẫu và có công cụ tạo ảnh: chạy `prompts`, đưa họ file `PROMPTS-*.md`, nhận ảnh vào `img/`, thêm `"anh"` cho cảnh. Trộn cả hai được, nhưng nên cùng loại trong một ý. Dịch vụ tạo ảnh tính phí chỉ chạy khi người dùng đồng ý.

## Thêm hình mới vào kho

Đồ vật: thêm một mục vào `DO_VAT` trong `assets/engine/do_vat.js` (gốc tọa độ giữa đáy, `h` là chiều cao gốc). Dáng: `DANG` trong `nguoi.js` (tọa độ tay, chân; khuỷu và gối tự tính). Bối cảnh: `BOI_CANH` trong `boi_canh.js`, khung 1600x900. Sau đó chạy `kho`, nhìn lại, và ghi tên vào danh sách trên.
