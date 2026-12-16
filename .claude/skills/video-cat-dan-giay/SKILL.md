---
name: video-cat-dan-giay
description: Làm video kể chuyện ngắn kiểu "cắt dán giấy" (paper collage + chữ nhảy theo lời đọc) từ ý tưởng tới file MP4 - nền giấy xanh, nhãn giấy xé vàng/đỏ/kem chữ in hoa đậm, ảnh người và đồ vật cắt viền trắng kiểu in báo cũ, vé số, điện thoại, đồng hồ, chia "HỒI 01, 02…", chuyển cảnh xé giấy, kèm lời đọc và tiếng động. Dùng skill này khi người dùng muốn làm video kiểu tình huống giả định "nếu là bạn, bạn sẽ làm gì?", video giải thích/kể chuyện bằng chữ động và hình cắt dán, video Shorts/TikTok/Reels dạng collage giấy, khi họ đưa một video mẫu kiểu này và nói "làm video giống vậy", hoặc khi cần viết kịch bản, storyboard, prompt ảnh cho thể loại này. Không dùng cho truyện kể dài bằng hoạt hình 2D (skill video-remake-truyen-dan-gian) hay sửa code app VideoMMO (skill videommo-app-dev).
---

# Video cắt dán giấy

Thể loại này là một câu chuyện 30–120 giây kể ở ngôi thứ hai ("bạn"), mỗi câu đọc lên thì vài chữ then chốt **đập xuống màn hình** dưới dạng nhãn giấy xé, kèm một hai hình cắt dán. Người xem theo được cả khi tắt tiếng. Skill này đúc kết từ việc đo một video mẫu 90 giây (số liệu trong `references/kich-ban.md`) và đi kèm một bộ dựng hình: bạn viết một file `storyboard.json`, script dựng nó thành MP4 bằng Chrome + ffmpeg.

Video là thứ để **xem**, nên phần quyết định chất lượng là vòng lặp *dựng ảnh thử → nhìn → sửa*. Đừng xuất video khi chưa tự xem ảnh thử của mọi cảnh.

## Quy trình

1. **Chốt đề bài.** Cần biết: chủ đề hoặc câu chuyện, thời lượng, khung ngang 16:9 hay dọc 9:16, có lời đọc không. Thiếu thì tự chọn rồi nói rõ: 60–90 giây, ngang (dọc nếu họ nhắc Shorts/TikTok/Reels), có lời đọc. Giọng đọc và lối viết thì không hỏi: dùng mặc định của skill (mục "Mặc định của skill"). Chỉ hỏi lại khi không có cả chủ đề.
2. **Viết lời đọc** theo `references/kich-ban.md`: lối viết mặc định ở đầu file, rồi công thức các hồi (móc câu → các hồi → câu hỏi đổi vai). Viết truyện mới; video mẫu chỉ là nơi học cấu trúc, không chép lại tình tiết của nó.
3. **Dàn cảnh** thành `storyboard.json`: mỗi câu đọc là một cảnh, mỗi cụm từ quan trọng là một nhãn gắn `cue`. Đọc `references/storyboard.md` trước khi viết; chép `assets/example/storyboard.json` làm khung. Chạy `check` ngay sau đó: nó in tổng thời lượng và thời điểm từng phần tử, nên chỉnh câu chữ cho đúng độ dài ở bước này, trước khi dựng hình.
4. **Hình ảnh**: xem `references/hinh-anh.md`. Có chủ đề là **chủ động lấy ảnh thật**, không chờ được đưa: ảnh người dùng gửi thì `images.py scan` rồi dán nhãn; không thì liệt kê ảnh cần (`images.py needs`), tìm trên mạng với giấy phép dùng được (`images.py search`), nhìn tờ ứng viên và `pick`. Mỗi cảnh nên có ít nhất một ảnh thật (đồ vật, bối cảnh); nhân vật chính thì dùng ảnh tạo hoặc `figure`. Tấm nào tìm không ra thì dùng đồ vẽ sẵn thế chỗ, ghi prompt vào `img/PROMPTS.md` và xin người dùng đúng tấm đó. Cuối cùng `images.py assets` đưa nhãn vào storyboard và viết `img/NGUON-ANH.md` (ghi công tác giả). Người dùng dặn không tải gì thì bỏ phần tìm trên mạng.
5. **Dựng ảnh thử và nhìn**: chạy `stills`, mở các file `sheet_*.jpg` bằng Read, sửa storyboard, lặp lại tới khi sạch (mục "Nhìn ảnh thử" bên dưới).
6. **Xuất**: `render --preview` để nghe/xem nhịp, rồi `render` bản cuối.
7. **Báo lại** cho người dùng: đường dẫn file, thời lượng, những gì còn thiếu (chưa có lời đọc, ảnh nào đang là hình thế chỗ), ảnh nào lấy từ mạng và phần ghi công cần dán vào mô tả video (từ `img/NGUON-ANH.md`), và đề nghị bước tiếp.

