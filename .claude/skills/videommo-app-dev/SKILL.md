---
name: videommo-app-dev
description: Hướng dẫn phát triển chính tool VideoMMO Studio (FastAPI + JS thuần, thư mục app/): bản đồ mã nguồn, dữ liệu project.json, luồng YouTube→video và truyện chữ→video, động cơ cảnh HTML (app/hv), cách thêm bước xử lý/AI/tùy chọn xuất/giao diện, và cách kiểm thử đầu-cuối bằng AI giả lập. Dùng khi sửa lỗi, thêm tính năng, tối ưu, hoặc kiểm thử app này, chứ không phải khi chỉ dùng app để làm video (khi đó dùng skill video-remake-truyen-dan-gian).
---

# Phát triển VideoMMO Studio

Không cần build. Backend Python (FastAPI) nằm trong `app/`, giao diện là HTML/JS thuần, mọi dữ liệu nằm trong `workspace/<jid>/`.
Toàn bộ chữ trên giao diện và thông báo lỗi viết bằng **tiếng Việt**.

## 1. Chạy và xem thử

- Người dùng chạy `./run.ps1`, mở http://127.0.0.1:8780. Lần đầu script tự tạo `.venv` và cài `requirements.txt`.
- Lệnh chạy server: `python -X utf8 -m app.server --port 8780`. Luôn có `-X utf8`, nếu không Windows sẽ hỏng tiếng Việt và tiếng Thái.
- Cần thêm:
  - `ffmpeg` trong PATH;
  - Chrome hoặc Edge đã cài trên máy, vì Playwright dùng `channel` có sẵn chứ không tải trình duyệt.
- Xem thử trong Claude Code:
  1. Thêm một cấu hình vào `.claude/launch.json` (runtimeExecutable = python của venv, args `-X utf8 -m app.server --port 87xx`).
  2. Mở bằng `preview_start`.
  3. Làm xong thì trả lại `launch.json` như cũ.
- Ba giao diện dùng chung một server:

| Đường dẫn | Mã | Ghi chú |
|---|---|---|
| `/` | `app/studio/` | Studio, 5 bước: Dữ liệu → Đồ họa → Giọng đọc → Biên tập → Xuất video |
| `/hv/` | `app/hv/` | Trình dựng cảnh HTML (nhân vật, bối cảnh, máy quay) |
| `/classic/` | `app/static/` | Giao diện cũ |

## 2. Bản đồ mã nguồn

