// Vẽ nhân vật người que 2D (đầu tròn, thân hạt đậu, tay chân que, viền đậm) bằng canvas.
// Toạ độ: gốc ở giữa hai bàn chân, y hướng XUỐNG (đầu ở y âm). 100 đơn vị = 1 mét trong cảnh.
'use strict';
const INK = '#160c13', CW = 190, CH = 262, CX = 95, CY = 250; // khung vẽ và gốc toạ độ
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const easeIO = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2, easeO = k => 1 - Math.pow(1 - k, 3);
const back = k => { const c = 1.9; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
function shade(h, k) { let s = h.replace('#', ''); if (s.length === 3) s = [...s].map(c => c + c).join(''); const n = parseInt(s, 16), f = v => Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k); return `rgb(${f(n >> 16 & 255)},${f(n >> 8 & 255)},${f(n & 255)})`; }

// ---------- DÀN DIỄN VIÊN CÓ SẴN (đổi màu/tóc/đồ trong "cast" của storyboard) ----------
const CAST = {
  chang_trai: { hair: 'side', hairC: '#5b3a24', outfit: 'hoodie', shirt: '#2f8fd8', body: 'slim' },
  co_gai: { hair: 'long', hairC: '#3a1d1a', outfit: 'collar', shirt: '#f0719a', body: 'slim', blush: 1 },
  anh_van_phong: { hair: 'spiky', hairC: '#22202b', outfit: 'suit', shirt: '#3d4a78', tie: '#e8483a', body: 'slim' },
  chi_chuyen_gia: { hair: 'bun', hairC: '#6a2f86', outfit: 'suit', shirt: '#17877c', tie: '#f6d25a', glasses: 'round', body: 'slim', blush: 1 },
  ong_chu: { hair: 'comb', hairC: '#8c8c96', outfit: 'suit', shirt: '#3b3550', tie: '#f2b632', face_hair: 'mustache', body: 'pear' },
  ba_lao: { hair: 'bun', hairC: '#d9d9df', outfit: 'floral', shirt: '#9d6fc9', glasses: 'round', body: 'bean', blush: 1, cane: 1 },
  ong_lao: { hair: 'sidebald', hairC: '#dcdce2', outfit: 'vest', shirt: '#8b6b45', face_hair: 'beard', body: 'bean' },
  be_trai: { hair: 'tuft', hairC: '#4a2a18', outfit: 'stripes', shirt: '#f28a2e', body: 'slim', kid: 1, blush: 1 },
  be_gai: { hair: 'pigtail', hairC: '#7a3b1e', outfit: 'dress', shirt: '#f45c7c', body: 'slim', kid: 1, blush: 1 },
  cong_nhan: { hair: 'none', hat: 'hardhat', hatC: '#f7c325', outfit: 'hivis', shirt: '#f0772b', face_hair: 'stubble', body: 'bean' },
  bac_si: { hair: 'side', hairC: '#2b2b33', outfit: 'coat', shirt: '#62b5d9', glasses: 'square', body: 'slim' },
  khoa_hoc: { hair: 'wild', hairC: '#e6e3dc', outfit: 'coat', shirt: '#7bc47f', glasses: 'round', face_hair: 'mustache', body: 'slim' },
  canh_sat: { hair: 'none', hat: 'police', hatC: '#2d6a4a', outfit: 'uniform', shirt: '#3f8a5f', body: 'bean' },
  dau_bep: { hair: 'none', hat: 'chef', hatC: '#ffffff', outfit: 'apron', shirt: '#e9e4da', body: 'pear', face_hair: 'mustache' },
  ban_hang: { hair: 'pony', hairC: '#b5532a', outfit: 'apron', shirt: '#31a05f', body: 'slim', blush: 1 },
  nong_dan: { hair: 'none', hat: 'nonla', hatC: '#e6cf94', outfit: 'collar', shirt: '#7a5a3a', body: 'slim', face_hair: 'stubble' },
  hoc_sinh: { hair: 'bob', hairC: '#1f1a24', outfit: 'collar', shirt: '#f7f7f7', scarf: '#e2342d', body: 'slim', kid: 1, blush: 1 },
  vua: { hair: 'long2', hairC: '#6b4a2b', hat: 'crown', hatC: '#f6c93a', outfit: 'robe', shirt: '#a3283b', body: 'pear', face_hair: 'beard' },
  nguoi_co: { hair: 'wild', hairC: '#3b2417', outfit: 'fur', shirt: '#a9713c', body: 'bean', face_hair: 'beard' },
  linh: { hair: 'none', hat: 'helmet', hatC: '#5d6b3c', outfit: 'uniform', shirt: '#6f7d49', body: 'slim' },
  trom: { hair: 'none', hat: 'beanie', hatC: '#2b2b33', outfit: 'stripes', shirt: '#30303a', mask: 1, body: 'slim' },
  robot: { hair: 'none', hat: 'antenna', hatC: '#e8483a', outfit: 'robot', shirt: '#8fa3b5', skin: '#cfd9e2', body: 'bean' },
};
const CROWD = ['chang_trai', 'co_gai', 'anh_van_phong', 'ba_lao', 'ban_hang', 'ong_lao', 'be_trai', 'be_gai', 'chi_chuyen_gia'];
const CROWD_C = ['#e85d4a', '#f2b632', '#3aa76d', '#3b82d6', '#8f5fd0', '#ef7fa8', '#2bb3b0', '#d98a3d'];

// [tayTráiX, tayTráiY, tayPhảiX, tayPhảiY, gậpTrái, gậpPhải] theo hướng nhìn của khán giả
const POSES = {
  idle: [-33, -84, 33, -84], open: [-46, -104, 46, -104], shrug: [-44, -124, 44, -124, -1, -1], belly: [-9, -98, 9, -98], hips: [-17, -86, 17, -86],
  point_r: [-32, -84, 60, -130, 1, .35], point_l: [-60, -130, 32, -84, .35, 1], point_up: [-32, -84, 44, -182], point_down: [-32, -84, 46, -78], wave: [-32, -84, 50, -176],
  thumb: [-32, -84, 45, -138], cheer: [-48, -186, 48, -186], hold: [-32, -84, 36, -108], hold2: [-20, -106, 20, -106], carry: [-24, -112, 24, -112],
  head: [-34, -168, 34, -168], scratch: [-32, -84, 31, -192], think: [-12, -100, 9, -134], phone: [-32, -84, 33, -158], cross: [10, -108, -10, -108], stop: [-32, -84, 50, -138],
  push: [-30, -84, 46, -112], back: [-13, -88, 13, -88], type: [-15, -92, 15, -92], salute: [-32, -84, 29, -186], pray: [-3, -120, 3, -120], drop: [-26, -72, 26, -72], reach: [-30, -90, 56, -158, 1, .4],
  run: [-30, -112, 30, -96], give: [-32, -84, 56, -112, 1, .5], clap: [-5, -118, 5, -118], tie: [-32, -84, 5, -122],
};
const FACES = ['neutral', 'calm', 'smile', 'happy', 'laugh', 'worried', 'shock', 'angry', 'sad', 'cry', 'smug', 'think', 'sleepy', 'dizzy', 'money', 'love', 'suspicious', 'proud', 'pain', 'dead'];
const HOLDS = ['suitcase', 'bag', 'phone', 'stopwatch', 'cup', 'book', 'money', 'paper', 'clipboard', 'magnifier', 'laptop', 'basket', 'umbrella', 'sword', 'wrench', 'mic', 'bill', 'card', 'pen', 'remote', 'bottle'];

