# Quy trình một video (đọc đầu tiên)

Rút từ 20 video làm liền tháng 12/2026. Chạy mọi lệnh trong thư mục dự án, `PY` = Python của `.venv`, kèm `-X utf8`.

## Các bước

1. `cd workspace; $PY $S/scripts/tao_du_an.py truyen-ma-<ten>`
2. Viết `kich_ban.py` (lời + khung hình + tiếng) và `boi_canh.py` (bối cảnh, `CAST`, `ROLE`, `AM_NEN`).
   Hàm vẽ có sẵn nằm trong `boi_canh_chung.py`; xem nó trước khi vẽ mới.
3. `$PY thu.py`: lời đọc, kế hoạch, ảnh thử. Xem `.build/bo*/sheet.jpg` (bối cảnh) và `.build/sc*/sheet.jpg` (cảnh có người).
4. `$PY $S/scripts/kiem_tra_kich_ban.py .`: soát cảnh sốc, câu chào, giây vào truyện, tiêu đề, kiểu kể.
5. `short.json` (A) và `short2.json` (B) theo mốc trong `.build/timeline.json`; hai đoạn không trùng, đều trước lật mặt.
6. `$PY lam_thumbnail.py` ra 3 phương án (`.build/bia_so_sanh.jpg`), rồi `$PY lam_thumbnail.py A` để chọn.
7. `mo-ta.json` rồi `$PY mo_ta.py` ra `mo-ta.txt` có mốc chương.
8. `$PY tron.py` (chạy nền, 7-10 phút): dựng hình 3 luồng, trộn tiếng, ghép, 2 short, nghe soát từng câu.
   Xong thật khi in `TRON … s`. Xem `.build/ks_v.jpg`, `ks_s.jpg`, `ks_s2.jpg`.
9. Câu nào máy nghe lệch dưới 0,6 thì `$PY nghe_lai.py <số đoạn>`; tên riêng và giọng trẻ con hay bị báo nhầm.

Chỉ sửa tiếng: `kich_ban.py` → `thu.py chu` → `audio_design.py` → `ghep.py tieng` → `lam_short.py` (cả hai) → `soat_cuoi.py`.
Chỉ sửa một bối cảnh sau khi đã xuất: dựng lại `plan.json`, ghi md5 mới vào `.build/parts/plan.txt`, xoá đúng khúc
`part_XX.mp4` (mỗi khúc 70 giây) rồi chạy `xuat_het.py`.

## Con số nên nhớ

- Khoảng 12,5-12,8 ký tự mỗi giây kể cả nghỉ: **6.100-6.200 ký tự được hơn 8 phút**.
- Cảnh sốc ≤ 10 s; luật dân gian ≤ 20 s; chương đầu trước giây 40.
- Chữ móc short ≤ 16 ký tự mỗi dòng, 2 dòng.
- Giọng cao hơn nền: trung bình ≥ 15 dB, rất ít câu dưới 9 dB. Nhạc nền -22…-24, `dan_tranh_buon` -19, tiếng kéo dài
  ≤ -17, âm nền ≤ -30.
- ≥ 35% cảnh có người phải có cử chỉ; không cỡ máy nào quá 45%; sương ≤ 35%.

## Giá trị hợp lệ

- Máy quay: push_in pull_out pan_left pan_right wide medium close tilt_up tilt_down static shake dolly crash dutch aroll slide_left slide_right drop
- Tay: auto down hold face up point akimbo pray wave. Dáng: stand sit.
- Hành động: idle nod tremble jump bow sway float walk walk_in_left walk_in_right walk_out_left walk_out_right run shake
- Nét mặt: neutral happy sad angry scared surprised worried crying sleepy smirk
- Phụ kiện: xem `HV.EXTRAS` trong `hv/chars.js`. Mới: `khan_tang` (khăn tang), `non_ni` (nón nỉ), `cut_tay` (tay áo phải trống).
- Tiếng: `ten@giây:độ_to`; `@$` đỉnh ở cuối khung, `@^` đỉnh ở đầu khung.
- Giọng có `"loc": "vong"` (vang, người đã khuất) hoặc `"loa"` (loa phát thanh).

## Lỗi hay gặp

- `glow(...)` phải vẽ trước chủ thể tối và chữ. `troi(uid,"dem")` có mặt trăng; đêm mưa dùng `"mua"`, đêm sao dùng `troi_sao`.
- Đừng để cửa sổ, cột, nhà nhỏ, đèn ở khoảng x = 0,36-0,62: chúng sẽ mọc sau đầu người. Ma không đứng đè lên đồ vật.
- Chữ trên bia, bảng hiệu: đo bề rộng trước. Chữ trong khung cận đừng đặt dưới y = 850 vì phụ đề nằm ở đó.
- `ban_tay(..., thieu=None)` là đủ ngón; `thieu=0` là mất ngón trỏ. Tay trái và tay phải phải đúng khi truyện nhắc tới.
- `dau(...)` cần `mieng` hợp lệ: thang ha cuoi buon khoc.
- Mạch hình: di ảnh chỉ của người đã mất; cúp điện thì không có đèn sáng; màu tay áo cận khớp áo nhân vật; mưa và trăng
  không đi chung; người mất tay thì từ đó về sau luôn mất tay.
- Cảnh cảm ơn cuối: 4 khung, không khung nào quá 8 giây, phần giữa phía trên để trống cho địa chỉ email.
