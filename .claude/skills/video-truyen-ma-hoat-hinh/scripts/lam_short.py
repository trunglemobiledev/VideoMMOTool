"""Cắt video SHORT dọc 9:16 (≤ 60 s) từ đoạn cuốn nhất của video truyện ma dài, để kéo người
xem sang video dài trên kênh Bách Quỷ Dạ Hành.

Cấu trúc short:
    [CÂU HỎI MÓC 2-5 s] narrator (Piper) đọc 1 câu hỏi nghịch lý giữ chân người xem, trên đoạn hình
                  cao trào ĐANG CHUYỂN ĐỘNG, zoom chậm + riser căng dần, đập "bùm" sang đoạn chính
                  (tuỳ chọn "clip": phát lại câu đáng sợ nhất của video dài thay cho câu hỏi)
    [ĐOẠN CHÍNH]  25-46 s liền mạch quanh cao trào, cắt ngay trước khi lộ đáp án (cliffhanger)
    [THẺ CUỐI 5-8 s] narrator hỏi lửng + "Xem trọn chuyện ... trên kênh Bách Quỷ Dạ Hành",
                  màn tối có chữ XEM TRỌN TRUYỆN / tên truyện / tên kênh
Khung 1080×1920: trên là kicker BÁCH QUỶ DẠ HÀNH + chữ móc (hook) in hoa; giữa là hình 16:9 phóng
to; nền mờ của chính cảnh đó; dưới là phụ đề karaoke chữ to (có nhãn vàng cho lời thoại).

Hai kiểu short cho mỗi video dài:
    Kiểu A (short.json)  : câu hỏi móc -> đoạn chính -> thẻ cuối, 45-59 s. Đăng tối cùng ngày.
    Kiểu B (short2.json) : vào thẳng cao trào, không câu hỏi, không lời kết, 25-30 s. Đăng trưa hôm sau.
        lam_short.py workspace/ten-video --kieu-b     # ghi nháp short2.json + in gợi ý
        lam_short.py workspace/ten-video --config workspace/ten-video/short2.json -o workspace/ten-video/short2.mp4
    Có link video dài rồi thì chỉ ghi lại mô tả, không render lại:
        lam_short.py workspace/ten-video --link https://youtu.be/...

Cần có sẵn trong workspace/<ten-video>/.build: timeline.json, mix.wav, picture.mp4 (hình CHƯA
burn phụ đề; nếu chỉ có video.mp4 thì tự cắt bỏ dải phụ đề cũ ở đáy).

Chạy:
    # 1) Gợi ý 3 đoạn cuốn nhất + ghi nháp short.json (sửa hook/outro rồi chạy bước 2)
    .venv\\Scripts\\python.exe -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/lam_short.py ^
        workspace/ten-video --goi-y
    # 2) Xuất workspace/ten-video/short.mp4 + short-mo-ta.txt (chưa có short.json thì tự chọn đoạn tốt nhất)
    .venv\\Scripts\\python.exe -X utf8 .claude/skills/video-truyen-ma-hoat-hinh/scripts/lam_short.py ^
        workspace/ten-video

short.json (trong thư mục video, tất cả đều tuỳ chọn):
{
  "start": 151.2, "end": 192.6,           // đoạn chính, giây trong video dài (tự bám mép câu)
  "hook_text": "GÀ ĐÃ CHẾT\\nSAO CÒN GÁY?",          // câu hỏi rút gọn trên đầu khung, in hoa, 2 dòng
  "hook_voice": "Con gà đã chết, vì sao nửa đêm nó vẫn gáy ba tiếng?",  // CÂU HỎI MÓC narrator đọc đầu short
                                          // ("clip" = phát lại câu hook_at của video dài; "" = bỏ móc)
  "hook_at": 176.4,                       // mốc (giây) lấy khung hình nền cho câu hỏi móc
  "outro_voice": "Vì sao ông Bảy ... ? Xem trọn chuyện ... trên kênh Bách Quỷ Dạ Hành.",
  "outro_card": ["XEM TRỌN TRUYỆN", "Tiếng gáy lúc nửa đêm", "trên kênh", "BÁCH QUỶ DẠ HÀNH", "@BachQuyDaHanh2D"],
  "long_url": "https://youtu.be/...",     // link video dài để ghi vào short-mo-ta.txt
  "spoiler_from": 580.0                   // từ giây này trở đi là lật mặt/kết: không đưa vào short
}
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
from lam_phu_de import YELLOW, WHITE, chunk_text, karaoke_line, ts  # noqa: E402
from audio_design import SR, fade, gen_bed, gen_gong, gen_hit, gen_riser, load_library, load_sound, resample_to  # noqa: E402

FPS = 30
W, H = 1080, 1920
KICKER_Y = 236          # tâm dòng kicker BÁCH QUỶ DẠ HÀNH
HOOK_CY = 400           # tâm khối chữ móc
FG_Y = 560              # mép trên khung hình 16:9 phóng to
SUB_Y = 1310            # mép trên phụ đề (an toàn với UI Shorts/TikTok ở ~20% đáy)
CREAM = r"\c&H00A4D9F3&"

STRONG = ["ma", "quỷ", "xác", "hồn", "máu", "chết", "hét", "quan tài", "đứng dậy", "ngồi dậy",
          "không có ai", "biến mất", "bóng đen", "nhập", "treo cổ", "chết đuối", "trợn", "rợn",
          "tóc gáy", "lạnh sống lưng", "giết", "mổ", "thây", "mồ", "mả", "vong", "tà"]
WEAK = ["bóng", "lạnh", "run", "khóc", "cười", "giật", "đen", "tối", "im lặng", "nửa đêm", "tiếng",
        "thở", "sợ", "kêu", "gáy", "dao", "cửa", "nước", "mắt", "móng", "tóc", "đèn", "gió", "hú",
        "lạ", "bỗng", "đột nhiên", "chợt", "trói", "chìm", "đỏ", "trắng bệch", "tím"]
CONNECTIVE = re.compile(r"^(rồi|nhưng|và|thì|còn|mà|vậy|sau đó|lúc đó|cũng|nên|tại vì|vì)\b", re.I)
IMPACT = {"hit", "gong", "thunder", "don_cang", "don_cao", "don_sau_tram", "don_tram", "don_vua",
          "giat_minh", "vo_kinh", "cua_sap", "no_xa", "sam_mua", "cua_cot_ket", "cua_cot_ket_2",
          "meo_keu_gat"}
TENSE = {"riser", "heartbeat", "whisper", "footsteps", "tim_dap_cham", "tim_dap_nhanh",
         "hoi_tho_ma", "tho_kinh_di", "rung_ron_dai_1", "rung_ron_dai_2"}


# ------------------------------------------------------------------ dữ liệu
def load_json(p: Path, default=None):
    if p and p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return default


def flatten(tl: dict) -> list[dict]:
    chapters = sorted(tl.get("chapters", []), key=lambda c: c["start"])
    out = []
    for seg in tl.get("segments", []):
        for s in seg.get("sentences", []):
            ch = ""
            for c in chapters:
                if c["start"] <= s["start"] + 0.01:
                    ch = c["title"]
            out.append({"text": s["text"].strip(), "start": float(s["start"]), "end": float(s["end"]),
                        "seg": seg["id"], "speaker": seg.get("speaker"), "label": seg.get("label"),
                        "quotes": seg.get("quotes", True), "chapter": ch})
    return out


def kw_score(text: str) -> float:
    t = text.lower()
    sc = 0.0
    for k in STRONG:
        if re.search(rf"(?<!\w){re.escape(k)}(?!\w)", t):
            sc += 1.5
    for k in WEAK:
        if re.search(rf"(?<!\w){re.escape(k)}(?!\w)", t):
            sc += 0.6
    return min(sc, 3.5)


def sent_score(s: dict) -> float:
    words = len(s["text"].split())
    sc = kw_score(s["text"])
    if words <= 6:
        sc += 0.8
    if "?" in s["text"]:
        sc += 0.5
    if s.get("label"):
        sc += 0.4          # lời thoại trực tiếp làm short sống động
    return sc


def cue_times(cues: dict | None) -> list[tuple[float, str]]:
    out = []
    for c in (cues or {}).get("cues", []):
        at = c.get("peak_at", c.get("at"))
        if at is not None:
            out.append((float(at), str(c.get("type"))))
    return out


def suggest(sents: list[dict], cues, total: float, spoiler_from: float, min_main: float,
            max_main: float, top: int) -> list[dict]:
    ct = cue_times(cues)
    first_seg = sents[0]["seg"] if sents else 0
    ok = [i for i, s in enumerate(sents)
          if s["seg"] != first_seg and s["end"] <= spoiler_from and not s["chapter"].lower().startswith("kết")]
    okset = set(ok)
    sc = [sent_score(s) for s in sents]
    cands = []
    for i in ok:
        best = None
        acc = 0.0
        for j in range(i, len(sents)):
            if j not in okset:
                break
            acc += sc[j]
            dur = sents[j]["end"] - sents[i]["start"]
            if dur > max_main:
                break
            if dur < min_main:
                continue
            a, b = sents[i]["start"], sents[j]["end"]
            score = acc * 40.0 / max(dur, 1.0)
            for t, typ in ct:
                if a - 0.5 <= t <= b + 0.3:
                    score += 2.5 if typ in IMPACT else 1.2 if typ in TENSE else 0.4
            last = sents[j]
            if len(last["text"].split()) <= 7 or kw_score(last["text"]) >= 1.5 or "?" in last["text"]:
                score += 2.0                     # kết bằng câu chốt -> cliffhanger
            if CONNECTIVE.match(sents[i]["text"]):
                score -= 1.5                     # mở bằng "Rồi/Nhưng..." thì người xem hụt ngữ cảnh
            if i == 0 or sents[i - 1]["chapter"] != sents[i]["chapter"]:
                score += 1.0                     # bắt đầu đúng đầu chương: tự nhiên
            frac = (a + b) / 2 / max(total, 1)
            if 0.15 <= frac <= 0.7:
                score += 1.5
            if best is None or score > best["score"]:
                best = {"i": i, "j": j, "start": a, "end": b, "dur": dur, "score": round(score, 2)}
        if best:
            cands.append(best)
    cands.sort(key=lambda c: -c["score"])
    picked: list[dict] = []
    for c in cands:
        if all(min(c["end"], p["end"]) - max(c["start"], p["start"]) < 0.3 * c["dur"] for p in picked):
            picked.append(c)
        if len(picked) >= top:
            break
    for p in picked:
        inside = [k for k in range(p["i"], p["j"] + 1) if 1.0 <= sents[k]["end"] - sents[k]["start"] <= 5.5]
        if not inside:
            inside = list(range(p["i"], p["j"] + 1))
        # câu móc: điểm cao nhất, hoà thì lấy câu muộn hơn (gần cao trào)
        h = max(inside, key=lambda k: (sc[k], k))
        p["hook_idx"] = h
        p["hook_at"] = round(sents[h]["start"], 3)
        p["hook_sentence"] = sents[h]["text"]
    return picked


def auto_hook_text(sentence: str) -> str:
    t = re.sub(r"[\"“”]", "", sentence).strip().rstrip(".!…")
    if len(t) > 46 and "," in t:
        t = t.split(",")[0]
    return t.upper()


def default_outro(brand: dict, title: str) -> str:
    tpl = brand.get("short_outro_template") or \
        "Chuyện gì đã xảy ra tiếp theo? Xem trọn chuyện {title} trên kênh Bách Quỷ Dạ Hành."
    return tpl.format(title=title)


def default_hook_question(brand: dict, title: str) -> str:
    tpl = brand.get("short_hook_template") or "Chuyện gì đã thật sự xảy ra trong đêm đó?"
    return tpl.format(title=title)


def default_card(brand: dict, title: str) -> list[str]:
    return [brand.get("short_card_kicker", "XEM TRỌN TRUYỆN"), title, "trên kênh",
            brand.get("watermark", "BÁCH QUỶ DẠ HÀNH"), brand.get("handle", "")]


# ------------------------------------------------------------------ âm thanh
def read_mono(p: Path) -> tuple[np.ndarray, int]:
    x, sr = sf.read(str(p), dtype="float32", always_2d=True)
    return x.mean(axis=1), sr


def active_rms(x: np.ndarray, sr: int) -> float:
    fr = int(0.05 * sr)
    n = len(x) // fr
    if n == 0:
        return float(np.sqrt(np.mean(x ** 2) + 1e-12))
    r = np.sqrt(np.mean(x[: n * fr].reshape(n, fr) ** 2, axis=1) + 1e-12)
    a = r[r > max(r.max() * 0.08, 1e-4)]
    return float(np.sqrt(np.mean(a ** 2))) if a.size else float(r.mean())


def tts(text: str, script: dict, cache: Path) -> tuple[np.ndarray, list[dict]]:
    """Piper đọc text bằng giọng narrator của script.json -> (audio 44,1 kHz, mốc từng câu)."""
    from piper_timeline import DEFAULT_VOICES_DIR, load_manifest, resolve_voice, split_sentences, trim_silence
    spec = (script.get("voices") or {}).get("narrator") or {"voice": "ngocngan3701", "length_scale": 0.98}
    model, ls, _ = resolve_voice(spec, load_manifest(DEFAULT_VOICES_DIR), DEFAULT_VOICES_DIR)
    cache.mkdir(parents=True, exist_ok=True)
    voice = None
    pieces, marks, cur = [], [], 0.0
    sents = split_sentences(text)
    for k, s in enumerate(sents):
        key = hashlib.sha1(f"{model}|{ls}|{s}".encode("utf-8")).hexdigest()[:16]
        cw = cache / f"{key}.wav"
        if cw.exists():
            a, sr = read_mono(cw)
        else:
            from piper_tts import PiperVoice, SynthesisConfig
            if voice is None:
                voice = PiperVoice.load(str(model))
            chunks = list(voice.synthesize(s, syn_config=SynthesisConfig(length_scale=ls, normalize_audio=True)))
            if not chunks:
                continue
            sr = int(getattr(chunks[0], "sample_rate", 22050))
            a = trim_silence(np.concatenate([c.audio_float_array.astype(np.float32) for c in chunks]), sr)
            sf.write(str(cw), a, sr, subtype="PCM_16")
        a = resample_to(a, sr)
        marks.append({"text": s, "start": cur, "end": cur + len(a) / SR})
        pieces.append(a)
        cur += len(a) / SR
        if k < len(sents) - 1:
            pieces.append(np.zeros(int(0.32 * SR), dtype=np.float32))
            cur += 0.32
    return (np.concatenate(pieces) if pieces else np.zeros(1, dtype=np.float32)), marks


def fit(x: np.ndarray, n: int) -> np.ndarray:
    return x[:n] if len(x) >= n else np.pad(x, (0, n - len(x)))


def frames(sec: float) -> int:
    return max(1, int(round(sec * FPS)))


# ------------------------------------------------------------------ phụ đề / chữ
def wrap_words(text: str, width: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def esc(s: str) -> str:
    return str(s).replace("{", "(").replace("}", ")")


def sub_rows(sents: list[dict], shift: float, lo: float, hi: float) -> list[tuple[float, float, str]]:
    """Phụ đề karaoke cho các câu (mốc theo video dài) dời về mốc short, cắt trong [lo, hi]."""
    rows = []
    for s in sents:
        a, b = s["start"] + shift, s["end"] + shift
        if b <= lo or a >= hi:
            continue
        label = s.get("label")
        quotes = bool(s.get("quotes", True)) if label else False
        chunks = chunk_text(s["text"], 50)
        lens = [max(1, len(c)) for c in chunks]
        t = a
        for ci, c in enumerate(chunks):
            d = (b - a) * lens[ci] / sum(lens)
            c0, c1 = t, t + d
            t = c1
            if c1 <= lo or c0 >= hi:
                continue
            body = karaoke_line(c, max(0.2, d - 0.02), quoted=quotes, width=24)
            if label and ci == 0:
                body = "{" + f"{YELLOW}\\fs44" + "}| " + esc(label) + "\\N{" + f"{WHITE}\\fs62" + "}" + body
            rows.append((max(lo, c0), min(hi, c1 + 0.08), body))
    return rows


def sub_events(rows: list[tuple[float, float, str]]) -> list[str]:
    """Không cho 2 mẩu phụ đề chồng giờ (libass sẽ đẩy mẩu sau lệch chỗ)."""
    rows = sorted(rows, key=lambda r: r[0])
    out = []
    for k, (a, b, body) in enumerate(rows):
        if k + 1 < len(rows):
            b = min(b, rows[k + 1][0])
        if b - a > 0.05:
            out.append(f"Dialogue: 4,{ts(a)},{ts(b)},Sub,,0,0,0,,{body}")
    return out


def build_ass(cfg: dict, brand: dict, title: str, sub_lines: list[str], t_out: float, total: float) -> str:
    kicker = brand.get("title_kicker") or brand.get("watermark") or "BÁCH QUỶ DẠ HÀNH"
    hook = str(cfg.get("hook_text") or "").replace("\\n", "\n").strip()
    hook_lines = []
    for part in hook.split("\n"):
        hook_lines += wrap_words(part.strip(), 18)
    hook_lines = hook_lines[:3]
    hook_fs = 74 if len(hook_lines) <= 2 else 62
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Be Vietnam Pro ExtraBold,62,&H00FFFFFF,&H00A6A6A6,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,6,2.4,8,56,56,{SUB_Y},1
Style: Txt,Be Vietnam Pro ExtraBold,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,5,2.4,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    end_top = ts(t_out)
    ev.append(f"Dialogue: 2,{ts(0)},{end_top},Txt,,0,0,0,,{{\\an5\\pos({W//2},{KICKER_Y})\\fs34\\fsp6{YELLOW}\\bord3}}{esc(kicker)}")
    if hook_lines:
        body = "\\N".join(esc(x) for x in hook_lines)
        ev.append(f"Dialogue: 2,{ts(0)},{end_top},Txt,,0,0,0,,{{\\an5\\pos({W//2},{HOOK_CY})\\fs{hook_fs}{CREAM}\\bord6"
                  f"\\fscx122\\fscy122\\t(0,260,\\fscx100\\fscy100)}}{body}")
    # thẻ cuối: phủ tối + chữ kêu gọi xem video dài
    if total - t_out > 0.2:
        ev.append(f"Dialogue: 1,{ts(t_out)},{ts(total)},Txt,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\bord0\\shad0\\1c&H000000&\\1a&H48&\\fad(350,0)}}"
                  f"m 0 0 l {W} 0 {W} {H} 0 {H}{{\\p0}}")
        card = [x for x in (cfg.get("outro_card") or default_card(brand, title)) if str(x).strip()]
        # dựng từng dòng kèm chiều cao, rồi căn giữa trong vùng [470, SUB_Y-40] để không đè phụ đề
        items = []
        for k, line in enumerate(card):
            line = esc(line)
            if k == 0:
                items.append((line, f"\\fs66\\fsp5{YELLOW}", 100))
            elif k == 1:
                tl = wrap_words(line, 16)
                fs = 92 if len(tl) <= 2 else 80
                items.append(("\\N".join(tl), f"\\fs{fs}{CREAM}\\bord7", int(fs * 1.12) * len(tl) + 24))
            elif line.upper() == line and len(line) > 6:
                items.append((line, f"\\fs70\\fsp3{YELLOW}", 92))
            else:
                items.append((line, "\\fs44", 64))
        top, bottom = 470, SUB_Y - 40
        need = sum(h for _, _, h in items)
        k_sc = min(1.0, (bottom - top) / max(need, 1))
        y = top + max(0, (bottom - top - need * k_sc) / 2)
        for k, (line, st, h) in enumerate(items):
            h = h * k_sc
            delay = 200 + 140 * k
            ev.append(f"Dialogue: 3,{ts(t_out)},{ts(total)},Txt,,0,0,0,,{{\\an5\\pos({W//2},{int(y + h / 2)})"
                      f"\\fad({350 + delay},0){st}}}{line}")
            y += h
    return head + "\n".join(ev + sub_lines) + "\n"


def write_desc(proj: Path, cfg_path: Path, cfg: dict, brand: dict, title: str) -> Path:
    """Ghi <tên config>-mo-ta.txt. Chưa có link thì BỎ dòng link, không để chữ giữ chỗ lọt lên YouTube."""
    hook_plain = re.sub(r"\s+", " ", str(cfg.get("hook_text", "")).replace("\\n", " ").replace("\n", " ")).strip()
    hook_cap = hook_plain.capitalize() if hook_plain.isupper() else hook_plain
    cap = f"{hook_cap} #shorts"
    otext = cfg.get("outro_voice", default_outro(brand, title))
    lead = otext if isinstance(otext, str) and otext.strip() else f"{hook_cap if hook_cap[-1:] in '?!.' else hook_cap + '.'} Xem trọn chuyện {title} trên kênh {brand.get('channel', 'Bách Quỷ Dạ Hành')}."
    url = str(cfg.get("long_url") or "").strip()
    link = f"▶ Xem trọn truyện {title}: {url}\n" if url else ""
    when = "trưa hôm sau (11:30)" if cfg.get("kieu") == "B" else "tối cùng ngày, sau khi video dài đã công khai (khoảng 21:00)"
    desc = (
        f"TIÊU ĐỀ SHORT (≤ 100 ký tự):\n{cap}\n\n"
        f"MÔ TẢ:\n{lead}\n{link}"
        f"🎧 {brand.get('channel', 'Bách Quỷ Dạ Hành')} — truyện ma dân gian hoạt hình 2D, nên nghe vào ban đêm.\n"
        f"{brand.get('short_hashtags', '#shorts #truyenma #truyenmadangian #bachquydahanh')}\n"
        f"📌 {brand.get('disclaimer', 'Truyện hư cấu từ lời kể dân gian.')}\n\n"
        "KHI ĐĂNG (không chép phần này lên YouTube):\n"
        "- BẮT BUỘC: Studio → chỉnh short → \"Video liên quan\" → chọn video dài. Đây là nút bấm sang bản dài.\n"
        "- Ghim bình luận: \"Bản đầy đủ\" kèm link video dài.\n"
        f"- Đăng {when}.\n"
    )
    out = proj / f"{cfg_path.stem}-mo-ta.txt"
    out.write_text(desc, encoding="utf-8")
    if not url:
        print(f"! Chua co link video dai: da bo dong link khoi {out.name}. Dang video dai xong thi chay lai voi --link <url>.")
    return out


def save_link(proj: Path, url: str, brand: dict, title: str) -> int:
    if not re.match(r"https://(www\.youtube\.com/|youtube\.com/|youtu\.be/)\S+$", url):
        raise SystemExit(f"Link khong hop le: {url}")
    done = 0
    for name in ("short.json", "short2.json"):
        p = proj / name
        cfg = load_json(p)
        if cfg is None:
            continue
        cfg["long_url"] = url
        p.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"OK {write_desc(proj, p, cfg, brand, title)}")
        done += 1
    if not done:
        raise SystemExit("Chua co short.json / short2.json.")
    return 0


# ------------------------------------------------------------------ main
def main() -> int:
    ap = argparse.ArgumentParser(description="Cắt short dọc 9:16 từ đoạn cuốn nhất của video truyện ma dài")
    ap.add_argument("project", type=Path, help="thư mục workspace/<ten-video> (chứa .build/)")
    ap.add_argument("--goi-y", action="store_true", help="chỉ in các đoạn gợi ý + ghi nháp short.json")
    ap.add_argument("--kieu-b", action="store_true", help="ghi nháp short2.json kiểu B: vào thẳng cao trào, 25-30 s, không trùng short.json")
    ap.add_argument("--link", default=None, help="link video dài: lưu vào short.json/short2.json và chỉ ghi lại mô tả")
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--config", type=Path, default=None, help="mặc định <project>/short.json")
    ap.add_argument("--ghi-de", action="store_true", help="ghi đè short.json bằng gợi ý mới")
    ap.add_argument("--start", type=float, default=None)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--max", type=float, default=59.0, help="tổng thời lượng tối đa (giây)")
    ap.add_argument("--min-main", type=float, default=25.0)
    ap.add_argument("--fg-zoom", type=float, default=1.25, help="phóng khung 16:9 (cắt bớt 2 mép)")
    ap.add_argument("--crop-top", type=float, default=0.08, help="tỉ lệ dải trên bỏ đi (chứa watermark video dài)")
    ap.add_argument("-o", "--out", type=Path, default=None)
    args = ap.parse_args()

    proj = (args.project.parent if args.project.name == ".build" else args.project).resolve()
    build = proj / ".build"
    tl = load_json(build / "timeline.json")
    if not tl:
        raise SystemExit(f"Chua co {build / 'timeline.json'} — chay piper_timeline.py truoc.")
    script = load_json(proj / "script.json", {}) or {}
    brand = load_json(SKILL / "assets" / "brand.json", {}) or {}
    cues = load_json(proj / "cues.json")
    if args.link:
        return save_link(proj, args.link, brand, script.get("title") or tl.get("title") or "truyện")
    if args.kieu_b and args.config is None:
        args.config = proj / "short2.json"
    title = script.get("title") or tl.get("title") or "truyện"
    total_long = float(tl["total_duration"])
    cfg_path = (args.config or (proj / "short.json")).resolve()
    cfg = load_json(cfg_path, {}) or {}
    sents = flatten(tl)
    spoiler_from = float(cfg.get("spoiler_from") or 0.76 * total_long)

    est_outro = 7.0
    max_main = args.max - est_outro - 4.0
    if args.kieu_b:
        args.min_main, max_main = 19.0, 24.0          # + thẻ cuối 5 s = 25-30 s
        a_cfg = load_json(proj / "short.json", {}) or {}
        spoiler_from = float(cfg.get("spoiler_from") or a_cfg.get("spoiler_from") or spoiler_from)
    cands = suggest(sents, cues, total_long, spoiler_from, args.min_main, max_main, 12 if args.kieu_b else args.top)
    if args.kieu_b:
        a0, a1 = float(a_cfg.get("start", 0)), float(a_cfg.get("end", 0))
        cands = [c for c in cands if c["end"] <= a0 or c["start"] >= a1][:args.top]     # không trùng đoạn của short A
    if not cands and not (cfg.get("start") or args.start is not None):
        raise SystemExit("Khong tim duoc doan phu hop; ghi start/end vao short.json.")

    def show():
        print(f"Video dai {total_long:.0f}s | khong lay tu {spoiler_from:.0f}s (lat mat/ket) | doan chinh {args.min_main:.0f}-{max_main:.0f}s")
        for n, c in enumerate(cands, 1):
            preview = " ".join(s["text"] for s in sents[c["i"]:c["j"] + 1])
            print(f"\n#{n} diem {c['score']} | {c['start']:.1f}-{c['end']:.1f}s ({c['dur']:.1f}s) | chuong: {sents[c['i']]['chapter']}")
            print(f"   moc ({c['hook_at']:.1f}s): {c['hook_sentence']}")
            print(f"   {preview[:420]}{'…' if len(preview) > 420 else ''}")

    if args.goi_y or args.kieu_b or not cfg_path.exists() or args.ghi_de:
        best = cands[0]
        draft = {
            "start": round(best["start"], 2), "end": round(best["end"], 2),
            "hook_text": auto_hook_text(best["hook_sentence"]),
            "hook_voice": default_hook_question(brand, title), "hook_at": best["hook_at"],
            "_cau_dinh_goi_y": best["hook_sentence"],
            "outro_voice": default_outro(brand, title),
            "outro_card": default_card(brand, title),
            "long_url": "",
            "spoiler_from": round(spoiler_from, 1),
            "_goi_y_khac": [{"start": round(c["start"], 2), "end": round(c["end"], 2), "hook_at": c["hook_at"],
                             "diem": c["score"], "moc": c["hook_sentence"]} for c in cands[1:]],
        }
        if args.kieu_b:
            draft.update(kieu="B", hook_voice="", outro_voice="")
        if not cfg_path.exists() or args.ghi_de:
            cfg_path.write_text(json.dumps(draft, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Da ghi nhap {cfg_path} — "
                  + ("VIET LAI hook_text (cau hoi goc khac short A) roi render voi --config." if args.kieu_b else
                     "VIET LAI hook_voice (cau hoi moc rieng cua truyen), hook_text, outro_voice roi chay lai."))
            cfg = draft
        if args.goi_y or args.kieu_b:
            show()
            return 0
        show()

    # ---- đoạn chính (bám mép câu)
    a = float(args.start if args.start is not None else cfg.get("start", cands[0]["start"]))
    b = float(args.end if args.end is not None else cfg.get("end", cands[0]["end"]))
    first = min((s for s in sents if s["end"] > a + 0.05), key=lambda s: abs(s["start"] - a), default=None)
    last = min((s for s in sents if s["start"] < b - 0.05), key=lambda s: abs(s["end"] - b), default=None)
    if first:
        a = first["start"]
    if last:
        b = last["end"]
    t0 = max(0.0, a - 0.2)
    t1 = min(total_long, b + 0.45)
    if b > spoiler_from:
        print(f"! Canh bao: doan chinh vuot qua spoiler_from ({spoiler_from:.0f}s) — de lo dap an, nguoi xem khong can xem video dai.")

    # ---- âm thanh
    mix, msr = read_mono(build / "mix.wav")
    mix = resample_to(mix, msr)
    narr, nsr = read_mono(build / tl.get("narration", "narration.wav"))
    i0, i1 = int(t0 * SR), int(t1 * SR)
    nw = resample_to(narr[int(t0 * nsr):int(t1 * nsr)], nsr)
    mw = mix[i0:i0 + len(nw)]
    nw = nw[:len(mw)]
    gain = float(np.dot(mw, nw) / (np.dot(nw, nw) + 1e-9)) if len(nw) else 1.0   # mức giọng trong mix
    voice_rms = active_rms(nw, SR) * max(gain, 0.05)
    bed_src = None
    library = load_library()
    if cues and cues.get("bed") in library:
        bed_src = cues["bed"]

    def bed(sec: float) -> np.ndarray:
        x = load_sound(library[bed_src], sec) if bed_src else gen_bed(sec)
        x = fade(x, SR, 0.4, 1.6)
        r = float(np.sqrt(np.mean(x ** 2)) + 1e-9)
        return x * (voice_rms * 10 ** (-15 / 20) / r)

    hook_voice = cfg.get("hook_voice", default_hook_question(brand, title))
    intro = np.zeros(0, dtype=np.float32)
    intro_subs: list[dict] = []
    hook_frame_t = None
    if hook_voice == "clip":
        hat = float(cfg.get("hook_at", cands[0]["hook_at"] if cands else a))
        hs = min(sents, key=lambda s: abs(s["start"] - hat))
        x0, x1 = max(0.0, hs["start"] - 0.06), hs["end"] + 0.3
        intro = fade(mix[int(x0 * SR):int(x1 * SR)].copy(), SR, 0.03, 0.25)
        intro_subs = [dict(hs, start=hs["start"] - x0, end=hs["end"] - x0)]
        hook_frame_t = (hs["start"] + hs["end"]) / 2
    elif isinstance(hook_voice, str) and hook_voice.strip():
        q = hook_voice.strip()
        if not q.endswith("?"):
            print("! hook_voice nen la CAU HOI (ket thuc bang '?') de giu chan nguoi xem.")
        v, marks = tts(q, script, build / "short" / "tts")
        v = v * (voice_rms / (active_rms(v, SR) + 1e-9)) * 1.06    # câu hỏi nhỉnh hơn giọng kể một chút
        lead, tail = 0.08, 0.42                                     # vào câu hỏi gần như ngay khung đầu
        n_in = int((lead + len(v) / SR + tail) * SR)
        intro = fit(bed(n_in / SR), n_in)
        s = int(lead * SR)
        intro[s:s + len(v)] += v
        rz = gen_riser(n_in / SR) * (voice_rms * 10 ** (-13 / 20))  # căng dần, đập vào đoạn chính
        intro += fit(rz, n_in)
        intro_subs = [dict(m, start=m["start"] + lead, end=m["end"] + lead, label=None) for m in marks]
        hook_frame_t = float(cfg.get("hook_at") or (t0 + t1) / 2)
    if len(intro):
        intro = fit(intro, frames(len(intro) / SR) * SR // FPS)

    main = fade(mix[i0:i1].copy(), SR, 0.12, 0.6)
    main = fit(main, frames(len(main) / SR) * SR // FPS)
    if len(intro):   # cú "đập" nối móc -> đoạn chính
        h = gen_hit() * (voice_rms * 10 ** (-6 / 20))
        main[: len(h)] += h[: len(main)]

    outro = np.zeros(0, dtype=np.float32)
    outro_marks: list[dict] = []
    otext = cfg.get("outro_voice", default_outro(brand, title))
    card = [x for x in (cfg.get("outro_card") or default_card(brand, title)) if str(x).strip()]
    if (isinstance(otext, str) and otext.strip()) or card:
        v = np.zeros(0, dtype=np.float32)
        if isinstance(otext, str) and otext.strip():
            try:
                v, outro_marks = tts(otext, script, build / "short" / "tts")
                v = v * (voice_rms / (active_rms(v, SR) + 1e-9))
            except SystemExit as exc:
                print(f"! Khong doc duoc outro bang Piper ({exc}); chi de the chu.")
                v, outro_marks = np.zeros(0, dtype=np.float32), []
        lead = 0.45
        dur = max(5.0, lead + len(v) / SR + 1.6)
        n = frames(dur) * SR // FPS
        outro = bed(n / SR)[:n]
        g = gen_gong(82.0) * (voice_rms * 10 ** (-12 / 20))
        outro[: len(g)] += g[: n]
        s = int(lead * SR)
        outro[s:s + len(v)] += v[: max(0, n - s)]
        outro_marks = [dict(m, start=m["start"] + lead, end=m["end"] + lead, label=None) for m in outro_marks]

    d_in, d_main, d_out = len(intro) / SR, len(main) / SR, len(outro) / SR
    audio = np.concatenate([intro, main, outro]).astype(np.float32)
    pk = float(np.abs(audio).max()) or 1.0
    audio *= min(1.0, 0.89 / pk)
    work = build / "short"
    work.mkdir(parents=True, exist_ok=True)
    sf.write(str(work / "short_audio.wav"), np.stack([audio, audio], axis=1), SR, subtype="PCM_16")
    total = len(audio) / SR

    # ---- phụ đề + chữ
    rows = []
    rows += sub_rows(intro_subs, 0.0, 0.0, d_in)
    rows += sub_rows([s for s in sents if s["end"] > t0 and s["start"] < t1], d_in - t0, d_in, d_in + d_main)
    rows += sub_rows(outro_marks, d_in + d_main, d_in + d_main, total)
    t_out = d_in + d_main if d_out else total
    (work / "short.ass").write_text(build_ass(cfg, brand, title, sub_events(rows), t_out, total), encoding="utf-8-sig")
    fonts = work / "fonts"
    fonts.mkdir(exist_ok=True)
    for f in (SKILL / "assets" / "fonts").glob("*.ttf"):
        if not (fonts / f.name).exists():
            shutil.copy2(f, fonts / f.name)

    # ---- hình
    src = build / "picture.mp4"
    crop_bottom = 0.0
    if not src.exists():
        src = proj / "video.mp4"
        crop_bottom = 0.18    # video.mp4 đã burn phụ đề ngang: bỏ dải đáy
        print("! Khong co .build/picture.mp4 — dung video.mp4 va cat bo dai phu de cu o day.")
    if not src.exists():
        raise SystemExit("Chua co picture.mp4 / video.mp4 — xuat video dai truoc.")

    def grab(t: float, name: str) -> Path:
        p = work / name
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0.0, t):.3f}", "-i", str(src),
                        "-frames:v", "1", str(p)], check=True)
        return p

    inputs, chains, labels = [], [], []
    k = 0
    if d_in:
        # hình chuyển động ngay từ khung đầu (khung đứng làm người xem lướt qua); không lấn sang đoạn lật mặt
        hv0 = max(0.0, min(hook_frame_t if hook_frame_t is not None else t0, spoiler_from - d_in, total_long - d_in))
        inputs += ["-ss", f"{hv0:.3f}", "-t", f"{d_in:.4f}", "-i", str(src)]
        chains.append(f"[{k}:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=duration={d_in:.4f},setpts=PTS-STARTPTS,"
                      f"scale=2560:1440,setsar=1,zoompan=z='1+0.0014*on':x='iw/2-(iw/zoom/2)':"
                      f"y='ih/2-(ih/zoom/2)':d=1:s=1280x720:fps={FPS},format=yuv420p[p{k}]")
        labels.append(f"[p{k}]")
        k += 1
    inputs += ["-ss", f"{t0:.3f}", "-t", f"{d_main:.4f}", "-i", str(src)]
    chains.append(f"[{k}:v]fps={FPS},scale=1280:720,setsar=1,format=yuv420p,trim=duration={d_main:.4f}[p{k}]")
    labels.append(f"[p{k}]")
    k += 1
    if d_out:
        ep = grab(t1 - 0.1, "end.png")
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d_out:.4f}", "-i", str(ep)]
        chains.append(f"[{k}:v]scale=1280:720,setsar=1,format=yuv420p[p{k}]")
        labels.append(f"[p{k}]")
        k += 1
    inputs += ["-i", str(work / "short_audio.wav")]
    # bỏ dải trên (watermark góc phải của video dài sẽ bị cắt cụt khi phóng to; short đã có kicker riêng)
    y_top = int(round(720 * args.crop_top / 2) * 2)
    src_h = int(round(720 * (1 - crop_bottom - args.crop_top) / 2) * 2)
    sw = int(round(W * args.fg_zoom / 2) * 2)
    sh = int(round(src_h * sw / 1280 / 2) * 2)
    fc = ";".join(chains) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=1:a=0[base];" \
        f"[base]crop=1280:{src_h}:0:{y_top},split[b1][b2];" \
        f"[b1]scale=-2:{H},crop={W}:{H},boxblur=26:2,eq=brightness=-0.16:saturation=0.7[bg];" \
        f"[b2]scale={sw}:{sh},crop={W}:{sh}[fg];" \
        f"[bg][fg]overlay=0:{FG_Y},ass=short.ass:fontsdir=fonts,format=yuv420p[v];" \
        f"[{k}:a]loudnorm=I=-15:TP=-1.5:LRA=9,aresample=44100[a]"
    out = args.out or (proj / "short.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS), "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-t", f"{total:.3f}", "-movflags", "+faststart",
           str(out.resolve())]
    print(f"Render short {total:.1f}s (moc {d_in:.1f}s + doan chinh {d_main:.1f}s [{t0:.1f}-{t1:.1f}] + the cuoi {d_out:.1f}s) ...")
    r = subprocess.run(cmd, cwd=str(work), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stderr[-2000:])
        raise SystemExit("ffmpeg loi khi render short.")

    # ---- mô tả đăng short
    desc_path = write_desc(proj, cfg_path, cfg, brand, title)
    pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height",
                         "-of", "compact", str(out)], capture_output=True, text=True)
    print(f"OK {out}\n{pr.stdout.strip()}\nOK {desc_path}")
    if total > 60.5:
        print(f"! Short dai {total:.1f}s > 60s: TikTok/Reels van nhan, nhung nen rut doan chinh de duoi 60s.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