| File | Vai trò |
|---|---|
| `app/core.py` | Các phần dùng chung: settings (`load_settings`, khóa bí mật); `Job` (`load`, `save`, `mutate`, `p()`, `rel()`); tác vụ nền `start_task` và `TaskCtx` (`progress`, `log`, `check` để hủy); `run`/`probe_duration` cho ffmpeg |
| `app/server.py` | Các hàm `do_*` của từng tác vụ và endpoint `/api/jobs…`: tạo dự án từ link hoặc truyện, phân tích, AI, vẽ lại, dịch, giọng, xuất |
| `app/editor_api.py` | API cho Studio: lưu timeline/render, `voice_status`, `RENDER_KEYS` (các khóa render được phép sửa), `BLOCKING_TASKS`. Mount `app/studio` |
| `app/auth.py` | Đăng nhập: tài khoản + phiên trong SQLite (`data/app.db`, đổi bằng `VMMO_DB`), hash mật khẩu PBKDF2, CLI `python -m app.auth add/list/reset/delete`. `server.auth_gate` chặn mọi trang/API khi đã có tài khoản; trang đăng nhập ở `app/login/` |
| `app/hv_api.py` | API và static files cho `/hv/` |
| `app/collage_api.py` | Video **cắt dán giấy** (`/api/collage/…`): nạp `scripts/collage.py` của skill `video-cat-dan-giay` bằng importlib, phục vụ động cơ ở `/collage-engine/`. `local_storyboard` dàn cảnh không cần AI, `ai_storyboard` nhờ AI viết; tác vụ `cl_write`, `cl_check`, `cl_voice`, `cl_render` |
| `pipeline/ingest.py`, `transcript.py`, `shots.py` | yt-dlp; phụ đề/Whisper → câu có mốc thời gian; dò cảnh (so sánh trễ 1 s để bắt cảnh mờ chồng), khung hình chính, xóa phụ đề/logo |
| `pipeline/llm.py` | Client chuẩn OpenAI. Dùng `chat()` và `structured(messages, name, schema, check=…)`: ép JSON theo schema, tự thử lại khi `check` báo lỗi, tự bỏ ảnh nếu model không xem được ảnh |
| `pipeline/analysis.py` | AI phân tích truyện (`STORY_SCHEMA`), sửa kịch bản, mô tả cảnh |
| `pipeline/translate.py` | Dịch lời kể bằng AI (Thái, Anh…), có `lang_label()` |
| `pipeline/storyboard.py` | **Truyện chữ → dự án**: tách câu/thoại, AI đọc truyện, AI phân cảnh, xếp thời gian theo tốc độ đọc, `ensure_speakers` |
| `pipeline/restyle.py` | Vẽ lại ảnh bằng OpenCV, Gemini hoặc OpenAI |
| `pipeline/html_scene.py` | Cảnh HTML do AI viết code: dàn diễn viên và bối cảnh (`ensure_direction`), AI code SVG cho bối cảnh, phong cách `HTML_STYLES` |
| `pipeline/hv_plan.py` | Dự án → **plan** cho trình phát HV: cảnh, cue phụ đề/thoại, diễn viên và khoảng `talk`, máy quay; style `dialog` = bubble/box/sub |
| `pipeline/hv_render.py` | Playwright chụp từng khung của `app/hv/render.html` (nhiều trình duyệt song song), rồi ffmpeg ghép hình và tiếng |
| `pipeline/render.py` | Xuất kiểu ảnh + Ken Burns bằng ffmpeg, phụ đề, `wrap()` |
| `pipeline/voice.py` | OmniVoice (`get_engine`); `build_timeline` (cảnh co giãn theo giọng, câu chỉ-hiện-chữ giữ đủ thời gian đọc); `mix_narration` |
| `app/hv/player.js` | Trình phát cảnh. Hình là hàm thuần của t: `HV.seek(t)` cho kết quả xác định. Vẽ phụ đề, bong bóng thoại (`placeBubble`), khung thoại (`showBox`) |
| `app/hv/chars.js`, `sets.js`, `motion.css` | Nhân vật vẽ từ thông số; bối cảnh mẫu; lớp chuyển động `mv-*` cho SVG do AI viết |
| `app/studio/js/*.js` | Mỗi bước một file (`home`, `data`, `graphics`, `voice`, `editor`, `export`); `main.js` (router, `App.TASK_NAMES`, `App.STAGES`, `App.analyzed`, `App.isText`); `ui.js` (`h`, `seg`, `field`, `toggle`, `range`, `pickFile`, `toast`, `confirmDialog`) |

## 3. Dữ liệu dự án (`workspace/<jid>/project.json`)

- `stage` theo thứ tự: `new` → `downloaded` → `analyzed` → `voiced` → `rendered`. `App.analyzed()` yêu cầu đã có cảnh và stage khác `new`.
- `segments[]`: `{id, start, end, text, orig_text, src_text, tr, speaker, kind: "narr"|"dialog", mute, tts}`.
  - `mute: true` nghĩa là câu chỉ hiện chữ, không bao giờ đọc; nó vẫn nằm trên timeline trong khoảng thời gian người xem đọc kịp.
- `shots[]`: `{id, start, end, group, frame, clean, thumb, styled, styled_thumb, html, ai_prompt, ai_meta}`.
- `hv`: `{cast, sets, shots: {"<shot id>": {set, actors[{cast, slot, …}], camera, fx}}}`.
- `timeline` (sau lồng tiếng hoặc xếp lại), `render` (khóa trong `RENDER_KEYS`), `voice`, `ai.story`.
- Dự án truyện chữ có thêm: `kind: "text"`, `story_lang`, `target_lang`, `text_opts` {voice_mode narration|all|none, style, auto_voice, auto_render}, `transcript_source: "text"`. Truyện gốc nằm ở `source/story.txt`.
- Thư mục con: `source/`, `frames/`, `styled/`, `thumbs/`, `hv/`, `voice/`, `output/`. Đường dẫn trong JSON luôn **tương đối** với thư mục dự án (`job.rel()`).

