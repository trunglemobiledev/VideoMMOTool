# VideoMMO Studio

**VideoMMO Studio** là tool web chạy trên máy cá nhân, dùng để **làm lại video truyện kể** dạng hoạt hình 2D có giọng đọc (truyện dân gian, tâm linh, kiểu kênh truyện audio 20–25 phút).

Dán một link YouTube, tool tự tách lời kể, cảnh và khung hình. Sau đó bạn làm hình mới, lồng giọng đọc mới bằng **OmniVoice**, chỉnh trên timeline rồi xuất ra MP4 kèm phụ đề và bộ thông tin đăng YouTube.

```
Link YouTube → tách dữ liệu → phân tích AI → làm hình mới → lồng tiếng OmniVoice → biên tập → xuất MP4
```

Giao diện và tài liệu bằng tiếng Việt. Không cần build, không cần tài khoản đám mây. Mọi dữ liệu nằm trong thư mục `workspace/` trên máy.

Công thức format video và quy trình remake chi tiết: [SKILL.md](.claude/skills/video-remake-truyen-dan-gian/SKILL.md).

Hoặc dán **truyện chữ** để ra thẳng video thành phẩm:

```
Truyện chữ → AI chia cảnh & gán lời thoại → cảnh HTML động + nhân vật → (lồng tiếng) → MP4 có bong bóng thoại
```

Hoặc làm video ngắn kiểu **cắt dán giấy** (chữ đập xuống theo lời đọc, hình cắt dán) ở tab "Cắt dán giấy" trên trang chủ:

```
Ý tưởng hoặc lời đọc → storyboard (AI viết, hoặc tự dàn mỗi câu một cảnh) → xem thử ngay trên web → kiểm tra bố cục → (lồng tiếng) → MP4 ngang hoặc dọc
```

Tab này dùng chung động cơ với skill [video-cat-dan-giay](.claude/skills/video-cat-dan-giay/SKILL.md): trang web chỉ là giao diện cho `scripts/collage.py` của skill, nên cần giữ thư mục skill đó.

Hướng dẫn phát triển chính tool (kiến trúc, cách thêm tính năng, kiểm thử): [videommo-app-dev](.claude/skills/videommo-app-dev/SKILL.md).

## Tính năng chính

- **Truyện chữ → video**
  - Dán truyện hoặc mở file `.txt`. Lời trong ngoặc kép hoặc sau gạch đầu dòng được nhận là lời thoại; AI xác định ai nói câu nào.
  - Mỗi cảnh 1–3 câu. Bối cảnh do AI viết code SVG có chuyển động; người nói luôn có mặt trong cảnh.
  - Lời thoại hiện thành bong bóng cạnh nhân vật, khung thoại có tên, hoặc phụ đề.
  - Ba chế độ giọng: đọc lời kể và để thoại hiện chữ; đọc tất cả; hoặc không đọc mà chỉ hiện chữ theo tốc độ đọc.
  - Dịch sang tiếng Thái hoặc tiếng Anh bằng AI DeepSeek.

- **Tách dữ liệu từ YouTube**
  - Tải video, metadata và chương bằng yt-dlp.
  - Lấy phụ đề có sẵn; nếu video không có phụ đề thì nhận dạng giọng nói bằng Whisper.
  - Tách lời kể thành câu có mốc thời gian.
  - Dò điểm chuyển cảnh, kể cả cảnh mờ dần, rồi trích khung hình chính của mỗi cảnh.
  - Xóa phụ đề cứng và watermark trên khung hình.
- **Phân tích bằng AI** (OpenCode Go hoặc bất kỳ API chat chuẩn OpenAI):
  - tóm tắt truyện; nhân vật và bối cảnh, mỗi thứ có ngoại hình cố định;
  - nhịp truyện, tên chương mới;
  - sửa lỗi nhận dạng giọng nói trong kịch bản và đánh dấu lời thoại của từng nhân vật;
  - mô tả tiếng Anh cho từng cảnh, dùng làm prompt vẽ;
  - gợi ý giọng kể;
  - tiêu đề, mô tả và tags YouTube mới.
