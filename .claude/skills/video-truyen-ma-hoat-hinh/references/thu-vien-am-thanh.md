# Thư viện âm thanh (`assets/sounds/`): 109 tiếng

- 34 file nhạc nền, âm nền và hiệu ứng tải từ OpenGameArt ngày 2026-12-22, đều ghi giấy phép CC0 1.0: dùng
  thương mại được, không bắt buộc ghi nguồn.
- 75 tiếng động tự tạo bằng `scripts/tao_am_thanh.py` (tổng hợp bằng toán, không lấy mẫu của ai).

Tên, mô tả, thời lượng, tác giả và trang gốc
của từng file nằm trong `assets/sounds/am-thanh.json`. Mở `assets/sounds/nghe-thu.html` để nghe thử.

## Dùng trong `cues.json`

```json
{
  "bed": "nen_hang_dong",
  "bed_db": -21,
  "cues": [
    {"type": "nhac_hanh_lang_hep", "at": 89.5, "to": 105.5, "gain_db": -16},
    {"type": "tim_dap_cham", "at": 114.3, "dur": 7.0, "gain_db": -11},
    {"type": "don_sau_tram", "peak_at": 121.4, "gain_db": -6}
  ]
}
```

- `bed` (tuỳ chọn): thay nền drone tự sinh bằng một file có `"loai": "nhac"`, tự nối vòng hết video.
- `at` + `to` hoặc `dur`: đoạn phát. Nhạc tự nối vòng, tự mờ vào 2 s và ra 3 s (`fade_in`, `fade_out`).
- `peak_at`: đặt **đỉnh** của tiếng vào đúng giây này. Dùng cho các cú dội, vì chúng có 0,5-1 s lấy đà.
- `gain_db`: nhạc tính theo độ to trung bình so với giọng (nên -15 đến -18); hiệu ứng tính theo đỉnh
  (cú dội -6 đến -10, tiếng nền cảnh -12 đến -20). Khi có nhạc, nền tự hạ 8 dB.
- Tên sai thì script dừng và báo lỗi. Các tiếng tự sinh cũ (`riser`, `gong`, `hit`…) vẫn dùng được.

## Chọn tiếng theo tình huống

| Tình huống | Gợi ý |
|---|---|
| Mở đầu, chào kênh | `nhac_kinh_di_ngan` |
| Đi tìm, rình rập, căng dần | `nhac_hanh_lang_hep` + `tim_dap_cham` |
| Ngay sau câu gây sốc | `don_sau_tram` / `don_tram` / `don_cang` với `peak_at` ở khoảng lặng sau câu |
| Cao trào, xác ngồi dậy | `nhac_bong_toi` + `don_cao`; `giat_minh` tối đa 1-2 lần mỗi video |
| Hỏi chuyện nhân chứng | `nhac_dieu_tra` |
| Lật mặt | `nhac_hang_sau` hoặc `nhac_noi_am_anh`, dội `no_xa` |
| Tang tóc, hối hận | `nhac_piano_ma` |
| Bóng ma xuất hiện | `gio_dem` + `hoi_tho_ma` / `tho_kinh_di` |
| Cảnh đêm quê, mưa | `de_keu_dem`, `mua_dem`, `sam_mua` |
| Hành động trong tranh | `meo_keu`, `cua_cot_ket`, `cua_sap`, `vo_kinh` |

Mỗi video chỉ nên có 4-6 đoạn nhạc ngắn (15-45 s) và để phần còn lại yên; nhạc kín cả video làm cú
dội mất tác dụng. Giữ giọng cao hơn tổng nền ít nhất khoảng 9 dB.

## Tiếng tự tạo