function ln(c, pts, w, col = INK) { c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.stroke(); }
function el(c, x, y, rx, ry, fill, w = 0, st = INK, rot = 0) { c.beginPath(); c.ellipse(x, y, rx, ry, rot, 0, 7); if (fill) { c.fillStyle = fill; c.fill(); } if (w) { c.lineWidth = w; c.strokeStyle = st; c.stroke(); } }
function rr(c, x, y, w, h, r, fill, sw = 0, st = INK) { c.beginPath(); c.roundRect(x, y, w, h, r); if (fill) { c.fillStyle = fill; c.fill(); } if (sw) { c.lineWidth = sw; c.strokeStyle = st; c.stroke(); } }
function pth(c, d, fill, w = 0, st = INK) { const p = new Path2D(d); if (fill) { c.fillStyle = fill; c.fill(p); } if (w) { c.lineWidth = w; c.strokeStyle = st; c.lineJoin = c.lineCap = 'round'; c.stroke(p); } return p; }

function bodyPath(b) {
  const w = { slim: 20.5, bean: 26, pear: 37 }[b] || 21, s = { slim: 11, bean: 13, pear: 15 }[b] || 11;
  return { w, s, d: `M ${-s} -142 C ${-s - 4} -136 ${-w} -122 ${-w} -100 C ${-w} -80 ${-w * .62} -69 0 -69 C ${w * .62} -69 ${w} -80 ${w} -100 C ${w} -122 ${s + 4} -136 ${s} -142 Z` };
}
function drawBody(c, o) {
  const B = bodyPath(o.body), p = new Path2D(B.d), S = o.shirt, w = B.w; c.save(); c.clip(p);
  let g = c.createLinearGradient(0, -142, 0, -68); g.addColorStop(0, shade(S, .16)); g.addColorStop(.55, S); g.addColorStop(1, shade(S, -.42)); c.fillStyle = g; c.fillRect(-50, -150, 100, 90);
  const T = o.outfit, line = (x1, y1, x2, y2, k = 1.6, col = INK) => ln(c, [[x1, y1], [x2, y2]], k, col);
  if (T === 'stripes') for (let y = -134; y < -68; y += 13) { c.fillStyle = 'rgba(255,255,255,.82)'; c.fillRect(-50, y, 100, 5.5); }
  if (T === 'hoodie') { pth(c, 'M -12 -142 Q 0 -122 12 -142', shade(S, -.3), 2); line(-4, -130, -5, -116, 1.8, '#fff'); line(4, -130, 5, -116, 1.8, '#fff'); pth(c, 'M -11 -96 L 11 -96 L 14 -80 L -14 -80 Z', shade(S, -.14), 1.6); }
  if (T === 'collar') { pth(c, 'M -11 -142 L 0 -130 L 11 -142 L 14 -134 L 5 -124 L 0 -130 L -5 -124 L -14 -134 Z', '#fff', 1.4); line(0, -128, 0, -69, 1.4); for (const y of [-116, -102, -88]) el(c, 3, y, 1.4, 1.4, INK); }
  if (T === 'suit') { pth(c, 'M -9 -142 L 0 -112 L 9 -142 Z', '#fbfaf7', 1.5); pth(c, 'M -2.6 -137 L 2.6 -137 L 4 -119 L 0 -113 L -4 -119 Z', o.tie || '#e8483a', 1.1); line(-10, -141, 0, -110, 2.2, shade(S, -.5)); line(10, -141, 0, -110, 2.2, shade(S, -.5)); line(0, -110, 0, -69, 1.6); for (const y of [-100, -88]) el(c, 4, y, 1.7, 1.7, '#f6d98a'); line(-w * .72, -112, -w * .35, -112, 1.6); }
  if (T === 'coat') { c.fillStyle = '#fbfbfb'; g = c.createLinearGradient(0, -142, 0, -68); g.addColorStop(0, '#fff'); g.addColorStop(1, '#b9c1cc'); c.fillStyle = g; c.fillRect(-50, -150, 100, 90); pth(c, 'M -9 -143 L 0 -106 L 9 -143 Z', S, 1.5); line(0, -106, 0, -69, 1.7); rr(c, 5, -96, 11, 11, 1.5, '#fff', 1.4); line(9, -100, 9, -92, 2, '#e8483a'); }
  if (T === 'vest') { pth(c, 'M -9 -143 L 0 -112 L 9 -143 Z', '#f4efe2', 1.5); line(0, -112, 0, -69, 1.6); for (const y of [-102, -92, -82]) el(c, 3.5, y, 1.5, 1.5, '#f6d98a'); }
  if (T === 'hivis') { c.fillStyle = '#e7ef5a'; for (const y of [-116, -96]) c.fillRect(-50, y, 100, 8); c.fillStyle = '#fdfdf5'; for (const y of [-113.6, -93.6]) c.fillRect(-50, y, 100, 3.2); line(0, -142, 0, -69, 2); c.fillStyle = '#27324d'; c.fillRect(-50, -77, 100, 20); }
  if (T === 'uniform') { line(0, -140, 0, -69, 1.5); pth(c, 'M 7 -120 l 4 0 l 1.5 4 l -3.5 4 l -3.5 -4 Z', '#f6c93a', 1); c.fillStyle = '#2a2128'; c.fillRect(-50, -83, 100, 6); rr(c, -4, -84, 8, 8, 1, '#f6c93a', 1.2); pth(c, 'M -10 -142 L 0 -131 L 10 -142', null, 2); }
  if (T === 'apron') { pth(c, 'M -9 -126 L 9 -126 L 15 -104 L 15 -60 L -15 -60 L -15 -104 Z', o.shirt === '#e9e4da' ? '#f7f7f5' : '#fff6df', 1.7); line(-9, -126, -11, -142, 1.7); line(9, -126, 11, -142, 1.7); rr(c, -8, -98, 16, 11, 2, null, 1.4); }
  if (T === 'floral') { for (const [x, y] of [[-10, -122], [8, -114], [-14, -100], [3, -98], [15, -92], [-5, -82], [11, -128]]) { for (let i = 0; i < 5; i++) el(c, x + 2.3 * Math.cos(i * 1.257), y + 2.3 * Math.sin(i * 1.257), 1.7, 1.7, '#fff4f7'); el(c, x, y, 1.3, 1.3, '#f6c93a'); } line(0, -140, 0, -69, 1.2); }
  if (T === 'dress') { for (let y = -128; y < -70; y += 13) for (let x = -20; x < 24; x += 12) el(c, x + (y % 2 ? 6 : 0), y, 1.9, 1.9, 'rgba(255,255,255,.85)'); }
  if (T === 'robe') { pth(c, 'M -8 -143 L 0 -69 L 8 -143 Z', '#fff3d6', 1.5); c.fillStyle = '#f9f6ee'; c.fillRect(-50, -142, 100, 11); for (let x = -18; x < 22; x += 9) el(c, x, -136, 1.4, 2.4, INK); c.fillStyle = '#f6c93a'; c.fillRect(-50, -94, 100, 6); }
  if (T === 'fur') { for (const [x, y] of [[-12, -112], [6, -122], [10, -98], [-4, -90], [-16, -88], [16, -84]]) el(c, x, y, 3.6, 2.4, shade(S, -.45)); pth(c, 'M -30 -150 L 26 -150 L -22 -106 Z', o.skin || '#f4efec', 1.8); }
  if (T === 'robot') { rr(c, -11, -122, 22, 17, 3, '#1d2b38', 1.6); for (const [x, k] of [[-5, '#5df08a'], [1, '#f6c93a'], [7, '#e8483a']]) el(c, x - 1, -113, 2.1, 2.1, k); line(-30, -94, 30, -94, 1.6); }
  if (o.scarf) { pth(c, 'M -12 -142 L 0 -128 L 12 -142 L 12 -136 L 3 -126 L 6 -112 L 0 -116 L -6 -112 L -3 -126 L -12 -136 Z', o.scarf, 1.4); }
  g = c.createLinearGradient(-w, 0, w, 0); g.addColorStop(0, 'rgba(255,255,255,.18)'); g.addColorStop(.25, 'rgba(255,255,255,0)'); g.addColorStop(.75, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,.2)'); c.fillStyle = g; c.fillRect(-50, -150, 100, 90);
  c.restore(); c.strokeStyle = INK; c.lineWidth = 4.2; c.lineJoin = 'round'; c.stroke(p);
}

