/* Cảnh HTML editor: live player + per-scene direction, cast and set editing, AI directing, render. */
const $ = (q, r = document) => r.querySelector(q);
const $$ = (q, r = document) => [...r.querySelectorAll(q)];
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmt = (t) => { t = Math.max(0, t || 0); const m = Math.floor(t / 60), s = Math.floor(t % 60); return `${m}:${String(s).padStart(2, "0")}`; };
const E = { jid: null, data: null, plan: null, tab: "scene", t: 0, playing: false, poll: null, scene: null, wasRunning: false };

async function api(path, o = {}) {
  const opt = { ...o };
  if (o.json !== undefined) { opt.method = o.method || "POST"; opt.headers = { "Content-Type": "application/json" }; opt.body = JSON.stringify(o.json); delete opt.json; }
  const r = await fetch(path, opt);
  const d = (r.headers.get("content-type") || "").includes("json") ? await r.json() : await r.text();
  if (!r.ok) throw new Error((d && d.detail) || r.statusText);
  return d;
}
function toast(m, err) { const t = $("#toast"); t.textContent = m; t.className = "toast" + (err ? " err" : ""); clearTimeout(t._h); t._h = setTimeout(() => t.classList.add("hidden"), err ? 7000 : 3000); }
async function act(fn, ok) { try { const r = await fn(); if (ok) toast(ok); return r; } catch (e) { toast(e.message, true); } }

/* ------------------------------------------------------------ boot */
async function boot() {
  const jobs = await api("/api/jobs");
  const q = new URLSearchParams(location.search).get("job") || location.hash.slice(1);
  E.jid = jobs.some((j) => j.id === q) ? q : (jobs[0] || {}).id;
  $("#jobSel").innerHTML = jobs.map((j) => `<option value="${esc(j.id)}">${esc((j.title || j.id).slice(0, 60))}</option>`).join("");
  $("#jobSel").value = E.jid || "";
  $("#jobSel").onchange = (e) => { history.replaceState(null, "", "?job=" + e.target.value); load(e.target.value); };
  $("#tabs").onclick = (e) => { const b = e.target.closest("button"); if (b) { E.tab = b.dataset.t; $$("#tabs button").forEach((x) => x.classList.toggle("on", x === b)); renderPanel(); } };
  $("#btnPlay").onclick = togglePlay;
  $("#scrub").oninput = (e) => { pause(); seek(+e.target.value); };
  $("#engine").onchange = (e) => act(() => api(`/api/jobs/${E.jid}/hv/engine`, { json: { engine: e.target.value } }), e.target.value === "html" ? "Xuất video sẽ dùng cảnh HTML" : "Xuất video dùng ảnh vẽ lại");
  $("#tkLog").onclick = () => $("#tkLogs").classList.toggle("hidden");
  $("#tkCancel").onclick = () => act(() => api(`/api/jobs/${E.jid}/cancel`, { method: "POST" }), "Đã gửi lệnh hủy");
  new ResizeObserver(() => HV.fit($("#stage").clientWidth, $("#stage").clientHeight)).observe($("#stagebox"));
  document.addEventListener("keydown", (e) => { if (e.code === "Space" && !/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); togglePlay(); } });
  if (E.jid) load(E.jid); else $("#stageMsg").textContent = "Chưa có dự án nào — tạo ở Studio trước.";
  startPoll();
}

async function load(jid, keepT) {
  E.jid = jid; pause();
  $("#stageMsg").classList.remove("hidden"); $("#stageMsg").textContent = "Đang dựng cảnh…";
  try {
    E.data = await api(`/api/jobs/${jid}/hv`);
  } catch (e) { $("#stageMsg").textContent = e.message; return; }
  $("#engine").value = E.data.engine;
  const src = E.data.hv.source;
  $("#srcBadge").textContent = src === "ai" ? `AI dàn cảnh · ${E.data.hv.model || ""}` : "dàn cảnh tự động";
  $("#srcBadge").className = "badge " + (src === "ai" ? "ai" : "");
  await reloadPlan(keepT ? E.t : 0);
  renderStrip(); renderPanel();
}
async function reloadPlan(t) {
  E.plan = await api(`/api/jobs/${E.jid}/hv/plan`);
  const dur = HV.init(E.plan, $("#stage"));
  HV.fit($("#stage").clientWidth, $("#stage").clientHeight);
  $("#stageMsg").classList.add("hidden");
  $("#scrub").max = dur; $("#tDur").textContent = fmt(dur);
  const a = $("#audio");
  if (E.plan.audio) { if (!a.src.endsWith(E.plan.audio)) a.src = E.plan.audio; } else a.removeAttribute("src");
  seek(Math.min(t || 0, dur - 0.05));
}

