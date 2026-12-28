// Sân khấu: nhận bản dựng (plan) rồi vẽ đúng khung ở giây t. Cùng t luôn ra cùng hình.
const Stage = (() => {
  let P, W, H, cv, ctx, p, tranh, vig, imgs = {}, bg = {};
  const PW = 1600, PH = 900, ngan = () => P.dang === 'ngan';
  const LIME = '#c3d600';
  async function load(plan, w, h) {
    P = plan; W = w; H = h; bg = {}; imgs = {};
    cv = document.getElementById('c'); cv.width = W; cv.height = H; ctx = cv.getContext('2d', { alpha: false }); p = new Pen(ctx);
    await Promise.all(['800 40px BVN', '800 40px Baloo'].map(f => document.fonts.load(f, 'Đường đời ệ')));
    const src = new Set(); for (const s of P.canh) { if (s.anh) src.add(s.anh); for (const i of s.vat || []) if (i.t === 'anh') src.add(i.src); }
    const miss = [];
    await Promise.all([...src].map(u => new Promise(r => { const im = new Image(); im.onload = () => { imgs[u] = im; r(); }; im.onerror = () => { miss.push(u); r(); }; im.src = u; })));
    vig = document.createElement('canvas'); vig.width = 400; vig.height = 225; const v = vig.getContext('2d'), g = v.createRadialGradient(200, 108, 70, 200, 112, 235);
    g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(.62, 'rgba(2,4,8,.16)'); g.addColorStop(1, 'rgba(2,4,8,.66)'); v.fillStyle = g; v.fillRect(0, 0, 400, 225);
    const chua = []; for (const s of P.canh) { if (s.boi_canh && !BOI_CANH[s.boi_canh]) chua.push(`${s.id}: bối cảnh "${s.boi_canh}"`); for (const i of s.vat || []) { if (!['nguoi', 'anh', 'fx'].includes(i.t) && !DO_VAT[i.t]) chua.push(`${s.id}: đồ vật "${i.t}"`); if (i.dang && i.t === 'nguoi' && !DANG[i.dang]) chua.push(`${s.id}: dáng "${i.dang}"`); if (i.cam && !DO_VAT[i.cam]) chua.push(`${s.id}: cầm "${i.cam}"`); } }
    return { miss, chua };
  }
  const tile = () => (ngan() ? W / PW : Math.max(W / PW, H / PH));
  function nen_canh(s) {
    if (bg[s.id]) return bg[s.id];
    const keys = Object.keys(bg); if (keys.length > 3) delete bg[keys[0]];
    const k = tile() * 1.2, c = document.createElement('canvas'); c.width = Math.ceil(PW * k); c.height = Math.ceil(PH * k); const x = c.getContext('2d'); x.scale(k, k); const q = new Pen(x);
    DIM = 0;
    if (s.anh && imgs[s.anh]) { const im = imgs[s.anh], r = Math.max(PW / im.width, PH / im.height); x.imageSmoothingQuality = 'high'; x.drawImage(im, (PW - im.width * r) / 2, (PH - im.height * r) / 2, im.width * r, im.height * r); }
    else (BOI_CANH[s.boi_canh] || BOI_CANH.toi)(q, s);
    return bg[s.id] = c;
  }
  const FX = {
    tia: (o, t) => p.rays(o.x * 16, o.y * 9, (o.r || 70), (o.r || 70) * 1.5 + 6 * S(t * 7), o.so || 12, o.mau || '#ffd65a', 6),
    sang: (o, t) => p.glow(o.x * 16, o.y * 9, (o.r || 260) * (1 + .05 * S(t * 3)), o.mau || '#ffc94a', o.a || .5),
    lap_lanh: (o, t) => { for (let i = 0; i < (o.so || 14); i++) { const k = (t * .7 + rnd(i)) % 1, x = (o.x || 50) * 16 + (rnd(i + 3) - .5) * (o.r || 700), y = (o.y || 45) * 9 + (rnd(i + 8) - .5) * (o.r || 700) * .55, s = 15 * S(k * Math.PI); p.path(`M${x} ${y - s}L${x + s * .25} ${y - s * .25}L${x + s} ${y}L${x + s * .25} ${y + s * .25}L${x} ${y + s}L${x - s * .25} ${y + s * .25}L${x - s} ${y}L${x - s * .25} ${y - s * .25}Z`, '#ffe9a0', 0); } },
    mua: (o, t) => { ctx.globalAlpha *= .55; for (let i = 0; i < 110; i++) { const k = (t * 1.7 + rnd(i)) % 1, x = rnd(i + 5) * 1750 - 60; p.line([[x - k * 60, k * 1000 - 60], [x - k * 60 - 7, k * 1000 - 8]], 3, '#a9c7e6'); } ctx.globalAlpha /= .55; },
    tuyet: (o, t) => { for (let i = 0; i < 70; i++) { const k = (t * .16 + rnd(i)) % 1; p.circ(rnd(i + 5) * 1600 + 30 * S(t + i), k * 940 - 20, 2.5 + rnd(i + 2) * 4, '#e6eef8', 0); } },
    la: (o, t) => { for (let i = 0; i < 16; i++) { const k = (t * .2 + rnd(i)) % 1; p.at(rnd(i + 5) * 1600 + 70 * S(t * 1.6 + i), k * 940 - 20, 1, t * 2 + i, () => p.oval(0, 0, 13, 6, ['#c98a2e', '#b5542e', '#d8a93a'][i % 3], 3)); } },
    xu_roi: (o, t) => { for (let i = 0; i < (o.so || 26); i++) { const k = (t * .75 + rnd(i)) % 1; xu(p, rnd(i + 5) * 1600, k * 1000 - 50, 20 + rnd(i + 2) * 14, Math.abs(K(t * 5 + i)) * .85 + .15); } },
    phao: (o, t) => { for (let i = 0; i < 60; i++) { const k = (t * .42 + rnd(i)) % 1; p.at(rnd(i + 5) * 1600 + 30 * S(t * 3 + i), k * 960 - 30, 1, t * 4 + i, () => p.box(-7, -4, 14, 8, 1, ['#f0b429', '#d4343f', '#4d9ed8', '#6cc45a', '#f07a9a'][i % 5], 0)); } },
    toc_do: (o, t) => { ctx.globalAlpha *= .5; for (let i = 0; i < 18; i++) { const k = (t * 2.6 + rnd(i)) % 1, y = 90 + rnd(i + 4) * 700, l = 90 + rnd(i) * 160; p.line([[1700 - k * 2000, y], [1700 - k * 2000 + l, y]], 4, '#cfdcf0'); } ctx.globalAlpha /= .5; },
    bui: (o, t) => { for (let i = 0; i < 26; i++) { const x = (rnd(i) * 1600 + t * 14) % 1600, y = rnd(i + 5) * 800 - 16 * S(t * .6 + i); ctx.globalAlpha = .12 + .16 * Math.abs(S(t + i)); p.circ(x, y, 2 + rnd(i + 3) * 3, '#ffe9b8', 0); ctx.globalAlpha = 1; } },
    toi_dan: (o, t, d) => { ctx.fillStyle = `rgba(4,6,10,${(o.a || .7) * clamp(t / d)})`; ctx.fillRect(-50, -50, 1700, 1000); },
    dong_xu: (o, t) => { const n = o.so || 7, A = o.tu, B = o.den; for (let i = 0; i < n; i++) { const k = (t * .38 + i / n) % 1, x = lerp(A[0], B[0], k) * 16, y = lerp(A[1], B[1], k) * 9 - S(k * Math.PI) * (o.cong === undefined ? 120 : o.cong); xu(p, x, y, 19 * Math.min(1, 6 * k, 6 * (1 - k)), .9); } },
  };
  const D0 = { nguoi: 58, cay: 70, nui: 56, nha: 40, cua_hang: 40, xe_day: 36, vong_quay: 78, den_duong: 74, cua: 62, thang: 72, bac_thang: 52, ban: 25, ghe: 32, ghe_vp: 33, sofa: 38, giuong: 30, guong: 60, can: 52, ruong: 32, lo_xu: 36, chong_xu: 17, xu: 14, bien_bao: 48, vuc: 28, cau: 7, thuyen: 40, xe_hoi: 24, chu: 11, so_chay: 13, dong_ho: 36, chan: 14, bac_xu: 30, mang_nhin: 30, long_chim: 60, day_leo: 90, den_tran: 13, xich: 9, may: 17, bong_thoai: 24, nghi_ngo: 28, domino: 26 };
  function vat(o, t, d) {
    if (o.t === 'fx') { if (t >= (o.at || 0)) FX[o.kieu] && FX[o.kieu](o, t - (o.at || 0), d); return; }
    const at = o.at || 0, q = t - at; if (q < 0 || (o.het !== undefined && t > o.het)) return;
    let x = o.x * 16, y = (o.y === undefined ? 88 : o.y) * 9, h = (o.h || D0[o.t] || 20) * 9, k = 1, a = 1, sy = 1;
    const m = o.vao, e = ease(q / .38), bk = back(q / .36);
    if (m === 'nay') k = bk; else if (m === 'mo') a = clamp(q / .4); else if (m === 'roi') { const z = clamp(q / .34); y -= (1 - z * z) * 620; if (q > .34) sy = 1 - .09 * Math.exp(-(q - .34) * 9) * K((q - .34) * 26); } else if (m === 'moc') { y += (1 - e) * h * .5; k = lerp(.4, 1, bk); } else if (m === 'trai') x -= (1 - e) * 900; else if (m === 'phai') x += (1 - e) * 900; else if (m === 'dap') { k = lerp(2.1, 1, ease(q / .2)); a = clamp(q / .1); }
    if (o.di) { const z = o.di_nhanh ? ease(q / (d - at)) : clamp(q / Math.max(.1, d - at)); x += o.di[0] * 16 * z; const n = o.bac, q1 = n ? (Math.floor(z * n) + ease((z * n % 1) * 2.4)) / n : z; y += o.di[1] * 9 * Math.min(1, q1); }
    if (o.rung) { x += S(t * 47) * o.rung; y += K(t * 53) * o.rung; }
    if (o.lo) y += S(t * 1.9 + (o.seed || 0)) * 9;
    ctx.save(); ctx.globalAlpha *= a * (o.a === undefined ? 1 : o.a); DIM = o.mo === true ? .62 : (o.mo || 0);
    ctx.translate(x, y); if (o.xoay_do) ctx.rotate(o.xoay_do * Math.PI / 180);
    if (o.t === 'nguoi') { const s = h / 400 * k; ctx.scale((o.lat ? -1 : 1) * s, s * sy); nguoi(p, o, t); }
    else if (o.t === 'anh') { const im = imgs[o.src]; if (im) { const w = h * im.width / im.height; ctx.scale(k, k * sy); ctx.drawImage(im, -w / 2, -h, w, h); } }
    else { const D = DO_VAT[o.t]; if (D) { const s = h / D.h * k, lat = o.lat && !['chu', 'so_chay', 'bong_thoai', 'nghi_ngo'].includes(o.t); ctx.scale((lat ? -1 : 1) * s, s * sy); D.ve(p, o, q); } }
    DIM = 0; ctx.restore();
  }
  function may_quay(s, t) {
    const d = s.dai, v = s.toc_do === undefined ? (ngan() ? .049 : .022) : s.toc_do, m = s.may || 'vao', mx = ngan() ? .24 : .2, z = Math.min(mx, v * d); let k = 1, dx = 0, dy = 0;
    if (m === 'vao') k = 1 + Math.min(mx, v * t); else if (m === 'ra') k = 1 + z - Math.min(z, v * t); else if (m === 'trai' || m === 'phai') { k = 1.09; dx = (m === 'trai' ? 1 : -1) * lerp(-60, 60, t / d); } else if (m === 'len' || m === 'xuong') { k = 1.1; dy = (m === 'len' ? 1 : -1) * lerp(-38, 38, t / d); }
    if (s.rung) { const R = s.rung === true ? 7 : s.rung; dx += S(t * 41) * R; dy += K(t * 37) * R; k = Math.max(k, 1.02); }
    return [k, dx, dy];
  }
  function tranh_canh(s, t, them = 1, ox = 0) {       // vẽ một cảnh vào khung tranh
    const T = tile(), [k, dx, dy] = may_quay(s, t), f = s.tam || [50, 80], cy = ngan() ? H * .5 : H / 2 - H * .06;
    ctx.save(); ctx.translate(W / 2 + ox, cy); ctx.scale(T * k * them, T * k * them);
    const fx = ngan() ? 0 : (f[0] * 16 - 800) * (1 - 1 / k), fy = ngan() ? 0 : (f[1] * 9 - 450) * (1 - 1 / k);
    ctx.translate(-800 + dx - fx, -450 + dy - fy);
    ctx.save(); if (ngan()) { ctx.beginPath(); ctx.rect(-400, 0 - dy, 2400, 900); ctx.clip(); }
    ctx.drawImage(nen_canh(s), 0, 0, PW, PH);
    for (const o of s.vat || []) vat(o, t, s.dai);
    if (!s.anh) ctx.drawImage(vig, 0, 0, PW, PH);
    ctx.restore(); ctx.restore();
  }
  function chuyen(i, t) {                             // hiệu ứng chuyển từ cảnh i-1 sang i
    const s = P.canh[i], u = t - s.bat_dau, v = i ? s.chuyen || 'cat' : 'cat', a = P.canh[i - 1];
    const D = { chop: .3, vut: .3, zoom: .34, den: .7, xu: .6, tron: .5, mo: .45, rung: .3, lat: .4 }[v];
    if (!D || u >= D) return tranh_canh(s, u);
    const k = u / D, cu = () => tranh_canh(a, a.dai - .001), hf = ngan() ? W * .29 : H / 2;
    if (v === 'chop') { tranh_canh(s, u); ctx.fillStyle = `rgba(255,246,214,${.95 * (1 - ease(k))})`; vung(); }
    else if (v === 'rung') { ctx.save(); const r = (1 - k) * 15 * W / 1920; ctx.translate(S(u * 95) * r, K(u * 83) * r); tranh_canh(s, u, 1 + .07 * (1 - ease(k))); ctx.restore(); }
    else if (v === 'vut') { const e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; for (let j = 0; j < 4; j++) { ctx.globalAlpha = j ? .32 : 1; const g = j * .035 * S(k * Math.PI); tranh_canh(a, a.dai - .001, 1, -W * clamp(e - g)); tranh_canh(s, u, 1, W * (1 - clamp(e - g))); } ctx.globalAlpha = 1; }
    else if (v === 'zoom') { if (k < .5) tranh_canh(a, a.dai - .001, 1 + 1.6 * Math.pow(k * 2, 2)); else { tranh_canh(s, u, 1 + .5 * (1 - ease((k - .5) * 2))); ctx.fillStyle = `rgba(255,246,214,${.5 * (1 - (k - .5) * 2)})`; vung(); } }
    else if (v === 'den') { k < .5 ? cu() : tranh_canh(s, u); ctx.fillStyle = `rgba(0,0,0,${1 - Math.abs(k - .5) * 2})`; ctx.fillRect(0, 0, W, H); }
    else if (v === 'mo') { cu(); ctx.globalAlpha = k; tranh_canh(s, u); ctx.globalAlpha = 1; }
    else if (v === 'tron') { cu(); ctx.save(); ctx.beginPath(); ctx.arc(W / 2, H / 2, ease(k) * Math.hypot(W / 2, hf) * 1.1, 0, TAU); ctx.clip(); tranh_canh(s, u); ctx.restore(); }
    else if (v === 'lat') { const e = ease(k); cu(); ctx.save(); ctx.beginPath(); ctx.moveTo(W, 0); ctx.lineTo(W - W * 1.35 * e, 0); ctx.lineTo(W - W * 1.35 * e + H * .2, H); ctx.lineTo(W + H * .2, H); ctx.clip(); tranh_canh(s, u); ctx.restore(); ctx.strokeStyle = '#ffd65a'; ctx.lineWidth = W * .012; ctx.beginPath(); ctx.moveTo(W - W * 1.35 * e, H / 2 - hf); ctx.lineTo(W - W * 1.35 * e + H * .2 * (ngan() ? .5 : 1), H / 2 + hf); ctx.stroke(); }
    else if (v === 'xu') { const R = hf * 1.02, x = lerp(-R * 1.1, W + R * 1.1, k * k * (3 - 2 * k)); cu(); ctx.save(); ctx.beginPath(); ctx.rect(0, 0, Math.max(0, x), H); ctx.clip(); tranh_canh(s, u); ctx.restore(); ctx.save(); ctx.translate(x, H / 2); ctx.rotate(x / R); p.circ(0, 0, R, V, R * .05); p.circ(0, 0, R * .76, VL, R * .03, VD); p.text('$', 0, R * .05, R * 1.05, VD); ctx.restore(); }
  }
  const vung = () => ngan() ? ctx.fillRect(0, H / 2 - W * .33, W, W * .66) : ctx.fillRect(0, 0, W, H);
  function vua(s, size, max, f) { ctx.font = `800 ${size}px ${f}`; const w = ctx.measureText(s).width; return w > max ? size * max / w : size; }
  function phu_de(t) {
    const c = P.phu_de.find(q => t >= q.a && t < q.b); if (!c) return;
    if (ngan()) { const u = W / 720, z = vua(c.s, 31 * u, W * .92, 'BVN'); p.text(c.s, W / 2, H * .5 + 262 * u, z, LIME, { lw: 6 * u, ink: '#000000' }); }
    else { const u = H / 1080, z = vua(c.s, 54 * u, W * .8, 'BVN'); p.text(c.s, W / 2, 1016 * u, z, LIME, { lw: 8 * u, ink: '#000000' }); }
  }
  function chu_khung(t) {
    if (ngan()) {
      const u = W / 720, [a, b] = P.tieu_de, k = 1;
      ctx.save(); ctx.translate(W / 2, 252 * u); ctx.scale(k, k);
      const za = vua(a, 66 * u, W * .92, 'BVN'), zb = vua(b || '', 66 * u, W * .9, 'BVN');
      p.text(a, 0, -52 * u, za, LIME, { sp: u }); if (b) p.text(b, 0, 50 * u, zb, '#c8141c', { lw: 15 * u, ink: '#e9e6e0', sp: u });
      ctx.restore();
      if (P.kenh) { ctx.globalAlpha = .42; p.text(P.kenh, W / 2, H * .5 + 478 * u, 19 * u, LIME, { f: 'Baloo', w: 600 }); ctx.globalAlpha = 1; }
    } else {
      const u = H / 1080;
      if (P.kenh) { ctx.globalAlpha = .55; p.text(P.kenh, W - 48 * u, 54 * u, 27 * u, '#ffffff', { al: 'right', f: 'Baloo', w: 700 }); ctx.globalAlpha = 1; }
      for (const c of P.the_chuong) {                 // thẻ chương: chiếm góc trái trên
        const q = t - c.a; if (q < 0 || q > c.dai) continue; const e = ease(q / .4) * (1 - ease((q - c.dai + .35) / .35));
        ctx.save(); ctx.globalAlpha = clamp(e); ctx.translate((70 - (1 - e) * 120) * u, 96 * u);
        p.box(0, 0, 10 * u, 124 * u, 4 * u, '#c8141c', 0); p.text(c.nho, 34 * u, 24 * u, 38 * u, LIME, { al: 'left', lw: 9 * u }); p.text(c.lon, 34 * u, 86 * u, vua(c.lon, 60 * u, W * .8, 'BVN'), '#ffffff', { al: 'left', lw: 12 * u }); ctx.restore();
      }
      const h = P.the_mo; if (h && t >= h.a && t < h.a + h.dai) { const q = t - h.a, e = ease(q / .3) * (1 - ease((q - h.dai + .3) / .3)), k = back(q / .4); ctx.save(); ctx.globalAlpha = clamp(e); ctx.fillStyle = 'rgba(3,5,9,.62)'; ctx.fillRect(0, 0, W, H); ctx.translate(W / 2, H * .46); ctx.scale(k, k); const [a, b] = P.tieu_de; p.text(a, 0, -78 * u, vua(a, 128 * u, W * .86, 'BVN'), LIME, { lw: 16 * u }); if (b) p.text(b, 0, 78 * u, vua(b, 128 * u, W * .84, 'BVN'), '#c8141c', { lw: 26 * u, ink: '#e9e6e0' }); ctx.restore(); }
    }
  }
  function draw(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; DIM = 0;
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
    let i = P.canh.length - 1; while (i > 0 && t < P.canh[i].bat_dau) i--;
    chuyen(i, t); if (!ngan()) { ctx.fillStyle = '#000'; ctx.fillRect(0, H * .884, W, H * .116); } chu_khung(t); phu_de(t);
    const het = P.dai - t; if (het < .8) { ctx.fillStyle = `rgba(0,0,0,${clamp(1 - het / .8)})`; ctx.fillRect(0, 0, W, H); }
  }
  const shot = (t, q = .86) => { draw(t); return cv.toDataURL('image/jpeg', q).split(',')[1]; };
  async function encode(f0, f1, fps, bitrate) {       // nén H.264 ngay trong trình duyệt
    let err = null, tong = 0; const b64 = u => { let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };
    const gui = []; const enc = new VideoEncoder({ output: c => { const u = new Uint8Array(c.byteLength); c.copyTo(u); tong += u.length; gui.push(window.nhanKhung(b64(u))); }, error: e => err = e });
    const cfg = { codec: 'avc1.640032', width: W, height: H, bitrate, framerate: fps, avc: { format: 'annexb' }, latencyMode: 'quality', bitrateMode: 'variable', hardwareAcceleration: 'no-preference' };
    const ok = await VideoEncoder.isConfigSupported(cfg); if (!ok.supported) throw new Error('Trình duyệt không nén được H.264');
    enc.configure(cfg);
    for (let f = f0; f < f1; f++) { if (err) throw err; draw(f / fps); const v = new VideoFrame(cv, { timestamp: Math.round((f - f0) * 1e6 / fps), duration: Math.round(1e6 / fps) }); enc.encode(v, { keyFrame: (f - f0) % (fps * 4) === 0 }); v.close(); if (enc.encodeQueueSize > 6) await new Promise(r => enc.addEventListener('dequeue', r, { once: true })); if (f % 30 === 0) window.baoTienDo(f - f0); }
    await enc.flush(); enc.close(); if (err) throw err; await Promise.all(gui); return tong;
  }
  const kho = () => ({ do_vat: Object.keys(DO_VAT), boi_canh: Object.keys(BOI_CANH), dang: Object.keys(DANG), fx: Object.keys(FX) });
  return { load, draw, shot, encode, kho };
})();
