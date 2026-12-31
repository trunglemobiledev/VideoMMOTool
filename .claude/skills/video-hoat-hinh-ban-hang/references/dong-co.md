# Viết phim.js

Khung vẽ 1080×1920, mọi thứ tính theo thời gian nên khung nào cũng vẽ lại được y hệt. Sao [phim Durex](../assets/vi-du/durex-mi-ly/phim.js) rồi sửa. Muốn thấy cả kho: chép [bang-mau](../assets/vi-du/bang-mau/phim.js) ra ngoài rồi chạy `dung_phim.py xem`.

```js
window.PHIM = {
  fps: 30, dau_kenh: '@kenh',                         // tùy chọn
  giong: { ke: ['taian2', 1.0], man: ['ngoc_huyen', 1.02] },   // giọng Piper, số lớn là chậm
  doc_thay: { 'Durex': 'đu rếch', '5%': 'năm phần trăm' },
  nhac: { bpm: 116, to: .5 },                         // hoặc { tep: 'nhac.mp3' }, false là tắt
  nguoi: { man: 'man', duoc: { goc: 'man', ao: { kieu: 'blouse', mau: '#fff' } } },
  canh: [ { id, vai: 'A', nguoi: 'ke', loi: 'Câu một,|câu *hai.*', bo, gio, vao, may, nv, vat, nhan, hu, tieng_dong } ],
};
```

## Mốc thời gian

Mọi chỗ ghi thời điểm đều nhận: số giây · `'từ:ba phút'` (đầu cụm) · `'từ:răng#2'` (lần thứ hai) · `'sau:ba phút'` (cuối cụm) · `'cuối-0.4'` · `'%50'`; cộng trừ được `'từ:xong-0.05'`. Mốc không phụ thuộc chữ: `'cụm:2'`, `'cụm:cuối'` (đầu cụm phụ đề), `'nhấn'`, `'nhấn#2'`, `'nhấn#cuối'` (chỗ `*in đậm*`), `'tên'` (chỗ `[tên]`); dùng cho cảnh sẽ còn đổi lời. **Luôn bám từ**, thu lại giọng thì hình tự khớp. Cụm phải có đúng trong `loi`.

## Cảnh

| Khóa | Nghĩa |
|---|---|
| `nguoi` | khóa giọng; nhân vật cùng tên tự nhép miệng. Người kể mà nhân vật nhép thay: `noi: true` ở nhân vật |
| `dem_truoc`, `nghi`, `dai` | lặng trước lời .05, sau lời .14, hoặc ép độ dài |
| `bo` | `san_lang pho bep ngu ban_cong giai_thich nha_thuoc dong_co tron chia_doi`; `bo_q: {mau, khan}`; hoặc `anh_nen: 'nen.jpg'` |
| `gio` | `ngay chieu dem`, hoặc `[[0,'ngay'],['từ:hôm sau','dem']]`, `doi_gio` giây; `khong_nhuom: 1` bỏ phủ màu |
| `vao` | tên chuyển cảnh hoặc `{kieu, trong, truoc, diem, mau, khung}` |
| `may` | một kiểu, hoặc mảng kiểu và bước `{t, trong, z, x, y, xoay, e}`. x, y là điểm nằm giữa khung |
| `phu_de_den`, `an_phu_de` | ngắt hoặc ẩn phụ đề |
| `im_nhac` | `[[mốc, giây]]` |
| `ve(t,s,th)`, `ve_tren(t,s)` | tự vẽ thêm trong thế giới hoặc trên màn hình |

Kiểu máy: `dung day_cham lui_cham giat_vao giat_ra bac_thang lao_vao lia theo nghieng lat chong_mat`, tham số `z, tu, diem, luc, trong`; `theo` dùng `chang: [[mốc,x,y,z], …]`. Kiểu nhịp `e`/`kieu`: `thang muot vao ra gat nay dan_hoi roi`.

## Nhân vật

```js
nv: { man: { x: 330, y: 1830, co: 1.08, z: 5, vao: ['roi', .2], ra: ['phai', 'cuối-0.4'], lat: false,
  cam: { P: { ve: 'dong_ho_bam', co: .8, dy: -70, giay: 60, lam: [['từ:chín', { giay: 165 }, 1.5]] } },
  lam: [[0, { tay: ['chong_hong', 'cam_cao'], mat: 'nghi', nx: .9, quay: .5 }], ['từ:xong', { mat: 'soc' }, .2, 'nay']] } }
```

- `x, y` là điểm giữa hai chân. Cao khoảng 960 × `co`. Sau bàn bếp dùng y 1830; đứng ngoài trời y 1880–1900.
- `la: 'ty'` để đặt hai bản sao cùng một người. `di: [[mốc,{x,y,co},giây,kiểu]]` để đi lại.
- Mốc sau giữ nguyên những gì không ghi lại. Số: `nghieng quay than nhun nhay dx nx ny do`. `quay`, `nx`, `ny` từ −1 đến 1; `nhay` dương là thấp xuống; `do` là mặt đỏ 0–1.
- **Tay** `[trái, phải]` theo phía màn hình: `buong chong_hong xoe gio_cao an_mung che_mieng che_mat chong_cam chi_len chi_ngang chi_vao chi_minh chu_v cam cam_cao cam_mieng cam_giua dua_ra moi om_dau ap_ma khoanh de_ban dap_tay than chao ngu`. Tự đặt: `{x, y, ban, r}` (y âm là lên cao, vai ở khoảng −640, cằm −750), thêm `e: [x,y]` cho khuỷu khi tay che mặt, `toi: [x,y]` để chạm một điểm trong cảnh. `ban`: `nam xoe phang chi v cam ngua`.
- **Mặt**: `thuong vui cuoi_to khoai ngac_nhien soc lo buon nghi tu_dac gian dau la me met nham che`, sửa lẻ `{the:'soc', mieng:'xiu', h:.5}`.
- **Người có sẵn**: `ty man man_nay ba bac bao trong_tai`. Đổi bằng `goc`: tóc `ngan re_ngoi hoi bob dai bui bac`; đội `khan non mu_noi bang_do`; áo `thun so_mi ba_ba ba_lo blouse`; quần `dai dui vay`; thêm `kinh, ria, cai, nu, da`.