- **Làm hình mới**, có hai cách:
  1. **Vẽ lại ảnh từng cảnh**: bộ lọc OpenCV (miễn phí, chạy offline) hoặc AI vẽ ảnh (Gemini, OpenAI-compatible).
  - Với Cảnh HTML, chế độ mặc định **Chỉ lời kể** cho hình khác hẳn video gốc: AI chia cảnh lại, tự thiết kế nhân vật và bối cảnh, không xem hình gốc. Có thể chuyển sang **Bố cục video gốc** để vẽ sát bố cục cũ.
  2. **Cảnh HTML**: dựng lại cảnh bằng code HTML/CSS/SVG. Nhân vật và bối cảnh được vẽ từ thông số, có máy quay và hiệu ứng, và được dàn cảnh tự động hoặc bằng AI. Cách này gần nhất với kiểu hình vector phẳng của video gốc, và nhân vật giữ nguyên ở mọi cảnh.
- **Lồng tiếng bằng OmniVoice**
  - Tạo giọng mới theo giới tính/tuổi/cao độ, hoặc dùng giọng mẫu của bạn.
  - Nghe thử rồi chốt giọng, để mọi câu đọc cùng một giọng.
  - Sửa câu nào thì chỉ đọc lại câu đó.
  - Hình tự co giãn theo nhịp giọng đọc mới.
- **Trình biên tập video trên timeline**
  - Xem thử đúng như bản xuất.
  - 4 lớp: hình, phụ đề, giọng đọc, nhạc nền.
  - Tách/gộp/xóa/kéo mép cảnh, hoàn tác.
  - Chọn chuyển động cho từng cảnh, kéo thả ảnh thay hình, sửa câu ngay trên timeline.
- **Xuất video**
  - MP4 1080p/720p với chuyển động Ken Burns, chuyển cảnh mờ chồng và phụ đề mới (lời thoại chữ vàng).
  - Watermark, nhạc nền tự nhỏ lại khi có lời đọc.
  - Xem thử 45 giây trước khi xuất bản đầy đủ.
  - Kèm `subtitles.srt`, `script.txt` và `youtube.txt` (tiêu đề, mô tả, chương đã dời mốc theo giọng mới, tags).

## Giao diện

| Địa chỉ | Giao diện | Dùng để |
|---|---|---|
| http://127.0.0.1:8780/ | **Studio** (`app/studio/`) | Giao diện chính: 5 bước Dữ liệu → Đồ họa → Giọng đọc → Biên tập → Xuất video |
| http://127.0.0.1:8780/hv/ | **Cảnh HTML** (`app/hv/`) | Dựng cảnh bằng code: nhân vật, bối cảnh, máy quay, hiệu ứng, xuất video từ cảnh HTML |
| http://127.0.0.1:8780/classic/ | Giao diện đầu tiên (`app/static/`) | 4 tab gọn, có nút sang Cảnh HTML |

Cả ba giao diện dùng chung một server và một kho dự án, nên có thể chuyển qua lại giữa chúng.

## Cài đặt và chạy

Cần có:
- Windows + PowerShell, Python 3.11;
- `ffmpeg` trong PATH (`winget install Gyan.FFmpeg`);
- Chrome hoặc Edge, nếu dùng Cảnh HTML.

```powershell
./run.ps1
```

Lần chạy đầu sẽ:
- tạo `.venv`;
- cài PyTorch bản CPU, OmniVoice, yt-dlp, FastAPI, OpenCV, Playwright… theo `requirements.txt`;
- mở http://127.0.0.1:8780.

Đổi cổng bằng `./run.ps1 --port 9000`.

**API key** (đều không bắt buộc):
- Nhập trong **Cài đặt** của giao diện. Key được lưu ở `settings.json` trên máy; file này không được đưa lên git, và giao diện chỉ hiện key đã che.
- Hoặc đặt biến môi trường: `OPENCODE_API_KEY` (hoặc `LLM_API_KEY`), `GEMINI_API_KEY`, `OPENAI_API_KEY`.

Không có key, tool vẫn chạy đủ quy trình: bộ lọc vẽ lại offline, dàn cảnh HTML tự động theo từ khóa và OmniVoice chạy trên máy.

## Tài khoản đăng nhập

