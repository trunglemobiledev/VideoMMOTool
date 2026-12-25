# Thư viện âm thanh CC0 (`assets/sounds/`)

34 file nhạc nền, âm nền và hiệu ứng tải từ OpenGameArt ngày 2026-12-22, tất cả đều ghi giấy phép
CC0 1.0: dùng thương mại được, không bắt buộc ghi nguồn. Tên, mô tả, thời lượng, tác giả và trang gốc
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

## Bản quyền

CC0 không ngăn được Content ID nhận nhầm. Nếu YouTube báo khiếu nại, dùng `trang_goc`, `tac_gia` và
`giay_phep` trong `am-thanh.json` để kháng nghị. Đăng thử ở chế độ không công khai trước khi phát hành.
Thêm file mới thì chỉ nhận trang ghi rõ CC0, và phải điền đủ các trường đó vào `am-thanh.json`.