Mỗi video một thư mục trong dự án, ví dụ `workspace/<ten-video>/` chứa `storyboard.json`, `img/` (ảnh gốc, `nhan.json` là nhãn của chúng), `video.mp4`. Script tự tạo `.build/` bên cạnh (xóa được).

## Mặc định của skill

Hai thứ làm người xem nhận ra kênh là **giọng đọc** và **lối viết**. Cả hai lấy từ video ví dụ 42 giây và giữ nguyên cho mọi video:

- **Giọng đọc**: file `assets/voice/giong-mac-dinh.wav` (giọng nam trẻ do máy tạo ra, không phải người thật), tốc độ 1,12. Script tự dùng nó khi storyboard không ghi `voice.instruct` hay `voice.ref_audio`, nên storyboard thường ngày chỉ cần `"voice": { "speed": 1.12 }`.
- **Lối viết**: mục "Lối viết mặc định" trong `references/kich-ban.md`, có nguyên bài mẫu và các nét của nó.

Chỉ đổi khi người dùng yêu cầu, và đổi đúng thứ họ yêu cầu: "giọng nữ" thì thêm `voice.instruct` cho video đó, "kể hài hơn" thì đổi giọng văn của video đó; những thứ họ không nhắc vẫn theo mặc định. Khi họ nói rõ là đổi **từ nay về sau**, sửa luôn mặc định trong skill: thay `giong-mac-dinh.wav` kèm `giong-mac-dinh.txt` (lời đúng từng chữ trong file tiếng), hoặc viết lại mục lối viết. Trong báo cáo cuối, nói thứ nào đã làm khác mặc định.

## Lệnh

Chạy bằng Python của dự án, luôn kèm `-X utf8` (thiếu thì Windows làm hỏng tiếng Việt). Trong một worktree, `.venv` nằm ở checkout chính (dòng đầu của `git worktree list`).

```bash
PY=<repo>/.venv/Scripts/python.exe
C=.claude/skills/video-cat-dan-giay/scripts/collage.py

$PY -X utf8 $C check   workspace/ten/storyboard.json     # bảng thời gian + lỗi, không dựng hình
$PY -X utf8 $C stills  workspace/ten/storyboard.json     # mỗi cảnh một ảnh → .build/stills/sheet_*.jpg + cảnh báo bố cục
$PY -X utf8 $C stills  workspace/ten/storyboard.json --times 3.4,3.6,7.1   # soi giữa chuyển cảnh / giữa hiệu ứng → .build/stills_times/
$PY -X utf8 $C render  workspace/ten/storyboard.json --preview             # bản nháp 15 khung/giây → preview.mp4
$PY -X utf8 $C render  workspace/ten/storyboard.json --scale 1.5           # bản cuối nét gấp rưỡi: 1920x1080 (khung dọc: 1080x1920) → video.mp4
$PY -X utf8 $C preview workspace/ten/storyboard.json     # .build/preview.html có thanh tua, mở bằng Chrome
```

Tùy chọn hay dùng: `--no-voice` (không lời đọc, thời lượng ước theo 4,6 âm tiết/giây; dùng được với mọi lệnh), `--music nhac.mp3 --music-volume 0.16` (nhạc tự hạ khi có lời), `--from 10 --to 25` (chỉ dựng một đoạn), `--out file.mp4`. 43 giây video dựng mất khoảng 15 giây ở 720p, khoảng 1 phút ở 1080p. Dòng "Xong:" cuối cùng in kích thước thật đo từ file; báo cho người dùng con số đó.

Cần có: `ffmpeg` trong PATH, Chrome hoặc Edge, các gói `playwright numpy pillow soundfile opencv-python` (đều có trong `.venv` của VideoMMO).

## Lời đọc

Có ba cách, khai báo ở khóa `voice` của storyboard (chi tiết trong `references/storyboard.md`):