## 4. Hai luồng chính

**Link YouTube** (`POST /api/jobs`, tác vụ `analyze`):

`do_analyze` (tải, phụ đề/Whisper, dò cảnh, làm sạch) → `do_ai` (nếu có key) → `do_translate` (nếu chọn ngôn ngữ khác) → người dùng vẽ lại (`do_restyle`/`do_restyle_html`) → `do_voice` → `do_render`.

**Cảnh HTML "chỉ từ lời kể"** (`graphics.html_source = "story"`, mặc định) dùng cho dự án video. Mục đích: hình mới khác hẳn video gốc.
- `do_restyle` chuyển sang `do_fresh` khi vẽ lại tất cả và dự án chưa được chia cảnh mới, hoặc khi `recut` bật.
- `do_fresh` làm các bước:
  1. `storyboard.lines_from_segments`: lấy câu từ lời kể.
  2. `plain_story`: bỏ mọi `look_en` và `visual_style_en`, vì phân tích AI có thể đã tả hình gốc.
  3. `direct_lines` → `retime_shots`: cảnh mới, điểm cắt nằm giữa hai câu, cảnh ngắn hơn 1,5 s nhập vào cảnh trước. Cảnh mới có `fresh: true`.
  4. `ensure_direction(..., fresh=True)` → `ensure_speakers` → `do_restyle_html` với `fresh: True`.
- Khi `fresh`, `code_background` dùng prompt "ORIGINAL illustration, no reference picture" và không gửi ảnh, bảng màu hay bố cục gốc.
- Cách chia cảnh gốc được giữ ở `shots_src`/`hv_src`:
  - `restore_source_cut` trả lại khi chọn "Bố cục video gốc" hoặc khi `do_fresh` lỗi giữa chừng;
  - `do_shots` xóa bản lưu này.
- Cảnh mới dùng chính ảnh HTML làm `frame`/`clean`/`thumb`. Cảnh nào chụp lỗi thì mượn ảnh của cảnh bên cạnh, **không bao giờ** dùng khung gốc.
- `kind: "text"` luôn chạy `fresh`, nhưng không chia cảnh lại ở bước Đồ họa (nút "Chia cảnh lại…" nằm ở bước Dữ liệu).

**Cắt dán giấy** (`POST /api/collage`, tab thứ ba ở trang chủ, màn hình `app/studio/js/collage.js`):

- Dự án có `kind: "collage"`; toàn bộ nội dung nằm trong `storyboard.json` của dự án (định dạng: `references/storyboard.md` của skill `video-cat-dan-giay`), `shots`/`segments` để trống. Router trong `main.js` luôn đưa dự án này về view `collage`.
- `GET /api/collage/{jid}` trả plan đã đổi đường dẫn file thành URL. `collage-player.html` nạp đúng `stage.js` mà bản xuất chụp từng khung, nên xem thử giống hệt video.
- Dàn cảnh và trộn tiếng chạy trong tiến trình; chụp thử và xuất video gọi CLI của skill bằng tiến trình con (tiến độ đọc từ dòng `khung n/N`, hủy bằng cách dừng tiến trình).
- Sửa động cơ hay định dạng storyboard thì sửa trong skill, không chép sang `app/`.

**Truyện chữ** (`POST /api/jobs/text`, tác vụ `text`, hàm `do_text`):
1. `storyboard.split_story`: lời trong ngoặc “…” "…" «…» và dòng bắt đầu bằng “- …” là thoại; câu dưới 28 ký tự được gộp, câu dài được cắt ở dấu phẩy.
2. `read_story`: AI đọc cả truyện, lấy nhân vật, bối cảnh và nhịp truyện. Không có key thì dùng `local_story`.
3. `direct_lines`: AI phân cảnh theo lô 36 câu, 4 lô song song. Mỗi câu được gán người nói; cảnh đổi sau 1–3 câu (4–10 s); người nói phải có trong `characters`. Lô nào lỗi thì lô đó dùng `local_direct`.
4. `layout`: xếp thời gian theo tốc độ đọc:
   - CPS: vi 15, th 15, en 17;
   - mỗi khung phụ đề (2 dòng × 42 ký tự) giữ ký tự/CPS + 1 s, trong khoảng 1,5–7 s;
   - khoảng nghỉ: giữa câu 0,4 s, đổi cảnh 0,6 s, đổi nhịp truyện 3 s.
