// Bút vẽ dùng chung. Mọi thứ vẽ trong khung tranh 1600 x 900, nét viền đen, tô phẳng + một lớp bóng.
const INK = '#090b10';
const TAU = Math.PI * 2;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = k => 1 - Math.pow(1 - clamp(k), 3);
const back = k => { k = clamp(k); const c = 1.9; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

let DIM = 0;                       // 0 = đủ màu, 1 = bóng đen (dùng cho đám đông phía sau)
const _hex = {};
function rgb(h) {
  if (_hex[h]) return _hex[h];
  let s = h.slice(1); if (s.length === 3) s = [...s].map(c => c + c).join('');
  return _hex[h] = [0, 2, 4].map(i => parseInt(s.substr(i, 2), 16));
}
function mix(a, b, k) { const A = rgb(a), B = rgb(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, '0')).join(''); }
const col = h => (DIM && h[0] === '#') ? mix(h, '#1d232e', DIM) : h;
const dark = (h, k = .25) => mix(h, '#05070c', k);
const lite = (h, k = .25) => mix(h, '#ffffff', k);

class Pen {
  constructor(ctx) { this.c = ctx; this.lw = 5; }
  sty(fill, lw, ink) {
    const c = this.c;
    if (fill) { c.fillStyle = typeof fill === 'string' ? col(fill) : fill; c.fill(); }
    const w = lw === undefined ? this.lw : lw;
    if (w > 0) { c.lineWidth = w; c.strokeStyle = ink ? col(ink) : INK; c.lineJoin = c.lineCap = 'round'; c.stroke(); }
    return this;
  }
  box(x, y, w, h, r = 0, fill, lw, ink) { this.c.beginPath(); this.c.roundRect(x, y, w, h, r); return this.sty(fill, lw, ink); }
  circ(x, y, r, fill, lw, ink) { this.c.beginPath(); this.c.arc(x, y, r, 0, TAU); return this.sty(fill, lw, ink); }
  oval(x, y, a, b, fill, lw, ink, rot = 0) { this.c.beginPath(); this.c.ellipse(x, y, a, b, rot, 0, TAU); return this.sty(fill, lw, ink); }
  poly(p, fill, lw, ink, close = true) { const c = this.c; c.beginPath(); p.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); if (close) c.closePath(); return this.sty(fill, lw, ink); }
  line(p, lw, ink) { return this.poly(p, null, lw, ink, false); }
  path(d, fill, lw, ink) { const c = this.c, P = new Path2D(d); if (fill) { c.fillStyle = typeof fill === 'string' ? col(fill) : fill; c.fill(P); } const w = lw === undefined ? this.lw : lw; if (w > 0) { c.lineWidth = w; c.strokeStyle = ink ? col(ink) : INK; c.lineJoin = c.lineCap = 'round'; c.stroke(P); } return this; }
  clip(d, fn) { const c = this.c; c.save(); c.clip(typeof d === 'string' ? new Path2D(d) : d); fn(); c.restore(); return this; }
  at(x, y, s, rot, fn) { const c = this.c; c.save(); c.translate(x, y); if (rot) c.rotate(rot); if (s !== 1) (Array.isArray(s) ? c.scale(s[0], s[1]) : c.scale(s, s)); fn(); c.restore(); return this; }
  glow(x, y, r, color = '#ffc94a', a = .5) {
    const c = this.c, [R, G, B] = rgb(color), g = c.createRadialGradient(x, y, 0, x, y, r); a *= 1 - DIM;
    g.addColorStop(0, `rgba(${R},${G},${B},${a})`); g.addColorStop(.45, `rgba(${R},${G},${B},${a * .35})`); g.addColorStop(1, `rgba(${R},${G},${B},0)`);
    c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); c.restore(); return this;
  }
  shadow(x, y, a, b = a * .16, k = .45) { const c = this.c; c.fillStyle = `rgba(3,5,9,${k})`; c.beginPath(); c.ellipse(x, y, a, b, 0, 0, TAU); c.fill(); return this; }
  rays(x, y, r1, r2, n, ink = '#ffd65a', lw = 5, a0 = 0, a1 = TAU) { for (let i = 0; i < n; i++) { const a = a0 + (a1 - a0) * i / (a1 - a0 >= TAU - .01 ? n : Math.max(1, n - 1)); this.line([[x + Math.cos(a) * r1, y + Math.sin(a) * r1], [x + Math.cos(a) * r2, y + Math.sin(a) * r2]], lw, ink); } return this; }
  text(s, x, y, size, fill = '#fff', o = {}) {
    const c = this.c; c.font = `${o.w || 800} ${size}px ${o.f || 'BVN'}`; c.textAlign = o.al || 'center'; c.textBaseline = o.bl || 'middle'; c.lineJoin = 'round';
    if (o.sp) c.letterSpacing = o.sp + 'px';
    if (o.lw) { c.lineWidth = o.lw; c.strokeStyle = o.ink || INK; c.strokeText(s, x, y); }
    c.fillStyle = col(fill); c.fillText(s, x, y); if (o.sp) c.letterSpacing = '0px'; return this;
  }
}
// hai đốt xương: trả về khớp giữa
function ik(a, b, l1, l2, dir) {
  let dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, m = (l1 + l2) * .999;
  if (d > m) { b[0] = a[0] + dx / d * m; b[1] = a[1] + dy / d * m; dx = b[0] - a[0]; dy = b[1] - a[1]; d = m; }
  const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), ux = dx / d, uy = dy / d;
  return [a[0] + ux * x - uy * h * dir, a[1] + uy * x + ux * h * dir];
}
