/* VideoMMO Studio — step 3 "Giọng đọc": pick/lock a voice, edit the script, generate narration. */
(function () {
  'use strict';
  const App = window.App;
  const { h, $, icon, clear, toast, fmtTime, fmtDur, confirmDialog, seg, range, field, pickFile, autosize, debounce } = App.ui;
  const api = App.api;
  const add = App.ui.add;
  const S = App.state;

  const LABELS = {
    male: 'Nam', female: 'Nữ', child: 'Trẻ em', teenager: 'Thiếu niên', 'young adult': 'Thanh niên', 'middle-aged': 'Trung niên', elderly: 'Cao tuổi',
    'very low pitch': 'Rất trầm', 'low pitch': 'Trầm', 'moderate pitch': 'Vừa', 'high pitch': 'Cao', 'very high pitch': 'Rất cao', whisper: 'Thì thầm',
  };
  const GROUPS = { gender: 'Giới tính', age: 'Độ tuổi', pitch: 'Cao độ', style: 'Kiểu đọc' };
  const SAMPLE_VI = 'Người già ở quê tôi tin rằng người chết sẽ đầu thai.';
  const sampleFor = () => (((S.settings || {}).voice_samples || {})[(S.project && S.project.lang) || 'vi']) || SAMPLE_VI;
  let SAMPLE = SAMPLE_VI;

  let root, side, rowsEl, bar;
  let initedFor = null, uiMode = 'design', design = {}, sample = SAMPLE, refFile = null, refText = '';
  let status = {}, counts = null, edits = new Map();
  const player = new Audio();
  let playingId = null;

  const V = () => (S.project && S.project.voice) || {};
  const J = () => api.J(S.jid);

  function initState() {
    const v = V();
    design = {};
    const items = (S.settings && S.settings.instruct_items) || {};
    (v.instruct || '').split(',').map((x) => x.trim()).filter(Boolean).forEach((tok) => {
      for (const g in items) if (items[g].includes(tok)) design[g] = tok;
    });
    uiMode = v.mode === 'design' || v.locked ? 'design' : v.mode === 'clone' ? 'upload' : 'random';
    edits = new Map();
    SAMPLE = sampleFor();
    sample = SAMPLE;
    refFile = null;
    refText = '';
    status = {};
    counts = null;
    initedFor = S.jid;
  }
  const instructStr = () => ['gender', 'age', 'pitch', 'style'].map((g) => design[g]).filter(Boolean).join(', ');

  function mount(main) {
    if (initedFor !== S.jid) initState();
    side = h('aside', { class: 'pane-side' });
    bar = h('div', { class: 'pane-toolbar' });
    rowsEl = h('div', { class: 'card', style: 'overflow:hidden' });
    root = h('div', { class: 'view', style: 'overflow:hidden' },
      h('div', { class: 'pane-layout' }, side,
        h('div', { class: 'pane-main' }, bar, h('div', { class: 'pane-content' }, rowsEl,
          App.nextBar('Giọng đọc xong rồi? Mở trình biên tập để xem thử, cắt ghép cảnh và chỉnh phụ đề.', 'Mở Biên tập', 'editor')))));
    add(main, root);
    renderSide();
    renderBar();
    renderRows();
    loadStatus();
  }

  async function loadStatus() {
    try {
      const r = await api.get(J() + '/editor/voice-status');
      status = r.status || {};
      counts = r.counts;
    } catch (e) {
      status = {};
      counts = null;
      (S.project.segments || []).forEach((g) => { status[g.id] = !(g.text || '').trim() ? 'skip' : g.tts ? 'ok' : 'missing'; });
    }
    if (!root) return;
    renderBar();
    renderSide();
    paintStatus();
  }

  const cfg = debounce(async (patch) => {
    try {
      const v = await api.post(J() + '/voice/config', patch);
      S.project.voice = v;
      if ('timing' in patch || 'pause_scale' in patch) { await App.refreshProject(true); }
      loadStatus();
    } catch (e) { toast(e.message, 'err'); }
  }, 350);

  // ---------------------------------------------------------------- side: voice setup
  function renderSide() {
    if (!side) return;
    const keep = side.scrollTop;
    clear(side);
    const v = V(), busy = App.isBusy();
    const items = (S.settings && S.settings.instruct_items) || {};

    const src = h('div', { class: 'side-group' }, h('div', { class: 'section-title' }, 'Giọng đọc'));
    const lang = (S.project && S.project.lang) || 'vi';
    if (sample === SAMPLE && SAMPLE !== sampleFor()) { SAMPLE = sampleFor(); sample = SAMPLE; } // language switched
    if (lang !== 'vi') add(src, h('div', { class: 'ai-hint' }, icon('sparkle', 15), h('div', { class: 'grow' }, h('b', null, 'Đọc bằng ' + (((S.settings || {}).langs || {})[lang] || lang)), h('div', { class: 'hint' }, 'Kịch bản đã được AI dịch. Có thể giữ giọng đã chốt: OmniVoice đọc giọng đó bằng ngôn ngữ mới.'))));
    if (v.locked) {
      const origin = v.ref_origin === 'upload' ? 'Giọng mẫu bạn tải lên' : v.ref_origin === 'design' ? 'Giọng thiết kế' : 'Giọng đã nghe thử';
      add(src, 
        h('div', { class: 'voice-locked' }, h('span', { class: 'vl-ic' }, icon('lock', 18)),
          h('div', { class: 'grow' }, h('b', null, 'Đã chốt giọng'), h('div', { class: 'hint' }, `${origin} · mọi câu sẽ đọc cùng một giọng`))),
        h('div', { class: 'audio-pill' }, h('audio', { controls: true, preload: 'metadata', src: api.ws(S.jid, v.ref_audio || 'voice/ref.wav', v.v || 0) })),
        h('button', { class: 'btn', disabled: busy, onclick: unlock }, icon('unlock', 16), 'Đổi giọng khác'));
    } else {
      add(src, 
        seg([{ value: 'design', label: 'Thiết kế', icon: 'sliders' }, { value: 'upload', label: 'Giọng mẫu', icon: 'upload' }, { value: 'random', label: 'Ngẫu nhiên', icon: 'shuffle' }],
          uiMode, (m) => { uiMode = m; if (m === 'design') cfg({ mode: 'design', instruct: instructStr() }); if (m === 'random') cfg({ mode: 'auto', instruct: '' }); renderSide(); }, 'block'));
      if (uiMode === 'design') {
        const sug = v.suggested;
        if (sug && sug.instruct) {
          const toks = sug.instruct.split(',').map((x) => x.trim()).filter(Boolean);
          const same = toks.join(', ') === instructStr() && Math.abs((v.speed || 1) - sug.speed) < 0.001;
          add(src, h('div', { class: 'ai-hint' }, icon('sparkle', 15),
            h('div', { class: 'grow' }, h('b', null, 'AI gợi ý: '), toks.map((x) => LABELS[x] || x).join(' · ') + ' · ' + (+sug.speed).toFixed(2) + '×',
              sug.notes ? h('div', { class: 'hint' }, sug.notes) : null),
            same ? h('span', { class: 'badge ok' }, 'Đang dùng') : h('button', { class: 'btn sm', onclick: () => {
              design = {};
              toks.forEach((tok) => { for (const g in items) if ((items[g] || []).includes(tok)) design[g] = tok; });
              S.project.voice.speed = sug.speed;
              cfg({ mode: 'design', instruct: instructStr(), speed: sug.speed });
              renderSide();
            } }, 'Dùng')));
        }
        Object.keys(GROUPS).forEach((g) => {
          if (!(items[g] || []).length) return;
          add(src, field(GROUPS[g], h('div', { class: 'chips' }, items[g].map((tok) =>
            h('button', { class: 'chip' + (design[g] === tok ? ' on' : ''), onclick: () => { design[g] = design[g] === tok ? null : tok; cfg({ mode: 'design', instruct: instructStr() }); renderSide(); } }, LABELS[tok] || tok)))));
        });
        add(src, h('div', { class: 'hint' }, 'Mẹo: thiết kế → Nghe thử → Chốt giọng, để mọi câu giữ đúng một chất giọng.'));
      } else if (uiMode === 'upload') {
        add(src, 
          h('button', { class: 'btn', onclick: async () => { const f = await pickFile('audio/*'); if (f) { refFile = f; renderSide(); } } }, icon('upload', 16), refFile ? refFile.name : 'Chọn file ghi âm (3–10 giây)…'),
          field('Lời trong đoạn ghi âm', h('textarea', { class: 'textarea', rows: 2, placeholder: 'Gõ đúng câu được nói trong file', value: refText, oninput: (e) => (refText = e.target.value) }), 'Bỏ trống sẽ phải tự nhận dạng, rất chậm trên CPU.'),
          h('div', { class: 'notice warn' }, icon('alert', 17), h('div', null, 'Chỉ dùng giọng của chính bạn hoặc giọng bạn được phép dùng.')),
          h('button', { class: 'btn primary', disabled: !refFile || busy, onclick: uploadRef }, icon('lock', 16), 'Tải lên và chốt giọng'));
      } else {
        add(src, h('div', { class: 'hint' }, 'Để model tự chọn giọng. Nên Nghe thử rồi Chốt giọng, nếu không mỗi câu có thể ra một giọng khác.'));
      }
    }

    // story projects (or any script with dialogue): which lines are read aloud
    const segsAll = S.project.segments || [];
    const nDlg = segsAll.filter((g) => (g.speaker || 'narrator') !== 'narrator' && g.speaker !== 'mixed').length;
    let dlg = null;
    if (nDlg || App.isText()) {
      const cur = (S.project.text_opts || {}).voice_mode || (segsAll.some((g) => g.mute) ? (segsAll.every((g) => g.mute || !(g.text || '').trim()) ? 'none' : 'narration') : 'all');
      dlg = h('div', { class: 'side-group' }, h('div', { class: 'section-title' }, 'Lời thoại'),
        h('select', { class: 'select', disabled: busy, onchange: async (e) => {
          try {
            const r = await api.post(J() + '/dialog-voice', { mode: e.target.value });
            S.project = r.project;
            toast(e.target.value === 'none' ? 'Video chỉ hiện chữ, không đọc' : e.target.value === 'all' ? 'Giọng kể đọc cả lời thoại' : 'Lời thoại hiện bằng chữ, không đọc', 'ok');
            loadStatus();
          } catch (err) { toast(err.message, 'err'); }
        } }, [['narration', 'Đọc lời kể · thoại hiện chữ'], ['all', 'Đọc cả lời kể và thoại'], ['none', 'Không đọc · chỉ hiện chữ']].map(([val, l]) => h('option', { value: val, selected: cur === val }, l))),
        h('div', { class: 'hint' }, `${nDlg} câu thoại. Câu không đọc sẽ hiện thành bong bóng chữ / khung thoại trong thời gian người xem đọc kịp.`));
    }

    const lp = v.last_preview;
    const prev = h('div', { class: 'side-group' },
      h('div', { class: 'section-title' }, 'Nghe thử'),
      h('textarea', { class: 'textarea', rows: 2, value: sample, oninput: (e) => (sample = e.target.value) }),
      h('button', { class: 'btn', disabled: busy, onclick: preview }, icon('play', 15), 'Nghe thử câu này'),
      lp ? h('div', { class: 'audio-pill' }, h('audio', { id: 'prev-audio', controls: true, preload: 'metadata', src: api.ws(S.jid, lp.file) })) : null,
      lp && !v.locked ? h('button', { class: 'btn primary', disabled: busy, onclick: lock }, icon('lock', 16), 'Chốt giọng này') : null);

    const timing = v.timing || 'natural';
    const how = h('div', { class: 'side-group' },
      h('div', { class: 'section-title' }, 'Cách đọc'),
      field('Tốc độ', range({ min: 0.7, max: 1.3, step: 0.05, value: v.speed || 1, format: (x) => x.toFixed(2) + '×', onChange: (x) => cfg({ speed: x }) }), 'Giọng kể chuyện thường hợp 0,90–0,95×.'),
      field('Chất lượng', seg([{ value: 16, label: 'Nhanh' }, { value: 32, label: 'Đẹp' }, { value: 48, label: 'Rất đẹp' }], v.num_step || 32, (x) => cfg({ num_step: +x }), 'block')),
      field('Nhịp', seg([{ value: 'natural', label: 'Tự nhiên' }, { value: 'match', label: 'Khớp bản gốc' }], timing, (x) => { S.project.voice.timing = x; cfg({ timing: x }); renderSide(); }, 'block'),
        timing === 'natural' ? 'Đọc tự nhiên; hình tự co giãn theo lời đọc.' : 'Ép mỗi câu dài đúng bằng câu gốc.'),
      timing === 'natural' ? field('Khoảng nghỉ giữa các câu', range({ min: 0.4, max: 2, step: 0.1, value: v.pause_scale || 1, format: (x) => x.toFixed(1) + '×', onChange: (x) => cfg({ pause_scale: x }) })) : null);

    const need = counts ? counts.missing + counts.stale : null;
    const total = counts ? counts.ok + counts.missing + counts.stale : (S.project.segments || []).length;
    const acts = h('div', { class: 'side-actions' },
      !v.locked ? h('div', { class: 'hint' }, 'Chưa chốt giọng — mỗi câu có thể ra giọng hơi khác nhau.') : null,
      h('button', { class: 'btn primary lg block', disabled: busy || need === 0, onclick: () => generate(false) }, icon('mic', 18),
        need === 0 ? 'Đã lồng tiếng đủ' : need != null && need < total ? `Đọc ${need} câu còn thiếu` : 'Lồng tiếng toàn bộ'),
      counts && counts.ok ? h('button', { class: 'btn block', disabled: busy, onclick: () => generate(true) }, icon('refresh', 15), 'Đọc lại tất cả từ đầu') : null,
      busy ? h('div', { class: 'hint' }, `Đang chạy: ${App.busyName()}…`) : h('div', { class: 'hint' }, 'Máy không có GPU sẽ đọc khá chậm; có thể dùng OmniVoice URL trong Cài đặt.'));
    add(side, src, dlg, prev, how, acts);
    side.scrollTop = keep;
  }

  async function preview() {
    await App.runTask(() => api.post(J() + '/voice/preview', { text: sample.trim() || SAMPLE }));
    renderSide();
  }
  async function lock() {
    try { S.project.voice = await api.post(J() + '/voice/lock'); toast('Đã chốt giọng', 'ok'); renderSide(); loadStatus(); } catch (e) { toast(e.message, 'err'); }
  }
  async function unlock() {
    const ok = await confirmDialog('Đổi giọng khác?', 'Bỏ chốt giọng hiện tại. Các câu đã đọc vẫn được giữ, nhưng sẽ cần đọc lại để khớp với giọng mới.', { ok: 'Bỏ chốt' });
    if (!ok) return;
    try { S.project.voice = await api.post(J() + '/voice/unlock'); uiMode = 'design'; renderSide(); loadStatus(); } catch (e) { toast(e.message, 'err'); }
  }
  async function uploadRef() {
    try {
      const r = await api.upload(J() + '/voice/ref', refFile, { ref_text: refText });
      if (r.warning) toast(r.warning, 'info', 6000);
      toast('Đã chốt giọng mẫu của bạn', 'ok');
      refFile = null;
      await App.refreshProject();
    } catch (e) { toast(e.message, 'err'); }
  }
  async function generate(force) {
    if (force && !(await confirmDialog('Đọc lại tất cả?', 'Mọi câu sẽ được đọc lại từ đầu bằng giọng và cách đọc hiện tại. Việc này có thể mất khá lâu.', { ok: 'Đọc lại tất cả' }))) return;
    if (edits.size && !(await save())) return;
    await App.runTask(() => api.post(J() + '/voice/generate', force ? { force: true } : {}));
    renderSide();
  }

  // ---------------------------------------------------------------- main: script
  function renderBar() {
    if (!bar) return;
    clear(bar);
    const p = S.project, tl = p.timeline;
    const total = (p.segments || []).length;
    add(bar, 
      h('b', null, 'Kịch bản'),
      h('span', { class: 'badge' }, `${total} câu`),
      counts ? h('span', { class: 'badge ok' }, `${counts.ok} đã đọc`) : null,
      counts && counts.stale ? h('span', { class: 'badge warn' }, `${counts.stale} cần đọc lại`) : null,
      counts && counts.missing ? h('span', { class: 'badge' }, `${counts.missing} chưa đọc`) : null,
      tl ? h('span', { class: 'badge teal' }, `Bản mới dài ${fmtTime(tl.total)} (gốc ${fmtTime((p.meta || {}).duration)})`) : null,
      h('div', { class: 'spacer' }),
      tl ? h('audio', { controls: true, preload: 'metadata', style: 'height:32px;width:260px', src: api.ws(S.jid, 'voice/narration.wav', Math.round(p.updated || 0)) }) : null,
      h('button', { class: 'btn sm ghost', onclick: resetText, 'data-tip': 'Trả mọi câu về lời gốc', 'data-tip-pos': 'left' }, icon('undo', 15), 'Lời gốc'),
      h('button', { class: 'btn sm ' + (edits.size ? 'primary' : ''), id: 'save-btn', disabled: !edits.size, onclick: save }, icon('check', 15), edits.size ? `Lưu ${edits.size} câu đã sửa` : 'Đã lưu'));
  }

  function renderRows() {
    if (!rowsEl) return;
    clear(rowsEl);
    const segs = S.project.segments || [];
    if (!segs.length) { add(rowsEl, App.ui.empty('subtitle', 'Chưa có lời kể', 'Video không có phụ đề và chưa nhận dạng được giọng nói.')); return; }
    add(rowsEl, h('div', { class: 'hint', style: 'padding:10px 14px;border-bottom:1px solid var(--line)' },
      'Sửa trực tiếp từng câu. Để trống một câu = bỏ câu đó khỏi video. Chỉ những câu đã đổi mới phải đọc lại. Chèn [sigh] để có tiếng thở dài.'));
    segs.forEach((g) => {
      const ta = autosize(h('textarea', { rows: 1, value: edits.has(g.id) ? edits.get(g.id) : g.text || '', spellcheck: false,
        oninput: () => {
          if (ta.value.trim() === (g.text || '').trim()) edits.delete(g.id); else edits.set(g.id, ta.value);
          row.classList.toggle('changed', edits.has(g.id));
          row.classList.toggle('skipped', !ta.value.trim());
          paintSave();
        } }));
      const row = h('div', { class: 'script-row' + (edits.has(g.id) ? ' changed' : '') + (!(g.text || '').trim() ? ' skipped' : ''), dataset: { id: g.id } },
        h('span', { class: 't' }, fmtTime(g.start, true)), ta, h('div', { class: 'acts' }));
      add(rowsEl, row);
    });
    paintStatus();
  }

  function paintSave() {
    const b = bar && $('#save-btn', bar);
    if (!b) return;
    b.disabled = !edits.size;
    b.className = 'btn sm ' + (edits.size ? 'primary' : '');
    b.lastChild.textContent = edits.size ? `Lưu ${edits.size} câu đã sửa` : 'Đã lưu';
  }

  function paintStatus() {
    if (!rowsEl) return;
    const byId = {};
    (S.project.segments || []).forEach((g) => (byId[g.id] = g));
    rowsEl.querySelectorAll('.script-row').forEach((row) => {
      const id = +row.dataset.id, g = byId[id], st = status[id];
      const acts = row.querySelector('.acts');
      clear(acts);
      if (!g) return;
      if (st === 'skip') { add(acts, h('span', { class: 'badge' }, 'Bỏ qua')); return; }
      if (st === 'mute') { add(acts, h('span', { class: 'badge', 'data-tip': 'Hiện thành chữ trên video, không đọc', 'data-tip-pos': 'left' }, icon('subtitle', 12), 'Chỉ hiện chữ')); return; }
      if (st === 'ok' || st === 'stale') {
        add(acts, h('button', { class: 'btn ghost icon sm', 'data-tip': 'Nghe câu này', 'data-tip-pos': 'left', onclick: () => play(g) }, icon(playingId === id ? 'pause' : 'play', 14)));
      }
      add(acts, h('span', { class: 'badge ' + (st === 'ok' ? 'ok' : st === 'stale' ? 'warn' : '') }, st === 'ok' ? 'Đã đọc' : st === 'stale' ? 'Cần đọc lại' : 'Chưa đọc'));
      add(acts, h('button', { class: 'btn ghost icon sm', disabled: App.isBusy(), 'data-tip': st === 'ok' ? 'Đọc lại câu này' : 'Đọc câu này', 'data-tip-pos': 'left', onclick: () => readOne(id) }, icon('refresh', 14)));
    });
  }

  function play(g) {
    if (playingId === g.id) { player.pause(); playingId = null; paintStatus(); return; }
    player.src = api.ws(S.jid, g.tts.file, g.tts.v || 0);
    player.play().catch(() => {});
    playingId = g.id;
    paintStatus();
  }
  player.addEventListener('ended', () => { playingId = null; paintStatus(); });

  async function readOne(id) {
    if (edits.size && !(await save())) return;
    await App.runTask(() => api.post(J() + '/voice/generate', { segment_ids: [id], force: true }));
    renderSide();
  }

  async function save() {
    if (!edits.size) return true;
    const body = {};
    edits.forEach((txt, id) => (body[id] = txt));
    try {
      await api.post(J() + '/segments', { edits: body });
      edits.clear();
      await App.refreshProject();
      toast('Đã lưu kịch bản', 'ok');
      return true;
    } catch (e) { toast(e.message, 'err'); return false; }
  }

  async function resetText() {
    const ok = await confirmDialog('Trả về lời gốc?', 'Mọi chỉnh sửa kịch bản sẽ bị bỏ và các câu trở về lời kể gốc của video.', { ok: 'Trả về lời gốc', danger: true });
    if (!ok) return;
    try { await api.post(J() + '/segments', { reset: true }); edits.clear(); await App.refreshProject(); toast('Đã trả về lời gốc', 'ok'); } catch (e) { toast(e.message, 'err'); }
  }

  let lastBusy = false;
  App.views.voice = {
    mount,
    unmount() { player.pause(); playingId = null; root = side = rowsEl = bar = null; },
    onProject(p, o) {
      if (o.silent) { loadStatus(); return; } // a narration run is in progress: just refresh the badges
      renderSide(); renderBar(); renderRows(); loadStatus();
    },
    onTask() { const b = App.isBusy(); if (b !== lastBusy) { lastBusy = b; renderSide(); paintStatus(); } },
    onTaskEnd(t) {
      renderSide(); renderBar(); loadStatus();
      if (t.name === 'preview' && t.state === 'done') { const a = side && $('#prev-audio', side); if (a) a.play().catch(() => {}); }
    },
  };
})();