5. Dịch (nếu truyện tiếng Việt và chọn ngôn ngữ khác).
6. Dựng cảnh HTML: `html_scene.ensure_direction` → `ensure_speakers` (thêm người nói còn thiếu vào cảnh) → `do_restyle_html`.
7. `rebuild_timeline` → `do_voice` (bỏ qua câu `mute`) → `do_render` với engine `html`.

Các bước con dùng `_Span(ctx, a, b)` để tiến độ của tác vụ cha **không bao giờ lùi**.

Đổi chế độ đọc thoại sau khi đã dựng: `POST /api/jobs/{jid}/dialog-voice {mode}` → `set_dialog_voice` đặt lại `mute` rồi xếp lại timeline.

## 5. Công thức thêm tính năng

**Tác vụ nền mới**
1. Viết `do_x(job, ctx, opts)` trong `server.py`. Gọi `ctx.check()` giữa các bước để nút Hủy dừng được.
2. Cập nhật dữ liệu bằng `job.mutate(fn)`, không `load`/`save` rời nhau, vì nhiều luồng ghi cùng lúc.
3. Viết endpoint gọi `_start(jid, "x", lambda ctx: do_x(...))`.
4. Nếu tác vụ khóa việc sửa dự án, thêm `"x"` vào `BLOCKING_TASKS`.
5. Thêm tên hiển thị vào `App.TASK_NAMES` trong `main.js`.

**Bước AI mới**
- Khai báo JSON schema và gọi `llm.structured(..., check=fn)`. `check` raise khi dữ liệu sai, client sẽ tự hỏi lại.
- Luôn có **đường dự phòng không cần AI** (giống `local_story`/`local_direct`): app phải chạy được khi chưa nhập key.
- Việc dài thì chia lô và chạy song song (ThreadPool, khoảng 4 luồng); một lô lỗi chỉ được ghi log, không làm hỏng cả tác vụ.
- Prompt viết bằng tiếng Anh, giữ nguyên tên riêng tiếng Việt. Phần mô tả để vẽ (`look_en`, `prompt_en`) viết bằng tiếng Anh.

**Tùy chọn xuất mới**
1. Thêm khóa vào `RENDER_KEYS` và kiểm tra giá trị trong `editor_api.py`.
2. Đọc khóa đó trong `hv_plan.build_plan` (đưa vào `style`) hoặc trong `render.py`.
3. Thể hiện trong `player.js`.
4. Thêm điều khiển ở `export.js` (dùng `set(key, v)`).

**Giao diện**
- Dựng DOM bằng `h(tag, attrs, ...children)` và các helper của `App.ui`. Dùng class CSS có sẵn: `.input`, `.select`, `.textarea`, `.url-box`, `.url-adv`, `.seg`, `.badge`, `.notice`, `.hint`.
- Gọi API qua `App.api` (`api.post(api.J(jid) + '/…')`). Lỗi hiện bằng `toast(e.message, 'err')`.
- Tác vụ dài chạy bằng `App.runTask(() => api.post(...))`.

## 6. Động cơ cảnh HTML (app/hv)

- `hv_plan.build_plan(job_dir, project, render_opts, url_of)` trả về một plan.
- `render.html` gọi `window.__load(plan, w, h)`, sau đó `HV.seek(t)` cho từng khung. Trình phát trên web dùng chung `player.js`, nên xem trên web giống hệt bản xuất.
- **Cue thoại** mang `dialog`, `label` (tên người nói) và `sx`. Người nói được tìm qua các khoảng `talk` của diễn viên.
  - `bubble`: bong bóng trên đầu hoặc cạnh người nói, đuôi SVG chỉ vào miệng; người nói không có trong cảnh thì chuyển sang `box`.
  - `box`: khung kiểu visual novel ở cuối màn hình, có nhãn tên. Màu nhãn lấy theo `HV.hash(name)`.
  - `sub`: phụ đề vàng kèm tên.
