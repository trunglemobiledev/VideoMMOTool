---
name: video-nguoi-que
description: Từ một chủ đề, tự tìm chuyện có thật, viết lời và dựng video hoạt hình người que 3D kiểu "vì sao / chuyện lạ có thật" (nhân vật que viền dày đứng trong bối cảnh 3D nhiều màu như siêu thị, sân bay, văn phòng, máy quay luôn chuyển động, cắt cảnh ~3 giây), giọng đọc Piper, tiếng động và nhạc tự tạo. Ra hai bản MP4 - bản DÀI ngang 16:9 dài 5 hoặc 10 phút tùy chỉ định, và bản NGẮN dọc 9:16 dài 45-75 giây có câu móc ngay giây đầu cho TikTok/Reels/Shorts. Dùng khi người dùng muốn làm video người que, stick figure, giải thích tâm lý, kinh doanh, đời sống, lịch sử, mẹo của các công ty, "bạn có biết", chuyện nghịch lý, chỉ đưa một chủ đề và bảo "làm video đi", hoặc nhắc tới video mẫu hành lý sân bay. Không dùng cho video đạo lý, triết lý sống nền tối (video-dao-ly-nguoi-que), truyện ma (video-truyen-ma-hoat-hinh) hay cắt dán giấy (video-cat-dan-giay).
---

# Video người que: chuyện lạ có thật

Người dùng chỉ cần đưa **chủ đề**. Bạn tìm chuyện, viết lời, dàn cảnh, dựng và giao `dai.mp4` + `ngan.mp4`. Mọi hình, tiếng động và nhạc đều do code tạo ra: không gọi dịch vụ trả phí, không vướng bản quyền ảnh hay nhạc.

Ba thứ làm nên kiểu video này, thiếu một là không giống:
1. **Câu chuyện nghịch lý có thật**, có cú lật ở cuối.
2. **Hình đổi liên tục**: khoảng 3 giây một cảnh, máy quay không bao giờ đứng yên, đồ vật bật ra đúng lúc từ được đọc.
3. **Hình cãi hoặc đùa với lời**, không minh họa lại y nguyên.

## Chốt đề bài

Thiếu gì thì dùng mặc định rồi nói rõ, đừng hỏi dồn: bản dài **5 phút**, bản ngắn khoảng **55 giây**, giọng `ngoc_huyen`, nhạc `to_mo`, không phụ đề. Người dùng nói 10 phút thì `target: 600`. Chỉ xin một bản thì làm một bản. Có tên kênh thì đặt `watermark`.

## Quy trình

Chạy từ gốc repo, gọi tắt `NQ` cho `.venv\Scripts\python.exe -X utf8 .claude\skills\video-nguoi-que\scripts\nguoi_que.py`.

1. **Tìm chuyện, kiểm sự thật.** Đọc `references/kich-ban.md`. Đổi chủ đề thành một nghịch lý, tra nguồn cho mọi tên, năm, con số, ghi vào `nguon.md`. Không có nguồn thì không nói con số.
2. **Viết lời bản dài**, rồi **viết riêng lời bản ngắn** (không cắt từ bản dài). Đọc lại một lượt, câu nào không vẽ được hoặc nghe như bài văn mẫu thì viết lại.
3. **Dàn cảnh** thành `workspace/<chu-de>/dai.json` và `ngan.json`. Đọc `references/storyboard.md`, xem `assets/example/` để bắt chước cách dàn. Chạy `NQ ten` lấy danh sách tên hợp lệ.
4. **`NQ kiem <file>`**: sửa hết dòng `LỖI`, xem từng `lưu ý`. Chỉnh thời lượng ở bước này, khi mới chỉ có lời.
5. **`NQ anh <file>`**: mở **mọi** `duyet-*.jpg` bằng Read, nhìn từng cảnh theo bảng dưới. Sửa rồi chụp lại riêng cảnh đó: `--chon 3,7-9`.
6. **`NQ nghe <file>`**: Whisper bắt chữ Piper đọc sai. Chạy khi máy không đang xuất video.
7. **`NQ xuat <file>`** cho từng bản, chạy nền. Trên máy có GPU khoảng 25-45 khung/giây: bản ngắn dưới 1 phút, bản 5 phút khoảng 4-6 phút. Sửa vài cảnh rồi xuất lại thì chỉ dựng cảnh đã đổi. `--nhap` cho bản 720p xem nhanh.
8. **Kiểm file cuối** (mục cuối), rồi giao.

Mẹo: 90-200 cảnh thì viết storyboard bằng một file Python nhỏ sinh JSON, dễ sửa hàng loạt hơn gõ JSON tay.

## Nhìn ảnh duyệt

Mỗi cảnh có ba khung: đầu, giữa, cuối. Ảnh mờ ở mép cảnh là hiệu ứng chuyển, không phải lỗi. Với từng cảnh hỏi:

- Che lời đi, nhìn hình có đoán được ý không? Không thì đổi hình.
- Mặt nhân vật có bị chữ hoặc đồ vật đè lên không?
- Chữ cần đọc có đọc được và nằm trọn trong khung không?
- Ba khung có khác nhau không? Giống hệt là cảnh chết: thêm `acts` hoặc một đồ vật có `t0`.
- Nét mặt có khớp câu nói không?
- Lướt cả tờ: có 3 cảnh liền cùng bối cảnh và cỡ cảnh không?

## Điều dễ sai

- **Bản ngắn phải có tiếng và chuyển động từ khung đầu**, câu móc dưới 6 giây. Không lời chào, không tiêu đề mở màn.
- **Khung dọc rất hẹp.** Cảnh `trung` chỉ thấy khoảng 1,2 mét ngang. Vật phụ để trên đầu, hoặc cho `id` vào `cam.on`.
- `keep` mà không đổi `cam` thì cắt trông như giật hình.
- Biển hiệu, bảng số viết tiếng Việt có dấu, ngắn dưới 4 chữ.
- Chữ sau `@` phải có đúng trong `say` của cảnh đó.
- Người thật thì vẽ kiểu hoạt hình chung chung, đừng gán lời họ không nói.

## Kiểm file cuối

`xuat` chỉ xong khi in dòng `XONG`. Trước khi báo người dùng:

- `ffprobe`: đúng cỡ khung, 30 fps, hai luồng dài bằng nhau.
- `ffmpeg -i <file> -af ebur128 -f null -`: khoảng -14 LUFS.
- Trích vài khung ở câu móc, giữa và cuối, nhìn lại bằng mắt.

Báo cáo gồm: đường dẫn hai file, thời lượng, nguồn của các số liệu chính, và điều gì chưa kiểm được (bạn không nghe được bằng tai, nên giọng và nhạc cần người dùng nghe thử).

## Cấu trúc

- `scripts/nguoi_que.py` lệnh chính; `scripts/am_thanh.py` tiếng động và nhạc; `scripts/nghe.py` soát phát âm.
- `assets/engine/` bộ dựng hình WebGL2 (không cần mạng): `chars.js` nhân vật, `sets.js` bối cảnh và đồ vật, `stage.js` máy quay và diễn xuất.
- `references/`: `kich-ban.md`, `storyboard.md`, `am-thanh-giong.md`, `phan-tich-video-mau.md`.

Thêm bối cảnh, đồ vật mới thì thêm một mục vào `SETS` hoặc `PROPS` trong `sets.js`; lệnh `ten` tự thấy. Sửa engine thì mọi cảnh sẽ dựng lại ở lần xuất sau.
