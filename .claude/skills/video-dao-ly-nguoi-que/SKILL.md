---
name: video-dao-ly-nguoi-que
description: Từ một chủ đề, tự viết lời và dựng video "đạo lý" hoạt hình người que (đầu tròn trắng, áo hoodie xanh, nền xám tối, điểm vàng) ra hai bản MP4 - bản DÀI ngang 16:9 dài 5-10 phút tùy chỉ định, và bản NGẮN dọc 9:16 dài 45-90 giây có câu móc mạnh ở giây đầu cho TikTok/Reels/Shorts. Có sẵn kho nhân vật, đồ vật, bối cảnh tự vẽ và cử động, 10 kiểu chuyển cảnh, nhạc piano, tiếng động, phụ đề vàng chanh, giọng đọc Piper. Dùng skill này khi người dùng muốn làm video đạo lý, triết lý sống, bài học cuộc đời, động lực, tiền bạc, tình cảm, "kiểu nói đạo lý", video người que / stick figure kể chuyện, hoặc đưa video mẫu loại này và nói "làm giống vậy". Không dùng cho truyện ma (video-truyen-ma-hoat-hinh), tình huống giả định cắt dán giấy (video-cat-dan-giay) hay truyện dân gian (video-remake-truyen-dan-gian).
---

# Video đạo lý người que

Người dùng chỉ cần đưa **chủ đề**. Bạn viết lời, chọn hình, dựng và giao hai file: `dai.mp4` và `ngan.mp4`. Mọi hình đều do code vẽ, nên không cần tạo ảnh, không tốn phí, không vướng bản quyền ảnh.

Công thức lấy từ việc đo một video mẫu 130 giây: khoảng 2,9 giây một hình, phóng tâm đều 4,9% mỗi giây, đa số cắt thẳng, giọng nam trầm chiếm 84% thời lượng, độ lớn -14 LUFS. Bảng số đo ở `references/phan-tich-video-mau.md`.

## Quy trình

1. **Chốt đề bài.** Cần chủ đề. Thiếu thời lượng thì lấy bản dài 5 phút và bản ngắn khoảng 55 giây rồi nói rõ. Người dùng chỉ xin một bản thì làm một bản. Đừng hỏi lại về giọng, màu, phong cách: đã có mặc định.
2. **Viết lời bản dài** theo `references/kich-ban.md` (đọc trước khi viết). Rồi **viết riêng lời bản ngắn**, không cắt từ bản dài: câu đầu phải là câu móc, và chỉ giữ 3 ý mạnh nhất.
3. **Gán hình** cho từng câu trong `dai.json`, theo `references/canh-hinh.md`. Nhìn kho hình ở `references/kho-hinh/*.jpg` để chọn đúng tên. Bản ngắn mượn hình bản dài bằng `"tu": "<id>"`.
4. **`check`** cả hai bản: xem thời lượng và mục CẦN XEM LẠI. Lệch thời lượng thì thêm bớt câu ở bước này.
5. **`stills`** cả hai bản, mở mọi `sheet_*.jpg` bằng Read và nhìn từng cảnh (mục "Nhìn ảnh thử"). Sửa rồi chạy lại với `--canh` cho các cảnh đã sửa.
6. **`nghe`** để bắt chữ bị đọc sai. Chữ sai thật thì đổi từ khác hoặc dùng `[chữ hiện|chữ đọc]`.
7. **`render`** từng bản. Lệnh tự kiểm tra số khung, có tiếng hay không, và in độ lớn. Chỉ báo "xong" khi thấy dòng `Xong:`.
8. **Báo lại**: đường dẫn hai file, thời lượng thật, chỗ nào Whisper còn nghi, và tiêu đề + mô tả + hashtag gợi ý để đăng.

Mỗi video một thư mục `workspace/<ten-khong-dau>/` chứa `dai.json`, `ngan.json` và hai MP4. `.build/` tự sinh, xóa được.

## Lệnh

Luôn dùng Python của dự án kèm `-X utf8`. Trong worktree, `.venv` nằm ở checkout chính.

```bash
PY=<repo>/.venv/Scripts/python.exe
D=.claude/skills/video-dao-ly-nguoi-que/scripts/daoly.py

$PY -X utf8 $D check  workspace/ten/dai.json                 # bảng cảnh + thời lượng (có đọc Piper)
$PY -X utf8 $D check  workspace/ten/dai.json --khong-giong   # ước lượng nhanh, chưa đọc
$PY -X utf8 $D stills workspace/ten/dai.json                 # mỗi cảnh một ảnh -> .build/dai/sheet_*.jpg
$PY -X utf8 $D stills workspace/ten/dai.json --canh c3,c10   # chỉ vài cảnh -> canh_*.jpg
$PY -X utf8 $D stills workspace/ten/ngan.json --giay 2.1,2.2,2.3   # soi giữa chuyển cảnh -> soi_*.jpg
$PY -X utf8 $D nghe   workspace/ten/dai.json                 # Whisper chép lại lời đọc
$PY -X utf8 $D render workspace/ten/dai.json                 # MP4 cuối (thêm --nhap để ra bản nháp)
$PY -X utf8 $D prompts workspace/ten/dai.json                # prompt tạo ảnh AI cho từng cảnh
$PY -X utf8 $D kho                                           # vẽ lại kho hình sau khi sửa engine
```