const HX = 0, HY = -170, HR = 31;
function hairFill(c, col) { const g = c.createLinearGradient(0, HY - HR - 4, 0, HY + 4); g.addColorStop(0, shade(col, -.12)); g.addColorStop(.45, shade(col, .1)); g.addColorStop(1, shade(col, -.38)); return g; }
function hairBack(c, o) {
  const h = o.hair, f = hairFill(c, o.hairC || '#333');
  if (h === 'long') pth(c, `M -34 -176 C -38 -214 38 -214 34 -176 L 38 -128 Q 30 -122 20 -126 L -20 -126 Q -30 -122 -38 -128 Z`, f, 4);
  if (h === 'long2') pth(c, `M -34 -176 C -38 -214 38 -214 34 -176 L 35 -146 L 22 -138 L -22 -138 L -35 -146 Z`, f, 4);
  if (h === 'bob') pth(c, `M -35 -172 C -40 -216 40 -216 35 -172 L 36 -152 Q 28 -145 18 -150 L -18 -150 Q -28 -145 -36 -152 Z`, f, 4);
  if (h === 'pony') pth(c, `M 22 -186 C 44 -198 56 -178 47 -150 C 44 -146 40 -148 40 -154 C 40 -166 34 -172 25 -172 Z`, f, 3.6);
  if (h === 'pigtail') for (const s of [-1, 1]) { pth(c, `M ${s * 28} -180 C ${s * 50} -192 ${s * 54} -160 ${s * 42} -148 C ${s * 38} -158 ${s * 36} -166 ${s * 28} -170 Z`, f, 3.4); el(c, s * 31, -176, 3.4, 3.4, '#ffd34d', 1.8); }
  if (h === 'bun') { el(c, 0, -210, 13, 11.5, f, 3.6); pth(c, 'M -7 -212 Q 0 -219 7 -212', null, 1.6, shade(o.hairC, -.4)); }
  if (h === 'wild') { let d = ''; for (let i = 0; i <= 26; i++) { const a = Math.PI * (.93 + i / 26 * 1.14), r = i % 2 ? 46 : 33; d += `${i ? 'L' : 'M'} ${Math.cos(a) * r} ${HY + Math.sin(a) * r} `; } pth(c, d + 'Z', f, 3.6); }
  if (h === 'sidebald' || h === 'comb') for (const s of [-1, 1]) pth(c, `M ${s * 27} -182 q ${s * 9} -4 ${s * 9} 4 q ${s * 6} 3 ${s * 2} 9 q ${s * 2} 8 ${-s * 7} 8 Z`, f, 3);
}
function hairFront(c, o) {
  const h = o.hair, col = o.hairC || '#333', f = hairFill(c, col), hi = 'rgba(255,255,255,.34)'; let d = null;
  const cap = y => `M -31.5 ${y} C -33 -210 33 -210 31.5 ${y} `;
  if (h === 'side') d = cap(-172) + 'C 26 -184 12 -190 -4 -187 C -14 -185 -26 -182 -31.5 -172 Z';
  if (h === 'spiky') d = 'M -31.5 -174 L -35 -194 L -24 -194 L -22 -210 L -10 -201 L 0 -216 L 9 -202 L 22 -211 L 23 -195 L 35 -195 L 31.5 -174 C 22 -186 10 -184 0 -190 C -10 -184 -22 -186 -31.5 -174 Z';
  if (h === 'long' || h === 'long2') d = cap(-168) + 'C 27 -182 16 -192 4 -194 C -6 -184 -22 -178 -31.5 -168 Z';
  if (h === 'bob') d = cap(-172) + 'Q 0 -184 -31.5 -172 Z';
  if (h === 'pony' || h === 'pigtail') d = cap(-174) + 'C 22 -188 8 -192 0 -192 C -8 -192 -22 -188 -31.5 -174 Z';
  if (h === 'bun') d = cap(-172) + 'C 24 -184 10 -188 0 -188 C -10 -188 -24 -184 -31.5 -172 Z';
  if (h === 'tuft') d = cap(-176) + 'C 22 -188 12 -183 6 -189 C 0 -182 -8 -183 -12 -189 C -18 -184 -26 -186 -31.5 -176 Z';
  if (h === 'wild') d = 'M -31 -176 L -27 -196 L -14 -193 L -8 -206 L 2 -194 L 14 -205 L 18 -192 L 29 -194 L 31 -176 C 20 -190 -20 -190 -31 -176 Z';
  if (h === 'curly') { for (let i = 0; i < 9; i++) { const a = Math.PI * (1.04 + i / 8 * .92); el(c, Math.cos(a) * 28, HY + Math.sin(a) * 27 - 3, 10, 10, f, 3.2); } for (let i = 0; i < 6; i++) el(c, -20 + i * 8, -192, 9, 7, f); }
  if (h === 'comb') for (let i = 0; i < 4; i++) pth(c, `M -27 ${-186 - i * 3.6} Q 2 ${-201 - i * 3} 27 ${-187 - i * 3.4}`, null, 2, shade(col, -.5));
  if (h === 'buzz') { c.save(); c.beginPath(); c.arc(HX, HY, HR, 0, 7); c.clip(); c.globalAlpha = .55; c.fillStyle = col; c.fillRect(-40, -210, 80, 25); c.restore(); }
  if (d) { const p = pth(c, d, f, 3.6); c.save(); c.clip(p); for (let x = -26; x <= 26; x += 7.5) ln(c, [[x * .75, -208], [x * 1.05, -168]], .9, shade(col, .32)); c.restore(); pth(c, 'M 8 -199 Q 20 -195 25 -185', null, 2.6, hi); if (h === 'tuft') pth(c, 'M 0 -202 q 1 -11 9 -11', null, 2.8); }
}
function hat(c, o) {
  const h = o.hat; if (!h) return; const col = o.hatC || '#e8483a', f = hairFill(c, col);
  if (h === 'cap') { pth(c, 'M -32 -178 C -34 -212 34 -212 32 -178 Z', f, 3.8); pth(c, 'M 24 -184 L 50 -180 Q 52 -173 44 -174 L 24 -176 Z', f, 3.4); el(c, 0, -205, 2.4, 1.8, col, 2); }
  if (h === 'beanie') { pth(c, 'M -32 -182 C -34 -217 34 -217 32 -182 Z', f, 3.8); rr(c, -34, -188, 68, 11, 3, shade(col, .12), 3.6); for (let x = -22; x < 26; x += 9) ln(c, [[x, -207], [x * 1.12, -190]], 1.3, shade(col, -.4)); }
  if (h === 'hardhat') { pth(c, 'M -31 -183 C -33 -216 33 -216 31 -183 Z', f, 3.8); pth(c, 'M -8 -207 Q 0 -213 8 -207 L 7 -184 L -7 -184 Z', shade(col, .25), 2.2); rr(c, -38, -187, 76, 7.5, 3.5, col, 3.6); }
  if (h === 'police') { pth(c, 'M -38 -198 C -30 -218 30 -218 38 -198 L 31 -186 L -31 -186 Z', f, 3.8); rr(c, -31, -190, 62, 9, 1, shade(col, -.45), 3); pth(c, 'M -26 -181 Q 0 -168 26 -181 Z', INK, 3); el(c, 0, -197, 4.6, 4.6, '#f6c93a', 1.8); }
  if (h === 'chef') { pth(c, 'M -28 -183 L -29 -199 C -46 -205 -36 -229 -19 -222 C -12 -236 14 -236 20 -222 C 37 -229 46 -204 29 -199 L 28 -183 Z', '#fcfcfa', 3.8); ln(c, [[-28, -190], [28, -190]], 2.2); }
  if (h === 'crown') { pth(c, 'M -27 -186 L -31 -212 L -15 -200 L 0 -217 L 15 -200 L 31 -212 L 27 -186 Z', f, 3.6); for (const x of [-15, 0, 15]) el(c, x, -191, 2.6, 2.6, x ? '#e8483a' : '#3b82d6', 1.4); }
  if (h === 'nonla') { pth(c, 'M -52 -180 L 0 -222 L 52 -180 Q 0 -170 -52 -180 Z', f, 3.8); for (const k of [.35, .65]) ln(c, [[-52 * k, -222 + 42 * k], [52 * k, -222 + 42 * k]], 1.2, shade(col, -.4)); }
  if (h === 'helmet') { pth(c, 'M -35 -178 C -38 -217 38 -217 35 -178 Q 0 -186 -35 -178 Z', f, 3.8); }
  if (h === 'grad') { pth(c, 'M -28 -184 L -28 -198 L 28 -198 L 28 -184 Q 0 -192 -28 -184 Z', f, 3.4); pth(c, 'M -44 -203 L 0 -217 L 44 -203 L 0 -190 Z', f, 3.4); ln(c, [[0, -203], [36, -200], [37, -184]], 2, '#f6c93a'); }
  if (h === 'santa') { pth(c, 'M -30 -184 C -26 -214 10 -228 42 -204 C 28 -206 30 -192 30 -184 Z', f, 3.6); rr(c, -34, -190, 68, 11, 5.5, '#fff', 3.2); el(c, 43, -202, 6.5, 6.5, '#fff', 3); }
  if (h === 'antenna') { ln(c, [[0, -200], [0, -216]], 3.4); el(c, 0, -220, 5.4, 5.4, col, 3); }
}
function star(c, x, y, r, col) { c.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, k = i % 2 ? r * .45 : r; c.lineTo(x + Math.cos(a) * k, y + Math.sin(a) * k); } c.closePath(); c.fillStyle = col; c.fill(); }