/* ------------------------------------------------------------ transport */
function seek(t) {
  E.t = t; HV.seek(t);
  $("#scrub").value = t; $("#tNow").textContent = fmt(t);
  const sc = sceneAt(t);
  if (sc && (!E.scene || E.scene.id !== sc.id)) {
    E.scene = sc;
    $$("#strip .chip").forEach((c) => c.classList.toggle("on", +c.dataset.shot === sc.shot));
    const chip = $(`#strip .chip[data-shot="${sc.shot}"]`); if (chip && !E.playing) chip.scrollIntoView({ block: "nearest", inline: "nearest" });
    if (E.tab === "scene" && !E.playing) renderPanel();
  }
  if (sc) $("#sceneLbl").textContent = `Cảnh #${sc.shot} · ${setName(sc.set)}`;
}
const sceneAt = (t) => { const s = E.plan?.scenes || []; let lo = 0, hi = s.length - 1, k = 0; while (lo <= hi) { const m = (lo + hi) >> 1; if (s[m].start <= t) { k = m; lo = m + 1; } else hi = m - 1; } return s[k]; };
const setName = (id) => (id || "").startsWith("img") ? "ảnh gốc/vẽ lại" : (E.data.hv.sets[id] || {}).name || id;
function togglePlay() { E.playing ? pause() : play(); }
function play() {
  E.playing = true; $("#btnPlay").textContent = "⏸";
  const a = $("#audio");
  if (a.src) { a.currentTime = E.t; a.play().catch(() => {}); }
  const t0 = performance.now(), base = E.t;
  const loop = () => {
    if (!E.playing) return;
    const t = a.src && !a.paused ? a.currentTime : base + (performance.now() - t0) / 1000;
    if (t >= HV.duration()) { pause(); return; }
    seek(t); requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}
function pause() { E.playing = false; $("#btnPlay").textContent = "▶"; $("#audio").pause(); if (E.tab === "scene" && E.data) renderPanel(); }

function renderStrip() {
  const shots = Object.fromEntries(E.data.shots.map((s) => [s.id, s]));
  $("#strip").innerHTML = E.plan.scenes.map((sc) => {
    const s = shots[sc.shot] || {}, n = sc.actors.length;
    return `<div class="chip" data-shot="${sc.shot}" data-t="${sc.start}" title="${esc(s.text || "")}"><img src="/ws/${E.jid}/${s.thumb}" loading="lazy">
      <div>#${sc.shot} · ${esc(setName(sc.set))}</div><div class="muted">${fmt(sc.start)} · ${n ? n + " nhân vật" : "không người"}</div></div>`;
  }).join("");
  $("#strip").onclick = (e) => { const c = e.target.closest(".chip"); if (c) { pause(); seek(+c.dataset.t + 0.01); } };
}

/* ------------------------------------------------------------ panels */
function renderPanel() {
  if (!E.data) return;
  ({ scene: panelScene, cast: panelCast, sets: panelSets, build: panelBuild })[E.tab]();
}
const opt = (list, v, labels = {}) => list.map((x) => `<option value="${x}" ${x === v ? "selected" : ""}>${esc(labels[x] || x)}</option>`).join("");
const L = {
  expr: { neutral: "bình thường", happy: "vui", sad: "buồn", angry: "giận", scared: "sợ", surprised: "ngạc nhiên", worried: "lo âu", crying: "khóc", sleepy: "lim dim", smirk: "nhếch mép" },
  action: { idle: "đứng yên", nod: "gật đầu", tremble: "run", jump: "giật mình", bow: "cúi", sway: "lắc lư", float: "lơ lửng", walk_in_left: "đi vào từ trái", walk_in_right: "đi vào từ phải", walk_out_left: "đi ra trái", walk_out_right: "đi ra phải" },
  slot: { far_left: "sát trái", left: "trái", center_left: "giữa-trái", center: "giữa", center_right: "giữa-phải", right: "phải", far_right: "sát phải", back_left: "sau-trái", back_center: "sau-giữa", back_right: "sau-phải" },
  camera: { push_in: "đẩy vào", pull_out: "kéo ra", pan_left: "lia trái", pan_right: "lia phải", wide: "toàn cảnh", medium: "trung cảnh", close: "cận mặt", tilt_up: "ngước lên", static: "đứng yên", shake: "rung" },
  fx: { night: "đêm", lamp: "đèn dầu", red: "đỏ rùng rợn", cold: "lạnh", sepia: "hồi tưởng", dark: "tối", fog: "sương", rain: "mưa", smoke: "khói nhang", dust: "bụi bay", flicker: "chập chờn", lightning: "sét", rays: "tia nắng", glow: "hào quang", vignette: "viền tối", grain: "hạt phim", shake: "rung" },
  pose: { stand: "đứng", sit: "ngồi" },
  arms: { auto: "tự động", down: "buông", hold: "chắp/ôm", face: "che mặt", up: "giơ lên", point: "chỉ", akimbo: "chống hông", pray: "vái", wave: "vẫy" },
  template: { room: "nhà cổ (trong nhà)", ward: "phòng hiện đại / viện", road: "con đường", village: "làng", field: "ruộng", river: "sông", forest: "rừng", graveyard: "nghĩa địa", temple: "đình/chùa", stage: "sân khấu", kitchen: "bếp", bedroom: "phòng ngủ", street: "phố", sky: "trời đêm", plain: "nền trơn" },
  time: { day: "ngày", dawn: "bình minh", dusk: "hoàng hôn", night: "đêm", storm: "giông" },
};

function panelScene() {
  const sc = E.scene || sceneAt(E.t); if (!sc) return;
  const V = E.data.vocab, hv = E.data.hv, d = hv.shots[String(sc.shot)] || { set: sc.set, actors: [], camera: {}, fx: [] };
  const shot = E.data.shots.find((s) => s.id === sc.shot) || {};
  const castIds = Object.keys(hv.cast);
  const setOpts = Object.entries(hv.sets).map(([k, v]) => `<option value="${k}" ${d.set === k ? "selected" : ""}>${esc(v.name)} · ${esc(L.template[v.template] || v.template)}</option>`).join("") +
    `<option value="image" ${d.set === "image" ? "selected" : ""}>🖼 Ảnh gốc / ảnh vẽ lại của cảnh</option>`;
  $("#panel").innerHTML = `
    <div class="card"><h4>Cảnh #${sc.shot} <span class="mono">${fmt(sc.start)}–${fmt(sc.end)}</span></h4>
      <div class="narr">${esc(shot.text || "— không lời —")}</div>
      <div class="row" style="margin-top:8px"><label>Bối cảnh<select id="dSet">${setOpts}</select></label></div>
    </div>
    <div class="card"><h4>Nhân vật trong cảnh <button class="small" id="dAdd" ${castIds.length ? "" : "disabled"}>+ Thêm</button></h4>
      ${(d.actors || []).map((a, i) => `<div class="actor" data-i="${i}">
        <div class="row"><label>Ai<select data-k="cast">${castIds.map((c) => `<option value="${c}" ${c === a.cast ? "selected" : ""}>${esc(hv.cast[c].name)}</option>`).join("")}</select></label>
          <label>Vị trí<select data-k="slot">${opt(V.slots, a.slot, L.slot)}</select></label><button class="small danger" data-del="${i}">✕</button></div>
        <div class="row"><label>Nét mặt<select data-k="expr">${opt(V.exprs, a.expr, L.expr)}</select></label><label>Hành động<select data-k="action">${opt(V.actions, a.action, L.action)}</select></label></div>
        <div class="row"><label>Tư thế<select data-k="pose">${opt(V.poses, a.pose, L.pose)}</select></label><label>Tay<select data-k="arms">${opt(V.arms, a.arms || "auto", L.arms)}</select></label></div>
      </div>`).join("") || `<p class="hint">Cảnh không có nhân vật.</p>`}
    </div>
    <div class="card"><h4>Máy quay &amp; hiệu ứng</h4>
      <div class="row"><label>Chuyển động<select id="dCam">${opt(V.cameras, (d.camera || {}).preset || "push_in", L.camera)}</select></label>
        <label>Hướng vào<select id="dFocus"><option value="">—</option>${(d.actors || []).map((a) => `<option value="${a.cast}" ${(d.camera || {}).focus === a.cast ? "selected" : ""}>${esc(hv.cast[a.cast]?.name || a.cast)}</option>`).join("")}</select></label></div>
      <div class="chips" id="dFx" style="margin-top:8px">${V.fx.map((f) => `<label class="${(d.fx || []).includes(f) ? "on" : ""}"><input type="checkbox" value="${f}" ${(d.fx || []).includes(f) ? "checked" : ""}>${esc(L.fx[f] || f)}</label>`).join("")}</div>
    </div>
    <div class="row"><button id="dPrev">Chép cảnh trước</button><span class="hint">Mọi thay đổi được lưu ngay.</span></div>`;
  const collect = () => ({
    set: $("#dSet").value,
    actors: $$(".actor").map((el) => Object.fromEntries($$("select", el).map((s) => [s.dataset.k, s.value === "auto" ? null : s.value]))),
    camera: { preset: $("#dCam").value, focus: $("#dFocus").value || null },
    fx: $$("#dFx input:checked").map((x) => x.value),
  });
  const save = async (d2) => { await act(() => api(`/api/jobs/${E.jid}/hv/shots/${sc.shot}`, { method: "PUT", json: d2 || collect() })); await refreshData(); };
  $("#panel").onchange = (e) => { if (e.target.closest("#dFx")) e.target.parentElement.classList.toggle("on", e.target.checked); save(); };
  $("#panel").onclick = (e) => {
    const del = e.target.closest("[data-del]");
    if (del) { const d2 = collect(); d2.actors.splice(+del.dataset.del, 1); save(d2); }
  };
  $("#dAdd").onclick = () => { const d2 = collect(); const used = new Set(d2.actors.map((a) => a.cast)); d2.actors.push({ cast: castIds.find((c) => !used.has(c)) || castIds[0], slot: ["center", "left", "right", "center_left", "center_right"][d2.actors.length % 5], expr: "neutral", action: "idle", pose: "stand" }); save(d2); };
  $("#dPrev").onclick = async () => { await act(() => api(`/api/jobs/${E.jid}/hv/shots/${sc.shot}/copy-prev`, { method: "POST" })); await refreshData(); };
}
async function refreshData() {
  E.data = await api(`/api/jobs/${E.jid}/hv`);
  const t = E.t; E.scene = null;
  await reloadPlan(t); renderStrip(); renderPanel();
}

function panelCast() {
  const V = E.data.vocab, hv = E.data.hv;
  const ages = { child: "trẻ em", teen: "thiếu niên", adult: "thanh niên", middle: "trung niên", elderly: "người già" };
  $("#panel").innerHTML = Object.entries(hv.cast).map(([id, c]) => {
    const s = HV.defaultSpec(c);
    return `<div class="card castcard" data-id="${id}"><div class="pv">${HV.character(s, { expr: "neutral" }).svg}</div><div>
      <div class="row"><label>Tên<input data-k="name" value="${esc(c.name || id)}"></label><button class="small danger" data-del="${id}" title="Xóa nhân vật">✕</button></div>
      <div class="row"><label>Giới<select data-k="gender">${opt(V.genders, s.gender, { male: "nam", female: "nữ" })}</select></label><label>Tuổi<select data-k="age">${opt(V.ages, s.age, ages)}</select></label></div>
      <div class="row"><label>Tóc<select data-k="hair">${opt(V.hairs, s.hair)}</select></label><label>Áo<select data-k="top">${opt(V.tops, s.top)}</select></label></div>
      <div class="row"><label>Da<input type="color" data-k="skin" value="${s.skin}"></label><label>Tóc<input type="color" data-k="hair_color" value="${s.hair_color}"></label>
        <label>Áo<input type="color" data-k="top_color" value="${s.top_color}"></label><label>Quần<input type="color" data-k="bottom_color" value="${s.bottom_color}"></label></div>
      <div class="chips" style="margin-top:6px">${V.extras.map((x) => `<label class="${s.extras.includes(x) ? "on" : ""}"><input type="checkbox" value="${x}" ${s.extras.includes(x) ? "checked" : ""}>${x}</label>`).join("")}</div>
    </div></div>`;
  }).join("") + `<button id="cNew">+ Nhân vật mới</button><p class="hint">Nhân vật được vẽ hoàn toàn bằng code SVG từ các thông số này, nên giữ nhất quán ở mọi cảnh.</p>`;
  const spec = (card) => {
    const o = Object.fromEntries($$("[data-k]", card).map((el) => [el.dataset.k, el.value]));
    o.extras = $$(".chips input:checked", card).map((x) => x.value); return o;
  };
  $("#panel").oninput = (e) => { // live preview while editing
    const card = e.target.closest(".castcard"); if (!card) return;
    if (e.target.type === "checkbox") e.target.parentElement.classList.toggle("on", e.target.checked);
    $(".pv", card).innerHTML = HV.character(spec(card), { expr: "neutral" }).svg;
  };
  $("#panel").onchange = async (e) => {
    const card = e.target.closest(".castcard"); if (!card) return;
    await act(() => api(`/api/jobs/${E.jid}/hv/cast/${card.dataset.id}`, { method: "PUT", json: spec(card) }));
    E.data = await api(`/api/jobs/${E.jid}/hv`); await reloadPlan(E.t);
  };
  $("#panel").onclick = async (e) => {
    const del = e.target.closest("[data-del]");
    if (del && confirm("Xóa nhân vật này khỏi mọi cảnh?")) { await act(() => api(`/api/jobs/${E.jid}/hv/cast/${del.dataset.del}`, { method: "DELETE" })); await refreshData(); }
    if (e.target.id === "cNew") { const name = prompt("Tên nhân vật?"); if (name) { await act(() => api(`/api/jobs/${E.jid}/hv/cast/${encodeURIComponent(name)}`, { method: "PUT", json: { name } })); await refreshData(); } }
  };
}

function panelSets() {
  const V = E.data.vocab, hv = E.data.hv;
  const used = {}; Object.values(hv.shots).forEach((d) => (used[d.set] = (used[d.set] || 0) + 1));
  $("#panel").innerHTML = Object.entries(hv.sets).sort((a, b) => (used[b[0]] || 0) - (used[a[0]] || 0)).map(([id, s]) => {
    const p = s.params || {};
    const pv = s.use_svg && E.plan.sets[id]?.svg ? E.plan.sets[id].svg : HV.set(s.template, p).svg;
    return `<div class="card" data-id="${id}"><h4>${esc(s.name)} <span class="muted">${used[id] || 0} cảnh</span></h4><div class="setpv">${pv}</div>
      <div class="row"><label>Tên<input data-k="name" value="${esc(s.name)}"></label><label>Mẫu<select data-k="template">${opt(V.templates.filter((t) => t !== "image"), s.template, L.template)}</select></label>
        <label>Thời điểm<select data-k="time"><option value="">mặc định</option>${opt(V.times, p.time, L.time)}</select></label></div>
      ${["room", "ward", "bedroom"].includes(s.template) ? `<div class="chips" style="margin-top:6px">${V.props.map((x) => `<label class="${(p.props || []).includes(x) ? "on" : ""}"><input type="checkbox" value="${x}" ${(p.props || []).includes(x) ? "checked" : ""}>${x}</label>`).join("")}</div>` : ""}
      ${s.svg ? `<label class="chips" style="margin-top:6px"><label class="${s.use_svg ? "on" : ""}"><input type="checkbox" data-svg ${s.use_svg ? "checked" : ""}>Dùng bối cảnh AI tự code (SVG)</label></label>` : ""}
    </div>`;
  }).join("") || `<p class="hint">Chưa có bối cảnh.</p>`;
  $("#panel").onchange = async (e) => {
    const card = e.target.closest(".card[data-id]"); if (!card) return;
    if (e.target.type === "checkbox") e.target.parentElement.classList.toggle("on", e.target.checked);
    const body = { name: $('[data-k="name"]', card).value, template: $('[data-k="template"]', card).value,
      params: { time: $('[data-k="time"]', card).value || undefined, props: $$(".chips input:not([data-svg]):checked", card).map((x) => x.value) } };
    const svg = $("[data-svg]", card); if (svg) body.use_svg = svg.checked;
    await act(() => api(`/api/jobs/${E.jid}/hv/sets/${card.dataset.id}`, { method: "PUT", json: body }));
    E.data = await api(`/api/jobs/${E.jid}/hv`); await reloadPlan(E.t); renderPanel();
  };
}

function panelBuild() {
  const D = E.data, st = D.stats, r = D.render || {};
  const busy = E.task && E.task.state === "running";
  const out = r.output, pv = r.preview;
  $("#panel").innerHTML = `
    <div class="card"><h4>Trạng thái</h4>
      <p style="margin:0">${D.hv.source === "ai" ? `🤖 AI dàn cảnh (${esc(D.hv.model || "")})` : "⚙ Dàn cảnh tự động theo từ khóa"} · ${st.cast} nhân vật · ${st.sets} bối cảnh · ${st.with_actors}/${st.shots} cảnh có nhân vật</p>
      ${!E.plan.voiced ? `<div class="warn" style="margin-top:8px">Chưa lồng tiếng: video dựng theo nhịp gốc, chưa có lời đọc. Lồng tiếng ở Studio trước để hình khớp giọng mới.</div>`
        : E.plan.coverage && E.plan.coverage[0] < E.plan.coverage[1] ? `<div class="warn" style="margin-top:8px">Giọng đọc hiện mới có ${E.plan.coverage[0]}/${E.plan.coverage[1]} câu (bản thử) nên video chỉ dài ${fmt(E.plan.duration)}. Lồng tiếng đủ ở Studio để xuất bản đầy đủ.</div>` : ""}
    </div>
    <div class="card"><h4>Dàn cảnh bằng AI</h4>
      <p class="hint" style="margin-top:0">AI (OpenCode Go) đọc truyện, thiết kế nhân vật/bối cảnh bằng thông số code, rồi xem từng khung gốc + lời kể để chọn bối cảnh, ai xuất hiện, đứng đâu, nét mặt, máy quay và hiệu ứng cho từng cảnh.</p>
      <div class="chips"><label class="on"><input type="checkbox" id="bVision" checked>AI xem khung gốc</label><label><input type="checkbox" id="bSvg">AI tự code bối cảnh SVG riêng</label></div>
      ${!D.has_llm ? `<div class="warn" style="margin-top:8px">Cần nhập OpenCode Go API key ở ⚙ Cài đặt.</div>` : !D.has_story ? `<div class="warn" style="margin-top:8px">Cần chạy "Phân tích AI" (bước Truyện) trước.</div>` : ""}
      <div class="row" style="margin-top:10px"><button class="primary" id="bAi" ${busy || !D.has_llm || !D.has_story ? "disabled" : ""}>🤖 AI dàn cảnh lại toàn bộ</button>
        <button id="bAuto" ${busy ? "disabled" : ""}>⚙ Dàn tự động (không AI)</button></div>
      <p class="hint">Dàn lại sẽ ghi đè các chỉnh sửa tay ở tab Cảnh.</p>
    </div>
    <div class="card"><h4>Xuất video từ cảnh HTML</h4>
      <div class="row"><label>Watermark<input id="bWm" value="${esc(r.watermark || "")}" placeholder="TÊN KÊNH CỦA BẠN"></label>
        <label>Độ phân giải<select id="bRes"><option value="1080">1080p</option><option value="720" ${String(r.resolution) === "720" ? "selected" : ""}>720p</option></select></label></div>
      <div class="chips" style="margin-top:8px"><label class="on"><input type="checkbox" id="bCards" checked>Thẻ tên chương</label><label class="on"><input type="checkbox" id="bDlg" checked>Lời thoại chữ vàng + tên người nói</label></div>
      <div class="row" style="margin-top:10px"><button id="bPrev" ${busy ? "disabled" : ""}>Xem trước 45 giây</button><button class="primary" id="bFull" ${busy ? "disabled" : ""}>Xuất video đầy đủ</button></div>
      <p class="hint">Trình duyệt (Chrome/Edge chạy ngầm) chụp từng khung hình của trang HTML rồi ffmpeg ghép thành MP4 kèm lời đọc và nhạc nền. Máy này ~80–100 khung/giây ở 720p.</p>
      <div class="result">${out && out.engine === "html" ? `<video controls src="/ws/${E.jid}/${out.file}?v=${out.v}"></video><div class="links"><a href="/ws/${E.jid}/${out.file}?v=${out.v}" download>⬇ final.mp4</a></div>` : ""}
        ${pv && pv.engine === "html" ? `<p class="hint">Bản xem trước:</p><video controls src="/ws/${E.jid}/${pv.file}?v=${pv.v}"></video>` : ""}</div>
    </div>`;
  const direct = (mode) => act(() => api(`/api/jobs/${E.jid}/hv/direct`, { json: { mode, vision: $("#bVision").checked, svg: $("#bSvg").checked } }), mode === "ai" ? "AI đang dàn cảnh…" : "Đang dàn cảnh…");
  $("#panel").onchange = (e) => { if (e.target.type === "checkbox") e.target.parentElement.classList.toggle("on", e.target.checked); };
  $("#bAi").onclick = () => confirm("AI dàn cảnh lại toàn bộ (ghi đè chỉnh sửa tay)?") && direct("ai");
  $("#bAuto").onclick = () => confirm("Dàn cảnh tự động lại toàn bộ (ghi đè chỉnh sửa tay)?") && direct("auto");
  const ropts = (preview) => ({ preview, watermark: $("#bWm").value, resolution: $("#bRes").value, cards: $("#bCards").checked, dialog_color: $("#bDlg").checked });
  $("#bPrev").onclick = () => act(() => api(`/api/jobs/${E.jid}/hv/render`, { json: ropts(true) }));
  $("#bFull").onclick = () => act(() => api(`/api/jobs/${E.jid}/hv/render`, { json: ropts(false) }));
}

/* ------------------------------------------------------------ task polling */
function startPoll() {
  clearInterval(E.poll);
  E.poll = setInterval(async () => {
    if (!E.jid) return;
    let t; try { t = await api(`/api/jobs/${E.jid}/task`); } catch { return; }
    E.task = t && t.name ? t : null;
    const bar = $("#taskbar");
    if (!E.task) { bar.classList.add("hidden"); return; }
    bar.classList.remove("hidden"); bar.classList.toggle("error", t.state === "error"); bar.classList.toggle("done", t.state === "done");
    const names = { hv: "Dàn cảnh", render: "Xuất video", ai: "Phân tích AI", voice: "Lồng tiếng", restyle: "Vẽ lại", analyze: "Phân tích" };
    $("#tkName").textContent = (names[t.name] || t.name) + ({ done: " ✓", error: " ✗", cancelled: " (đã hủy)" }[t.state] || "");
    $("#tkMsg").textContent = t.state === "error" ? t.error : t.message || "";
    $("#tkProg").style.width = (t.progress * 100).toFixed(1) + "%"; $("#tkPct").textContent = (t.progress * 100).toFixed(0) + "%";
    $("#tkCancel").classList.toggle("hidden", t.state !== "running");
    $("#tkLogs").textContent = (t.logs || []).join("\n");
    const running = t.state === "running";
    if (E.wasRunning && !running) { if (t.state === "done") toast("Xong: " + (names[t.name] || t.name)); await load(E.jid, true); }
    else if (running !== E.wasRunning && E.tab === "build") renderPanel();
    E.wasRunning = running;
  }, 1000);
}

boot();
