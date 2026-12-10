/* VideoMMO Studio — step 1 "Dữ liệu": source video, shots, transcript, chapters. */
(function () {
  'use strict';
  const App = window.App;
  const { h, $, icon, clear, clamp, toast, fmtTime, fmtDur, fmtNum, fmtUploadDate, confirmDialog, field, range, modal, empty } = App.ui;
  const api = App.api;
  const add = App.ui.add;
  const S = App.state;

  let root, tab = 'shots', wasAnalyzed = false, trPick = null;

  /** Before/after slider used by the data and graphics views. */
  App.compare = (aUrl, bUrl, aLabel, bLabel) => {
    const el = h('div', { class: 'compare' },
      h('img', { src: aUrl, alt: '' }), h('img', { class: 'cmp-top', src: bUrl, alt: '' }), h('div', { class: 'cmp-line' }),
      h('span', { class: 'cmp-tag', style: 'left:10px' }, aLabel), h('span', { class: 'cmp-tag', style: 'right:10px' }, bLabel));
    const set = (e) => { const r = el.getBoundingClientRect(); el.style.setProperty('--x', clamp(((e.clientX - r.left) / r.width) * 100, 0, 100) + '%'); };
    el.addEventListener('pointerdown', (e) => { el.setPointerCapture(e.pointerId); set(e); el.onpointermove = set; });
    el.addEventListener('pointerup', () => { el.onpointermove = null; });
    return el;
  };

  function mount(main) {
    root = h('div', { class: 'view' });
    add(main, root);
    render();
  }

  function render() {
    if (!root) return;
    wasAnalyzed = App.analyzed();
    clear(root);
    add(root, wasAnalyzed ? renderData() : renderWait());
  }

  // ---------------------------------------------------------------- waiting for the first analysis
  function renderWait() {
    const t = S.task;
    const p = S.project || {};
    const box = h('div', { class: 'stage-wait' });
    const txt = p.kind === 'text';
    if (t && t.state === 'running') {
      add(box,
        h('span', { class: 'spinner lg' }),
        h('h2', null, txt ? 'Đang dựng video từ truyện…' : 'Đang tải và phân tích video…'),
        h('p', { class: 'muted', id: 'wait-msg' }, t.message || 'Đang bắt đầu…'),
        h('div', { class: 'progress' }, h('i', { id: 'wait-bar', style: { width: t.progress * 100 + '%' } })),
        h('div', { class: 'stage-steps' }, (txt ? ['AI đọc truyện', 'Chia cảnh & lời thoại', 'Vẽ cảnh HTML', 'Lồng tiếng', 'Xuất video']
          : ['Tải video', 'Tách lời kể', 'Dò cảnh', 'Làm sạch khung hình']).map((x) => h('span', { class: 'badge' }, x))),
        h('p', { class: 'hint' }, txt ? 'Truyện 20 phút thường mất 10–30 phút (lâu nhất là lồng tiếng và xuất video). Bạn có thể để tab này mở, tiến độ được lưu ở máy chủ.'
          : 'Video 20 phút thường mất vài phút. Bạn có thể để tab này mở, tiến độ được lưu ở máy chủ.'),
        h('button', { class: 'btn', onclick: App.cancelTask }, icon('x', 16), 'Hủy'));
    } else {
      const err = t && t.state === 'error';
      add(box, 
        h('div', { class: 'empty-ic', style: 'width:60px;height:60px;border-radius:18px;display:grid;place-items:center;background:var(--bg-3);color:' + (err ? 'var(--red)' : 'var(--tx-3)') }, icon(err ? 'alert' : 'video', 28)),
        h('h2', null, err ? (txt ? 'Dựng video từ truyện chưa thành công' : 'Phân tích chưa thành công') : (txt ? 'Truyện chưa được dựng xong' : 'Video chưa được phân tích xong')),
        err ? h('div', { class: 'notice err', style: 'text-align:left;width:100%' }, icon('alert', 17), h('div', { style: 'word-break:break-word' }, t.error)) :
          h('p', { class: 'muted' }, 'Tác vụ trước đó đã dừng (hủy hoặc máy chủ khởi động lại). Bấm để chạy lại.'),
        h('div', { class: 'row' },
          h('button', { class: 'btn primary', onclick: () => App.runTask(() => api.post(api.J(S.jid) + '/analyze', { redownload: !(p.source && p.source.video) })).then((ok) => ok && render()) }, icon('refresh', 16), 'Thử lại'),
          txt ? null : h('a', { class: 'btn ghost', href: p.url, target: '_blank', rel: 'noopener' }, icon('external', 16), 'Mở video gốc')));
    }
    return h('div', { class: 'page' }, box);
  }

  // ---------------------------------------------------------------- analyzed
  function renderData() {
    const p = S.project, m = p.meta || {}, an = p.analysis || {}, st = an.stats || {};
    const shots = p.shots || [], segs = p.segments || [];
    const src = { 'youtube-manual': 'Phụ đề YouTube', 'youtube-auto': 'Phụ đề tự động', whisper: 'Whisper', text: 'Truyện chữ' }[p.transcript_source] || p.transcript_source || '—';
    const words = segs.reduce((n, s) => n + (s.text || '').split(/\s+/).filter(Boolean).length, 0);
    const avg = shots.length ? (shots[shots.length - 1].end - shots[0].start) / shots.length : 0;

    const story = (p.ai || {}).story;
    const tabs = [
      ['shots', 'Cảnh', 'grid', shots.length],
      ['script', 'Lời kể', 'list', segs.length],
      ['ai', 'AI phân tích', 'sparkle', story ? null : 'mới'],
      ['chapters', 'Chương', 'layers', (m.chapters || []).length],
      ['desc', 'Mô tả', 'file', null],
    ];
    const tabBar = h('div', { class: 'tabs' }, tabs.map(([id, label, ic, n]) =>
      h('button', { class: tab === id ? 'on' : '', onclick: () => { tab = id; render(); } }, icon(ic, 16), label, n != null ? h('span', { class: 'count' }, n) : null)));
    const body = h('div', { style: 'padding-top:16px' });
    if (tab === 'ai') add(body, trCard(p), aiTab(p));
    else if (tab === 'shots') add(body, shotsTab(shots));
    else if (tab === 'script') add(body, scriptTab(segs));
    else if (tab === 'chapters') add(body, chaptersTab(m.chapters || []));
    else add(body, descTab(m));

    return h('div', { class: 'page wide' },
      h('div', { class: 'meta-head' },
        h('div', { class: 'thumb' }, h('img', { src: api.ws(S.jid, 'source/thumb.jpg'), alt: '', onerror: (e) => { e.target.style.display = 'none'; } })),
        h('div', null,
          h('h1', null, m.title || 'Chưa có tiêu đề'),
          h('div', { class: 'meta-line' },
            m.channel ? h('span', null, icon('user', 14), m.channel) : null,
            h('span', null, icon('clock', 14), fmtTime(m.duration)),
            m.view_count != null ? h('span', null, icon('eye', 14), fmtNum(m.view_count) + ' lượt xem') : null,
            m.upload_date ? h('span', null, fmtUploadDate(m.upload_date)) : null,
            m.width ? h('span', null, `${m.width}×${m.height}`) : null,
            p.kind === 'text' ? h('span', null, icon('subtitle', 14), segs.filter((g) => g.kind === 'dialog').length + ' lời thoại')
              : h('a', { href: m.webpage_url || p.url, target: '_blank', rel: 'noopener' }, icon('external', 14), ' Xem trên YouTube')),
          h('div', { class: 'stats' },
            stat(shots.length, 'cảnh'),
            stat(avg.toFixed(1) + ' s', 'trung bình / cảnh'),
            stat(an.groups != null ? an.groups : '—', 'bối cảnh khác nhau'),
            stat(segs.length, 'câu lời kể'),
            stat(fmtNum(words), 'từ'),
            stat(src, 'nguồn lời kể')))),
      h('div', { style: 'height:22px' }),
      tabBar, body,
      App.nextBar('Dữ liệu đã sẵn sàng. Bước tiếp theo: vẽ lại hình cho các cảnh theo phong cách của bạn.', 'Sang Đồ họa', 'graphics'));
  }

  const stat = (v, l) => h('div', { class: 'stat' + (typeof v === 'string' && v.length > 8 ? ' txt' : ''), title: String(v) }, h('b', { class: 'ellipsis' }, String(v)), h('span', null, l));

  function shotsTab(shots) {
    const an = (S.project.analysis || {});
    const bar = h('div', { class: 'row wrap', style: 'margin-bottom:14px' },
      h('span', { class: 'muted grow' }, App.isText() ? 'Cảnh AI chia từ truyện, vẽ bằng cảnh HTML động. Vẽ lại ở bước Đồ họa.' : 'Khung hình chính của từng cảnh, đã xóa phụ đề/logo cứng. Bấm vào ảnh để so với khung gốc.'),
      h('a', { class: 'btn sm', href: api.J(S.jid) + '/frames.zip?kind=clean' }, icon('download', 15), App.isText() ? 'Tải ảnh cảnh (.zip)' : 'Tải ảnh đã làm sạch (.zip)'),
      App.isText()
        ? h('button', { class: 'btn sm', onclick: redoText }, icon('refresh', 15), 'Chia cảnh lại…')
        : h('button', { class: 'btn sm', onclick: () => reanalyzeDialog(an) }, icon('refresh', 15), 'Dò cảnh lại…'));
    const grid = h('div', { class: 'shot-grid' });
    shots.forEach((s, i) => {
      add(grid, h('div', { class: 'shot-card', onclick: () => shotBox(s, i) },
        h('div', { class: 'shot-img' },
          h('img', { src: App.origImg(s, true), loading: 'lazy', alt: '' }),
          h('span', { class: 'n' }, '#' + (i + 1)),
          h('span', { class: 't' }, fmtTime(s.start) + ' · ' + (s.end - s.start).toFixed(1) + 's')),
        h('div', { class: 'shot-cap clamp2' }, s.text || h('span', { class: 'dim' }, 'Không có lời kể'))));
    });
    return h('div', null, bar, grid);
  }

  async function redoText() {
    const ok = await App.ui.confirmDialog('Chia cảnh lại từ truyện?', 'AI đọc lại truyện, chia cảnh và vẽ lại toàn bộ cảnh. Lời kể đã sửa, giọng đã đọc và hình đã vẽ của dự án này sẽ bị thay.', { ok: 'Chia cảnh lại' });
    if (!ok) return;
    App.runTask(() => api.post(api.J(S.jid) + '/analyze', { auto_voice: false, auto_render: false })).then((r) => r && render());
  }

  function shotBox(s, i) {
    modal({
      title: `Cảnh #${i + 1} · ${fmtTime(s.start, true)} → ${fmtTime(s.end, true)}`,
      size: 'xl',
      body: h('div', { class: 'col' },
        App.compare(api.ws(S.jid, s.frame, 0), api.ws(S.jid, s.clean, 0), 'Khung gốc', 'Đã làm sạch'),
        h('p', { class: 'muted' }, s.text || 'Cảnh này không có lời kể.')),
    });
  }

  function scriptTab(segs) {
    if (!segs.length) return empty('subtitle', 'Chưa có lời kể', 'Video không có phụ đề và chưa nhận dạng được giọng nói.');
    const lang = S.project.lang || 'vi';
    return h('div', null,
      h('div', { class: 'row wrap', style: 'margin-bottom:10px' },
        h('span', { class: 'muted grow' }, 'Lời kể gốc đã tách câu. Muốn sửa kịch bản, sang bước Giọng đọc.'),
        h('a', { class: 'btn sm', href: api.ws(S.jid, 'source/transcript.srt'), download: 'transcript.srt' }, icon('download', 15), '.srt'),
        h('a', { class: 'btn sm', href: api.ws(S.jid, 'source/transcript.txt'), download: 'transcript.txt' }, icon('download', 15), '.txt'),
        h('button', { class: 'btn sm primary', onclick: () => App.go(S.jid, 'voice') }, icon('mic', 15), 'Sửa kịch bản')),
      h('div', { class: 'card transcript', style: 'padding:6px' }, segs.map((g) =>
        h('div', { class: 'tr-row' }, h('span', { class: 't' }, fmtTime(g.start, true)),
          h('div', null, g.orig_text || g.text,
            g.ai_text && g.ai_text !== g.orig_text ? h('div', { class: 'ai-fix' }, icon('sparkle', 13), g.ai_text) : null,
            lang !== 'vi' && g.tr && g.tr[lang] ? h('div', { class: 'ai-fix tr-line' }, h('span', { class: 'badge accent', style: 'margin-right:6px' }, lang.toUpperCase()), g.tr[lang]) : null),
          g.speaker && !/^(narrator|người kể)/i.test(g.speaker) ? h('span', { class: 'badge violet', style: 'align-self:flex-start;flex:none' }, g.speaker) : null))));
  }

  // ---------------------------------------------------------------- AI analysis
  const BEATS = { hook: 'Mở đầu', inciting: 'Biến cố', escalation: 'Leo thang', reveal: 'Hé lộ', mentor: 'Người chỉ dẫn', evidence: 'Bằng chứng', journey: 'Hành trình', climax: 'Cao trào', resolution: 'Kết', other: 'Khác' };
  const VOICE_VI = { child: 'trẻ em', teenager: 'thiếu niên', 'young adult': 'thanh niên', 'middle-aged': 'trung niên', elderly: 'cao tuổi', 'very low pitch': 'giọng rất trầm', 'low pitch': 'giọng trầm', 'moderate pitch': 'giọng vừa', 'high pitch': 'giọng cao', 'very high pitch': 'giọng rất cao' };
  const AI_STEPS = [['story', 'Đọc hiểu truyện', 'Tóm tắt, nhân vật, bối cảnh, nhịp truyện, ý tưởng đăng'], ['script', 'Sửa lời kể', 'Sửa lỗi nhận dạng và dấu câu từng câu'], ['prompts', 'Mô tả từng cảnh', 'Dùng làm prompt khi vẽ lại bằng AI'], ['voice', 'Gợi ý giọng đọc', 'Giới tính, độ tuổi, tốc độ hợp truyện']];

  // ---------------------------------------------------------------- translation
  function trCard(p) {
    const st = S.settings || {}, langs = st.langs || {}, busy = App.isBusy();
    const cur = p.lang || 'vi', all = p.translation || {};
    const opts = Object.keys(langs).filter((k) => k !== 'vi');
    if (!trPick || !opts.includes(trPick)) trPick = cur !== 'vi' ? cur : (p.target_lang && p.target_lang !== 'vi' ? p.target_lang : 'th');
    const t = all[trPick], name = (k) => langs[k] || k;
    const running = busy && S.task.name === 'translate';
    const go = (body) => {
      if (!st.llm_api_key) { toast('Hãy nhập API key cho AI trước (Cài đặt → AI phân tích).', 'info'); App.openSettings(); return; }
      App.runTask(() => api.post(api.J(S.jid) + '/translate', body)).then((ok) => { if (ok) { toast('AI đang dịch…', 'info'); render(); } });
    };
    const switchTo = async (lang) => {
      try {
        const r = await api.post(api.J(S.jid) + '/lang', { lang });
        await App.refreshProject();
        toast(lang === 'vi' ? 'Video mới dùng lại tiếng Việt' : `Video mới dùng ${name(lang)}` + (r.missing ? ` · ${r.missing} câu chưa dịch` : ''), 'ok');
        render();
      } catch (e) { toast(e.message, 'err'); }
    };
    const status = cur !== 'vi' && all[cur]
      ? `Video mới đang dùng ${name(cur)} · ${all[cur].lines || 0} câu do ${all[cur].model || 'AI'} dịch` + (all[cur].missing ? ` · ${all[cur].missing} câu chưa dịch` : '')
      : 'Video mới đang dùng tiếng Việt.';
    return h('div', { class: 'card pad ai-sec', style: 'margin-bottom:16px' },
      h('div', { class: 'section-title' }, icon('subtitle', 15), 'Dịch video sang ngôn ngữ khác'),
      h('p', { class: 'muted', style: 'margin:6px 0 10px' }, `AI (${st.tr_model || st.llm_model || 'DeepSeek'}) dịch lời kể thành giọng kể tự nhiên, phiên âm tên nhân vật, dịch tên chương, tiêu đề, mô tả và thẻ YouTube. Giọng đọc và phụ đề theo ngôn ngữ mới; bản tiếng Việt vẫn được giữ để đổi lại bất cứ lúc nào.`),
      h('div', { class: 'row wrap', style: 'gap:8px' },
        App.ui.seg(opts.map((k) => ({ value: k, label: name(k) })), trPick, (v) => { trPick = v; render(); }),
        h('button', { class: 'btn primary', disabled: busy, onclick: () => go({ lang: trPick }) }, icon('sparkle', 16), t ? 'Dịch lại bằng AI' : 'Dịch bằng AI'),
        t && cur !== trPick ? h('button', { class: 'btn', disabled: busy, onclick: () => switchTo(trPick) }, icon('check', 15), 'Dùng bản ' + name(trPick)) : null,
        t && t.missing ? h('button', { class: 'btn', disabled: busy, onclick: () => go({ lang: trPick, only_missing: true }) }, `Dịch ${t.missing} câu còn thiếu`) : null,
        cur !== 'vi' ? h('button', { class: 'btn ghost', disabled: busy, onclick: () => switchTo('vi') }, icon('undo', 15), 'Về tiếng Việt') : null),
      h('div', { class: 'hint', id: running ? 'tr-msg' : null, style: 'margin-top:10px' }, running ? (S.task.message || 'Đang dịch…') : status),
      t && (t.title_ideas || []).length ? h('div', { class: 'ai-item', style: 'margin-top:10px' },
        h('b', null, 'Tiêu đề ' + name(trPick)),
        t.title_ideas.map((x) => h('div', { class: 'row ai-title' }, h('span', { class: 'grow' }, x), copyBtn(x))),
        t.description ? h('div', { class: 'row' }, h('span', { class: 'grow muted' }, 'Mô tả + thẻ'), copyBtn(t.description + '\n\n' + (t.tags || []).join(', '), 'Chép mô tả + thẻ')) : null) : null);
  }

  function copyBtn(text, label) {
    return h('button', { class: 'btn ghost sm', onclick: async (e) => { e.stopPropagation(); try { await navigator.clipboard.writeText(text); toast('Đã chép', 'ok'); } catch (err) { toast('Trình duyệt không cho chép tự động', 'err'); } } }, icon('copy', 14), label || 'Chép');
  }

  function runAi(steps) {
    if (!(S.settings || {}).llm_api_key) {
      toast('Hãy nhập API key cho AI phân tích trước.', 'info');
      App.openSettings();
      return;
    }
    App.runTask(() => api.post(api.J(S.jid) + '/ai', steps ? { steps } : {})).then((ok) => { if (ok) { toast('AI đang phân tích truyện…', 'info'); render(); } });
  }

  function aiDialog() {
    const pick = new Set(AI_STEPS.map((x) => x[0]));
    modal({
      title: 'Chạy AI phân tích',
      body: h('div', { class: 'col', style: 'gap:14px' },
        h('p', { class: 'muted' }, 'Chọn những phần muốn chạy lại. Câu lời kể bạn đã tự sửa sẽ không bị AI ghi đè.'),
        AI_STEPS.map(([k, name, sub]) => App.ui.toggle(name, true, (v) => (v ? pick.add(k) : pick.delete(k)), sub))),
      actions: [{ label: 'Hủy', class: 'ghost' }, { label: 'Chạy', class: 'primary', icon: 'sparkle', onClick: (close) => { if (!pick.size) return; close(); runAi(AI_STEPS.map((x) => x[0]).filter((k) => pick.has(k))); } }],
    });
  }

  function aiTab(p) {
    const a = p.ai || {}, st = a.story, busy = App.isBusy(), running = busy && ['ai', 'analyze'].includes(S.task.name);
    if (!st) {
      const hasKey = !!(S.settings || {}).llm_api_key;
      return h('div', { class: 'card pad ai-empty' },
        h('div', { class: 'ai-ic' }, running ? h('span', { class: 'spinner lg' }) : icon('sparkle', 26)),
        h('h3', null, running ? 'AI đang đọc truyện…' : 'Để AI đọc hiểu truyện giúp bạn'),
        h('p', { class: 'muted', id: running ? 'ai-msg' : null }, running ? (S.task.message || '') : 'AI tóm tắt cốt truyện, lập hồ sơ nhân vật và bối cảnh để hình vẽ nhất quán, sửa lỗi lời kể, viết mô tả cho từng cảnh, gợi ý giọng đọc, tiêu đề và mô tả YouTube mới.'),
        running ? null : h('div', { class: 'row', style: 'justify-content:center' },
          h('button', { class: 'btn primary', disabled: busy, onclick: () => runAi() }, icon('sparkle', 16), hasKey ? 'Phân tích bằng AI' : 'Nhập API key để bắt đầu'),
          hasKey ? null : h('span', { class: 'hint', style: 'margin:0' }, 'Dùng được mọi dịch vụ tương thích OpenAI.')));
    }
    const u = a.usage || {};
    const sec = (title, ic, ...kids) => h('div', { class: 'card pad ai-sec' }, h('div', { class: 'section-title' }, icon(ic, 15), title), ...kids);
    const chars = st.characters || [], locs = st.locations || [], beats = st.beats || [];
    const nar = st.narrator || {};
    return h('div', { class: 'ai-wrap' },
      h('div', { class: 'row wrap', style: 'margin-bottom:14px' },
        h('span', { class: 'muted grow' }, [a.model, u.calls ? u.calls + ' lượt gọi' : null, u.prompt_tokens ? fmtNum((u.prompt_tokens || 0) + (u.completion_tokens || 0)) + ' token' : null,
          a.script_changed != null ? `đã sửa ${a.script_changed} câu` : null, a.prompts_done ? `${a.prompts_done} mô tả cảnh` : null].filter(Boolean).join(' · ')),
        h('button', { class: 'btn sm', disabled: busy, onclick: aiDialog }, icon('refresh', 15), 'Chạy lại…')),
      h('div', { class: 'ai-grid' },
        h('div', { class: 'col' },
          sec('Cốt truyện', 'file',
            h('p', { class: 'ai-logline' }, st.logline || ''),
            h('p', { class: 'muted' }, st.summary || ''),
            h('div', { class: 'chips' }, [st.genre, st.tone, ...(st.themes || [])].filter(Boolean).map((x) => h('span', { class: 'badge' }, x)))),
          st.hook ? sec('Vì sao giữ chân người xem', 'magnet', h('p', { class: 'muted' }, st.hook)) : null,
          beats.length ? sec('Nhịp truyện', 'layers', h('div', { class: 'beats' }, beats.map((b) => h('div', { class: 'beat' },
            h('span', { class: 'mono muted' }, fmtTime(b.start)),
            h('div', null, h('b', null, b.title, h('span', { class: 'badge', style: 'margin-left:8px' }, BEATS[b.function] || b.function)), b.summary ? h('div', { class: 'muted', style: 'font-size:13px;margin-top:2px' }, b.summary) : null))))) : null,
          (st.suggestions || []).length ? sec('Gợi ý để bản làm lại cuốn hơn', 'sparkle', h('ul', { class: 'ai-list' }, st.suggestions.map((x) => h('li', null, x)))) : null),
        h('div', { class: 'col' },
          chars.length ? sec('Nhân vật', 'user', chars.map((c) => h('div', { class: 'ai-item' },
            h('b', null, c.name), h('span', { class: 'muted' }, [c.role, c.age, c.personality].filter(Boolean).join(' · ')),
            c.look_en ? h('div', { class: 'ai-en' }, c.look_en) : null))) : null,
          locs.length ? sec('Bối cảnh', 'image', locs.map((c) => h('div', { class: 'ai-item' },
            h('b', null, c.name), c.description ? h('span', { class: 'muted' }, c.description) : null,
            c.look_en ? h('div', { class: 'ai-en' }, c.look_en) : null))) : null,
          sec('Hình và giọng', 'brush',
            st.original_style ? h('div', { class: 'ai-item' }, h('b', null, 'Phong cách gốc'), h('span', { class: 'muted' }, st.original_style)) : null,
            st.visual_style_en ? h('div', { class: 'ai-item' }, h('div', { class: 'row' }, h('b', { class: 'grow' }, 'Phong cách mới đề xuất'), copyBtn(st.visual_style_en)), h('div', { class: 'ai-en' }, st.visual_style_en)) : null,
            h('div', { class: 'ai-item' }, h('b', null, 'Người kể'), h('span', { class: 'muted' }, [nar.gender === 'female' ? 'Nữ' : nar.gender === 'male' ? 'Nam' : null, VOICE_VI[nar.age] || nar.age, VOICE_VI[nar.pitch] || nar.pitch, nar.speed ? 'tốc độ ' + nar.speed : null, nar.notes].filter(Boolean).join(' · ')))),
          sec('Bộ đăng YouTube', 'export',
            (st.title_ideas || []).map((x) => h('div', { class: 'row ai-title' }, h('span', { class: 'grow' }, x), copyBtn(x))),
            st.description ? h('div', { class: 'ai-item' }, h('div', { class: 'row' }, h('b', { class: 'grow' }, 'Mô tả'), copyBtn(st.description)), h('div', { class: 'muted desc-box', style: 'font-size:13px' }, st.description)) : null,
            (st.tags || []).length ? h('div', { class: 'ai-item' }, h('div', { class: 'row' }, h('b', { class: 'grow' }, 'Thẻ'), copyBtn(st.tags.join(', '))), h('div', { class: 'chips' }, st.tags.map((x) => h('span', { class: 'badge' }, x)))) : null))));
  }

  function chaptersTab(ch) {
    if (!ch.length) return empty('layers', 'Video không chia chương', 'Kênh gốc không đặt mốc chương trong mô tả.');
    return h('div', { class: 'card' }, ch.map((c, i) => h('div', { class: 'chapter-row' },
      h('span', { class: 'mono muted' }, fmtTime(c.start)), h('b', { style: 'font-weight:560' }, `${i + 1}. ${c.title}`), h('span', { class: 'muted mono', style: 'font-size:12px' }, fmtDur(c.end - c.start)))));
  }

  function descTab(m) {
    return h('div', { class: 'col' },
      (m.tags || []).length ? h('div', { class: 'chips' }, m.tags.slice(0, 40).map((t) => h('span', { class: 'badge' }, t))) : null,
      h('div', { class: 'card pad desc-box' }, m.description || 'Không có mô tả.'));
  }

  function reanalyzeDialog(an) {
    const o = { threshold: an.threshold || 12, min_shot: an.min_shot || 2, clean_mode: an.clean_mode || 'inpaint' };
    const mode = h('select', { class: 'select', onchange: (e) => (o.clean_mode = e.target.value) },
      [['inpaint', 'Xóa phụ đề + logo'], ['crop', 'Cắt dải dưới rồi phóng to'], ['none', 'Giữ nguyên']].map(([v, l]) => h('option', { value: v, selected: o.clean_mode === v }, l)));
    const run = async (close, body) => {
      const ok = await confirmDialog('Dò cảnh lại?', 'Danh sách cảnh sẽ được tạo lại từ đầu: hình đã vẽ lại và các chỉnh sửa cắt/gộp trên timeline sẽ mất. Lời kể và giọng đọc được giữ.', { ok: 'Dò lại', danger: true });
      if (!ok) return;
      close();
      const started = await App.runTask(() => api.post(api.J(S.jid) + '/analyze', body));
      if (started) toast('Đang dò lại cảnh…', 'info');
    };
    modal({
      title: 'Dò cảnh lại',
      body: h('div', { class: 'col', style: 'gap:16px' },
        field('Độ nhạy dò cảnh', range({ min: 6, max: 25, step: 1, value: o.threshold, onInput: (v) => (o.threshold = v) }), 'Giảm để bắt được nhiều chỗ chuyển cảnh hơn (mặc định 12).'),
        field('Cảnh ngắn nhất', range({ min: 1, max: 6, step: 0.5, value: o.min_shot, format: (v) => v + ' s', onInput: (v) => (o.min_shot = v) })),
        field('Xóa chữ trên khung hình', mode)),
      actions: [
        { label: 'Tải lại cả video', class: 'ghost', icon: 'download', onClick: (c) => run(c, { ...o, redownload: true }) },
        { label: 'Dò cảnh lại', class: 'primary', icon: 'refresh', onClick: (c) => run(c, o) },
      ],
    });
  }

  App.views.data = {
    mount,
    unmount() { root = null; },
    onProject(p, o) {
      // re-render when the analysis lands or shots are rebuilt; skip silent refreshes that change nothing visible
      if (!o.silent || App.analyzed() !== wasAnalyzed) render();
    },
    onTask(t) {
      if (!root) return;
      const msg = $('#wait-msg', root), bar = $('#wait-bar', root), aiMsg = $('#ai-msg', root);
      if (aiMsg && t && t.state === 'running') aiMsg.textContent = t.message || '';
      const trMsg = $('#tr-msg', root);
      if (trMsg && t && t.state === 'running') trMsg.textContent = t.message || '';
      if (t && t.state === 'running') {
        if (msg) { msg.textContent = t.message || ''; bar.style.width = t.progress * 100 + '%'; }
        else if (!App.analyzed()) render();
      }
    },
    onTaskEnd() { render(); },
  };
})();
