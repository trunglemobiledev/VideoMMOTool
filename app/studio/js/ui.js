/* VideoMMO Studio — tiny UI toolkit: DOM builder, icons, formatters, toasts, modals. */
(function () {
  'use strict';
  const App = (window.App = window.App || {});

  // ---------------------------------------------------------------- icons (24px grid, stroke)
  const F = 'fill="currentColor" stroke="none"';
  const ICONS = {
    play: `<path ${F} d="M7.5 4.6v14.8a.6.6 0 0 0 .9.5l12-7.4a.6.6 0 0 0 0-1L8.4 4.1a.6.6 0 0 0-.9.5z"/>`,
    pause: `<rect ${F} x="6.5" y="4.5" width="4" height="15" rx="1"/><rect ${F} x="13.5" y="4.5" width="4" height="15" rx="1"/>`,
    stop: `<rect ${F} x="6" y="6" width="12" height="12" rx="2"/>`,
    prev: '<path d="M6 5v14M19 6v12l-9-6z"/>',
    next: '<path d="M18 5v14M5 6v12l9-6z"/>',
    scissors: '<circle cx="6" cy="7" r="2.6"/><circle cx="6" cy="17" r="2.6"/><path d="M8.2 8.6 20 18M8.2 15.4 20 6"/>',
    trash: '<path d="M4 7h16M9.5 7V4.5h5V7M6.5 7l.9 12.5h9.2L17.5 7M10 11v5M14 11v5"/>',
    undo: '<path d="M8 5 4 9l4 4M4 9h10a5 5 0 0 1 0 10h-3"/>',
    redo: '<path d="m16 5 4 4-4 4M20 9H10a5 5 0 0 0 0 10h3"/>',
    zoomIn: '<circle cx="10.5" cy="10.5" r="6"/><path d="m15 15 5 5M8 10.5h5M10.5 8v5"/>',
    zoomOut: '<circle cx="10.5" cy="10.5" r="6"/><path d="m15 15 5 5M8 10.5h5"/>',
    fit: '<path d="M4 8V5.5A1.5 1.5 0 0 1 5.5 4H8M16 4h2.5A1.5 1.5 0 0 1 20 5.5V8M20 16v2.5a1.5 1.5 0 0 1-1.5 1.5H16M8 20H5.5A1.5 1.5 0 0 1 4 18.5V16M8.5 12h7"/>',
    image: '<rect x="3.5" y="5" width="17" height="14" rx="2.2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 17 5-4.5 3.5 3 3-2.5 4.5 4"/>',
    mic: '<rect x="9.5" y="3.5" width="5" height="10.5" rx="2.5"/><path d="M6.5 11.5a5.5 5.5 0 0 0 11 0M12 17v3.5M9 20.5h6"/>',
    music: '<path d="M9 17.5V6l10-2v11.5"/><circle cx="6.8" cy="17.5" r="2.2"/><circle cx="16.8" cy="15.5" r="2.2"/>',
    subtitle: '<rect x="3.5" y="5.5" width="17" height="13" rx="2.2"/><path d="M7 11.5h4M13.5 11.5H17M7 14.8h7"/>',
    film: '<rect x="3.5" y="4.5" width="17" height="15" rx="2.2"/><path d="M8 4.5v15M16 4.5v15M3.5 9.5H8M3.5 14.5H8M16 9.5h4.5M16 14.5h4.5"/>',
    download: '<path d="M12 4v11M7.5 11l4.5 4.5 4.5-4.5M5 19.5h14"/>',
    upload: '<path d="M12 16V5M7.5 9 12 4.5 16.5 9M5 19.5h14"/>',
    export: '<path d="M12 15V4M8 8l4-4 4 4M5 13.5v5A1.5 1.5 0 0 0 6.5 20h11a1.5 1.5 0 0 0 1.5-1.5v-5"/>',
    sliders: '<path d="M4 7h8.5M17.5 7H20M4 17h2.5M11.5 17H20"/><circle cx="15" cy="7" r="2.3"/><circle cx="9" cy="17" r="2.3"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    x: '<path d="m6 6 12 12M18 6 6 18"/>',
    check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    chevR: '<path d="m9 5.5 6.5 6.5L9 18.5"/>',
    chevL: '<path d="M15 5.5 8.5 12l6.5 6.5"/>',
    chevD: '<path d="m5.5 9 6.5 6.5L18.5 9"/>',
    link: '<path d="M10 14a4 4 0 0 0 5.7 0l3-3A4 4 0 0 0 13 5.3l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    eye: '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
    eyeOff: '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><path d="m4 4 16 16"/>',
    volume: '<path d="M4 9.5v5h3.5l4.5 4v-13l-4.5 4zM15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/>',
    volumeX: '<path d="M4 9.5v5h3.5l4.5 4v-13l-4.5 4zM16 9.5l5 5M21 9.5l-5 5"/>',
    sparkle: '<path d="m11 3.5 1.9 5.1 5.1 1.9-5.1 1.9L11 17.5l-1.9-5.1L4 10.5l5.1-1.9zM18.5 15l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z"/>',
    refresh: '<path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3M19.5 4.5v4h-4"/>',
    clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    alert: '<path d="M12 4 2.8 19.5h18.4zM12 10v4.5M12 17.1v.4"/>',
    info: '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5M12 7.6v.4"/>',
    help: '<circle cx="12" cy="12" r="8.5"/><path d="M9.6 9.6a2.5 2.5 0 1 1 3.6 2.2c-.8.5-1.2 1-1.2 1.9M12 16.8v.3"/>',
    lock: '<rect x="5.5" y="10.5" width="13" height="9.5" rx="2.2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
    unlock: '<rect x="5.5" y="10.5" width="13" height="9.5" rx="2.2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 6.8-1.2"/>',
    merge: '<path d="M8 6H5v12h3M16 6h3v12h-3M9 12h6M12.5 9.5 15 12l-2.5 2.5M11.5 9.5 9 12l2.5 2.5"/>',
    home: '<path d="m4 11 8-7 8 7M6 9.5V20h12V9.5M10 20v-5.5h4V20"/>',
    layers: '<path d="M12 4 3.5 8.5 12 13l8.5-4.5zM3.5 13 12 17.5 20.5 13"/>',
    brush: '<path d="m4 20 1.2-5.2L15.5 4.5a2.1 2.1 0 0 1 3 0l1 1a2.1 2.1 0 0 1 0 3L9.2 18.8zM13.5 6.5l4 4"/>',
    keyboard: '<rect x="2.5" y="6" width="19" height="12" rx="2.2"/><path d="M6 10h1M10 10h1M14 10h1M17.5 10h.5M7 14h10"/>',
    external: '<path d="M13 4.5h6.5V11M19.5 4.5 11 13M17 14v5.5H4.5V7H10"/>',
    list: '<path d="M8.5 6.5H20M8.5 12H20M8.5 17.5H20M4 6.5h.6M4 12h.6M4 17.5h.6"/>',
    grid: '<rect x="4" y="4" width="6.5" height="6.5" rx="1.4"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.4"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.4"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.4"/>',
    arrowR: '<path d="M4.5 12h15M14 6.5l5.5 5.5-5.5 5.5"/>',
    arrowL: '<path d="M19.5 12h-15M10 6.5 4.5 12l5.5 5.5"/>',
    expand: '<path d="M9 4.5H4.5V9M15 4.5h4.5V9M9 19.5H4.5V15M15 19.5h4.5V15"/>',
    shrink: '<path d="M4.5 9H9V4.5M19.5 9H15V4.5M4.5 15H9v4.5M19.5 15H15v4.5"/>',
    square: '<rect x="5.5" y="5.5" width="13" height="13" rx="2.2"/>',
    video: '<rect x="2.5" y="5.5" width="19" height="13" rx="3.5"/><path d="M10 9.2v5.6l5-2.8z"/>',
    user: '<circle cx="12" cy="8" r="3.6"/><path d="M5 20a7 7 0 0 1 14 0"/>',
    shuffle: '<path d="M4 7h3c5 0 4.5 10 9.500 10H20M4 17h3c1.300 0 2.300-.7 3.100-1.700M20 7h-3.500c-1.300 0-2.300.7-3.100 1.700M17.500 4.500 20 7l-2.500 2.500M17.500 14.500 20 17l-2.500 2.500"/>',
    wave: '<path d="M4 10v4M8 7v10M12 4v16M16 8v8M20 10.5v3"/>',
    file: '<path d="M6.500 3.500h8l4 4V20a.5.5 0 0 1-.5.5H6.500A.5.5 0 0 1 6 20V4a.5.5 0 0 1 .5-.5zM14 3.500V8h4.500M9 12.500h6M9 16h6"/>',
    copy: '<rect x="8.500" y="8.500" width="11" height="11" rx="2"/><path d="M15.500 8.500V6a1.500 1.500 0 0 0-1.500-1.500H6A1.500 1.500 0 0 0 4.500 6v8A1.500 1.500 0 0 0 6 15.500h2.500"/>',
    compare: '<rect x="3.500" y="5.500" width="17" height="13" rx="2.200"/><path d="M12 3.500v17"/>',
    more: `<circle ${F} cx="5.500" cy="12" r="1.600"/><circle ${F} cx="12" cy="12" r="1.600"/><circle ${F} cx="18.500" cy="12" r="1.600"/>`,
    folder: '<path d="M3.500 7v11A1.500 1.500 0 0 0 5 19.500h14a1.500 1.500 0 0 0 1.500-1.500V9.500A1.500 1.500 0 0 0 19 8h-7l-2-2.500H5A1.500 1.500 0 0 0 3.500 7z"/>',
    magnet: '<path d="M6 4.500v7a6 6 0 0 0 12 0v-7h-4v7a2 2 0 0 1-4 0v-7zM6 8h4M14 8h4"/>',
  };

  function icon(name, size) {
    const s = size || 18;
    const span = document.createElement('span');
    span.innerHTML = `<svg class="ic" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ''}</svg>`;
    return span.firstChild;
  }

  // ---------------------------------------------------------------- DOM builder
  function append(el, kids) {
    for (const k of kids) {
      if (k == null || k === false || k === true) continue;
      if (Array.isArray(k)) append(el, k);
      else el.appendChild(k instanceof Node ? k : document.createTextNode(String(k)));
    }
    return el;
  }

  function h(tag, props, ...kids) {
    const el = document.createElement(tag);
    if (props) {
      for (const k in props) {
        const v = props[k];
        if (v == null || v === false) continue;
        if (k === 'class') el.className = v;
        else if (k === 'style') {
          if (typeof v === 'string') el.style.cssText = v;
          else for (const p in v) (p.startsWith('--') ? el.style.setProperty(p, v[p]) : (el.style[p] = v[p]));
        } else if (k === 'dataset') Object.assign(el.dataset, v);
        else if (k === 'html') el.innerHTML = v;
        else if (k === 'for') el.htmlFor = v;
        else if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2).toLowerCase(), v);
        else if (k.includes('-') || k === 'role' || k === 'list') el.setAttribute(k, v === true ? '' : v);
        else if (k in el) { try { el[k] = v; } catch (e) { el.setAttribute(k, v); } }
        else el.setAttribute(k, v === true ? '' : v);
      }
    }
    return append(el, kids);
  }

  /** Null-safe append (native Element.append would print "null"). */
  const add = (el, ...kids) => append(el, kids);
  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));
  const clear = (el) => { while (el.firstChild) el.removeChild(el.firstChild); return el; };
  const clamp = (v, a, b) => Math.min(Math.max(v, a), b);

  function debounce(fn, ms) {
    let t;
    const d = (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
    d.flush = (...a) => { clearTimeout(t); fn(...a); };
    d.cancel = () => clearTimeout(t);
    return d;
  }

  // ---------------------------------------------------------------- formatters
  function fmtTime(sec, ms) {
    sec = Math.max(0, +sec || 0);
    const hh = Math.floor(sec / 3600), mm = Math.floor((sec % 3600) / 60), ss = sec % 60;
    const s = ms ? ss.toFixed(ms === true ? 1 : ms).padStart(ms === true ? 4 : 3 + ms, '0') : String(Math.floor(ss)).padStart(2, '0');
    return (hh ? hh + ':' + String(mm).padStart(2, '0') : String(mm).padStart(hh ? 2 : 1, '0')) + ':' + s;
  }
  function fmtDur(sec) {
    sec = +sec || 0;
    if (sec < 60) return sec.toFixed(sec < 10 ? 1 : 0) + ' s';
    const m = Math.floor(sec / 60), s = Math.round(sec % 60);
    if (m < 60) return m + ' phút' + (s ? ' ' + s + ' s' : '');
    return Math.floor(m / 60) + ' giờ ' + (m % 60) + ' phút';
  }
  function fmtNum(n) {
    if (n == null) return '—';
    n = +n;
    if (n >= 1e6) return (n / 1e6).toFixed(n >= 1e7 ? 0 : 1).replace('.', ',') + ' tr';
    if (n >= 1e3) return (n / 1e3).toFixed(n >= 1e4 ? 0 : 1).replace('.', ',') + ' N';
    return String(n);
  }
  function fmtAgo(ts) {
    if (!ts) return '';
    const d = Date.now() / 1000 - ts;
    if (d < 60) return 'vừa xong';
    if (d < 3600) return Math.floor(d / 60) + ' phút trước';
    if (d < 86400) return Math.floor(d / 3600) + ' giờ trước';
    if (d < 86400 * 30) return Math.floor(d / 86400) + ' ngày trước';
    return new Date(ts * 1000).toLocaleDateString('vi-VN');
  }
  function fmtUploadDate(s) {
    if (!s || s.length !== 8) return s || '';
    return `${s.slice(6, 8)}/${s.slice(4, 6)}/${s.slice(0, 4)}`;
  }

  // ---------------------------------------------------------------- toasts
  function toast(msg, type, ms) {
    type = type || 'info';
    const el = h('div', { class: 'toast ' + type }, icon(type === 'ok' ? 'check' : type === 'err' ? 'alert' : 'info', 17), h('div', null, String(msg)));
    $('#toasts').appendChild(el);
    const kill = () => { el.classList.add('out'); setTimeout(() => el.remove(), 220); };
    el.addEventListener('click', kill);
    setTimeout(kill, ms || (type === 'err' ? 7000 : 3200));
  }

  // ---------------------------------------------------------------- modal
  function modal(opts) {
    const root = $('#modal-root');
    let closed = false;
    const close = (val) => {
      if (closed) return;
      closed = true;
      document.removeEventListener('keydown', onKey, true);
      back.remove();
      if (opts.onClose) opts.onClose(val);
    };
    const onKey = (e) => {
      if (e.key === 'Escape') { e.stopPropagation(); close(); }
    };
    const body = h('div', { class: 'modal-body' }, opts.body);
    const foot = opts.actions ? h('div', { class: 'modal-foot' }, opts.actions.map((a) =>
      h('button', { class: 'btn ' + (a.class || ''), onclick: () => { const r = a.onClick ? a.onClick(close) : close(a.value); return r; } }, a.icon ? icon(a.icon, 16) : null, a.label))) : null;
    const box = h('div', { class: 'modal ' + (opts.size || ''), role: 'dialog', 'aria-modal': 'true' },
      h('div', { class: 'modal-head' },
        h('h2', { class: 'grow' }, opts.title || ''),
        h('button', { class: 'btn ghost icon sm', onclick: () => close(), 'aria-label': 'Đóng' }, icon('x', 16))),
      body, foot);
    const back = h('div', { class: 'modal-back', onmousedown: (e) => { if (e.target === back) close(); } }, box);
    root.appendChild(back);
    document.addEventListener('keydown', onKey, true);
    const first = box.querySelector('[autofocus], input, textarea, select');
    if (first) setTimeout(() => first.focus(), 30);
    return { close, body, box };
  }

  function confirmDialog(title, text, opts) {
    opts = opts || {};
    return new Promise((resolve) => {
      let answered = false;
      modal({
        title,
        body: h('p', { class: 'muted', style: 'line-height:1.6' }, text),
        onClose: (v) => { if (!answered) resolve(!!v); },
        actions: [
          { label: opts.cancel || 'Hủy', class: 'ghost', onClick: (c) => { answered = true; resolve(false); c(); } },
          { label: opts.ok || 'Đồng ý', class: opts.danger ? 'danger' : 'primary', onClick: (c) => { answered = true; resolve(true); c(); } },
        ],
      });
    });
  }

  // ---------------------------------------------------------------- small widgets
  function seg(options, value, onChange, cls) {
    const el = h('div', { class: 'seg ' + (cls || ''), role: 'tablist' });
    const set = (v, fire) => {
      el.dataset.value = v;
      $$('button', el).forEach((b) => b.classList.toggle('on', b.dataset.v === String(v)));
      if (fire) onChange(v);
    };
    options.forEach((o) => el.appendChild(h('button', { type: 'button', dataset: { v: String(o.value) }, 'data-tip': o.tip || null, onclick: () => set(o.value, true) },
      o.icon ? icon(o.icon, 15) : null, o.label)));
    set(value, false);
    el.setValue = (v) => set(v, false);
    return el;
  }

  function range(opts) {
    const fmt = opts.format || ((v) => v);
    const out = h('output', null, fmt(opts.value));
    const inp = h('input', { type: 'range', min: opts.min, max: opts.max, step: opts.step || 1, value: opts.value });
    const paint = () => {
      const p = ((inp.value - opts.min) / (opts.max - opts.min)) * 100;
      inp.style.setProperty('--p', p + '%');
      out.textContent = fmt(+inp.value);
    };
    inp.addEventListener('input', () => { paint(); if (opts.onInput) opts.onInput(+inp.value); });
    inp.addEventListener('change', () => { if (opts.onChange) opts.onChange(+inp.value); });
    paint();
    const el = h('div', { class: 'range-wrap' }, inp, out);
    el.input = inp;
    el.setValue = (v) => { inp.value = v; paint(); };
    return el;
  }

  function toggle(label, checked, onChange, sub) {
    const inp = h('input', { type: 'checkbox', checked: !!checked, onchange: () => onChange(inp.checked) });
    const el = h('label', { class: 'switch' }, inp, h('i'), h('span', { class: 'sw-text' }, label, sub ? h('small', null, sub) : null));
    el.input = inp;
    return el;
  }

  function field(label, control, hint) {
    return h('div', { class: 'field' }, label ? h('label', null, label) : null, control, hint ? h('div', { class: 'hint' }, hint) : null);
  }

  function pickFile(accept) {
    return new Promise((resolve) => {
      const inp = h('input', { type: 'file', accept: accept || '', style: 'display:none' });
      inp.addEventListener('change', () => { resolve(inp.files[0] || null); inp.remove(); });
      document.body.appendChild(inp);
      inp.click();
    });
  }

  function empty(ic, title, text, action) {
    return h('div', { class: 'empty' }, h('div', { class: 'empty-ic' }, icon(ic, 26)), h('h3', null, title), text ? h('p', null, text) : null, action || null);
  }

  /** Auto-grow a textarea to fit its content. */
  function autosize(ta) {
    const fit = () => { ta.style.height = 'auto'; ta.style.height = ta.scrollHeight + 2 + 'px'; };
    ta.addEventListener('input', fit);
    requestAnimationFrame(fit);
    return ta;
  }

  App.ui = { h, add, $, $$, icon, clear, clamp, debounce, fmtTime, fmtDur, fmtNum, fmtAgo, fmtUploadDate, toast, modal, confirmDialog,
    seg, range, toggle, field, pickFile, empty, autosize };
})();
