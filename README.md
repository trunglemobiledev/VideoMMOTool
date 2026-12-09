# VideoMMO Studio

Tool web chạy trên máy: **nhập link YouTube → tách dữ liệu (metadata, chương, transcript có mốc thời gian, âm thanh) → dò cảnh & cắt khung hình (xóa phụ đề cứng/watermark) → làm lại đồ họa → lồng tiếng mới bằng OmniVoice → xuất MP4**.

Công thức format video và quy trình chi tiết: [.claude/skills/video-remake-truyen-dan-gian/SKILL.md](.claude/skills/video-remake-truyen-dan-gian/SKILL.md)

## Chạy

```powershell
./run.ps1
```
Lần đầu sẽ tạo `.venv`, cài PyTorch (CPU) + OmniVoice + yt-dlp… rồi mở http://127.0.0.1:8780.
Cần `ffmpeg` trong PATH (`winget install Gyan.FFmpeg`).

Trang mặc định là giao diện **Studio** (`app/studio/`): 5 bước Dữ liệu → Đồ họa → Giọng đọc → **Biên tập** (trình biên tập video trên timeline: xem thử, tách/gộp/kéo mép cảnh, hoàn tác, chuyển động từng cảnh, phụ đề, nhạc nền) → Xuất video.
Giao diện đầu tiên (`app/static/`, 4 tab như bảng dưới) vẫn mở được tại http://127.0.0.1:8780/classic/.

## 4 bước trong giao diện

| Tab | Việc làm | Kết quả trong `workspace/<dự án>/` |
|---|---|---|
| 1 · Dữ liệu | **Phân tích AI** (truyện, nhân vật, nhịp, sửa kịch bản, prompt cảnh, gợi ý giọng) · Tải video + phụ đề (không có phụ đề → Whisper), tách câu, dò cảnh (bắt cả chuyển cảnh mờ dần), trích khung giữa cảnh, xóa chữ cứng, gom cảnh giống nhau | `source/` (video, audio.wav, transcript.txt/.srt, meta.json), `frames/`, `clean/` |
| 2 · Đồ họa | Vẽ lại từng cảnh: bộ lọc OpenCV (miễn phí) hoặc Gemini / OpenAI-compatible (cần API key); thay ảnh riêng từng cảnh | `styled/` |
| 3 · Giọng đọc | Thiết kế giọng / giọng mẫu của bạn → nghe thử → **chốt giọng** → sửa kịch bản → lồng tiếng từng câu (có cache) | `voice/seg_*.wav`, `voice/narration.wav` |
| 4 · Xuất video | Ken Burns, crossfade, phụ đề mới, watermark, nhạc nền tự hạ khi có lời; xem trước 45 s hoặc xuất đầy đủ | `output/final.mp4`, `subtitles.srt`, `script.txt`, `youtube.txt` |

Hình ảnh tự co giãn theo lời đọc mới: mỗi câu được đặt lên dòng thời gian mới và toàn bộ cảnh được "uốn" theo các mốc câu, nên hình luôn khớp lời dù giọng mới nhanh/chậm hơn bản gốc.

## Phân tích bằng AI (OpenCode Go)

Nhập key trong **Cài đặt → AI phân tích** (hoặc biến môi trường `OPENCODE_API_KEY`), bấm **Kiểm tra kết nối**.
Mặc định: Base URL `https://opencode.ai/inference/go/openai/v1`, model `deepseek-v4.1-flash` — đổi được sang bất kỳ API chat OpenAI-compatible nào.
Với DeepSeek trên OpenCode Go, chủ workspace cần bật **Settings › Privacy › Regions → Global**, nếu không sẽ bị lỗi 403.

Chạy tự động sau bước tách dữ liệu (tắt được), hoặc bấm ở tab Dữ liệu. AI làm 4 việc:
1. **Truyện**: tóm tắt, thể loại, nhân vật + bối cảnh kèm ngoại hình cố định (tiếng Anh), 6–10 nhịp truyện với tên chương mới, vì sao mở bài giữ chân người xem, gợi ý làm lại, 3 tiêu đề + mô tả + tags mới.
2. **Kịch bản**: sửa lỗi nhận dạng giọng nói và dấu câu từng câu (lô 40 câu, chạy song song), đánh dấu câu nào là lời thoại của ai. Câu AI viết lệch nghĩa quá nhiều sẽ bị bỏ qua; câu bạn đã tự sửa không bị ghi đè.
3. **Prompt cảnh**: một mô tả tiếng Anh cho mỗi cảnh (AI xem cả khung hình), dùng ngoại hình nhân vật thống nhất → tab Đồ họa dùng khi vẽ lại bằng Gemini/OpenAI.
4. **Giọng**: gợi ý giới tính/tuổi/cao độ/tốc độ OmniVoice cho người kể (chỉ áp dụng khi chưa chốt giọng).

Khi xuất video: lời thoại nhân vật hiện chữ vàng, và có thêm `output/youtube.txt` (tiêu đề, mô tả, chương đã dời mốc theo nhịp đọc mới, tags).
Mỗi lần chạy hiển thị số token và phần hạn mức Go đã dùng.

## Cảnh HTML: hoạt hình code bằng HTML/CSS/SVG → video

Mở **http://127.0.0.1:8780/hv/** (hoặc nút **🎬 Cảnh HTML** ở giao diện `/classic`). Đây là cách làm hình giống video gốc: hình phẳng kiểu vector được vẽ bằng code, không cần AI vẽ ảnh.

