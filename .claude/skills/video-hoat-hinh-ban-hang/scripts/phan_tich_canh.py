"""Đo cú cắt, máy quay và chuyển cảnh của một video mẫu (hoặc của chính bản mình vừa dựng).

  python -X utf8 phan_tich_canh.py video.mp4 --ra thu-muc [--bo 0.06-0.2,0.86-1]

Ra: canh.csv (từng cảnh), may.csv (từng khung), bang-canh.jpg (3 khung/cảnh + đường zoom), tom-tat.md.
--bo: các dải ngang (tỉ lệ chiều cao) có phụ đề hoặc watermark đứng yên, bỏ ra khi đo máy.

Cách đo: bám điểm giữa hai khung liền nhau, khớp phép đồng dạng bằng RANSAC -> phóng, xoay, trượt.
Nhân vật chiếm gần hết khung thì cử động của nhân vật có thể bị tính là máy quay: xem lại bằng mắt.
"""
import argparse, csv, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = Path(__file__).resolve().parents[1] / 'assets/fonts/BeVietnamPro-ExtraBold.ttf'


def khop(a, b, mask):
    p = cv2.goodFeaturesToTrack(a, 500, .008, 7, mask=mask)
    if p is None or len(p) < 12:
        return None
    q, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(23, 23), maxLevel=4)
    ok = ok.ravel() == 1
    if ok.sum() < 12:
        return None
    M, inl = cv2.estimateAffinePartial2D(p[ok], q[ok], ransacReprojThreshold=1.2)
    if M is None:
        return None
    return M, float(inl.mean()) * ok.mean()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('--ra', default='.'); ap.add_argument('--bo', default='')
    ap.add_argument('--nguong', type=float, default=.42, help='ngưỡng cắt cảnh, thấp hơn = nhạy hơn')
    o = ap.parse_args()
    ra = Path(o.ra); ra.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(o.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    W, H = int(cap.get(3)), int(cap.get(4))
    w = 288; h = round(H * w / W)
    mask = np.full((h, w), 255, np.uint8)
    for d in filter(None, o.bo.split(',')):
        a, b = map(float, d.split('-')); mask[int(a * h):int(b * h)] = 0
    G, S, HI, KH = [], [], [], []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        hs = cv2.calcHist([cv2.cvtColor(f, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [12, 6, 6], [0, 180, 0, 256, 0, 256])
        HI.append(cv2.normalize(hs, None, 1, 0, cv2.NORM_L1).ravel()); G.append(g)
        S.append((g.mean(), cv2.Laplacian(g, cv2.CV_32F).var()))
        KH.append(cv2.resize(f, (108, round(108 * h / w))))
    n = len(G)
    if n < 3:
        sys.exit('Không đọc được video.')
    S = np.array(S)
    z = np.ones(n); r = np.zeros(n); dx = np.zeros(n); dy = np.zeros(n); tin = np.zeros(n)
    dh = np.zeros(n); df = np.zeros(n)
    for i in range(1, n):
        dh[i] = .5 * np.abs(HI[i] - HI[i - 1]).sum()
        df[i] = np.abs(G[i].astype(np.int16) - G[i - 1]).mean()
        k = khop(G[i - 1], G[i], mask)
        if k:
            M, tin[i] = k
            z[i] = np.hypot(M[0, 0], M[1, 0]); r[i] = np.degrees(np.arctan2(M[1, 0], M[0, 0]))
            c = M @ np.array([w / 2, h / 2, 1]); dx[i] = (c[0] - w / 2) / w; dy[i] = (c[1] - h / 2) / h
    # Cắt thẳng: màu đổi mạnh hơn hẳn xung quanh VÀ không bám được điểm nào qua chỗ nối.
    cat = [0]
    for i in range(2, n - 1):
        quanh = np.median(np.r_[dh[max(1, i - 6):i], dh[i + 1:i + 7]])
        if dh[i] > o.nguong * .5 and dh[i] > 3.2 * quanh + .06 and tin[i] < .45 and i - cat[-1] > 5:
            cat.append(i)
        elif dh[i] > o.nguong and tin[i] < .3 and i - cat[-1] > 5:
            cat.append(i)
    xau = (tin < .35)
    z[xau] = 1; r[xau] = 0; dx[xau] = 0; dy[xau] = 0
    for i in cat:
        z[i] = 1; r[i] = dx[i] = dy[i] = 0
    nen = np.median(S[:, 1])
    rows = []
    for j, a in enumerate(cat):
        b = (cat[j + 1] if j + 1 < len(cat) else n) - 1
        s = slice(a + 1, b + 1); T = (b - a + 1) / fps
        Z = np.cumprod(z[s]) if b > a else np.ones(1)
        tz, tr, tx, ty = Z[-1], r[s].sum(), dx[s].sum(), dy[s].sum()
        vmax = np.abs(np.log(z[s])).max() if b > a else 0
        dao = np.abs(np.diff(np.sign(dx[s]))).mean() if b - a > 3 else 0
        loai = []
        if abs(tr) > 12: loai.append(f'xoay {tr:+.0f}°')
        if vmax > .03 and abs(np.log(Z)).max() > .10: loai.append('giật ' + ('vào' if Z[np.argmax(abs(np.log(Z)))] > 1 else 'ra'))
        elif tz > 1.035: loai.append('đẩy vào')
        elif tz < .965: loai.append('lùi ra')
        if abs(tx) > .07: loai.append('lia ' + ('phải' if tx < 0 else 'trái'))
        if abs(ty) > .06: loai.append('nâng/hạ')
        if dao > 1.1 and np.abs(dx[s]).mean() > .002: loai.append('rung')
        d = S[a:min(b, a + 6) + 1]
        vao = 'mở phim' if a == 0 else 'cắt'
        if a:
            tr0 = S[max(0, a - 6):a]
            if max(d[:, 0].max(), tr0[:, 0].max()) > 1.35 * np.median(S[a:b + 1, 0]) and max(d[:, 0].max(), tr0[:, 0].max()) > 170: vao = 'chớp sáng'
            elif min(d[:2, 1].min(), tr0[-2:, 1].min()) < .28 * min(np.median(S[a:b + 1, 1]), np.median(S[max(0, a - 25):a, 1]) + 1e-6): vao = 'quật nhòe'
        rows.append(dict(canh=j + 1, tu=round(a / fps, 2), den=round((b + 1) / fps, 2), dai=round(T, 2), vao=vao,
                         may=' + '.join(loai) or 'đứng yên', phong=round(float(tz), 3), xoay=round(float(tr), 1),
                         ngang=round(float(tx), 3), doc=round(float(ty), 3), dong=round(float(df[s].mean()) if b > a else 0, 2),
                         tin=round(float(tin[s].mean()) if b > a else 0, 2)))
    with (ra / 'canh.csv').open('w', encoding='utf-8-sig', newline='') as f:
        c = csv.DictWriter(f, rows[0]); c.writeheader(); c.writerows(rows)
    with (ra / 'may.csv').open('w', encoding='utf-8-sig', newline='') as f:
        c = csv.writer(f); c.writerow('khung giay phong xoay ngang doc tin doi_mau doi_hinh sang net'.split())
        for i in range(n):
            c.writerow([i, round(i / fps, 3)] + [round(float(v), 4) for v in (z[i], r[i], dx[i], dy[i], tin[i], dh[i], df[i], *S[i])])
    # Bảng cảnh: đầu, giữa, cuối
    th = KH[0].shape[0]; cot = 4; ow, oh = 108 * 3 + 12, th + 44
    im = Image.new('RGB', (cot * ow, -(-len(rows) // cot) * oh), '#15171c'); d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(str(FONT), 13)
    for j, q in enumerate(rows):
        X, Y = j % cot * ow, j // cot * oh; a = cat[j]; b = round(q['den'] * fps) - 1
        for k, i in enumerate((min(a + 1, b), (a + b) // 2, max(b - 1, a))):
            im.paste(Image.fromarray(KH[i][..., ::-1]), (X + k * 108, Y + 40))
        d.text((X + 3, Y + 2), f"{q['canh']} · {q['tu']}–{q['den']}s · {q['vao']}", '#ffd84a', font=f1)
        d.text((X + 3, Y + 20), q['may'][:44], 'white', font=f1)
    im.save(ra / 'bang-canh.jpg', quality=88)
    dai = np.array([q['dai'] for q in rows]); T = n / fps
    yen = sum(q['dai'] for q in rows if q['may'] == 'đứng yên') / T
    # chuỗi khung gần như bất động, lâu nhất
    lau = cur = vt = 0
    for i in range(1, n):
        cur = cur + 1 if df[i] < .6 else 0
        if cur > lau: lau, vt = cur, i
    dem = {}
    for q in rows: dem[q['vao']] = dem.get(q['vao'], 0) + 1
    may = {}
    for q in rows:
        for m in q['may'].split(' + '):
            m = m.split(' ')[0] if m.startswith('xoay') else m
            may[m] = may.get(m, 0) + 1
    t = [f'# {Path(o.video).name}', '', f'- {T:.1f} s, {fps:.0f} fps, {W}×{H}',
         f'- {len(rows)} cảnh, dài giữa {np.median(dai):.2f} s (ngắn nhất {dai.min():.2f}, dài nhất {dai.max():.2f})',
         f'- 3 giây đầu có {sum(1 for q in rows if 0 < q["tu"] < 3)} cú cắt',
         '- Cách vào cảnh: ' + ', '.join(f'{k} {v}' for k, v in dem.items()),
         '- Máy: ' + ', '.join(f'{k} {v}' for k, v in sorted(may.items(), key=lambda x: -x[1])),
         f'- Thời lượng máy đứng yên: {yen:.0%}. Mức động trung bình (đổi điểm ảnh/khung): {df.mean():.2f}',
         f'- Đoạn gần như bất động dài nhất: {lau / fps:.2f} s, kết thúc ở {vt / fps:.2f} s', '',
         '| Cảnh | Từ–đến | Dài | Vào | Máy | Phóng | Động |', '|---|---|---|---|---|---|---|']
    t += [f"| {q['canh']} | {q['tu']}–{q['den']} | {q['dai']} | {q['vao']} | {q['may']} | {q['phong']} | {q['dong']} |" for q in rows]
    (ra / 'tom-tat.md').write_text('\n'.join(t) + '\n', encoding='utf8')
    print('\n'.join(t))


main()
