/* Paper-collage stage: deterministic player. Stage.load(plan) builds the DOM once,
   Stage.seek(t) sets every moving value for time t (seconds). No timers, no CSS animation:
   the same t always gives the same picture, so frames can be captured in any order. */
(function () {
  'use strict';
  const S = (window.Stage = {});
  let P = null, W = 1280, H = 720, U = 12.8, root = null, scenes = [], chapEl = null, zipEl = null, swEl = null;

  // ---------------------------------------------------------------- helpers
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const easeOut = t => 1 - Math.pow(1 - t, 3);
  const easeIO = t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const back = t => { const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
  function hash(s) { let h = 2166136261; s = String(s); for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  function el(tag, cls, html) { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }

  /* Torn-paper outline as a CSS polygon. `rough` = long cut edges (px), `tear` = ragged short ends (px). */
  function torn(w, h, seed, rough, tear, inset) {
    const r = rng(seed), pts = [], k = inset || 0;
    const stepX = Math.max(9, w / 40), stepY = Math.max(5, h / 9);
    for (let x = 0; x <= w; x += stepX) pts.push([x, k + r() * rough]);
    pts.push([w, k + r() * rough]);
    for (let y = stepY; y < h; y += stepY) pts.push([w - k - r() * tear, y]);
    for (let x = w; x >= 0; x -= stepX) pts.push([x, h - k - r() * rough]);
    pts.push([0, h - k - r() * rough]);
    for (let y = h - stepY; y > 0; y -= stepY) pts.push([k + r() * tear, y]);
    return 'polygon(' + pts.map(p => p[0].toFixed(1) + 'px ' + p[1].toFixed(1) + 'px').join(',') + ')';
  }

  /* First font of the list that really has every Vietnamese glyph (a missing glyph would
     silently fall back per letter and mix two typefaces inside one word). */
  function pickFont(list, probe) {
    const c = document.createElement('canvas').getContext('2d');
    const width = (font, ch) => { c.font = '80px ' + font; return c.measureText(ch).width; };
    for (const f of list) {
      let ok = true;
      for (const ch of probe) {
        if (width('"' + f + '",monospace', ch) === width('monospace', ch) && width('"' + f + '",serif', ch) === width('serif', ch)) { ok = false; break; }
      }
      if (ok) return f;
    }
    return null;
  }

  /* Upper-case for labels; a "đ" right after a digit is the currency sign and stays small (5.000đ). */
  const up = s => String(s == null ? '' : s).toLocaleUpperCase('vi').replace(/(\d)\s?Đ(?![\p{L}])/gu, '$1đ');
  /* Wide system fonts (Segoe UI Black…) are squeezed sideways to the condensed poster look. */
  let SQ = 1;
  function setText(it, tx) {
    const n = it._txt; if (!n || n.textContent === tx) return;
    n.textContent = tx;
    if (SQ < 1) n.style.marginRight = (-(1 - SQ) * n.offsetWidth).toFixed(1) + 'px';
  }
  function textNode(it, tx) {
    const n = el('span', 'sq'); n.textContent = tx; it._txt = n; it._full = tx;
    if (SQ < 1 && it.font !== 'plain' && it.font !== 'mono') { n.style.display = 'inline-block'; n.style.transformOrigin = '0 50%'; n.style.transform = `scaleX(${SQ})`; }
    else n.style.display = 'inline-block';
    return n;
  }
  const squeeze = it => { const n = it._txt; if (n && SQ < 1 && n.style.transform) n.style.marginRight = (-(1 - SQ) * n.offsetWidth).toFixed(1) + 'px'; };

  // ---------------------------------------------------------------- built-in props (code-drawn, no image files)
  const SIZE = { xs: 1.6, s: 2.8, m: 4.2, l: 6.5, xl: 10, xxl: 15 };
  const fs = v => (typeof v === 'number' ? v : SIZE[v] || SIZE.m) * U;

  function ticketSVG(it) {
    const num = esc(it.number || it.text || '000000'), c1 = it.color || '#c8232b', c2 = it.color2 || '#3f8a4f', uid = 't' + hash(num + (it.title || ''));
    const title = esc(it.title || '');
    const orn = [];
    for (let i = 0; i < 12; i++) orn.push(`<circle cx="${46 + i * 28}" cy="26" r="3.2" fill="${c1}"/><circle cx="${46 + i * 28}" cy="164" r="3.2" fill="${c1}"/>`);
    const rays = [];
    for (let i = 0; i < 16; i++) { const a = i * Math.PI / 8; rays.push(`<line x1="${88 + Math.cos(a) * 20}" y1="${95 + Math.sin(a) * 20}" x2="${88 + Math.cos(a) * 34}" y2="${95 + Math.sin(a) * 34}" stroke="${c1}" stroke-width="3"/>`); }
    return `<svg viewBox="0 0 400 190" width="100%" style="display:block"><defs><pattern id="${uid}" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="${c2}"/><rect width="3" height="8" fill="#f3e9d0" opacity=".55"/></pattern></defs>
<rect x="0" y="0" width="400" height="190" fill="#f1e6c8"/>
<rect x="9" y="9" width="382" height="172" fill="none" stroke="${c1}" stroke-width="9"/>
<rect x="20" y="20" width="360" height="150" fill="none" stroke="${c1}" stroke-width="2"/>
${orn.join('')}
<rect x="34" y="38" width="332" height="16" fill="url(#${uid})"/><rect x="34" y="136" width="332" height="16" fill="url(#${uid})"/>
<circle cx="88" cy="95" r="15" fill="${c1}"/><circle cx="88" cy="95" r="7" fill="#f1e6c8"/>${rays.join('')}
<rect x="140" y="62" width="222" height="66" fill="#f7efd9"/>
<text x="251" y="${title ? 104 : 112}" text-anchor="middle" font-family="Courier New, monospace" font-weight="700" font-size="${num.length > 7 ? 38 : 50}" fill="#1a1917" letter-spacing="3">${num}</text>
${title ? `<text x="251" y="124" text-anchor="middle" font-family="Arial, sans-serif" font-weight="700" font-size="13" fill="${c1}" letter-spacing="2">${title}</text>` : ''}
</svg>`;
  }

  function clockSVG(it) {
    const m = /(\d{1,2})[:.h](\d{2})/.exec(it.time || '08:12') || [0, 8, 12], hh = +m[1] % 12, mm = +m[2];
    const ha = (hh + mm / 60) * 30 - 90, ma = mm * 6 - 90, ticks = [];
    for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6, r1 = i % 3 ? 80 : 74; ticks.push(`<line x1="${100 + Math.cos(a) * r1}" y1="${100 + Math.sin(a) * r1}" x2="${100 + Math.cos(a) * 88}" y2="${100 + Math.sin(a) * 88}" stroke="#1a1917" stroke-width="${i % 3 ? 3 : 6}"/>`); }
    const hand = (ang, len, w, col) => `<line x1="100" y1="100" x2="${100 + Math.cos(ang * Math.PI / 180) * len}" y2="${100 + Math.sin(ang * Math.PI / 180) * len}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`;
    return `<svg viewBox="0 0 200 200" width="100%" style="display:block"><circle cx="100" cy="100" r="98" fill="#2b2926"/><circle cx="100" cy="100" r="90" fill="#efe5cc"/>${ticks.join('')}${hand(ha, 46, 8, '#1a1917')}${hand(ma, 68, 5, '#1a1917')}${hand(ma + 140, 72, 2, '#b5161c')}<circle cx="100" cy="100" r="6" fill="#b5161c"/></svg>`;
  }

  function arrowSVG(it) {
    const col = { yellow: '#f3ba17', red: '#b5161c', cream: '#f3e9d0', black: '#151412' }[it.color || 'yellow'] || it.color;
    return `<svg viewBox="0 0 200 110" width="100%" style="display:block"><path d="M4 38 L118 34 L114 6 L196 56 L116 106 L119 76 L6 74 Z" fill="${col}"/></svg>`;
  }

  /* Stand-in person when there is no photo cut-out: a halftone paper bust. */
  function figureSVG(it) {
    const uid = 'f' + hash(JSON.stringify(it)), skin = '#cbc3b3', dark = '#262523';
    const shirt = it.shirt === 'dark' ? '#4a4944' : it.shirt === 'pattern' ? '#5f7f63' : '#ded6c4';
    const hair = it.hair || 'short', mood = it.mood || 'smile';
    const hairBack = hair === 'long' ? `<path d="M78 120 C60 30 240 30 222 120 C232 190 236 232 250 262 L50 262 C64 232 68 190 78 120Z" fill="${dark}"/>` : '';
    const hairTop = hair === 'bald' ? '' : `<path d="M84 116 C74 46 118 24 152 26 C198 26 228 56 216 118 C208 90 190 76 150 74 C114 74 94 90 84 116Z" fill="${dark}"/>` + (hair === 'bun' ? `<circle cx="150" cy="24" r="24" fill="${dark}"/>` : '');
    const mouth = { smile: `<path d="M124 158 Q150 184 176 158 Q150 170 124 158Z" fill="#fbf6e8" stroke="${dark}" stroke-width="3"/>`,
      wow: `<ellipse cx="150" cy="164" rx="12" ry="16" fill="${dark}"/>`, sad: `<path d="M128 170 Q150 154 172 170" fill="none" stroke="${dark}" stroke-width="5" stroke-linecap="round"/>`,
      neutral: `<path d="M130 164 L170 164" stroke="${dark}" stroke-width="5" stroke-linecap="round"/>` }[mood] || '';
    const brows = mood === 'sad' ? `<path d="M110 104 L138 98 M162 98 L190 104" stroke="${dark}" stroke-width="5" stroke-linecap="round"/>` : mood === 'wow' ? `<path d="M110 92 Q124 82 138 92 M162 92 Q176 82 190 92" fill="none" stroke="${dark}" stroke-width="5" stroke-linecap="round"/>` : `<path d="M110 100 Q124 92 138 100 M162 100 Q176 92 190 100" fill="none" stroke="${dark}" stroke-width="5" stroke-linecap="round"/>`;
    const glasses = it.glasses ? `<g fill="none" stroke="${dark}" stroke-width="4"><circle cx="124" cy="122" r="19"/><circle cx="176" cy="122" r="19"/><path d="M143 120 L157 120 M105 118 L90 112 M195 118 L210 112"/></g>` : '';
    const pat = it.shirt === 'pattern' ? `<g fill="#2f4a36" opacity=".8"><path d="M60 290 l18 -14 l6 20z M120 262 l20 -8 l2 22z M196 268 l18 12 l-22 8z M236 300 l16 -12 l4 22z M92 318 l20 -6 l-4 20z M170 312 l18 -10 l4 22z"/></g>` : '';
    return `<svg viewBox="0 0 300 340" width="100%" style="display:block;transform:scaleX(${it.flip ? -1 : 1})"><defs><pattern id="${uid}" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="3" cy="3" r="1.35" fill="#000"/></pattern><clipPath id="${uid}c"><path d="M22 340 C22 252 72 228 112 216 L188 216 C228 228 278 252 278 340Z"/><rect x="124" y="170" width="52" height="60"/><ellipse cx="150" cy="118" rx="64" ry="78"/></clipPath></defs>
${hairBack}<path d="M22 340 C22 252 72 228 112 216 L188 216 C228 228 278 252 278 340Z" fill="${shirt}"/>${pat}
<path d="M112 216 L150 262 L188 216 L176 206 L150 232 L124 206Z" fill="#f4eede" stroke="${dark}" stroke-width="2"/>
<rect x="126" y="176" width="48" height="48" fill="#b3ab9b"/><ellipse cx="86" cy="124" rx="10" ry="16" fill="${skin}"/><ellipse cx="214" cy="124" rx="10" ry="16" fill="${skin}"/>
<ellipse cx="150" cy="118" rx="64" ry="78" fill="${skin}"/>${hairTop}
<ellipse cx="124" cy="122" rx="6" ry="${mood === 'smile' ? 4 : 7}" fill="${dark}"/><ellipse cx="176" cy="122" rx="6" ry="${mood === 'smile' ? 4 : 7}" fill="${dark}"/>${brows}
<path d="M150 128 L143 148 L154 150" fill="none" stroke="#8d8576" stroke-width="4" stroke-linecap="round"/>${mouth}${glasses}
<rect x="0" y="0" width="300" height="340" fill="url(#${uid})" opacity=".2" clip-path="url(#${uid}c)"/></svg>`;
  }

  // ---------------------------------------------------------------- build
  function buildItem(it, parent, sc, seedBase) {
    const type = it.type || 'label';
    const e = el('div', 'it ' + type);
    const seed = hash(seedBase + JSON.stringify([type, it.text, it.src, it.x, it.y]));
    it._seed = seed; it._el = e;
    e.style.left = (it.x == null ? 50 : it.x) + '%';
    e.style.top = (it.y == null ? 50 : it.y) + '%';
    e.style.zIndex = it.z == null ? ({ cutout: 3, figure: 3, phone: 2, paper: 2, photo: 2 }[type] || 5) : it.z;
    parent.appendChild(e);   // attach first: children measure their container, and the computed filter is real
    const cw = parent.clientWidth || W;
    const wpx = it.w != null ? it.w / 100 * cw : null;
    let shadow = true, post = null;

    if (type === 'label') {
      e.classList.add('c-' + (it.color || 'yellow'));
      e.style.fontSize = fs(it.size) + 'px';
      e.innerHTML = '<div class="core"></div><div class="face"></div><span class="txt"></span>';
      e.querySelector('.txt').appendChild(textNode(it, it.raw ? String(it.text || '') : up(it.text)));
      post = () => {
        squeeze(it);
        const w = e.offsetWidth, h = e.offsetHeight, f = fs(it.size);
        if (it.count || it._in === 'type') { e.style.width = w + 'px'; e.querySelector('.txt').style.textAlign = 'center'; }
        e.querySelector('.core').style.clipPath = torn(w, h, seed, f * .03, f * .08, 0);
        e.querySelector('.face').style.clipPath = torn(w, h, seed + 7, f * .05, f * .11, f * .025);
      };
    } else if (type === 'text') {
      e.classList.add('f-' + (it.font || 'heavy'));
      e.style.fontSize = fs(it.size) + 'px';
      e.style.color = { red: 'var(--red)', yellow: 'var(--yellow)', cream: 'var(--cream)', green: 'var(--green)', black: 'var(--ink)' }[it.color || 'black'] || it.color;
      const heavy = it.font !== 'plain' && it.font !== 'mono';
      e.appendChild(textNode(it, heavy && !it.raw ? up(it.text) : String(it.text || '')));
      post = () => { squeeze(it); if (it.count || it._in === 'type') { e.style.width = e.offsetWidth + 'px'; e.style.height = e.offsetHeight + 'px'; e.style.textAlign = it._in === 'type' ? 'left' : 'center'; } };
      shadow = false;
    } else if (type === 'tiles') {
      e.classList.add('c-' + (it.color || 'yellow'));
      e.style.fontSize = fs(it.size || 'l') + 'px';
      const r = rng(seed);
      it._tiles = [...up(it.text)].map((ch, i) => {
        const t = el('span', 'tile'); t.textContent = ch; t.style.transform = `rotate(${(r() * 5 - 2.5).toFixed(2)}deg) translateY(${(r() * 4 - 2).toFixed(1)}px)`;
        t._rot = t.style.transform; e.appendChild(t); return t;
      });
    } else if (type === 'ticket') {
      e.style.width = (wpx || 36 * U) + 'px';
      e.innerHTML = '<div class="tk"></div>';
      const tk = e.firstChild; tk.innerHTML = ticketSVG(it);
      post = () => { tk.style.clipPath = torn(e.offsetWidth, e.offsetHeight, seed, U * .12, U * .3, 0); };
    } else if (type === 'clock') {
      e.style.width = (wpx || 18 * U) + 'px'; e.innerHTML = clockSVG(it); e.classList.add('sticker');
    } else if (type === 'arrow') {
      e.style.width = (wpx || 12 * U) + 'px'; e.innerHTML = arrowSVG(it);
    } else if (type === 'figure') {
      e.style.width = (wpx || 26 * U) + 'px'; e.innerHTML = figureSVG(it); e.classList.add('sticker');
    } else if (type === 'emoji') {
      e.classList.add('print'); e.style.fontSize = (wpx || 14 * U) * .78 + 'px'; e.textContent = it.char || it.text || '⭐'; shadow = false;
    } else if (type === 'cutout' || type === 'photo') {
      const src = P.assets && P.assets[it.src];
      e.style.width = (wpx || 30 * U) + 'px';
      if (!src) { e.innerHTML = `<div class="missing" style="font-size:${U * 1.3}px">thiếu ảnh<br>${esc(it.src || '?')}</div>`; (S.missing = S.missing || []).push(it.src); }
      else if (type === 'photo') {
        const ar = it.ratio || 1.25; e.style.height = (wpx || 30 * U) / ar + 'px';
        e.innerHTML = `<div class="frame"></div><img src="${esc(src.url)}">`;
        post = () => { e.querySelector('.frame').style.clipPath = torn(e.offsetWidth, e.offsetHeight, seed, U * .1, U * .22, 0); };
      } else {
        e.innerHTML = `<img src="${esc(src.url)}" style="transform:scaleX(${it.flip ? -1 : 1})">`;
        if (src.outline === false || it.outline) e.classList.add('sticker');
      }
    } else if (type === 'phone') {
      const w = wpx || 30 * U, h = it.h != null ? it.h / 100 * (parent.clientHeight || H) : w * 2.05;
      e.style.width = w + 'px'; e.style.height = h + 'px';
      e.innerHTML = '<div class="btn"></div><div class="screen"><div class="notch"></div></div>';
      it._kids = (it.items || []).map((k, i) => buildItem(k, e.querySelector('.screen'), sc, seedBase + 'p' + i));
    } else if (type === 'paper') {
      const w = wpx || 30 * U, h = it.h != null ? it.h / 100 * (parent.clientHeight || H) : w * 1.25;
      e.style.width = w + 'px'; e.style.height = h + 'px';
      const col = { cream: '#f3e9d0', yellow: '#f3ba17', red: '#b5161c', black: '#151412', white: '#fbf6e8' }[it.color || 'cream'] || it.color;
      e.innerHTML = `<div class="core"></div><div class="sheet" style="background:${col}"></div><div class="inner"></div>`;
      post = () => {
        e.querySelector('.core').style.clipPath = torn(w, h, seed, U * .1, U * .25, 0);
        e.querySelector('.sheet').style.clipPath = torn(w, h, seed + 3, U * .14, U * .3, U * .08);
      };
      it._kids = (it.items || []).map((k, i) => buildItem(k, e.querySelector('.inner'), sc, seedBase + 'q' + i));
    }
    if (shadow && it.shadow !== false) e.classList.add('shadow');
    e._base = getComputedStyle(e).filter;
    if (it._kids) e._kidsParent = true;
    if (it.count && it._txt) { const c = it.count; it._txt.textContent = (c.prefix || '') + Number(c.to).toLocaleString('vi-VN') + (c.suffix || ''); }
    it._post = post;
    it._rot = it.rot != null ? it.rot : (type === 'label' || type === 'tiles' || type === 'ticket' || type === 'paper' || type === 'photo') ? (rng(seed + 11)() * 5 - 2.5) : 0;
    it._in = it.in || ({ label: 'slam', tiles: 'pop', text: 'pop', emoji: 'pop', arrow: 'left', clock: 'pop' }[type]) || (((it.x == null ? 50 : it.x) < 50) ? 'left' : 'right');
    it._ind = it.inDur || ({ slam: .2, pop: .3, fade: .35, type: Math.max(.3, String(it.text || '').length * .045), none: 0 }[it._in]) || .42;
    return it;
  }

  function buildScene(sc, i) {
    const e = el('div', 'scene'); e.style.zIndex = i + 1; root.appendChild(e);   // stays laid out until Stage.load has measured everything
    const cam = el('div', 'cam'), bg = el('div', 'bg');
    const b = sc.bg || 'paper';
    if (typeof b === 'object' && b.photo && P.assets && P.assets[b.photo]) {
      bg.style.backgroundImage = `url("${P.assets[b.photo].url}")`; bg.classList.add('tint-' + (b.tint || 'warm')); sc._photo = true;
      if (b.pos) bg.style.backgroundPosition = b.pos;
    } else {
      bg.classList.add('paper');
      const name = typeof b === 'string' ? b : (b.color || 'paper');
      const col = { paper: null, green: null, red: ['#a8161b', '#8d1014'], yellow: ['#f0b616', '#d99e0c'], cream: ['#efe4c8', '#ddd0ae'], black: ['#1b1a18', '#0d0d0c'] }[name];
      if (col) { bg.style.setProperty('--bgc', col[0]); bg.style.setProperty('--bgd', col[1]); }
      else if (name && name[0] === '#') { bg.style.setProperty('--bgc', name); bg.style.setProperty('--bgd', name); }
      if (typeof b === 'object' && b.photo) (S.missing = S.missing || []).push(b.photo);
    }
    cam.appendChild(bg);
    if (!sc._photo && sc.decor !== false) {
      cam.appendChild(el('div', 'decor dots'));
      const scr = el('div', 'decor scrap shadow', `<div style="position:absolute;inset:0;background:#e9dfc6;clip-path:${torn(22 * U, 9 * U, 99 + i % 3, U * .9, U * .5, 0)}"></div><div style="position:absolute;inset:${U * .5}px;background:repeating-linear-gradient(60deg,#3a3936 0 2px,#cfc6ad 2px 7px);opacity:.55;clip-path:${torn(21 * U, 8 * U, 5, U * .8, U * .5, 0)}"></div>`);
      scr.style.transform = 'rotate(-14deg)'; cam.appendChild(scr);
    }
    e.appendChild(cam);
    sc._el = e; sc._cam = cam; sc._bg = bg;
    sc.items = (sc.items || []).map((it, k) => buildItem(it, cam, sc, sc.id + ':' + k));
    sc._hits = [];
    const walk = its => its.forEach(it => { if (it._in === 'slam' && (fs(it.size) >= 6 * U || it.shake)) sc._hits.push(it.at || 0); if (it._kids) walk(it._kids); });
    walk(sc.items);
    return sc;
  }

  S.load = async function (plan) {
    P = plan; W = plan.width || 1280; H = plan.height || 720; U = W / 100 * (H > W ? 1.4 : 1); S.missing = [];   // portrait: bigger type on a narrow frame
    root = document.getElementById('stage'); root.innerHTML = '';
    root.style.width = W + 'px'; root.style.height = H + 'px';
    const st = document.documentElement.style, th = plan.theme || {};
    st.setProperty('--u', U + 'px');
    for (const k of ['bg', 'bg2', 'red', 'yellow', 'cream', 'ink', 'green']) if (th[k]) st.setProperty('--' + k, th[k]);
    st.setProperty('--grain', `url("${plan.grain || 'tex/paper.jpg'}")`);
    const probe = 'ẮẰẶẤẦẬĐÊẾỀỆÔỐỒỘƠỚỜỢƯỨỪỰỶỸỴÃÕŨĨẺỎỦỈđ';
    const WIDE = { 'Segoe UI Black': .8, 'Arial Black': .76, 'Arial': .9, 'Tahoma': .86, 'Verdana': .8 };   // squeeze factor for wide faces
    const fonts = (th.fonts || []).concat(['Anton', 'UTM Impact', 'League Gothic', 'Bebas Neue', 'Oswald', 'Impact', 'Franklin Gothic Heavy', 'Arial Black', 'Segoe UI Black', 'Arial']);
    S.font = pickFont(fonts, probe) || 'Arial';
    SQ = th.squeeze || WIDE[S.font] || 1;
    st.setProperty('--heavy', `"${S.font}", "Segoe UI Black", "Arial Black", sans-serif`);
    st.setProperty('--heavyw', S.font === 'Arial' || S.font === 'Oswald' ? '700' : '400');
    // one shared SVG filter: paper-sticker outline for code-drawn props, emoji and un-outlined PNGs
    const r = Math.round(U * .55);
    root.appendChild(el('div', '', `<svg width="0" height="0" style="position:absolute"><defs><filter id="fx-sticker" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB"><feMorphology in="SourceAlpha" operator="dilate" radius="${r}" result="d"/><feGaussianBlur in="d" stdDeviation="${r * .35}" result="b"/><feComponentTransfer in="b" result="s"><feFuncA type="discrete" tableValues="0 0 1 1 1 1"/></feComponentTransfer><feFlood flood-color="#fbf6e8"/><feComposite in2="s" operator="in" result="o"/><feOffset in="s" dx="${U * .22}" dy="${U * .3}" result="sh"/><feFlood flood-color="#000" flood-opacity=".36"/><feComposite in2="sh" operator="in" result="shc"/><feMerge><feMergeNode in="shc"/><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs></svg>`));
    scenes = plan.scenes.map(buildScene);
    swEl = el('div'); swEl.id = 'swiper'; swEl.style.display = 'block'; root.appendChild(swEl);
    chapEl = el('div', '', ''); chapEl.id = 'chap'; chapEl.style.display = 'none'; root.appendChild(chapEl);
    zipEl = el('div'); zipEl.id = 'zip'; root.appendChild(zipEl);
    const vig = el('div'); vig.id = 'vig'; root.appendChild(vig);
    const gr = el('div'); gr.id = 'grain'; root.appendChild(gr);
    // swipe transitions carry one prop across the frame
    scenes.forEach((sc, i) => {
      if (sc.enter !== 'swipe') return;
      const w = sc.wipe || { type: 'ticket', number: '' };
      const it = typeof w === 'string' ? (P.assets && P.assets[w] ? { type: 'cutout', src: w } : { type: 'ticket', number: w }) : Object.assign({}, w);
      it.x = 0; it.y = 0; it.w = it.w || 150; it.at = 0;
      const holder = el('div'); holder.style.cssText = `position:absolute;left:0;top:0;width:${W}px;height:${H}px`;
      swEl.appendChild(holder); buildItem(it, holder, sc, 'wipe' + i); sc._wipe = holder; sc._wipeIt = it;
    });
    await document.fonts.ready;
    await Promise.all([...root.querySelectorAll('img')].map(im => (im.decode ? im.decode().catch(() => { }) : null)));
    // measure with every scene laid out, then hide again
    scenes.forEach(sc => { sc._el.style.display = 'block'; });
    swEl.style.display = 'block'; scenes.forEach(sc => { if (sc._wipe) sc._wipe.style.display = 'block'; });
    const post = its => its.forEach(it => { if (it._post) it._post(); if (it._kids) post(it._kids); });
    scenes.forEach(sc => { post(sc.items); if (sc._wipeIt) post([sc._wipeIt]); });
    scenes.forEach(sc => { sc._el.style.display = 'none'; if (sc._wipe) sc._wipe.style.display = 'none'; });
    swEl.style.display = 'none';
    S.duration = plan.duration; S.ready = true;
    S.seek(0);
    return { font: S.font, missing: [...new Set(S.missing)] };
  };

  // ---------------------------------------------------------------- per-frame
  function enter(kind, p, it) {
    const o = { dx: 0, dy: 0, s: 1, r: 0, a: 1, blur: 0 };
    if (p >= 1 || kind === 'none') return o;
    const far = W * .75;
    if (kind === 'slam') { const e = easeOut(p); o.s = 1 + (1 - e) * 1.1; o.a = clamp(p * 4); o.blur = (1 - e) * U * .55; o.r = (1 - e) * -5; }
    else if (kind === 'pop') { o.s = Math.max(0, back(p)); o.a = clamp(p * 5); }
    else if (kind === 'fade') { o.a = easeOut(p); o.dy = (1 - easeOut(p)) * U * 1.2; }
    else if (kind === 'type') { o.type = p; }
    else if (kind === 'drop') { const e = back(p); o.dy = -(1 - e) * H * .8; o.r = (1 - e) * 10; o.blur = (1 - p) * U * .3; }
    else { const e = back(clamp(p)), d = (1 - e); o.blur = (1 - p) * (1 - p) * U * .6;
      if (kind === 'left') { o.dx = -d * far; o.r = -d * 9; } else if (kind === 'right') { o.dx = d * far; o.r = d * 9; }
      else if (kind === 'up') { o.dy = d * H * .8; o.r = d * 6; } else if (kind === 'down') { o.dy = -d * H * .8; o.r = -d * 6; } }
    return o;
  }

  function place(it, lt, live) {
    const e = it._el, a = lt - (it.at || 0);
    if (a < 0 || (it.out != null && lt >= it.out + .2)) { if (e.style.display !== 'none') e.style.display = 'none'; return; }
    if (e.style.display === 'none' || !e.style.display) e.style.display = it.type === 'tiles' ? 'flex' : 'block';
    const p = it._ind > 0 ? clamp(a / it._ind) : 1, o = enter(it._in, p, it);
    const ph = (it._seed % 628) / 100, fl = it.float === false ? 0 : 1;
    let dx = o.dx + Math.sin(lt * .8 + ph) * U * .14 * fl, dy = o.dy + Math.cos(lt * .65 + ph * 1.7) * U * .14 * fl;
    let rot = it._rot + o.r + Math.sin(lt * .55 + ph * 2.3) * .45 * fl, s = o.s * (it.scale || 1), al = o.a;
    if (it.grow) s *= 1 + it.grow * clamp(a / Math.max(.1, live - (it.at || 0)));   // slow push-in on one prop
    if (it.out != null && lt > it.out) { const q = (lt - it.out) / .2; s *= 1 - .35 * q; al *= 1 - q; }
    e.style.transform = `translate(-50%,-50%) translate(${dx.toFixed(2)}px,${dy.toFixed(2)}px) rotate(${rot.toFixed(3)}deg) scale(${s.toFixed(4)})`;
    e.style.opacity = al >= 1 ? '' : al.toFixed(3);
    const fb = o.blur > .2 ? `blur(${o.blur.toFixed(1)}px) ` : '';
    if (fb !== (e._fb || '')) { e.style.filter = fb ? fb + (e._base && e._base !== 'none' ? e._base : '') : ''; e._fb = fb; }
    if (it.type === 'tiles') it._tiles.forEach((t, i) => { const q = clamp((a - i * .07) / .22); t.style.opacity = q <= 0 ? 0 : 1; t.style.transform = t._rot + ` scale(${q <= 0 ? 0 : back(q).toFixed(3)})`; });
    if (it.count) { const c = it.count, q = easeOut(clamp(a / (c.dur || 1))), v = Math.round(lerp(c.from || 0, c.to, q)); setText(it, (c.prefix || '') + v.toLocaleString('vi-VN') + (c.suffix || '')); }
    else if (it._in === 'type') { const full = it._full || ''; setText(it, p >= 1 ? full : full.slice(0, Math.ceil(full.length * p)) + '▌'); }
    if (it._kids) it._kids.forEach(k => place(k, lt, live));
  }

  function drawScene(sc, lt, dur) {
    const q = clamp(lt / Math.max(dur, .01)), cam = sc.cam || {};
    const z = cam.zoom || [1, sc._photo ? 1.03 : 1.045], pan = cam.pan || [0, 0, 0, 0];
    let ox = lerp(pan[0], pan[2], q) / 100 * W, oy = lerp(pan[1], pan[3], q) / 100 * H;
    for (const h of sc._hits) { const d = lt - h - .16; if (d >= 0 && d < .32) { const amp = Math.pow(1 - d / .32, 2) * U * .5; ox += Math.sin(d * 95) * amp; oy += Math.cos(d * 78) * amp * .7; } }
    sc._cam.style.transform = `translate(${ox.toFixed(2)}px,${oy.toFixed(2)}px) scale(${lerp(z[0], z[1], q).toFixed(4)})`;
    if (sc._photo) { const b = (sc.bg && sc.bg.zoom) || [1.0, 1.07]; sc._bg.style.transform = `scale(${lerp(b[0], b[1], q).toFixed(4)}) translate(${(-ox * .35).toFixed(2)}px,${(-oy * .35).toFixed(2)}px)`; }
    sc.items.forEach(it => place(it, lt, dur));
  }

  function zipPoly(x, seed, band) {
    const r = rng(seed), n = 26, a = [], b = [];
    for (let i = 0; i <= n; i++) { const y = H * i / n, j = (i % 2 ? 1 : -1) * U * 1.5 + r() * U * .8; a.push([x + j, y]); b.push([x + j + band, y]); }
    return [a, b];
  }

  S.seek = function (t) {
    if (!P) return;
    t = clamp(t, 0, P.duration);
    let cur = 0;
    for (let i = 0; i < scenes.length; i++) if (t >= scenes[i].start) cur = i;
    const sc = scenes[cur], lt = t - sc.start, prev = cur > 0 ? scenes[cur - 1] : null;
    const td = prev && sc.enter && sc.enter !== 'cut' ? (sc.td || .42) : 0, inTr = td > 0 && lt < td, p = inTr ? lt / td : 1;
    scenes.forEach((s, i) => { const on = i === cur || (inTr && i === cur - 1); if ((s._el.style.display !== 'none') !== on) s._el.style.display = on ? 'block' : 'none'; if (s._wipe) s._wipe.style.display = 'none'; });
    sc._el.style.clipPath = ''; sc._el.style.transform = ''; sc._el.style.filter = ''; zipEl.style.display = 'none'; swEl.style.display = 'none';
    if (prev) { prev._el.style.transform = ''; prev._el.style.filter = ''; }
    if (inTr) {
      drawScene(prev, t - prev.start, prev.dur);
      if (sc.enter === 'zip') {
        const x = lerp(-U * 6, W + U * 4, easeIO(p)), [a, b] = zipPoly(x, cur * 13 + 1, U * 2.2), pt = q => q.map(v => v[0].toFixed(1) + 'px ' + v[1].toFixed(1) + 'px').join(',');
        sc._el.style.clipPath = `polygon(0px 0px,${pt(a)},0px ${H}px)`;
        zipEl.style.display = 'block'; zipEl.style.clipPath = `polygon(${pt(a)},${pt(b.slice().reverse())})`;
      } else if (sc.enter === 'push') {
        const e = easeIO(p), bl = Math.sin(p * Math.PI) * U * .45;
        prev._el.style.transform = `translateX(${(-e * W).toFixed(1)}px)`; sc._el.style.transform = `translateX(${((1 - e) * W).toFixed(1)}px)`;
        prev._el.style.filter = sc._el.style.filter = bl > .3 ? `blur(${bl.toFixed(1)}px)` : '';
      } else if (sc.enter === 'swipe' && sc._wipe) {
        if (p < .5) sc._el.style.display = 'none'; else prev._el.style.display = 'none';
        swEl.style.display = 'block'; sc._wipe.style.display = 'block';
        const e = easeIO(p), it = sc._wipeIt;
        it._el.style.display = 'block';
        it._el.style.transform = `translate(-50%,-50%) translate(${lerp(-W * .95, W * 1.95, e).toFixed(1)}px,${lerp(H * .9, H * .15, e).toFixed(1)}px) rotate(${lerp(-28, 14, e).toFixed(2)}deg)`;
        it._el.style.filter = `blur(${(Math.sin(p * Math.PI) * U * .5).toFixed(1)}px)`;
      }
    }
    drawScene(sc, lt, sc.dur);
    // chapter chip: slides in at the start of each chapter, leaves after a few seconds
    const ch = (P.chapters || []).filter(c => t >= c.start).pop();
    if (ch && ch.title && t - ch.start < (ch.show || 6)) {
      const a = t - ch.start - .25, hold = (ch.show || 6) - .25;
      if (a > 0) {
        if (chapEl._id !== ch.no) { chapEl.innerHTML = `<span class="no">${esc(ch.label)}</span><span class="ti">${esc(ch.title)}</span>`; chapEl._id = ch.no; }
        chapEl.style.display = 'flex';
        const e = a < .35 ? back(a / .35) : a > hold - .3 ? 1 - easeOut((a - hold + .3) / .3) : 1;
        chapEl.style.transform = `translateX(${((e - 1) * U * 30).toFixed(1)}px)`;
      } else chapEl.style.display = 'none';
    } else chapEl.style.display = 'none';
  };

  /* Where every item rests, in % of the frame, for the layout check (off-frame text, big overlaps). */
  S.layout = function () {
    const out = [];
    scenes.forEach(sc => {
      S.seek(sc.start + sc.dur - .05);
      const cr = sc._cam.getBoundingClientRect();
      const walk = (its, inside) => its.forEach(it => {
        if (it._el.style.display === 'none') return;
        const r = it._el.getBoundingClientRect();
        out.push({ scene: sc.id, type: it.type || 'label', text: it.text || it.src || it.number || '', inside,
          x0: +(r.left / W * 100).toFixed(1), y0: +(r.top / H * 100).toFixed(1), x1: +(r.right / W * 100).toFixed(1), y1: +(r.bottom / H * 100).toFixed(1) });
        if (it._kids) walk(it._kids, it.type);
      });
      walk(sc.items, '');
    });
    return out;
  };
})();