- **Nhân vật** được vẽ bằng SVG từ vài thông số: giới, tuổi, tóc, áo, màu và phụ kiện (râu, kính, hồn ma…). Có 10 nét mặt, chớp mắt, mấp máy môi khi người đó nói, tay hai khớp (che mặt, vái, chỉ, vẫy…) và các hành động: đi vào/ra, run, giật mình, cúi, gật đầu, lơ lửng.
- **Bối cảnh** là 15 mẫu SVG (nhà cổ có bàn thờ/bộ ván, đường làng, ruộng, sông, rừng, nghĩa địa, đình chùa, sân khấu, bếp, viện…), mỗi mẫu đổi được giờ (ngày/hoàng hôn/đêm/giông) và đồ vật. AI cũng có thể **tự code SVG** bối cảnh riêng; SVG được lọc bỏ script và liên kết ngoài.
- **Máy quay** (đẩy vào, kéo ra, lia, cận mặt, rung) và **hiệu ứng** (đêm, đèn dầu, khói nhang, sương, mưa, sét, chập chờn, hồi tưởng sepia, đỏ rùng rợn…).
- **Phụ đề** chữ trắng viền đen; lời thoại chữ vàng kèm nhãn tên người nói đặt trên đầu nhân vật. Có thêm thẻ tên chương "PHẦN n" và watermark.
- **Dàn cảnh**: có 2 cách.
  - *Tự động*: theo từ khóa trong lời kể (bàn thờ → nhà, sân khấu → sân khấu, khóc → nét mặt khóc, nhang → khói…). Không cần key.
  - *AI dàn cảnh*: cần OpenCode Go key và đã chạy Phân tích AI. AI thiết kế nhân vật/bối cảnh, rồi xem khung gốc + lời kể của từng cảnh để chọn bối cảnh, ai đứng đâu, nét mặt, máy quay và hiệu ứng.
  - Sau đó sửa tay từng cảnh ở tab **Cảnh**; mọi thay đổi được lưu ngay.
- **Xuất**: Chrome/Edge chạy ngầm chụp từng khung hình (trình phát là hàm thuần của thời gian `HV.seek(t)`), 4–6 trình duyệt chạy song song, rồi ffmpeg ghép kèm lời đọc + nhạc nền (tự hạ nhạc khi có lời).
  - Trên máy này: 45 giây 720p mất 15 giây (~85 khung/giây).
  - Chọn **Engine xuất: HTML** ở đầu trang để nút Xuất video ở Studio cũng dùng cảnh HTML.
  - Cần Chrome hoặc Edge đã cài (`playwright` dùng trình duyệt của máy, không tải thêm).

File: `app/hv/` (chars.js, sets.js, player.js, trang chỉnh `index.html`), `app/pipeline/hv_plan.py` (dàn cảnh), `app/pipeline/hv_render.py` (xuất), `app/hv_api.py` (API). Dữ liệu dàn cảnh lưu ở `project.json → hv`, SVG do AI vẽ ở `hv/sets/`.

## OmniVoice

- Model mặc định `k2-fsa/OmniVoice` (~3,3 GB, tải tự động lần đầu). Đổi sang bản fine-tune tiếng Việt trong **Cài đặt** nếu muốn.
- Trên máy này (CPU Core Ultra 7, GPU 2 GB) chạy bằng CPU: đo được **RTF ≈ 2,1 (16 bước) – 3,0 (32 bước)**, tức 1 phút lời đọc mất 2–3 phút. Video 23 phút ≈ 50–70 phút.
- Muốn nhanh hơn: chạy worker trên máy có GPU (hoặc Google Colab):
  ```bash
  pip install omnivoice fastapi uvicorn soundfile
  python app/omnivoice_server.py --port 8001
  # mở cổng ra ngoài, ví dụ: cloudflared tunnel --url http://localhost:8001
  ```
  rồi dán URL vào **Cài đặt → OmniVoice URL**.
- GPU NVIDIA ≥ 6 GB trên chính máy này: cài lại torch bản CUDA (`--index-url https://download.pytorch.org/whl/cu126`) và chọn thiết bị `cuda`.

## Vẽ lại bằng AI

Nhập API key trong **Cài đặt** (lưu ở `settings.json`, không gửi đi đâu ngoài nhà cung cấp bạn chọn).
- Gemini: model mặc định `gemini-2.5-flash-image`.
- OpenAI-compatible: `gpt-image-1` qua `/images/edits` (giữ bố cục) hoặc `/images/generations`.
"Gộp cảnh giống nhau" chỉ gộp các cảnh gần như trùng khung (so khác biệt từng ô nhỏ, nên một nhân vật bước vào cũng đủ tách cảnh). Video mẫu: 276 cảnh → 251 ảnh cần vẽ, vì nhân vật đổi liên tục trên cùng một phông nền.

## Lưu ý

Tool chỉ xử lý kỹ thuật. Đăng lại truyện, hình, giọng hay nhạc của kênh khác — kể cả đã đổi hình, đổi giọng — vẫn có thể bị YouTube xử lý vì "nội dung dùng lại" hoặc khiếu nại bản quyền. Dùng cho nội dung của bạn hoặc đã được phép, và không clone giọng người khác khi chưa được đồng ý.