function face(c, o, st) {
  const F = st.face || 'neutral', lx = clamp(st.look || 0, -1, 1) * 7, ly = clamp(st.lookY || 0, -1, 1) * 4, t = st.t, ey = HY + 1 + ly, ex = 11.5, m = st.mouth || 0;
  const blink = st.blink, K = INK; c.save(); c.translate(lx, 0);
  if (o.blush || ['happy', 'laugh', 'love', 'proud'].includes(F)) for (const s of [-1, 1]) el(c, s * 18.5, ey + 9, 5, 2.9, 'rgba(255,120,130,.34)');
  if (o.mask) { pth(c, `M -32 ${ey - 8} Q 0 ${ey - 13} 32 ${ey - 8} L 32 ${ey + 8} Q 0 ${ey + 12} -32 ${ey + 8} Z`, '#26222c', 2.4); }
  const W = o.mask ? '#fff' : K, brow = (dy, rot, w = 7.5) => { for (const s of [-1, 1]) { c.save(); c.translate(s * ex, ey - 11 + dy); c.rotate(s * rot); pth(c, `M ${-w * .8} 1.2 Q 0 ${-2.6} ${w * .8} 1 Q 0 .8 ${-w * .8} 1.2 Z`, W, 1.5, W); c.restore(); } };
  const dots = (r = 2.9, ry = 3.9, dy = 0, dx = 0) => { for (const s of [-1, 1]) blink ? ln(c, [[s * ex - 4, ey], [s * ex + 4, ey]], 2.3, W) : (el(c, s * ex + dx, ey + dy, r, ry, W), el(c, s * ex + dx + 1, ey + dy - 1.4, .9, 1, o.mask ? K : '#fff')); };
  const half = (dy = 0) => { for (const s of [-1, 1]) { if (!blink) pth(c, `M ${s * ex - 4.3} ${ey} A 4.3 4.6 0 0 0 ${s * ex + 4.3} ${ey} Z`, W); ln(c, [[s * ex - 6.6, ey + dy], [s * ex + 6.6, ey]], 2.5, W); } };
  const arcs = () => { for (const s of [-1, 1]) pth(c, `M ${s * ex - 5.5} ${ey + 2} Q ${s * ex} ${ey - 6} ${s * ex + 5.5} ${ey + 2}`, null, 2.7, W); };
  const ring = (r = 6.8, p = 1.9) => { for (const s of [-1, 1]) { el(c, s * ex, ey, r, r, '#fff', 2.5); el(c, s * ex, ey, p, p, K); } };
  const my = HY + 15.5 + ly * .5, talk = (w = 5.2, h = 7) => { const k = clamp(m); el(c, 0, my, w * (.72 + .28 * k), Math.max(1.1, h * k), '#3a0d14', 2.2); if (k > .35) { c.save(); c.beginPath(); c.ellipse(0, my, w * .9, h * k, 0, 0, 7); c.clip(); el(c, 0, my + h * k * .8, w * .7, h * .45, '#ee6a78'); c.restore(); } };
  const grin = (k = 1) => { const h = 6 + 5 * Math.max(m, .3) * k; const p = pth(c, `M ${-9 * k} ${my - 3} Q 0 ${my - 1} ${9 * k} ${my - 3} Q ${7 * k} ${my + h} 0 ${my + h} Q ${-7 * k} ${my + h} ${-9 * k} ${my - 3} Z`, '#3a0d14', 2.4); c.save(); c.clip(p); c.fillStyle = '#fff'; c.fillRect(-12, my - 5, 24, 5.2); el(c, 0, my + h, 5, 3.4, '#ee6a78'); c.restore(); };
  const curve = (w, d, x = 0) => pth(c, `M ${x - w} ${my} Q ${x} ${my + d} ${x + w} ${my}`, null, 2.5, W === '#fff' && 0 ? '#fff' : K);
  const say = alt => m > .08 ? talk() : alt(), wavy = () => pth(c, `M -7 ${my + 1} q 2.4 -4 4.7 0 q 2.3 4 4.6 0 q 2.3 -4 4.7 0`, null, 2.4);
  const sweat = () => { const y = -186 + (t * 9 % 9), a = 1 - (t * 9 % 9) / 12; c.globalAlpha = a; pth(c, `M ${23 - lx} ${y - 7} q 5 7 0 9.5 q -5 -2.5 0 -9.5 Z`, '#8fd8f5', 1.6); c.globalAlpha = 1; };
  switch (F) {
    case 'calm': brow(0, 0); dots(); say(() => curve(4, 1.5)); break;
    case 'smile': brow(-1, -.08); dots(); say(() => curve(7, 5)); break;
    case 'happy': brow(-2, -.12); arcs(); grin(); break;
    case 'laugh': brow(-3, -.1); for (const s of [-1, 1]) pth(c, `M ${s * (ex + 5)} ${ey - 4} L ${s * (ex - 4)} ${ey} L ${s * (ex + 5)} ${ey + 4}`, null, 2.6, W); grin(1.25); break;
    case 'worried': brow(-1, .42); dots(); m > .08 ? talk(4.6, 5.5) : wavy(); sweat(); break;
    case 'shock': brow(-6, .1); ring(); el(c, 0, my + 1.5, 4.6, 6 + 2.4 * m, '#3a0d14', 2.3); el(c, 0, my + 5, 2.7, 2.2, '#ee6a78'); break;
    case 'angry': brow(3.4, -.5); dots(3, 3.2, 1.5); m > .08 ? talk(6.4, 6.5) : curve(6, -4.5); if (Math.floor(t * 4) % 2) pth(c, `M ${19 - lx} -190 l 3 3 l -3 3 M ${27 - lx} -190 l -3 3 l 3 3`, null, 2.2, '#d92b2b'); break;
    case 'sad': brow(-1, .5); half(1); say(() => curve(6, -4.5)); break;
    case 'cry': brow(-1, .55); arcs(); for (const s of [-1, 1]) { const y = (t * 26 + (s > 0 ? 9 : 0)) % 18; el(c, s * (ex + 3), ey + 5 + y, 2.4, 3.3, '#7fd0f5', 1.2); } pth(c, `M -8 ${my + 5} Q 0 ${my - 8} 8 ${my + 5} Z`, '#3a0d14', 2.4); break;
    case 'smug': brow(-1, -.18); half(); say(() => pth(c, `M -5 ${my + 1} Q 3 ${my + 4} 8 ${my - 3}`, null, 2.6)); break;
    case 'think': brow(-3, -.05); dots(2.7, 3.5, -3, 3); say(() => pth(c, `M -2 ${my + 1} Q 3 ${my - 2} 7 ${my}`, null, 2.5)); break;
    case 'suspicious': brow(2.5, -.12 * -1 - .3); for (const s of [-1, 1]) { ln(c, [[s * ex - 6, ey - 2.4], [s * ex + 6, ey - 2.4]], 2.4, W); el(c, s * ex + 2, ey, 2.4, 2.2, W); } say(() => ln(c, [[-4, my], [5, my - 1]], 2.5)); break;
    case 'sleepy': brow(0, .15); for (const s of [-1, 1]) pth(c, `M ${s * ex - 5} ${ey} Q ${s * ex} ${ey + 4} ${s * ex + 5} ${ey}`, null, 2.5, W); el(c, 0, my, 2.6 + Math.sin(t * 2), 2.4 + Math.sin(t * 2), '#3a0d14', 2); break;
    case 'dizzy': for (const s of [-1, 1]) { c.beginPath(); for (let a = 0; a < 15; a += .4) c.lineTo(s * ex + Math.cos(a + t * 5) * a * .48, ey + Math.sin(a + t * 5) * a * .48); c.lineWidth = 1.8; c.strokeStyle = W; c.stroke(); } wavy(); break;
    case 'money': brow(-4, -.1); c.font = '900 17px NQ'; c.textAlign = 'center'; c.textBaseline = 'middle'; for (const s of [-1, 1]) { c.lineWidth = 3; c.strokeStyle = K; c.strokeText('$', s * ex, ey + 1); c.fillStyle = '#5fe08a'; c.fillText('$', s * ex, ey + 1); } grin(1.1); break;
    case 'love': for (const s of [-1, 1]) { const k = 1 + .12 * Math.sin(t * 9), x = s * ex; c.save(); c.translate(x, ey); c.scale(k, k); pth(c, 'M 0 6 C -10 -1 -6 -8 0 -3 C 6 -8 10 -1 0 6 Z', '#ef3d5b', 2); c.restore(); } grin(); break;
    case 'proud': brow(-3, -.1); for (const s of [-1, 1]) pth(c, `M ${s * ex - 5.5} ${ey - 1} Q ${s * ex} ${ey + 4.5} ${s * ex + 5.5} ${ey - 1}`, null, 2.7, W); say(() => curve(8, 6)); break;
    case 'pain': brow(1, .45); for (const s of [-1, 1]) pth(c, `M ${s * (ex + 5)} ${ey - 4} L ${s * (ex - 4)} ${ey} L ${s * (ex + 5)} ${ey + 4}`, null, 2.6, W); rr(c, -8, my - 3, 16, 8, 3, '#fff', 2.3); for (const x of [-3, 2]) ln(c, [[x, my - 3], [x, my + 5]], 1.4); break;
    case 'dead': for (const s of [-1, 1]) { ln(c, [[s * ex - 4, ey - 4], [s * ex + 4, ey + 4]], 2.6, W); ln(c, [[s * ex + 4, ey - 4], [s * ex - 4, ey + 4]], 2.6, W); } curve(5, -3); break;
    default: brow(0, .04); half(); say(() => el(c, 0, my, 1.7, 1.2, K));
  }
  if (o.glasses) { const sq = o.glasses === 'square', sun = o.glasses === 'sun'; for (const s of [-1, 1]) sq || sun ? rr(c, s * ex - 9, ey - 7, 18, 13.5, 2.5, sun ? '#1b1720' : 'rgba(255,255,255,.14)', 2.8) : el(c, s * ex, ey, 9, 9, 'rgba(255,255,255,.14)', 2.6, '#a57a22'); ln(c, [[-3, ey - 1], [3, ey - 1]], 2.4, sq || sun ? K : '#a57a22'); }
  if (o.face_hair === 'mustache') pth(c, `M 0 ${my - 6.5} C -4 ${my - 9} -14 ${my - 6} -15 ${my} C -9 ${my - 1} -4 ${my - 1.5} 0 ${my - 3.5} C 4 ${my - 1.5} 9 ${my - 1} 15 ${my} C 14 ${my - 6} 4 ${my - 9} 0 ${my - 6.5} Z`, o.hairC || '#3a2a22', 1.8);
  c.restore();
}
function beard(c, o) { if (o.face_hair === 'beard') { const f = hairFill(c, o.hairC); pth(c, 'M -30.5 -164 C -33 -132 -14 -128 0 -124 C 14 -128 33 -132 30.5 -164 C 27 -150 16 -146 0 -146 C -16 -146 -27 -150 -30.5 -164 Z', f, 3.4); } if (o.face_hair === 'stubble') for (let i = 0; i < 15; i++) { const a = .35 + i / 14 * 2.44; el(c, Math.cos(a) * 26, HY + Math.sin(a) * 26, .9, .9, 'rgba(60,30,30,.5)'); el(c, Math.cos(a + .08) * 22.5, HY + Math.sin(a + .08) * 22.5, .8, .8, 'rgba(60,30,30,.35)'); } if (o.face_hair === 'goatee') pth(c, 'M -5 -147 Q 0 -151 5 -147 L 0 -134 Z', o.hairC || INK, 2); }

