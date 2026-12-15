/* VideoMMO Studio — home: start from a YouTube link or from a pasted story, list of projects. */
(function () {
  'use strict';
  const App = window.App;
  const { h, $, icon, clear, toast, fmtTime, fmtAgo, confirmDialog, field, range, empty, seg, toggle, pickFile } = App.ui;
  const api = App.api;
  const add = App.ui.add;
  const YT = /(?:youtu\.be\/|v=|\/shorts\/|\/embed\/|\/live\/)([A-Za-z0-9_-]{11})/;

  let root, grid, advOpen = false, mode = 'yt', story = '', title = '';
  const opts = { sub_lang: 'vi', max_height: 720, threshold: 12, min_shot: 2, clean_mode: 'inpaint', target_lang: 'vi' };
  const topts = { story_lang: 'auto', target_lang: 'same', voice_mode: 'narration', dialog_style: 'bubble', style: 'storybook',
    resolution: '1080', auto_voice: true, auto_render: true };

  function mount(main) {
    grid = h('div', { class: 'proj-grid' });
    const box = h('div');
    const modeSeg = seg([{ value: 'yt', label: 'Từ link YouTube', icon: 'link' }, { value: 'text', label: 'Từ truyện chữ', icon: 'file' },
      { value: 'collage', label: 'Cắt dán giấy', icon: 'scissors' }], mode,
      (v) => { mode = v; draw(); });
    const lead = h('p');
    function draw() {
      clear(box);
      lead.textContent = mode === 'yt'
        ? 'Dán một link YouTube — Studio tách cảnh và lời kể, vẽ lại hình, lồng giọng đọc mới, rồi bạn tinh chỉnh trên timeline và xuất video.'
        : mode === 'collage'
          ? 'Video ngắn kiểu cắt dán giấy: mỗi câu đọc lên thì vài chữ then chốt đập xuống màn hình thành nhãn giấy xé, kèm hình cắt dán. Hợp với tình huống "nếu là bạn, bạn sẽ làm gì?" cho Shorts, TikTok, Reels.'
        : 'Dán truyện chữ — AI đọc truyện, chia cảnh, vẽ bối cảnh có chuyển động và nhân vật, lời thoại hiện thành bong bóng chữ cạnh người nói, rồi dựng thành video hoàn chỉnh.';
      add(box, mode === 'yt' ? ytBox() : mode === 'collage' ? App.collageBox() : textBox());
    }
    root = h('div', { class: 'view home' },
      h('div', { class: 'page' },
        h('section', { class: 'hero' },
          h('h1', null, 'Dựng video truyện kể ', h('em', null, 'theo cách của bạn')),
          lead,
          h('div', { style: 'margin-top:18px' }, modeSeg),
          box,
          h('div', { class: 'flow' },
            ...['Dữ liệu', 'Đồ họa', 'Giọng đọc', 'Biên tập', 'Xuất video'].map((t, i) => [h('span', null, h('b', null, i + 1), t), i < 4 ? icon('chevR', 13) : null]))),
        h('div', { class: 'page-head' }, h('div', { class: 'grow' }, h('h1', null, 'Dự án của bạn'))),
        grid));
    draw();
    App.collageRedraw = draw;
    add(main, root);
    load();
  }

  // ---------------------------------------------------------------- from a YouTube link
  function ytBox() {
    const url = h('input', { type: 'url', placeholder: 'Dán link YouTube vào đây…  ví dụ https://www.youtube.com/watch?v=…', spellcheck: false, autofocus: true,
      onkeydown: (e) => { if (e.key === 'Enter') create(); } });
    const go = h('button', { class: 'btn primary lg', onclick: create }, icon('sparkle', 18), 'Bắt đầu');
    const adv = h('div', { class: 'url-adv' + (advOpen ? '' : ' hidden') },
      field('Ngôn ngữ phụ đề', sel(opts, 'sub_lang', [['vi', 'Tiếng Việt'], ['en', 'Tiếng Anh'], ['auto', 'Tự nhận']])),
      field('Ngôn ngữ video mới', sel(opts, 'target_lang', [['vi', 'Giữ tiếng Việt'], ['th', 'Dịch sang tiếng Thái (AI)'], ['en', 'Dịch sang tiếng Anh (AI)']]), 'AI dịch lời kể ngay sau bước phân tích; giọng đọc và phụ đề theo ngôn ngữ này'),
      field('Chất lượng tải', sel(opts, 'max_height', [[480, '480p (nhanh)'], [720, '720p (khuyên dùng)'], [1080, '1080p']])),
      field('Xóa chữ trên khung hình', sel(opts, 'clean_mode', [['inpaint', 'Xóa phụ đề + logo'], ['crop', 'Cắt dải dưới'], ['none', 'Giữ nguyên']])),
      field('Độ nhạy dò cảnh', range({ min: 6, max: 25, step: 1, value: opts.threshold, onInput: (v) => (opts.threshold = v) }), 'Thấp hơn → nhiều cảnh hơn'),
      field('Cảnh ngắn nhất', range({ min: 1, max: 6, step: 0.5, value: opts.min_shot, format: (v) => v + ' s', onInput: (v) => (opts.min_shot = v) })),
      (App.state.settings || {}).llm_api_key
        ? field('AI phân tích truyện', toggle('Chạy ngay sau khi tách cảnh', (App.state.settings || {}).llm_auto !== false, (v) => (opts.ai = v), 'Tóm tắt, sửa lời kể, mô tả cảnh'))
        : null);
    const advBtn = h('button', { class: 'btn ghost sm' + (advOpen ? ' on' : ''), onclick: () => { advOpen = !advOpen; adv.classList.toggle('hidden', !advOpen); advBtn.classList.toggle('on', advOpen); } }, icon('sliders', 15), 'Tùy chọn');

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
    return h('div', { class: 'url-box' }, h('div', { class: 'url-row' }, h('span', { class: 'url-ic' }, icon('link', 20)), url, advBtn, go), adv);
  }

  // ---------------------------------------------------------------- from a pasted story
  const THAI = /[฀-๿]/g, VI = /[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]/gi;
  function guessLang(t) {
    const letters = (t.match(/\p{L}/gu) || []).length || 1;
    if ((t.match(THAI) || []).length / letters > 0.3) return 'th';
    return (t.match(VI) || []).length / letters > 0.02 ? 'vi' : 'en';
  }
  function estimate(t) {
    const chars = t.replace(/\s+/g, ' ').trim().length;
    const lines = (t.match(/[.!?…]+["”»]?(\s|$)/g) || []).length + (t.match(/\n\s*[-–—]/g) || []).length;
    const quotes = (t.match(/[“"«][^”"»]{2,}[”"»]/g) || []).length + (t.match(/^\s*[-–—]\s*\S/gm) || []).length;
    return { chars, lines, quotes, minutes: (chars / 15 + lines * 1.3 + 3) / 60 };
  }

  function textBox() {
    const st = App.state.settings || {};
    const noKey = !st.llm_api_key;
    const info = h('div', { class: 'hint', style: 'margin:0' });
    const area = h('textarea', { class: 'textarea', rows: 11, spellcheck: false, value: story, style: 'border:0;background:transparent;box-shadow:none;font-size:14.5px;min-height:220px',
      placeholder: 'Dán toàn bộ truyện vào đây…\n\nLời thoại đặt trong ngoặc kép “…” hoặc đầu dòng có gạch ngang “- …” sẽ hiện thành bong bóng chữ cạnh nhân vật đang nói.\n\nVí dụ:\nBà nội thở dài, xoa đầu cháu. “Con nhớ lời bà, đừng ra đồng lúc trời tối nhé.”\n- Nhưng ngoài đó có gì đâu bà? - Tèo hỏi.',
      oninput: () => { story = area.value; paint(); } });
    const titleIn = h('input', { class: 'input', placeholder: 'Tên truyện (để trống thì AI đặt)', value: title, oninput: (e) => (title = e.target.value) });
    const langRow = h('div');
    const go = h('button', { class: 'btn primary lg', onclick: create }, icon('film', 18), 'Dựng video');
    function paint() {
      const e = estimate(story);
      info.textContent = e.chars ? `${e.chars.toLocaleString('vi-VN')} ký tự · khoảng ${e.lines} câu, ${e.quotes} lời thoại · video dài khoảng ${Math.max(1, Math.round(e.minutes))} phút` : 'Truyện càng dài thì video càng dài: khoảng 1 phút cho mỗi 700–900 ký tự.';
      const lang = topts.story_lang !== 'auto' ? topts.story_lang : e.chars > 20 ? guessLang(story) : 'vi';
      clear(langRow);
      add(langRow, field('Ngôn ngữ video', lang === 'vi'
        ? sel(topts, 'target_lang', [['same', 'Tiếng Việt'], ['th', 'Dịch sang tiếng Thái (AI DeepSeek)'], ['en', 'Dịch sang tiếng Anh (AI)']])
        : h('div', { class: 'input', style: 'display:flex;align-items:center;color:var(--tx-2)' }, lang === 'th' ? 'Tiếng Thái (theo truyện)' : 'Tiếng Anh (theo truyện)')));
    }
    async function openTxt() {
      const f = await pickFile('.txt,text/plain');
      if (!f) return;
      story = await f.text();
      area.value = story;
      if (!title) { title = f.name.replace(/\.[^.]+$/, ''); titleIn.value = title; }
      paint();
    }
    async function create() {
      const e = estimate(story);
      if (e.chars < 40) { toast('Hãy dán nội dung truyện (ít nhất vài câu).', 'err'); area.focus(); return; }
      go.disabled = true;
      try {
        const lang = topts.story_lang === 'auto' ? guessLang(story) : topts.story_lang;
        const r = await api.post('/api/jobs/text', { text: story, title, ...topts, story_lang: lang,
          target_lang: topts.target_lang === 'same' || lang !== 'vi' ? lang : topts.target_lang });
        story = ''; title = '';
        App.go(r.id, 'data');
      } catch (err) {
        toast(err.message, 'err');
        go.disabled = false;
      }
    }
    const styles = Object.entries(st.html_styles || { flat: 'Phẳng hiện đại', storybook: 'Truyện tranh ấm' });
    paint();
    return h('div', { class: 'url-box', style: 'padding:12px' },
      h('div', { class: 'row', style: 'gap:8px;margin-bottom:6px' }, titleIn,
        h('button', { class: 'btn ghost sm', onclick: openTxt, style: 'white-space:nowrap' }, icon('upload', 15), 'Mở file .txt')),
      h('div', { style: 'border:1px solid var(--line);border-radius:10px;background:var(--bg-1)' }, area),
      h('div', { class: 'row', style: 'margin:8px 2px 2px' }, h('div', { class: 'grow' }, info)),
      h('div', { class: 'url-adv' },
        field('Giọng đọc', sel(topts, 'voice_mode', [['narration', 'Đọc lời kể · thoại hiện chữ'], ['all', 'Đọc cả lời kể và thoại'], ['none', 'Không đọc · chỉ chữ + nhạc']]),
          topts.voice_mode === 'none' ? 'Chữ hiện theo tốc độ đọc (~15 ký tự/giây)' : 'Dùng OmniVoice ở bước Giọng đọc'),
        field('Lời thoại hiện thành', sel(topts, 'dialog_style', [['bubble', 'Bong bóng cạnh nhân vật'], ['box', 'Khung thoại có tên'], ['sub', 'Phụ đề màu vàng']])),
        field('Phong cách vẽ', sel(topts, 'style', styles)),
        langRow,
        field('Độ phân giải', sel(topts, 'resolution', [['1080', '1080p'], ['720', '720p (nhanh)']])),
        field('Tự động', h('div', { class: 'col', style: 'gap:6px' },
          toggle('Lồng tiếng luôn', topts.auto_voice, (v) => (topts.auto_voice = v)),
          toggle('Xuất video luôn', topts.auto_render, (v) => (topts.auto_render = v))))),
      noKey ? h('div', { class: 'notice warn', style: 'margin:8px 2px' }, icon('alert', 17), h('div', null, 'Chưa có API key AI: Studio vẫn dựng được nhưng chia cảnh tự động và dùng bối cảnh mẫu. ',
        h('a', { href: '#', onclick: (ev) => { ev.preventDefault(); App.openSettings && App.openSettings(); } }, 'Nhập key DeepSeek ở Cài đặt'))) : null,
      h('div', { class: 'row', style: 'justify-content:flex-end;margin-top:8px' }, go));
  }

  function sel(obj, key, items) {
    return h('select', { class: 'select', onchange: (e) => { obj[key] = isNaN(+e.target.value) || key === 'resolution' ? e.target.value : +e.target.value; if (key === 'voice_mode' || key === 'story_lang') redraw(); } },
      items.map(([v, l]) => h('option', { value: v, selected: String(obj[key]) === String(v) }, l)));
  }
  function redraw() {
    if (!root) return;
    const main = root.parentNode;
    root.remove();
    root = null;
    mount(main);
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
      add(grid, h('div', { class: 'card' }, empty('film', 'Chưa có dự án nào', 'Dán link YouTube hoặc một truyện chữ ở trên để tạo dự án đầu tiên.')));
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
