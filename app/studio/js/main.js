/* VideoMMO Studio — app shell: state, routing, step rail, background-task tracking. */
(function () {
  'use strict';
  const App = window.App;
  const { h, $, icon, clear, toast } = App.ui;
  const api = App.api;
  const add = App.ui.add;

  const S = (App.state = { settings: null, jid: null, project: null, task: null, view: null });
  App.views = {};

  const STEPS = [
    { id: 'data', label: 'Dữ liệu', icon: 'layers', tip: 'Video gốc, cảnh và lời kể' },
    { id: 'graphics', label: 'Đồ họa', icon: 'brush', tip: 'Vẽ lại hình cho từng cảnh' },
    { id: 'voice', label: 'Giọng đọc', icon: 'mic', tip: 'Kịch bản và lồng tiếng' },
    { id: 'editor', label: 'Biên tập', icon: 'film', tip: 'Trình chỉnh sửa video' },
    { id: 'export', label: 'Xuất video', icon: 'export', tip: 'Dựng và tải video' },
  ];
  App.STEPS = STEPS;
  App.TASK_NAMES = { text: 'Dựng video từ truyện', analyze: 'Tải & phân tích', shots: 'Dò lại cảnh', ai: 'AI phân tích truyện', restyle: 'Vẽ lại hình', translate: 'AI dịch video', hv: 'Dàn cảnh HTML', preview: 'Đọc thử giọng', voice: 'Lồng tiếng', render: 'Dựng video',
    cl_write: 'Dàn cảnh cắt dán', cl_check: 'Kiểm tra bố cục', cl_voice: 'Lồng tiếng', cl_render: 'Dựng video' };
  App.STAGES = { new: ['Đang chuẩn bị', ''], downloaded: ['Đã tải', ''], analyzed: ['Đã phân tích', 'accent'], voiced: ['Đã lồng tiếng', 'teal'], rendered: ['Đã xuất video', 'ok'] };

  // ---------------------------------------------------------------- events
  const listeners = {};
  App.on = (ev, fn) => {
    (listeners[ev] = listeners[ev] || []).push(fn);
    return () => { listeners[ev] = (listeners[ev] || []).filter((f) => f !== fn); };
  };
  App.emit = (ev, data) => (listeners[ev] || []).slice().forEach((fn) => fn(data));
  const curView = () => App.views[S.view];
  const callView = (m, ...a) => { const v = curView(); if (v && v[m]) { try { v[m](...a); } catch (e) { console.error(e); } } };

  // ---------------------------------------------------------------- routing
  function parseHash() {
    const m = location.hash.match(/^#\/p\/([^/]+)(?:\/(\w+))?/);
    if (m) return { jid: decodeURIComponent(m[1]), view: m[2] || 'data' };
    return { jid: null, view: 'home' };
  }
  App.go = (jid, view) => {
    const hash = jid ? `#/p/${encodeURIComponent(jid)}/${view || 'data'}` : '#/';
    if (location.hash === hash) route(); else location.hash = hash;
  };
  App.analyzed = () => !!(S.project && (S.project.shots || []).length && S.project.stage !== 'new');
  App.isText = () => !!(S.project && S.project.kind === 'text');
  App.isCollage = () => !!(S.project && S.project.kind === 'collage');

  let routing = 0;
  async function route() {
    const r = parseHash();
    const token = ++routing;
    if (r.jid !== S.jid) {
      stopPolling();
      S.jid = r.jid;
      S.project = null;
      S.task = null;
      renderTask();
      if (r.jid) {
        try {
          await loadProject();
        } catch (e) {
          if (token !== routing) return;
          toast(e.message, 'err');
          S.jid = null;
          location.hash = '#/';
          return;
        }
        if (token !== routing) return;
      }
    }
    let view = r.view;
    if (r.jid && App.isCollage()) view = 'collage'; // paper-collage projects live on one page
    else {
      if (r.jid && (!App.views[view] || view === 'collage')) view = 'data';
      if (r.jid && view !== 'data' && !App.analyzed()) view = 'data';
    }
    showView(view);
  }

  function showView(id) {
    const main = $('.main');
    if (S.view) callView('unmount');
    S.view = id;
    $('.shell').classList.toggle('no-rail', id === 'home');
    renderCrumb();
    renderRail();
    clear(main);
    const v = App.views[id];
    if (v) v.mount(main);
  }

  // ---------------------------------------------------------------- project + task
  async function loadProject() {
    const r = await api.get(api.J(S.jid));
    S.project = r.project;
    S.task = r.task && r.task.name ? r.task : null;
    const running = S.task && S.task.state === 'running';
    doneHide = running ? null : 'hidden'; // a task that ended before this page opened is old news
    renderTask();
    if (running) startPolling();
  }

  /** Re-fetch the project; views get onProject(project, {silent}). */
  App.refreshProject = async (silent) => {
    if (!S.jid) return;
    const jid = S.jid;
    const r = await api.get(api.J(jid));
    if (jid !== S.jid) return;
    S.project = r.project;
    renderCrumb();
    renderRail();
    callView('onProject', S.project, { silent: !!silent });
    App.emit('project', S.project);
  };

  App.isBusy = () => !!(S.task && S.task.state === 'running');
  App.busyName = () => (App.isBusy() ? App.TASK_NAMES[S.task.name] || S.task.name : null);

  /** Run an API call that starts a background task, then follow it. */
  App.runTask = async (fn) => {
    if (App.isBusy()) {
      toast(`Đang chạy "${App.busyName()}". Hãy đợi xong hoặc hủy trước.`, 'info');
      return false;
    }
    try {
      const t = await fn();
      if (t && t.name) {
        S.task = t;
        doneHide = null;
        renderTask();
        callView('onTask', S.task);
      }
      startPolling();
      return true;
    } catch (e) {
      toast(e.message, 'err');
      return false;
    }
  };

  App.cancelTask = async () => {
    try { await api.post(api.J(S.jid) + '/cancel'); toast('Đã gửi yêu cầu hủy…', 'info'); } catch (e) { toast(e.message, 'err'); }
  };

  let pollTimer = null, pollN = 0, doneHide = null;
  function startPolling() {
    if (pollTimer) return;
    pollN = 0;
    pollTimer = setTimeout(poll, 450);
  }
  function stopPolling() { clearTimeout(pollTimer); pollTimer = null; }

  async function poll() {
    pollTimer = null;
    const jid = S.jid;
    if (!jid) return;
    let t;
    try {
      t = await api.get(api.J(jid) + '/task');
    } catch (e) {
      pollTimer = setTimeout(poll, 2500);
      return;
    }
    if (jid !== S.jid) return;
    const prev = S.task;
    S.task = t && t.name ? t : null;
    renderTask();
    callView('onTask', S.task);
    if (S.task && S.task.state === 'running') {
      pollN++;
      if (pollN % 4 === 0 && ['restyle', 'voice', 'analyze', 'ai'].includes(S.task.name)) {
        try { await App.refreshProject(true); } catch (e) { /* keep polling */ }
      }
      if (!pollTimer) pollTimer = setTimeout(poll, 800);
    } else if (prev && prev.state === 'running' && S.task) {
      try { await App.refreshProject(false); } catch (e) { /* ignore */ }
      const name = App.TASK_NAMES[S.task.name] || S.task.name;
      if (S.task.state === 'done') toast(`${name}: xong sau ${App.ui.fmtDur(S.task.elapsed)}`, 'ok');
      else if (S.task.state === 'error') toast(`${name} lỗi: ${S.task.error}`, 'err', 9000);
      else if (S.task.state === 'cancelled') toast(`${name}: đã hủy`, 'info');
      callView('onTaskEnd', S.task);
      App.emit('taskend', S.task);
      if (S.task.state !== 'error') {
        const stamp = (doneHide = {});
        setTimeout(() => { if (doneHide === stamp) { doneHide = 'hidden'; renderTask(); } }, 4500);
      }
    }
  }

  // ---------------------------------------------------------------- shell rendering
  function renderCrumb() {
    const el = $('.crumb');
    if (!el) return;
    clear(el);
    if (!S.jid) return;
    const title = (S.project && S.project.meta && S.project.meta.title) || 'Dự án';
    add(el, 
      h('a', { href: '#/', class: 'muted' }, 'Dự án'),
      h('span', { class: 'sep' }, icon('chevR', 13)),
      h('b', { class: 'ellipsis', title }, title));
  }

  function stepDone(id) {
    const p = S.project;
    if (!p) return false;
    const shots = p.shots || [];
    if (id === 'data') return shots.length > 0;
    if (id === 'graphics') return shots.length > 0 && shots.every((s) => s.styled);
    if (id === 'voice') return !!p.timeline;
    if (id === 'export') return !!(p.render && p.render.output);
    return false;
  }

  function renderRail() {
    const el = $('.rail');
    if (!el) return;
    clear(el);
    if (!S.jid) return;
    add(el, 
      h('button', { class: 'rail-item', onclick: () => App.go(null), 'data-tip': 'Tất cả dự án', 'data-tip-pos': 'right' }, icon('home', 20), 'Dự án'),
      h('div', { class: 'rail-sep' }));
    if (App.isCollage()) {
      add(el, h('button', { class: 'rail-item active', 'data-tip': 'Xem thử, sửa cảnh, lồng tiếng và xuất video', 'data-tip-pos': 'right' }, icon('scissors', 21), 'Cắt dán'));
      return;
    }
    const ok = App.analyzed();
    STEPS.forEach((s, i) => {
      add(el, h('button', {
        class: 'rail-item' + (S.view === s.id ? ' active' : ''),
        disabled: !ok && s.id !== 'data',
        'data-tip': ok || s.id === 'data' ? s.tip : 'Cần phân tích video xong trước',
        'data-tip-pos': 'right',
        onclick: () => App.go(S.jid, s.id),
      },
      h('span', { class: 'step-num' }, i + 1),
      stepDone(s.id) ? h('span', { class: 'step-dot' }, icon('check', 10)) : null,
      icon(s.icon, 21), s.label));
    });
  }

  let popOpen = false;
  function renderTask() {
    const slot = $('#task-slot');
    const bar = $('.topbar-progress i');
    if (!slot) return;
    clear(slot);
    const t = S.task;
    const running = t && t.state === 'running';
    bar.style.width = running ? Math.max(2, t.progress * 100) + '%' : '0';
    if (!t || (t.state !== 'running' && t.state !== 'error' && doneHide === 'hidden') || (t.state === 'cancelled')) {
      closePop();
      return;
    }
    const name = App.TASK_NAMES[t.name] || t.name;
    const chip = h('div', { class: 'task-chip ' + (t.state === 'error' ? 'err' : t.state === 'done' ? 'done' : ''), onclick: togglePop },
      running ? h('span', { class: 'spinner' }) : icon(t.state === 'error' ? 'alert' : 'check', 16),
      h('span', { class: 't-name' }, name),
      h('span', { class: 't-msg ellipsis' }, t.state === 'error' ? 'Lỗi — bấm để xem' : t.message || ''),
      running ? h('span', { class: 't-pct' }, Math.round(t.progress * 100) + '%') : null,
      running
        ? h('button', { class: 'btn ghost icon sm', 'data-tip': 'Hủy tác vụ', 'data-tip-pos': 'left', onclick: (e) => { e.stopPropagation(); App.cancelTask(); } }, icon('x', 15))
        : h('button', { class: 'btn ghost icon sm', 'data-tip': 'Ẩn', 'data-tip-pos': 'left', onclick: (e) => { e.stopPropagation(); S.task = null; renderTask(); } }, icon('x', 15)));
    if (t.state === 'error') chip.style.color = 'var(--red)';
    add(slot, chip);
    if (popOpen) renderPop();
  }

  function togglePop() { popOpen ? closePop() : ((popOpen = true), renderPop()); }
  function closePop() { popOpen = false; const p = $('.task-pop'); if (p) p.remove(); }
  function renderPop() {
    const t = S.task;
    let pop = $('.task-pop');
    if (!t) return closePop();
    const keepScroll = pop ? $('.task-log', pop).scrollTop : null;
    const atEnd = pop ? $('.task-log', pop).scrollTop + $('.task-log', pop).clientHeight >= $('.task-log', pop).scrollHeight - 8 : true;
    if (!pop) {
      pop = h('div', { class: 'popover task-pop' });
      $('.topbar').append(pop);
    }
    clear(pop);
    const logs = (t.logs || []).join('\n') + (t.error ? '\n\n' + t.error : '');
    add(pop, 
      h('div', { class: 'row' },
        h('b', { class: 'grow' }, App.TASK_NAMES[t.name] || t.name),
        h('span', { class: 'muted mono', style: 'font-size:12px' }, App.ui.fmtDur(t.elapsed))),
      h('div', { class: 'muted', style: 'margin:4px 0 10px;font-size:13px' }, t.message || ''),
      h('div', { class: 'progress' }, h('i', { style: { width: Math.round(t.progress * 100) + '%' } })),
      h('div', { class: 'task-log' }, logs || 'Chưa có nhật ký'));
    const log = $('.task-log', pop);
    log.scrollTop = atEnd ? log.scrollHeight : keepScroll;
  }
  document.addEventListener('mousedown', (e) => {
    if (popOpen && !e.target.closest('.task-pop') && !e.target.closest('.task-chip')) closePop();
  });

  // ---------------------------------------------------------------- shared helpers for views
  /** Best picture of a shot: the restyled one when it exists, else the cleaned keyframe. */
  App.shotImg = (s, thumb) => {
    const jid = S.jid;
    if (s.styled) return api.ws(jid, thumb ? s.styled_thumb || s.styled : s.styled, s.v || 0);
    return api.ws(jid, thumb ? s.thumb || s.clean : s.clean || s.frame, 0);
  };
  App.origImg = (s, thumb) => api.ws(S.jid, thumb ? s.thumb || s.clean : s.clean || s.frame, 0);

  App.nextBar = (text, label, view) => h('div', { class: 'next-bar' },
    h('p', { class: 'grow' }, text),
    h('button', { class: 'btn primary', onclick: () => App.go(S.jid, view) }, label, icon('arrowR', 16)));

  // ---------------------------------------------------------------- boot
  App.boot = async () => {
    let me = {};
    try { me = await api.get('/api/auth/me'); } catch (e) { me = {}; }
    S.auth = me;
    const authBtn = me.user
      ? h('button', { class: 'btn ghost', 'data-tip': 'Đăng xuất khỏi ' + me.user.username, onclick: logout }, icon('user', 17), me.user.display_name || me.user.username)
      : me.guest ? h('a', { class: 'btn ghost', href: '/login/' }, icon('lock', 17), 'Đăng nhập')
      : me.setup ? h('a', { class: 'btn ghost', href: '/login/', 'data-tip': 'Chưa có tài khoản nào' }, icon('lock', 17), 'Tạo tài khoản') : null;
    $('#app').append(h('div', { class: 'shell no-rail' },
      h('header', { class: 'topbar' },
        h('a', { class: 'brand', href: '#/' }, h('span', { class: 'brand-mark' }, icon('play', 15)), 'VideoMMO', h('small', null, 'Studio')),
        h('div', { class: 'crumb' }),
        h('div', { class: 'spacer' }),
        h('div', { id: 'task-slot' }),
        authBtn,
        h('button', { class: 'btn ghost', onclick: () => App.openSettings() }, icon('sliders', 17), 'Cài đặt'),
        h('div', { class: 'topbar-progress' }, h('i'))),
      h('nav', { class: 'rail' }),
      h('main', { class: 'main' })));
    try {
      S.settings = await api.get('/api/settings');
    } catch (e) {
      toast(e.message, 'err', 12000);
      S.settings = { local_styles: {}, ai_styles: {}, instruct_items: {} };
    }
    window.addEventListener('hashchange', route);
    route();
  };

  async function logout() {
    const ok = await App.ui.confirmDialog('Đăng xuất?', 'Bạn sẽ cần đăng nhập lại để mở Studio.', { ok: 'Đăng xuất' });
    if (!ok) return;
    try { await api.post('/api/auth/logout'); } catch (e) { /* the cookie may already be gone */ }
    location.href = '/login/';
  }
})();
