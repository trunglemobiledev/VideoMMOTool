/* VideoMMO Studio — step 5 "Xuất video": render preview / final, download files, pre-publish checklist. */
(function () {
  'use strict';
  const App = window.App;
  const { h, $, icon, clear, toast, fmtTime, seg, field, empty } = App.ui;
  const api = App.api;
  const add = App.ui.add;
  const S = App.state;

  const RDEF = { resolution: '1080', fps: 25, kenburns: 0.08, xfade: 0.4, subtitles: true, sub_size: 0.048, watermark: '', bgm_volume: 0.18, ducking: true, encoder: 'libx264' };
  const CHECKS = [
    'Kịch bản đã được viết lại đủ nhiều (tên nhân vật, địa danh, chi tiết) — không chỉ đổi hình và giọng.',
    'Hình mới không còn phụ đề hay logo của kênh gốc.',
    'Giọng đọc là giọng thiết kế hoặc giọng tôi có quyền dùng.',
    'Nhạc nền là nhạc tôi có giấy phép.',
    'Tiêu đề, mô tả và chương được viết mới.',
  ];

  let root, stage, sideEl, which = 'output', counts = null;
  const J = () => api.J(S.jid);
  const cfg = () => Object.assign({}, RDEF, (S.project && S.project.render) || {});

  function mount(main) {
    stage = h('div', { class: 'col', style: 'gap:16px' });
    sideEl = h('div', { class: 'col', style: 'gap:16px' });
    root = h('div', { class: 'view' }, h('div', { class: 'page wide' },
      h('div', { class: 'page-head' }, h('div', { class: 'grow' }, h('h1', null, 'Xuất video'), h('p', null, 'Dựng bản xem thử ngắn để kiểm tra, rồi xuất bản hoàn chỉnh. Những gì bạn thấy trong trình Biên tập là những gì được dựng ra.'))),
      h('div', { class: 'export-layout' }, stage, sideEl)));
    add(main, root);
    const r = cfg();
    which = r.output ? 'output' : r.preview ? 'preview' : 'output';
    render();
    api.get(J() + '/editor/voice-status').then((x) => { counts = x.counts; if (root) renderSide(); }).catch(() => {});
  }

  function render() { renderStage(); renderSide(); }

  function renderStage() {
    if (!stage) return;
    clear(stage);
    const r = cfg(), t = S.task, running = App.isBusy() && t.name === 'render';
    const out = r[which] || r.output || r.preview;
    const frame = h('div', { class: 'video-frame' });
    if (running) {
      add(frame, h('div', { class: 'col', style: 'align-items:center;gap:14px;width:min(420px,80%);text-align:center' },
        h('span', { class: 'spinner lg' }), h('b', null, 'Đang dựng video…'),
        h('div', { class: 'muted', id: 'rd-msg', style: 'font-size:13px' }, t.message || ''),
        h('div', { class: 'progress', style: 'width:100%' }, h('i', { id: 'rd-bar', style: { width: t.progress * 100 + '%' } })),
        h('button', { class: 'btn sm', onclick: App.cancelTask }, icon('x', 15), 'Hủy')));
    } else if (out) {
      add(frame, h('video', { controls: true, preload: 'metadata', src: api.ws(S.jid, out.file, out.v || 0) }));
    } else {
      add(frame, empty('video', 'Chưa dựng video nào', 'Bấm “Xem thử 45 giây” để kiểm tra nhanh, hoặc “Xuất video” để dựng bản hoàn chỉnh.'));
    }
    add(stage, frame);

    if (!running && (r.output || r.preview)) {
      add(stage, h('div', { class: 'row wrap' },
        r.output && r.preview ? seg([{ value: 'output', label: 'Bản hoàn chỉnh' }, { value: 'preview', label: 'Bản xem thử' }], out === r.preview ? 'preview' : 'output', (v) => { which = v; renderStage(); }) : null,
        out ? h('span', { class: 'badge ' + (out === r.preview ? 'warn' : 'ok') }, out === r.preview ? 'Bản xem thử' : 'Bản hoàn chỉnh') : null,
        out ? h('span', { class: 'muted mono', style: 'font-size:12.5px' }, `${out.width}×${out.height} · ${fmtTime(out.duration)}`) : null));
    }
    if (r.output && !running) {
      const f = (ic, name, sub, rel, dl) => h('div', { class: 'file-row' }, h('span', { class: 'f-ic' }, icon(ic, 17)),
        h('div', { class: 'grow' }, h('b', { style: 'font-weight:560' }, name), h('div', { class: 'hint' }, sub)),
        h('a', { class: 'btn sm', href: api.ws(S.jid, rel, r.output.v || 0), download: dl }, icon('download', 15), 'Tải về'));
      const vid = (S.project.meta || {}).video_id;
      const base = vid ? vid + '-remake' : 'truyen-' + S.jid.replace(/^txt/, '').slice(0, 8);
      add(stage, h('div', { class: 'card' }, h('div', { class: 'card-head' }, h('h3', null, 'Tệp đã xuất')), h('div', { class: 'file-list' },
        f('film', 'Video hoàn chỉnh (.mp4)', `${r.output.width}×${r.output.height} · ${fmtTime(r.output.duration)}`, r.output.file, base + '.mp4'),
        f('subtitle', 'Phụ đề (.srt)', 'Dùng để tải lên YouTube làm phụ đề rời', 'output/subtitles.srt', base + '.srt'),
        f('file', 'Kịch bản (.txt)', 'Toàn bộ lời đọc của bản dựng', 'output/script.txt', base + '.txt'),
        f('export', 'Bộ đăng YouTube (.txt)', 'Tiêu đề gợi ý, mô tả, mốc chương theo video mới, thẻ', 'output/youtube.txt', base + '-youtube.txt'))));
    }
  }

  function renderSide() {
    if (!sideEl) return;
    clear(sideEl);
    const p = S.project, r = cfg(), busy = App.isBusy();
    const set = async (k, v) => {
      try { p.render = await api.post(J() + '/editor/render-config', { [k]: v }); } catch (e) { toast(e.message, 'err'); }
    };
    const notes = [];
    if (!p.timeline) notes.push(h('div', { class: 'notice warn' }, icon('alert', 17), h('div', null, 'Chưa lồng tiếng: video sẽ dựng theo nhịp gốc, không có lời đọc và không có phụ đề. ', h('a', { href: '#', onclick: (e) => { e.preventDefault(); App.go(S.jid, 'voice'); } }, 'Sang Giọng đọc'))));
    else if (counts && counts.stale + counts.missing > 0) notes.push(h('div', { class: 'notice warn' }, icon('alert', 17), h('div', null, `${counts.stale + counts.missing} câu đã sửa nhưng chưa đọc lại — giọng sẽ không khớp chữ. `, h('a', { href: '#', onclick: (e) => { e.preventDefault(); App.go(S.jid, 'voice'); } }, 'Đọc lại'))));
    const unstyled = (p.shots || []).filter((s) => !s.styled).length;
    if (unstyled) notes.push(h('div', { class: 'notice' }, icon('info', 17), h('div', null, `${unstyled} cảnh vẫn dùng khung hình gốc (đã xóa chữ). `, h('a', { href: '#', onclick: (e) => { e.preventDefault(); App.go(S.jid, 'graphics'); } }, 'Vẽ lại'))));

    const nHtml = (p.shots || []).filter((x) => x.html).length;
    const engine = r.engine === 'html' ? 'html' : 'image';
    const summary = [
      ['Phụ đề', r.subtitles !== false ? 'Bật' : 'Tắt'], ['Watermark', (r.watermark || '').trim() || 'Không'],
      ['Nhạc nền', r.bgm ? `${r.bgm_name || 'Có'} · ${Math.round((+r.bgm_volume || 0) * 100)}%` : 'Không'],
      ['Chuyển động', Math.round((+r.kenburns || 0) * 100) + '%'], ['Mờ chồng', (+r.xfade || 0).toFixed(2) + ' s'],
    ];
    const total = p.timeline ? p.timeline.total : (p.meta || {}).duration;

    add(sideEl, 
      h('div', { class: 'card' },
        h('div', { class: 'card-head' }, h('h3', { class: 'grow' }, 'Thiết lập xuất'), h('span', { class: 'badge' }, icon('clock', 13), fmtTime(total))),
        h('div', { class: 'card-body col', style: 'gap:14px' },
          field('Độ phân giải', seg([{ value: '1080', label: '1080p' }, { value: '720', label: '720p' }], String(r.resolution), (v) => set('resolution', v), 'block')),
          field('Khung hình / giây', seg([{ value: 24, label: '24' }, { value: 25, label: '25' }, { value: 30, label: '30' }], +r.fps, (v) => set('fps', +v), 'block')),
          field('Kiểu dựng', seg([{ value: 'image', label: 'Ảnh + Ken Burns' }, { value: 'html', label: 'Cảnh HTML động' }], engine, async (v) => { await set('engine', v); renderSide(); }, 'block'),
            engine === 'html'
              ? (nHtml ? `${nHtml} cảnh HTML chuyển động (bối cảnh, nhân vật, máy quay); cảnh khác dùng ảnh. Chrome/Edge chụp từng khung hình.` : 'Chưa có cảnh nào làm bằng “Cảnh HTML động” ở bước Đồ họa — mọi cảnh sẽ dùng ảnh.')
              : (nHtml ? `${nHtml} cảnh HTML sẽ thành ảnh tĩnh. Chọn “Cảnh HTML động” để giữ chuyển động.` : 'Ảnh tĩnh, phóng/lia nhẹ từng cảnh.')),
          engine === 'html' ? field('Lời thoại hiện thành', seg([{ value: 'bubble', label: 'Bong bóng' }, { value: 'box', label: 'Khung thoại' }, { value: 'sub', label: 'Phụ đề' }],
            r.dialog_style || 'sub', async (v) => { await set('dialog_style', v); renderSide(); }, 'block'),
            (r.dialog_style || 'sub') === 'bubble' ? 'Bong bóng chữ cạnh nhân vật đang nói, đuôi chỉ vào người nói; người nói không có trong cảnh thì hiện khung thoại.'
              : (r.dialog_style || 'sub') === 'box' ? 'Khung thoại có tên người nói ở cuối màn hình, kiểu visual novel.' : 'Phụ đề màu vàng kèm tên người nói.') : null,
          field('Bộ mã hóa', h('select', { class: 'select', onchange: (e) => set('encoder', e.target.value) },
            [['libx264', 'CPU (libx264) — chạy được trên mọi máy'], ['h264_nvenc', 'GPU NVIDIA (NVENC) — nhanh hơn']].map(([v, l]) => h('option', { value: v, selected: (r.encoder || 'libx264') === v }, l)))),
          h('div', { class: 'divider' }),
          h('div', { class: 'col', style: 'gap:6px' }, summary.map(([k, v]) => h('div', { class: 'insp-kv' }, k, h('b', { class: 'ellipsis', style: 'max-width:60%;font-family:var(--font)' }, v)))),
          h('button', { class: 'btn sm ghost', onclick: () => App.go(S.jid, 'editor') }, icon('film', 15), 'Chỉnh trong Biên tập'),
          ...notes,
          h('div', { class: 'col', style: 'gap:8px' },
            h('button', { class: 'btn primary lg block', disabled: busy, onclick: () => start(false) }, icon('export', 18), 'Xuất video'),
            h('button', { class: 'btn block', disabled: busy, onclick: () => start(true) }, icon('play', 15), 'Xem thử 45 giây đầu'),
            busy ? h('div', { class: 'hint' }, `Đang chạy: ${App.busyName()}…`) : h('div', { class: 'hint' }, 'Bản hoàn chỉnh dựng từng khung hình nên có thể mất tương đương thời lượng video trên máy không có GPU.')))),
      checklist());
  }

  function checklist() {
    const key = 'vmmo-check-' + S.jid;
    let state = {};
    try { state = JSON.parse(localStorage.getItem(key) || '{}'); } catch (e) { state = {}; }
    const save = () => { try { localStorage.setItem(key, JSON.stringify(state)); } catch (e) { /* private mode */ } };
    return h('div', { class: 'card' },
      h('div', { class: 'card-head' }, h('h3', null, 'Kiểm tra trước khi đăng')),
      h('div', { class: 'card-body col', style: 'gap:14px' },
        h('div', { class: 'checklist' }, CHECKS.map((c, i) => h('label', { class: 'check' },
          h('input', { type: 'checkbox', checked: !!state[i], onchange: (e) => { state[i] = e.target.checked; save(); } }), h('span', null, c)))),
        h('div', { class: 'notice' }, icon('info', 17), h('div', null, 'Đăng lại câu chuyện, hình hoặc âm thanh của kênh khác — kể cả đã đổi hình, đổi giọng — vẫn có thể bị xử lý theo chính sách nội dung dùng lại và khiếu nại bản quyền. Hãy dùng cho nội dung của bạn, nội dung đã xin phép, hoặc để học cách dựng rồi viết truyện mới.'))));
  }

  async function start(preview) {
    const r = cfg(), body = {};
    Object.keys(RDEF).forEach((k) => (body[k] = r[k]));
    body.engine = r.engine === 'html' ? 'html' : 'image';
    body.studio = true; // HTML engine: shots not remade as HTML scenes keep their picture
    if (preview) { body.preview = true; body.preview_seconds = 45; }
    const ok = await App.runTask(() => api.post(J() + '/render', body));
    if (ok) { which = preview ? 'preview' : 'output'; render(); }
  }

  App.views.export = {
    mount,
    unmount() { root = stage = sideEl = null; },
    onProject(p, o) { if (!o.silent) render(); },
    onTask(t) {
      if (!root || !t || t.state !== 'running') return;
      const msg = $('#rd-msg', root), bar = $('#rd-bar', root);
      if (msg) { msg.textContent = t.message || ''; bar.style.width = t.progress * 100 + '%'; }
    },
    onTaskEnd() { render(); },
  };
})();
