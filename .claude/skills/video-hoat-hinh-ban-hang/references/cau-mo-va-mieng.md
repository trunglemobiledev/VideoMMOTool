# Câu mở theo trend, miếng bẻ lái, lúc nào cho sản phẩm ra

Một phim có một **kho cảnh** và nhiều **bản**. Mỗi bản là một thứ tự cảnh, nên đổi câu mở, thêm miếng, đưa sản phẩm lên đầu mà không phải làm lại phần thân. Tiếng thu một lần, bản nào cũng dùng được.

## 1. Bốn mảnh ghép

`câu mở → miếng → thân (vướng mắc, nguyên nhân) → ra sản phẩm → công dụng, giới hạn, mua → câu trả miếng`

| Kiểu | Thứ tự | Chọn khi |
|---|---|---|
| **Sản phẩm trước, bảo đừng mua** | `cam_mua` → người xem hỏi hộ → `tua_lai` → thân → `goi_lai` → trả miếng | Hộp dễ nhận, muốn lọc đúng người mua ngay |
| **Sản phẩm trước, bị hiểu lầm** | `nham` → `sai_chu` → `do_toi` → thân → `goi_lai` → người nhầm lại xin thêm | Hàng ngại nói tên, tên dễ đọc trại |
| **Sản phẩm trước, trùm khăn** | `bi_mat` → `do_toi` → thân → `keo_khan` | Muốn giữ tò mò mà vẫn có hàng từ khung đầu |
| **Sản phẩm giữa phim** | `danh_ngon` / `var_` / so sánh lệch → miếng → thân → `tu_vat` | Kênh kể chuyện, người xem ghét quảng cáo |

Sản phẩm ra trước thì **thấy hộp ngay, nhưng câu hỏi vẫn phải mở**: vì sao đừng mua, vì sao nhầm, liên quan gì tới mì. Tên đọc thành tiếng vẫn để dành tới lúc người xem muốn động từ giải quyết, khoảng giây 18–24. Cho ra trước mà khen luôn thì mất cả hai.