| `type` | Nghe như |
|---|---|
| `chuong_xe` | Chuông xe đạp: reng một cái |
| `chuong_xe_xa` | Ba tiếng chuông xe đạp vọng xa trong đêm |
| `chuong_xe_ma` | Chuông xe đạp trầm, kéo méo, lạnh gáy |
| `xich_xe` | Xe đạp chạy: xích rè, líp kêu lách tách |
| `banh_quay` | Bánh xe quay không, líp tách tách chậm dần |
| `thang_xe` | Thắng xe đạp rít |
| `bop_xe_do` | Xe đổ xuống đất: khung sắt, nan hoa, chuông |
| `xe_may_qua` | Xe máy chạy ngang rồi xa dần |
| `ba_gac_may` | Ba gác máy nổ bình bịch, chạy vội |
| `coi_xe` | Còi xe bóp gấp hai tiếng |
| `va_cham` | Cú va xe trong mưa: rầm, kính, sắt lết |
| `go_cua` | Gõ cửa gỗ ba tiếng |
| `dap_cua` | Đập cửa dồn dập |
| `cai_then` | Then cửa gỗ trượt rồi chạm cạch |
| `chia_khoa` | Chùm chìa khóa lách cách |
| `bua_sat` | Búa gõ sắt ba nhát |
| `roi_do_sat` | Cờ lê rớt xuống nền xi măng |
| `chen_vo` | Chén kiểu rớt bể |
| `muong_chen` | Muỗng chạm chén, so đũa |
| `rot_nuoc` | Rót nước vô ly |
| `giot_nuoc` | Nước nhỏ giọt, vang |
| `dong_ho` | Đồng hồ treo tường tích tắc |
| `dong_ho_go` | Đồng hồ quả lắc đổ năm tiếng |
| `cong_tac` | Bật công tắc đèn |
| `den_chop` | Bóng đèn chập chờn, rè điện |
| `lat_giay` | Lật trang vở |
| `viet_but` | Ngòi bút sột soạt trên giấy |
| `cao_son` | Cạo sơn trên khung sắt: rẹt, rẹt |
| `mo_quet` | Quẹt diêm bén lửa |
| `ton_do` | Tấm tôn đổ loảng xoảng |
| `buoc_dat` | Bước chân dép trên đường đất, sỏi |
| `buoc_go` | Bước chân trên sàn gỗ, chậm |
| `chay_dat` | Chạy gấp trên đất |
| `buoc_nuoc` | Bước chân lội vũng nước mưa |
| `cho_tru` | Chó tru dài trong đêm |
| `cho_sua` | Chó sủa ba tiếng xa |
| `cu_keu` | Chim cú rúc: cú… cú |
| `ga_gay` | Gà gáy sáng |
| `ech_nhai` | Ếch nhái kêu sau mưa |
| `muoi_vo_ve` | Muỗi vo ve sát tai |
| `la_xao_xac` | Tán lá me xào xạc theo gió |
| `gio_rit` | Gió rít qua khe cửa |
| `mua_mai_ton` | Mưa đổ lộp độp trên mái tôn |
| `lua_chay` | Lửa cháy lép bép |
| `khong_khi_pho` | Phố thị xã ban ngày: xe xa, chim sẻ |
| `cho_dong` | Chợ đông rì rầm, rao hàng xa (không thành lời) |
| `vut_qua` | Vút: chuyển cảnh nhanh |
| `hut_nguoc` | Hút ngược dồn vô rồi tắt phụp, đặt trước cú sốc |
| `tram_sut` | Trầm sụt: hẫng chân, tim rớt |
| `dan_rit` | Dây đàn rít chói, lệch tông |
| `dan_day_cang` | Dây trầm rung giữ căng, chờ chuyện xảy ra |
| `dan_tranh_buon` | Đàn dây gảy thưa, điệu buồn miền Tây |
| `tieng_u_tai` | Ù tai sau cú sốc |
| `mo_tung` | Mõ gỗ gõ đều |
| `trong_cung` | Trống cúng dồn |
| `ong_ro` | Bầy ong kêu ù ù |
| `nuoc_ro` | Nước vỗ mạn xuồng, chèo khua |
| `roi_nuoc` | Rơi tùm xuống nước |
| `vo_tay` | Cả rạp vỗ tay |
| `vo_tay_mot` | Một người vỗ tay chậm trong rạp trống |
| `be_khoc` | Em bé khóc oe oe |
| `be_cuoi` | Con nít cười khúc khích, vọng xa |
| `coi_pha` | Còi phà hụ dài |
| `may_pha` | Máy phà nổ trầm đều |
| `trong_ngo` | Trống dồn đua ghe ngo |
| `tu_huyt` | Tu huýt thổi nhịp |
| `mai_cheo` | Hàng mái chèo cùng bổ xuống nước |
| `chuong_kem` | Chuông xe kem leng keng, điệu tự đặt |
| `chuong_kem_ma` | Chuông xe kem chậm, chùng, lạc giọng |
| `xao_bai` | Xào bài, chia bài |
| `dap_bai` | Đập lá bài xuống chiếu |
| `ca_nha_xi_xao` | Đám đông xì xào nhỏ |
| `ghe_go` | Ghế gỗ xếp bật cái cộp |
| `rang_lan` | Vật nhỏ lăn trên mái tôn rồi rớt |
| `gio_vai` | Áo quần phơi phần phật trong gió |

Trong `kich_ban.py`, tiếng gắn thẳng vào khung hình: `"chuong_xe"` (đầu khung), `"chuong_xe@.8"` (sau 0,8 s),
`"don_tram@$"` (đỉnh rơi đúng cuối khung), `"don_cang@^.3"` (đỉnh ở 0,3 s), thêm `:-9` để đặt độ to.
Mức hợp lý của video dựng theo A-roll/B-roll: 12-20 tiếng động mỗi phút, phần lớn rất khẽ (-13 đến -20 dB) và
đúng thứ đang thấy trên hình. Cú dội lớn vẫn chỉ vài lần, và nên có 1-2 giây im trước đó.
Tiếng ngắn mà quan trọng (chuông, gõ cửa) thêm `"neo": "rms"` trong cue để không bị chìm.

## Bản quyền

CC0 không ngăn được Content ID nhận nhầm. Nếu YouTube báo khiếu nại, dùng `trang_goc`, `tac_gia` và
`giay_phep` trong `am-thanh.json` để kháng nghị. Đăng thử ở chế độ không công khai trước khi phát hành.
Thêm file mới thì chỉ nhận trang ghi rõ CC0, và phải điền đủ các trường đó vào `am-thanh.json`.