const HOLD = {
  suitcase(c, o, col) { ln(c, [[0, 0], [2, 14]], 2.6, '#6c6672'); rr(c, -13, 14, 28, 34, 3, col || '#e8583d', 3.4); ln(c, [[-12, 31], [14, 31]], 1.8); c.fillStyle = 'rgba(0,0,0,.28)'; c.fillRect(-11, 41, 24, 5); el(c, -7, 50, 2.4, 2.4, INK); el(c, 9, 50, 2.4, 2.4, INK); },
  bag(c, o, col) { pth(c, 'M -8 10 Q 0 -8 8 10', null, 2.6); pth(c, 'M -14 9 L 14 9 L 17 40 L -17 40 Z', col || '#f7f3e6', 3.2); c.font = '900 13px NQ'; c.textAlign = 'center'; c.fillStyle = '#e8483a'; c.fillText('%', 0, 30); },
  phone(c, o, col) { rr(c, -7, -22, 14, 25, 2.6, '#1c1922', 2.6); rr(c, -4.6, -19, 9.2, 18, 1, col || '#8fe0ff'); },
  bottle(c, o, col) { c.save(); c.translate(0, -6); c.scale(.42, .42); drawBottle(c, col); c.restore(); },
  stopwatch(c) { rr(c, -2.5, -17, 5, 5, 1, INK); el(c, 0, -3, 10.5, 10.5, '#fbfaf5', 3); ln(c, [[0, -3], [3.5, -9]], 2, '#e8483a'); },
  cup(c, o, col) { pth(c, 'M -7 -14 L 7 -14 L 5.5 5 L -5.5 5 Z', '#fbf7ee', 2.8); c.fillStyle = col || '#b9783f'; c.fillRect(-5.6, -8, 11.2, 7); rr(c, -8.4, -17, 16.8, 4.4, 1.6, '#e9e2d3', 2.4); },
  book(c, o, col) { pth(c, 'M -17 -14 L 0 -10 L 17 -14 L 17 6 L 0 10 L -17 6 Z', col || '#3b82d6', 3); pth(c, 'M -14 -13 L 0 -9 L 14 -13 L 14 3 L 0 7 L -14 3 Z', '#fffdf4', 1.6); ln(c, [[0, -9], [0, 7]], 1.6); },
  money(c) { for (let i = 0; i < 3; i++) { c.save(); c.rotate((i - 1) * .3); rr(c, -7, -26, 14, 25, 1.5, ['#58b87a', '#6fcb8d', '#8adba3'][i], 2.4); el(c, 0, -14, 3.6, 3.6, '#e9ffe9', 1.4); c.restore(); } },
  paper(c, o, col) { rr(c, -12, -25, 24, 31, 1.5, '#fffef8', 2.8); for (let i = 0; i < 4; i++) ln(c, [[-8, -19 + i * 6], [i === 3 ? 1 : 8, -19 + i * 6]], 1.7, col || '#9a94a3'); },
  bill(c) { pth(c, 'M -9 -20 L 9 -20 L 9 34 L 6 30 L 3 34 L 0 30 L -3 34 L -6 30 L -9 34 Z', '#fffef8', 2.6); for (let i = 0; i < 7; i++) ln(c, [[-6, -14 + i * 6], [i % 3 ? 2 : 5, -14 + i * 6]], 1.5, '#8d8795'); },
  clipboard(c) { rr(c, -13, -24, 26, 33, 2, '#b57a43', 3); rr(c, -10, -19, 20, 25, 1, '#fffef8', 1.4); rr(c, -5, -27, 10, 5, 1.4, '#8f96a3', 1.8); for (let i = 0; i < 3; i++) pth(c, `M -7 ${-13 + i * 7} l 2 2 l 3 -4 M 0 ${-13 + i * 7} l 7 0`, null, 1.7, '#3aa76d'); },
  magnifier(c) { ln(c, [[0, 2], [0, -10]], 5.5, '#8b5a33'); el(c, 0, -23, 13, 13, 'rgba(170,225,255,.5)', 3.6); pth(c, 'M -6 -28 Q -3 -32 2 -32', null, 2.2, '#fff'); },
  laptop(c) { pth(c, 'M -20 -20 L 20 -20 L 20 5 L -20 5 Z', '#3a3f4d', 3); rr(c, -17, -17, 34, 19, 1, '#8fd8ff'); pth(c, 'M -22 5 L 22 5 L 25 10 L -25 10 Z', '#aab2c0', 2.6); },
  basket(c, o, col) { pth(c, 'M -17 6 Q 0 -14 17 6', null, 2.8); el(c, -7, 6, 6, 6, '#e8483a', 2.2); el(c, 5, 5, 6, 6, '#6cc24a', 2.2); rr(c, 9, -8, 6, 14, 1.5, '#fff', 2); pth(c, 'M -19 7 L 19 7 L 15 29 L -15 29 Z', col || '#e8583d', 3.2); for (const x of [-9, 0, 9]) ln(c, [[x, 11], [x * .85, 25]], 1.8); },
  umbrella(c, o, col) { ln(c, [[0, 12], [0, -46]], 2.8); pth(c, 'M -38 -46 C -34 -80 34 -80 38 -46 Q 28 -52 19 -46 Q 9 -52 0 -46 Q -9 -52 -19 -46 Q -28 -52 -38 -46 Z', col || '#e8483a', 3.2); },
  sword(c) { pth(c, 'M -3 -4 L -3 -48 L 0 -55 L 3 -48 L 3 -4 Z', '#dfe7ee', 2.6); rr(c, -9, -6, 18, 4.6, 1.5, '#f6c93a', 2.2); },
  wrench(c) { ln(c, [[0, 6], [0, -20]], 7); ln(c, [[0, 6], [0, -20]], 3.4, '#aab4c0'); pth(c, 'M -8 -34 L -8 -24 Q 0 -14 8 -24 L 8 -34 L 3.5 -34 L 3.5 -26 L -3.5 -26 L -3.5 -34 Z', '#aab4c0', 2.4); },
  mic(c) { ln(c, [[0, 8], [0, -8]], 5.5, '#33303a'); el(c, 0, -14, 6.6, 7.4, '#8f96a3', 2.8); },
  card(c, o, col) { rr(c, -13, -14, 26, 17, 2.4, col || '#3b82d6', 2.8); c.fillStyle = '#1b1720'; c.fillRect(-11.5, -10, 23, 3.6); rr(c, -9, -4, 7, 4, 1, '#f6d25a'); },
  pen(c, o, col) { c.save(); c.rotate(-.5); rr(c, -2.4, -21, 4.8, 22, 1.5, col || '#e8483a', 2.2); pth(c, 'M -2.4 1 L 2.4 1 L 0 7 Z', '#f3e3c3', 1.8); c.restore(); },
  remote(c) { rr(c, -5, -22, 10, 26, 2.5, '#26232c', 2.4); el(c, 0, -17, 2, 2, '#e8483a'); for (let i = 0; i < 3; i++) for (const x of [-2, 2]) el(c, x, -11 + i * 4.5, 1.1, 1.1, '#cfd3da'); },
};
function holdItem(c, name, x, y, col, rot) {
  c.save(); c.translate(x, y); if (rot) c.rotate(rot);
  if (HOLD[name]) HOLD[name](c, null, col); else { c.font = '30px "Segoe UI Emoji"'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.translate(0, -9); outlineEmoji(c, name, 30, 2.6); }
  c.restore();
}
const EMO = {};
function outlineEmoji(c, e, sz, w) { // biểu tượng màu + viền đen dày cho hợp nét vẽ
  const ck = e + sz + w, hit = EMO[ck]; if (hit) { c.drawImage(hit, -sz, -sz, sz * 2, sz * 2); return; }
  const out = document.createElement('canvas'), k = 220 / sz, C = c; out.width = out.height = Math.ceil(sz * 2 * k); c = out.getContext('2d'); c.scale(k, k); c.translate(sz, sz);
  const n = document.createElement('canvas'), S = n.width = n.height = Math.ceil(sz * 1.6 * k), x = n.getContext('2d'); x.font = `${sz * k}px "Segoe UI Emoji"`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(e, S / 2, S / 2 + sz * k * .06);
  const m = document.createElement('canvas'); m.width = m.height = S; const y = m.getContext('2d'); y.drawImage(n, 0, 0); y.globalCompositeOperation = 'source-in'; y.fillStyle = INK; y.fillRect(0, 0, S, S);
  const d = S / k; for (let i = 0; i < 20; i++) { const a = i / 20 * 2 * Math.PI; c.drawImage(m, -d / 2 + Math.cos(a) * w, -d / 2 + Math.sin(a) * w, d, d); } c.drawImage(n, -d / 2, -d / 2, d, d); EMO[ck] = out; C.drawImage(out, -sz, -sz, sz * 2, sz * 2);
}
function arm(c, sx, sy, hx, hy, bend, hand, finger) {
  const dx = hx - sx, dy = hy - sy, d = Math.hypot(dx, dy) || 1, L = 56, h = Math.sqrt(Math.max(0, L * L - d * d)) * .62, px = -dy / d, py = dx / d;
  const qx = (sx + hx) / 2 + px * h * bend, qy = (sy + hy) / 2 + py * h * bend; c.strokeStyle = INK; c.lineWidth = 5; c.lineCap = 'round'; c.beginPath(); c.moveTo(sx, sy); c.quadraticCurveTo(qx, qy, hx, hy); c.stroke(); el(c, hx, hy, 4.7, 4.7, INK);
  if (finger) { const a = finger === 'up' ? -Math.PI / 2 : Math.atan2(hy - qy, hx - qx); ln(c, [[hx, hy], [hx + Math.cos(a) * 11, hy + Math.sin(a) * 11]], 3.6); }
}
// st: {t, pose:[...], face, look, mouth, blink, hold, hold2, holdC, tilt, lean, walk(0..), walkAmt, squash, finger}
function drawChar(c, o, st) {
  const kid = o.kid ? 1 : 0; c.save(); if (kid) c.scale(.8, .8);
  const br = Math.sin(st.t * 2.4 + (st.seed || 0)) * .7, w = st.walkAmt || 0, ph = (st.walk || 0) * Math.PI * 2, bob = -Math.abs(Math.sin(ph)) * 5 * w; const sq = st.squash || 0; c.scale(1 + sq * .5, 1 - sq);
  const B = bodyPath(o.body), hipW = { slim: 9, bean: 11, pear: 14 }[o.body] || 9;
  // chân
  for (const s of [-1, 1]) { const sw = Math.sin(ph + (s > 0 ? Math.PI : 0)) * w, lift = Math.max(0, Math.cos(ph + (s > 0 ? Math.PI : 0))) * w * 9; const fx = s * hipW + sw * 17, fy = -2 - lift; c.strokeStyle = INK; c.lineWidth = 5; c.lineCap = 'round'; c.beginPath(); c.moveTo(s * hipW * .85, -76 + bob); c.quadraticCurveTo(s * hipW * 1.15 + sw * 4 + w * (st.dir || 1) * 3, -38 + bob * .5, fx, fy); c.stroke(); ln(c, [[fx - 1, fy], [fx + (w > .3 ? (st.dir || 1) : s) * 8, fy]], 4.6); }
  c.translate(0, bob); c.rotate((st.lean || 0) * Math.PI / 180);
  if (o.cane) { }
  const P = st.pose, sh = B.s + (o.body === 'pear' ? 13 : 5.5), sy = o.body === 'pear' ? -121 : -124, behind = st.poseName === 'back';
  const hands = [[P[0] - (o.body === 'pear' && P[0] < -20 ? 9 : 0), P[1] + br], [P[2] + (o.body === 'pear' && P[2] > 20 ? 9 : 0), P[3] + br]]; if (w && st.poseName === 'idle') { hands[0][0] += Math.sin(ph) * 12; hands[1][0] += Math.sin(ph) * 12; }
  const headG = () => {
    c.save(); c.translate(0, br * .8); c.translate(0, -142); c.rotate((st.tilt || 0) * Math.PI / 180); c.translate(0, 142); if (kid) { c.translate(0, -140); c.scale(1.13, 1.13); c.translate(0, 140); }
    hairBack(c, o); const g = c.createRadialGradient(-6, HY - 8, 4, 0, HY, HR * 1.08), sk = o.skin || '#f7f3f1'; g.addColorStop(0, shade(sk, .4)); g.addColorStop(.72, sk); g.addColorStop(1, shade(sk, -.16)); if (o.skin === undefined || o.outfit !== 'robot') el(c, HX, HY, HR, HR * .985, g, 4.4); else rr(c, -31, -200, 62, 58, 12, g, 4.4);
    beard(c, o); face(c, o, st); hairFront(c, o); hat(c, o); c.restore();
  };
  const fr = st.finger;
  if (behind) { arm(c, -sh, sy, hands[0][0], hands[0][1], P[4] || 1.6, 0); arm(c, sh, sy, hands[1][0], hands[1][1], -(P[5] || 1.6), 0); }
  const up = [hands[0][1] < -150, hands[1][1] < -150];
  drawBody(c, o);
  if (st.hold2) holdItem(c, st.hold2, hands[0][0], hands[0][1], st.holdC2);
  const headFirst = true; if (headFirst) headG();
  if (!behind) { arm(c, -sh, sy, hands[0][0], hands[0][1], P[4] || 1, 0, st.poseName === 'point_l' ? 1 : 0); if (st.hold) holdItem(c, st.hold, st.poseName === 'hold2' || st.poseName === 'carry' || st.poseName === 'type' ? 0 : hands[1][0], hands[1][1], st.holdC); arm(c, sh, sy, hands[1][0], hands[1][1], -(P[5] || 1), 0, fr); }
  c.restore();
}

// chai nước (gốc ở tâm chai, cao ~100 đơn vị) - dùng cho cả đồ cầm tay lẫn đạo cụ
function drawBottle(c, col) { col = col || '#4aa8f0'; pth(c, 'M -9 -36 L 9 -36 C 9 -26 21 -24 21 -8 L 21 40 Q 21 50 11 50 L -11 50 Q -21 50 -21 40 L -21 -8 C -21 -24 -9 -26 -9 -36 Z', '#dff2ff', 5); pth(c, 'M -18 -4 L 18 -4 L 18 39 Q 18 47 10 47 L -10 47 Q -18 47 -18 39 Z', '#8fd0ff', 0); rr(c, -21, 4, 42, 22, 1, col, 4); c.fillStyle = '#fff'; c.beginPath(); c.moveTo(0, 8); c.bezierCurveTo(7, 16, 6, 22, 0, 22); c.bezierCurveTo(-6, 22, -7, 16, 0, 8); c.fill(); rr(c, -11, -48, 22, 12, 3, '#2f6fd0', 4); }
