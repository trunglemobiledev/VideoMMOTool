"""Thu lời thử bằng Piper cho phim.js, kèm MỐC TỪNG TỪ thật lấy từ mô hình (không đoán).

  python -X utf8 thu_giong.py du-an [id_canh ...]     # chỉ thu cảnh thiếu, hoặc cảnh nêu tên; gồm cả PHIM.kho

Mỗi cảnh ra <thu-muc>/tieng/<id>.wav và <id>.json = [[từ, bắt đầu, kết thúc], ...] tính theo giây trong tệp.
Thu người thật: đặt đúng tên tệp wav đó; không có .json thì bộ dựng tự ước lượng theo khoảng lặng.

phim.js: giong: { ke: ['taian2', 1.0], man: ['ngoc_huyen', 1.05] }   (số lớn = đọc chậm)
         doc_thay: { 'P/S': 'pê ét' }                                  (cách đọc, không đổi phụ đề)
         cảnh: nguoi: 'ke', toc_do: 0.95 (tùy chọn)
"""
import json, re, sys
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, str(Path(__file__).parent))


def tim_giong():
    for p in [Path.cwd(), *Path(__file__).resolve().parents]:
        for q in (p / 'data/piper', p / 'VideoMMO/data/piper'):
            if q.is_dir():
                return q
    sys.exit('Không thấy thư mục data/piper.')


def vb(n):
    b = b''
    while n > 127:
        b += bytes([n & 127 | 128]); n >>= 7
    return b + bytes([n])


def mo_moc(duong):
    """Thêm đầu ra 'độ dài từng âm' bằng cách nối protobuf vào cuối tệp trong bộ nhớ. Tệp gốc giữ nguyên."""
    import onnxruntime as ort
    from piper_tts import PiperVoice
    voice = PiperVoice.load(duong)
    goc = Path(duong).read_bytes()
    ten = sorted(set(re.findall(rb'/?[\w/.]*Ceil_output_0', goc)), key=len)
    for t in ten:
        t = t[t.find(b'/'):] if b'/' in t else t
        out = b'\x0a' + vb(len(t)) + t
        g = b'\x62' + vb(len(out)) + out
        try:
            o = ort.SessionOptions(); o.intra_op_num_threads = 4
            voice.session = ort.InferenceSession(goc + b'\x3a' + vb(len(g)) + g, o, providers=['CPUExecutionProvider'])
            return voice, True
        except Exception:
            continue
    return voice, False


def sach(loi):
    return re.sub(r'\s+', ' ', re.sub(r'[*\[\]]', '', loi).replace('|', ' ')).strip()


def main():
    from piper_tts import SynthesisConfig
    from trang import mo, trinh_duyet
    da = Path(sys.argv[1]).resolve(); chon = set(sys.argv[2:])
    with trinh_duyet() as b:
        g, _, _ = mo(b, da, nap=False); phim = g.evaluate('JSON.parse(JSON.stringify({...PHIM, canh: [...tatCaCanh().values()]}))')
    ra = da / 'tieng'; ra.mkdir(exist_ok=True)
    kho = tim_giong(); nap = {}
    for c in phim['canh']:
        w = ra / (c['id'] + '.wav')
        if not c.get('loi') or c.get('tieng') or (w.exists() and c['id'] not in chon) or (chon and c['id'] not in chon):
            continue
        g = phim['giong'][c.get('nguoi', 'ke')]; ten, toc = (g, 1.0) if isinstance(g, str) else g
        if ten not in nap:
            nap[ten] = mo_moc(kho / (ten + '.onnx'))
        voice, co_moc = nap[ten]
        # Đọc từng từ hiển thị -> chuỗi đọc, để mốc trả về đúng từ trên phụ đề
        tu = sach(c['loi']).split(' ')
        doc = ' '.join(tu)
        for a, b in phim.get('doc_thay', {}).items():
            doc = doc.replace(a, b.replace(' ', '\u2060'))   # giữ một từ hiện = một cụm đọc
        cum = [x.replace('\u2060', ' ').replace('…', ',') for x in doc.split(' ')]
        if len(cum) != len(tu):
            sys.exit(f"{c['id']}: khoá doc_thay có dấu cách phải thay bằng cụm cùng số từ")
        cfg = SynthesisConfig(length_scale=toc * c.get('toc_do', 1), noise_scale=.5, noise_w_scale=.45)
        manh = list(voice.synthesize(' '.join(cum), cfg, include_alignments=co_moc))
        sr = manh[0].sample_rate; x = np.concatenate([m.audio_float_array for m in manh])
        moc = []
        if co_moc and all(m.phoneme_alignments for m in manh):
            nhom, t = [], 0        # nhóm âm theo dấu cách = từng tiếng đọc
            for m in manh:
                cur = None
                for a in m.phoneme_alignments:
                    n = a.num_samples
                    if a.phoneme in ' ^$_' or not a.phoneme.strip():
                        if cur: nhom.append(cur); cur = None
                    elif a.phoneme in ',.?!:;…"“”':
                        if cur: nhom.append(cur); cur = None
                    else:
                        cur = [cur[0], t + n] if cur else [t, t + n]
                    t += n
                if cur: nhom.append(cur)
            dem = [len(re.findall(r'\w+', q)) for q in cum]
            if sum(dem) == len(nhom):
                i = 0
                for q, k in zip(tu, dem):
                    if k: moc.append([q, nhom[i][0], nhom[i + k - 1][1]]); i += k
                    else: moc.append([q, moc[-1][2] if moc else 0, moc[-1][2] if moc else 0])
        to = np.flatnonzero(abs(x) > .012); a = max(0, to[0] - int(.04 * sr)); b = min(len(x), to[-1] + int(.07 * sr))
        x = x[a:b]; k = int(.005 * sr); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
        sf.write(w, x, sr)
        js = w.with_suffix('.json')
        if moc:
            js.write_text(json.dumps([[q, round(max(0, s - a) / sr, 3), round(min(b - a, e - a) / sr, 3)] for q, s, e in moc], ensure_ascii=False), encoding='utf8')
        elif js.exists():
            js.unlink()
        print(f"{c['id']:<12}{len(x) / sr:5.2f}s  {'mốc thật' if moc else 'KHÔNG có mốc (sẽ ước lượng)'}  {' '.join(cum)}", flush=True)


if __name__ == '__main__':
    main()
