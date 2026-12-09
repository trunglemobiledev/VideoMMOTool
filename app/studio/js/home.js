/* VideoMMO Studio — home: start from a YouTube link, list of projects. */
(function () {
  'use strict';
  const App = window.App;
  const { h, $, icon, clear, toast, fmtTime, fmtAgo, confirmDialog, field, range, empty } = App.ui;
  const api = App.api;
  const add = App.ui.add;
  const YT = /(?:youtu\.be\/|v=|\/shorts\/|\/embed\/|\/live\/)([A-Za-z0-9_-]{11})/;

  let root, grid, advOpen = false;
  const opts = { sub_lang: 'vi', max_height: 720, threshold: 12, min_shot: 2, clean_mode: 'inpaint' };

  function mount(main) {
    const url = h('input', { type: 'url', placeholder: 'Dán link YouTube vào đây…  ví dụ https://www.youtube.com/watch?v=…', spellcheck: false, autofocus: true,
      onkeydown: (e) => { if (e.key === 'Enter') create(); } });
    const go = h('button', { class: 'btn primary lg', onclick: create }, icon('sparkle', 18), 'Bắt đầu');
    const adv = h('div', { class: 'url-adv hidden' },
      field('Ngôn ngữ phụ đề', sel('sub_lang', [['vi', 'Tiếng Việt'], ['en', 'Tiếng Anh'], ['auto', 'Tự nhận']])),
      field('Chất lượng tải', sel('max_height', [[480, '480p (nhanh)'], [720, '720p (khuyên dùng)'], [1080, '1080p']])),
      field('Xóa chữ trên khung hình', sel('clean_mode', [['inpaint', 'Xóa phụ đề + logo'], ['crop', 'Cắt dải dưới'], ['none', 'Giữ nguyên']])),
      field('Độ nhạy dò cảnh', range({ min: 6, max: 25, step: 1, value: opts.threshold, onInput: (v) => (opts.threshold = v) }), 'Thấp hơn → nhiều cảnh hơn'),
      field('Cảnh ngắn nhất', range({ min: 1, max: 6, step: 0.5, value: opts.min_shot, format: (v) => v + ' s', onInput: (v) => (opts.min_shot = v) })),
      (App.state.settings || {}).llm_api_key
        ? field('AI phân tích truyện', App.ui.toggle('Chạy ngay sau khi tách cảnh', (App.state.settings || {}).llm_auto !== false, (v) => (opts.ai = v), 'Tóm tắt, sửa lời kể, mô tả cảnh'))
        : null);
    const advBtn = h('button', { class: 'btn ghost sm', onclick: () => { advOpen = !advOpen; adv.classList.toggle('hidden', !advOpen); advBtn.classList.toggle('on', advOpen); } }, icon('sliders', 15), 'Tùy chọn');

    async function create() {
      const v = url.value.trim();
      if (!YT.test(v)) { toast('Link YouTube chưa đúng. Hãy dán link dạng youtube.com/watch?v=… hoặc youtu.be/…', 'err'); url.focus(); return; }
      go.disabled = true;
      try {
        const r = await api.post('/api/jobs', { url: v, ...opts });
        App.go(r.id, 'data');
      } catch (e) {
        toast(e.message, 'err');
        go.disabled = false;
      }
    }

    grid = h('div', { class: 'proj-grid' });
    root = h('div', { class: 'view home' },
      h('div', { class: 'page' },
        h('section', { class: 'hero' },
          h('h1', null, 'Dựng lại video truyện kể ', h('em', null, 'theo cách của bạn')),
          h('p', null, 'Dán một link YouTube — Studio tách cảnh và lời kể, vẽ lại hình, lồng giọng đọc mới, rồi bạn tinh chỉnh trên timeline và xuất video.'),
          h('div', { class: 'url-box' },
            h('div', { class: 'url-row' }, h('span', { class: 'url-ic' }, icon('link', 20)), url, advBtn, go),
            adv),
          h('div', { class: 'flow' },
            ...['Dữ liệu', 'Đồ họa', 'Giọng đọc', 'Biên tập', 'Xuất video'].map((t, i) => [h('span', null, h('b', null, i + 1), t), i < 4 ? icon('chevR', 13) : null]))),
        h('div', { class: 'page-head' }, h('div', { class: 'grow' }, h('h1', null, 'Dự án của bạn'))),
        grid));
    add(main, root);
    load();
  }

  function sel(key, items) {
    return h('select', { class: 'select', onchange: (e) => { opts[key] = isNaN(+e.target.value) ? e.target.value : +e.target.value; } },
      items.map(([v, l]) => h('option', { value: v, selected: opts[key] === v }, l)));
  }

  async function load() {
    let jobs;
    try {
      jobs = await api.get('/api/jobs');
    } catch (e) {
      add(clear(grid), h('div', { class: 'notice err', style: 'grid-column:1/-1' }, icon('alert', 17), e.message));
      return;
    }
    if (!root || !root.isConnected) return;
    clear(grid);
    if (!jobs.length) {
      grid.style.display = 'block';
      add(grid, h('div', { class: 'card' }, empty('film', 'Chưa có dự án nào', 'Dán link YouTube ở trên để tạo dự án đầu tiên. Video sẽ được tải về và tách thành cảnh + lời kể.')));
      return;
    }
    grid.style.display = '';
    jobs.forEach((j) => {
      const st = App.STAGES[j.stage] || [j.stage || '—', ''];
      add(grid, h('div', { class: 'proj-card', tabIndex: 0, onclick: () => App.go(j.id, j.stage === 'rendered' ? 'export' : 'data'), onkeydown: (e) => { if (e.key === 'Enter') App.go(j.id, 'data'); } },
        h('div', { class: 'proj-thumb' },
          j.thumb ? h('img', { src: j.thumb, loading: 'lazy', alt: '' }) : icon('film', 34),
          h('span', { class: 'badge ' + st[1] }, st[0]),
          j.duration ? h('span', { class: 'dur' }, fmtTime(j.duration)) : null),
        h('div', { class: 'proj-info' },
          h('h3', { class: 'clamp2' }, j.title || 'Chưa có tiêu đề'),
          h('div', { class: 'meta' }, j.channel ? h('span', { class: 'ellipsis' }, j.channel) : null, j.channel ? '·' : null, h('span', { style: 'white-space:nowrap' }, fmtAgo(j.created)))),
        h('button', { class: 'btn icon sm danger proj-del', 'data-tip': 'Xóa dự án', 'data-tip-pos': 'left', onclick: (e) => { e.stopPropagation(); remove(j); } }, icon('trash', 15))));
    });
  }

  async function remove(j) {
    const ok = await confirmDialog('Xóa dự án?', `"${j.title || j.id}" cùng toàn bộ video, hình và giọng đọc đã tạo sẽ bị xóa khỏi máy. Không thể hoàn tác.`, { ok: 'Xóa dự án', danger: true });
    if (!ok) return;
    try { await api.del(api.J(j.id)); toast('Đã xóa dự án', 'ok'); load(); } catch (e) { toast(e.message, 'err'); }
  }

  App.views.home = { mount, unmount() { root = null; } };
})();
