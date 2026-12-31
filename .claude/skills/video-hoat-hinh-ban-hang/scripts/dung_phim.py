"""Dựng phim.js thành MP4 dọc.

  python -X utf8 dung_phim.py xem  du-an [--canh id,id] [--moi 4] [--giay 3.2,5.1] [--ban ten]   # bảng khung hình để soi
  python -X utf8 dung_phim.py dung du-an [--nhap] [--luong 6] [--canh id,id] [--ban ten|a,b|het]   # xuất MP4 (--nhap: 540x960)

Cảnh chưa có tiếng vẫn xem được: mốc từ khi đó là ước lượng.
"""
import argparse, base64, json, math, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from trang import mo, trinh_duyet


def doan(a):
    da, i0, i1, tl, tep, crf, ban = a
    with trinh_duyet() as b:
        g, info, loi = mo(b, Path(da), tl, ban=ban)
        p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'mjpeg', '-r', str(info['fps']), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-threads', '2', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', '60', tep], stdin=subprocess.PIPE)
        for i in range(i0, i1):
            p.stdin.write(base64.b64decode(g.evaluate('i=>anh(i)', i)))
        p.stdin.close()
        if p.wait() or loi:
            raise RuntimeError('Lỗi dựng: ' + str(loi))
    return tep


def srt(sk, f):
    tc = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000); o = []
    for c in sk['canh']:
        for a, b, s in c['cum']: o.append(f"{len(o) + 1}\n{tc(c['bat_dau'] + a)} --> {tc(c['bat_dau'] + b)}\n{s}\n")
    f.write_text('\n'.join(o), encoding='utf8')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('lenh', choices=['xem', 'dung']); ap.add_argument('du_an'); ap.add_argument('--canh', default=''); ap.add_argument('--moi', type=int, default=4); ap.add_argument('--giay', default=''); ap.add_argument('--nhap', action='store_true'); ap.add_argument('--luong', type=int, default=min(6, max(2, (os.cpu_count() or 4) // 3))); ap.add_argument('--ra', default=''); ap.add_argument('--ban', default='', help='tên bản trong PHIM.ban, nhiều bản cách nhau dấu phẩy, hoặc: het')
    o = ap.parse_args(); da = Path(o.du_an).resolve()
    if o.ban == 'het' or ',' in o.ban:   # lần lượt từng bản, tiếng dùng chung
        with trinh_duyet() as b: co = mo(b, da, nap=False)[0].evaluate("chonBan('')")
        for x in co if o.ban == 'het' else o.ban.split(','):
            k = [a for a in sys.argv if not a.startswith('--ban')]; k = [a for a in k if a != o.ban]
            if subprocess.run([sys.executable, '-X', 'utf8', *k, '--ban', x]).returncode: sys.exit(f'Dừng ở bản {x}')
        return
    chon = [x for x in o.canh.split(',') if x]
    tam = da / 'tam' / o.ban; tam.mkdir(parents=True, exist_ok=True); t0 = time.time()
    with trinh_duyet() as b:
        g, info, loi = mo(b, da, .3 if o.lenh == 'xem' else 1, ban=o.ban); sk = g.evaluate('suKien()'); fps = info['fps']; (tam / 'su-kien.json').write_text(json.dumps(sk, ensure_ascii=False, indent=1), encoding='utf8')
        doan_ = [c for c, v in info['moc'].items() if v.get('doan')]
        if doan_: print('Mốc từ ước lượng ở:', ', '.join(doan_))
        if o.lenh == 'xem':
            import io
            from PIL import Image, ImageDraw, ImageFont
            f1 = ImageFont.truetype(str(Path(__file__).resolve().parents[1] / 'assets/fonts/BeVietnamPro-ExtraBold.ttf'), 15); H = []
            if o.giay: H = [(f'{float(x):.2f}s', int(float(x) * fps)) for x in o.giay.split(',')]
            else:
                for c in sk['canh']:
                    if chon and c['id'] not in chon: continue
                    for k in range(o.moi): t = c['bat_dau'] + c['dai'] * (k + .5) / o.moi; H.append((f"{c['id']} {t:.1f}s", int(t * fps)))
            cot = 8; S = []
            for z in range(0, len(H), 32):
                n = H[z:z + 32]; im = Image.new('RGB', (cot * 244, -(-len(n) // cot) * 454), '#111'); d = ImageDraw.Draw(im)
                for j, (ten, i) in enumerate(n): a = Image.open(io.BytesIO(base64.b64decode(g.evaluate('i=>anh(i,.9)', min(i, info['khung'] - 1))))).resize((240, 427)); im.paste(a, (j % cot * 244, j // cot * 454 + 22)); d.text((j % cot * 244 + 3, j // cot * 454 + 2), ten, '#ffd84a', font=f1)
                q = tam / f'xem-{z // 32 + 1}.jpg'; im.save(q, quality=90); S.append(q)
            if loi: sys.exit('Lỗi: ' + loi[0])
            print(f"{info['khung'] / fps:.2f}s, {len(sk['canh'])} cảnh ->", *S); return
    from am_thanh import tron
    tron(da, info, sk, tam / 'am.wav'); goc = da.name + ('-' + o.ban if o.ban else ''); ten = goc + ('-nhap' if o.nhap else ''); i0, i1 = 0, info['khung']
    if chon: c = [c for c in sk['canh'] if c['id'] in chon]; i0, i1 = round(c[0]['bat_dau'] * fps), round((c[-1]['bat_dau'] + c[-1]['dai']) * fps); ten += '-' + chon[0]
    L = max(1, o.luong); n = i1 - i0; m = max(L, min(L * 3, n // 40 or 1)); moc = [i0 + n * k // m for k in range(m + 1)]
    V = [(str(da), a, b_, .5 if o.nhap else 1, str(tam / f'd{k:02d}.mp4'), 22 if o.nhap else 17, o.ban) for k, (a, b_) in enumerate(zip(moc, moc[1:])) if b_ > a]
    with ProcessPoolExecutor(L) as ex:
        for k, _ in enumerate(ex.map(doan, V)): print(f'  {k + 1}/{len(V)} đoạn, {time.time() - t0:.0f}s', flush=True)
    (tam / 'ds.txt').write_text(''.join(f"file '{Path(v[4]).name}'\n" for v in V), encoding='utf8'); ra = Path(o.ra) if o.ra else da / (ten + '.mp4')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(tam / 'ds.txt'), '-ss', str(i0 / fps), '-t', str(n / fps), '-i', str(tam / 'am.wav'), '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(ra)], check=True)
    if not chon: srt(sk, da / (goc + '.srt'))
    for v in V: Path(v[4]).unlink()
    print(f'XONG {ra}  {n / fps:.2f}s, mất {time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()