- **OmniVoice của app** (mặc định): script gọi `app/pipeline/voice.py` và đọc mọi câu bằng giọng mặc định của skill (`assets/voice/giong-mac-dinh.wav`). Có `voice.instruct` hoặc `voice.ref_audio` thì dùng giọng đó thay. Trên CPU mất khoảng 2–3 lần thời lượng lời đọc.
- **File có sẵn**: `"voice": {"files": "voice"}` và mỗi cảnh một file `voice/<id cảnh>.wav` (ghi âm thật hoặc TTS khác).
- **Không lời**: `--no-voice` (hoặc ghi cố định `"voice": false` trong storyboard). Vẫn có tiếng động và nhạc. Mỗi cảnh vẫn cần `say`: không ai đọc nó lên, nhưng nó quyết định độ dài cảnh và thời điểm của `cue`. Người xem chỉ còn chữ trên hình, nên nhãn của mỗi cảnh phải tự kể được ý của câu đó: đọc riêng các nhãn theo thứ tự mà vẫn hiểu chuyện là đạt.

Script **không tự tải** mô hình OmniVoice (~3,3 GB). Nếu máy chưa có, nó báo "KHÔNG CÓ LỜI ĐỌC" và dựng bản không lời. Khi đó hỏi người dùng; họ đồng ý thì chạy lại với `--allow-download`. Lý do: tải vài GB và chiếm đĩa là việc người dùng phải được quyết.

Sau khi có giọng thật, thời lượng từng cảnh đổi theo giọng, nên chạy lại `stills` một lần trước khi xuất bản cuối.

Giọng máy thỉnh thoảng nuốt một chữ, hay gặp nhất ở con số ("hai trăm triệu" thành "hai triệu"). Bạn không nghe được, nên hãy kiểm tra bằng cách chép lại lời: chạy nhận dạng giọng nói (Whisper trong `.venv`) trên từng file ở `.build/voice.json` và so với `say`. Câu nào sai thì xóa file wav của câu đó rồi chạy lại lệnh `voice`; chỉ câu đó được đọc lại, và lần đọc mới thường khác lần trước. Âm gần giống (ch/tr, r/d) bị chép lệch thì nhiều khả năng do máy chép, cứ nói với người dùng để họ nghe lại chỗ đó.

## Nhìn ảnh thử

`stills` chụp mỗi cảnh ở khung cuối (khi mọi thứ đã vào chỗ) và in mục "CẦN XEM LẠI". Sửa hết cảnh báo, rồi tự nhìn từng cảnh với các câu hỏi sau, vì máy không bắt được những lỗi này:

- **Đọc được trong 1 giây không?** Mỗi cảnh một ý lớn: đúng một nhãn `xl`/`xxl`, còn lại nhỏ hơn hẳn. Hai nhãn to ngang nhau là người xem không biết nhìn đâu.
- **Chữ có che mặt người hoặc che con số không?** Nhãn đè mép hình là đẹp (đó là chất cắt dán), đè giữa mặt là lỗi.
- **Có khoảng trống chết không?** Một nửa khung trống thì kéo hình to ra hoặc dời nhãn; khung kín đặc thì bỏ bớt, tối đa 3–4 nhãn và 1–2 hình mỗi cảnh.
- **Màu có đúng vai không?** Vàng = bối cảnh/câu dẫn, đỏ = con số hoặc cú sốc, kem = trung tính, đen chữ vàng = câu hỏi/nhấn. Dùng đều tay thì người xem tự học được "đỏ là chỗ quan trọng".
- **Có ô sọc đỏ "thiếu ảnh" không?** Nghĩa là storyboard gọi một ảnh chưa có.

Sau đó soi vài điểm giữa chuyển động bằng `--times` (ngay sau mỗi `enter`, và lúc một nhãn `xl` đập xuống) để chắc chuyển cảnh không lộ khung trống. Ảnh soi nằm riêng ở `.build/stills_times/`, không đụng tới ảnh từng cảnh.

## Nguyên tắc dàn hình

