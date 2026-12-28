# Dựng hình: A-roll, B-roll, cảnh diễn

Cách dựng mặc định cho video mới. Mẫu hoàn chỉnh để chép theo: `assets/example/xe-tu-queo/`
(`kich_ban.py`, `boi_canh.py`, `lam_thumbnail.py`; 9,6 phút, 232 khung, 99 bối cảnh).

## Ba loại khung

| Loại | Lệnh | Là gì | Tỉ lệ thời lượng |
|---|---|---|---|
| A-roll | `noi(1, "tu", "nha_tu_dem", "sad", x=.58, look=-1)` | Người đang nói hoặc phản ứng, khung ngực, phông nhoè | 18-42% |
| B-roll | `B(1, "b_dong_ho", at=(.5, .32), sfx="dong_ho:-9")` | Cận đồ vật, bàn tay, bánh xe, đồng hồ; không có người đứng | 22-48% |
| Cảnh diễn | `S(1, "cho", A("tam", .3), A("hai", .6), cam="dolly")` | Toàn/trung cảnh, có hành động | phần còn lại |

- Lời thoại thì mở bằng A-roll của đúng người nói. Câu dài hơn 5 giây thì chèn B-roll vào giữa.
- Câu kể nhắc tới đồ vật nào thì cắt cận đồ vật đó. Đồ vật chứng phải được cận ít nhất 3 lần:
  lúc giới thiệu, lúc nghi ngờ, lúc lật mặt.
- Số câu chia lẻ được: `S(.4, …), B(.6, …)` là hai khung trong một câu. Tổng của đoạn phải bằng số câu.
- Người nghe ngồi trước máy: `them=(A("tam", .1, look=1, size=3.6, top=.3, blur=9, toi=.5),)`.
- Mỗi khung trung bình 2,5-4 giây; không khung nào quá 7,5 giây.

## Để cảnh chi tiết

Mỗi bối cảnh cần đủ ba lớp: phía xa (trời, cây, mái nhà), giữa (nhà, đồ đạc), sát máy (lá, hiên, dây phơi).
Thêm ít nhất 5 món đồ từ `do_vat.py` (cột điện, lu, chậu, dép, lịch tường, quạt, tivi, dây phơi, gà, chó, mèo…)
và 2 thứ tự chuyển động (lá rơi, đèn chập chờn, rèm bay, khói nhang). Một địa điểm dùng nhiều lần thì vẽ
các bản chiều, tối, mưa. `broll.py` có sẵn 25 khung cận dùng lại được.

- Máy quay: `push_in dolly crash(delay) dutch tilt_down slide_left slide_right pan_* drop static aroll`.
- Chuyển cảnh: `cut` là chính; `whip` khi đổi nơi nhanh, `flash` cho hồi ức, `black` qua chương, `fade` cho lúc lắng.
- Hiệu ứng: `rain fog flicker torch letterbox moon warm bw embers fireflies leaves ash splash motes sepia`.

## Quy trình

Bản rút gọn và đầy đủ nhất: `references/quy-trinh-mot-video.md` (`thu.py` rồi `tron.py`). Dưới đây là từng lệnh rời, dùng khi cần gỡ lỗi.

```bash
$PY -X utf8 $S/scripts/tao_du_an.py workspace/truyen-ma-ten    # chép khung mẫu; làm tiếp trong thư mục đó
# viết kich_ban.py (lời + khung hình + tiếng) và boi_canh.py (bối cảnh, nhân vật)
$PY -X utf8 kich_ban.py                                        # -> script.json, soát lệch số câu
$PY -X utf8 $S/scripts/piper_timeline.py script.json -o .build # thêm --voices-dir nếu chạy từ worktree
$PY -X utf8 make_plan.py                                       # -> plan.json + cues.json, tự đo nhịp
$PY -X utf8 xem_bo.py sets bo 0 1                              # xem bối cảnh trống
$PY -X utf8 xem_bo.py scenes sc 0 1                            # xem cảnh có nhân vật
$PY -X utf8 xem_bo.py gio g 0 1 12.5,40                        # xem đúng mốc giây
$PY -X utf8 $S/scripts/kiem_tra_plan.py .build/plan.json
$PY -X utf8 render_chunks.py 0 3                               # luồng 0, 1, 2 chạy song song
$PY -X utf8 render_chunks.py                                   # nối thành .build/picture.mp4
```

Sau đó là phụ đề, tựa, `hau_ky.py`, `audio_design.py`, `ghep.py`, `lam_short.py`, `soat_loi.py`, `lam_thumbnail.py`.
`make_plan.py` phải in `NHIP DAT`; nếu in `CAN XEM` thì sửa từng dòng nó nêu.

## Lỗi đã gặp

- CSS animation ghi đè `transform` của chính phần tử: bọc thêm một nhóm bên ngoài để đặt vị trí.
- Tên keyframe phải bắt đầu bằng `mv-`.
- Trẻ em nhỏ hơn người lớn: khai báo `TRE_EM.update({...})` để khung ngực tự phóng to.
- Đèn đường không được sáng ban ngày; bảng hiệu không được bị người che; đồ trên bàn đừng to hơn mặt người.
- `op` nhỏ hơn 1 làm người nhìn xuyên qua; muốn người phía trước tối đi thì dùng `toi=.5`.