## Đạo cụ

```js
vat: [{ ve: 'mi_ly', x: 560, y: 1560, co: 1, z: 16, nap: .1, vao: 'roi', lam: [['từ:Như', { nap: 1.6 }, .22, 'nay']] }]
```

Số nào cũng chuyển động được qua `lam`. Gốc vẽ ở đáy vật. `z`: nền xa âm, hàng rào 2–3, người 5–6, mặt bàn khoảng 15, vật trên bàn 16–17.

`mi_ly`(nap,no,hoi,mau) `dong_ho_bam`(giay,du) `hop`(mat,cat,quay,rong,cao,mau) `tuyp` `chai` `dien_thoai` `goi` `am`(soi) `cuu`(so,chay) `rao` `binh_ruou` `num`(muc) `cuc_nhay`(ngu) `long_ban` `quat_nan` `ban_chai` `chum` `ga` `ly_nuoc` `bong_hoa`(no) `keo`(ten) `the`(mau,chu) `bong_nghi`(con) `dau_cam` `khan_phu`(ho,run,cao,rong) `chu_lat`(sai,dung,duoi,gach,p) `tam_bang`(chu,rong,cao) `anh`(tep,rong)

**Hộp thật**: `{ve:'hop', mat:'hop.png', cat:[x,y,rộng,cao], rong, cao, mau, quay}`. `cat` là vùng mặt trước trong ảnh; ảnh phải chụp thẳng. `quay` theo độ, xoay quanh trục đứng.

**Thêm đạo cụ riêng**: khai ngay trong `phim.js`, trước `window.PHIM`:

```js
VAT.den = q => { khoi(hop(-60, -200, 120, 200, 20), q.mau || '#ffd84a', { y: [-200, 0] }); chu('ĐÈN', 0, -100, 34, '#333'); };
```

`khoi(path, màu, {y:[trên,dưới]})` tô khối có sáng tối. Hình: `D(svg)`, `hop(x,y,w,h,bo)`, `o_(x,y,rx,ry)`, `net(path,màu,dày)`, `chu(s,x,y,cỡ,màu)`, `trong(f,x,y,xoay,co)`.

## Nhãn, hiệu ứng, tiếng

- `nhan: [[mốc, 'CHỮ', {mau, x, y, co, xoay, den, dai, tieng:false}]]`. Màu: `vang trang do xanh la den hong nau hieu tim` hoặc mã màu. y mặc định 432.
- `hu: [[mốc, 'zzz', {x, y, theo:'ty', dai, den, co, z}]]`. Loại: `bui loe tia no mo_hoi lua tim zzz dau_hoi manh la vong mui_ten ve rung`, trên màn hình `chop toc_do toi nut var tua trang_nghiem`. Có `theo` thì x, y tính từ giữa đầu.
- `tieng_dong: [[mốc, 'tich', độ to]]`: `vut vut_len bup bung rot tuot cham ting chuong sang tach cach tich soat bop bong phao phun soi rot_nuoc ngay be dien hut ta_da hut_hang coi xoet tua`. Nghe thử: `python am_thanh.py thu-muc`.
- Chuyển cảnh: `cat doi_den chop bong_bong quat_len quat_xuong quat_trai quat_phai xoay lao_qua mo_ra thu_vao co_ve nhoe`.

## Nhiều bản

`kho: [cảnh…]` là cảnh để dành; `ban: { ten: { canh: ['id', ['id', {khóa sửa}], {cảnh mới}], noi_vong, nhac } }`. Khóa khác trong bản đè lên `PHIM`. Khuôn `MO`, `MIENG`, `RA_SP` ở [cau-mo-va-mieng.md](cau-mo-va-mieng.md).

## Nối vòng

Cách nhanh: `noi_vong: 'quat_len'` (hoặc `chop`, `quat_*`, `xoay`), cảnh cuối tự chuyển về khung đầu; để `nghi` cảnh cuối từ .8. Cách tinh, không thấy vết nối:

Cảnh cuối cùng bối cảnh, giờ, vị trí người, tay cầm, bước máy cuối trùng `tu` và `diem` của cảnh đầu; đặt hết ở `'cuối-0.45'`. Đặt `phu_de_den: 'cuối-0.5'`, hiệu ứng `den: 'cuối-0.5'`, `dem_truoc: 0` ở cảnh đầu.

## Lỗi hay gặp

| Báo | Sửa |
|---|---|
| lời không có cụm "…" | Mốc phải đúng chữ trong `loi`, kể cả dấu |
| lời có N từ mà mốc có M | Đã sửa `loi`: chạy lại `thu_giong.py` cho cảnh đó |
| lời không có nhấn thứ N | Thêm `*…*` hoặc đủ số cụm `|` mà khuôn cần |
| Tay che mặt | Thêm `e` cho khuỷu hoặc hạ `y` |
| Mất đầu khi phóng | Giảm `z` hoặc nâng điểm `y` của máy |
| Vật chìm sau bàn | `z: 16` |