- **Chữ đi theo lời.** Gắn `cue` là đúng cụm từ trong câu đọc; script tự tính thời điểm theo vị trí cụm từ đó trong câu, nên đổi giọng hay đổi tốc độ vẫn khớp. Cứ khoảng 1–1,5 giây nên có một thứ mới xuất hiện; dòng `↳` dưới mỗi cảnh trong `check` cho thấy nhịp đó.
- **Khung không bao giờ trống.** Mỗi cảnh có một hình hoặc đạo cụ có mặt ngay từ đầu (`at` 0–0.12), các nhãn mới theo `cue`. Nhất là cảnh vào bằng `swipe`/`push`/`zip`: cảnh mới lộ ra từ giữa chuyển cảnh, thứ gì vào sau 0,2 giây là người xem thấy nền trơn. Script cảnh báo khi đầu cảnh trống hoặc quá 2,6 giây không có gì mới.
- **Góc trên trái thuộc về nhãn hồi** trong 6 giây đầu mỗi hồi; đừng đặt nhãn vào vùng `x` < 24, `y` < 10 ở các cảnh đó.
- **Nhãn là 1–4 từ nhấc ra từ câu đọc**, không phải phụ đề. Con số viết bằng số kèm đơn vị (`10 TỶ`, `+5.000đ`, `08:12`). Tin nhắn, ghi chú thì đặt trong `phone`/`paper` và viết chữ thường (`font: "plain"`) cho ra chất "màn hình".
- **Một đạo cụ xuyên suốt** (tờ vé, cái điện thoại, tờ hóa đơn) xuất hiện lại ở nhiều cảnh và dùng làm vật quét ngang màn hình khi `enter: "swipe"`. Nó là sợi chỉ hình ảnh của câu chuyện.
- **Chuyển cảnh có nghĩa**: `zip` (xé giấy) mở một hồi mới; `swipe` cho cú nhảy lớn về thời gian/địa điểm; `push` khi vẫn ở cùng chỗ nhưng đổi góc; `cut` giữa các câu trong cùng một nhịp. Dùng một kiểu cho mọi chỗ thì mất tác dụng.
- **Người đứng ở góc dưới**, cắt ngang ngực, quay mặt vào giữa khung (`flip`). Điện thoại để to, tràn mép dưới. Nhãn nghiêng nhẹ khác chiều nhau (`rot` từ -5 tới 5).
- **Khung dọc** (`"size": [720, 1280]`): xếp theo chiều dọc (nhãn dẫn ở trên, con số lớn ở 1/3 trên, hình ở giữa, câu hỏi ở dưới). TikTok/Reels/Shorts phủ giao diện lên video: tên kênh và chú thích ở khoảng 18% đáy, cột nút bên phải, thanh tìm kiếm ở đỉnh. Giữ chữ cần đọc trong vùng `x` 6–86, `y` 9–80; hình thì cứ tràn mép. Số liệu riêng cho khung dọc ở cuối `references/storyboard.md`.

## Tài liệu kèm theo

| File | Đọc khi |
|---|---|
| `references/kich-ban.md` | viết lời đọc: lối viết mặc định kèm bài mẫu, cấu trúc các hồi, nhịp, số đo, khuôn điền chỗ trống |
| `references/storyboard.md` | viết hoặc sửa `storyboard.json`: mọi loại phần tử, cú pháp thời gian, chuyển cảnh, máy quay, giọng đọc, công thức bố cục |
| `references/hinh-anh.md` | cần ảnh người/đồ vật/bối cảnh: tìm ảnh trên mạng và dán nhãn bằng `images.py`, quy tắc ảnh người, prompt tạo ảnh, cắt sticker bằng `cutout.py` |
| `assets/example/storyboard.json` | cần một ví dụ chạy được (12 cảnh, 42 giây, không cần ảnh ngoài) |
| `assets/voice/giong-mac-dinh.wav` + `.txt` | giọng đọc mặc định và lời của nó; chỉ thay khi người dùng muốn đổi giọng cho mọi video về sau |
| `assets/engine/` | trình phát HTML (`stage.js`); chỉ sửa khi phải thêm loại phần tử hoặc hiệu ứng mới |

## Trước khi giao

- Truyện, hình, giọng là của người dùng, tạo mới, hoặc ảnh mạng có giấy phép cho phép (do `images.py` lọc, kèm ghi công). Không chép truyện/hình của kênh khác, không clone giọng người thật khi chưa được đồng ý, nhạc phải có giấy phép.
- Nói thật những gì chưa xong: bản không lời, hình người đang là hình giấy thế chỗ, ảnh nào cắt nền chưa sạch.
- Công cụ tạo ảnh có tính phí (Figma AI, Weave…) chỉ dùng sau khi người dùng đồng ý.