TikTok khuyên đưa lời chào hàng vào [3–6 giây đầu](https://ads.tiktok.com/help/article/creative-best-practices). Điều đó không chứng minh bản sản phẩm trước luôn thắng: đăng hai bản, đọc số liệu theo [chot-va-do.md](chot-va-do.md).

## 2. Khuôn có sẵn (`mieng.js`)

Mỗi khuôn là một hàm trả về một cảnh đã có diễn, máy, tiếng. Chỉ cần thay lời và vật. **Chỗ `*in đậm*` cuối cùng luôn là chỗ bẻ lái.**

| Khuôn | Lời mẫu, giữ đúng số cụm `\|` | Tham số riêng |
|---|---|---|
| `MO.cam_mua` | Đừng mua \*hộp này…\*\|nếu nhà bạn\|\*ghét mì trương!\* | `sp, lat` (vật rơi xuống), `cam` (chữ nhãn) |
| `MO.nham` | Bác Ba nhặt được\|một hộp… \*kẹo cao su!\* | `sp, ai, tuong` (vật trong bong bóng nghĩ) |
| `MO.bi_mat` | Cái này\|nhà nào cũng cần\|mà \*không ai nhắc!\* | `sp, lo: true` để khăn bay luôn, `khan` màu |
| `MO.danh_ngon` | Đừng bao giờ khinh thường\|một bông hoa chưa nở…\|à nhầm, \*ly mì!\* | `that` (vật nghiêm), `lat` (vật bẻ) |
| `MO.var_` | Khoan!\|Pha này\|phải \*check VAR!\* | `them.nv`, `them.vat`: cảnh đang xảy ra |
| `MO.hoi_dap` | 2016 hỏi:\|…?\|2026 trả lời:\|\*…!\* | `nam, lat, doi` (cụm người sau trả lời) |
| `MO.dung_hinh` | Đây là anh Tý.\|Nhìn vậy thôi…\|\*hết pin rồi!\* | `ai` |
| `MIENG.do_toi` | Chị đổ tại anh.\|Anh đổ tại… \*ly mì!\* | `vat_, cum_b` (cụm của người thứ hai) |
| `MIENG.sai_chu` | Bác ơi,\|bác đọc sai \*một chữ!\* | `sai, dung, duoi` |
| `MIENG.the_phat` | Thẻ đỏ…\|cho \*ly mì!\* | `vat_, mau` (màu thẻ) |
| `MIENG.tua_lai` | Tua lại \*một tháng trước.\* | — |
| `RA_SP.tu_vat` | Vậy thì …\|Như [Tên] này nè. | `sp, vat_, mo_vat` |
| `RA_SP.goi_lai` | …\|Bằng \*chính hộp này:\*\|[Tên]. | `sp` |
| `RA_SP.keo_khan` | Dưới khăn\|là [Tên] đó! | `sp` |

Chung cho mọi khuôn: `id, loi, nhan` (nhãn ở chỗ bẻ), `ai: ['man','ty']`, mọi khóa cảnh (`bo, gio, vao, may, nghi, nguoi`), và `them: {nv, vat, hu, nhan, tieng_dong}` để cộng thêm. Xem cả kho: chép [kho-mieng](../assets/vi-du/kho-mieng/phim.js) ra ngoài rồi chạy `xem`.

```js
const SP = { ve: 'hop', mat: 'hop.png', cat: [112,107,306,325], rong: 300, cao: 318, mau: '#16171c' };
canh: [ /* bản gốc */ ], kho: [
  MO.cam_mua({ id: 'cam_mo', sp: SP, loi: 'Đừng mua *hộp này…*|nếu nhà bạn|*ghét mì trương!*', lat: { ve: 'mi_ly', no: .9, nap: 1.1 } }),
  RA_SP.goi_lai({ id: 'cam_lo', sp: SP, loi: 'Vậy thì giảm nhạy xuống.|Bằng *chính hộp này:*|[Durex Performa].', nhan: 'DUREX PERFORMA' }),
],
ban: { 'dung-mua': { noi_vong: 'quat_xuong', canh: ['cam_mo', ['mo', { vao: 'cat' }], 'nhay', 'cam_lo', 'gel', 'luu', 'mua', 'cam_ket'] } },
```

`noi_vong` cho cảnh cuối chuyển thẳng về khung đầu, nên đổi câu mở nào cũng nối vòng được mà không phải sửa cảnh kết.

```bash
$PY $S/thu_giong.py $P                       # thu mọi cảnh trong canh, kho và ban
$PY $S/kiem_tra.py $P dung-mua               # soát một bản, báo giây sản phẩm xuất hiện
$PY $S/dung_phim.py xem $P --ban dung-mua --canh cam_mo --moi 8
$PY $S/dung_phim.py dung $P --ban het        # hoặc a,b: xuất <phim>-<ban>.mp4
```

## 3. Bẻ lái

Miếng gồm ba phần: **đường thẳng** (người xem đoán được câu sau) → **chỗ gãy** (câu sau khác hẳn nhưng vẫn đúng) → **trả miếng** (cuối phim nhắc lại, nghĩa đã đổi).

| Cách bẻ | Đường thẳng | Gãy vào | Trả miếng |
|---|---|---|---|
| Khuyên ngược | Đừng mua hộp này | nếu ghét mì trương | "Đã dặn rồi mà!", mì trương thật |
| Hạ cấp | câu nói cao siêu về hoa | ly mì | "Nở rồi kìa!" |
| Phạt nhầm | thẻ đỏ, tưởng phạt anh Tý | phạt ly mì | "Lần này mì trương trước!" |
| Sai một chữ | kẹo cao su | bao cao su | "Bác xin hai hộp!" |
| Đổ tội | chị chỉ anh | anh chỉ ly mì | ly mì được minh oan |

- Chỗ gãy đứng cuối cụm, sau dấu `…`. Tiếng và vật rơi **đúng từ đó**, không sớm hơn.
- Bẻ một lần ở câu mở, một lần giữa phim, một lần cuối. Bẻ liên tục thì người xem thôi đoán.
- Cú bẻ dùng **chính đạo cụ của truyện**. Gãy vào chuyện không liên quan là câu khách, người xem thấy bị lừa.
- Viết câu trả miếng trước, rồi mới viết câu mở.

## 4. Lấy trend cho đúng

Trend cũ rất nhanh. **Mỗi lần làm phim phải tra lại**: tìm "câu nói trend tháng <tháng này>", ưu tiên báo có ngày đăng rõ, rồi nhờ người dùng xem TikTok xác nhận còn nóng không. Không tự nhận một câu "đang hot" nếu chỉ có một trang tổng hợp nói vậy.

Bảng này ghi ngày 31/12/2026, dùng để hiểu cách làm:

| Trend | Nguồn, ngày | Khuôn hợp | Ghi chú |
|---|---|---|---|
| Đừng bao giờ khinh thường một bông hoa chưa nở | [Tuổi Trẻ Cười, 27/12/2026](https://cuoi.tuoitre.vn/cham-diem-trend-2026-trao-luu-nao-that-su-lam-nen-chuyen-100261227093909205.htm) | `danh_ngon` | Đừng dùng để so ngoại hình |
| 2016 hỏi – 2026 trả lời | như trên | `hoi_dap` | Sang năm mới phải đổi năm hoặc bỏ |
| …à, khá niche | như trên | `danh_ngon` | "Ở Việt Nam không ai ăn mì… à, khá niche" |
| Pha này phải check VAR, thẻ đỏ | [FPT, 23/10/2026](https://fpt.vn/tin-tuc/cau-noi-trend-15641.html) | `var_`, `the_phat` | Không dùng tên đội, cầu thủ, logo giải |
| Phản lưới nhà, ra ngồi dự bị | [Tiền Phong, 27/12/2026](https://tienphong.vn/nhung-tu-ngu-nao-gay-sot-mang-xa-hoi-nam-2026-post1905964.tpo) | `the_phat` | Tự hại mình |

Mượn **khuôn câu**, không mượn nhạc, giọng, mặt người hay thoại phim: nhãn hàng dùng thương mại cần xin phép. Bỏ trend dính chuyện riêng của người thật, tai nạn, chính trị.

**Biến trend thành câu mở** trong bốn bước: giữ nguyên nửa đầu để người xem nhận ra → tìm từ trong câu có nghĩa thứ hai trùng với truyện (hoa *nở*, mì *nở*) → bẻ ở đúng từ đó → dùng lại từ đó ở câu cuối. Không tìm được từ hai nghĩa thì bỏ trend này.

## 5. Chọn bản để đăng

Chấm mỗi câu mở 0–2, lấy từ 8:

- Tắt tiếng 2 giây đầu vẫn thấy lạ.
- Người chưa biết trend vẫn hiểu.
- Chỗ gãy dùng đạo cụ của truyện.
- Cuối phim có trả miếng.
- Có một câu người xem muốn cãi hoặc tag bạn vào.

Đăng thử thì chỉ đổi câu mở và câu trả miếng, giữ nguyên thân và lời mời mua. Bản nào giữ người ở giây thứ 3 tốt hơn thì viết thêm hai câu mở cùng kiểu.

Hàng của nhãn có quy định: bản `cam_mua` đặt dấu cấm lên hộp, bản `sai_chu` đùa trên tên loại hàng. Làm thuê cho nhãn thì gửi duyệt hai khung đó trước.
