"""Xử lý chữ Thái dùng chung cho các script của skill video-truyen-ma-thai.

- vlen():           độ dài HIỂN THỊ (bỏ dấu nguyên âm trên/dưới và dấu thanh — chúng không chiếm bề ngang)
- words():          tách từ tiếng Thái bằng TLTK (tiếng Thái viết liền, không có khoảng trắng giữa các từ)
- syllables():      đếm âm tiết (đo tốc độ đọc: âm tiết/giây)
- split_sentences(): cắt đoạn thành các câu/vế vừa 1 dòng phụ đề + 1 lần đọc Piper
- tts_text():       chuẩn hoá chữ trước khi đưa cho Piper (số -> chữ Thái, khai triển ๆ, bỏ ký hiệu,
                    lọc ký tự mà model MMS không có)

Cần trong .venv: pythainlp (Apache-2.0, tách từ/âm tiết), tltk (MIT) và unicode-rbnf (MIT) — hai
gói sau là thứ Piper cần để đọc giọng tsync2.
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache

THAI_RE = re.compile(r"[\u0E00-\u0E7F]")
LATIN_RE = re.compile(r"[A-Za-z]")
ZERO_WIDTH = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff"), None)
THAI_DIGITS = str.maketrans("๐๑๒๓๔๕๖๗๘๙", "0123456789")
MAI_YAMOK = "ๆ"
# ký tự đứng trước phụ âm (เ แ โ ใ ไ) và ký tự đi sau (ะ า ำ ๅ ๆ) — không được tách khỏi phụ âm khi xuống dòng
THAI_LEAD = set("เแโใไ")
THAI_FOLLOW = set("ะาำๅๆ")


def vlen(text: str) -> int:
    """Số ký tự chiếm bề ngang (dấu nguyên âm trên/dưới, dấu thanh không tính)."""
    return sum(1 for c in text if unicodedata.category(c) != "Mn" and c not in "\u200b\ufeff")


def is_thai(text: str) -> bool:
    return bool(THAI_RE.search(text or ""))


# ------------------------------------------------------------------ tách từ / âm tiết
@lru_cache(maxsize=1)
def _pythainlp():
    try:
        from pythainlp.tokenize import syllable_tokenize, word_tokenize  # noqa: PLC0415
        return word_tokenize, syllable_tokenize
    except Exception:  # noqa: BLE001
        return None


@lru_cache(maxsize=1)
def _tltk():
    try:
        from tltk import nlp  # noqa: PLC0415  (nạp từ điển ~3 s, chỉ nạp 1 lần)
        return nlp
    except Exception:  # noqa: BLE001
        return None


@lru_cache(maxsize=4096)
def _seg_chunk(chunk: str) -> tuple[str, ...]:
    """Tách từ 1 cụm không có khoảng trắng. Ưu tiên PyThaiNLP newmm (theo từ điển, chuẩn hơn);
    TLTK chỉ là dự phòng — TLTK hay tách sai (vd 'ลากช้า' -> 'ลา|กช้า')."""
    pt = _pythainlp()
    if pt is not None:
        toks = [t for t in pt[0](chunk, engine="newmm", keep_whitespace=False) if t]
        return tuple(toks) or (chunk,)
    nlp = _tltk()
    if nlp is None:
        return (chunk,)
    out = []
    for tok in nlp.word_segment(chunk).split("|"):
        tok = tok.replace("<s/>", "")
        if tok:
            out.append(tok)
    return tuple(out) or (chunk,)


def words(text: str) -> list[str]:
    """Danh sách token: từ tiếng Thái, từ Latin/số, và " " cho mỗi khoảng trắng gốc."""
    toks: list[str] = []
    for part in re.split(r"(\s+)", text or ""):
        if not part:
            continue
        if part.isspace():
            toks.append(" ")
        elif is_thai(part):
            toks.extend(_seg_chunk(part))
        else:
            toks.append(part)
    return toks


@lru_cache(maxsize=4096)
def syllables(text: str) -> int:
    """Số âm tiết tiếng Thái; chữ Latin/số tính mỗi từ 1 âm tiết; ๆ tính như 1 âm tiết đọc lặp."""
    pt = _pythainlp()
    nlp = _tltk() if pt is None else None
    n = 0
    for part in re.split(r"\s+", text or ""):
        if not part:
            continue
        if is_thai(part) and (pt is not None or nlp is not None):
            core = part.replace(MAI_YAMOK, "")
            if pt is not None:
                syl = [s for s in pt[1](core) if s.strip() and is_thai(s)]
            else:
                syl = [s for s in nlp.syl_segment(core).replace("<s/>", "~").split("~") if s.strip() and is_thai(s)]
            n += len(syl) + part.count(MAI_YAMOK)
        else:
            n += max(1, len(re.findall(r"[A-Za-z0-9]+", part)))
    return n


# ------------------------------------------------------------------ số -> chữ
@lru_cache(maxsize=1)
def _rbnf():
    try:
        from unicode_rbnf import RbnfEngine  # noqa: PLC0415
        return RbnfEngine.for_language("th")
    except Exception:  # noqa: BLE001
        return None


def number_words(n: int) -> str:
    eng = _rbnf()
    if eng is None:
        return str(n)
    r = eng.format_number(n)
    txt = getattr(r, "text", r)
    return str(txt).translate(ZERO_WIDTH)


def spell_numbers(text: str) -> str:
    """2526 -> สองพันห้าร้อยยี่สิบหก ; 3.5 -> สามจุดห้า ; 1,000 -> หนึ่งพัน ; ๑๒ -> สิบสอง ; 50% -> ห้าสิบเปอร์เซ็นต์"""
    t = (text or "").translate(THAI_DIGITS)
    t = re.sub(r"(\d+)\s*%", lambda m: m.group(1) + " เปอร์เซ็นต์", t)
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)

    def dec(m):
        a, b = m.group(1), m.group(2)
        return number_words(int(a)) + "จุด" + "".join(number_words(int(c)) for c in b)

    t = re.sub(r"(\d+)\.(\d+)", dec, t)
    return re.sub(r"\d+", lambda m: number_words(int(m.group(0))), t)


# ------------------------------------------------------------------ ๆ
def expand_mai_yamok(text: str) -> str:
    """จริงๆ -> จริงจริง ; เด็ก ๆ -> เด็กเด็ก (lặp lại từ ngay trước)."""
    if MAI_YAMOK not in (text or ""):
        return text

    def rep(m: re.Match) -> str:
        chunk = m.group(1)
        # tách lại cụm đứng trước ๆ (không kèm ๆ) rồi lặp đúng TỪ CUỐI của cụm
        toks = list(_seg_chunk(chunk)) if is_thai(chunk) else chunk.split()
        return chunk + (toks[-1] if toks else "")

    return re.sub(r"(\S+?)\s?" + MAI_YAMOK, rep, text).replace(MAI_YAMOK, "")


# ------------------------------------------------------------------ chuẩn hoá cho Piper
_DROP = re.compile(r"[\"“”‘’«»()\[\]{}*#_~^`|<>/\\=+@&]")


def presegment(text: str) -> str:
    """Chèn khoảng trắng giữa các từ (PyThaiNLP). Dùng cho giọng tsync2: bộ đọc âm của Piper đưa
    từng cụm chữ Thái liền cho TLTK, mà TLTK tự tách từ hay sai; với tsync2 khoảng trắng chỉ là
    ranh giới từ, không thành khoảng nghỉ."""
    return re.sub(r"\s+", " ", "".join(t if t == " " else f" {t} " for t in words(text))).strip()


def tts_text(text: str, allowed: set[str] | None = None, preseg: bool = False) -> tuple[str, str]:
    """Trả về (chữ đưa cho Piper, các ký tự bị bỏ vì model không có).

    allowed = tập ký tự trong phoneme_id_map của model kiểu "text" (MMS). Giọng tsync2
    (phoneme_type "thai") để None + preseg=True: Piper tự đọc âm, script khai triển số, ๆ và
    tách sẵn từng từ.
    """
    t = (text or "").translate(ZERO_WIDTH)
    t = t.replace("…", " ").replace("...", " ").replace("—", " ").replace("–", " ")
    t = spell_numbers(t)
    t = expand_mai_yamok(t)
    t = t.replace("ฯ", "")
    t = _DROP.sub(" ", t)
    dropped = ""
    if allowed is not None:
        bad = sorted({c for c in t if c not in allowed and not c.isspace()})
        dropped = "".join(bad)
        if bad:
            t = "".join(c if (c in allowed or c.isspace()) else " " for c in t)
    t = re.sub(r"\s+", " ", t).strip()
    if preseg:
        t = presegment(t)
    return t, dropped


# ------------------------------------------------------------------ cắt câu
_HARD = re.compile(r"(?<=[.!?])\s+|\n+")


def _split_long_run(run: str, max_vis: int) -> list[str]:
    """Một cụm không có khoảng trắng mà dài quá: cắt ở ranh giới từ."""
    out, cur = [], ""
    for w in words(run):
        if cur and vlen(cur) + vlen(w) > max_vis:
            out.append(cur)
            cur = w
        else:
            cur += w
    if cur:
        out.append(cur)
    return out


def split_sentences(text: str, max_vis: int = 58, min_vis: int = 12) -> list[tuple[str, bool]]:
    """Cắt đoạn văn Thái thành các câu/vế để đọc và làm phụ đề.

    Tiếng Thái không dùng dấu chấm: người viết ngắt câu/vế bằng KHOẢNG TRẮNG. Quy tắc:
      - xuống dòng, hoặc . ! ? + khoảng trắng  -> ngắt CỨNG (nghỉ sentence_silence)
      - khoảng trắng                          -> ngắt MỀM: gom các vế liền nhau tới ~max_vis ký tự
                                                  hiển thị rồi mới tách (nghỉ clause_silence ngắn)
    Trả về [(câu, ngắt_cứng_sau_câu)].
    """
    text = re.sub(r"[ \t\u00a0]+", " ", (text or "").strip())
    out: list[tuple[str, bool]] = []
    for block in [b.strip() for b in _HARD.split(text) if b and b.strip()]:
        clauses: list[str] = []
        for c in block.split(" "):
            if not c:
                continue
            clauses.extend(_split_long_run(c, int(max_vis * 1.3)) if vlen(c) > max_vis * 1.3 else [c])
        cur = ""
        pieces: list[str] = []
        for c in clauses:
            cand = (cur + " " + c).strip()
            if cur and vlen(cand) > max_vis:
                pieces.append(cur)
                cur = c
            else:
                cur = cand
        if cur:
            if pieces and vlen(cur) < min_vis:
                pieces[-1] = pieces[-1] + " " + cur   # mảnh cuối quá ngắn -> gộp lên
            else:
                pieces.append(cur)
        for i, p in enumerate(pieces):
            out.append((p, i == len(pieces) - 1))
    return out


# ------------------------------------------------------------------ xuống dòng phụ đề
def wrap_lines(text: str, width: int, max_lines: int = 2) -> list[str]:
    """Chia text thành ≤ max_lines dòng, mỗi dòng ~≤ width ký tự hiển thị, chỉ cắt ở ranh giới từ.
    Ưu tiên cắt ở khoảng trắng gốc, 2 dòng cân nhau."""
    text = text.strip()
    if vlen(text) <= width or max_lines <= 1:
        return [text]
    toks = words(text)
    # các điểm có thể cắt: sau mỗi token (không cắt trước ๆ / ký tự đi sau)
    best = None
    acc = ""
    for i in range(len(toks) - 1):
        acc += toks[i]
        nxt = toks[i + 1]
        if nxt and (nxt[0] in THAI_FOLLOW or unicodedata.category(nxt[0]) == "Mn"):
            continue
        l1, l2 = acc.strip(), "".join(toks[i + 1:]).strip()
        if not l1 or not l2:
            continue
        if vlen(l1) <= width + 3 and vlen(l2) <= width + 3:
            score = abs(vlen(l1) - vlen(l2)) + (0 if toks[i] == " " or nxt == " " else 4)
            if best is None or score < best[0]:
                best = (score, [l1, l2])
    if best:
        return best[1]
    # quá dài cho 2 dòng: cắt tham lam
    lines, cur = [], ""
    for tok in toks:
        if cur and vlen(cur + tok) > width:
            lines.append(cur.strip())
            cur = tok
        else:
            cur += tok
    if cur.strip():
        lines.append(cur.strip())
    return lines
