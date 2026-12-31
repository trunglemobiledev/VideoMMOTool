// Rối 2D có khớp. Gốc (0,0) ở giữa hai bàn chân, y âm là lên. Cao khoảng 1060 đơn vị kể cả tóc.
// Hai tay tính bằng khớp ngược: chỉ cần nói BÀN TAY ở đâu, khuỷu tự gập.
'use strict';
// Tư thế một tay (viết cho tay bên PHẢI khung hình; bên trái tự lật). x,y: chỗ bàn tay; ban: dáng bàn tay; r: xoay bàn tay; k: khuỷu gập ra (1) hay vào (-1)
const TAY = {
  buong: { x: 150, y: -345, ban: 'nam', r: 90 }, chong_hong: { x: 104, y: -418, ban: 'nam', r: 200 },
  xoe: { x: 238, y: -760, ban: 'xoe', r: -78 }, gio_cao: { x: 190, y: -960, ban: 'xoe', r: -85 }, an_mung: { x: 205, y: -950, ban: 'nam', r: -80 },
  che_mieng: { x: 66, y: -752, ban: 'phang', r: -140, e: [142, -588] }, che_mat: { x: 74, y: -862, ban: 'phang', r: -118, e: [156, -640] },
  chong_cam: { x: 40, y: -738, ban: 'chi', r: -112, e: [96, -548] }, chi_len: { x: 176, y: -850, ban: 'chi', r: -88 }, chi_ngang: { x: 300, y: -640, ban: 'chi', r: 0 },
  chi_vao: { x: -80, y: -600, ban: 'chi', r: 180 }, chi_minh: { x: 40, y: -590, ban: 'chi', r: 205 },
  chu_v: { x: 176, y: -838, ban: 'v', r: -84 }, cam: { x: 112, y: -560, ban: 'cam', r: -75, e: [158, -470] }, cam_cao: { x: 200, y: -800, ban: 'cam', r: -85 },
  cam_mieng: { x: 96, y: -770, ban: 'cam', r: -150, e: [168, -590] }, dua_ra: { x: 250, y: -600, ban: 'ngua', r: -14 }, moi: { x: 268, y: -640, ban: 'ngua', r: -30 },
  om_dau: { x: 122, y: -930, ban: 'phang', r: -110 }, ap_ma: { x: 104, y: -792, ban: 'phang', r: -104, e: [158, -600] }, khoanh: { x: -58, y: -556, ban: 'nam', r: 186, e: [138, -508] }, cam_giua: { x: 66, y: -540, ban: 'cam', r: -160, e: [146, -480] }, de_ban: { x: 150, y: -470, ban: 'phang', r: 8 },
  dap_tay: { x: 40, y: -600, ban: 'phang', r: -120, e: [150, -500] }, ngu: { x: 60, y: -770, ban: 'phang', r: -160, e: [140, -600] }, than: { x: 196, y: -640, ban: 'ngua', r: -40 }, chao: { x: 215, y: -860, ban: 'xoe', r: -80 },
};
// Nét mặt. m: độ mở mắt; may: nâng mày, g: góc mày (dương = giận, âm = lo); mieng: dáng miệng; h: độ há; ma: má hồng
const MAT = {
  thuong: { m: 1, may: 0, g: 0, mieng: 'cuoi_nhe', h: 0, ma: .5 }, vui: { m: 1, may: 6, g: -3, mieng: 'cuoi', h: .5, ma: .8 },
  cuoi_to: { m: .86, may: 10, g: -4, mieng: 'rang', h: .8, ma: 1 }, khoai: { m: 1, dac: 'cong', may: 12, g: -4, mieng: 'cuoi', h: 1, ma: 1 },
  ngac_nhien: { m: 1.22, may: 22, g: -5, mieng: 'o', h: .8, ma: .5 }, soc: { m: 1.32, may: 30, g: -9, mieng: 'ha', h: 1, ma: .3 },
  lo: { m: 1.06, may: 10, g: -15, mieng: 'mim', h: .2, ma: .4 }, buon: { m: .8, may: 4, g: -17, mieng: 'xiu', h: .2, ma: .3 },
  nghi: { m: .72, may: 6, g: 9, lech: 14, mieng: 'mep', h: 0, ma: .4 }, tu_dac: { m: .62, may: 8, g: 7, lech: 10, mieng: 'mep', h: .1, ma: .7 },
  gian: { m: .9, may: -8, g: 19, mieng: 'nghien', h: .5, ma: .8 }, dau: { m: 1, dac: 'nhan', may: -2, g: 14, mieng: 'nghien', h: .7, ma: .8 },
  la: { m: 1, dac: 'nhan', may: 6, g: 6, mieng: 'ha', h: 1.2, ma: .9 }, me: { m: 1.15, dac: 'sao', may: 14, g: -8, mieng: 'cuoi', h: .9, ma: 1.2 },
  met: { m: .45, may: -2, g: -10, mieng: 'xiu', h: .3, ma: .2 }, nham: { m: .06, may: 2, g: -4, mieng: 'cuoi_nhe', h: 0, ma: .6 }, che: { m: .55, may: 2, g: 12, lech: 8, mieng: 'xiu', h: .35, ma: .5 },
};
const MAC_DINH = { nghieng: 0, quay: 0, than: 0, nhun: 0, nhay: 0, dx: 0, nx: 0, ny: 0, do: 0, rang: '#fffdf6' };
const chuanTay = v => typeof v === 'string' ? { ...TAY[v] || (() => { throw Error('Không có tư thế tay "' + v + '"') })() } : v && v.the ? { ...TAY[v.the], ...v } : v;
// Trải tư thế khai báo -> số cụ thể
function moTu(truoc, q) {
  const s = { ...truoc, ...q };
  if (q.tay !== undefined) { const [a, b] = Array.isArray(q.tay) ? q.tay : [q.tay, q.tay]; s.T = a ? { k: 1, ...chuanTay(a) } : truoc.T; s.P = b ? { k: 1, ...chuanTay(b) } : truoc.P; }
  if (q.mat !== undefined) { const m = typeof q.mat === 'string' ? MAT[q.mat] : { ...MAT[q.mat.the || 'thuong'], ...q.mat }; if (!m) throw Error('Không có nét mặt "' + q.mat + '"'); s.F = { lech: 0, dac: '', ...m }; }
  return s;
}
const SO = ['nghieng', 'quay', 'than', 'nhun', 'nhay', 'dx', 'nx', 'ny', 'do'];
// Tư thế tại t: đi từ mốc trước sang mốc sau, có lấy đà ngược chiều và quá đà nhẹ
function tuThe(nv, t) {
  const L = nv.lam; let i = 0; while (i + 1 < L.length && t >= L[i + 1].t) i++;
  const b = L[i]; if (!i) return b.s;
  const a = L[i - 1].s, d = b.trong || .24, p = (t - b.t) / d; if (p >= 1) return b.s;
  const e = ease(b.kieu || 'nay', p), s = { ...b.s };
  for (const k of SO) s[k] = lerp(a[k], b.s[k], e);
  for (const k of ['T', 'P']) { const A = a[k], B = b.s[k]; if (!A.toi && !B.toi) { const xa = Math.hypot(A.x - B.x, A.y - B.y); let dr = ((B.r - A.r + 540) % 360) - 180; s[k] = { ...(p > .4 ? B : A), x: lerp(A.x, B.x, e) + Math.sin(Math.PI * kep(p)) * xa * .16, y: lerp(A.y, B.y, e), r: A.r + dr * e, k: lerp(A.k, B.k, e), e: B.e || A.e, ew: lerp(A.e ? 1 : 0, B.e ? 1 : 0, kep(e)) }; if (A.e && B.e) s[k].e = [lerp(A.e[0], B.e[0], e), lerp(A.e[1], B.e[1], e)]; } }
  const F = {}; for (const k of ['m', 'may', 'g', 'h', 'ma', 'lech']) F[k] = lerp(a.F[k], b.s.F[k], kep(e, 0, 1.1)); const n = p > .35 ? b.s.F : a.F; F.dac = n.dac; F.mieng = n.mieng; s.F = F;
  if (p < .5 && a.F.mieng !== b.s.F.mieng) F.m *= p > .18 ? .25 : 1;   // chớp mắt khi đổi nét mặt
  return s;
}
// ---- bàn tay: gốc ở cổ tay, ngón chỉ theo +x
function banTay(kieu, da, lat) {
  const v = toi(da, .34), ng = (x, y, r, l, w = 17) => trong(() => { const p = hop(-4, -w / 2, l + 4, w, w / 2); c.fillStyle = ngang(0, l, da, sang(da, .18)); c.fill(p); net(p, v, 2.2, .45); }, x, y, r);
  const long = () => { const p = hop(-10, -25, 58, 50, 23); c.fillStyle = ngang(-10, 48, da, sang(da, .1)); c.fill(p); net(D('M4,-25 H26 Q48,-22 48,0 Q48,22 26,25 H4'), v, 2.2, .4); };
  if (lat) c.scale(1, -1);
  if (kieu === 'xoe') { [[40, -17, -24, 44], [46, -6, -8, 50], [45, 7, 8, 48], [38, 18, 24, 38]].forEach(a => ng(...a)); long(); ng(8, -20, -66, 38, 18); }
  else if (kieu === 'phang') { [[42, -17, -3, 38], [45, -6, 0, 43], [44, 6, 1, 41], [39, 17, 4, 33]].forEach(a => ng(...a)); long(); ng(6, -17, -34, 36, 17); }
  else if (kieu === 'ngua') { [[42, 14, 10, 38], [45, 5, 3, 42], [44, -5, -4, 40], [39, -15, -12, 32]].forEach(a => ng(...a)); long(); net(D('M8,2 Q24,-8 38,-2'), v, 2.2, .4); ng(10, -20, -62, 34, 17); }
  else if (kieu === 'chi') { ng(36, -15, -4, 58, 18); long(); [[-5], [7], [18]].forEach(([y]) => { const p = hop(20, y - 8, 27, 16, 8); c.fillStyle = da; c.fill(p); net(p, v, 2, .45); }); ng(8, -6, -14, 30, 17); }
  else if (kieu === 'v') { ng(36, -15, -17, 58, 18); ng(40, -3, 12, 58, 18); long(); [[8], [18]].forEach(([y]) => { const p = hop(22, y - 8, 25, 16, 8); c.fillStyle = da; c.fill(p); net(p, v, 2, .45); }); ng(12, 4, -30, 28, 17); }
  else { const p = hop(-10, -27, 58, 54, 25); c.fillStyle = ngang(-10, 48, da, sang(da, .1)); c.fill(p); net(p, v, 2.2, .35);[-17, -5, 7, 18].forEach(y => net(D(`M22,${y + 6} h22`), v, 2.4, .4)); ng(6, kieu === 'cam' ? -18 : -10, kieu === 'cam' ? 24 : 18, 32, 18); }
}
// ---- cánh tay hai đốt
function canhTay(v, x, y, ben, q, ve) {
  // v: góc vai; (x,y) bàn tay; ben: -1 trái, 1 phải
  const L1 = 168, L2 = 158; let dx = x - v[0], dy = y - v[1], d = Math.hypot(dx, dy) || 1; const m = L1 + L2 - 4; let gian = 1;
  if (d > m) { gian = Math.min(1.16, d / m); if (d > m * 1.16) { x = v[0] + dx / d * m * 1.16; y = v[1] + dy / d * m * 1.16; } dx = x - v[0]; dy = y - v[1]; d = Math.hypot(dx, dy); }
  const a = Math.atan2(dy, dx), l1 = L1 * gian, l2 = L2 * gian, k = Math.acos(kep((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  const chieu = ben * (q.k ?? 1) >= 0 ? 1 : -1;
  // khuỷu chọn phía thấp và xa thân
  let e = [v[0] + Math.cos(a + k) * l1, v[1] + Math.sin(a + k) * l1], e2 = [v[0] + Math.cos(a - k) * l1, v[1] + Math.sin(a - k) * l1];
  const diem = p => p[0] * chieu * 1.0 + p[1] * .55; if (diem(e2) > diem(e)) e = e2;
  if (q.e) { const w = q.ew ?? 1; e = [lerp(e[0], ben * q.e[0], w), lerp(e[1], q.e[1], w)]; }
  const r2 = Math.atan2(y - e[1], x - e[0]) * 180 / Math.PI;
  ve({ v, e, w: [x, y], r2, d: gian }); return { e, r2, w: [x, y] };
}
function ong(P, w0, w1, m, q = {}) { // ống tay thuôn, khớp tròn
  const [a, b] = P, g = Math.atan2(b[1] - a[1], b[0] - a[0]), n = [-Math.sin(g), Math.cos(g)], p = new Path2D();
  p.moveTo(a[0] + n[0] * w0, a[1] + n[1] * w0); p.lineTo(b[0] + n[0] * w1, b[1] + n[1] * w1); p.arc(b[0], b[1], w1, g + Math.PI / 2, g - Math.PI / 2, true); p.lineTo(a[0] - n[0] * w0, a[1] - n[1] * w0); p.arc(a[0], a[1], w0, g - Math.PI / 2, g + Math.PI / 2, true); p.closePath();
  return p;
}
// ---- mặt
function mieng(F, noi, rang, q) {
  let k = F.mieng, h = F.h; const u = noi || 0;
  if (u > .02 && !['rang', 'nghien'].includes(k)) { h = Math.max(h * .45, u * 1.05); if (['cuoi_nhe', 'mim', 'mep'].includes(k)) k = 'cuoi'; if (k === 'xiu') k = 'ha'; }
  const toi_ = '#5a1626', luoi = '#ee7078';
  const trongMieng = (p, day) => { c.fillStyle = toi_; c.fill(p); c.save(); c.clip(p); c.fillStyle = luoi; c.fill(o_(0, day, 34, 20)); c.fillStyle = rang; c.fill(hop(-60, -40, 120, 38 + Math.min(12, h * 12), 7)); c.restore(); net(p, '#7c2636', 4, .9); };
  if (k === 'rang' || k === 'nghien') { // hàm răng hai hàng, lấy kéo mép theo lời nói
    const w = k === 'rang' ? 62 : 52, hh = 24 + 12 * h + u * 10, cong = k === 'rang' ? 17 : -5, p = D(`M${-w},${-hh / 2 - cong * .45} Q0,${-hh / 2 + cong * .75} ${w},${-hh / 2 - cong * .45} Q${w + 9},${cong * .1} ${w * .72},${hh * .45} Q0,${hh / 2 + cong * 1.25} ${-w * .72},${hh * .45} Q${-w - 9},${cong * .1} ${-w},${-hh / 2 - cong * .45}Z`);
    c.fillStyle = rang; c.fill(p); c.save(); c.clip(p); const v = toi(rang, .3);
    for (let i = -4; i <= 4; i++) net(D(`M${i * 14},${-hh} V${hh * 1.4}`), v, 2.6, .55); net(D(`M${-w - 5},${-cong * .2} Q0,${cong * .95} ${w + 5},${-cong * .2}`), v, 3, .7); c.fillStyle = doc(-hh / 2 - 9, 0, 'rgba(70,20,40,.32)', 'rgba(70,20,40,0)'); c.fillRect(-90, -hh, 180, hh); c.restore(); net(p, '#a8434e', 5);
  } else if (k === 'cuoi') { const a = 16 + 42 * h; trongMieng(D(`M-48,-12 Q0,6 48,-12 Q46,${a * .7} 0,${a} Q-46,${a * .7} -48,-12Z`), a * .92); }
  else if (k === 'ha') { const a = 26 + 40 * h; trongMieng(D(`M-34,-18 Q0,-30 34,-18 Q${40},${a * .6} 0,${a} Q-40,${a * .6} -34,-18Z`), a * .92); }
  else if (k === 'o') { const p = o_(0, 6, 17 + 6 * h, 14 + 18 * h); c.fillStyle = toi_; c.fill(p); c.save(); c.clip(p); c.fillStyle = luoi; c.fill(o_(0, 34, 20, 18)); c.restore(); net(p, '#b34a55', 7); }
  else if (k === 'cuoi_nhe') net(D('M-32,-4 Q0,20 32,-4'), '#a13c48', 7);
  else if (k === 'mep') net(D('M-24,6 Q8,10 30,-10'), '#a13c48', 7);
  else if (k === 'mim') net(D('M-24,2 Q-12,-6 0,2 T24,2'), '#a13c48', 7);
  else { const a = 6 + 26 * h; if (h > .3) trongMieng(D(`M-30,12 Q0,-22 30,12 Q0,${a * .4} -30,12Z`), 20); else net(D('M-26,10 Q0,-14 26,10'), '#a13c48', 7); }
}
function matNguoi(s, L, t, noi, hat) {
  const F = s.F, q = s.quay * 26, da = L.da; // quay đầu: các nét trượt ngang trên khối tròn
  let m = F.m; if (!F.dac && m > .3) { const ck = 2.6 + hash(hat) * 1.4, p = (t + hash(hat + 3) * ck) % ck; if (p < .13 && t > .15) m *= Math.abs(p / .065 - 1); }
  const phu = L.nu;
  for (const i of [-1, 1]) { c.fillStyle = toa(i * 62 + q * .8, 46, 40, mo('#ff6f6a', .42 * F.ma), mo('#ff6f6a', 0)); c.fill(o_(i * 62 + q * .8, 46, 40, 32)); }
  if (s.do > .01) { c.fillStyle = mo('#e8322c', .6 * kep(s.do)); c.fill(dauPath(L)); }
  for (const i of [-1, 1]) trong(() => {
    const g = 1 - .16 * kep(i * s.quay, 0, 1); c.scale(g, 1);
    if (F.dac === 'nhan') net(D(i < 0 ? 'M-22,-16 L18,2 L-22,18' : 'M22,-16 L-18,2 L22,18'), '#33202e', 8);
    else if (F.dac === 'cong') net(D('M-26,8 Q0,-28 26,8'), '#33202e', 9);
    else {
      const ry = 27 * m, rx = 29; if (ry < 4) { net(D('M-27,2 Q0,12 27,2'), '#33202e', 7); if (phu) net(D(`M${i * 25},3 l${i * 11},5`), '#33202e', 5); } else {
        const p = D(`M${-rx},2 Q${-rx * .8},${-ry * 1.12} 0,${-ry} Q${rx * .85},${-ry * 1.08} ${rx},0 Q${rx * .6},${ry * .95} 0,${ry * .92} Q${-rx * .7},${ry * .9} ${-rx},2Z`);
        c.fillStyle = doc(-ry, ry, '#dfe2ee', '#ffffff', '#ffffff'); c.fill(p); c.save(); c.clip(p);
        const ix = kep(s.nx, -1, 1) * 12 + s.quay * 5, iy = kep(s.ny, -1, 1) * 9;
        if (F.dac === 'sao') { c.fillStyle = '#ffb81f'; saoPath(ix, iy, 25, .5); c.fill(); } else { c.fillStyle = toa(ix, iy + 7, 22, '#8a5030', '#4a2417', '#2a130e'); c.fill(o_(ix, iy, 19.5)); c.fillStyle = '#150a0c'; c.fill(o_(ix, iy, 9.5)); c.fillStyle = '#fff'; c.fill(o_(ix - 7, iy - 8, 6)); c.fill(o_(ix + 7, iy + 7, 2.8)); }
        c.fillStyle = doc(-ry, -ry + 15, 'rgba(50,20,50,.42)', 'rgba(50,20,50,0)'); c.fillRect(-40, -ry - 4, 80, 22); c.restore();
        net(D(`M${-rx},2 Q${-rx * .8},${-ry * 1.12} 0,${-ry} Q${rx * .85},${-ry * 1.08} ${rx},0`), '#33202e', phu ? 7 : 6); if (phu) net(D(`M${i * rx * .96},-1 l${i * 12},-9 M${i * rx * .8},${-ry * .62} l${i * 10},-10`), '#33202e', 5);
      }
    }
    trong(() => net(D(i < 0 ? 'M26,4 Q0,-11 -28,2' : 'M-26,4 Q0,-11 28,2'), L.may || toi(L.toc.mau, .1), phu ? 7 : 12), 0, -46 - F.may - (i > 0 ? F.lech : 0) - (m - 1) * 14, i * -F.g);
  }, i * 45 + q, 0);
  if (L.kinh) { for (const i of [-1, 1]) { c.fillStyle = 'rgba(255,255,255,.14)'; c.fill(o_(i * 46 + q, 2, 40)); net(o_(i * 46 + q, 2, 40), L.kinh === true ? '#4a3028' : L.kinh, 6); net(D(`M${i * 86 + q},-2 L${i * 104},-8`), '#4a3028', 5); } net(D(`M${-7 + q},0 q7,-6 14,0`), '#4a3028', 6); }
  // mũi
  net(D(`M${q * 1.3 - 3},18 Q${q * 1.45 + 13 * (s.quay < 0 ? -1 : 1)},42 ${q * 1.3 - 5},46`), toi(da, .3), 5, .75); c.fillStyle = mo('#fff', .35); c.fill(o_(q * 1.4 + 1, 34, 5, 7));
  if (L.ria) { const m2 = L.ria === true ? '#c9ccd4' : L.ria; trong(() => { for (const i of [-1, 1]) khoi(D(`M0,-4 Q${i * 22},-18 ${i * 46},0 Q${i * 62},12 ${i * 76},-8 Q${i * 68},26 ${i * 40},20 Q${i * 16},18 0,6Z`), m2, { y: [-14, 24], day: .4 }); }, q * 1.15, 58); }
  trong(() => mieng(F, noi, s.rang, s), q * 1.12, (L.ria ? 88 : 80) + F.h * 2, 0, (1 - .1 * Math.abs(s.quay)) * (s.mieng_to || 1));
}
const saoPath = (x, y, r, k = .42) => { c.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, q = i % 2 ? r * k : r; c.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } c.closePath(); };
const dauPath = L => L.nu ? D('M-100,-40 Q-104,-138 0,-140 Q104,-138 100,-40 Q100,46 62,96 Q30,134 0,134 Q-30,134 -62,96 Q-100,46 -100,-40Z') : D('M-104,-46 Q-104,-138 0,-140 Q104,-138 104,-46 Q106,38 84,92 Q54,136 0,137 Q-54,136 -84,92 Q-106,38 -104,-46Z');
// ---- tóc, khăn, mũ: [sau đầu, trước mặt]
const TOC = {
  ngan: [m => { }, (m, q) => { khoi(D(`M-112,-22 Q-132,-124 -70,-166 Q-20,-196 44,-176 Q118,-158 116,-62 Q116,-34 108,-16 Q100,-50 92,-70 Q60,-60 34,-92 Q10,-62 -26,-64 Q-20,-78 -16,-90 Q-50,-56 -88,-58 Q-104,-44 -112,-22Z`), m, { y: [-190, -20], loe: 1.5 }); net(D('M-78,-120 Q-20,-168 48,-140'), sang(m, .5), 7, .35); }],
  re_ngoi: [m => { }, m => { khoi(D('M-110,-10 Q-134,-150 -30,-176 Q92,-196 116,-74 Q120,-30 108,-6 Q104,-66 62,-98 Q-8,-88 -44,-126 Q-54,-76 -96,-60 Q-106,-40 -110,-10Z'), m, { y: [-190, 0], loe: 1.4 }); net(D('M-34,-132 Q20,-160 74,-128'), sang(m, .5), 7, .35); }],
  hoi: [m => { }, m => { khoi(D('M-104,-58 Q-108,-152 0,-158 Q108,-152 104,-58 Q84,-104 0,-106 Q-84,-104 -104,-58Z'), m, { y: [-160, -60] }); }],
  bob: [m => khoi(D('M-128,60 Q-160,-150 0,-182 Q160,-150 128,60 Q120,104 78,98 L-78,98 Q-120,104 -128,60Z'), toi(m, .14), { y: [-180, 100] }), m => { khoi(D('M-116,70 Q-146,-60 -104,-124 Q-54,-186 24,-176 Q118,-166 122,-40 Q128,30 114,72 Q98,40 100,-30 Q92,-62 78,-84 Q30,-58 -10,-92 Q-46,-54 -88,-52 Q-100,10 -98,52 Q-104,66 -116,70Z'), m, { y: [-180, 80], loe: 1.5 }); net(D('M-82,-112 Q-20,-162 60,-136'), sang(m, .5), 8, .35); }],
  dai: [m => khoi(D('M-124,250 Q-164,-140 0,-182 Q164,-140 124,250 Q60,280 0,272 Q-60,280 -124,250Z'), toi(m, .14), { y: [-180, 260] }), m => { khoi(D('M-112,60 Q-142,-70 -100,-126 Q-50,-184 20,-176 Q116,-168 120,-44 Q124,20 112,64 Q100,20 98,-40 Q60,-70 34,-126 Q-20,-60 -90,-46 Q-100,10 -112,60Z'), m, { y: [-180, 80], loe: 1.5 }); net(D('M-78,-116 Q-20,-160 50,-140'), sang(m, .5), 8, .35); }],
  bui: [m => { khoi(o_(0, -192, 56, 50), m, { y: [-240, -140] }); }, m => { khoi(D('M-108,0 Q-130,-120 -60,-158 Q0,-184 60,-158 Q130,-120 108,0 Q102,-60 60,-104 Q0,-74 -60,-104 Q-102,-60 -108,0Z'), m, { y: [-180, 0], loe: 1.4 }); }],
  bac: [m => { }, m => { for (const i of [-1, 1]) khoi(D(`M${i * 98},-70 Q${i * 140},-60 ${i * 128},-6 Q${i * 134},30 ${i * 98},34 Q${i * 108},-10 ${i * 98},-70Z`), m, { y: [-70, 40], day: .6 }); }],
};
const DOI = { // đồ đội
  khan: [m => khoi(D('M-134,30 Q-150,-150 0,-192 Q150,-150 134,30 Q124,120 60,158 L-60,158 Q-124,120 -134,30Z'), toi(m, .2), { y: [-190, 160] }), m => { const p = D('M0,-196 Q-146,-160 -132,30 Q-122,124 -44,162 Q0,176 44,162 Q122,124 132,30 Q146,-160 0,-196Z M0,-118 Q92,-98 92,-6 Q90,88 40,126 Q0,146 -40,126 Q-90,88 -92,-6 Q-92,-98 0,-118Z'); c.save(); c.fillStyle = doc(-190, 170, sang(m, .14), m, toi(m, .25)); c.fill(p, 'evenodd'); c.restore(); net(D('M0,-120 Q-94,-100 -94,-6 Q-92,88 -42,128 M0,-120 Q94,-100 94,-6 Q92,88 42,128'), toi(m, .5), 6, .6); net(D('M-14,-180 Q-118,-130 -116,10 M22,-182 Q96,-150 114,-60'), sang(m, .5), 6, .3); khoi(D('M-10,150 Q-54,132 -58,176 Q-40,196 -8,170 L8,170 Q40,196 58,176 Q54,132 10,150Z'), m, { y: [140, 196], day: .5 }); }],
  non: [m => { }, m => { khoi(D('M0,-262 L176,-86 Q0,-40 -176,-86Z'), '#ead9a0', { y: [-260, -60] }); for (let i = 1; i < 6; i++) net(D(`M${-29 * i},${-262 + 29.5 * i} Q0,${-250 + 34.5 * i} ${29 * i},${-262 + 29.5 * i}`), '#b9974e', 3, .5); }],
  mu_noi: [m => { }, m => { khoi(D('M-128,-92 Q-150,-196 10,-204 Q160,-196 132,-94 Q0,-128 -128,-92Z'), m || '#6a3a34', { y: [-200, -90] }); khoi(o_(8, -204, 12, 9), m || '#6a3a34', { y: [-212, -196], day: .3 }); }],
  bang_do: [m => { }, m => { khoi(D('M-108,-96 Q0,-140 108,-96 L106,-66 Q0,-108 -106,-66Z'), m || '#e0453c', { y: [-120, -66], day: .4 }); khoi(D('M100,-90 q34,-20 40,4 q-10,14 -36,8 q30,14 18,32 q-20,2 -26,-34Z'), m || '#e0453c', { y: [-100, -50], day: .3 }); }],
};
function ao(L) {
  const A = L.ao, m = A.mau, vai = L.nu ? 100 : 116, eo = L.nu ? 74 : 92, y0 = -372;
  const than = D(`M${-vai},-664 Q${-vai - 6},-560 ${-eo},-480 Q${-eo - 4},-420 ${-eo - 10},${y0} Q0,${y0 + 18} ${eo + 10},${y0} Q${eo + 4},-420 ${eo},-480 Q${vai + 6},-560 ${vai},-664 Q60,-706 0,-704 Q-60,-706 ${-vai},-664Z`);
  if (A.kieu === 'ba_lo' || A.kieu === 'yem') {
    khoi(than, L.da, { y: [-700, -380] }); net(D('M-46,-640 q22,12 40,2 M46,-640 q-22,12 -40,2'), toi(L.da, .3), 4, .6);
    const p = A.kieu === 'ba_lo' ? D(`M-72,-694 L-46,-700 Q-40,-600 0,-600 Q40,-600 46,-700 L72,-694 Q70,-600 ${vai - 2},-566 Q${eo + 2},-470 ${eo + 12},${y0} Q0,${y0 + 20} ${-eo - 12},${y0} Q${-eo - 2},-470 ${-vai + 2},-566 Q-70,-600 -72,-694Z`) : D(`M0,-668 L${vai - 22},-556 Q${eo},-470 ${eo + 6},${y0} Q0,${y0 + 18} ${-eo - 6},${y0} Q${-eo},-470 ${-vai + 22},-556Z`);
    khoi(p, m, { y: [-690, -370] }); if (A.kieu === 'yem') net(D('M-4,-666 L-34,-700 M4,-666 L34,-700'), m, 6);
    net(D(`M${-eo + 14},-500 Q${-eo + 10},-440 ${-eo + 8},-396`), '#fff', 7, .4);
  } else {
    khoi(than, m, { y: [-700, -370] });
    if (A.kieu === 'thun') { c.fillStyle = L.da; c.fill(D('M-40,-704 Q0,-650 40,-704Z')); net(D('M-42,-703 Q0,-646 42,-703'), toi(m, .25), 7, .7); }
    if (A.kieu === 'so_mi') { khoi(D('M-52,-706 L0,-660 L-30,-622 L-70,-690Z'), sang(m, .25), { y: [-700, -620], day: .4 }); khoi(D('M52,-706 L0,-660 L30,-622 L70,-690Z'), sang(m, .25), { y: [-700, -620], day: .4 }); net(D('M0,-656 V-370'), toi(m, .3), 4, .6);[-600, -530, -460].forEach(y => { c.fillStyle = toi(m, .35); c.fill(o_(9, y, 6)); }); }
    if (A.kieu === 'ba_ba') { net(D('M0,-690 V-370 M-44,-700 Q0,-660 44,-700'), toi(m, .35), 5, .7);[-630, -560, -490, -420].forEach(y => { c.fillStyle = sang(m, .5); c.fill(o_(0, y, 7)); }); for (const i of [-1, 1]) net(D(`M${i * 34},-440 h${i * 38} v34 h${-i * 38}z`), toi(m, .3), 4, .6); }
    if (A.kieu === 'khoac') { khoi(D(`M-40,-702 L0,-600 L40,-702 L34,${y0 + 10} L-34,${y0 + 10}Z`), A.trong || '#f2607c', { y: [-700, -370], day: .5 }); }
    if (A.kieu === 'blouse') { khoi(D('M-46,-704 L0,-620 L46,-704 L26,-560 L0,-540 L-26,-560Z'), '#7fd0d8', { y: [-700, -540], day: .4 }); net(D('M0,-540 V-370'), toi(m, .3), 4, .6); net(D('M-58,-690 Q-70,-560 -20,-540 M58,-690 Q66,-590 30,-560'), '#3b4a5e', 8, .9); }
    if (A.kieu === 'len') { for (let y = -640; y < -390; y += 26) net(D(`M${-vai},${y} Q0,${y + 14} ${vai},${y}`), toi(m, .22), 3, .35); khoi(D('M-52,-716 Q0,-690 52,-716 L48,-676 Q0,-654 -48,-676Z'), sang(m, .1), { y: [-716, -660], day: .4 }); }
  }
  if (A.hoa) for (let i = 0; i < 9; i++) hoa((hash(i + 1) - .5) * 150, -640 + hash(i + 20) * 250, 11, A.hoa);
  if (L.tap_de) { khoi(D(`M${-eo + 12},-600 H${eo - 12} L${eo + 4},${y0 + 30} Q0,${y0 + 50} ${-eo - 4},${y0 + 30}Z`), L.tap_de, { y: [-600, -340] }); net(D(`M${-eo + 14},-598 L-50,-700 M${eo - 14},-598 L50,-700`), L.tap_de, 10); khoi(hop(-34, -480, 68, 54, 10), toi(L.tap_de, .08), { y: [-480, -426], day: .4 }); }
}
const hoa = (x, y, r, m) => { for (let i = 0; i < 5; i++) { const a = i * TAU / 5 - .3; c.fillStyle = m; c.fill(o_(x + Math.cos(a) * r * .75, y + Math.sin(a) * r * .75, r * .55)); } c.fillStyle = '#ffc83d'; c.fill(o_(x, y, r * .42)); };
function duoi(L, t, s) {
  const Q = L.quan, m = Q.mau; const chan = (i, mm, w = 34) => { khoi(ong([[i * 46, -300], [i * 46, -44]], w, w * .74, mm), mm, { y: [-300, -40] }); };
  const giay = () => { for (const i of [-1, 1]) khoi(D(`M${i * 46 - 30},-6 Q${i * 46 - 36},-46 ${i * 46},-46 Q${i * 46 + 36},-46 ${i * 46 + 30 + i * 12},-6 Q${i * 46},4 ${i * 46 - 30},-6Z`), L.giay || L.da, { y: [-46, 0], day: .6 }); };
  if (Q.kieu === 'vay') { for (const i of [-1, 1]) chan(i * .8, L.da, 28); giay(); khoi(D('M-82,-392 Q0,-372 82,-392 Q118,-240 136,-110 Q0,-74 -136,-110 Q-118,-240 -82,-392Z'), m, { y: [-390, -90] }); for (const x of [-60, -10, 44]) net(D(`M${x * .7},-350 Q${x * 1.1},-220 ${x * 1.4},-104`), toi(m, .3), 5, .4); if (Q.dai) khoi(D('M-86,-404 Q0,-380 86,-404 L84,-368 Q0,-344 -84,-368Z'), Q.dai, { y: [-404, -350], day: .4 }); }
  else if (Q.kieu === 'dui') { for (const i of [-1, 1]) chan(i, L.da); giay(); khoi(D('M-104,-392 Q0,-372 104,-392 Q118,-300 122,-216 Q64,-200 10,-212 L0,-262 L-10,-212 Q-64,-200 -122,-216 Q-118,-300 -104,-392Z'), m, { y: [-390, -200] }); if (Q.hoa) for (let i = 0; i < 9; i++) hoa((i % 3 - 1) * 66 + (hash(i) - .5) * 24, -356 + Math.floor(i / 3) * 50 + hash(i + 9) * 14, 13, Q.hoa); }
  else { for (const i of [-1, 1]) khoi(ong([[i * 48, -330], [i * 48, -56]], 52, Q.kieu === 'ong_rong' ? 52 : 40, m), m, { y: [-330, -50] }); giay(); khoi(D('M-102,-392 Q0,-372 102,-392 Q110,-330 100,-286 L0,-270 L-100,-286 Q-110,-330 -102,-392Z'), m, { y: [-390, -270], bong: .4, loe: .4 }); }
}
// vẽ cả người. noi: độ há miệng theo tiếng 0..1; doCam: {T: fn, P: fn} vẽ đồ cầm trong tay
function veNguoi(L, s, t, q = {}) {
  const hat = L.hat || 1, tho = Math.sin(t * 2.3 + hat) * 3, noi = q.noi || 0, ra = {};
  c.save(); c.translate(s.dx, s.nhay); if (!q.khongBong && s.nhay > -400) { c.save(); c.translate(0, -s.nhay); c.fillStyle = toa(0, 0, 150, 'rgba(30,10,50,.34)', 'rgba(30,10,50,0)'); c.scale(1, .16); c.fill(o_(0, 0, 150 * (1 + s.nhay / 900))); c.restore(); }
  c.scale(1 + s.nhun * .5, 1 - s.nhun);
  duoi(L, t, s); c.translate(0, -390); c.rotate((s.than + lac(t, hat) * .5) * Math.PI / 180); c.translate(0, 390 + tho * .4);
  const vai = L.nu ? 88 : 102, dau = [s.quay * 9 + lac(t * .9, hat + 4) * 1.5, -884 - tho * .7 - noi * 3];
  const mt = c.getTransform(), tayAo = L.ao.kieu === 'ba_lo' || L.ao.kieu === 'yem' ? 0 : ['thun'].includes(L.ao.kieu) || L.ao.ngan ? .52 : 1.7;
  const ve1 = (ben) => { // một cánh tay
    let T = ben < 0 ? s.T : s.P, x, y, r = T.r || 0;
    if (T.toi) { const v = typeof T.toi === 'function' ? T.toi(t) : T.toi, m = mt.inverse().multiply(q.goc || new DOMMatrix()), p = m.transformPoint(new DOMPoint(v[0], v[1])); x = p.x; y = p.y; } else { x = ben * T.x; y = T.y; }
    if (T.rung) { x += Math.sin(t * T.rung[2] * TAU) * T.rung[0]; y += Math.sin(t * T.rung[2] * TAU + .6) * T.rung[1]; } else { x += lac(t * 1.1, hat + ben * 2) * 2.4; y += lac(t * 1.3, hat + ben) * 2.4; }
    canhTay([ben * vai, -640], x, y, ben, T, g => {
      const m = L.da, p1 = ong([g.v, g.e], 31, 26, m), p2 = ong([g.e, g.w], 26, 20, m); khoi(p1, m, { y: [-700, -400], day: .7 });
      if (tayAo && tayAo < 1) { const e = [lerp(g.v[0], g.e[0], tayAo), lerp(g.v[1], g.e[1], tayAo)]; khoi(p2, m, { y: [-700, -400], day: .7 }); khoi(ong([g.v, e], 40, 38), L.ao.mau, { y: [-700, -500], day: .7 }); }
      else if (tayAo > 1) { const e = [lerp(g.e[0], g.w[0], .8), lerp(g.e[1], g.w[1], .8)]; khoi(p2, m, { y: [-700, -400], day: .7 }); khoi(ong([g.e, e], 33, 31), L.ao.mau, { y: [-900, -400], day: .7 }); khoi(ong([g.v, g.e], 39, 33), L.ao.mau, { y: [-700, -450], day: .7 }); }
      else khoi(p2, m, { y: [-900, -400], day: .7 });
      const goc = T.r === undefined ? g.r2 : (ben < 0 ? 180 - r : r) + (T.rung ? Math.sin(t * T.rung[2] * TAU) * (T.rung[3] || 0) : 0);
      c.save(); c.translate(...g.w); ra[ben < 0 ? 'T' : 'P'] = { m: c.getTransform().rotate(goc), goc };
      const cam = q.cam && q.cam[ben < 0 ? 'T' : 'P']; if (cam) { c.save(); c.rotate((ben < 0 ? goc - 180 : goc) * Math.PI / 180); if (ben < 0) c.scale(1, 1); cam(ben, goc); c.restore(); }
      c.rotate(goc * Math.PI / 180); banTay(T.ban || 'nam', m, ben < 0 ? true : false); c.restore();
    });
  };
  const truocMat = T => !T.toi && (T.y < -720 && T.x < 130), tr = q.tayTruoc || {}; const sau = b => { const T = b < 0 ? s.T : s.P; return T.sau; };
  for (const b of [-1, 1]) if (sau(b)) ve1(b);
  const D_ = L.doi && DOI[L.doi.kieu], hh = TOC[(L.toc || {}).kieu || 'ngan'];
  const xoayDau = () => { c.translate(0, -740); c.rotate((s.nghieng + lac(t * .8, hat + 9) * .7) * Math.PI / 180); c.translate(0, 740); c.translate(...dau); };
  c.save(); xoayDau(); if (!(L.doi && L.doi.kieu === 'khan')) hh[0](L.toc.mau); if (D_) D_[0](L.doi.mau); c.restore();
  khoi(D('M-38,-790 L-40,-700 Q0,-664 40,-700 L38,-790Z'), toi(L.da, .1), { y: [-790, -680], bong: 1.6 }); ao(L);
  c.save(); xoayDau(); ra.dau = c.getTransform();
  for (const i of [-1, 1]) if (!(L.doi && L.doi.kieu === 'khan')) { khoi(o_(i * 106 - s.quay * 12, 8, 21, 32), L.da, { y: [-24, 40], day: .5 }); net(D(`M${i * 110 - s.quay * 12},-8 q${i * 8},14 ${-i * 3},26`), toi(L.da, .35), 4, .6); if (L.khuyen) { c.fillStyle = L.khuyen; c.fill(o_(i * 108 - s.quay * 12, 48, 8)); } }
  khoi(dauPath(L), L.da, { y: [-140, 137], loe: .7 }); matNguoi(s, L, t, noi, hat);
  if (!(L.doi && L.doi.kieu === 'khan')) hh[1](L.toc.mau, s); else { c.save(); c.clip(dauPath(L)); khoi(D('M-100,-20 Q-90,-110 0,-124 Q90,-110 100,-20 L100,-150 L-100,-150Z'), L.toc.mau, { y: [-140, -20] }); c.restore(); }
  if (D_) D_[1](L.doi.mau); if (L.cai) khoi(D('M-104,-96 q-34,-26 -30,8 q6,20 30,-4 q-8,34 14,30 q16,-12 -10,-34Z'), L.cai, { y: [-120, -50], day: .4 });
  if (q.tren_dau) q.tren_dau(); c.restore();
  for (const b of [-1, 1]) if (!sau(b)) ve1(b);
  c.restore(); return ra;
}
// Dáng mẫu nguyên bản. Mỗi kênh nên tự đổi màu, tóc, áo để có mặt riêng.
const MAU_NGUOI = {
  ty: { da: '#f7c9a0', toc: { kieu: 'ngan', mau: '#33251f' }, ao: { kieu: 'thun', mau: '#ff8a3c' }, quan: { kieu: 'dui', mau: '#2f6fb0' }, giay: '#f4f1ea', hat: 1 },
  man: { nu: 1, da: '#fbd3b2', toc: { kieu: 'bob', mau: '#3a211c' }, cai: '#8b4fc0', ao: { kieu: 'so_mi', mau: '#f3bf2f', ngan: 1 }, quan: { kieu: 'vay', mau: '#4f7f6a' }, khuyen: '#ffc83d', giay: '#fff1df', hat: 2 },
  ba: { nu: 1, da: '#f0bd94', toc: { kieu: 'bui', mau: '#d9d6da' }, may: '#a7a2a8', doi: { kieu: 'khan', mau: '#6a2f45' }, ao: { kieu: 'ba_ba', mau: '#3f7f74' }, quan: { kieu: 'ong_rong', mau: '#2c2a3a' }, hat: 3 },
  bac: { da: '#eab98e', toc: { kieu: 'bac', mau: '#c9ccd4' }, may: '#aeb2bd', ria: '#d4d7de', kinh: '#b98a3a', doi: { kieu: 'mu_noi', mau: '#7a3f36' }, ao: { kieu: 'ba_ba', mau: '#2f5b86' }, quan: { kieu: 'dai', mau: '#4a4038' }, hat: 4 },
  bao: { da: '#e9b184', toc: { kieu: 'hoi', mau: '#2a2024' }, kinh: '#2f3950', ao: { kieu: 'ba_lo', mau: '#4fb4c9' }, quan: { kieu: 'dui', mau: '#e2574c', hoa: '#fff3d6' }, hat: 5 },
};
