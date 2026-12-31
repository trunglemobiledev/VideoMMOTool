"""Soát phim.js trước khi xuất: nhịp, máy quay, chuyển cảnh, chữ, lời hứa.   python -X utf8 kiem_tra.py du-an [ban]"""
import re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from trang import mo, trinh_duyet

CAM = {r'\b(chữa|trị|điều trị)\s+(khỏi|dứt|tận gốc|xuất tinh|bệnh)': 'hứa chữa bệnh', r'\b(100\s*%|tuyệt đối|cam đoan|đảm bảo|vĩnh viễn|dứt điểm)': 'hứa tuyệt đối',
       r'\b(số 1|số một|tốt nhất|duy nhất|hàng đầu)\b': 'so sánh nhất', r'\b(gấp \d+|gấp (đôi|ba|bốn|năm)|thêm \d+ phút|\d+ phút liền)': 'con số hiệu quả cần nguồn',
       r'\b(bác sĩ|chuyên gia)\s+(khuyên|khuyến cáo|tin dùng)': 'mượn lời bác sĩ', r'\b(rẻ nhất|chỉ còn|giảm giá|\d+\s*(k|nghìn|ngàn|đồng))\b': 'giá: phải có ngày và nguồn'}
CAU_KY = {'bong_bong', 'xoay', 'lao_qua', 'mo_ra', 'thu_vao', 'co_ve'}


def main():
    da = Path(sys.argv[1]).resolve()
    with trinh_duyet() as b:
        g, info, loi = mo(b, da, .1, ban=sys.argv[2] if len(sys.argv) > 2 else None); sk = g.evaluate('suKien()')
        # chỗ đứng hình thật: mỗi 1/10 giây vẽ khung nhỏ, đo điểm ảnh đổi
        dong = g.evaluate('''()=>{const q=document.createElement('canvas');q.width=54;q.height=96;const k=q.getContext('2d',{willReadFrequently:true});let t=null,o=[];for(let i=0;i<TONG;i+=3){veKhung(i,v);k.drawImage(v,0,0,54,96);const d=k.getImageData(0,0,54,96).data;let s=0;if(t)for(let j=0;j<d.length;j+=4)s+=Math.abs(d[j]-t[j])+Math.abs(d[j+1]-t[j+1])+Math.abs(d[j+2]-t[j+2]);o.push(s/54/96/3);t=d}return o}''')
        chong = g.evaluate('''()=>C.flatMap(s=>s.nhan.filter(n=>n.y-n.co*.8<350&&n.y>200).map(n=>s.id+': nhãn "'+n.chu+'" đè lên phụ đề')).concat(C.flatMap(s=>s.nhan.filter(n=>n.y>1560).map(n=>s.id+': nhãn "'+n.chu+'" nằm trong vùng nút của app')))''')
    if loi: sys.exit('Lỗi: ' + loi[0])
    L, C = [], sk['canh']; P = info['phim']['canh']; n = lambda m: L.append(m)
    for x in chong: n(x)
    for a, c in zip(C, C[1:]):
        ma, mc = [m for m in a['may'] if m != 'bước'][:1], [m for m in c['may'] if m != 'bước'][:1]
        if ma == mc and a['may'] == c['may'] and 'bước' not in c['may']: n(f"{c['id']}: máy quay giống hệt cảnh trước ({'+'.join(c['may'])})")
        if a['vao'] == c['vao'] != 'cat': n(f"{c['id']}: hai lần liền dùng chuyển cảnh {c['vao']}")
    k = [c['vao'] for c in C[1:]]; ky = [x for x in k if x in CAU_KY]
    if len(ky) > max(3, len(k) * .4): n(f'{len(ky)}/{len(k)} chuyển cảnh cầu kỳ; giữ dưới 40 %, còn lại cắt thẳng, chớp, quật')
    d = 0
    for i, v in enumerate(dong[1:], 1):
        d = d + 1 if v < .45 else 0
        if d == 9: n(f'{(i - 8) * 3 / info["fps"]:.1f}s: gần như đứng hình gần 1 giây; thêm một cử chỉ hoặc bước máy')
    for c, p in zip(C, P):
        s = re.sub(r'[*\[\]|]', ' ', p.get('loi', '')); w = len(s.split()); d_ = info['moc'].get(c['id'], {}).get('dai')
        if d_ and w / d_ > 5: n(f"{c['id']}: đọc {w / d_:.1f} từ/giây, khó nghe")
        if c['dai'] > 6.5: n(f"{c['id']}: dài {c['dai']:.1f}s, nên tách hai cảnh")
        if c['dai'] > 2 and c['so_lam'] < 4: n(f"{c['id']}: chỉ có {c['so_lam']} mốc diễn, dễ thành ảnh tĩnh")
        for r, y in CAM.items():
            for z in [s] + [x[1] for x in p.get('nhan', [])]:
                m = re.search(r, z, re.I)
                if m: n(f"{c['id']}: \"{m[0]}\" -> {y}")
        for a, b_, z in c['cum']:
            if len(z.split()) > 8: n(f"{c['id']}: cụm phụ đề {len(z.split())} từ, tách bằng | : {z}")
    if C[0]['dai'] > 4.5: n(f"Cảnh mở dài {C[0]['dai']:.1f}s; câu móc phải xong trước giây thứ 4")
    def mon(p): return {v.get('ve') for v in p.get('vat', [])} | {(x if isinstance(x, str) else x.get('ve')) for o in (p.get('nv') or {}).values() for x in (o.get('cam') or {}).values()}
    ve = [mon(p) for p in P]; sp = next((c for c, v in zip(C, ve) if v & {'hop', 'tuyp', 'chai'}), None); goi = next((c for c, p in zip(C, P) if '[' in p.get('loi', '')), None)
    if P[0].get('loi') and '*' not in P[0]['loi']: n('Câu mở không có chỗ *in đậm*: chưa rõ từ nào là chỗ bẻ lái')
    if sp and goi and goi['bat_dau'] > 26: n(f"Gọi tên sản phẩm ở giây {goi['bat_dau']:.0f}, muộn; bỏ bớt một miếng giữa")
    if not (ve[0] & set().union(*ve[-2:])): n('Đạo cụ ở cảnh mở không quay lại ở đoạn kết')
    print(f"Sản phẩm thấy lần đầu: {sp['id'] + ' (cảnh từ giây %.1f)' % sp['bat_dau'] if sp else 'không thấy'} · gọi tên: {goi['id'] + ' (từ giây %.1f)' % goi['bat_dau'] if goi else 'chưa'}")
    may = Counter(m for c in C for m in c['may'] if m != 'bước')
    print(f"{sk['tong']:.1f}s · {len(C)} cảnh · giữa {sorted(c['dai'] for c in C)[len(C) // 2]:.1f}s · động {sum(dong) / len(dong):.1f}/0,1s\nMáy: {dict(may)}\nVào cảnh: {dict(Counter(k))}\n")
    print('\n'.join('- ' + x for x in L) or 'Không thấy lỗi máy bắt được. Vẫn phải xem bằng mắt.')


if __name__ == '__main__':
    main()
