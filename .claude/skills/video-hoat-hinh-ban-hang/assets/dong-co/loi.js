// Lõi: gia tốc, màu, khối có sáng tối. Mọi thứ là hàm của thời gian, vẽ lại khung nào cũng ra y hệt.
'use strict';
const W = 1080, H = 1920, TAU = Math.PI * 2;
let c = document.createElement('canvas').getContext('2d'); // ngữ cảnh canvas đang vẽ
const kep = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, p) => a + (b - a) * p;
const E = {
  thang: p => p, muot: p => p * p * (3 - 2 * p), vao: p => p * p * p, ra: p => 1 - (1 - p) ** 3,
  gat: p => p >= 1 ? 1 : 1 - 2 ** (-9 * p), nay: p => 1 + 2.7 * (p - 1) ** 3 + 1.7 * (p - 1) ** 2,
  dan_hoi: p => p >= 1 ? 1 : 1 - Math.exp(-6 * p) * Math.cos(12 * p),
  roi: p => p < .55 ? (p / .55) ** 2 : p < .82 ? 1 - .07 * (1 - ((p - .685) / .135) ** 2) : 1 - .015 * (1 - ((p - .91) / .09) ** 2),
};
const ease = (k, p) => E[k || 'muot'](kep(p));
const bat = (t, d = .28) => t <= 0 ? 0 : ease('nay', t / d);               // nở ra khi xuất hiện
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const lac = (t, s = 0) => Math.sin(t * 1.7 + s) * .6 + Math.sin(t * 2.9 + s * 2.3) * .4;
const rgb = h => { h = h.replace('#', ''); if (h.length === 3) h = [...h].map(x => x + x).join(''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
const hex = a => '#' + a.map(v => Math.round(kep(v, 0, 255)).toString(16).padStart(2, '0')).join('');
const pha = (a, b, p) => { a = rgb(a); b = rgb(b); return hex(a.map((v, i) => lerp(v, b[i], p))); };
const sang = (m, p = .25) => pha(m, '#fff6e0', p), toi = (m, p = .25) => pha(m, '#2a1238', p);
const mo = (m, a) => { const v = rgb(m); return `rgba(${v[0]},${v[1]},${v[2]},${a})`; };
const doc = (y0, y1, ...m) => { const g = c.createLinearGradient(0, y0, 0, y1); m.forEach((v, i) => g.addColorStop(m.length > 1 ? i / (m.length - 1) : 0, v)); return g; };
const ngang = (x0, x1, ...m) => { const g = c.createLinearGradient(x0, 0, x1, 0); m.forEach((v, i) => g.addColorStop(i / (m.length - 1), v)); return g; };
const toa = (x, y, r, ...m) => { const g = c.createRadialGradient(x, y, 0, x, y, Math.max(r, .01)); m.forEach((v, i) => g.addColorStop(i / (m.length - 1), v)); return g; };
const o_ = (x, y, rx, ry = rx, r = 0) => { const p = new Path2D(); p.ellipse(x, y, Math.max(0, rx), Math.max(0, ry), r, 0, TAU); return p; };
const hop = (x, y, w, h, r = 0) => { const p = new Path2D(); p.roundRect(x, y, w, h, r); return p; };
const D = s => new Path2D(s);
// Khối mềm: màu nền chuyển sắc, tối dần ở mép dưới phải, sáng ở mép trên trái. Đây là thứ làm rối trông có thể tích.
function khoi(p, m, q = {}) {
  const [y0, y1] = q.y || [-100, 100], day = q.day ?? 1;
  c.fillStyle = q.to || doc(y0, y1, sang(m, .13), m, toi(m, .10)); c.fill(p);
  c.save(); c.clip(p); c.lineJoin = 'round';
  c.translate(-5 * day, -7 * day);
  for (const [w, a] of [[34, .05], [22, .06], [12, .08]]) { c.lineWidth = w * day; c.strokeStyle = mo(toi(m, .75), a * (q.bong ?? 1)); c.stroke(p); }
  c.translate(10 * day, 14 * day);
  for (const [w, a] of [[16, .10], [7, .16]]) { c.lineWidth = w * day; c.strokeStyle = `rgba(255,250,235,${a * (q.loe ?? 1)})`; c.stroke(p); }
  c.restore();
}
const net = (p, m, w, a = 1) => { c.save(); c.globalAlpha *= a; c.strokeStyle = m; c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.stroke(p); c.restore(); };
const trong = (f, x = 0, y = 0, r = 0, sx = 1, sy = sx) => { c.save(); c.translate(x, y); if (r) c.rotate(r * Math.PI / 180); if (sx !== 1 || sy !== 1) c.scale(sx, sy); f(); c.restore(); };
function chu(s, x, y, co, m, q = {}) {
  c.save(); c.font = `${q.dam || 800} ${co}px ${q.phong || 'BeViet'}`; c.textAlign = q.canh || 'center'; c.textBaseline = 'middle';
  if (q.vien) { c.lineJoin = 'round'; c.lineWidth = q.vien; c.strokeStyle = q.mau_vien || '#2b1a35'; c.strokeText(s, x, y); }
  c.fillStyle = m; c.fillText(s, x, y); c.restore();
}
const rong = (s, co, phong = 'BeViet') => { c.save(); c.font = `800 ${co}px ${phong}`; const w = c.measureText(s).width; c.restore(); return w; };
const tam = (w, h) => { const v = document.createElement('canvas'); v.width = Math.ceil(w); v.height = Math.ceil(h); return v; };
const len = (cv, f) => { const cu = c; c = cv.getContext('2d'); c.save(); try { f(); } finally { c.restore(); c = cu; } return cv; };