`check`, `stills` của hai bản chạy song song được. `render` thì chạy lần lượt: mỗi lần đã dùng tới 4 trình duyệt, chạy chồng hai bản sẽ chậm hơn. Trên máy này bản 55 giây mất chừng 1-2 phút, bản 5 phút chừng 2-4 phút, nên bản 5-10 phút hãy chạy nền.

Cần có: `ffmpeg`, Chrome hoặc Edge, và trong `.venv`: `piper-tts playwright numpy scipy soundfile pillow` (thêm `torch transformers num2words` cho `nghe`).

## Giọng đọc Piper

- Giọng nằm trong `data/piper/`, khai báo ở `assets/voices.json`. Mặc định **`duyoryx3175`** (nam rất trầm). Đổi cho một video: `"giong": {"ten": "vais1000"}`; chỉnh nhịp bằng `length_scale` (lớn hơn là chậm hơn).
- `vais1000`: nữ, đọc chuẩn nhất, nguồn gốc rõ (CC BY 4.0, cần ghi công VAIS-1000 trong mô tả video).
- `taian2`: nam ấm nhưng hay đọc thanh ngang thành thanh huyền ("lo" thành "lò"). Chỉ dùng khi người dùng yêu cầu.
- Hai giọng nam tải từ kho không ghi giấy phép; nhắc người dùng điều này nếu họ kiếm tiền từ video.
- Máy thiếu giọng thì script báo "KHÔNG CÓ GIỌNG" và dựng câm. Khi đó **hỏi người dùng trước khi tải** (63 MB mỗi giọng, nguồn ghi trong `voices.json`).
- Engine đọc liền cả câu dù câu trải qua 2-3 cảnh, nên cứ chẻ một câu dài thành nhiều cảnh ở dấu phẩy.
- Mốc từng chữ (phụ đề, đổi cảnh, `at`) lấy từ thời lượng âm thật do Piper báo, lệch không quá 0,1 giây. Mỗi lần đọc mới, Piper cho nhịp hơi khác; file đọc được giữ trong `.build/<bản>/cache` nên `check` và `render` luôn cùng một bản đọc.

## Nhìn ảnh thử

Máy không bắt được những lỗi này, phải tự nhìn:

- Hình có nói đúng ý câu không, kể cả khi tắt tiếng? Lấy vật cụ thể thay cho khái niệm: "nợ" là quả tạ xích chân, "dư luận" là những con mắt.
- Có vật nào che mặt nhân vật, lơ lửng, hoặc tràn khỏi khung không?
- Nhân vật chính (hoodie xanh) có dễ nhận ra không? Người khác phải khác màu áo và tóc; đám đông phía sau thì `"mo": true`.
- Hai cảnh liền nhau có khác bố cục không? Đổi bối cảnh, cỡ người, hoặc vị trí.
- Bản ngắn: khung ở giây 0 đã đủ tiêu đề và hình gây tò mò chưa? Đó cũng là ảnh bìa.

## Mặc định

| | Bản ngắn | Bản dài |
|---|---|---|
| Khung | 1080x1920, tranh 16:9 ở giữa nền đen | 1920x1080, dải đen dưới đáy chứa phụ đề |
| Tiêu đề | 2 dòng suốt video: vàng chanh / đỏ viền trắng | hiện to một lần ở cảnh `hien_tieu_de`, thẻ chương ở mỗi ý |
| Nhịp | 1,3-4 giây mỗi cảnh | 2-5 giây mỗi cảnh |
| Lời | khoảng 900 ký tự cho 55 giây | khoảng 4.700 ký tự cho 5 phút, 9.400 cho 10 phút |
| Số cảnh | 20-25 | 95-100 cho 5 phút, 190-200 cho 10 phút |
| Phóng hình | 4,9%/giây | 2,2%/giây |

Tên kênh: điền `"kenh"` trong `assets/brand.json` để hiện mờ trên mọi video. Đang trống thì hỏi người dùng một lần khi giao video, rồi điền vào.

## Tài liệu

| File | Đọc khi |
|---|---|
| `references/kich-ban.md` | viết lời: câu móc, cấu trúc, giọng văn, lỗi cần tránh |
| `references/canh-hinh.md` | viết JSON: mọi trường, chuyển cảnh, tiếng động, danh sách tên |
| `references/kho-hinh/` | chọn hình: `mau`, `dang`, `mat-toc`, `do-vat`, `boi-canh` |
| `references/phan-tich-video-mau.md` | cần số đo gốc để chỉnh nhịp hoặc phong cách |
| `assets/example/dai.json`, `ngan.json` | ví dụ hoàn chỉnh đã dựng thành video (4:58 và 0:52) |
| `assets/mau-canh.json` | 32 mẫu cảnh dựng sẵn |

## Ranh giới

- Viết lời mới. Không chép lời, tiêu đề hay tên trang của kênh khác; video mẫu chỉ để học công thức.
- Không bịa số liệu, trích dẫn, hay câu chuyện gắn với người thật. Muốn kể ví dụ thì dùng "hãy tưởng tượng", "có người".
- Chủ đề tiền bạc, sức khỏe, hôn nhân: nói nguyên tắc sống, không khuyên mua mã nào, uống thuốc gì, hay ép ở lại một quan hệ gây hại.