- SVG bối cảnh do AI viết có thể dùng các lớp `mv-drift`, `mv-sway`, `mv-flicker`… trong `motion.css`. Chuyển động phải phụ thuộc t (player đặt `animation-delay` âm), **không** dùng thời gian thực.
- Chữ Thái, chữ Việt có dấu và emoji đều do Chrome vẽ, nên không có lỗi font như ffmpeg `drawtext`. Ngôn ngữ mới thì nên xuất bằng engine `html`.

## 7. Kiểm thử

1. **Cú pháp**:
   - `node --check app/studio/js/*.js app/hv/*.js`;
   - `python -c "import py_compile,glob; [py_compile.compile(f, doraise=True) for f in glob.glob('app/**/*.py', recursive=True)]"`.
2. **Đầu-cuối, không cần key hay GPU**: `python -X utf8 .claude/skills/videommo-app-dev/scripts/e2e_story.py` (thêm `--keep` để giữ dự án mở bằng Studio).
   - `e2e_fresh.py` tạo một dự án video giả, có "khung gốc" và mô tả gắn dấu `SOURCE-LOOK`, rồi kiểm tra:
     - không prompt nào chứa dấu đó hay ảnh;
     - cảnh được chia mới;
     - người nói có mặt trong cảnh của họ;
     - vẽ lại vài cảnh không chia lại cảnh;
     - lỗi giữa chừng thì trả lại cảnh gốc;
     - chuyển "Bố cục video gốc" thì quay về được.
   - Script thay `srv.ai_client` bằng FakeLLM, thay `vc.get_engine` bằng giọng giả, thay `srv._start` để tác vụ chạy đồng bộ.
   - Nó dựng hết luồng truyện chữ rồi kiểm tra: thoại `mute`, mọi câu nằm trên timeline, người nói có mặt trong cảnh, video đúng thời lượng, bong bóng hiện thật.
   - Khi thêm một bước AI, thêm nhánh `name == "submit_…"` vào `FakeLLM.structured`.
3. **Giao diện**: chạy server bằng `preview_start`, bấm thử trên trình duyệt, xem `read_console_messages` và `preview_logs`.
4. **Hình bong bóng/khung thoại**: dùng Playwright `page.evaluate("t => HV.seek(t)", t)` rồi `screenshot` tại giữa cue thoại. Kiểm tra bằng mắt, đừng chỉ tin số liệu.
5. Xóa các dự án thử trong `workspace/` sau khi xong (thư mục này nằm trong `.gitignore`).

## 8. Bẫy đã gặp

- CSS đặt `display:none` mà JS gán `style.display = ""` thì phần tử vẫn ẩn. Phải gán `"block"`.
- Đo phần tử đang ẩn được kích thước 0, sinh ra `Infinity%`. Đo khi `visibility:hidden` + `display:block`.
- Lời nói không đọc (mute) vẫn phải có thời lượng trên timeline. Nếu không có câu nào được đọc thì xếp tất cả theo tốc độ đọc (`read_unvoiced`).
- Dò cảnh bằng `scene>0.3` của ffmpeg bỏ sót cảnh mờ chồng. Dùng cách so sánh trễ 1 s đang có trong `shots.py`.
- Trên Windows, heredoc trong bash hay hỏng dấu nháy và ký tự Việt. Muốn sửa nhiều chỗ thì viết script Python vào scratchpad rồi chạy; nhớ một số file JS có khoảng trắng cuối dòng.
- Các tác vụ đổi `segments` phải gọi `rebuild_timeline`, nếu không bản xuất sẽ lệch tiếng.
- Không clone giọng người khác khi chưa được đồng ý. Không cài sẵn API key vào mã nguồn; key nằm trong `settings.json` (đã được gitignore).
