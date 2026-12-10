/* VideoMMO Studio — step 2 "Đồ họa": restyle every shot (offline looks or AI), per-shot fixes. */
(function () {
  'use strict';
  const App = window.App;
  const { h, $, icon, clear, toast, fmtTime, confirmDialog, toggle, seg, modal, pickFile, field } = App.ui;
  const api = App.api;
  const add = App.ui.add;
  const S = App.state;

  const AI_NAMES = { inkwash: 'Thủy mặc dân gian', storybook: 'Truyện tranh ấm áp', anime: 'Anime u tối', puppet: 'Rối bóng cắt giấy', oil: 'Sơn dầu cổ điển', '3d': 'Hoạt hình 3D', lacquer: 'Sơn mài' };
  const SWATCH = {
    cartoon: 'linear-gradient(135deg,#ff9a4d,#ffd65e 50%,#4dc3ff)', watercolor: 'linear-gradient(135deg,#bfe3ff,#ffd9e4 55%,#fff3c9)',
    pencil: 'repeating-linear-gradient(45deg,#e9e4da 0 3px,#cfc8ba 3px 5px)', vintage: 'linear-gradient(135deg,#8a6a3f,#d8b98a)',
    horror: 'radial-gradient(circle at 50% 40%,#3d5a5c,#0b1114 80%)', pop: 'linear-gradient(135deg,#ff2d75,#ffd400 50%,#00d1ff)',
    ink: 'linear-gradient(135deg,#f0ece2,#8a8a86 60%,#1a1a1a)', inkwash: 'linear-gradient(135deg,#d8cdb5,#8c8068 55%,#2c2a25)',
    storybook: 'linear-gradient(135deg,#ffb45e,#e0703a 50%,#3b2a4a)', anime: 'linear-gradient(135deg,#283a6b,#7a4fa3 55%,#f0a8c0)',
    puppet: 'radial-gradient(circle at 50% 60%,#ffb347,#7a2e12 60%,#160b06)', oil: 'linear-gradient(135deg,#3a2414,#a8642a 50%,#e8c98a)',
    '3d': 'linear-gradient(135deg,#6ee7ff,#8b7cf6 55%,#ff8fb1)', lacquer: 'linear-gradient(135deg,#1a0d0b,#8f1d1d 50%,#d9a441)',
    custom: 'repeating-linear-gradient(135deg,#242d3d 0 8px,#1b2230 8px 16px)',
    flat: 'linear-gradient(160deg,#8ec5e8 0 45%,#f2d49b 45% 62%,#6f9a6a 62%)', eerie: 'radial-gradient(circle at 70% 30%,#c9d6c3 0 6%,#3c5652 20%,#101a1d 75%)',
    papercut: 'repeating-linear-gradient(170deg,#f3c38d 0 14px,#e09b62 14px 28px,#a95f3a 28px 42px)', lacquer: 'linear-gradient(135deg,#1a0d0b,#8f1d1d 50%,#d9a441)',
  };
  const PROVIDERS = [
    { id: 'local', name: 'Bộ lọc nhanh', sub: 'Miễn phí · chạy ngay trên máy · giữ nguyên bố cục', icon: 'sparkle' },
    { id: 'gemini', name: 'Gemini', sub: 'AI vẽ lại hẳn · cần API key', icon: 'brush', key: 'gemini_api_key' },
    { id: 'openai', name: 'OpenAI', sub: 'AI vẽ lại hẳn · cần API key', icon: 'brush', key: 'openai_api_key' },
    { id: 'html', name: 'Cảnh HTML động', sub: 'AI code cảnh mới bằng HTML/SVG → chụp thành ảnh · có chuyển động · có thể khác hẳn video gốc', icon: 'layers', key: 'llm_api_key', soft: true },
  ];

  let root, side, grid, bar, initedFor = null;
  let G = {}, sel = new Set(), show = 'new';
  const pending = new Map(); // shot id -> v before the running restyle
  const cards = new Map(); // shot id -> {el, sig}

  function initState() {
    const g = (S.project && S.project.graphics) || {};
    G = {
      provider: g.provider || 'local',
      style: g.custom_style ? 'custom' : g.style || 'cartoon',
      custom_style: g.custom_style || '',
      extra_prompt: g.extra_prompt || '',
      use_ref: g.use_ref !== false,
      mirror: !!g.mirror,
      dedupe: g.dedupe !== false,
      use_ai_prompt: g.use_ai_prompt !== false,
      html_ai: g.html_ai !== false,
      html_actors: g.html_actors !== false,
      html_per: g.html_per || 'group',
      vision: g.vision !== false,
      html_source: g.html_source || 'story',
      recut: false,
    };
    sel = new Set();
    pending.clear();
    initedFor = S.jid;
  }
  App.graphicsOptions = () => {
    if (initedFor !== S.jid) initState();
    const body = { provider: G.provider, style: G.style === 'custom' ? 'custom' : G.style, use_ref: G.use_ref, mirror: G.mirror, dedupe: G.dedupe, extra_prompt: G.extra_prompt, use_ai_prompt: G.use_ai_prompt };
    if (G.provider === 'html') Object.assign(body, { html_ai: G.html_ai, html_actors: G.html_actors, html_per: G.html_per, vision: G.vision, html_source: G.html_source, recut: G.recut });
    if (G.style === 'custom') body.custom_style = G.custom_style;
    return body;
  };

  function mount(main) {
    if (initedFor !== S.jid) initState();
    cards.clear();
    side = h('aside', { class: 'pane-side' });
    bar = h('div', { class: 'pane-toolbar' });
    grid = h('div', { class: 'shot-grid' });
    root = h('div', { class: 'view', style: 'overflow:hidden' },
      h('div', { class: 'pane-layout' }, side,
        h('div', { class: 'pane-main' }, bar, h('div', { class: 'pane-content' }, grid,
          App.nextBar('Hài lòng với hình rồi? Sang bước lồng giọng đọc mới cho kịch bản.', 'Sang Giọng đọc', 'voice')))));
    add(main, root);
    renderSide();
    renderBar();
    renderGrid();
  }

  // ---------------------------------------------------------------- side panel
  function styleList() {
    const st = S.settings || {};
    if (G.provider === 'local') return Object.entries(st.local_styles || {}).map(([k, v]) => [k, v]);
    if (G.provider === 'html') return Object.entries(st.html_styles || {}).map(([k, v]) => [k, v]).concat([['custom', 'Tự mô tả…']]);
    return Object.keys(st.ai_styles || {}).map((k) => [k, AI_NAMES[k] || k]).concat([['custom', 'Tự mô tả…']]);
  }

  function renderSide() {
    if (!side) return;
    const keep = side.scrollTop;
    clear(side);
    const st = S.settings || {};
    const prov = PROVIDERS.find((p) => p.id === G.provider) || PROVIDERS[0];
    const list = styleList();
    if (!list.some(([k]) => k === G.style)) G.style = list.length ? list[0][0] : 'cartoon';
    const shots = (S.project.shots || []);
    const targets = shots.filter((s) => !s.custom && (!sel.size || sel.has(s.id)));
    const groups = new Set(targets.map((s) => s.group)).size;
    const nImg = G.provider === 'html' && G.html_per === 'location' ? Math.min(groups, 12) : G.dedupe ? groups : targets.length;
    const recut = willRecut();
    const custom = shots.filter((s) => s.custom).length;
    const missing = shots.filter((s) => !s.styled).length;
    const busy = App.isBusy();

    add(side, 
      h('div', { class: 'side-group' },
        h('div', { class: 'section-title' }, 'Cách vẽ'),
        h('div', { class: 'opt-cards' }, PROVIDERS.map((p) =>
          h('button', { class: 'opt-card' + (G.provider === p.id ? ' on' : ''), onclick: () => { G.provider = p.id; renderSide(); } },
            h('span', { class: 'oc-ic' }, icon(p.icon, 18)), h('span', null, h('b', null, p.name), h('small', null, p.sub))))),
        prov.key && !st[prov.key] ? h('div', { class: 'notice ' + (prov.soft ? '' : 'warn') }, icon(prov.soft ? 'info' : 'alert', 17),
          h('div', null, prov.soft ? 'Chưa có API key AI phân tích: cảnh sẽ dựng từ bối cảnh mẫu, không có AI code. ' : `Chưa có ${prov.name} API key. `,
            h('a', { href: '#', onclick: (e) => { e.preventDefault(); App.openSettings(); } }, 'Mở Cài đặt'), ' để nhập.')) : null),

      h('div', { class: 'side-group' },
        h('div', { class: 'section-title' }, 'Phong cách'),
        h('div', { class: 'style-grid' }, list.map(([k, name]) =>
          h('button', { class: 'style-card' + (G.style === k ? ' on' : ''), onclick: () => { G.style = k; renderSide(); } },
            h('div', { class: 'sw', style: { background: SWATCH[k] || SWATCH.custom } }), h('span', null, name)))),
        G.provider !== 'local' && G.style === 'custom'
          ? field('Mô tả phong cách (tiếng Anh cho kết quả tốt nhất)', h('textarea', { class: 'textarea', rows: 3, placeholder: 'vd: dark anime background art, moody rim light, volumetric fog', value: G.custom_style, oninput: (e) => (G.custom_style = e.target.value) }))
          : null,
        G.provider !== 'local' && G.style !== 'custom' ? h('div', { class: 'hint' }, (st.ai_styles || {})[G.style] || '') : null),

      G.provider === 'html' ? htmlOptions() : null,

      G.provider !== 'local' && G.provider !== 'html' ? h('div', { class: 'side-group' },
        h('div', { class: 'section-title' }, 'Tùy chọn AI'),
        toggle('Bám theo bố cục khung gốc', G.use_ref, (v) => (G.use_ref = v), 'Tắt = vẽ mới hoàn toàn chỉ từ lời kể'),
        (S.project.shots || []).some((x) => x.ai_prompt)
          ? toggle('Dùng mô tả cảnh của AI', G.use_ai_prompt, (v) => (G.use_ai_prompt = v), 'Giữ ngoại hình nhân vật nhất quán giữa các cảnh')
          : h('div', { class: 'hint' }, 'Mẹo: chạy “AI phân tích” ở bước Dữ liệu để có mô tả từng cảnh, hình vẽ sẽ nhất quán hơn.'),
        field('Yêu cầu thêm', h('textarea', { class: 'textarea', rows: 2, placeholder: 'vd: nhân vật mặc áo bà ba, ánh đèn dầu', value: G.extra_prompt, oninput: (e) => (G.extra_prompt = e.target.value) }))) : null,

      h('div', { class: 'side-group' },
        h('div', { class: 'section-title' }, 'Chung'),
        toggle('Gộp cảnh giống nhau', G.dedupe, (v) => { G.dedupe = v; renderSide(); }, 'Cảnh cùng bối cảnh dùng chung một ảnh → nhanh và nhất quán'),
        toggle('Lật ngang hình', G.mirror, (v) => (G.mirror = v), 'Đổi chiều trái–phải của khung hình')),

      h('div', { class: 'side-actions' },
        recut ? h('div', { class: 'hint' }, 'AI chia cảnh lại từ lời kể rồi vẽ mỗi nơi chốn + giờ trong ngày một bối cảnh mới', custom ? ` · ${custom} ảnh riêng sẽ được thay` : '')
          : h('div', { class: 'hint' }, sel.size ? `Đã chọn ${sel.size} cảnh` : `${targets.length} cảnh`, ` → sẽ tạo ${nImg} ảnh`, custom ? ` · giữ nguyên ${custom} ảnh riêng` : ''),
        h('button', { class: 'btn primary lg block', disabled: busy || !targets.length, onclick: () => run(sel.size ? { shot_ids: [...sel] } : {}, nImg) },
          icon('sparkle', 18), sel.size ? `Vẽ lại ${sel.size} cảnh đã chọn` : recut ? 'Dựng cảnh mới từ lời kể' : 'Vẽ lại tất cả'),
        !sel.size && missing && missing < shots.length
          ? h('button', { class: 'btn block', disabled: busy, onclick: () => run({ only_missing: true }, missing) }, `Chỉ vẽ ${missing} cảnh còn thiếu`) : null,
        busy ? h('div', { class: 'hint' }, `Đang chạy: ${App.busyName()}…`) : null));
    side.scrollTop = keep;
  }

  /** "From the narration only" on a video project: the whole run cuts the video into new scenes. */
  function willRecut() {
    if (G.provider !== 'html' || App.isText() || G.html_source !== 'story' || sel.size) return false;
    return !(S.project.shots || []).some((x) => x.fresh) || G.recut;
  }

  function htmlOptions() {
    const shots = S.project.shots || [];
    const read = shots.filter((x) => x.ai_prompt).length;
    const story = App.isText() || G.html_source === 'story';
    const fresh = shots.some((x) => x.fresh);
    return h('div', { class: 'side-group' },
      h('div', { class: 'section-title' }, 'Cảnh HTML'),
      App.isText() ? null : field('Ý tưởng hình lấy từ', seg([{ value: 'story', label: 'Chỉ lời kể' }, { value: 'frame', label: 'Bố cục video gốc' }], G.html_source, (v) => { G.html_source = v; renderSide(); }, 'block'),
        G.html_source === 'story'
          ? 'Khác hẳn video gốc: AI chia cảnh lại từ lời kể, tự thiết kế nhân vật, bối cảnh, màu và bố cục; không xem hình, màu hay nhân vật của video gốc.'
          : 'AI xem mô tả và bảng màu (và khung hình nếu model nhận ảnh) của từng cảnh gốc, vẽ bối cảnh mới nhưng giữ bố cục gần giống.'),
      story && !App.isText() && fresh && !sel.size ? toggle('Chia cảnh lại từ đầu', G.recut, (v) => { G.recut = v; renderSide(); },
        G.recut ? 'Cắt cảnh, nhân vật và bối cảnh đều làm mới lại' : 'Giữ cách chia cảnh và nhân vật hiện tại, chỉ vẽ lại bối cảnh') : null,
      h('div', { class: 'hint' }, 'AI tự viết code SVG cho bối cảnh (cây đung đưa, khói bay, đèn chập chờn…), đặt nhân vật từ thư viện vào, rồi trình duyệt chụp lại thành ảnh. Khi xuất video, cảnh sẽ chuyển động.'),
      !story && read < shots.length ? h('div', { class: 'notice' }, icon('info', 17), h('div', null, `AI mới đọc ${read}/${shots.length} cảnh. Chạy “AI phân tích → Mô tả từng cảnh” ở bước Dữ liệu để cảnh mới sát nội dung gốc hơn.`)) : null,
      !story && fresh ? h('div', { class: 'notice' }, icon('info', 17), h('div', null, 'Đang dùng cảnh chia mới từ lời kể. Vẽ theo bố cục gốc sẽ trả lại cách chia cảnh của video gốc và vẽ lại toàn bộ.')) : null,
      toggle('AI code lại bối cảnh', G.html_ai, (v) => { G.html_ai = v; renderSide(); }, 'Tắt = dựng nhanh từ bối cảnh mẫu, không gọi AI'),
      G.html_ai ? field('Mỗi hình mới cho', seg([{ value: 'group', label: story ? 'Từng nơi + giờ' : 'Từng nhóm cảnh' }, { value: 'location', label: 'Từng địa điểm' }], G.html_per, (v) => { G.html_per = v; renderSide(); }, 'block'),
        G.html_per === 'group' ? (story ? 'Mỗi nơi chốn ở mỗi giờ trong ngày một bối cảnh riêng' : 'Sát từng cảnh gốc nhất, gọi AI nhiều hơn') : 'Nhanh, các cảnh cùng nơi dùng chung một bối cảnh') : null,
      G.html_ai && !story ? toggle('AI xem khung gốc', G.vision, (v) => (G.vision = v), 'Chỉ dùng khi model nhận ảnh; DeepSeek dùng mô tả + bảng màu') : null,
      toggle('Có nhân vật', G.html_actors, (v) => (G.html_actors = v), 'Nhân vật vẽ từ thư viện, giữ nguyên ngoại hình ở mọi cảnh'),
      field('Yêu cầu thêm', h('textarea', { class: 'textarea', rows: 2, placeholder: 'vd: nhà tranh vách đất, trăng tròn, nhiều đom đóm', value: G.extra_prompt, oninput: (e) => (G.extra_prompt = e.target.value) })),
      h('a', { class: 'btn sm ghost', href: '/hv/?job=' + encodeURIComponent(S.jid), target: '_blank', rel: 'noopener' }, icon('external', 14), 'Sửa nhân vật / bối cảnh trong Cảnh HTML'));
  }

  async function run(extra, nImg) {
    const body = { ...App.graphicsOptions(), ...extra };
    if (G.provider === 'html') {
      if (G.style === 'custom' && !G.custom_style.trim()) { toast('Hãy mô tả phong cách bạn muốn.', 'err'); return; }
      const ai = G.html_ai && (S.settings || {}).llm_api_key;
      if (willRecut() && !extra.only_missing) {
        const ok = await confirmDialog('Dựng cảnh mới từ lời kể?', (ai ? `AI (${(S.settings || {}).llm_model || 'DeepSeek'}) sẽ chia video thành cảnh mới theo lời kể, tự thiết kế nhân vật và bối cảnh rồi code các bối cảnh SVG, tính vào hạn mức API của bạn. `
          : 'Chưa có API key AI: cảnh mới được chia tự động và dựng từ bối cảnh mẫu. ') + 'Không dùng khung hình, màu hay nhân vật của video gốc. Hình đã vẽ trước đó sẽ được thay; có thể quay lại bố cục gốc bất cứ lúc nào.', { ok: 'Dựng cảnh mới' });
        if (!ok) return;
      } else if (ai) {
        const ok = await confirmDialog('Dựng cảnh HTML bằng AI?', `AI (${(S.settings || {}).llm_model || 'DeepSeek'}) sẽ code khoảng ${nImg} bối cảnh SVG, tính vào hạn mức API của bạn. Ảnh được chụp ngay trên máy bằng Chrome/Edge.`, { ok: 'Bắt đầu' });
        if (!ok) return;
      }
    } else if (G.provider !== 'local') {
      if (G.style === 'custom' && !G.custom_style.trim()) { toast('Hãy mô tả phong cách bạn muốn.', 'err'); return; }
      const name = PROVIDERS.find((p) => p.id === G.provider).name;
      const ok = await confirmDialog(`Vẽ bằng ${name}?`, `Sẽ gửi khoảng ${nImg} yêu cầu tạo ảnh tới ${name} và tính phí theo tài khoản API của bạn. Khung hình${G.use_ref ? '' : ' không'} được gửi kèm làm tham chiếu.`, { ok: 'Bắt đầu vẽ' });
      if (!ok) return;
    }
    const ids = new Set(extra.shot_ids || (S.project.shots || []).map((s) => s.id));
    const started = await App.runTask(() => api.post(api.J(S.jid) + '/restyle', body));
    if (!started) return;
    pending.clear();
    (S.project.shots || []).forEach((s) => {
      if (ids.has(s.id) && !s.custom && !(extra.only_missing && s.styled)) pending.set(s.id, s.v || 0);
    });
    show = 'new';
    renderSide();
    renderBar();
    renderGrid();
  }

  // ---------------------------------------------------------------- toolbar + grid
  function renderBar() {
    if (!bar) return;
    clear(bar);
    const shots = S.project.shots || [];
    const styled = shots.filter((s) => s.styled).length;
    add(bar, 
      seg([{ value: 'new', label: 'Hình mới', icon: 'sparkle' }, { value: 'orig', label: 'Hình gốc', icon: 'image' }], show, (v) => { show = v; renderGrid(); }),
      h('span', { class: 'badge ' + (styled === shots.length && styled ? 'ok' : 'accent') }, `${styled}/${shots.length} cảnh có hình mới`),
      h('div', { class: 'spacer' }),
      sel.size
        ? h('button', { class: 'btn sm', onclick: () => { sel.clear(); refreshSel(); } }, icon('x', 14), `Bỏ chọn (${sel.size})`)
        : h('button', { class: 'btn sm ghost', onclick: () => { shots.forEach((s) => sel.add(s.id)); refreshSel(); } }, icon('check', 14), 'Chọn tất cả'),
      styled ? h('a', { class: 'btn sm', href: api.J(S.jid) + '/frames.zip?kind=styled' }, icon('download', 15), 'Tải hình mới (.zip)') : null);
  }

  function refreshSel() { renderBar(); renderSide(); renderGrid(); }

  function renderGrid() {
    if (!grid) return;
    const shots = S.project.shots || [];
    const running = App.isBusy() && S.task.name === 'restyle';
    if (!running) pending.clear();
    const seen = new Set();
    shots.forEach((s, i) => {
      seen.add(s.id);
      if (pending.has(s.id) && (s.v || 0) !== pending.get(s.id)) pending.delete(s.id);
      const isPending = running && pending.has(s.id);
      const sig = [i, s.styled || '', s.v || 0, s.custom ? 1 : 0, sel.has(s.id) ? 1 : 0, isPending ? 1 : 0, show, s.start, s.end].join('|');
      const cur = cards.get(s.id);
      if (cur && cur.sig === sig) { if (grid.children[i] !== cur.el) grid.insertBefore(cur.el, grid.children[i] || null); return; }
      const el = card(s, i, isPending);
      if (cur) cur.el.replaceWith(el); else grid.insertBefore(el, grid.children[i] || null);
      cards.set(s.id, { el, sig });
    });
    for (const [id, c] of cards) if (!seen.has(id)) { c.el.remove(); cards.delete(id); }
    grid.classList.toggle('picking', sel.size > 0);
  }

  function card(s, i, isPending) {
    const useNew = show === 'new' && s.styled;
    return h('div', { class: 'shot-card' + (sel.has(s.id) ? ' sel' : ''), onclick: () => (sel.size ? togglePick(s.id) : lightbox(s.id)) },
      h('div', { class: 'shot-img' },
        h('img', { src: useNew ? App.shotImg(s, true) : App.origImg(s, true), loading: 'lazy', alt: '' }),
        s.styled && show === 'new' ? h('span', { class: 'badge tag ' + (s.custom ? 'violet' : 'ok') }, s.custom ? 'Ảnh riêng' : s.html ? 'HTML động' : 'Mới') : null,
        h('span', { class: 'pick', onclick: (e) => { e.stopPropagation(); togglePick(s.id); }, title: 'Chọn cảnh này' }, icon('check', 14)),
        h('span', { class: 'n' }, '#' + (i + 1)),
        h('span', { class: 't' }, fmtTime(s.start) + ' · ' + (s.end - s.start).toFixed(1) + 's'),
        isPending ? h('div', { class: 'busy' }, h('span', { class: 'spinner lg' })) : null),
      h('div', { class: 'shot-cap clamp2' }, s.text || h('span', { class: 'dim' }, 'Không có lời kể')));
  }

  function togglePick(id) {
    sel.has(id) ? sel.delete(id) : sel.add(id);
    refreshSel();
  }

  // ---------------------------------------------------------------- per-shot dialog
  let box = null;
  function lightbox(id) {
    if (box) box.close();
    const shots = S.project.shots || [];
    const i = shots.findIndex((x) => x.id === id);
    if (i < 0) return;
    const s = shots[i];
    const nav = (d) => { const n = shots[i + d]; if (n) lightbox(n.id); };
    const onKey = (e) => {
      if (e.target.closest('input,textarea')) return;
      if (e.key === 'ArrowLeft') nav(-1);
      if (e.key === 'ArrowRight') nav(1);
    };
    const act = async (fn, msg) => {
      try { await fn(); await App.refreshProject(); if (msg) toast(msg, 'ok'); lightbox(id); } catch (e) { toast(e.message, 'err'); }
    };
    const body = h('div', { class: 'lightbox-grid' },
      h('div', null, s.styled
        ? App.compare(App.origImg(s), App.shotImg(s), 'Gốc', s.custom ? 'Ảnh riêng' : 'Mới')
        : h('div', { class: 'compare', style: 'cursor:default' }, h('img', { src: App.origImg(s), alt: '' }), h('span', { class: 'cmp-tag', style: 'left:10px' }, 'Gốc – chưa vẽ lại'))),
      h('div', { class: 'col', style: 'gap:14px' },
        h('div', null, h('div', { class: 'section-title' }, 'Lời kể của cảnh'), h('p', { class: 'muted', style: 'margin-top:6px;font-size:13.5px' }, s.text || 'Không có lời kể.')),
        s.ai_prompt ? h('div', null, h('div', { class: 'section-title' }, 'Mô tả cảnh do AI viết'), h('div', { class: 'ai-en', style: 'margin-top:6px;max-height:110px;overflow:auto' }, s.ai_prompt)) : null,
        s.prompt ? h('div', null, h('div', { class: 'section-title' }, 'Prompt đã dùng'), h('div', { class: 'task-log', style: 'max-height:120px;margin-top:6px' }, s.prompt)) : null,
        h('div', { class: 'col', style: 'gap:8px;margin-top:auto' },
          h('button', { class: 'btn primary', disabled: App.isBusy(), onclick: async () => {
            if (s.custom) await api.post(api.J(S.jid) + `/shots/${s.id}/reset`);
            const ok = await App.runTask(() => api.post(api.J(S.jid) + '/restyle', { ...App.graphicsOptions(), shot_ids: [s.id], dedupe: false }));
            if (ok) { pending.set(s.id, s.v || 0); box.close(); renderGrid(); renderSide(); }
          } }, icon('sparkle', 16), 'Vẽ lại riêng cảnh này'),
          h('button', { class: 'btn', onclick: async () => {
            const f = await pickFile('image/*');
            if (f) act(() => api.upload(api.J(S.jid) + `/shots/${s.id}/image`, f), 'Đã thay bằng ảnh của bạn');
          } }, icon('upload', 16), 'Dùng ảnh của tôi…'),
          s.styled ? h('button', { class: 'btn', onclick: () => act(() => api.post(api.J(S.jid) + `/shots/${s.id}/reset`), 'Đã trả về hình gốc') }, icon('undo', 16), 'Trả về hình gốc') : null,
          h('a', { class: 'btn ghost', href: App.shotImg(s), download: `canh-${i + 1}.jpg` }, icon('download', 16), 'Tải ảnh này'),
          h('div', { class: 'row', style: 'justify-content:space-between;margin-top:4px' },
            h('button', { class: 'btn sm ghost', disabled: i === 0, onclick: () => nav(-1) }, icon('chevL', 15), 'Cảnh trước'),
            h('button', { class: 'btn sm ghost', disabled: i === shots.length - 1, onclick: () => nav(1) }, 'Cảnh sau', icon('chevR', 15))))));
    document.addEventListener('keydown', onKey);
    box = modal({ title: `Cảnh #${i + 1} · ${fmtTime(s.start, true)} → ${fmtTime(s.end, true)}`, size: 'xl', body,
      onClose: () => { document.removeEventListener('keydown', onKey); box = null; } });
  }

  let lastBusy = false;
  App.views.graphics = {
    mount,
    unmount() { if (box) box.close(); root = side = grid = bar = null; },
    onProject() { renderBar(); renderGrid(); if (!App.isBusy()) renderSide(); },
    onTask() { const b = App.isBusy(); if (b !== lastBusy) { lastBusy = b; renderSide(); } },
    onTaskEnd() { pending.clear(); renderSide(); renderBar(); renderGrid(); },
  };
  App.on('settings', () => { if (root) renderSide(); });
})();
