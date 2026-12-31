// Dòng thời gian: đọc PHIM (dự án) + MOC (mốc từng từ của tiếng) -> vẽ khung bất kỳ tại giây T.
'use strict';
let C = [], TONG = 0, FPS = 30, KHUNG_NHOE = 18;
const chuanTu = s => s.toLowerCase().normalize('NFC').replace(/[^\p{L}\p{N}/%]+/gu, '');
const sachLoi = s => s.replace(/[*\[\]]/g, '').replace(/\|/g, ' ').replace(/\s+/g, ' ').trim();
// ---- mốc thời gian: số | 'từ:tốn tiền' | 'từ:răng#2+0.1' | 'cuối-0.4' | '%50'
// 'cụm:2' | 'cụm:cuối' = đầu cụm phụ đề thứ 2 / cuối cùng; 'nhấn#2' = chỗ *in đậm* thứ hai; 'tên' = chỗ [tên sản phẩm]. Đổi lời mà mốc vẫn đúng.
const MOC_LOI = /^(?:(cụm):(\d+|cuối)|(nhấn|tên)(?:#(\d+|cuối))?)\s*([+-]\s*[\d.]+)?$/u;
function dauLoi(q, tu) {
  const r = { cụm: [], nhấn: [], tên: [] }; let k = 0; (q.loi || '').split('|').map(v => v.trim()).filter(Boolean).forEach(v => { let dau = true; v.replace(/\s+/g, ' ').split(' ').forEach(w => { if (!w.replace(/[*\[\]]/g, '')) return; const t = (tu[k++] || [0, 0])[1]; if (dau) { r.cụm.push(t); dau = false; } const n = (w.match(/\*/g) || []).length; if (n) { if (!r.mo) r.nhấn.push(t); if (n % 2) r.mo = !r.mo; } if (w.includes('[')) r.tên.push(t); }); }); return r;
}
function moc(v, s) {
  if (typeof v === 'number') return v; if (v === undefined || v === null) return 0;
  const l = MOC_LOI.exec(v.normalize('NFC')); if (l) { const k = l[1] || l[3], n = l[2] || l[4] || 1, L = s.dau[k], t = L[n === 'cuối' ? L.length - 1 : n - 1]; if (t === undefined) throw Error(`Cảnh ${s.id}: lời không có ${k} thứ ${n} (mốc "${v}")`); return t + (l[5] ? parseFloat(l[5].replace(/\s/g, '')) : 0); }
  const m = /^(từ:(.+?)(#(\d+))?|sau:(.+?)|cuối|%([\d.]+)|đầu)\s*([+-]\s*[\d.]+)?$/u.exec(v.normalize('NFC')); if (!m) throw Error(`Cảnh ${s.id}: không hiểu mốc "${v}"`);
  const d = m[7] ? parseFloat(m[7].replace(/\s/g, '')) : 0; if (m[1] === 'cuối') return s.dai + d; if (m[1] === 'đầu') return d; if (m[6]) return s.dai * m[6] / 100 + d;
  const q = (m[2] || m[5]).split(/\s+/).map(chuanTu), n = +(m[4] || 1); let k = 0;
  for (let i = 0; i + q.length <= s.tu.length; i++) if (q.every((w, j) => chuanTu(s.tu[i + j][0]) === w) && ++k === n) return (m[2] ? s.tu[i][1] : s.tu[i + q.length - 1][2]) + d;
  throw Error(`Cảnh ${s.id}: lời không có cụm "${m[2] || m[5]}"`);
}
const so = v => typeof v === 'number';
// chuỗi mốc của đạo cụ: [[t, {thuộc tính}, trong, kiểu], ...]
function chuoi(L, s) { let a = {}; return L.map(([t, q, d, k]) => ({ t: moc(t, s), q, d: d ?? .3, k: k || 'nay' })).sort((x, y) => x.t - y.t).map(b => ({ ...b, q: a = { ...a, ...b.q } })); }
function tai(L, t) { let i = 0; while (i + 1 < L.length && t >= L[i + 1].t) i++; const b = L[i]; if (!i) return b.q; const a = i > 1 ? tai(L.slice(0, i), Math.min(t, b.t)) : L[0].q, p = b.d <= 0 ? 1 : (t - b.t) / b.d; if (p >= 1) return b.q; const e = ease(b.k, p), o = { ...b.q }; for (const k in o) if (so(o[k]) && so(a[k])) o[k] = lerp(a[k], o[k], e); return o; }
// ---- máy quay
function buocMay(q, s) {
  if (typeof q === 'string') q = { kieu: q }; const T = s.dai, [x, y] = q.diem || [540, 860], L = [].concat(q.luc ?? 0).map(v => moc(v, s)), k = (t, d, o) => ({ t, d, ...o }), a = q.tu ?? 1.02, l0 = L[0];
  switch (q.kieu) {
    case 'dung': return [k(0, 0, { z: q.z ?? 1, x, y })];
    case 'day_cham': return [k(0, 0, { z: a, x, y }), k(0, T, { z: q.z ?? 1.12, x, y, e: 'thang' })];
    case 'lui_cham': return [k(0, 0, { z: q.tu ?? 1.15, x, y }), k(0, T, { z: q.z ?? 1.02, e: 'thang' })];
    case 'giat_vao': return [k(0, 0, { z: a, x, y: 960 }), k(l0, q.trong ?? .17, { z: q.z ?? 1.4, x, y, e: 'nay' }), k(l0 + .3, Math.max(.3, T - l0 - .3), { z: (q.z ?? 1.4) * (q.troi ?? 1), e: 'thang' })];
    case 'giat_ra': return [k(0, 0, { z: q.tu ?? 1.7, x, y }), k(l0, q.trong ?? .3, { z: q.z ?? 1.02, x: 540, y: 960, e: 'nay' }), k(l0 + .4, Math.max(.3, T - l0 - .4), { z: (q.z ?? 1.02) * (q.troi ?? 1), e: 'thang' })];
    case 'bac_thang': return [k(0, 0, { z: a, x, y }), ...L.map((t, i) => k(t, .12, { z: a * ((q.z ?? 1.7) / a) ** ((i + 1) / L.length), x, y, e: 'nay' }))];
    case 'lao_vao': return [k(0, 0, { z: a, x, y }), k(l0, q.trong ?? .3, { z: q.z ?? 2.3, x, y, e: 'vao' })];
    case 'lia': { const u = q.tu_diem || [380, 900], v = q.den || [700, 900]; return [k(0, 0, { z: q.z ?? 1.25, x: u[0], y: u[1] }), k(l0, q.trong ?? .38, { x: v[0], y: v[1], e: q.e || 'muot' })]; }
    case 'theo': return q.chang.map((p, i) => k(i ? moc(p[0], s) : 0, i ? q.trong ?? .34 : 0, { x: p[1], y: p[2], z: p[3] ?? q.z ?? 1.4, e: q.e || 'gat' }));
    case 'nghieng': return [k(0, 0, { z: q.z ?? 1.12, x, y, xoay: 0 }), k(l0, .24, { xoay: q.do ?? -7, z: (q.z ?? 1.12) * 1.1, e: 'nay' })];
    case 'lat': return [k(0, 0, { z: 1.12, xoay: 180, x: 540, y: 960 }), k(l0, q.trong ?? .55, { xoay: 0, z: 1.03, e: 'nay' })];
    case 'chong_mat': return [k(0, 0, { z: 1.04, zn: 1.04, x, y }), k(l0, q.trong ?? .8, { z: 1.16, zn: q.zn ?? 1.9, e: 'muot' })];
    case undefined: return [k(moc(q.t ?? 0, s), q.trong ?? .3, { ...q, e: q.e, t: moc(q.t ?? 0, s) })];
  } throw Error(`Không có kiểu máy "${q.kieu}"`);
}
function may(s, t) {
  const st = { z: 1, x: 540, y: 960, xoay: 0, zn: 0 };
  for (const b of s.may) { if (t < b.t && !(b.d === 0 && b.t <= 0)) break; const p = b.d <= 0 ? 1 : ease(b.e, (t - b.t) / b.d), z0 = st.z, n0 = st.zn || z0; for (const k of ['x', 'y', 'xoay']) if (so(b[k])) st[k] = lerp(st[k], b[k], p); if (so(b.z)) st.z = z0 * (b.z / z0) ** p; if (so(b.zn)) st.zn = n0 * (b.zn / n0) ** p; }
  st.rx = 0; st.ry = 0; if (s.tay) { st.rx = lac(t * 1.3, s.so) * 7 * s.tay; st.ry = lac(t * 1.1, s.so + 5) * 7 * s.tay; st.xoay += lac(t * .9, s.so + 2) * .35 * s.tay; }
  for (const r of s.rung) { const u = t - r.t; if (u >= 0 && u < r.dai) { const a = r.manh * (1 - u / r.dai) ** 2; st.rx += Math.sin(u * 95) * a; st.ry += Math.cos(u * 81) * a; st.xoay += Math.sin(u * 60) * a * .05; } }
  return st;
}
function datMay(st, sau, nen) { const z = (nen && st.zn ? st.zn : st.z) ** sau, m = 250 * Math.min(1, sau + .15), hx = W / 2 / z, hy = H / 2 / z, x = kep(540 + (st.x - 540) * sau, hx - m, W - hx + m), y = kep(960 + (st.y - 960) * sau, hy - m, H - hy + m); c.translate(W / 2 + st.rx * sau, H / 2 + st.ry * sau); c.rotate(st.xoay * Math.PI / 180); c.scale(z, z); c.translate(-x, -y); }
// ---- vào / ra khung
function vaoRa(o, t, dai) { // -> {dx,dy,k,a,nhun, an}
  const r = { dx: 0, dy: 0, k: 1, a: 1, nhun: 0, xoay: 0 }; let u = t - o.vt; const kv = o.vao, kr = o.ra;
  if (kv && u < 0) return null;
  if (kv) { if (kv === 'bat') r.k = bat(u); else if (kv === 'roi') { const p = u / .34; r.dy = -2100 * (1 - Math.min(1, p) ** 1.7); if (p >= 1) { const v = (u - .34) / .34; r.nhun = v < 1 ? .17 * Math.exp(-3.2 * v) * Math.cos(v * 9) : 0; } } else if (kv === 'nay_len') { r.dy = 1100 * (1 - ease('nay', u / .34)); } else if (kv === 'troi') r.dy = 1500 * (1 - ease('ra', u / .45)); else if (kv === 'trai') r.dx = -1300 * (1 - ease('nay', u / .36)); else if (kv === 'phai') r.dx = 1300 * (1 - ease('nay', u / .36)); else if (kv === 'mo') r.a = kep(u / .2); }
  if (kr) { u = t - o.rt; if (u >= 0) { const p = u / (kr === 'roi' ? .3 : .24); if (p >= 1) return null; if (kr === 'bat') r.k *= 1 - ease('vao', p); else if (kr === 'roi') r.dy += 2100 * p ** 2.2 - 90 * Math.sin(Math.PI * kep(p * 2.4)); else if (kr === 'len') r.dy -= 2100 * p ** 2; else if (kr === 'trai') r.dx -= 1400 * p * p; else if (kr === 'phai') r.dx += 1400 * p * p; else if (kr === 'mo') r.a *= 1 - p; } }
  return r;
}
// ---- hiệu ứng trong thế giới (đi theo máy). u: giây từ lúc bắt đầu, D_: tổng giây
const HU = {
  bui(u, D_, q) { for (let i = 0; i < 11; i++) { const p = kep(u / D_), a = Math.PI * (1.02 + .96 * i / 10), d = (90 + 150 * hash(i)) * ease('ra', p) * (q.co || 1); c.fillStyle = `rgba(255,250,240,${.75 * (1 - p)})`; c.fill(o_(q.x + Math.cos(a) * d * 1.5, q.y + Math.sin(a) * d * .5, (30 + 34 * hash(i + 3)) * (.5 + p * .8) * (q.co || 1))); } },
  loe(u, D_, q) { const n = q.so || 3; for (let i = 0; i < n; i++) { const p = (u - i * .11) / .5; if (p <= 0 || p >= 1) continue; const r = (q.co || 1) * (46 + 26 * hash(i)) * Math.sin(Math.PI * p); c.fillStyle = q.mau || '#fffef0'; trong(() => { c.fill(D(`M0,${-r} Q${r * .14},${-r * .14} ${r},0 Q${r * .14},${r * .14} 0,${r} Q${-r * .14},${r * .14} ${-r},0 Q${-r * .14},${-r * .14} 0,${-r}Z`)); }, q.x + (i ? (hash(i * 3) - .5) * (q.rong || 220) : 0), q.y + (i ? (hash(i * 5) - .5) * (q.cao || 220) : 0), p * 40); } },
  tia(u, D_, q) { const a = kep(u / .12) * kep((D_ - u) / .12), r = q.r || 620; for (let i = 0; i < 9; i++) trong(() => { c.fillStyle = toa(0, 0, r, `rgba(255,248,220,${.95 * a})`, 'rgba(255,240,190,0)'); c.fill(D(`M0,0 L${r},${-r * .055} L${r},${r * .055}Z`)); }, q.x, q.y, i * 40 + u * 14 + 11); c.fillStyle = toa(q.x, q.y, 130, `rgba(255,255,255,${a})`, 'rgba(255,255,255,0)'); c.fill(o_(q.x, q.y, 130)); },
  no(u, D_, q) { const p = kep(u / D_), e = ease('ra', p); for (let i = 0; i < 12; i++) trong(() => { const a = 60 + 190 * e * (q.co || 1), b = a + 90 * (1 - p) * (q.co || 1); net(D(`M${a},0 H${b}`), i % 2 ? q.mau || '#ffd84a' : '#ffffff', 15 * (1 - p * .6)); }, q.x, q.y, i * 30 + 8); },
  mo_hoi(u, D_, q) { for (let i = 0; i < 6; i++) { const p = (u * 1.5 + i / 6) % 1, h = i % 2 ? 1 : -1; trong(() => { c.fillStyle = doc(-20, 16, '#e8f8ff', '#62b8ee'); c.fill(D('M0,-22 Q17,2 0,15 Q-17,2 0,-22Z')); }, q.x + h * (92 + 72 * p + 16 * hash(i)), q.y - 40 - 100 * p + 190 * p * p + 28 * hash(i + 4), h * (28 + 90 * p), (q.co || 1) * Math.sin(Math.PI * kep(p + .12))); } },
  lua(u, D_, q) { const a = kep(u / .14) * kep((D_ - u) / .16), l = (q.dai_lua || 420) * a; for (const [m, k, w] of [['#ff6a1f', 1, 1], ['#ffb02e', .8, .7], ['#fff0a0', .52, .42]]) { c.fillStyle = m; const f = i => Math.sin(u * 34 + i * 2) * 13; c.fill(D(`M${q.x},${q.y} Q${q.x + l * k * .3},${q.y - 80 * w + f(1)} ${q.x + l * k * .7},${q.y - 96 * w + f(2)} Q${q.x + l * k * .8},${q.y - 24 * w} ${q.x + l * k},${q.y + f(3)} Q${q.x + l * k * .8},${q.y + 30 * w} ${q.x + l * k * .7},${q.y + 96 * w + f(4)} Q${q.x + l * k * .3},${q.y + 80 * w + f(5)} ${q.x},${q.y}Z`)); } },
  tim(u, D_, q) { for (let i = 0; i < 9; i++) { const p = (u - i * .1) / 1.2; if (p <= 0 || p >= 1) continue; c.save(); c.globalAlpha *= 1 - p * p; c.fillStyle = i % 2 ? '#ff5a78' : '#ff8fa6'; tim_(q.x + (hash(i) - .5) * 260 + Math.sin(p * 7 + i) * 24, q.y - 380 * p, (16 + 16 * hash(i + 2)) * bat(p, .3)); c.restore(); } },
  zzz(u, D_, q) { for (let i = 0; i < 4; i++) { const p = (u * .62 + i / 4) % 1; c.save(); c.globalAlpha *= Math.sin(Math.PI * p); trong(() => chu('Z', 0, 0, 56 + 70 * p, '#fff', { vien: 9 + 9 * p, mau_vien: '#3c3f8f' }), q.x + 150 * p + Math.sin(p * 8) * 18, q.y - 260 * p, 14 - 26 * p); c.restore(); } },
  dau_hoi(u, D_, q) { const s = q.chu || '?'; for (let i = 0; i < (q.so || 3); i++) { const k = bat(u - i * .12) * (1 - kep((u - D_ + .18) / .18)); if (k <= 0) continue; trong(() => chu(s, 0, 0, 150, q.mau || '#ffd84a', { vien: 22 }), q.x + (i - ((q.so || 3) - 1) / 2) * 130, q.y - (i % 2) * 44 + Math.sin(u * 4 + i) * 9, (i - 1) * 13, k); } },
  manh(u, D_, q) { const M = q.mau ? [].concat(q.mau) : ['#ffd84a', '#ff5a5f', '#4fb4c9', '#7ac46a', '#fff']; for (let i = 0; i < 26; i++) { const a = -Math.PI / 2 + (hash(i) - .5) * 2.6, v = 700 + 700 * hash(i + 9), x = q.x + Math.cos(a) * v * u * .9, y = q.y + Math.sin(a) * v * u + 1150 * u * u; c.save(); c.globalAlpha *= kep((D_ - u) / .3); trong(() => { c.fillStyle = M[i % M.length]; c.fill(hop(-12, -8, 24, 16, 4)); }, x, y, u * 500 * (hash(i + 2) - .5), 1, Math.cos(u * 13 + i)); c.restore(); } },
  la(u, D_, q) { for (let i = 0; i < 12; i++) { const p = u / D_ * 1.3 - i * .025; if (p <= 0 || p >= 1) continue; c.save(); c.globalAlpha *= Math.sin(Math.PI * p); la_tre(q.x + (q.dx ?? -420) * p, q.y - Math.sin(p * 3.1) * 120 + (hash(i) - .5) * 120, 50, p * 400 + i * 40); c.restore(); } },
  vong(u, D_, q) { const p = ease('muot', u / .35), r = q.r || 130; c.save(); c.globalAlpha *= kep((D_ - u) / .15); c.lineWidth = 15; c.strokeStyle = q.mau || '#ff4b3e'; c.lineCap = 'round'; c.beginPath(); for (let i = 0; i <= 60 * p; i++) { const a = -2 + i / 60 * TAU * 1.08, k = 1 + .05 * Math.sin(i * .2); c.lineTo(q.x + Math.cos(a) * r * k * (q.det || 1.15), q.y + Math.sin(a) * r * k); } c.stroke(); c.restore(); },
  mui_ten(u, D_, q) { const k = bat(u) * (1 - kep((u - D_ + .16) / .16)); trong(() => { const p = D('M-60,-22 H10 V-56 L74,0 L10,56 V22 H-60Z'); c.save(); c.translate(6, 9); c.fillStyle = '#33182f'; c.fill(p); net(p, '#33182f', 14); c.restore(); net(p, '#33182f', 14); c.fillStyle = q.mau || '#ffc928'; c.fill(p); }, q.x + Math.cos((q.xoay || 0) * Math.PI / 180) * Math.sin(u * 9) * 14, q.y + Math.sin((q.xoay || 0) * Math.PI / 180) * Math.sin(u * 9) * 14, q.xoay || 0, k * (q.co || 1)); },
  ve(u, D_, q) { q.ve(u, D_, q); },
};
const HU_MAN = { // trên màn hình, không theo máy
  chop(u, D_, q) { c.fillStyle = mo(q.mau || '#ffffff', kep((1 - u / D_) ** 2 * (q.manh || .95))); c.fillRect(0, 0, W, H); },
  toc_do(u, D_, q) { const [x, y] = [q.x ?? 540, q.y ?? 860], a = kep(u / .06) * kep((D_ - u) / .1), k = Math.floor(u * 15); c.fillStyle = mo(q.mau || '#ffffff', .8 * a); for (let i = 0; i < 46; i++) { const g = i / 46 * TAU + hash(i + k * 50) * .1, r = 520 + 260 * hash(i * 3 + k), w = .012 + .02 * hash(i + k); c.fill(D(`M${x + Math.cos(g) * r},${y + Math.sin(g) * r * 1.35} L${x + Math.cos(g - w) * 1900},${y + Math.sin(g - w) * 1900} L${x + Math.cos(g + w) * 1900},${y + Math.sin(g + w) * 1900}Z`)); } },
  toi(u, D_, q) { const a = .68 * kep(u / .15) * kep((D_ - u) / .15); const g = c.createRadialGradient(q.x, q.y, (q.r || 300) * .8, q.x, q.y, (q.r || 300) * 1.7); g.addColorStop(0, 'rgba(16,8,40,0)'); g.addColorStop(1, `rgba(16,8,40,${a})`); c.fillStyle = g; c.fillRect(0, 0, W, H); },
  nut(u, D_, q) { const k = bat(u, .3) * (1 - kep((u - D_ + .16) / .16)) * (1 + .035 * Math.sin(u * 7)); trong(() => { const s = q.chu || 'XEM NGAY', w = rong(s, 58) + 90; c.fillStyle = '#4a1c12'; c.fill(hop(-w / 2, -50, w, 118, 40)); khoi(hop(-w / 2, -58, w, 112, 40), q.mau || '#ff7a2e', { y: [-58, 54] }); net(hop(-w / 2, -58, w, 112, 40), '#fff', 7); chu(s, 0, 0, 58, '#fff'); if (q.phu) { const v = rong(q.phu, 34) + 44; c.fillStyle = '#fff'; c.fill(hop(-v / 2, 84, v, 60, 20)); chu(q.phu, 0, 115, 34, '#3a2030'); } }, q.x ?? 540, q.y ?? 1240, 0, k); },
};
const DAI_HU = { bui: .55, loe: .9, tia: 1, no: .4, mo_hoi: 1.4, lua: .9, tim: 1.8, zzz: 2, dau_hoi: 1.2, manh: 1.1, la: 1.2, vong: 1.2, mui_ten: 1.4, chop: .25, toc_do: .35, toi: 1, nut: 2, ve: 1 };
const TIENG_HU = { no: 'bop', loe: 'ting', tia: 'sang', dau_hoi: 'bup', manh: 'phao', lua: 'phun', chop: 'tach', vong: 'soat', nut: 'bup', mui_ten: 'bup', toc_do: 'vut' };
// ---- nhãn đùa: nền màu, viền trắng, bóng cứng, nghiêng; nở ra và thu lại
const MAU_NHAN = { vang: ['#ffc928', '#33182f'], trang: ['#fffdf8', '#33182f'], do: ['#ff4f45', '#ffffff'], xanh: ['#6fc0f2', '#1f2450'], la: ['#43c07a', '#12351f'], den: ['#33242c', '#ffffff'], hong: ['#ffadb8', '#4a1c2c'], nau: ['#b8703f', '#fff6e6'], hieu: ['#1636c9', '#ffffff'], tim: ['#5a2bd8', '#ffffff'] };
function veNhan(n, t) {
  const u = t - n.t; if (u < 0 || u > n.dai) return; const k = Math.min(bat(u, .26), 1 - ease('vao', (u - n.dai + .16) / .16)); if (k <= .01) return; const [m, f] = MAU_NHAN[n.mau] || [n.mau, '#33182f'], co = n.co, w = Math.min(980, rong(n.chu, co)) + co * .9, h = co * 1.62;
  trong(() => { c.fillStyle = '#33182f'; c.fill(hop(-w / 2 - 5, -h / 2 - 3, w + 10, h + 19, h * .34)); c.fillStyle = '#fff'; c.fill(hop(-w / 2 - 1, -h / 2, w + 2, h + 2, h * .32)); c.fillStyle = m; c.fill(hop(-w / 2 + 7, -h / 2 + 7, w - 14, h - 13, h * .26)); chu(n.chu, 0, 3, co, f); }, n.x, n.y, n.xoay, k);
}
// ---- phụ đề: hiện lần lượt từng từ từ trái sang, từ đang đọc vàng và nhô lên
function phuDe(s, t) {
  if (s.an_phu_de || s.phu_de_den !== undefined && t > moc(s.phu_de_den, s)) return; let P = null; for (const q of s.cum) if (t >= q.t0 - .07) P = q; if (!P || t > P.t1) return; const co = P.co, u = t - P.t0 + .07, y0 = 303 - (P.dong.length - 1) * co * .58;
  P.dong.forEach((L, j) => { const w = L.map(i => rong(P.tu[i].s, co, 'Baloo')), k = co * .31, tong = w.reduce((a, b) => a + b, 0) + k * (L.length - 1); let x = 540 - tong / 2; L.forEach((i, z) => { const q = P.tu[i], a = kep((u - i * .035) / .1), hot = t >= q.a - .03 && t < q.b; c.save(); c.globalAlpha *= a; if (a < 1) c.filter = `blur(${(1 - a) * 7}px)`; const l = hot ? 1 + .08 * bat(t - q.a + .03, .12) * (q.nhan ? 1.5 : 1) : 1; trong(() => chu(q.s, 0, 0, co, hot || q.giu && t >= q.a - .03 ? '#ffce2e' : '#fff', { phong: 'Baloo', vien: co * .24, mau_vien: '#2c1d38' }), x + w[z] / 2, y0 + j * co * 1.15, 0, l); c.restore(); x += w[z] + k; }); });
}
// ---- nhiều bản từ một kho cảnh. PHIM.kho: cảnh để dành; PHIM.ban: { ten: { canh: ['id', ['id', {sửa}], {cảnh mới}], noi_vong, nhac, ... } }
let VONG = null;
function tatCaCanh() { const o = new Map(), B = Object.values(PHIM.ban || {}).flatMap(b => b.canh.filter(x => x && !Array.isArray(x) && typeof x === 'object')); for (const q of [...PHIM.canh || [], ...PHIM.kho || [], ...B]) { if (o.has(q.id)) throw Error(`Trùng id cảnh "${q.id}"`); o.set(q.id, q); } return o; }
function chonBan(ten) {
  const o = tatCaCanh(); if (!ten) return Object.keys(PHIM.ban || {}); const b = (PHIM.ban || {})[ten]; if (!b) throw Error(`Không có bản "${ten}". Có: ${Object.keys(PHIM.ban || {}).join(', ')}`);
  const { canh, ...khac } = b, lay = i => o.get(i) || (() => { throw Error(`Bản ${ten}: không có cảnh "${i}"`); })(); Object.assign(PHIM, khac);
  PHIM.canh = canh.map(x => typeof x === 'string' ? lay(x) : Array.isArray(x) ? { ...lay(x[0]), ...x[1] } : x); return Object.keys(PHIM.ban);
}
// ---- dựng dữ liệu cảnh
function napPhim() {
  FPS = PHIM.fps || 30; C = []; let f = 0;
  PHIM.canh.forEach((q, i) => {
    const m = MOC[q.id] || {}, s = { ...q, so: i }; const lead = q.dem_truoc ?? .05, tail = q.nghi ?? .14;
    s.tu = (m.tu || []).map(([w, a, b]) => [w, a + lead, b + lead]); s.dai = q.dai || (m.dai || 1.5) + lead + tail; s.lead = lead; s.n = Math.round(s.dai * FPS); s.dai = s.n / FPS; s.f0 = f; f += s.n; s.dau = dauLoi(q, s.tu);
    s.env = m.env || []; s.may = [].concat(q.may || 'day_cham').flatMap(v => buocMay(v, s)); if (!Array.isArray(q.may)) s.may.sort((a, b) => a.t - b.t); s.rung = [];
    // cụm phụ đề
    s.cum = []; if (q.loi) { let k = 0; const raw = q.loi.split('|').map(v => v.trim()).filter(Boolean); raw.forEach(v => { let g = 0, h = 0; const tu = v.replace(/\s+/g, ' ').split(' ').map(w => { if (w.includes('*')) h = 1; if (w.includes('[')) g = 1; const r = { s: w.replace(/[*\[\]]/g, ''), nhan: h, giu: g || h }; if ((w.match(/\*/g) || []).length === 2 || (w.endsWith('*') || /\*[^\p{L}]*$/u.test(w)) && !w.startsWith('*')) h = 0; if (w.includes(']')) g = 0; return r; }).filter(w => w.s); tu.forEach(w => { const z = s.tu[k++] || [w.s, 0, 0]; w.a = z[1]; w.b = z[2]; }); s.cum.push({ tu }); }); s.cum.forEach((p, j) => { p.tu.forEach((w, z) => w.b = (p.tu[z + 1] || { a: w.b + .35 }).a); p.t0 = p.tu[0].a; const n = s.cum[j + 1]; p.t1 = n ? n.tu[0].a - .07 : s.dai + .2; p.co = PHIM.co_phu_de || 72; const do_ = (a, b) => p.tu.slice(a, b).reduce((x, v) => x + rong(v.s, p.co, 'Baloo') + p.co * .31, 0), N = p.tu.length; while (do_(0, N) > 940 && p.co > 58) p.co -= 2; if (do_(0, N) <= 940) p.dong = [p.tu.map((_, z) => z)]; else { let best = 1e9, cat = 1; for (let z = 1; z < N; z++) { const m = Math.max(do_(0, z), do_(z, N)); if (m < best) { best = m; cat = z; } } while (Math.max(do_(0, cat), do_(cat, N)) > 960) p.co -= 2; p.dong = [p.tu.slice(0, cat).map((_, z) => z), p.tu.slice(cat).map((_, z) => z + cat)]; } }); if (k !== s.tu.length && m.tu) throw Error(`Cảnh ${q.id}: lời có ${k} từ mà mốc có ${s.tu.length}. Thu lại tiếng.`); }
    const vr = o => { for (const [k, d] of [['vao', 0], ['ra', s.dai]]) if (Array.isArray(o[k])) { o[k[0] + 't'] = moc(o[k][1], s); o[k] = o[k][0]; } else o[k[0] + 't'] = d; if (o.ra && o.rt === s.dai) o.rt = s.dai - .28; return o; };
    s.nv = Object.entries(q.nv || {}).map(([ten, v]) => { const o = vr({ x: 540, y: 1960, co: 1.15, z: 5, ten, ...v }); const L = (v.lam || [[0, {}]]).map(([t, p, d, k]) => ({ t: moc(t, s), p: typeof p === 'string' ? { tay: p } : p, trong: d, kieu: k })).sort((a, b) => a.t - b.t); let st = moTu({ ...MAC_DINH }, { tay: 'buong', mat: 'thuong' }); const g = PHIM.nguoi && PHIM.nguoi[v.la || ten], L_ = typeof g === 'string' ? MAU_NGUOI[g] : g && g.goc ? { ...MAU_NGUOI[g.goc], ...g } : g || MAU_NGUOI[v.la || ten]; if (!L_) throw Error(`Chưa khai nhân vật "${ten}"`); o.L = L_; o.lam = L.map(b => ({ t: b.t, trong: b.trong, kieu: b.kieu, s: st = moTu(st, b.p) })); o.di = v.di ? chuoi([[0, { x: o.x, y: o.y, co: o.co }, 0], ...v.di], s) : null; return o; });
    s.vat = (q.vat || []).map(v => { const o = vr({ x: 540, y: 1430, co: 1, z: 6, ...v }); const { lam, vao, ra, ve, ...g } = o; o.L = chuoi([[0, g, 0], ...(lam || [])], s); return o; });
    s.nhan = (q.nhan || []).map(([t, chu_, o = {}], j) => ({ t: moc(t, s), chu: chu_, dai: 1.35, mau: 'vang', x: 540, y: 432, co: 54, xoay: -3, ...o, ...(o.den ? { dai: moc(o.den, s) - moc(t, s) } : {}) }));
    s.hu = (q.hu || []).map(([t, loai, o = {}]) => { const b = { t: moc(t, s), loai, x: 540, y: 900, ...o }; b.dai = o.den !== undefined ? moc(o.den, s) - b.t : o.dai ?? DAI_HU[loai]; if (loai === 'rung') { s.rung.push({ t: b.t, dai: o.dai || .4, manh: o.manh || 18 }); return null; } if (!HU[loai] && !HU_MAN[loai]) throw Error(`Cảnh ${s.id}: không có hiệu ứng "${loai}"`); return b; }).filter(Boolean);
    for (const o of s.nv) if (o.vao === 'roi') { s.hu.push({ t: o.vt + .33, loai: 'bui', x: o.x, y: o.day ?? Math.min(o.y, 1560), dai: .6, co: 1.5 }); s.rung.push({ t: o.vt + .33, dai: .35, manh: 16 }); }
    s.gio = Array.isArray(q.gio) ? q.gio.map(([t, g]) => [moc(t, s), g]) : [[0, q.gio || 'ngay']];
    const v = typeof q.vao === 'string' ? { kieu: q.vao } : { ...(q.vao || { kieu: 'cat' }) }; const M = CHUYEN[v.kieu]; if (!M) throw Error(`Không có chuyển cảnh "${v.kieu}"`); s.vao = { trong: M[0], truoc: M[2], ...v }; C.push(s);
  });
  VONG = null; if (PHIM.noi_vong) { const v = typeof PHIM.noi_vong === 'string' ? { kieu: PHIM.noi_vong } : PHIM.noi_vong, M = CHUYEN[v.kieu]; if (!M || !M[0]) throw Error(`noi_vong: không có chuyển cảnh "${v.kieu}"`); VONG = { trong: M[0], ...v, truoc: 1, tieng: v.tieng || M[1] }; }
  TONG = f; return { khung: TONG, fps: FPS };
}
const CHUYEN = { cat: [0, null, 0], doi_den: [.14, null, .5], chop: [.26, 'tach', .15], bong_bong: [.62, 'vut_len', .52], quat_len: [.32, 'vut', .5], quat_xuong: [.32, 'vut', .5], quat_trai: [.32, 'vut', .5], quat_phai: [.32, 'vut', .5], xoay: [.5, 'vut', .5], lao_qua: [.42, 'vut_len', .55], mo_ra: [.46, 'vut_len', .7], thu_vao: [.6, 'vut', .35], co_ve: [.55, 'soat', .5], nhoe: [.45, null, .5] };
function gio(s, t) { let i = 0; while (i + 1 < s.gio.length && t >= s.gio[i + 1][0]) i++; const g = s.gio[i][1]; return i ? [s.gio[i - 1][1], g, kep((t - s.gio[i][0]) / (s.doi_gio || .16))] : [g, g, 1]; }
function diemNv(s, th, q) { const r = th[q.theo]; if (!r) return null; const m = r.dau; if (!m) return null; const p = m.transformPoint(new DOMPoint(q.x || 0, q.y || 0)); return [p.x, p.y]; }
// ---- vẽ một cảnh tại t (giây trong cảnh), thêm phép dời P của chuyển cảnh
function veCanh(s, t, P) {
  const st = may(s, t), th = {}, gg = gio(s, t); c.save();
  if (P) { const [px, py] = P.tam || [W / 2, H / 2]; c.translate(px + P.dx * W, py + P.dy * H); c.rotate(P.r * Math.PI / 180); c.scale(P.k, P.k); c.translate(-px, -py); }
  const goc = c.getTransform(), V = [];
  const dan = (l, a) => () => { c.globalAlpha = a; datMay(st, l.sau, l.sau < .95); c.drawImage(l.cv, -LE, -LE, W + 2 * LE, H + 2 * LE); };
  if (s.anh_nen) V.push([-5, () => { datMay(st, .9, true); const a = ANH[s.anh_nen], k = Math.max((W + 200) / a.width, (H + 200) / a.height); c.drawImage(a, 540 - a.width * k / 2, 960 - a.height * k / 2, a.width * k, a.height * k); }]);
  else { const [a, b, p] = gg, La = lopBo(s.bo || 'tron', b, s.bo_q); if (p < 1) lopBo(s.bo || 'tron', a, s.bo_q).forEach((l, i) => { V.push([l.z + i * .01, dan(l, 1)]); V.push([La[i].z + i * .01 + .005, dan(La[i], p)]); }); else La.forEach((l, i) => V.push([l.z + i * .01, dan(l, 1)])); }
  const e = i => { const v = (t - s.lead) * 60, k = Math.floor(v); return lerp(s.env[k] || 0, s.env[k + 1] || 0, v - k); };
  for (const o of s.nv) { const r = vaoRa(o, t, s.dai); if (!r) continue; V.push([o.z, () => { datMay(st, 1); const the = c.getTransform(), d = o.di ? tai(o.di, t) : o, u = { ...tuThe(o, t) }; if (typeof o.them === 'function') Object.assign(u, o.them(t, u)); c.globalAlpha = r.a; c.translate(d.x + r.dx, d.y + r.dy); c.scale(d.co * r.k * (o.lat ? -1 : 1), d.co * r.k); u.nhun += r.nhun; const noi = o.noi === true || s.nguoi === o.ten && o.noi !== false ? e() : typeof o.noi === 'function' ? o.noi(t) : 0; const cam = {}; for (const k of ['T', 'P']) { const v = o.cam && o.cam[k]; if (v) { const w = typeof v === 'string' ? { ve: v } : v; if (w.tu !== undefined && t < moc(w.tu, s) || w.den !== undefined && t > moc(w.den, s)) continue; cam[k] = (ben, g) => { if (w.dung !== false) c.rotate(-(ben < 0 ? g - 180 : g) * Math.PI / 180); const L = w.lam ? tai(w.L || (w.L = chuoi([[0, w, 0], ...w.lam], s)), t) : w; trong(() => VAT[w.ve]({ ...L, t }), L.dx || 0, L.dy || 0, L.xoay || 0, L.co || 1); }; } } th[o.ten] = veNguoi(o.L, u, t + o.L.hat, { noi, cam, goc: the, tren_dau: o.tren_dau && (() => o.tren_dau(t)) }); }]); }
  for (const o of s.vat) { const r = vaoRa(o, t, s.dai); if (!r) continue; V.push([o.z, () => { datMay(st, o.sau_ ?? 1); const q = tai(o.L, t); c.globalAlpha = r.a * (q.mo ?? 1); c.translate(q.x + r.dx, q.y + r.dy); if (q.xoay) c.rotate(q.xoay * Math.PI / 180); c.scale((q.co ?? 1) * r.k * (o.lat ? -1 : 1) * (1 + r.nhun * .5), (q.co ?? 1) * r.k * (1 - r.nhun)); if (!VAT[o.ve]) throw Error(`Không có đạo cụ "${o.ve}"`); VAT[o.ve]({ ...q, t }); }]); }
  if (s.ve) V.push([s.ve_z ?? 8, () => { datMay(st, 1); s.ve(t, s, th); }]);
  for (const h of s.hu) if (HU[h.loai]) { const u = t - h.t; if (u >= 0 && u < h.dai) V.push([h.z ?? 12, () => { let q = h; if (h.theo) { const p = diemNv(s, th, h); if (!p) return; const m = goc.inverse(); const v = m.transformPoint(new DOMPoint(...p)); q = { ...h, x: v.x, y: v.y }; c.scale(1, 1); } else datMay(st, 1); HU[h.loai](u, h.dai, q); }]); }
  V.sort((a, b) => a[0] - b[0]); let da = 0; for (const [z, f] of V) { if (!da && z >= 1) { da = 1; den(s, t, gg, .95); } c.save(); f(); c.restore(); } den(s, t, gg, .34, 1);
  c.restore(); s._th = th;
}
// đèn: nền phủ đậm, người phủ nhạt nên vẫn nổi và da không xám; trong nhà có thêm quầng đèn ấm. sang_den: kéo sáng lại
function den(s, t, gg, he, am) {
  const N = g => { const n = NHUOM[g]; return n && !s.khong_nhuom ? n : ['#ffffff', 0]; }, [a, b, p] = gg; let k = lerp(N(a)[1], N(b)[1], p) * he; const dem = lerp(a === 'dem' ? 1 : 0, b === 'dem' ? 1 : 0, p); if (s.sang_den) k *= 1 - tai(s._sd || (s._sd = chuoi(s.sang_den.map(([x, v]) => [x, { v }]), s)), t).v; if (k > .01) { c.save(); c.setTransform(TL.v, 0, 0, TL.v, 0, 0); c.globalCompositeOperation = 'multiply'; c.globalAlpha = k; c.fillStyle = N(b)[1] ? N(b)[0] : N(a)[0]; c.fillRect(0, 0, W, H); c.restore(); }
  if (am && dem > .01 && TRONG_NHA.includes(s.bo)) { c.save(); c.setTransform(TL.v, 0, 0, TL.v, 0, 0); c.globalCompositeOperation = 'soft-light'; c.globalAlpha = dem; c.fillStyle = toa(540, 900, 1050, 'rgba(255,214,140,.85)', 'rgba(255,200,130,.35)', 'rgba(40,20,90,.45)'); c.fillRect(0, 0, W, H); c.restore(); }
}
const TRONG_NHA = ['bep', 'ngu'];
function veChu(s, t) { const nx = C[s.so + 1], tc = nx ? nx.vao.trong ? s.dai - nx.vao.trong * nx.vao.truoc : 1e9 : VONG ? s.dai - VONG.trong - .1 : 1e9; if (t > tc) { const a = 1 - (t - tc) / .1; if (a <= 0) return; c.globalAlpha *= a; } for (const h of s.hu) if (HU_MAN[h.loai]) { const u = t - h.t; if (u >= 0 && u < h.dai) { c.save(); HU_MAN[h.loai](u, h.dai, h); c.restore(); } } for (const n of s.nhan) veNhan(n, t); if (s.ve_tren) { c.save(); s.ve_tren(t, s); c.restore(); } phuDe(s, t); }
// ---- chuyển cảnh
function doi(k, p) { const A = { dx: 0, dy: 0, k: 1, r: 0 }, B = { ...A }; let e = ease('muot', p); e = e * e * (3 - 2 * e); const h = { quat_trai: [-1, 0], quat_phai: [1, 0], quat_len: [0, -1], quat_xuong: [0, 1] }[k]; if (h) { A.dx = h[0] * e; A.dy = h[1] * e; const o = p > .5 ? .035 * Math.sin((p - .5) * TAU) : 0; B.dx = h[0] * (e - 1 + o); B.dy = h[1] * (e - 1 + o); } if (k === 'xoay') { A.r = 200 * ease('vao', p); A.k = 1 + 1.5 * p; B.r = -200 * (1 - ease('ra', p)); B.k = 1 + 1.5 * (1 - p); } if (k === 'lao_qua') { A.k = 1 + 6 * ease('vao', p); B.k = 1 + .5 * (1 - ease('ra', p)); } if (k === 'mo_ra') A.k = 1 + .5 * ease('vao', p); return [A, B]; }
let bd = [], cvA, cvB, cvT;
const laySan = i => (bd[i] && bd[i].width === Math.round(W * TL.v)) ? bd[i] : bd[i] = tam(W * TL.v, H * TL.v);
const veLen = (i, f) => len(laySan(i), () => { c.setTransform(TL.v, 0, 0, TL.v, 0, 0); c.globalAlpha = 1; c.clearRect(0, 0, W, H); f(); });
const dan1 = (cv, a = 1) => { c.save(); c.globalAlpha *= a; c.drawImage(cv, 0, 0, W, H); c.restore(); };
function veHinh(T) { // hình không chữ tại giây T của phim
  const f = T * FPS; let i = C.findIndex(s => f < s.f0 + s.n); if (i < 0) i = C.length - 1; const s = C[i], t = T - s.f0 / FPS; let j = -1; const nx = C[i + 1];
  if (nx && nx.vao.trong && t > s.dai - nx.vao.trong * nx.vao.truoc) j = i + 1; else if (VONG && i === C.length - 1 && t > s.dai - VONG.trong) return veDoi(s, C[0], VONG, t, 0, kep((t - s.dai + VONG.trong) / VONG.trong)); else if (i && s.vao.trong && t < s.vao.trong * (1 - s.vao.truoc)) j = i;
  if (j < 0) return veCanh(s, t); const a = C[j - 1], b = C[j], v = b.vao, tb = T - b.f0 / FPS; return veDoi(a, b, v, T - a.f0 / FPS, tb, kep(tb / v.trong + v.truoc));
}
function veDoi(a, b, v, ta, tb, p) { // cảnh a -> b, đã đi được p
  const k = v.kieu, [A, B] = doi(k, p); if (v.diem) A.tam = v.diem;
  if (k.startsWith('quat')) { veCanh(a, ta, A); veLen(1, () => veCanh(b, tb, B)); const x = B.dx * W, y = B.dy * H; c.save(); c.beginPath(); c.rect(x, y, W, H); c.clip(); dan1(bd[1]); c.restore(); return; }
  if (k === 'doi_den' || k === 'nhoe') { veCanh(a, ta); veLen(1, () => veCanh(b, tb)); const r = k === 'nhoe' ? 34 * Math.sin(Math.PI * p) : 0; if (r > 1) { veLen(2, () => { dan1(c.canvas === bd[2] ? bd[1] : bd[1], 1); }); const n = veLen(3, () => veCanh(a, ta)); c.save(); c.filter = `blur(${r * TL.v}px)`; dan1(n); dan1(bd[1], p); c.restore(); } else dan1(bd[1], p); return; }
  if (k === 'chop') { p < .15 ? veCanh(a, ta) : veCanh(b, tb); c.fillStyle = `rgba(255,255,255,${.96 * (p < .15 ? p / .15 : (1 - (p - .15) / .85) ** 2)})`; c.fillRect(0, 0, W, H); return; }
  if (k === 'xoay' || k === 'lao_qua') { const m = kep((p - .44) / .12); if (m < 1) veCanh(a, ta, A); if (m > 0) { veLen(1, () => veCanh(b, tb, B)); dan1(bd[1], m); } return; }
  if (k === 'bong_bong') { // lao vào một chi tiết -> cả khung thành màu của nó -> bong bóng kính nở ra cảnh mới
    const [x, y] = v.diem || [540, 860], mau = v.mau, q0 = mau ? .5 : .12; if (p < q0 || !mau) { veCanh(a, ta, mau ? { dx: 0, dy: 0, k: 1 + 4.5 * ease('vao', p / q0), r: 0, tam: [x, y] } : null); if (mau) { c.fillStyle = mo(mau, ease('muot', (p - .24) / .2)); c.fillRect(0, 0, W, H); } } else { c.fillStyle = mau; c.fillRect(0, 0, W, H); }
    const u = (p - (mau ? .56 : q0)) / (1 - (mau ? .56 : q0)); if (u > 0) { const r = 1250 * ease('vao', u) + 60 * u, [X, Y] = v.tam || [540, 880]; veLen(1, () => veCanh(b, tb, { dx: 0, dy: 0, k: 1 + .22 * (1 - u), r: 0, tam: [X, Y] })); c.save(); c.clip(o_(X, Y, r)); dan1(bd[1]); c.restore(); for (const [d, w, al] of [[0, 9, .75], [-20, 5, .45], [-44, 20, .16]]) net(o_(X, Y, Math.max(0, r + d)), '#ffffff', w, al * (1 - u * .4)); } return; }
  if (k === 'mo_ra' || k === 'thu_vao') { const [x, y, w, h] = v.khung || [290, 560, 500, 780], u = k === 'mo_ra' ? ease('muot', p) : 1 - ease('muot', p / .72), [d, tr] = k === 'mo_ra' ? [a, b] : [b, a], [td, tt] = k === 'mo_ra' ? [ta, tb] : [tb, ta]; veCanh(d, td, k === 'mo_ra' ? { ...A, tam: [x + w / 2, y + h / 2] } : null); veLen(1, () => veCanh(tr, tt)); const X = x * (1 - u), Y = y * (1 - u), R_ = lerp(w, W, u), G = lerp(h, H, u), al = k === 'mo_ra' ? kep(p / .12) : 1 - kep((p - .84) / .16); c.save(); c.globalAlpha = al; if (v.vien !== 0) { c.fillStyle = v.vien || '#fff'; c.fill(hop(X - 16 * (1 - u), Y - 16 * (1 - u), R_ + 32 * (1 - u), G + 32 * (1 - u), 46 * (1 - u))); } c.clip(hop(X, Y, R_, G, 34 * (1 - u))); const z = Math.max(R_ / W, G / H); c.drawImage(bd[1], X + R_ / 2 - W * z / 2, Y + G / 2 - H * z / 2, W * z, H * z); c.restore(); return; }
  if (k === 'co_ve') { veCanh(a, ta); const n = 5, e = ease('muot', p) * n; veLen(1, () => veCanh(b, tb)); veLen(2, () => { c.lineCap = 'round'; c.strokeStyle = '#fff'; for (let z = 0; z < n; z++) { const u = kep(e - z); if (u <= 0) break; const y0 = (z + .5) * H / n, d = z % 2 ? -1 : 1; for (let m = 0; m < 9; m++) { c.lineWidth = 74; const yy = y0 + (m - 4) * 52, l = kep(u * 1.25 - hash(m + z * 9) * .22); if (l > 0) { c.beginPath(); c.moveTo(d > 0 ? -90 : W + 90, yy + 50); c.lineTo((d > 0 ? -90 : W + 90) + d * (W + 180) * l, yy + 50 - 100 * l); c.stroke(); } } } if (p > .97) { c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); } c.globalCompositeOperation = 'source-in'; dan1(bd[1]); }); dan1(bd[2]); }
}
// độ dịch của hình trong một khung -> cần bao nhiêu lát để nhòe chuyển động
function nhanh(T) { const f = T * FPS; let i = C.findIndex(s => f < s.f0 + s.n); if (i < 0) i = C.length - 1; const s = C[i], t = T - s.f0 / FPS, h = .5 / FPS, a = may(s, t), b = may(s, t + h); let d = Math.hypot((b.x - a.x) * a.z, (b.y - a.y) * a.z) + 700 * Math.abs(Math.log(b.z / a.z)) + 14 * Math.abs(b.xoay - a.xoay); for (const o of [...s.nv, ...s.vat]) if (o.vao || o.ra) { const u = vaoRa(o, t), v = vaoRa(o, t + h); if (u && v) d = Math.max(d, Math.hypot(u.dx - v.dx, u.dy - v.dy)); }
  const nx = C[i + 1]; for (const [q, u] of [[nx, nx && T - nx.f0 / FPS], [i ? s : null, t], [!nx && VONG ? { vao: VONG } : null, T - TONG / FPS]]) if (q && q.vao.trong) { const p = u / q.vao.trong + q.vao.truoc; if (p > 0 && p < 1) { const [A, B] = doi(q.vao.kieu, p), [A2, B2] = doi(q.vao.kieu, kep(p + h / q.vao.trong)); for (const [x, y] of [[A, A2], [B, B2]]) d = Math.max(d, Math.abs(x.dx - y.dx) * W, Math.abs(x.dy - y.dy) * H, 16 * Math.abs(x.r - y.r), 700 * Math.abs(Math.log(x.k / y.k)) * (x.k > 4 ? .3 : 1)); if (q.vao.kieu === 'bong_bong' && q.vao.mau && p < .45) d = Math.max(d, 160 * p); } } return d; }
function veKhung(i, cv) { // khung thứ i -> canvas
  const T = i / FPS; if (cv.width !== Math.round(W * TL.v)) { cv.width = Math.round(W * TL.v); cv.height = Math.round(H * TL.v); } const n = Math.min(KHUNG_NHOE, Math.max(1, Math.round(nhanh(T) / 7)));
  len(cv, () => { c.setTransform(TL.v, 0, 0, TL.v, 0, 0); c.globalAlpha = 1; if (n === 1) veHinh(T); else for (let k = 0; k < n; k++) { veLen(6, () => veHinh(Math.min((TONG - .01) / FPS, T + k / n * .5 / FPS))); dan1(bd[6], 1 / (k + 1)); } let j = C.findIndex(s => i < s.f0 + s.n); if (j < 0) j = C.length - 1; const s = C[j]; veChu(s, T - s.f0 / FPS); const m = PHIM.dau_kenh; if (m) { c.globalAlpha = .55; chu(m, 540, 1790, 30, '#fff', { vien: 6 }); } });
}
// ---- sự kiện tiếng để bộ âm thanh lồng vào
function suKien() {
  const o = []; const them = (t, l, to = 1) => l && o.push([+t.toFixed(3), l, to]);
  C.forEach(s => { const g = s.f0 / FPS, v = s.vao, k = CHUYEN[v.kieu]; if (s.so && k[1] && v.tieng !== false) { them(g - v.trong * v.truoc, v.tieng || k[1], .8); if (v.kieu === 'bong_bong') them(g + .05, 'bong', .7); }
    if (!s.tat_tieng) { s.nhan.forEach(n => n.tieng !== false && them(g + n.t, n.tieng || 'bup', .5)); for (const n of [...s.nv, ...s.vat]) { if (n.im) continue; if (n.vao === 'roi') { them(g + n.vt, 'rot', .5); them(g + n.vt + .33, 'cham', .9); } else if (n.vao === 'bat') them(g + n.vt, 'bup', .55); else if (n.vao === 'nay_len') them(g + n.vt, 'bung', .6); else if (n.vao && n.vao !== 'mo') them(g + n.vt, 'vut', .45); if (n.ra === 'roi') them(g + n.rt, 'tuot', .6); else if (n.ra && n.ra !== 'mo') them(g + n.rt, 'vut', .4); } s.hu.forEach(h => h.tieng !== false && them(g + h.t, h.tieng || TIENG_HU[h.loai], h.to || .55)); }
    if (VONG && !C[s.so + 1] && VONG.tieng) them(TONG / FPS - VONG.trong, VONG.tieng, .8);
    (s.tieng_dong || []).forEach(([t, l, to]) => them(g + moc(t, s), l, to ?? 1)); });
  return { sk: o.filter(x => x[0] >= 0).sort((a, b) => a[0] - b[0]), canh: C.map(s => ({ id: s.id, vai: s.vai || 'A', bat_dau: s.f0 / FPS, dai: s.dai, lead: s.lead, may: [].concat(s.may_goc || PHIM.canh[s.so].may || 'day_cham').map(m => typeof m === 'string' ? m : m.kieu || 'bước'), vao: s.vao.kieu, bo: s.bo, gio: s.gio.map(x => x[1]), nhan: s.nhan.length, hu: s.hu.length, cum: s.cum.map(p => [p.t0, Math.min(p.t1, s.dai), p.tu.map(w => w.s).join(' ')]), im: (s.im_nhac || []).map(([a, d]) => [moc(a, s), d]), so_lam: s.nv.reduce((n, v) => n + v.lam.length, 0) + s.vat.reduce((n, v) => n + v.L.length, 0) })), tong: TONG / FPS };
}
