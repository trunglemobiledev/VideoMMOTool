"""Mở phim.js của dự án trong Chrome ẩn, phục vụ tệp từ đĩa, không cần máy chủ."""
import contextlib, json, mimetypes, sys
from pathlib import Path
import numpy as np, soundfile as sf

SKILL = Path(__file__).resolve().parents[1]


def moc_tieng(da):
    """Đọc tieng/*.wav + *.json: độ dài, mốc từ, độ to theo 1/60 giây (để nhép miệng)."""
    ra = {}
    for w in sorted((da / 'tieng').glob('*.wav')):
        x, sr = sf.read(w); x = x if x.ndim == 1 else x.mean(1); n = sr // 60
        e = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)); e = np.convolve(e, [.25, .5, .25], 'same')
        e = np.clip((e / (np.percentile(e, 92) + 1e-6) - .12) / .88, 0, 1)
        j = w.with_suffix('.json'); tu = json.loads(j.read_text('utf8')) if j.exists() else None
        ra[w.stem] = dict(dai=len(x) / sr, tu=tu, env=[round(float(v), 2) for v in e], _x=(x, sr))
    return ra


def uoc_luong(loi, dai, x=None):
    """Không có mốc thật: chia theo số chữ, ngắt ở dấu câu."""
    import re
    tu = re.sub(r'\s+', ' ', re.sub(r'[*\[\]]', '', loi).replace('|', ' ')).strip().split(' ')
    nang = [.75 + .06 * min(len(t), 8) for t in tu]; nghi = [.9 if t[-1] in '.!?…' else .55 if t[-1] in ',:;' else 0 for t in tu]; nghi[-1] = 0
    k = dai / (sum(nang) + sum(nghi)); t = 0; o = []
    for w, a, b in zip(tu, nang, nghi):
        o.append([w, round(t, 3), round(t + a * k, 3)]); t += (a + b) * k
    return o


@contextlib.contextmanager
def trinh_duyet():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = None
        for ch in ('chrome', 'msedge', None):
            try:
                b = p.chromium.launch(channel=ch, headless=True, args=['--disable-gpu', '--disable-background-timer-throttling', '--disable-renderer-backgrounding']); break
            except Exception as e:
                loi = e
        if not b:
            sys.exit(f'Không mở được Chrome: {loi}')
        try:
            yield b
        finally:
            b.close()


def mo(b, da, ti_le=1., nap=True, ban=None):
    g = b.new_page(); loi = []
    g.on('pageerror', lambda e: loi.append(str(e))); g.on('console', lambda m: print('  [trang]', m.text, flush=True) if m.type in ('log', 'warning') else None)

    def r(rt):
        u = rt.request.url.split('phim.local', 1)[1].split('?')[0]
        from urllib.parse import unquote
        u = unquote(u)
        f = SKILL / u[7:] if u.startswith('/skill/') else da / u[7:] if u.startswith('/du-an/') else None
        if not f or not f.is_file():
            return rt.fulfill(status=404, body='')
        rt.fulfill(status=200, body=f.read_bytes(), content_type=(mimetypes.guess_type(f.name)[0] or 'application/octet-stream') if f.suffix != '.js' else 'text/javascript; charset=utf-8')
    g.route('**/*', r); g.goto('http://phim.local/skill/assets/dong-co/trang.html')
    co = g.evaluate('!!window.PHIM'); g.wait_for_timeout(50)
    if loi or not co:
        sys.exit('phim.js lỗi: ' + (loi[0] if loi else 'chưa gán window.PHIM'))
    try:
        g.evaluate('b=>chonBan(b)', ban or '')
    except Exception as e:
        sys.exit('phim.js lỗi: ' + str(e).split('\n')[0])
    if not nap:
        return g, None, None
    phim = g.evaluate('JSON.parse(JSON.stringify(PHIM))'); m = moc_tieng(da)
    for c in phim['canh']:
        if not c.get('loi'):
            continue
        t = m.setdefault(c['id'], dict(dai=max(.8, len(c['loi'].replace('|', ' ').split()) / 4.3), tu=None, env=[], _x=None))
        if not t['tu']:
            t['tu'] = uoc_luong(c['loi'], t['dai']); t['doan'] = True
            if not t['env']:
                t['env'] = [round(.5 + .5 * float(np.sin(i / 60 * 26)), 2) for i in range(int(t['dai'] * 60))]
    try:
        tt = g.evaluate('([m,s])=>mo_phim(m,s)', [{k: {a: b for a, b in v.items() if a[0] != '_'} for k, v in m.items()}, ti_le])
    except Exception as e:
        sys.exit('phim.js lỗi: ' + str(e).split('\n')[0])
    return g, dict(phim=phim, moc=m, **tt), loi
