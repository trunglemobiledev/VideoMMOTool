/* VideoMMO Studio — "Cắt dán giấy": paper-collage story videos.
   Home box (idea or narration → project) and the one-page project view: live preview of the
   real stage, scene list, storyboard editor, layout check, narration, export. */
(function () {
  'use strict';
  const App = window.App;
  const { h, $, icon, clear, toast, field, seg, toggle, confirmDialog, empty } = App.ui;
  const api = App.api;
  const add = App.ui.add;
  const C = (jid) => '/api/collage/' + encodeURIComponent(jid);
  const fmt = (t) => { t = Math.max(0, t || 0); return Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0') + '.' + Math.floor((t % 1) * 10); };

  // ---------------------------------------------------------------- home box
  let draft = '', draftTitle = '', draftArticle = '', draftFiles = [];
  const copts = { mode: 'idea', portrait: false, voice: true, seconds: 45 };

  App.collageBox = function () {
    const hasKey = !!(App.state.settings || {}).llm_api_key;
    const mode = hasKey ? copts.mode : 'text';
    const info = h('div', { class: 'hint', style: 'margin:0' });
    const area = h('textarea', { class: 'textarea', rows: 8, spellcheck: false, value: draft,
      style: 'border:0;background:transparent;box-shadow:none;font-size:14.5px;min-height:170px',
      placeholder: mode === 'idea'
        ? 'Viết ý tưởng, AI sẽ viết lời đọc và dàn cảnh…\n\nVí dụ: bạn nhặt được cái ví có 20 triệu và một tấm ảnh gia đình. Giữ lại hay đi tìm người mất?'
        : 'Dán lời đọc vào đây. Mỗi câu thành một cảnh; con số và vài chữ quan trọng của câu tự thành nhãn giấy.\n\nVí dụ:\nSáng nay, tài khoản của bạn tự dưng có thêm 200 triệu. Nhưng chỉ một dòng nội dung chuyển khoản khiến bạn không dám tiêu một đồng.',
      oninput: () => { draft = area.value; paint(); } });
    const titleIn = h('input', { class: 'input', placeholder: 'Tên video (để trống cũng được)', value: draftTitle, oninput: (e) => (draftTitle = e.target.value) });
    const fileIn = h('input', { type: 'file', accept: 'image/*,video/*', multiple: true, style: 'display:none',
      onchange: () => { draftFiles.push(...Array.from(fileIn.files)); fileIn.value = ''; paintFiles(); } });
    const chips = h('div', { class: 'row wrap', style: 'gap:6px;flex:1' });
    function paintFiles() {
      clear(chips);
      draftFiles.forEach((f, i) => add(chips, h('span', { class: 'badge', title: f.name },
        f.name.length > 28 ? f.name.slice(0, 26) + '…' : f.name,
        h('button', { class: 'btn ghost icon sm', style: 'margin-left:2px', onclick: () => { draftFiles.splice(i, 1); paintFiles(); } }, icon('x', 11)))));
    }
    paintFiles();
    const artIn = h('input', { class: 'input', placeholder: 'Link bài viết (tùy chọn) — tool tải nội dung về làm truyện', value: draftArticle,
      oninput: (e) => (draftArticle = e.target.value) });
    const go = h('button', { class: 'btn primary lg', onclick: () => create(mode) }, icon('scissors', 18), 'Dàn cảnh');
    const ex = h('button', { class: 'btn ghost', onclick: () => create('example'), 'data-tip': 'Mở sẵn một video 42 giây để xem cách làm' }, icon('film', 16), 'Mở ví dụ mẫu');
    function paint() {
      const t = draft.replace(/\s+/g, ' ').trim();
      const syl = t ? t.split(' ').length : 0;
      const sents = (t.match(/[.!?…]+(\s|$)/g) || []).length || (t ? 1 : 0);
      info.textContent = !t ? 'Video cắt dán giấy hợp với truyện 30–120 giây, kể ở ngôi "bạn", kết bằng một câu hỏi.'
        : mode === 'idea' ? `${t.length.toLocaleString('vi-VN')} ký tự ý tưởng`
          : `${sents} câu → ${sents} cảnh · khoảng ${Math.max(3, Math.round(syl / 4.6 + sents * 0.4))} giây`;
    }
    async function create(m) {
      if (m !== 'example' && draft.trim().length < 20 && !draftArticle.trim()) { toast('Hãy viết ý tưởng, dán lời đọc hoặc dán link bài viết.', 'err'); area.focus(); return; }
      go.disabled = ex.disabled = true;
      const files = m === 'example' ? [] : draftFiles.slice();
      let r;
      try {
        r = await api.post('/api/collage', { mode: m, text: m === 'example' ? '' : draft, title: m === 'example' ? '' : draftTitle,
          portrait: copts.portrait, voice: copts.voice, seconds: copts.seconds,
          article: m === 'example' ? '' : draftArticle.trim(), attach: files.length > 0 });
      } catch (e) {
        toast(e.message, 'err');
        go.disabled = ex.disabled = false;
        return;
      }
      if (files.length) {  // pictures/videos first, then let the server write the storyboard with them
        for (const f of files) {
          try { await api.upload(C(r.id) + '/attach', f); } catch (e) { toast(f.name + ': ' + e.message, 'err'); }
        }
        try { await api.post(C(r.id) + '/write', {}); } catch (e) { toast(e.message, 'err'); }
      }
      if (m !== 'example') { draft = ''; draftTitle = ''; draftArticle = ''; draftFiles = []; }
      App.go(r.id, 'collage');
    }
    const sel = (key, items) => h('select', { class: 'select', onchange: (e) => { const v = e.target.value; copts[key] = v === 'true' ? true : v === 'false' ? false : isNaN(+v) ? v : +v; if (key === 'mode') App.collageRedraw && App.collageRedraw(); } },
      items.map(([v, l]) => h('option', { value: String(v), selected: String(copts[key]) === String(v) }, l)));
    paint();
    return h('div', { class: 'url-box', style: 'padding:12px' },
      h('div', { class: 'row', style: 'gap:8px;margin-bottom:6px' }, titleIn),
      h('div', { style: 'border:1px solid var(--line);border-radius:10px;background:var(--bg-1)' }, area),
      h('div', { class: 'row wrap', style: 'gap:8px;margin:8px 2px 2px' }, fileIn,
        h('button', { class: 'btn ghost sm', onclick: () => fileIn.click() }, icon('upload', 15), 'Ảnh / video đính kèm…'), chips),
      h('div', { style: 'margin:6px 2px' }, artIn),
      h('div', { class: 'hint', style: 'margin:0 2px 2px' },
        'Ảnh và video đính kèm thành sticker cắt dán trong cảnh; link bài viết được tải nội dung về làm truyện. File gốc vẫn được lưu trong dự án.'),
      h('div', { class: 'row', style: 'margin:8px 2px 2px' }, h('div', { class: 'grow' }, info)),
      h('div', { class: 'url-adv' },
        hasKey ? field('Bạn đang có', sel('mode', [['idea', 'Ý tưởng · AI viết lời đọc'], ['text', 'Lời đọc viết sẵn']])) : null,
        field('Khung hình', sel('portrait', [[false, 'Ngang 16:9 (YouTube)'], [true, 'Dọc 9:16 (TikTok, Shorts, Reels)']])),
        hasKey && mode === 'idea' ? field('Thời lượng', sel('seconds', [[30, 'Khoảng 30 giây'], [45, 'Khoảng 45 giây'], [60, 'Khoảng 60 giây'], [90, 'Khoảng 90 giây']])) : null,
        field('Lời đọc', sel('voice', [[true, 'Có · giọng OmniVoice'], [false, 'Không · chỉ chữ và tiếng động']]), 'Lồng tiếng ở trang dự án, sau khi bạn đã ưng các cảnh')),
      hasKey ? null : h('div', { class: 'notice warn', style: 'margin:8px 2px' }, icon('alert', 17), h('div', null,
        'Chưa có API key AI nên Studio không tự viết truyện được: hãy dán sẵn lời đọc, Studio dàn cảnh tự động và bạn chỉnh lại sau. ',
        h('a', { href: '#', onclick: (ev) => { ev.preventDefault(); App.openSettings && App.openSettings(); } }, 'Nhập key ở Cài đặt'))),
      h('div', { class: 'row', style: 'justify-content:flex-end;margin-top:8px;gap:8px' }, ex, go));
  };

  // ---------------------------------------------------------------- project view
  let root = null, jid = null, st = null, frame = null, ready = false;
  let t = 0, playing = false, raf = 0, clock0 = 0, base = 0, aud = {}, resolution = '1080', showJson = false, editor = null;
  let els = {};

  function mount(main) {
    jid = App.state.jid;
    st = null; ready = false; t = 0; playing = false; editor = null;
    root = h('div', { class: 'view collage' }, h('div', { class: 'page wide' }, h('div', { class: 'cl-body' }, waiting('Đang mở dự án…'))));
    add(main, root);
    load();
  }
  function unmount() { stop(); root = null; frame = null; st = null; aud = {}; }
  const body = () => root && $('.cl-body', root);
  const waiting = (text) => h('div', { class: 'card', style: 'padding:40px;text-align:center' }, h('span', { class: 'spinner' }), h('p', { class: 'muted', style: 'margin-top:12px' }, text));

  async function load(keepTime) {
    if (!root) return;
    const id = jid;
    let r;
    try { r = await api.get(C(id)); } catch (e) { if (root && id === jid) { clear(body()); add(body(), h('div', { class: 'notice err' }, icon('alert', 17), e.message)); } return; }
    if (!root || id !== jid) return;
    if (r.pending) {
      clear(body());
      add(body(), App.isBusy() ? waiting('Đang viết kịch bản và dàn cảnh… Việc này mất từ vài giây tới một hai phút.')
        : h('div', { class: 'notice err' }, icon('alert', 17), 'Dự án chưa có storyboard. Tác vụ dàn cảnh đã dừng giữa chừng; hãy xem nhật ký ở góc trên rồi tạo lại dự án.'));
      return;
    }
    apply(r, keepTime);
  }

  function apply(r, keepTime) {
    stop();
    st = r;
    if (!keepTime) t = 0;
    t = Math.min(t, st.plan.duration);
    draw();
  }

  // ---- player
  function stop() {
    playing = false;
    cancelAnimationFrame(raf);
    Object.values(aud).forEach((a) => { try { a.pause(); } catch (e) { /* not loaded */ } });
    if (els.play) { clear(els.play); add(els.play, icon('play', 18)); }
  }
  function show(time) {
    t = Math.max(0, Math.min(st.plan.duration, time));
    if (ready && frame && frame.contentWindow && frame.contentWindow.seek) frame.contentWindow.seek(t);
    if (els.slider) { els.slider.value = t; els.slider.style.setProperty('--p', (st.plan.duration ? (t / st.plan.duration) * 100 : 0) + '%'); }
    if (els.time) els.time.textContent = fmt(t) + ' / ' + fmt(st.plan.duration);
    if (els.scenes) {
      const cur = st.plan.scenes.findIndex((s) => t >= s.start && t < s.start + s.dur);
      [...els.scenes.children].forEach((el, i) => el.classList.toggle('on', i === cur));
    }
  }
  function play() {
    if (!st || !ready) return;
    if (playing) { stop(); return; }
    if (t >= st.plan.duration - 0.05) t = 0;
    playing = true;
    clear(els.play); add(els.play, icon('pause', 18));
    base = t; clock0 = performance.now();
    Object.values(aud).forEach((a) => { try { a.currentTime = t; a.play().catch(() => {}); } catch (e) { /* no sound: the picture still plays */ } });
    const step = () => {
      if (!playing || !root) return;
      const now = base + (performance.now() - clock0) / 1000;
      if (now >= st.plan.duration) { show(st.plan.duration); stop(); return; }
      show(now);
      raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
  }

  // ---- drawing
  function draw() {
    const b = body();
    if (!b) return;
    const p = st.plan, portrait = p.height > p.width;
    clear(b);
    els = {};
    ready = false;
    aud = {};
    if (st.audio.sfx) aud.sfx = new Audio(st.audio.sfx);
    if (st.audio.narr) aud.narr = new Audio(st.audio.narr);

    frame = h('iframe', { src: '/collage-player.html?v=' + Date.now(), title: 'Xem thử', class: 'cl-frame' });
    frame.addEventListener('load', async () => {
      try {
        const info = await frame.contentWindow.loadPlan(st.plan);
        ready = true;
        if (els.font) els.font.textContent = info && info.font ? 'Phông: ' + info.font : '';
        show(t || Math.min(p.duration, (p.scenes[0] || { dur: 2 }).dur - 0.1));
      } catch (e) { toast('Không dựng được khung xem thử: ' + e.message, 'err'); }
    });
    els.play = h('button', { class: 'btn icon', onclick: play, 'data-tip': 'Phát / dừng (phím cách)' }, icon('play', 18));
    els.slider = h('input', { type: 'range', min: 0, max: p.duration, step: 0.01, value: t, class: 'cl-slider', oninput: (e) => { stop(); show(+e.target.value); } });
    els.time = h('span', { class: 'mono muted', style: 'font-size:12.5px;white-space:nowrap' }, '');
    els.font = h('span', { class: 'dim', style: 'font-size:12px' }, '');

    const v = st.voice, s = st.stats, busy = App.isBusy();
    const voiceBtn = !v.wanted ? null
      : h('button', { class: 'btn' + (v.done ? '' : ' primary'), disabled: busy, onclick: runVoice }, icon('mic', 16),
        v.done ? 'Đọc lại' : v.stale.length && v.stale.length < s.scenes ? `Đọc lại ${v.stale.length} câu đã đổi` : 'Lồng tiếng');
    const status = h('div', { class: 'row wrap', style: 'gap:8px' },
      h('span', { class: 'badge' }, `${s.scenes} cảnh`),
      h('span', { class: 'badge' }, `${s.duration.toFixed(1)} giây${s.estimated ? ' (ước lượng)' : ''}`),
      h('span', { class: 'badge' }, `${p.width}×${p.height}`),
      !v.wanted ? h('span', { class: 'badge' }, 'Không lời đọc')
        : v.done ? h('span', { class: 'badge teal' }, 'Đã lồng tiếng')
          : h('span', { class: 'badge accent' }, v.stale.length < s.scenes && v.stale.length ? `${v.stale.length} câu chưa đọc lại` : 'Chưa lồng tiếng'),
      h('span', { class: 'grow' }), els.font);

    const left = h('div', { class: 'cl-left' },
      h('div', { class: 'cl-stage' + (portrait ? ' portrait' : ''), style: `aspect-ratio:${p.width}/${p.height}` }, frame),
      h('div', { class: 'row', style: 'gap:10px;margin-top:10px' }, els.play, els.slider, els.time),
      h('div', { style: 'margin-top:12px' }, status),
      h('div', { class: 'cl-actions' },
        h('button', { class: 'btn', disabled: busy, onclick: runCheck, 'data-tip': 'Chụp từng cảnh và tìm chữ tràn khung, nhãn đè nhau' }, icon('eye', 16), 'Kiểm tra bố cục'),
        voiceBtn,
        h('span', { class: 'grow' }),
        h('select', { class: 'select', style: 'width:auto', onchange: (e) => (resolution = e.target.value) },
          [['1080', portrait ? '1080×1920' : '1920×1080'], ['720', portrait ? '720×1280 (nhanh)' : '1280×720 (nhanh)']].map(([val, l]) => h('option', { value: val, selected: resolution === val }, l))),
        h('button', { class: 'btn primary', disabled: busy, onclick: runRender }, icon('export', 16), 'Xuất video')),
      h('div', { class: 'row', style: 'margin-top:8px' },
        toggle('Có lời đọc', v.wanted, setVoice, v.wanted ? 'Giọng OmniVoice, chạy trên máy này' : 'Chỉ chữ trên hình và tiếng động')),
      warningsCard(),
      outputCard(),
      sheetsCard());

    els.scenes = h('div', { class: 'cl-scenes' }, p.scenes.map((sc, i) => {
      const ch = p.chapters.find((c) => Math.abs(c.start - sc.start) < 0.01);
      return h('button', { class: 'cl-scene', onclick: () => { stop(); show(sc.start + sc.dur - 0.08); } },
        h('span', { class: 'mono n' }, String(i + 1).padStart(2, '0')),
        h('span', { class: 'grow' },
          ch ? h('b', { class: 'ch' }, `${ch.label} · ${ch.title}`) : null,
          h('span', { class: 'say' }, sc.say || '(không lời)')),
        h('span', { class: 'mono muted d' }, sc.dur.toFixed(1) + ' s'));
    }));

    const right = h('div', { class: 'cl-right' },
      h('div', { class: 'row', style: 'margin-bottom:8px' },
        h('h3', { class: 'grow', style: 'font-size:15px' }, showJson ? 'Storyboard (JSON)' : 'Các cảnh'),
        seg([{ value: 'scenes', label: 'Cảnh', icon: 'list' }, { value: 'json', label: 'Sửa storyboard', icon: 'keyboard' }], showJson ? 'json' : 'scenes', (val) => { showJson = val === 'json'; draw(); })),
      showJson ? jsonEditor() : els.scenes,
      showJson ? null : h('p', { class: 'hint', style: 'margin-top:10px' }, 'Bấm một cảnh để xem khung cuối của nó. Muốn đổi lời đọc, chữ trên nhãn hay vị trí thì mở "Sửa storyboard".'));

    add(b, h('div', { class: 'cl-grid' + (portrait ? ' portrait' : '') }, left, right));
    show(t);
  }

  function warningsCard() {
    const lay = st.layout;
    const list = [...new Set([...st.warnings, ...((lay && lay.warnings) || [])])];
    if (!list.length) {
      return lay ? h('div', { class: 'notice ok', style: 'margin-top:14px' }, icon('check', 17), 'Đã kiểm tra bố cục: không có chữ tràn khung hay nhãn đè nhau.') : null;
    }
    return h('div', { class: 'notice warn', style: 'margin-top:14px;align-items:flex-start' }, icon('alert', 17),
      h('div', null, h('b', null, `${list.length} chỗ cần xem lại`), h('ul', { class: 'cl-warn' }, list.map((w) => h('li', null, w)))));
  }

  function outputCard() {
    if (!st.output) return null;
    const r = st.render || {};
    return h('div', { class: 'card', style: 'margin-top:14px;padding:14px' },
      h('div', { class: 'row', style: 'margin-bottom:10px' },
        h('b', { class: 'grow' }, 'Video đã xuất' + (r.resolution ? ` · ${r.resolution}p` : ''),
          r.stale ? h('span', { class: 'badge warn', style: 'margin-left:8px' }, 'Chưa có thay đổi mới nhất') : null),
        h('a', { class: 'btn sm', href: st.output, download: (App.state.project.meta.title || 'video') + '.mp4' }, icon('download', 15), 'Tải về')),
      h('video', { src: st.output, controls: true, preload: 'metadata', style: 'width:100%;border-radius:8px;background:#000;max-height:60vh' }),
      (r.warnings || []).length ? h('p', { class: 'hint', style: 'margin-top:8px' }, 'Lúc dựng có ghi chú: ' + r.warnings.join(' · ')) : null);
  }

  function sheetsCard() {
    const lay = st.layout;
    if (!lay || !(lay.sheets || []).length) return null;
    return h('details', { class: 'card', style: 'margin-top:14px;padding:12px 14px' },
      h('summary', { style: 'cursor:pointer;font-weight:600' }, 'Ảnh thử từng cảnh'),
      lay.sheets.map((rel) => h('img', { src: api.ws(jid, rel, Math.round(lay.at || 0)), loading: 'lazy', alt: 'Ảnh thử', style: 'width:100%;margin-top:10px;border-radius:8px' })));
  }

  function jsonEditor() {
    editor = h('textarea', { class: 'textarea mono cl-json', spellcheck: false, value: st.text,
      onkeydown: (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') { e.preventDefault(); save(); }
        if (e.key === 'Tab') { e.preventDefault(); const a = editor.selectionStart; editor.setRangeText('  ', a, editor.selectionEnd, 'end'); }
      } });
    return h('div', null, editor,
      h('p', { class: 'hint', style: 'margin:8px 0 0' }, 'Mỗi cảnh: "say" là câu đọc, "items" là chữ và hình; "cue" là cụm từ trong câu đọc mà nhãn hiện theo. Ctrl+S để lưu.'),
      h('div', { class: 'row', style: 'margin-top:8px;justify-content:flex-end' },
        h('button', { class: 'btn ghost sm', onclick: () => { editor.value = st.text; } }, icon('undo', 15), 'Bỏ thay đổi'),
        h('button', { class: 'btn primary sm', onclick: save }, icon('check', 15), 'Lưu và xem lại')));
  }

  // ---- actions
  async function save() {
    if (!editor) return;
    if (App.isBusy()) { toast(`Đang chạy "${App.busyName()}". Hãy đợi xong rồi lưu.`, 'info'); return; }
    try {
      const r = await api.post(C(jid) + '/storyboard', { text: editor.value });
      toast('Đã lưu storyboard', 'ok');
      apply(r, true);
      App.refreshProject(true).catch(() => {});
    } catch (e) { toast(e.message, 'err', 9000); }
  }
  async function setVoice(on) {
    try { apply(await api.post(C(jid) + '/options', { voice: on }), true); } catch (e) { toast(e.message, 'err'); draw(); }
  }
  const runCheck = () => { stop(); App.runTask(() => api.post(C(jid) + '/check')).then((ok) => ok && draw()); };
  const runRender = () => { stop(); App.runTask(() => api.post(C(jid) + '/render', { resolution })).then((ok) => ok && draw()); };
  async function runVoice() {
    stop();
    let allow = false;
    if (!st.voice.model_ready) {
      allow = await confirmDialog('Tải mô hình giọng đọc?', 'Máy này chưa có mô hình OmniVoice. Studio sẽ tải khoảng 3,3 GB về máy (một lần), sau đó giọng đọc chạy hoàn toàn trên máy bạn.', { ok: 'Tải và lồng tiếng' });
      if (!allow) return;
    }
    App.runTask(() => api.post(C(jid) + '/voice', { allow_download: allow })).then((ok) => ok && draw());
  }

  function onKey(e) {
    if (!root || e.target.closest('textarea, input, select, [contenteditable]')) return;
    if (e.code === 'Space') { e.preventDefault(); play(); }
  }
  document.addEventListener('keydown', onKey);

  App.views.collage = {
    mount, unmount,
    onTaskEnd() { load(true); },
    onTask(task) { if (st && task && task.state === 'running' && root && !$('.cl-actions .btn[disabled]', root)) draw(); },
  };
})();
