// Người que: đầu tròn trắng, áo hoodie, quần đen, giày trắng. Gốc toạ độ ở mặt đất giữa hai chân, cao ~400, quay mặt sang phải.
const S = Math.sin, K = Math.cos;
// mỗi dáng: t (giây) -> hip, lean, tay gần n, tay xa f, chân gần a, chân xa b, đầu {x,y,r}
const DANG = {
  dung: t => ({ n: [-42, -150], f: [40, -150] }),
  di: t => { const p = t * 5.6, s = S(p), c = K(p); return { hip: [0, -166 - 4 * Math.abs(c)], lean: .06, a: [48 * s, -Math.max(0, c) * 22], b: [-48 * s, -Math.max(0, -c) * 22], n: [-10 - 46 * s, -158 - 8 * Math.abs(s)], f: [10 + 46 * s, -158 - 8 * Math.abs(s)] }; },
  chay: t => { const p = t * 10, s = S(p), c = K(p); return { hip: [0, -158 - 12 * Math.abs(c)], lean: .3, a: [82 * s, -8 - Math.max(0, c) * 62], b: [-82 * s, -8 - Math.max(0, -c) * 62], n: [52 - 66 * s, -210 - 22 * -s], f: [52 + 66 * s, -210 - 22 * s] }; },
  ngoi: t => ({ hip: [0, -98], a: [74, 0], b: [58, 0], n: [52, -112], f: [66, -112] }),
  ngoi_ban: t => ({ hip: [0, -98], lean: .16, a: [66, 0], b: [40, 0], n: [104, -176 + 4 * S(t * 19)], f: [122, -178 + 4 * S(t * 23 + 1)], h: { r: .1, y: 4 } }),
  met_ban: t => ({ hip: [0, -98], lean: .5, a: [66, 0], b: [40, 0], n: [112, -168], f: [128, -168], h: { r: .55, x: 14, y: 26 } }),
  ngoi_nga: t => ({ hip: [0, -92], lean: -.28, a: [104, 0], b: [88, 0], n: [-78, -292], f: [2, -300], h: { r: -.12 }, en: -1 }),
  chong_gay: t => ({ hip: [-12, -156], lean: .42, a: [-22, 0], b: [16, 0], n: [92, -150 + S(t * 9) * 1.2], f: [94, -156 + S(t * 9) * 1.2], h: { r: .2, x: 6, y: 10 }, gay: 1 }),
  nghi: t => ({ lean: .03, n: [30, -272 + 2 * S(t * 3)], f: [-2, -205], h: { r: .1 } }),
  chi: t => ({ lean: .05, n: [-42, -178], f: [132, -272 + 3 * S(t * 4)], tro: 1, a: [-24, 0], b: [26, 0] }),
  gio_tay: t => { const j = Math.abs(S(t * 6)) * 12; return { hip: [0, -168 - j * .5], n: [-86, -372 - j], f: [86, -372 - j], ef: -1, en: 1, a: [-24, 0], b: [24, 0], h: { r: -.05 } }; },
  khoanh_tay: t => ({ n: [30, -222], f: [-26, -214] }),
  om_dau: t => ({ lean: .1, n: [-34 + S(t * 14), -336], f: [66 + S(t * 14), -332], en: -1, ef: 1, h: { r: .12, y: 6 } }),
  buon: t => ({ lean: .16, n: [-12, -146], f: [44, -144], h: { r: .3, x: 6, y: 12 } }),
  ngoi_dat: t => ({ hip: [-18, -20], lean: .24, a: [72, 0], b: [58, 0], n: [58, -88], f: [66, -84], h: { r: .3, x: 4, y: 10 } }),
  day: t => { const p = t * 3; return { hip: [-30, -142], lean: .62, a: [-108 + 10 * S(p), 0], b: [2 + 10 * S(p), 0], n: [122, -226], f: [128, -248], h: { r: -.1 } }; },
  mang: t => { const p = t * 5, s = S(p), c = K(p); return { hip: [0, -160], lean: -.08, a: [34 * s, -Math.max(0, c) * 18], b: [-34 * s, -Math.max(0, -c) * 18], n: [58, -196], f: [82, -196] }; },
  dua: t => ({ lean: .06, n: [112, -226 + 3 * S(t * 3)], f: [44, -156], a: [-20, 0], b: [24, 0] }),
  bat_tay: t => ({ lean: .05, n: [104, -208 + 8 * S(t * 9)], f: [42, -152], a: [-26, 0], b: [26, 0] }),
  chong_nanh: t => ({ n: [-38, -178], f: [38, -178], en: 1, ef: -1, a: [-26, 0], b: [26, 0] }),
  vo_tay: t => { const k = 12 * Math.abs(S(t * 11)); return { n: [50 - k, -242], f: [58 + k, -246] }; },
  keo: t => ({ hip: [-30, -138], lean: -.36, a: [32, 0], b: [58, 0], n: [92, -196], f: [102, -204], h: { r: .1 } }),
  xem_dt: t => ({ lean: .1, n: [64, -214], f: [58, -196], h: { r: .3, x: 4, y: 8 } }),
  doc: t => ({ lean: .06, n: [58, -206], f: [92, -210], h: { r: .22, y: 5 } }),
  leo: t => { const s = S(t * 4); return { hip: [0, -170], lean: .1, a: [28, -46 - 16 * s], b: [14, -18 + 16 * s], n: [70, -340 + 18 * s], f: [78, -318 - 18 * s], h: { r: -.2 } }; },
  quy: t => ({ hip: [-6, -92], lean: .22, a: [-86, -6], b: [58, 0], n: [26, -70], f: [62, -112], h: { r: .3, y: 10 } }),
  om: t => ({ lean: .12, n: [72, -236], f: [66, -214], h: { r: .12 } }),
  thien: t => ({ hip: [0, -30 - 3 * S(t * 1.6)], cheo: 1, n: [-74, -62], f: [74, -62], en: 1, ef: -1 }),
  nhay: t => { const j = Math.abs(S(t * 5)) * 60; return { hip: [0, -172 - j], a: [-34, -j - 8], b: [34, -j - 14], n: [-88, -376 - j], f: [88, -376 - j], en: -1, ef: 1 }; },
  vay: t => ({ n: [-44, -150], f: [82 + 16 * S(t * 9), -352], ef: 1, a: [-18, 0], b: [18, 0] }),
  tam_biet: t => ({ n: [-44, -150], f: [82 + 16 * S(t * 9), -352] }),
  bo_vai: t => ({ n: [-44, -150], f: [104, -262] }),
  nam: t => ({ nam: 1, n: [-30, -150], f: [40, -150] }),
};
function mat(p, kieu, r, fx, t, seed) {           // khuôn mặt
  const L = fx - 17, R = fx + 17, y = -4, blink = ((t + seed * 3.1) % 3.7) < .11;
  const eye = (h = 10, dy = 0) => { if (blink) { p.line([[L - 6, y + 2], [L + 6, y + 2]], 4); p.line([[R - 6, y + 2], [R + 6, y + 2]], 4); } else { p.oval(L, y + dy, 5.4, h, INK, 0); p.oval(R, y + dy, 5.4, h, INK, 0); } };
  const nham = up => { for (const x of [L, R]) { p.c.beginPath(); up ? p.c.arc(x, y + 5, 9, Math.PI * 1.12, -Math.PI * .12) : p.c.arc(x, y - 4, 9, .12 * Math.PI, .88 * Math.PI); p.sty(null, 4.5); } };
  const brow = (a, b) => { p.line([[L - 11, y - 19 + a], [L + 9, y - 19 + b]], 4.5); p.line([[R - 9, y - 19 + b], [R + 11, y - 19 + a]], 4.5); };
  const mieng = (w, d, yy = 23) => { p.c.beginPath(); p.c.moveTo(fx - w, yy); p.c.quadraticCurveTo(fx, yy + d, fx + w, yy); p.sty(null, 4.5); };
  const ha = (w, h, yy = 20, f = '#7c1f26') => { p.path(`M${fx - w} ${yy}Q${fx} ${yy - 3} ${fx + w} ${yy}Q${fx + w * .8} ${yy + h} ${fx} ${yy + h}Q${fx - w * .8} ${yy + h} ${fx - w} ${yy}Z`, f, 4); };
  switch (kieu) {
    case 'vui': eye(); brow(-1, -5); mieng(15, 14); break;
    case 'cuoi': nham(true); ha(16, 18); break;
    case 'buon': eye(9, 3); brow(4, -7); mieng(12, -12, 29); break;
    case 'khoc': eye(9, 3); brow(4, -8); mieng(12, -13, 30); for (const x of [L, R]) { const k = (t * 1.1 + (x > fx ? .5 : 0)) % 1; p.oval(x - 2, y + 14 + k * 26, 4, 6.5, '#7fd0f5', 2.5); } break;
    case 'gian': eye(8, 2); brow(-7, 6); mieng(12, -9, 27); break;
    case 'lo': eye(10); brow(3, -6); p.path(`M${fx - 14} 25q5 -7 9.5 0t9.5 0t9 0`, null, 4); break;
    case 'soc': p.oval(L, y, 8.5, 11, '#fff', 3.5); p.oval(R, y, 8.5, 11, '#fff', 3.5); p.circ(L, y, 3.4, INK, 0); p.circ(R, y, 3.4, INK, 0); brow(-5, -9); p.oval(fx, 27, 7, 10, '#5d1a20', 4); break;
    case 'met': nham(false); brow(4, -3); mieng(9, -5, 27); p.path(`M${L - 9} 12q9 6 18 0M${R - 9} 12q9 6 18 0`, null, 2.5, '#8d93a0'); break;
    case 'nham': nham(false); brow(0, -3); mieng(12, 9); break;
    case 'quyet': eye(9, 1); brow(-6, 5); mieng(11, 4, 25); break;
    case 'mia': eye(8, 1); brow(-5, 1); p.path(`M${fx - 11} 26q14 3 24 -8`, null, 4.5); break;
    case 'nghi': eye(9, -2); brow(-6, 1); p.line([[fx - 5, 26], [fx + 11, 24]], 4.5); break;
    case 'noi': eye(); brow(-1, -4); ha(11, 5 + 9 * Math.abs(S(t * 11 + seed)), 20); break;
    default: eye(); brow(0, -2); mieng(10, 3, 25);
  }
}
function toc(p, k, r, fx, c) {                    // tóc / mũ, vẽ trên đầu bán kính r
  const T = c || '#17181f';
  switch (k) {
    case 'ngan': p.path(`M${-r - 1} -4C${-r - 6} ${-r * .9} ${-r * .4} ${-r - 20} 2 ${-r - 12}L-2 ${-r - 22}L16 ${-r - 11}L24 ${-r - 18}L30 ${-r - 3}C${r + 4} ${-r * .8} ${r + 4} -22 ${r - 1} -14L${r - 14} -30L${r - 26} -24L6 -34L-12 -22L-26 -32L-36 -12Z`, T); break;
    case 'gia': p.path(`M${-r + 2} -20C${-r - 16} -16 ${-r - 14} 8 ${-r - 4} 14C${-r + 6} 6 ${-r + 8} -8 ${-r + 12} -26Z`, '#a9adb5', 4); p.path(`M${r - 6} -24C${r + 12} -20 ${r + 12} 0 ${r + 1} 6C${r - 4} -2 ${r - 6} -12 ${r - 14} -28Z`, '#a9adb5', 4); p.path(`M${fx - 14} -36q14 -5 28 0M${fx - 10} -29q10 -3 21 0`, null, 2.5, '#9298a3'); break;
    case 'ba_gia': p.circ(-14, -r - 14, 21, '#b9bdc6'); p.c.beginPath(); p.c.arc(0, 0, r + 2, Math.PI * .97, Math.PI * 1.84); p.c.quadraticCurveTo(fx - 8, -r * .98, -r + 7, 2); p.c.closePath(); p.sty('#b9bdc6'); break;
    case 'bui': p.circ(-16, -r - 15, 22, T); p.c.beginPath(); p.c.arc(0, 0, r + 2, Math.PI * .93, Math.PI * 1.84); p.c.quadraticCurveTo(fx - 8, -r * .98, -r + 8, 8); p.c.closePath(); p.sty(T); break;
    case 'duoi_ngua': p.path(`M${-r + 8} -26C${-r - 40} -34 ${-r - 44} 20 ${-r - 22} 44C${-r - 24} 16 ${-r - 10} 6 ${-r + 6} 2Z`, T); p.c.beginPath(); p.c.arc(0, 0, r + 2, Math.PI * .97, Math.PI * 1.84); p.c.quadraticCurveTo(fx - 8, -r * .98, -r + 7, 2); p.c.closePath(); p.sty(T); break;
    case 'dai': p.c.beginPath(); p.c.arc(0, 0, r + 2, Math.PI * .72, Math.PI * 1.86); p.c.quadraticCurveTo(fx - 8, -r * .96, -r * .62, 0); p.c.quadraticCurveTo(-r * .5, r * .9, -r * .5, r + 24); p.c.quadraticCurveTo(-r - 14, r + 22, -r * .75, r * .72); p.c.closePath(); p.sty(T); break;
    case 'xoan': for (const [x, y, q] of [[-44, -12, 17], [-42, -36, 19], [-22, -54, 20], [4, -60, 20], [28, -50, 19], [44, -30, 15]]) p.circ(x, y, q, T); p.c.beginPath(); p.c.arc(0, -6, r - 3, Math.PI * 1.02, Math.PI * 1.9); p.c.quadraticCurveTo(0, -30, -r + 6, -8); p.sty(T, 0); break;
    case 'mu': p.path(`M${-r - 2} -14C${-r} ${-r - 26} ${r - 6} ${-r - 26} ${r - 1} -20Z`, c || '#c43a3a'); p.path(`M${r * .35} -24C${r} -34 ${r + 34} -22 ${r + 36} -12C${r + 10} -14 ${r - 10} -14 ${r * .35} -12Z`, dark(c || '#c43a3a', .2)); break;
    case 'len': p.path(`M${-r - 1} -14C${-r} ${-r - 30} ${r} ${-r - 30} ${r + 1} -14Z`, c || '#c99a2e'); p.box(-r - 5, -26, r * 2 + 10, 17, 8, dark(c || '#c99a2e', .18)); p.circ(0, -r - 22, 11, c || '#c99a2e'); break;
    case 'tot_nghiep': p.poly([[-r - 12, -r + 4], [2, -r - 22], [r + 18, -r + 4], [2, -r + 26]], '#20232d'); p.line([[2, -r + 2], [r + 4, -r + 8], [r + 4, -r + 40]], 4, '#e9b93a'); break;
    case 'troc': break;
    default: p.path(`M-6 ${-r - 1}q-10 -14 -22 -14M6 ${-r - 1}q2 -16 18 -20`, null, 5);
  }
}
function nguoi(p, o, t) {
  const c = p.c, seed = o.seed || 0, D = (DANG[o.dang] || DANG.dung)(t + seed * .7, o), br = S(t * 2.1 + seed) * 1.6;
  const hip = D.hip || [0, -174], lean = D.lean || 0, A = [...(D.a || [-15, 0])], B = [...(D.b || [17, 0])], H = D.h || {};
  const ao = o.ao || '#1f6cd8', quan = o.quan || '#191b22', r = 52, da = o.toc === 'gia' || o.toc === 'ba_gia' ? '#dcdcdc' : '#f7f7f5';
  const kieu = o.trang_phuc || 'hoodie';
  const up = (x, y) => [hip[0] + x * K(lean) - y * S(lean), hip[1] + x * S(lean) + y * K(lean)];  // trục thân
  const Sn = up(-21, -96 - br), Sf = up(20, -95 - br), neck = up(0, -108 - br);
  const n = [...(o.tay_n || D.n || [-44, -150])], f = [...(o.tay_f || D.f || [42, -150])];
  c.save();
  if (D.nam) { c.translate(-190, -34); c.rotate(-Math.PI / 2); c.translate(0, 200); c.translate(0, 0); }
  const chan = (h, g, dir, xa) => { const k = ik(h, g, 88, 86, dir), q = xa ? dark(quan, .3) : quan; c.globalAlpha *= .34; p.line([h, k, g], 27, '#8b9ab5'); c.globalAlpha /= .34; p.line([h, k, g], 23); p.line([h, k, g], 14, q); giay(g, Math.atan2(g[1] - k[1], g[0] - k[0])); };
  const giay = (g, a) => p.at(g[0], g[1], 1, clamp((a - Math.PI / 2) * .5, -.6, .6), () => { p.path('M-15 -13C-17 0 -17 4 -15 6L38 6C42 -2 34 -10 20 -13L8 -20L-13 -20Z', '#f4f4f2', 4.5); p.line([[-15, 1], [38, 1]], 3, '#9aa2b0'); p.path('M10 -16l7 6M4 -15l7 7', null, 3, '#4a5160'); });
  const tay = (s, h, dir, xa, dh) => {
    const e = ik(s, h, 63, 62, dir), q = kieu === 'vest' ? dark(ao, xa ? .3 : 0) : xa ? dark(ao, .28) : ao;
    p.line([s, e, h], 28); p.line([s, e, h], 18.5, q);
    const a = Math.atan2(h[1] - e[1], h[0] - e[0]), w = [h[0] - K(a) * 6, h[1] - S(a) * 6];
    if (dh && !DIM) p.line([[w[0] + S(a) * 9, w[1] - K(a) * 9], [w[0] - S(a) * 9, w[1] + K(a) * 9]], 9, '#c5202e');
    const m = [h[0] + K(a) * 9, h[1] + S(a) * 9];
    if (D.tro && xa) { p.line([m, [m[0] + K(a) * 25, m[1] + S(a) * 25]], 13); p.line([m, [m[0] + K(a) * 25, m[1] + S(a) * 25]], 6, '#fff'); }
    p.circ(m[0], m[1], 13, da, 4.5); return m;
  };
  if (!D.nam && !o.lo_lung) p.shadow(hip[0] * .4 + 4, 4, 92, 14, .42);
  // tay xa, chân
  const kx = D.kb === undefined ? -1 : D.kb, kn = D.ka === undefined ? -1 : D.ka;
  const mf = tay(Sf, f, D.ef || 1, true, false);
  if (D.cheo) { for (const q of [1, -1]) { const L = [[hip[0] + q * 10, hip[1] + 6], [q * 98, -20], [-q * 26, -12]]; p.line(L, 31, '#4a5468'); p.line(L, 27); p.line(L, 18, q > 0 ? '#222836' : '#2b3242'); } for (const q of [1, -1]) p.oval(q * 40, -8, 21, 11, '#f4f4f2', 4.5); }
  else if (kieu !== 'vay') { chan(up(8, 0), B, kx, true); chan(up(-7, 0), A, kn, false); }
  else { chan(up(8, 0), B, kx, true); chan(up(-7, 0), A, kn, false); p.poly([up(-26, -26), up(26, -26), [B[0] * .5 + hip[0] * .5 + 50, hip[1] * .42], [A[0] * .5 + hip[0] * .5 - 50, hip[1] * .42]], quan); }
  // thân áo
  p.at(hip[0], hip[1], 1, lean, () => {
    const th = -104 - br, body = `M-30 8C-37 -30 -35 -74 -29 ${th + 8}C-24 ${th - 6} 24 ${th - 6} 29 ${th + 8}C35 -74 37 -30 32 8C14 15 -14 15 -30 8Z`;
    p.path(body, ao); p.clip(body, () => { c.fillStyle = 'rgba(4,8,20,.24)'; c.beginPath(); c.ellipse(-34, -40, 30, 90, 0, 0, TAU); c.fill(); c.fillStyle = 'rgba(255,255,255,.09)'; c.beginPath(); c.ellipse(30, -70, 16, 60, 0, 0, TAU); c.fill(); });
    if (kieu === 'hoodie') { p.path('M-19 -8L-13 -32L17 -32L23 -8Z', null, 3.5, dark(ao, .5)); p.path(`M-7 ${th + 16}q-2 16 -1 27M9 ${th + 16}q3 15 1 24`, null, 3.5, '#e6ecf5'); p.path(`M-35 ${th + 12}C-34 ${th - 14} 34 ${th - 14} 35 ${th + 11}C20 ${th + 26} -18 ${th + 26} -35 ${th + 12}Z`, dark(ao, .16)); }
    else if (kieu === 'vest') { p.poly([[-9, th + 2], [13, th + 2], [3, -46]], '#f1f1ee', 3.5); p.poly([[-1, th + 6], [6, th + 6], [8, -58], [3, -50], [-2, -58]], o.ca_vat || '#b3262f', 3); p.line([[3, -46], [3, 8]], 3.5); }
    else if (kieu === 'tap_de') { p.path('M-22 -64L24 -64L30 10L-28 10Z', '#2f6b45', 4); p.path(`M-20 -64L-14 ${th + 4}M22 -64L16 ${th + 4}`, null, 5, '#2f6b45'); }
    else p.path(`M-11 ${th + 3}Q2 ${th + 16} 15 ${th + 3}`, null, 4, dark(ao, .5));
  });
  // đầu
  const hr = (H.r || 0) + lean * .35 + S(t * 1.3 + seed * 2) * .018, hx = neck[0] + S(lean) * 34 + (H.x || 0), hy = neck[1] - 44 + (H.y || 0);
  const fx = o.nhin === 0 ? 0 : (o.nhin === undefined ? 13 : o.nhin * 15);
  p.line([neck, [hx, hy + 20]], 17); p.line([neck, [hx, hy + 20]], 8, da);
  p.at(hx, hy, o.dau || 1, hr, () => {
    p.circ(0, 0, r, da, 5.5);
    const P2 = new Path2D(); P2.arc(0, 0, r - 2, 0, TAU);
    p.clip(P2, () => { c.fillStyle = 'rgba(60,72,98,.2)'; c.beginPath(); c.arc(0, 0, r + 6, 0, TAU); c.arc(13, -9, r + 1, 0, TAU, true); c.fill(); });
    toc(p, o.toc, r, fx, o.mau_toc); mat(p, o.mat, r, fx, t, seed);
    if (o.kinh) { p.circ(fx - 17, -3, 14, null, 3.5); p.circ(fx + 17, -3, 14, null, 3.5); p.line([[fx - 3, -4], [fx + 3, -4]], 3.5); }
    if (o.mo_hoi) for (let i = 0; i < 3; i++) { const k = (t * 1.4 + i / 3) % 1; c.globalAlpha *= 1 - k; p.oval(-34 - i * 9 - k * 18, -44 + i * 13 - k * 14, 5, 8, '#8fd8f7', 2.5, null, -.8); c.globalAlpha /= (1 - k) || 1; }
  });
  // đồ cầm tay + tay gần
  const cam = o.cam && DO_VAT[o.cam], cs = o.cam_h || (cam && cam.tay) || 60;
  if (cam && (o.dang === 'mang' || o.dang === 'doc' || o.dang === 'om')) p.at((n[0] + f[0]) / 2 + 12, Math.max(n[1], f[1]) + 6, cs / cam.h, 0, () => cam.ve(p, o, t));
  const mn = tay(Sn, n, D.en || 1, false, true);
  if (D.gay) { p.line([[mn[0], mn[1] - 4], [mn[0] + 10, 2]], 13); p.line([[mn[0], mn[1] - 4], [mn[0] + 10, 2]], 6, '#8a5a34'); p.c.beginPath(); p.c.arc(mn[0] - 11, mn[1] - 4, 12, Math.PI, 0); p.sty(null, 13); p.c.beginPath(); p.c.arc(mn[0] - 11, mn[1] - 4, 12, Math.PI, 0); p.sty(null, 6, '#8a5a34'); p.circ(mn[0], mn[1] + 4, 12, da, 4.5); }
  if (cam && !(o.dang === 'mang' || o.dang === 'doc' || o.dang === 'om')) { const m = o.cam_tay === 'f' ? mf : mn; p.at(m[0] + 4, m[1] + (cam.giua ? cs / 2 : 8), cs / cam.h, 0, () => cam.ve(p, o, t)); }
  c.restore();
}