Chưa có tài khoản nào thì tool mở tự do. Tạo tài khoản đầu tiên ở trang **/login/** (hoặc nút "Tạo tài khoản" trên Studio) là từ đó mọi giao diện và API đều phải đăng nhập; phiên giữ 30 ngày trong cookie. Trang đăng nhập cũng có nút **Tiếp tục không đăng nhập** nếu bạn không muốn dùng tài khoản — lựa chọn đó được nhớ 30 ngày trong trình duyệt, và đăng xuất sẽ bỏ nó.

- Tài khoản và phiên nằm trong SQLite ở `data/app.db` (đã gitignore). Mật khẩu lưu dạng hash PBKDF2-SHA256 có muối, không lưu chữ gốc.
- Quản lý tài khoản từ terminal:
  ```powershell
  python -X utf8 -m app.auth add <tên> --display "Tên hiện"   # tạo mới hoặc đặt lại mật khẩu
  python -X utf8 -m app.auth list
  python -X utf8 -m app.auth reset <tên>
  python -X utf8 -m app.auth delete <tên>
  ```
- Đăng xuất bằng nút tên tài khoản trên thanh trên cùng của Studio.

## Quy trình 5 bước (Studio)

| Bước | Việc làm | Kết quả trong `workspace/<dự án>/` |
|---|---|---|
| 1 · Dữ liệu | Tải video + phụ đề (không có thì dùng Whisper), tách câu, dò cảnh, trích khung, xóa chữ cứng. Tab **AI phân tích**: truyện, nhân vật, bối cảnh, nhịp, bộ YouTube (có nút chép) | `source/` (video, audio.wav, transcript, meta.json), `frames/`, `clean/` |
| 2 · Đồ họa | Chọn cách vẽ và phong cách, vẽ lại tất cả hoặc từng cảnh, kéo để so sánh trước/sau, tải ảnh riêng lên thay | `styled/` |
| 3 · Giọng đọc | Thiết kế giọng / giọng mẫu → nghe thử → **chốt giọng** → sửa kịch bản → lồng tiếng từng câu (có cache) | `voice/seg_*.wav`, `voice/narration.wav` |
| 4 · Biên tập | Timeline 4 lớp, xem thử trực tiếp, cắt/gộp/kéo mép cảnh, chuyển động từng cảnh, watermark, nhạc nền | lưu trong `project.json` |
| 5 · Xuất video | Xem thử 45 giây, xuất bản đầy đủ, tải mp4/srt/kịch bản/bộ đăng YouTube, danh sách kiểm tra trước khi đăng | `output/final.mp4`, `subtitles.srt`, `script.txt`, `youtube.txt` |

Hình tự co giãn theo lời đọc mới. Mỗi câu được đặt lên dòng thời gian mới, và toàn bộ cảnh được "uốn" theo các mốc câu, nên hình luôn khớp lời dù giọng mới đọc nhanh hay chậm hơn bản gốc.

### Phím tắt trong trình biên tập

| Phím | Tác dụng |
|---|---|
| `Space` | Phát / dừng |
| `←` `→` (giữ `Shift`: 1 giây) | Lùi / tiến 1 khung |
| `↑` `↓` | Nhảy tới điểm cắt trước / sau |
| `Home` `End` | Về đầu / cuối |
| `S` · `M` · `Del` | Tách cảnh · gộp cảnh · xóa |
| `Ctrl+Z` · `Ctrl+Y` (hoặc `Ctrl+Shift+Z`) | Hoàn tác · làm lại |
| `+` `-` · `F` | Phóng to / thu nhỏ timeline · vừa khung |
| `Esc` | Bỏ chọn |

Chuyển động mỗi cảnh: tự động, phóng to, thu nhỏ, lia phải, lia trái hoặc đứng yên.

## Phân tích bằng AI (OpenCode Go)

Nhập key trong **Cài đặt → AI phân tích**, rồi bấm **Kiểm tra kết nối**.
- Mặc định: Base URL `https://opencode.ai/inference/go/openai/v1`, model `deepseek-v4.1-flash`. Có thể đổi sang bất kỳ API chat chuẩn OpenAI nào.
- Với DeepSeek trên OpenCode Go, chủ workspace cần bật **Settings › Privacy › Regions → Global**, nếu không sẽ bị lỗi 403.

AI chạy tự động sau bước tách dữ liệu (tắt được), hoặc bấm chạy ở bước Dữ liệu. AI làm 4 việc:
1. **Truyện**:
   - tóm tắt, thể loại;
   - nhân vật + bối cảnh kèm ngoại hình cố định (tiếng Anh);
   - 6–10 nhịp truyện với tên chương mới;
   - vì sao mở bài giữ chân người xem, gợi ý làm lại;
   - 3 tiêu đề + mô tả + tags mới.
2. **Kịch bản**: sửa lỗi nhận dạng và dấu câu từng câu, theo lô 40 câu chạy song song, và đánh dấu câu nào là lời thoại của ai.
   - Câu AI viết lệch nghĩa quá nhiều sẽ bị bỏ qua.
   - Câu bạn đã tự sửa không bị ghi đè.
3. **Prompt cảnh**: mỗi cảnh một mô tả tiếng Anh. AI xem cả khung hình và dùng ngoại hình nhân vật thống nhất; bước Đồ họa dùng mô tả này khi vẽ lại bằng Gemini/OpenAI.
4. **Giọng**: gợi ý giới tính/tuổi/cao độ/tốc độ OmniVoice cho người kể. Gợi ý chỉ được áp dụng khi chưa chốt giọng.

Model trả lời theo JSON schema. Nếu API không hỗ trợ, tool tự chuyển sang tool calling rồi JSON thường. Mỗi lần chạy hiện số token và phần hạn mức Go đã dùng.

## Cảnh HTML: hoạt hình code bằng HTML/CSS/SVG → video

Mở **http://127.0.0.1:8780/hv/**. Cách này dựng hình phẳng kiểu vector giống video gốc bằng code, không cần AI vẽ ảnh.

- **Nhân vật** được vẽ bằng SVG từ vài thông số: giới, tuổi, tóc, áo, màu và phụ kiện (râu, kính, hồn ma…).
  - 10 nét mặt, chớp mắt, mấp máy môi khi người đó nói.
  - Tay hai khớp: che mặt, vái, chỉ, vẫy…
  - Hành động: đi vào/ra, run, giật mình, cúi, gật đầu, lơ lửng.
- **Bối cảnh**: 15 mẫu SVG (nhà cổ có bàn thờ/bộ ván, đường làng, ruộng, sông, rừng, nghĩa địa, đình chùa, sân khấu, bếp, viện…).
  - Mỗi mẫu đổi được giờ (ngày/hoàng hôn/đêm/giông) và đồ vật.
  - AI cũng có thể **tự code SVG** bối cảnh riêng; SVG được lọc bỏ script và liên kết ngoài.
- **Máy quay** (đẩy vào, kéo ra, lia, cận mặt, rung) và **hiệu ứng** (đêm, đèn dầu, khói nhang, sương, mưa, sét, chập chờn, hồi tưởng sepia, đỏ rùng rợn…).
- **Phụ đề** chữ trắng viền đen; lời thoại chữ vàng kèm nhãn tên người nói đặt trên đầu nhân vật. Có thêm thẻ tên chương "PHẦN n" và watermark.
- **Dàn cảnh**, có 2 cách:
  - *Tự động*: theo từ khóa trong lời kể (bàn thờ → nhà, sân khấu → sân khấu, khóc → nét mặt khóc, nhang → khói…). Không cần key.
  - *AI dàn cảnh*: cần key và đã chạy Phân tích AI. AI thiết kế nhân vật và bối cảnh, rồi xem khung gốc + lời kể của từng cảnh để chọn bối cảnh, ai đứng đâu, nét mặt, máy quay và hiệu ứng.
  - Sau đó sửa tay từng cảnh ở tab **Cảnh**; mọi thay đổi được lưu ngay.
- **Xuất**: Chrome/Edge chạy ngầm chụp từng khung hình, 4–6 trình duyệt song song, rồi ffmpeg ghép kèm lời đọc và nhạc nền.
  - Trình phát là hàm thuần của thời gian, `HV.seek(t)`, nên mỗi khung có thể chụp độc lập.
  - Trên máy thử (Core Ultra 7): 45 giây 720p mất khoảng 15 giây.
  - Chọn **Engine xuất: HTML** ở đầu trang để nút Xuất video ở Studio cũng dùng cảnh HTML.

## OmniVoice

- Model mặc định `k2-fsa/OmniVoice` (~3,3 GB, tải tự động lần đầu). Có thể đổi sang bản fine-tune tiếng Việt trong **Cài đặt**.
- Chạy bằng CPU (máy thử: Core Ultra 7, GPU 2 GB) đo được **RTF ≈ 2,1 (16 bước) – 3,0 (32 bước)**. Tức là 1 phút lời đọc mất 2–3 phút; video 23 phút mất khoảng 50–70 phút.
- Muốn nhanh hơn, chạy worker trên máy có GPU (hoặc Google Colab):
  ```bash
  pip install omnivoice fastapi uvicorn soundfile
  python app/omnivoice_server.py --port 8001
  # mở cổng ra ngoài, ví dụ: cloudflared tunnel --url http://localhost:8001
  ```
  rồi dán URL vào **Cài đặt → OmniVoice URL**.
- Nếu máy có GPU NVIDIA ≥ 6 GB: cài lại torch bản CUDA (`--index-url https://download.pytorch.org/whl/cu126`) và chọn thiết bị `cuda`.

## Vẽ lại bằng AI

- Gemini: model mặc định `gemini-2.5-flash-image`.
- OpenAI-compatible: `gpt-image-1`, gọi qua `/images/edits` (giữ bố cục) hoặc `/images/generations`.
- Nút "Gộp cảnh giống nhau" chỉ gộp các cảnh gần như trùng khung. Tool so khác biệt từng ô nhỏ, nên chỉ cần một nhân vật bước vào là đủ tách cảnh. Video mẫu có 276 cảnh → 251 ảnh cần vẽ, vì nhân vật đổi liên tục trên cùng một phông nền.

## Cấu trúc mã nguồn

```
app/
  server.py          FastAPI: API dự án, tác vụ nền, phục vụ 3 giao diện
  core.py            kho dự án (workspace/<id>/project.json), cài đặt, tác vụ nền
  editor_api.py      API trình biên tập (tách/gộp/cắt, hoàn tác, sóng âm)
  hv_api.py          API Cảnh HTML
  collage_api.py     API video cắt dán giấy (gọi động cơ trong .claude/skills/video-cat-dan-giay)
  omnivoice_server.py  worker OmniVoice chạy riêng (máy GPU / Colab)
  pipeline/
    ingest.py  transcript.py  shots.py   tải video, tách câu, dò cảnh, làm sạch khung
    llm.py  analysis.py                  gọi API chat, phân tích AI
    restyle.py                           vẽ lại ảnh (OpenCV / Gemini / OpenAI)
    voice.py                             OmniVoice, dòng thời gian mới
    render.py                            xuất video từ ảnh
    hv_plan.py  hv_render.py             dàn cảnh và xuất video từ cảnh HTML
  studio/   giao diện Studio + trình biên tập (JS thuần, không build)
  hv/       nhân vật, bối cảnh, trình phát và trang chỉnh Cảnh HTML
  static/   giao diện đầu tiên (/classic/)
.claude/skills/video-remake-truyen-dan-gian/SKILL.md   công thức format + quy trình remake
.claude/skills/video-cat-dan-giay/                     skill + động cơ video cắt dán giấy (stage.js, collage.py)
```

## Tình trạng

**Đã chạy thử trên video mẫu** (truyện "Đầu thai", 23 phút, 276 cảnh, 392 câu):
- tách dữ liệu, dò cảnh, làm sạch khung;
- vẽ lại bằng bộ lọc offline;
- lồng tiếng OmniVoice 14 câu;
- xuất bản xem thử theo cả hai cách: từ ảnh và từ Cảnh HTML;
- thao tác trên trình biên tập (thử trên dự án mẫu tự tạo).

**Chưa thử với key thật:**
- Phân tích AI và AI dàn cảnh, mới thử với dữ liệu giả lập;
- vẽ lại bằng Gemini/OpenAI.

**Chưa thử:** xuất bản đầy đủ cho cả video dài.

## Lưu ý

Tool chỉ xử lý kỹ thuật. Đăng lại truyện, hình, giọng hay nhạc của kênh khác, kể cả khi đã đổi hình và đổi giọng, vẫn có thể bị YouTube xử lý vì "nội dung dùng lại" hoặc khiếu nại bản quyền. Hãy dùng cho nội dung của bạn hoặc nội dung đã được phép, và không clone giọng người khác khi chưa được đồng ý.
