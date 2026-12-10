/* VideoMMO Studio — step 4 "Biên tập": timeline video editor.
   The preview is drawn on a canvas with the same maths as pipeline/render.py (time warp to the
   new narration, Ken Burns, crossfades, subtitle cues, watermark) so what you see is what gets exported. */
(function () {
  'use strict';
  const App = window.App;
  const { h, $, icon, clear, clamp, toast, fmtTime, debounce, range, toggle, field, pickFile, modal, autosize, empty } = App.ui;
  const api = App.api;
  const add = App.ui.add;
  const S = App.state;

  const MOTIONS = ['in', 'right', 'out', 'left'];
  const MOTION_OPTS = [['auto', 'Tự động', 'sparkle'], ['in', 'Phóng to', 'expand'], ['out', 'Thu nhỏ', 'shrink'], ['right', 'Lia phải', 'arrowR'], ['left', 'Lia trái', 'arrowL'], ['still', 'Đứng yên', 'square']];
  const RDEF = { resolution: '1080', fps: 25, kenburns: 0.08, xfade: 0.4, subtitles: true, sub_size: 0.048, watermark: '', bgm_volume: 0.18, ducking: true };
  const MAX_PPS = 260;

  // DOM
  let root, cv, g2, wrapEl, binBody, inspBody, scrollEl, contentEl, rulerCv, phEl, tcEl, draftEl, playBtn, zoomInp, headsEl;
  let lanes = {}, tb = {}, waveCv = {}, binShotEls = new Map(), binSegEls = new Map();
  // model
  let shots = [], segs = [], R = {}, T = null, voiced = false, dur = 1, track = [], clips = [], cues = [], placed = [];
  // state (kept while the app is open so switching steps does not lose your place)
  let forJid = null, t = 0, pps = 40, minPps = 1, sel = null, binTab = 'shots', scrollKeep = 0, zoomed = false;
  let playing = false, raf = 0, lastNow = 0, curIdx = -1, curSeg = -1, duck = 1, master = 1;
  let hist = { undo: 0, redo: 0 }, vstatus = {}, mute = { main: false, bgm: false }, dirty = {}, lastBusy = false;
  const peaks = {}; // src -> {key, peaks, duration}
  const pics = new Map();
  const aMain = new Audio(), aBgm = new Audio();
  aMain.preload = aBgm.preload = 'auto';
  aBgm.loop = true;
  let mainUrl = '', bgmUrl = '', ro = null;
  App.bgmV = App.bgmV || 1;

  const J = () => api.J(S.jid);

  // ---------------------------------------------------------------- time maps (np.interp)
  function interp(x, xs, ys) {
    const n = xs.length;
    if (!n) return x;
    if (x <= xs[0]) return ys[0];
    if (x >= xs[n - 1]) return ys[n - 1];
    let lo = 0, hi = n - 1;
    while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (xs[mid] <= x) lo = mid; else hi = mid; }
    const x0 = xs[lo], x1 = xs[hi];
    return x1 === x0 ? ys[hi] : ys[lo] + ((ys[hi] - ys[lo]) * (x - x0)) / (x1 - x0);
  }
  const warp = (x) => interp(x, T.orig, T.new); // original time -> output time
  const unwarp = (x) => interp(x, T.new, T.orig); // output time -> original time

  function wrap(text, max) {
    const lines = [];
    let cur = '';
    text.split(/\s+/).filter(Boolean).forEach((w) => {
      if (cur && cur.length + 1 + w.length > max) { lines.push(cur); cur = w; } else cur = (cur + ' ' + w).trim();
    });
    if (cur) lines.push(cur);
    return lines.length ? lines : [''];
  }

  // ---------------------------------------------------------------- model
  function rebuild() {
    const p = S.project;
    shots = p.shots || [];
    segs = p.segments || [];
    R = Object.assign({}, RDEF, p.render || {}, dirty); // `dirty` = settings changed here but not saved yet
    const D = (p.meta && +p.meta.duration) || (shots.length ? shots[shots.length - 1].end : 0);
    voiced = !!p.timeline;
    T = voiced ? p.timeline : { orig: [0, D], new: [0, D], segments: [], total: D };
    dur = +T.total || D || 1;
    const fps = +R.fps || 25;

    track = [];
    shots.forEach((s, i) => {
      const a = warp(s.start), b = warp(s.end);
      if (b - a < 1 / fps) return;
      track.push({ start: a, end: b, shot: s, n: i, motion: s.motion || MOTIONS[i % 4] });
    });
    if (track.length) {
      track[0].start = 0;
      for (let i = 0; i < track.length - 1; i++) track[i].end = track[i + 1].start;
      track[track.length - 1].end = Math.max(track[track.length - 1].end, dur);
    }

    placed = (T.segments || []).slice().sort((a, b) => a.start - b.start);
    const pl = new Map(placed.map((x) => [x.id, x]));
    clips = segs.map((g, k) => {
      const text = (g.text || '').trim(), q = pl.get(g.id);
      const a = q ? q.start : warp(g.start);
      const b = q ? q.end : Math.max(warp(g.end), a + 0.25);
      return { id: g.id, n: k, start: a, end: b, text, seg: g, placed: !!q, skip: !text };
    });

    cues = [];
    (voiced ? clips.filter((c) => c.placed) : clips.filter((c) => !c.skip)).forEach((c) => {
      const lines = wrap(c.text, 42), chunks = [];
      for (let i = 0; i < lines.length; i += 2) chunks.push(lines.slice(i, i + 2));
      const total = chunks.reduce((n, ch) => n + ch.join(' ').length, 0) || 1;
      let x = c.start;
      const spk = (c.seg.speaker || 'narrator').trim(), dialog = R.dialog_color !== false && !['narrator', 'mixed', ''].includes(spk);
      chunks.forEach((ch) => { const d = ((c.end - c.start) * ch.join(' ').length) / total; cues.push({ start: x, end: x + d, lines: ch, dialog }); x += d; });
    });
    cues.sort((a, b) => a.start - b.start);
    t = clamp(t, 0, dur);
    if (sel && sel.type === 'shot' && !shots.some((s) => s.id === sel.id)) sel = null;
    if (sel && sel.type === 'seg' && !segs.some((s) => s.id === sel.id)) sel = null;
    curIdx = curSeg = -1;
    syncAudio();
  }

  function bsearch(arr, x) { // last index with arr[i].start <= x
    let lo = 0, hi = arr.length - 1, r = -1;
    while (lo <= hi) { const mid = (lo + hi) >> 1; if (arr[mid].start <= x) { r = mid; lo = mid + 1; } else hi = mid - 1; }
    return r;
  }
  const trackAt = (x) => Math.max(0, bsearch(track, x));
  function cueAt(x) { const i = bsearch(cues, x); return i >= 0 && x < cues[i].end ? cues[i] : null; }
  function speechAt(x) { const i = bsearch(placed, x); return i >= 0 && x < placed[i].end; }
  const shotIndex = (id) => track.findIndex((c) => c.shot.id === id);

  // ---------------------------------------------------------------- audio
  function syncAudio() {
    const p = S.project;
    let m = '';
    if (voiced) {
      const sig = segs.reduce((a, s) => a + ((s.tts && s.tts.v) || 0) % 100000, 0);
      m = api.ws(S.jid, 'voice/narration.wav', Math.round(dur * 1000) + '_' + sig);
    } else if (p.source && p.source.audio) m = api.ws(S.jid, p.source.audio);
    if (m !== mainUrl) { mainUrl = m; aMain.pause(); if (m) aMain.src = m; else aMain.removeAttribute('src'); }
    const b = R.bgm ? api.ws(S.jid, R.bgm, App.bgmV) : '';
    if (b !== bgmUrl) { bgmUrl = b; aBgm.pause(); if (b) aBgm.src = b; else aBgm.removeAttribute('src'); }
  }
  const mainOk = () => !!mainUrl && !aMain.error;
  const bgmOk = () => !!bgmUrl && !aBgm.error;

  function setVolumes() {
    aMain.volume = mute.main ? 0 : clamp(master, 0, 1);
    const target = R.ducking !== false && voiced && speechAt(t) ? 0.3 : 1;
    duck += (target - duck) * 0.12;
    aBgm.volume = mute.bgm ? 0 : clamp((+R.bgm_volume || 0) * duck * master * 2.2, 0, 1);
  }

  function play() {
    if (playing || !track.length) return;
    if (t >= dur - 0.05) t = 0;
    playing = true;
    lastNow = performance.now();
    setVolumes();
    if (mainOk()) { try { aMain.currentTime = t; } catch (e) { /* not seekable yet */ } aMain.play().catch(() => {}); }
    if (bgmOk()) { try { aBgm.currentTime = aBgm.duration ? t % aBgm.duration : 0; } catch (e) { /* ignore */ } aBgm.play().catch(() => {}); }
    paintPlay();
    raf = requestAnimationFrame(tick);
  }
  function pause() {
    if (!playing) return;
    playing = false;
    cancelAnimationFrame(raf);
    aMain.pause();
    aBgm.pause();
    paintPlay();
  }
  const togglePlay = () => (playing ? pause() : play());

  function tick(now) {
    if (!playing) return;
    const a = aMain;
    if (mainOk() && !a.paused && !a.ended && a.readyState >= 2 && a.currentTime < (a.duration || 0) - 0.04) t = a.currentTime;
    else t += (now - lastNow) / 1000;
    lastNow = now;
    if (t >= dur) { t = dur; draw(); moveHead(); pause(); return; }
    setVolumes();
    draw();
    moveHead(true);
    raf = requestAnimationFrame(tick);
  }

  function seek(x, reveal) {
    t = clamp(x, 0, dur);
    if (playing) {
      if (mainOk()) { try { aMain.currentTime = t; } catch (e) { /* ignore */ } }
      if (bgmOk() && aBgm.duration) { try { aBgm.currentTime = t % aBgm.duration; } catch (e) { /* ignore */ } }
      lastNow = performance.now();
    }
    draw();
    moveHead();
    if (reveal) revealTime(t);
  }

  // ---------------------------------------------------------------- preview drawing
  function loadPic(url) {
    let e = pics.get(url);
    if (e) { pics.delete(url); pics.set(url, e); return e; }
    const img = new Image();
    e = { img, ok: false };
    img.onload = () => { e.ok = true; if (!playing) draw(); };
    img.src = url;
    pics.set(url, e);
    if (pics.size > 70) pics.delete(pics.keys().next().value);
    return e;
  }
  function pic(s) {
    const full = loadPic(App.shotImg(s, false));
    if (full.ok) return full.img;
    const th = loadPic(App.shotImg(s, true));
    return th.ok ? th.img : null;
  }

  function drawShot(i, alpha) {
    const c = track[i], img = pic(c.shot);
    if (!img) return;
    const W = 1920, H = 1080, zoom = Math.max(0, +R.kenburns || 0), xf = Math.max(0, +R.xfade || 0);
    const a = c.start - xf / 2, b = c.end + xf / 2;
    let p = clamp((t - a) / Math.max(b - a, 1e-3), 0, 1);
    p = p * p * (3 - 2 * p);
    let z = 1, cxf = 0.5;
    if (zoom > 0 && c.motion !== 'still') {
      if (c.motion === 'in') z = 1 + zoom * p;
      else if (c.motion === 'out') z = 1 + zoom * (1 - p);
      else if (c.motion === 'right') { z = 1 + zoom * 0.6; cxf = p; } else { z = 1 + zoom * 0.6; cxf = 1 - p; }
    }
    const Sx = 1 + zoom, iw = img.naturalWidth, ih = img.naturalHeight;
    const s = Math.max((W * Sx) / iw, (H * Sx) / ih);
    const BW = iw * s, BH = ih * s, m = z / Sx;
    const hw = W / (2 * m), hh = H / (2 * m);
    const cx = hw + (BW - 2 * hw) * cxf, cy = BH / 2;
    g2.globalAlpha = alpha;
    g2.drawImage(img, (cx - hw) / s, (cy - hh) / s, (2 * hw) / s, (2 * hh) / s, 0, 0, cv.width, cv.height);
  }

  function draw() {
    if (!cv || !g2) return;
    const W = cv.width, H = cv.height;
    g2.globalAlpha = 1;
    g2.fillStyle = '#000';
    g2.fillRect(0, 0, W, H);
    if (!track.length) return;
    const i = trackAt(t), c = track[i], xf = Math.max(0, +R.xfade || 0);
    let base = i, top = -1, alpha = 0;
    if (xf > 0) {
      if (i + 1 < track.length) {
        const n = track[i + 1], x = Math.min(xf, c.end - c.start, n.end - n.start);
        if (t >= c.end - x / 2) { top = i + 1; alpha = (t - (c.end - x / 2)) / x; }
      }
      if (top < 0 && i > 0) {
        const pv = track[i - 1], x = Math.min(xf, c.end - c.start, pv.end - pv.start);
        if (t < c.start + x / 2) { base = i - 1; top = i; alpha = (t - (c.start - x / 2)) / x; }
      }
    }
    drawShot(base, 1);
    if (top >= 0) drawShot(top, clamp(alpha, 0, 1));
    g2.globalAlpha = 1;
    for (let k = 1; k <= 2; k++) if (track[i + k]) pic(track[i + k].shot); // warm the cache

    if (R.subtitles !== false) {
      const cue = cueAt(t);
      if (cue) {
        const size = Math.round(H * (+R.sub_size || 0.048)), stroke = Math.max(2, size / 12), lh = Math.round(size * 1.25);
        const th = lh * cue.lines.length + stroke * 2 + 8, y0 = Math.round(H * 0.93) - th;
        g2.font = `700 ${size}px "Segoe UI", Arial, sans-serif`;
        g2.textAlign = 'center';
        g2.textBaseline = 'top';
        g2.lineJoin = 'round';
        g2.lineWidth = stroke * 2;
        g2.strokeStyle = '#000';
        g2.fillStyle = cue.dialog ? '#ffd65a' : voiced ? '#fff' : 'rgba(255,255,255,.82)';
        cue.lines.forEach((ln, k) => { const y = y0 + 4 + k * lh; g2.strokeText(ln, W / 2, y); g2.fillText(ln, W / 2, y); });
      }
    }
    const wm = (R.watermark || '').trim();
    if (wm) {
      const size = Math.round(H * 0.03), stroke = Math.max(2, size / 12);
      g2.font = `700 ${size}px "Segoe UI", Arial, sans-serif`;
      g2.textAlign = 'right';
      g2.textBaseline = 'top';
      g2.lineJoin = 'round';
      g2.lineWidth = stroke * 2;
      g2.globalAlpha = 190 / 255;
      g2.strokeStyle = '#000';
      g2.fillStyle = '#fff';
      g2.strokeText(wm, W - W * 0.02, H * 0.025 + 4);
      g2.fillText(wm, W - W * 0.02, H * 0.025 + 4);
      g2.globalAlpha = 1;
    }
  }

  function sizeCanvas() {
    if (!cv) return;
    const aw = wrapEl.clientWidth - 28, ah = wrapEl.clientHeight - 28;
    if (aw <= 10 || ah <= 10) return;
    let w = aw, hh = (w * 9) / 16;
    if (hh > ah) { hh = ah; w = (hh * 16) / 9; }
    cv.style.width = Math.floor(w) + 'px';
    cv.style.height = Math.floor(hh) + 'px';
    const bw = Math.min(1600, Math.round(w * Math.min(window.devicePixelRatio || 1, 2)));
    if (cv.width !== bw) { cv.width = bw; cv.height = Math.round((bw * 9) / 16); }
    draw();
  }

  // ---------------------------------------------------------------- timeline
  const viewW = () => scrollEl.clientWidth;
  const xToTime = (clientX) => (clientX - scrollEl.getBoundingClientRect().left + scrollEl.scrollLeft) / pps;

  function calcMinPps() { minPps = Math.max(0.2, (viewW() - 48) / Math.max(dur, 1)); }
  function setZoom(next, anchorX) {
    calcMinPps();
    const ax = anchorX == null ? clamp(t * pps - scrollEl.scrollLeft, 0, viewW()) : anchorX;
    const at = (scrollEl.scrollLeft + ax) / pps;
    pps = clamp(next, minPps, Math.max(MAX_PPS, minPps));
    layout();
    scrollEl.scrollLeft = at * pps - ax;
    if (zoomInp) { const v = Math.log(pps / minPps) / Math.log(Math.max(MAX_PPS, minPps * 1.01) / minPps); zoomInp.value = Math.round(clamp(v, 0, 1) * 100); zoomInp.style.setProperty('--p', zoomInp.value + '%'); }
    paintLanes();
  }
  function fitZoom() { calcMinPps(); zoomed = false; setZoom(minPps, 0); scrollEl.scrollLeft = 0; }

  function revealTime(x) {
    const px = x * pps, l = scrollEl.scrollLeft, w = viewW();
    if (px < l + 30 || px > l + w - 60) scrollEl.scrollLeft = Math.max(0, px - w * 0.3);
  }

  function buildClips() {
    clear(lanes.video);
    clear(lanes.subs);
    track.forEach((c, i) => {
      const s = c.shot;
      const el = h('div', { class: 'clip shot' + (i === 0 ? ' first' : '') + (s.custom ? ' custom' : ''), dataset: { id: s.id },
        onpointerdown: (e) => { if (e.button === 0) { e.stopPropagation(); select({ type: 'shot', id: s.id }); seek(xToTime(e.clientX)); } },
        ondragover: (e) => { if (e.dataTransfer.types.includes('text/x-shot') || e.dataTransfer.types.includes('Files')) { e.preventDefault(); el.classList.add('drop'); } },
        ondragleave: () => el.classList.remove('drop'),
        ondrop: (e) => { e.preventDefault(); el.classList.remove('drop'); dropOnShot(s, e.dataTransfer); } },
      h('span', { class: 'trim', onpointerdown: (e) => startTrim(e, i) }),
      h('span', { class: 'clip-label' }, '#' + (c.n + 1)));
      c.el = el;
      c.thumb = App.shotImg(s, true);
      add(lanes.video, el);
    });
    clips.forEach((c) => {
      const el = h('div', { class: 'clip seg', dataset: { id: c.id }, title: c.text,
        onpointerdown: (e) => { if (e.button === 0) { e.stopPropagation(); select({ type: 'seg', id: c.id }); seek(xToTime(e.clientX)); } } }, c.text || 'đã bỏ câu');
      c.el = el;
      add(lanes.subs, el);
    });
    paintSegStatus();
    markSel();
  }

  function paintSegStatus() {
    clips.forEach((c) => {
      if (!c.el) return;
      const st = vstatus[c.id];
      let cls = '';
      if (c.skip) cls = 'skip';
      else if (voiced && (!c.placed || st === 'missing')) cls = 'missing';
      else if (voiced && st === 'stale') cls = 'stale';
      c.el.className = 'clip seg ' + cls + (sel && sel.type === 'seg' && sel.id === c.id ? ' selected' : '');
    });
  }

  function layout() {
    if (!contentEl) return;
    contentEl.style.width = Math.max(dur * pps + 160, viewW()) + 'px';
    track.forEach((c) => {
      const w = Math.max(1, (c.end - c.start) * pps - 1);
      c.el.style.left = c.start * pps + 'px';
      c.el.style.width = w + 'px';
      c.el.style.backgroundImage = w >= 20 ? `url("${c.thumb}")` : '';
      c.el.classList.toggle('narrow', w < 34);
    });
    clips.forEach((c) => {
      c.el.style.left = c.start * pps + 'px';
      c.el.style.width = Math.max(2, (c.end - c.start) * pps - 1) + 'px';
    });
    moveHead();
  }

  function sizeLaneCanvas(c, hh) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2), w = viewW();
    c.style.width = w + 'px';
    if (c.width !== Math.round(w * dpr) || c.height !== Math.round(hh * dpr)) { c.width = Math.round(w * dpr); c.height = Math.round(hh * dpr); }
    const g = c.getContext('2d');
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, w, hh);
    return g;
  }

  function paintLanes() {
    if (!rulerCv) return;
    const w = viewW(), x0 = scrollEl.scrollLeft, t0 = x0 / pps;
    // ruler
    const g = sizeLaneCanvas(rulerCv, 28);
    g.fillStyle = '#10141b';
    g.fillRect(0, 0, w, 28);
    const steps = [0.1, 0.2, 0.5, 1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 1200];
    const major = steps.find((s) => s * pps >= 84) || 1800;
    const minor = major / (major === 15 || major === 30 ? 3 : 5);
    g.font = '500 11px "Cascadia Mono", Consolas, monospace';
    g.textBaseline = 'top';
    for (let k = Math.floor(t0 / minor); ; k++) {
      const tt = k * minor, x = tt * pps - x0;
      if (x > w) break;
      if (tt > dur + 1e-6 || x < -60) continue;
      const isMajor = Math.abs(tt / major - Math.round(tt / major)) < 1e-6;
      g.fillStyle = isMajor ? '#566273' : '#2c3644';
      g.fillRect(Math.round(x), isMajor ? 14 : 20, 1, isMajor ? 14 : 8);
      if (isMajor) { g.fillStyle = '#8b98ab'; g.fillText(fmtTime(tt, major < 1 ? 1 : 0), Math.round(x) + 4, 3); }
    }
    g.fillStyle = '#222a37';
    g.fillRect(0, 27, w, 1);
    // waves
    paintWave(waveCv.audio, voiced ? 'narration' : 'original', 42, voiced ? '#2fd3b5' : '#5d7b93', false);
    if (waveCv.bgm) paintWave(waveCv.bgm, 'bgm', 32, '#ff6f91', true);
  }

  function paintWave(c, src, hh, color, loop) {
    if (!c) return;
    const g = sizeLaneCanvas(c, hh), pk = peaks[src];
    if (!pk || !pk.peaks.length || !pk.duration) return;
    const w = viewW(), x0 = scrollEl.scrollLeft, n = pk.peaks.length, mid = hh / 2;
    g.fillStyle = color;
    g.globalAlpha = (src === 'original' ? mute.main : src === 'bgm' ? mute.bgm : mute.main) ? 0.28 : 0.85;
    for (let x = 0; x < w; x += 2) {
      let ta = (x0 + x) / pps, tb2 = (x0 + x + 2) / pps;
      if (ta > dur) break;
      if (loop) { const d = pk.duration; tb2 = (ta % d) + (tb2 - ta); ta %= d; } else if (ta > pk.duration) break;
      const i0 = Math.floor((ta / pk.duration) * n), i1 = Math.max(i0 + 1, Math.ceil((tb2 / pk.duration) * n));
      let v = 0;
      for (let i = i0; i < i1 && i < n; i++) if (pk.peaks[i] > v) v = pk.peaks[i];
      const bar = Math.max(1, (v / 100) * (hh - 6));
      g.fillRect(x, mid - bar / 2, 1.4, bar);
    }
    g.globalAlpha = 1;
  }

  async function loadPeaks() {
    const jid = S.jid;
    const want = [[voiced ? 'narration' : 'original', mainUrl], ['bgm', bgmUrl]];
    for (const [src, key] of want) {
      if (!key) { delete peaks[src]; continue; }
      if (peaks[src] && peaks[src].key === key) continue;
      try {
        const n = Math.round(clamp(dur * 12, 600, 12000));
        const r = await api.get(`${J()}/editor/peaks?src=${src}&n=${n}`);
        if (jid !== S.jid) return;
        peaks[src] = { key, peaks: r.peaks, duration: r.duration };
      } catch (e) { delete peaks[src]; }
    }
    paintLanes();
  }

  function moveHead(follow) {
    if (!phEl) return;
    const x = t * pps;
    phEl.style.transform = `translateX(${x}px)`;
    tcEl.firstChild.textContent = fmtTime(t, 1);
    if (follow) { const l = scrollEl.scrollLeft, w = viewW(); if (x > l + w - 50 || x < l) scrollEl.scrollLeft = Math.max(0, x - 80); }
    const i = track.length ? trackAt(t) : -1;
    if (i !== curIdx) {
      const old = track[curIdx] && binShotEls.get(track[curIdx].shot.id), nw = track[i] && binShotEls.get(track[i].shot.id);
      if (old) old.classList.remove('current');
      if (nw) nw.classList.add('current');
      curIdx = i;
      paintToolbar();
    }
    if (binTab === 'script') {
      const k = clips.findIndex((c) => !c.skip && t >= c.start && t < c.end);
      if (k !== curSeg) {
        const old = clips[curSeg] && binSegEls.get(clips[curSeg].id), nw = clips[k] && binSegEls.get(clips[k].id);
        if (old) old.classList.remove('current');
        if (nw) nw.classList.add('current');
        curSeg = k;
      }
    }
  }

  function startTrim(e, i) {
    if (e.button !== 0) return;
    e.stopPropagation();
    e.preventDefault();
    pause();
    const cur = track[i], prev = track[i - 1], handle = e.currentTarget;
    const lo = prev.start + 0.2, hi = cur.end - 0.2;
    if (lo >= hi) return;
    let nt = cur.start;
    handle.classList.add('active');
    contentEl.classList.add('trimming');
    handle.setPointerCapture(e.pointerId);
    const move = (ev) => {
      nt = clamp(xToTime(ev.clientX), lo, hi);
      if (Math.abs(nt - t) * pps < 7 && t > lo && t < hi) nt = t; // snap to the playhead
      prev.el.style.width = Math.max(1, (nt - prev.start) * pps - 1) + 'px';
      cur.el.style.left = nt * pps + 'px';
      cur.el.style.width = Math.max(1, (cur.end - nt) * pps - 1) + 'px';
      tcEl.firstChild.textContent = fmtTime(nt, 1);
    };
    const up = () => {
      handle.removeEventListener('pointermove', move);
      handle.classList.remove('active');
      contentEl.classList.remove('trimming');
      if (Math.abs(nt - cur.start) * pps < 1.5) { layout(); return; }
      op({ op: 'move', id: cur.shot.id, start: +unwarp(nt).toFixed(3) }, () => seek(nt));
    };
    handle.addEventListener('pointermove', move);
    handle.addEventListener('pointerup', up, { once: true });
    handle.addEventListener('pointercancel', up, { once: true });
  }

  // ---------------------------------------------------------------- selection + operations
  function select(next, reveal) {
    sel = next;
    markSel();
    renderInspector();
    paintToolbar();
    if (reveal && next) {
      const el = (next.type === 'shot' ? binShotEls : binSegEls).get(next.id);
      if (el && el.isConnected) el.scrollIntoView({ block: 'nearest' });
    }
  }
  function markSel() {
    track.forEach((c) => c.el && c.el.classList.toggle('selected', !!sel && sel.type === 'shot' && sel.id === c.shot.id));
    clips.forEach((c) => c.el && c.el.classList.toggle('selected', !!sel && sel.type === 'seg' && sel.id === c.id));
    binShotEls.forEach((el, id) => el.classList.toggle('selected', !!sel && sel.type === 'shot' && sel.id === id));
    binSegEls.forEach((el, id) => el.classList.toggle('selected', !!sel && sel.type === 'seg' && sel.id === id));
  }

  /** The shot the cut tools act on: the selected one, else the one under the playhead. */
  function activeShot() {
    if (sel && sel.type === 'shot') { const i = shotIndex(sel.id); if (i >= 0) return i; }
    return track.length ? trackAt(t) : -1;
  }

  let opBusy = false;
  async function op(body, after) {
    if (opBusy) return;
    opBusy = true;
    try {
      const r = await api.post(J() + '/editor/shots', body);
      hist = { undo: r.undo, redo: r.redo };
      await App.refreshProject();
      if (after) after(r);
    } catch (e) {
      toast(e.message, 'err');
      layout();
    } finally {
      opBusy = false;
      paintToolbar();
    }
  }
  async function step(kind) {
    if (opBusy || !hist[kind]) return;
    opBusy = true;
    try {
      const r = await api.post(`${J()}/editor/${kind}`);
      hist = { undo: r.undo, redo: r.redo };
      await App.refreshProject();
    } catch (e) { toast(e.message, 'err'); } finally { opBusy = false; paintToolbar(); }
  }

  function doSplit() {
    if (!track.length) return;
    pause();
    const c = track[trackAt(t)];
    op({ op: 'split', id: c.shot.id, t: +unwarp(t).toFixed(3) }, (r) => { if (r.new_id != null) select({ type: 'shot', id: r.new_id }); toast('Đã tách cảnh tại vạch phát', 'ok'); });
  }
  function doMerge() {
    const i = activeShot();
    if (i < 0 || i >= track.length - 1) return;
    const id = track[i].shot.id;
    op({ op: 'merge', id }, () => { select({ type: 'shot', id }); toast('Đã gộp với cảnh sau', 'ok'); });
  }
  function doDelete() {
    if (!sel || sel.type !== 'shot' || shots.length < 2) return;
    op({ op: 'delete', id: sel.id }, (r) => { select(r.select != null ? { type: 'shot', id: r.select } : null); toast('Đã xóa cảnh — Ctrl+Z để hoàn tác', 'ok'); });
  }
  function jumpCut(d) {
    if (!track.length) return;
    const i = trackAt(t);
    if (d > 0) seek(i + 1 < track.length ? track[i + 1].start + 1e-3 : dur, true);
    else seek(t - track[i].start > 0.25 ? track[i].start + 1e-3 : track[Math.max(0, i - 1)].start + 1e-3, true);
  }

  async function dropOnShot(s, dt) {
    try {
      const from = dt.getData('text/x-shot');
      if (from !== '') {
        if (+from === s.id) return;
        await api.post(`${J()}/editor/shots/${s.id}/use-image`, { from: +from });
      } else if (dt.files && dt.files[0]) {
        if (!dt.files[0].type.startsWith('image/')) { toast('Chỉ thả được file ảnh vào cảnh', 'err'); return; }
        await api.upload(`${J()}/shots/${s.id}/image`, dt.files[0]);
      } else return;
      await App.refreshProject();
      select({ type: 'shot', id: s.id });
      toast('Đã thay hình cho cảnh', 'ok');
    } catch (e) { toast(e.message, 'err'); }
  }

  const saveCfg = debounce(async () => {
    const body = Object.assign({}, dirty);
    try {
      const saved = await api.post(J() + '/editor/render-config', body);
      if (S.project) S.project.render = saved;
      for (const k in body) if (dirty[k] === body[k]) delete dirty[k];
    } catch (e) { toast(e.message, 'err'); }
  }, 450);
  function setR(k, v) { R[k] = v; dirty[k] = v; draw(); saveCfg(); }

  // ---------------------------------------------------------------- inspector
  function renderInspector() {
    if (!inspBody) return;
    clear(inspBody);
    const head = inspBody.parentElement.querySelector('.ed-panel-head');
    clear(head);
    const title = (txt, extra) => add(head, h('h3', { class: 'grow' }, txt), extra || null, sel ? h('button', { class: 'btn ghost icon sm', 'data-tip': 'Bỏ chọn', 'data-tip-pos': 'left', onclick: () => select(null) }, icon('x', 15)) : null);
    if (sel && sel.type === 'shot') {
      const i = shotIndex(sel.id), s = shots.find((x) => x.id === sel.id);
      if (!s) { sel = null; return renderInspector(); }
      const c = track[i];
      title(`Cảnh #${shots.indexOf(s) + 1}`, s.custom ? h('span', { class: 'badge violet' }, 'Ảnh riêng') : s.styled ? h('span', { class: 'badge ok' }, 'Hình mới') : h('span', { class: 'badge' }, 'Hình gốc'));
      const busy = App.isBusy();
      add(inspBody, 
        h('div', { class: 'insp-sec' },
          h('div', { class: 'insp-thumb' }, h('img', { src: App.shotImg(s, false), alt: '' })),
          c ? h('div', { class: 'insp-kv' }, 'Trên timeline', h('b', null, `${fmtTime(c.start, 1)} → ${fmtTime(c.end, 1)}`)) : h('div', { class: 'hint' }, 'Cảnh quá ngắn nên không xuất hiện trong bản dựng.'),
          c ? h('div', { class: 'insp-kv' }, 'Thời lượng', h('b', null, (c.end - c.start).toFixed(2) + ' s')) : null),
        h('div', { class: 'insp-sec' },
          h('div', { class: 'label' }, 'Chuyển động hình'),
          h('div', { class: 'motion-grid' }, MOTION_OPTS.map(([v, l, ic]) =>
            h('button', { class: (s.motion || 'auto') === v ? 'on' : '', onclick: () => op({ op: 'set', id: s.id, motion: v === 'auto' ? null : v }) }, icon(ic, 17), l))),
          +R.kenburns > 0 ? null : h('div', { class: 'hint' }, 'Mức chuyển động đang là 0 — tăng ở phần cài đặt dự án để thấy hiệu ứng.')),
        h('div', { class: 'insp-sec' },
          h('div', { class: 'label' }, 'Hình ảnh'),
          h('div', { class: 'insp-grid' },
            h('button', { class: 'btn sm', onclick: async () => { const f = await pickFile('image/*'); if (f) imgAct(() => api.upload(`${J()}/shots/${s.id}/image`, f), 'Đã thay bằng ảnh của bạn'); } }, icon('upload', 15), 'Thay ảnh…'),
            h('button', { class: 'btn sm', disabled: busy, 'data-tip': 'Theo phong cách ở bước Đồ họa', 'data-tip-pos': 'top', onclick: () => restyleShot(s) }, icon('sparkle', 15), 'Vẽ lại'),
            s.styled ? h('button', { class: 'btn sm', style: 'grid-column:1/-1', onclick: () => imgAct(() => api.post(`${J()}/shots/${s.id}/reset`), 'Đã trả về hình gốc') }, icon('undo', 15), 'Trả về hình gốc') : null),
          h('div', { class: 'hint' }, 'Mẹo: kéo một ảnh từ ô “Cảnh” bên trái hoặc từ máy tính thả vào clip trên timeline.')),
        h('div', { class: 'insp-sec' },
          h('div', { class: 'label' }, 'Cắt ghép'),
          h('div', { class: 'insp-grid' },
            h('button', { class: 'btn sm', onclick: doSplit }, icon('scissors', 15), 'Tách tại vạch'),
            h('button', { class: 'btn sm', disabled: i < 0 || i >= track.length - 1, onclick: doMerge }, icon('merge', 15), 'Gộp cảnh sau'),
            h('button', { class: 'btn sm danger', style: 'grid-column:1/-1', disabled: shots.length < 2, onclick: doDelete }, icon('trash', 15), 'Xóa cảnh này'))),
        h('div', { class: 'insp-sec' },
          h('div', { class: 'label' }, 'Lời kể trong cảnh'),
          h('p', { class: 'muted', style: 'font-size:13px' }, s.text || 'Không có lời kể.')));
    } else if (sel && sel.type === 'seg') {
      const c = clips.find((x) => x.id === sel.id);
      if (!c) { sel = null; return renderInspector(); }
      const g = c.seg, st = vstatus[c.id];
      const badge = c.skip ? ['Đã bỏ', ''] : st === 'mute' ? ['Chỉ hiện chữ', ''] : !voiced ? ['Chưa lồng tiếng', ''] : !c.placed || st === 'missing' ? ['Chưa đọc', ''] : st === 'stale' ? ['Cần đọc lại', 'warn'] : ['Đã đọc', 'ok'];
      title(`Câu #${c.n + 1}`, h('span', { class: 'badge ' + badge[1] }, badge[0]));
      const ta = autosize(h('textarea', { class: 'textarea', value: g.text || '', spellcheck: false, placeholder: 'Để trống = bỏ câu này khỏi video',
        oninput: () => { saveBtn.disabled = ta.value.trim() === (g.text || '').trim(); cnt.textContent = ta.value.trim().split(/\s+/).filter(Boolean).length + ' từ'; },
        onkeydown: (e) => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) saveSeg(g.id, ta.value); } }));
      const cnt = h('span', { class: 'hint' }, (g.text || '').trim().split(/\s+/).filter(Boolean).length + ' từ');
      const saveBtn = h('button', { class: 'btn sm primary', disabled: true, onclick: () => saveSeg(g.id, ta.value) }, icon('check', 15), 'Lưu câu');
      const busy = App.isBusy();
      add(inspBody, 
        h('div', { class: 'insp-sec' },
          h('div', { class: 'insp-kv' }, 'Trên timeline', h('b', null, `${fmtTime(c.start, 1)} → ${fmtTime(c.end, 1)}`)),
          ta,
          h('div', { class: 'row' }, cnt, h('div', { class: 'spacer' }),
            g.text !== g.orig_text ? h('button', { class: 'btn sm ghost', 'data-tip': 'Lấy lại lời gốc', 'data-tip-pos': 'top', onclick: () => { ta.value = g.orig_text || ''; ta.dispatchEvent(new Event('input')); } }, icon('undo', 14)) : null,
            saveBtn),
          h('div', { class: 'hint' }, 'Ctrl+Enter để lưu nhanh. Sửa lời xong cần đọc lại câu để giọng khớp chữ.')),
        h('div', { class: 'insp-sec' },
          h('div', { class: 'label' }, 'Giọng đọc'),
          g.tts ? h('div', { class: 'audio-pill' }, h('audio', { controls: true, preload: 'metadata', src: api.ws(S.jid, g.tts.file, g.tts.v || 0) })) : h('div', { class: 'hint' }, 'Câu này chưa có giọng đọc.'),
          c.skip ? null : h('button', { class: 'btn sm', disabled: busy, onclick: () => App.runTask(() => api.post(J() + '/voice/generate', { segment_ids: [g.id], force: true })) }, icon('mic', 15), g.tts ? 'Đọc lại câu này' : 'Đọc câu này'),
          h('button', { class: 'btn sm ghost', onclick: () => App.go(S.jid, 'voice') }, icon('sliders', 15), 'Chỉnh giọng ở bước Giọng đọc')));
    } else {
      title('Cài đặt dự án');
      const bgmSec = h('div', { class: 'insp-sec' }, h('div', { class: 'label' }, icon('music', 15), 'Nhạc nền'));
      if (R.bgm) {
        add(bgmSec, 
          h('div', { class: 'row' }, h('span', { class: 'ellipsis grow', style: 'font-size:13px' }, R.bgm_name || 'bgm'),
            h('button', { class: 'btn ghost icon sm danger', 'data-tip': 'Gỡ nhạc', 'data-tip-pos': 'left', onclick: removeBgm }, icon('trash', 15))),
          field('Âm lượng nhạc', range({ min: 0, max: 0.6, step: 0.01, value: +R.bgm_volume || 0, format: (v) => Math.round(v * 100) + '%', onInput: (v) => setR('bgm_volume', v) })),
          toggle('Tự hạ nhạc khi có lời đọc', R.ducking !== false, (v) => setR('ducking', v)));
      } else {
        add(bgmSec, h('button', { class: 'btn sm', onclick: addBgm }, icon('upload', 15), 'Thêm nhạc nền…'), h('div', { class: 'hint' }, 'mp3, wav, m4a… Nhạc tự lặp đến hết video. Hãy dùng nhạc bạn có giấy phép.'));
      }
      add(inspBody, 
        h('div', { class: 'insp-sec' },
          h('div', { class: 'hint' }, 'Bấm vào một cảnh hoặc một câu phụ đề trên timeline để chỉnh riêng. Các mục dưới đây áp dụng cho cả video.')),
        h('div', { class: 'insp-sec' },
          h('div', { class: 'label' }, icon('subtitle', 15), 'Phụ đề'),
          toggle('Hiện phụ đề trên video', R.subtitles !== false, (v) => { setR('subtitles', v); renderHeads(); }),
          field('Cỡ chữ', range({ min: 0.03, max: 0.075, step: 0.002, value: +R.sub_size || 0.048, format: (v) => Math.round(v * 1080) + ' px', onInput: (v) => setR('sub_size', v) }))),
        h('div', { class: 'insp-sec' },
          h('div', { class: 'label' }, icon('film', 15), 'Chuyển động & chuyển cảnh'),
          field('Mức chuyển động (Ken Burns)', range({ min: 0, max: 0.2, step: 0.01, value: +R.kenburns || 0, format: (v) => Math.round(v * 100) + '%', onInput: (v) => setR('kenburns', v) })),
          field('Mờ chồng giữa hai cảnh', range({ min: 0, max: 1.5, step: 0.05, value: +R.xfade || 0, format: (v) => v.toFixed(2) + ' s', onInput: (v) => setR('xfade', v) }))),
        h('div', { class: 'insp-sec' },
          h('div', { class: 'label' }, icon('brush', 15), 'Watermark'),
          h('input', { class: 'input', placeholder: 'Tên kênh của bạn (góc trên phải)', value: R.watermark || '', oninput: (e) => setR('watermark', e.target.value) })),
        bgmSec);
    }
  }

  async function imgAct(fn, msg) {
    try { await fn(); await App.refreshProject(); if (msg) toast(msg, 'ok'); } catch (e) { toast(e.message, 'err'); }
  }
  async function restyleShot(s) {
    try {
      if (s.custom) await api.post(`${J()}/shots/${s.id}/reset`);
      await App.runTask(() => api.post(J() + '/restyle', { ...App.graphicsOptions(), shot_ids: [s.id], dedupe: false }));
    } catch (e) { toast(e.message, 'err'); }
  }
  async function saveSeg(id, text) {
    try {
      await api.post(J() + '/segments', { edits: { [id]: text } });
      await App.refreshProject();
      renderInspector();
      loadStatus();
      toast('Đã lưu câu', 'ok');
    } catch (e) { toast(e.message, 'err'); }
  }
  async function addBgm() {
    const f = await pickFile('audio/*,.mp3,.wav,.m4a,.aac,.ogg,.flac');
    if (!f) return;
    try { await api.upload(J() + '/bgm', f); App.bgmV++; await App.refreshProject(); toast('Đã thêm nhạc nền', 'ok'); } catch (e) { toast(e.message, 'err'); }
  }
  async function removeBgm() {
    try { await api.del(J() + '/bgm'); await App.refreshProject(); toast('Đã gỡ nhạc nền', 'ok'); } catch (e) { toast(e.message, 'err'); }
  }

  // ---------------------------------------------------------------- media bin
  function renderBin() {
    if (!binBody) return;
    clear(binBody);
    binShotEls = new Map();
    binSegEls = new Map();
    curIdx = curSeg = -1;
    if (binTab === 'shots') {
      const grid = h('div', { class: 'bin-grid' });
      shots.forEach((s, i) => {
        const el = h('div', { class: 'bin-item', draggable: true, title: 'Bấm để tới cảnh · kéo thả vào clip khác để dùng lại hình',
          ondragstart: (e) => { e.dataTransfer.setData('text/x-shot', String(s.id)); e.dataTransfer.effectAllowed = 'copy'; },
          onclick: () => { const k = shotIndex(s.id); select({ type: 'shot', id: s.id }); if (k >= 0) seek(track[k].start + 1e-3, true); } },
        h('img', { src: App.shotImg(s, true), loading: 'lazy', alt: '' }), h('span', null, '#' + (i + 1)));
        binShotEls.set(s.id, el);
        add(grid, el);
      });
      add(binBody, grid);
    } else {
      clips.forEach((c) => {
        const el = h('div', { class: 'bin-seg' + (c.skip ? ' skip' : ''), onclick: () => { select({ type: 'seg', id: c.id }); seek(c.start + 1e-3, true); } },
          h('span', { class: 't' }, fmtTime(c.start)), h('span', null, c.text || c.seg.orig_text || ''));
        binSegEls.set(c.id, el);
        add(binBody, el);
      });
      if (!clips.length) add(binBody, h('div', { class: 'hint' }, 'Chưa có lời kể.'));
    }
    markSel();
    moveHead();
  }

  // ---------------------------------------------------------------- toolbar + headers
  function paintToolbar() {
    if (!tb.undo) return;
    const i = activeShot();
    tb.undo.disabled = !hist.undo;
    tb.redo.disabled = !hist.redo;
    tb.split.disabled = !track.length;
    tb.merge.disabled = i < 0 || i >= track.length - 1;
    tb.del.disabled = !(sel && sel.type === 'shot') || shots.length < 2;
  }
  function paintPlay() {
    if (!playBtn) return;
    add(clear(playBtn), icon(playing ? 'pause' : 'play', 18));
  }
  function renderHeads() {
    if (!headsEl) return;
    clear(headsEl);
    const mb = (on, tipOn, tipOff, icOn, icOff, fn) => h('button', { class: 'btn ghost icon sm', 'data-tip': on ? tipOn : tipOff, 'data-tip-pos': 'right', onclick: fn }, icon(on ? icOn : icOff, 14));
    add(headsEl, 
      h('div', { class: 'ed-head h-video' }, icon('film', 16), h('div', null, 'Hình ảnh', h('small', null, track.length + ' cảnh'))),
      h('div', { class: 'ed-head h-subs' }, icon('subtitle', 16), 'Phụ đề',
        mb(R.subtitles !== false, 'Ẩn phụ đề trên video', 'Hiện phụ đề trên video', 'eye', 'eyeOff', () => { setR('subtitles', R.subtitles === false); renderHeads(); if (!sel) renderInspector(); })),
      h('div', { class: 'ed-head h-audio', style: voiced ? '' : 'color:#7f9bb3' }, icon(voiced ? 'mic' : 'wave', 16),
        h('div', null, voiced ? 'Giọng đọc' : 'Âm gốc', voiced ? null : h('small', null, 'tham khảo')),
        mb(!mute.main, 'Tắt tiếng', 'Bật tiếng', 'volume', 'volumeX', () => { mute.main = !mute.main; setVolumes(); renderHeads(); paintLanes(); })),
      h('div', { class: 'ed-head h-bgm' }, icon('music', 16), 'Nhạc nền',
        R.bgm ? mb(!mute.bgm, 'Tắt tiếng', 'Bật tiếng', 'volume', 'volumeX', () => { mute.bgm = !mute.bgm; setVolumes(); renderHeads(); paintLanes(); }) : null));
  }

  function renderBgmLane() {
    clear(lanes.bgm);
    waveCv.bgm = null;
    if (R.bgm) {
      waveCv.bgm = h('canvas');
      add(lanes.bgm, waveCv.bgm, h('span', { class: 'lane-tag' }, R.bgm_name || 'Nhạc nền'));
    } else add(lanes.bgm, h('button', { class: 'lane-add', onclick: addBgm }, icon('plus', 14), 'Thêm nhạc nền'));
  }

  function shortcuts() {
    const k = (...keys) => h('div', { class: 'keys' }, keys.map((x) => h('span', { class: 'kbd' }, x)));
    const rows = [[['Space'], 'Phát / dừng'], [['←', '→'], 'Lùi / tới 1 khung hình (giữ Shift: 1 giây)'], [['↑', '↓'], 'Tới điểm cắt trước / sau'],
      [['S'], 'Tách cảnh tại vạch phát'], [['M'], 'Gộp với cảnh sau'], [['Del'], 'Xóa cảnh đang chọn'],
      [['Ctrl', 'Z'], 'Hoàn tác'], [['Ctrl', 'Y'], 'Làm lại'], [['Ctrl', 'lăn chuột'], 'Phóng to / thu nhỏ timeline'], [['+', '−'], 'Phóng to / thu nhỏ'], [['F'], 'Vừa khung timeline'],
      [['Home', 'End'], 'Về đầu / cuối'], [['Esc'], 'Bỏ chọn']];
    modal({ title: 'Phím tắt của trình biên tập', body: h('div', { class: 'shortcut-grid' }, rows.map(([keys, label]) => [k(...keys), h('span', null, label)])) });
  }

  function onKey(e) {
    if (!root || document.querySelector('.modal-back')) return;
    const tg = e.target;
    if (tg && (tg.tagName === 'INPUT' || tg.tagName === 'TEXTAREA' || tg.tagName === 'SELECT' || tg.isContentEditable)) { if (e.key === 'Escape') tg.blur(); return; }
    const ctrl = e.ctrlKey || e.metaKey, fps = +R.fps || 25, key = e.key || '', low = key.toLowerCase();
    let used = true;
    if (e.code === 'Space') togglePlay();
    else if (ctrl && low === 'z') step(e.shiftKey ? 'redo' : 'undo');
    else if (ctrl && low === 'y') step('redo');
    else if (ctrl) used = false;
    else if (e.key === 'ArrowLeft') seek(t - (e.shiftKey ? 1 : 1 / fps), true);
    else if (e.key === 'ArrowRight') seek(t + (e.shiftKey ? 1 : 1 / fps), true);
    else if (e.key === 'ArrowUp') jumpCut(-1);
    else if (e.key === 'ArrowDown') jumpCut(1);
    else if (e.key === 'Home') seek(0, true);
    else if (e.key === 'End') seek(dur, true);
    else if (low === 's') doSplit();
    else if (low === 'm') doMerge();
    else if (e.key === 'Delete' || e.key === 'Backspace') doDelete();
    else if (e.key === '+' || e.key === '=') { zoomed = true; setZoom(pps * 1.35); }
    else if (e.key === '-' || e.key === '_') { zoomed = true; setZoom(pps / 1.35); }
    else if (low === 'f') fitZoom();
    else if (e.key === 'Escape') select(null);
    else used = false;
    if (used) e.preventDefault();
  }

  // ---------------------------------------------------------------- data loading
  async function loadState() {
    try { hist = await api.get(J() + '/editor/state'); } catch (e) { hist = { undo: 0, redo: 0 }; }
    paintToolbar();
  }
  async function loadStatus() {
    try { vstatus = (await api.get(J() + '/editor/voice-status')).status || {}; } catch (e) { vstatus = {}; }
    if (!root) return;
    paintSegStatus();
    if (sel && sel.type === 'seg') renderInspector();
  }

  function refresh() {
    const wasVoiced = voiced, oldDur = dur;
    rebuild();
    renderBin();
    buildClips();
    renderBgmLane();
    renderHeads();
    if (!zoomed || wasVoiced !== voiced || Math.abs(oldDur - dur) > Math.max(2, oldDur * 0.2)) fitZoom(); else { calcMinPps(); pps = Math.max(pps, minPps); layout(); paintLanes(); }
    const need = clips.filter((c) => !c.skip).length, have = clips.filter((c) => !c.skip && c.placed).length;
    const partial = voiced && have < need;
    draftEl.classList.toggle('hidden', voiced && !partial);
    draftEl.classList.toggle('link', partial);
    draftEl.lastChild.textContent = partial ? `Mới lồng tiếng ${have}/${need} câu — phần chưa đọc bị rút ngắn. Bấm để đọc nốt` : 'Bản nháp theo nhịp gốc — chưa lồng tiếng';
    tcEl.lastChild.textContent = ' / ' + fmtTime(dur, 1);
    const ae = document.activeElement; // don't yank a text field the user is typing in
    const typing = ae && inspBody.contains(ae) && (ae.tagName === 'TEXTAREA' || (ae.tagName === 'INPUT' && ae.type === 'text'));
    if (!typing) renderInspector();
    paintToolbar();
    draw();
    loadPeaks();
  }

  // ---------------------------------------------------------------- mount
  function mount(main) {
    if (!App.analyzed()) {
      add(main, h('div', { class: 'view' }, empty('film', 'Chưa có cảnh để biên tập', 'Hãy phân tích video ở bước Dữ liệu trước.')));
      return;
    }
    if (forJid !== S.jid) { forJid = S.jid; dirty = {}; t = 0; sel = null; zoomed = false; scrollKeep = 0; hist = { undo: 0, redo: 0 }; vstatus = {}; pics.clear(); mainUrl = bgmUrl = ''; for (const k in peaks) delete peaks[k]; }

    cv = h('canvas', { width: 1280, height: 720, onclick: togglePlay });
    g2 = cv.getContext('2d');
    draftEl = h('span', { class: 'badge warn ed-draft', onclick: () => App.go(S.jid, 'voice') }, icon('info', 13), 'Bản nháp theo nhịp gốc — chưa lồng tiếng');
    wrapEl = h('div', { class: 'ed-canvas-wrap' }, cv, draftEl);
    playBtn = h('button', { class: 'ed-play', onclick: togglePlay, 'aria-label': 'Phát / dừng' });
    tcEl = h('div', { class: 'ed-tc' }, '0:00.0', h('small', null, ''));
    const vol = range({ min: 0, max: 1, step: 0.02, value: master, format: () => '', onInput: (v) => { master = v; setVolumes(); } });
    vol.lastChild.remove();

    binBody = h('div', { class: 'ed-panel-body' });
    const binTabs = h('div', { class: 'tabs' });
    const paintTabs = () => { add(clear(binTabs), 
      h('button', { class: binTab === 'shots' ? 'on' : '', onclick: () => { binTab = 'shots'; paintTabs(); renderBin(); } }, icon('image', 15), 'Cảnh'),
      h('button', { class: binTab === 'script' ? 'on' : '', onclick: () => { binTab = 'script'; paintTabs(); renderBin(); } }, icon('subtitle', 15), 'Kịch bản')); };
    paintTabs();
    inspBody = h('div', { class: 'ed-panel-body' });

    const tbtn = (key, ic, tip, fn, label) => (tb[key] = h('button', { class: 'btn ghost ' + (label ? '' : 'icon'), 'data-tip': tip, 'data-tip-pos': 'top', onclick: fn }, icon(ic, 17), label || null));
    zoomInp = h('input', { type: 'range', min: 0, max: 100, value: 0, oninput: () => { zoomed = true; calcMinPps(); setZoom(minPps * Math.pow(Math.max(MAX_PPS, minPps * 1.01) / minPps, zoomInp.value / 100)); } });
    const toolbar = h('div', { class: 'ed-toolbar' },
      tbtn('undo', 'undo', 'Hoàn tác (Ctrl+Z)', () => step('undo')), tbtn('redo', 'redo', 'Làm lại (Ctrl+Y)', () => step('redo')),
      h('span', { class: 'tb-sep' }),
      tbtn('split', 'scissors', 'Tách cảnh tại vạch phát (S)', doSplit, 'Tách'),
      tbtn('merge', 'merge', 'Gộp với cảnh sau (M)', doMerge, 'Gộp'),
      tbtn('del', 'trash', 'Xóa cảnh đang chọn (Del)', doDelete, 'Xóa'),
      h('div', { class: 'spacer' }),
      h('button', { class: 'btn ghost icon', 'data-tip': 'Phím tắt', 'data-tip-pos': 'top', onclick: shortcuts }, icon('keyboard', 17)),
      h('span', { class: 'tb-sep' }),
      h('button', { class: 'btn ghost icon', 'data-tip': 'Vừa khung (F)', 'data-tip-pos': 'top', onclick: fitZoom }, icon('fit', 17)),
      h('div', { class: 'ed-zoom' },
        h('button', { class: 'btn ghost icon', 'data-tip': 'Thu nhỏ (−)', 'data-tip-pos': 'top', onclick: () => { zoomed = true; setZoom(pps / 1.35); } }, icon('zoomOut', 17)),
        zoomInp,
        h('button', { class: 'btn ghost icon', 'data-tip': 'Phóng to (+)', 'data-tip-pos': 'left', onclick: () => { zoomed = true; setZoom(pps * 1.35); } }, icon('zoomIn', 17))));

    rulerCv = h('canvas', { class: 'ed-ruler' });
    lanes = { video: h('div', { class: 'lane l-video' }), subs: h('div', { class: 'lane l-subs' }), audio: h('div', { class: 'lane l-audio' }), bgm: h('div', { class: 'lane l-bgm' }) };
    waveCv = { audio: h('canvas'), bgm: null };
    add(lanes.audio, waveCv.audio);
    phEl = h('div', { class: 'ed-playhead' });
    contentEl = h('div', { class: 'ed-content' }, rulerCv, lanes.video, lanes.subs, lanes.audio, lanes.bgm, phEl);
    scrollEl = h('div', { class: 'ed-scroll' }, contentEl);
    headsEl = h('div', { class: 'ed-heads' });

    contentEl.addEventListener('pointerdown', (e) => {
      if (e.button !== 0 || e.target.closest('.clip, .trim, .lane-add')) return;
      const onRuler = e.target === rulerCv;
      const move = (ev) => seek(xToTime(ev.clientX));
      move(e);
      if (!onRuler && sel) select(null);
      contentEl.setPointerCapture(e.pointerId);
      const up = () => { contentEl.removeEventListener('pointermove', move); };
      contentEl.addEventListener('pointermove', move);
      contentEl.addEventListener('pointerup', up, { once: true });
      contentEl.addEventListener('pointercancel', up, { once: true });
    });
    scrollEl.addEventListener('scroll', () => { scrollKeep = scrollEl.scrollLeft; paintLanes(); }, { passive: true });
    scrollEl.addEventListener('wheel', (e) => {
      e.preventDefault();
      if (e.ctrlKey || e.metaKey) { zoomed = true; setZoom(pps * Math.exp(-e.deltaY * 0.0022), e.clientX - scrollEl.getBoundingClientRect().left); }
      else scrollEl.scrollLeft += Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY;
    }, { passive: false });

    const resizer = h('div', { class: 'ed-resizer', title: 'Kéo để đổi chiều cao timeline' });
    resizer.addEventListener('pointerdown', (e) => {
      resizer.setPointerCapture(e.pointerId);
      resizer.classList.add('drag');
      const move = (ev) => {
        const hh = clamp(root.getBoundingClientRect().bottom - ev.clientY, 286, 470);
        root.style.setProperty('--tl-h', hh + 'px');
        root.style.setProperty('--vh', 60 + (hh - 286) + 'px');
      };
      const up = () => { resizer.removeEventListener('pointermove', move); resizer.classList.remove('drag'); };
      resizer.addEventListener('pointermove', move);
      resizer.addEventListener('pointerup', up, { once: true });
    });

    root = h('div', { class: 'ed' },
      h('div', { class: 'ed-top' },
        h('div', { class: 'ed-panel ed-bin' }, binTabs, binBody),
        h('div', { class: 'ed-stage' }, wrapEl,
          h('div', { class: 'ed-transport' },
            h('button', { class: 'btn ghost icon', 'data-tip': 'Điểm cắt trước (↑)', 'data-tip-pos': 'top', onclick: () => jumpCut(-1) }, icon('prev', 18)),
            playBtn,
            h('button', { class: 'btn ghost icon', 'data-tip': 'Điểm cắt sau (↓)', 'data-tip-pos': 'top', onclick: () => jumpCut(1) }, icon('next', 18)),
            tcEl, h('div', { class: 'spacer' }),
            h('div', { class: 'ed-vol', 'data-tip': 'Âm lượng nghe thử', 'data-tip-pos': 'top' }, icon('volume', 17), vol),
            h('button', { class: 'btn primary sm', onclick: () => App.go(S.jid, 'export') }, 'Xuất video', icon('arrowR', 15)))),
        h('div', { class: 'ed-panel ed-insp' }, h('div', { class: 'ed-panel-head' }), inspBody)),
      resizer,
      h('div', { class: 'ed-tl' }, toolbar, h('div', { class: 'ed-tracks' }, headsEl, scrollEl)));
    add(main, root);

    paintPlay();
    refresh();
    scrollEl.scrollLeft = scrollKeep;
    ro = new ResizeObserver(() => { sizeCanvas(); if (!zoomed) fitZoom(); else { calcMinPps(); if (pps < minPps) setZoom(minPps); else { layout(); paintLanes(); } } });
    ro.observe(wrapEl);
    ro.observe(scrollEl);
    document.addEventListener('keydown', onKey);
    loadState();
    loadStatus();
  }

  function unmount() {
    pause();
    document.removeEventListener('keydown', onKey);
    if (ro) ro.disconnect();
    ro = null;
    root = cv = g2 = wrapEl = binBody = inspBody = scrollEl = contentEl = rulerCv = phEl = tcEl = playBtn = zoomInp = headsEl = draftEl = null;
    tb = {};
  }

  App.views.editor = {
    mount,
    unmount,
    onProject() { if (root) refresh(); },
    onTask() {
      const b = App.isBusy();
      if (!root || b === lastBusy) return;
      lastBusy = b; // some inspector buttons are disabled while a task runs
      if (!inspBody.contains(document.activeElement)) renderInspector();
    },
    onTaskEnd() { if (root) { renderInspector(); loadStatus(); } },
  };
})();
