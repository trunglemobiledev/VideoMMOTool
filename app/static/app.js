/* VideoMMO Studio – vanilla JS front-end */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmtT = (t) => { t = Math.max(0, +t || 0); const m = Math.floor(t / 60), s = Math.floor(t % 60); return `${m}:${String(s).padStart(2, "0")}`; };
const fmtDur = (t) => { t = +t || 0; const h = Math.floor(t / 3600), m = Math.floor((t % 3600) / 60), s = Math.floor(t % 60); return h ? `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}` : `${m}:${String(s).padStart(2, "0")}`; };
const num = (n) => (n == null ? "–" : Number(n).toLocaleString("vi-VN"));

const S = { settings: null, jobs: [], jid: null, proj: null, task: null, tab: "data", edits: {}, gview: "both", poll: null, lastTaskState: null, filter: "" };

async function api(path, opts = {}) {
  const o = { ...opts };
  if (o.json !== undefined) { o.method = o.method || "POST"; o.headers = { "Content-Type": "application/json" }; o.body = JSON.stringify(o.json); delete o.json; }
  const r = await fetch(path, o);
  const ct = r.headers.get("content-type") || "";
  const data = ct.includes("json") ? await r.json() : await r.text();
  if (!r.ok) throw new Error((data && data.detail) || r.statusText);
  return data;
}
function toast(msg, err = false) {
  const t = $("#toast"); t.textContent = msg; t.className = "toast" + (err ? " err" : "");
  clearTimeout(t._h); t._h = setTimeout(() => t.classList.add("hidden"), err ? 7000 : 3500);
}
const ws = (rel, v) => rel ? `/ws/${S.jid}/${rel}${v ? `?v=${v}` : ""}` : "";
async function act(fn, okMsg) { try { const r = await fn(); if (okMsg) toast(okMsg); return r; } catch (e) { toast(e.message, true); } }

/* ------------------------------------------------------------ boot */
async function boot() {
  S.settings = await api("/api/settings");
  await loadJobs();
  const fromHash = location.hash.slice(1);
  if (fromHash && S.jobs.some((j) => j.id === fromHash)) openJob(fromHash); else showNew();
  $("#btnNew").onclick = showNew;
  $("#formNew").onsubmit = createJob;
  $("#btnSettings").onclick = openSettings;
  $("#formSettings").onsubmit = saveSettings;
  $("#btnCancel").onclick = () => act(() => api(`/api/jobs/${S.jid}/cancel`, { method: "POST" }), "Đã gửi lệnh hủy");
  $("#btnLogs").onclick = () => $("#taskLogs").classList.toggle("hidden");
  $("#tabs").onclick = (e) => { const b = e.target.closest("button[data-tab]"); if (b) setTab(b.dataset.tab); };
  window.addEventListener("hashchange", () => {
    const h = location.hash.slice(1);
    if (h && h !== S.jid) openJob(h);
    else if (!h && S.jid) showNew();
  });
}

async function loadJobs() {
  S.jobs = await api("/api/jobs");
  const stageBadge = { new: "", downloaded: "đã tải", analyzed: "đã phân tích", voiced: "đã lồng tiếng", rendered: "đã xuất" };
  $("#jobList").innerHTML = S.jobs.length ? S.jobs.map((j) => `
    <div class="job-item ${j.id === S.jid ? "active" : ""}" data-id="${esc(j.id)}">
      ${j.thumb ? `<img src="${j.thumb}" loading="lazy">` : `<div class="ph"></div>`}
      <div><div class="t">${esc(j.title || j.id)}</div>
      <span class="badge ${j.stage === "rendered" ? "ok" : ""}">${stageBadge[j.stage] || esc(j.stage || "")}</span>
      ${j.duration ? `<span class="muted mono"> ${fmtDur(j.duration)}</span>` : ""}</div>
    </div>`).join("") : `<div class="muted">Chưa có dự án</div>`;
  $$("#jobList .job-item").forEach((el) => (el.onclick = () => openJob(el.dataset.id)));
}

function showNew() {
  S.jid = null; S.proj = null; location.hash = "";
  $("#viewNew").classList.remove("hidden"); $("#viewJob").classList.add("hidden");
  $("#taskBar").classList.add("hidden"); stopPoll(); loadJobs();
  const hasKey = !!S.settings.llm_api_key;
  $("#inAi").checked = hasKey && S.settings.llm_auto !== false; $("#inAi").disabled = !hasKey;
  $("#inAiHint").textContent = hasKey ? `(${S.settings.llm_model})` : "— cần nhập API key ở ⚙ Cài đặt";
}

async function createJob(e) {
  e.preventDefault();
  const body = { url: $("#inUrl").value.trim(), sub_lang: $("#inLang").value, max_height: +$("#inHeight").value, clean_mode: $("#inClean").value, ai: $("#inAi").checked };
  const r = await act(() => api("/api/jobs", { json: body }));
  if (r) { $("#inUrl").value = ""; await loadJobs(); openJob(r.id); }
}

/* ------------------------------------------------------------ project */
async function openJob(id) {
  S.jid = id; S.edits = {}; location.hash = id;
  { const l = document.getElementById("hvLink"); if (l) l.href = "/hv/?job=" + encodeURIComponent(id); }
  $("#viewNew").classList.add("hidden"); $("#viewJob").classList.remove("hidden");
  $$("#jobList .job-item").forEach((el) => el.classList.toggle("active", el.dataset.id === id));
  await refresh(true);
  startPoll();
}

async function refresh(full = true) {
  if (!S.jid) return;
  const r = await api(`/api/jobs/${S.jid}`);
  S.proj = r.project; S.task = r.task;
  renderTask();
  if (full) { renderHead(); renderTab(); }
}

function startPoll() {
  stopPoll();
  let tick = 0;
  S.poll = setInterval(async () => {
    if (!S.jid) return;
    tick++;
    try {
      const t = await api(`/api/jobs/${S.jid}/task`);
      const was = S.task && S.task.state;
      S.task = t && t.name ? t : null;
      renderTask();
      const running = S.task && S.task.state === "running";
      if (was === "running" && !running) { await refresh(true); loadJobs(); if (S.task.state === "done") toast("Hoàn tất: " + taskLabel(S.task.name)); }
      else if (running && S.task.name === "restyle" && tick % 3 === 0 && S.tab === "graphics") { await refresh(false); renderGrid(); }
      else if (running && S.task.name === "voice" && tick % 3 === 0 && S.tab === "voice") { await refresh(false); updateScriptStatus(); }
    } catch (e) { /* server restarting */ }
  }, 1000);
}
function stopPoll() { if (S.poll) clearInterval(S.poll); S.poll = null; }
const taskLabel = (n) => ({ analyze: "Tải & phân tích", shots: "Dò cảnh", restyle: "Vẽ lại đồ họa", preview: "Đọc thử", voice: "Lồng tiếng", render: "Xuất video", ai: "Phân tích AI" }[n] || n);

function renderTask() {
  const t = S.task, bar = $("#taskBar");
  if (!t || !t.name || !S.jid) { bar.classList.add("hidden"); return; }
  bar.classList.remove("hidden");
  bar.classList.toggle("error", t.state === "error");
  bar.classList.toggle("done", t.state === "done");
  const stateTxt = { running: "", done: " ✓", error: " ✗", cancelled: " (đã hủy)" }[t.state] || "";
  $("#taskName").textContent = taskLabel(t.name) + stateTxt;
  $("#taskMsg").textContent = t.state === "error" ? t.error : `${t.message || ""} · ${fmtDur(t.elapsed)}`;
  $("#taskProg").style.width = (t.progress * 100).toFixed(1) + "%";
  $("#taskPct").textContent = (t.progress * 100).toFixed(0) + "%";
  $("#btnCancel").classList.toggle("hidden", t.state !== "running");
  $("#taskLogs").textContent = (t.logs || []).join("\n");
}
const busy = () => S.task && S.task.state === "running";

function renderHead() {
  const p = S.proj, m = p.meta || {};
  $("#jobHead").innerHTML = `
    <img src="${ws("source/thumb.jpg")}" onerror="this.style.visibility='hidden'">
    <div>
      <h2>${esc(m.title || p.url)}</h2>
      <div class="meta-line">
        <span>${esc(m.channel || "")}</span><span>⏱ ${fmtDur(m.duration)}</span><span>👁 ${num(m.view_count)}</span>
        <span>${m.upload_date ? m.upload_date.replace(/(\d{4})(\d{2})(\d{2})/, "$3/$2/$1") : ""}</span>
        <a href="${esc(p.url)}" target="_blank" rel="noopener">Mở trên YouTube ↗</a>
      </div>
    </div>
    <button class="danger small" id="btnDel">Xóa dự án</button>`;
  $("#btnDel").onclick = async () => {
    if (!confirm("Xóa toàn bộ dữ liệu của dự án này trên máy? Không thể khôi phục.")) return;
    if (await act(() => api(`/api/jobs/${S.jid}`, { method: "DELETE" }), "Đã xóa")) showNew();
  };
}

function setTab(tab) { S.tab = tab; $$("#tabs button").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab)); renderTab(); }
function renderTab() {
  const p = S.proj;
  if (!p.shots || !p.shots.length) {
    $("#tabBody").innerHTML = `<div class="empty">${busy() ? "Đang tải và phân tích video… theo dõi tiến độ ở thanh dưới." : "Chưa có dữ liệu phân tích."}
      ${!busy() ? `<div style="margin-top:12px"><button class="primary" id="btnRetry">Phân tích lại</button></div>` : ""}</div>`;
    const b = $("#btnRetry"); if (b) b.onclick = () => act(() => api(`/api/jobs/${S.jid}/analyze`, { json: { redownload: true } })).then(() => refresh());
    return;
  }
  ({ data: tabData, graphics: tabGraphics, voice: tabVoice, export: tabExport })[S.tab]();
}

/* ------------------------------------------------------------ tab: data */
function tabData() {
  const p = S.proj, m = p.meta || {}, a = p.analysis || {}, st = a.stats || {};
  const words = p.segments.reduce((n, s) => n + s.orig_text.split(/\s+/).length, 0);
  const wpm = m.duration ? Math.round(words / (m.duration / 60)) : 0;
  const colors = ["#f0a63a", "#e0563b", "#3fb97a", "#4f8cff", "#b46cf0", "#e8d44d"];
  const D = m.duration || st.duration || 1;
  $("#tabBody").innerHTML = `
    ${aiCard()}
    <div class="stats">
      <div class="stat"><div class="v">${fmtDur(D)}</div><div class="k">Thời lượng</div></div>
      <div class="stat"><div class="v">${p.segments.length}</div><div class="k">Câu (${esc(p.transcript_source || "")})</div></div>
      <div class="stat"><div class="v">${num(words)}</div><div class="k">Từ · ${wpm} từ/phút</div></div>
      <div class="stat"><div class="v">${st.count || p.shots.length}</div><div class="k">Cảnh</div></div>
      <div class="stat"><div class="v">${st.avg ?? "–"}s</div><div class="k">Cảnh TB · trung vị ${st.median ?? "–"}s</div></div>
      <div class="stat"><div class="v">${a.groups ?? "–"}</div><div class="k">Nhóm bối cảnh giống nhau</div></div>
      <div class="stat"><div class="v">${(m.chapters || []).length}</div><div class="k">Chương</div></div>
    </div>
    <div class="card" style="margin-top:14px">
      <h3>Dòng thời gian cảnh <span class="muted">(${p.shots.length} cảnh · màu = nhóm bối cảnh)</span></h3>
      <div class="filmstrip">${p.shots.map((s) => `<div title="#${s.id} ${fmtT(s.start)}–${fmtT(s.end)}" style="width:${((s.end - s.start) / D) * 100}%;background:${colors[s.group % colors.length]}"></div>`).join("")}</div>
      <div class="toolbar" style="margin-top:12px">
        <label>Độ nhạy dò cảnh (${a.threshold ?? 12})<input type="range" id="thr" min="4" max="30" step="1" value="${a.threshold ?? 12}"></label>
        <label>Cảnh ngắn nhất (giây)<input type="number" id="minShot" min="0.5" max="10" step="0.5" value="${a.min_shot ?? 2}"></label>
        <label>Xóa chữ cứng<select id="cleanMode">
          ${["inpaint", "crop", "none"].map((v) => `<option value="${v}" ${a.clean_mode === v ? "selected" : ""}>${{ inpaint: "Xóa phụ đề + watermark", crop: "Cắt dải phụ đề", none: "Giữ nguyên" }[v]}</option>`).join("")}</select></label>
        <button id="btnReshot" ${busy() ? "disabled" : ""}>Dò lại cảnh</button>
      </div>
      <p class="hint">Độ nhạy thấp → nhiều cảnh hơn. Dò lại sẽ xóa ảnh đã vẽ lại.</p>
    </div>
    <div class="cols" style="margin-top:14px">
      <div class="card"><h3>Transcript</h3>
        <div class="list">${p.segments.map((s) => `<div class="li"><span class="mono">${fmtT(s.start)}</span><span>${esc(s.orig_text)}</span></div>`).join("")}</div>
      </div>
      <div>
        <div class="card"><h3>Chương</h3>
          ${(m.chapters || []).length ? `<div class="list">${m.chapters.map((c) => `<div class="li"><span class="mono">${fmtT(c.start)}</span><span>${esc(c.title)}</span></div>`).join("")}</div>` : `<p class="muted">Video không có chương.</p>`}
        </div>
        <div class="card"><h3>Tải dữ liệu đã tách</h3>
          <div class="links">
            <a href="${ws("source/transcript.txt")}" download>transcript.txt</a>
            <a href="${ws("source/transcript.srt")}" download>transcript.srt</a>
            <a href="${ws("source/meta.json")}" download>meta.json</a>
            <a href="${ws("source/audio.wav")}" download>audio.wav</a>
            <a href="/api/jobs/${S.jid}/frames.zip?kind=frames">Khung gốc .zip</a>
            <a href="/api/jobs/${S.jid}/frames.zip?kind=clean">Khung đã xóa chữ .zip</a>
          </div>
        </div>
        <div class="card"><details><summary>Mô tả video gốc</summary><div class="desc">${esc(m.description || "")}</div></details>
          ${(m.tags || []).length ? `<p class="hint">Tags: ${esc(m.tags.join(", "))}</p>` : ""}</div>
      </div>
    </div>`;
  bindAiCard();
  $("#thr").oninput = (e) => (e.target.parentElement.firstChild.textContent = `Độ nhạy dò cảnh (${e.target.value})`);
  $("#btnReshot").onclick = () => {
    if (!confirm("Dò lại cảnh sẽ tạo lại khung hình và xóa ảnh đã vẽ lại. Tiếp tục?")) return;
    act(() => api(`/api/jobs/${S.jid}/analyze`, { json: { threshold: +$("#thr").value, min_shot: +$("#minShot").value, clean_mode: $("#cleanMode").value } })).then(() => refresh(false));
  };
}

/* ------------------------------------------------------------ AI analysis card */
const BEAT_VI = { hook: "Mồi câu", inciting: "Biến cố", escalation: "Leo thang", reveal: "Hé lộ", mentor: "Người giúp", evidence: "Bằng chứng", journey: "Hành trình", climax: "Cao trào", resolution: "Kết", other: "Khác" };
const AI_STEP_VI = { story: "Truyện & nhân vật", script: "Sửa kịch bản", prompts: "Prompt từng cảnh", voice: "Gợi ý giọng" };
function aiCard() {
  const a = S.proj.ai || {}, st = a.story, u = a.usage || {};
  const hasKey = !!S.settings.llm_api_key;
  const steps = Object.entries(AI_STEP_VI).map(([k, v]) => `<label class="check"><input type="checkbox" data-step="${k}" checked> ${v}</label>`).join("");
  const controls = `<div class="toolbar" style="margin-top:10px">${steps}
      <button class="primary" id="btnAi" ${busy() || !hasKey ? "disabled" : ""}>${st ? "Chạy lại AI" : "✨ Phân tích bằng AI"}</button></div>
    ${hasKey ? "" : `<p class="hint">Nhập OpenCode Go API key ở ⚙ Cài đặt → AI phân tích để bật.</p>`}`;
  if (!st) return `<div class="card ai-card"><h3>Phân tích AI <span class="muted">· ${esc(S.settings.llm_model || "")}</span></h3>
    <p class="muted">AI đọc toàn bộ transcript (và vài khung hình) để: tóm tắt truyện, lập danh sách nhân vật/bối cảnh có ngoại hình cố định, chia nhịp truyện + tên chương mới,
    sửa lỗi nhận dạng giọng nói trong kịch bản, đánh dấu lời thoại, viết mô tả tiếng Anh cho từng cảnh để AI vẽ lại nhất quán, và gợi ý giọng OmniVoice.</p>${controls}</div>`;
  const D = S.proj.meta?.duration || 1;
  const usage = u.calls ? `${u.calls} lượt · ${num(u.prompt_tokens)} → ${num(u.completion_tokens)} token${u.allowance ? ` · hạn mức Go $${(+u.allowance).toFixed(3)}` : u.cost ? ` · $${(+u.cost).toFixed(4)}` : ""}` : "";
  const prompts = S.proj.shots.filter((s) => s.ai_prompt).length;
  return `<div class="card ai-card">
    <h3>Phân tích AI <span class="muted">· ${esc(a.model || "")} · ${usage}</span></h3>
    <p class="logline">${esc(st.logline || "")}</p>
    <div class="chips"><span class="badge">${esc(st.genre || "")}</span><span class="badge">${esc(st.tone || "")}</span>${(st.themes || []).map((t) => `<span class="badge">${esc(t)}</span>`).join("")}
      <span class="badge ok">kịch bản: sửa ${a.script_changed ?? 0} câu</span><span class="badge ${prompts ? "ok" : ""}">prompt cảnh: ${prompts}/${S.proj.shots.length}</span></div>
    <div class="beats">${(st.beats || []).map((b, i, arr) => { const end = arr[i + 1]?.start ?? D; return `<div class="beat" style="flex:${Math.max(end - b.start, 1)}" title="${esc(b.summary || "")}">
      <div class="bt">${fmtT(b.start)} · ${esc(BEAT_VI[b.function] || b.function || "")}</div><div class="bn">${esc(b.title)}</div></div>`; }).join("")}</div>
    <div class="cols" style="margin-top:12px">
      <div>
        <h4>Tóm tắt</h4><p>${esc(st.summary || "")}</p>
        <h4>Vì sao mở đầu giữ chân người xem</h4><p>${esc(st.hook || "")}</p>
        <h4>Gợi ý để bản làm lại mượt hơn</h4><ul>${(st.suggestions || []).map((x) => `<li>${esc(x)}</li>`).join("")}</ul>
      </div>
      <div>
        <h4>Nhân vật (${(st.characters || []).length})</h4>
        <div class="list">${(st.characters || []).map((c) => `<div class="li col"><b>${esc(c.name)}</b> <span class="muted">${esc(c.role || "")}${c.personality ? " · " + esc(c.personality) : ""}</span><span class="mono small">${esc(c.look_en || "")}</span></div>`).join("")}</div>
        <h4>Bối cảnh (${(st.locations || []).length})</h4>
        <div class="list">${(st.locations || []).map((l) => `<div class="li col"><b>${esc(l.name)}</b><span class="mono small">${esc(l.look_en || "")}</span></div>`).join("")}</div>
        <h4>Phong cách</h4><p class="muted">Gốc: ${esc(st.original_style || "")}</p><p class="mono small">Đề xuất: ${esc(st.visual_style_en || "")}</p>
      </div>
    </div>
    <details><summary>Chạy lại một phần</summary>${controls}</details>
  </div>`;
}
function bindAiCard() {
  const b = $("#btnAi"); if (!b) return;
  b.onclick = () => {
    const steps = $$("input[data-step]", b.closest(".card")).filter((x) => x.checked).map((x) => x.dataset.step);
    if (!steps.length) return toast("Chọn ít nhất một bước", true);
    if (steps.includes("script") && Object.keys(S.edits).length) return toast("Hãy lưu các câu đang sửa ở tab Giọng đọc trước", true);
    act(() => api(`/api/jobs/${S.jid}/ai`, { json: { steps } })).then(() => refresh(false));
  };
}

/* ------------------------------------------------------------ tab: graphics */
function tabGraphics() {
  const g = S.proj.graphics || {};
  const provider = g.provider || "local";
  $("#tabBody").innerHTML = `
    <div class="card">
      <div class="toolbar">
        <label>Công cụ vẽ<select id="gProv">
          <option value="local">Bộ lọc trên máy (miễn phí)</option>
          <option value="gemini">Gemini (AI vẽ lại)</option>
          <option value="openai">OpenAI-compatible (AI vẽ lại)</option></select></label>
        <label>Phong cách<select id="gStyle"></select></label>
        <label class="grow ai-only">Phong cách tự viết (tiếng Anh, tùy chọn)<input id="gCustom" value="${esc(g.custom_style || "")}" placeholder="vd: watercolor folk tale, soft pastel"></label>
      </div>
      <div class="toolbar" style="margin-top:10px">
        <label class="grow ai-only">Thêm yêu cầu cho prompt<input id="gExtra" value="${esc(g.extra_prompt || "")}" placeholder="vd: characters wear áo bà ba, night scenes lit by oil lamps"></label>
        <label class="check ai-only"><input type="checkbox" id="gRef" ${g.use_ref !== false ? "checked" : ""}> Giữ bố cục khung gốc</label>
        <label class="check ai-only" title="Mô tả cảnh tiếng Anh do AI phân tích viết, giữ ngoại hình nhân vật nhất quán"><input type="checkbox" id="gAiPrompt" ${g.use_ai_prompt !== false ? "checked" : ""}> Dùng mô tả cảnh của AI (${S.proj.shots.filter((s) => s.ai_prompt).length} cảnh)</label>
        <label class="check"><input type="checkbox" id="gMirror" ${g.mirror ? "checked" : ""}> Lật gương</label>
        <label class="check"><input type="checkbox" id="gDedupe" ${g.dedupe !== false ? "checked" : ""}> Gộp cảnh giống nhau</label>
        <label class="check"><input type="checkbox" id="gMissing"> Chỉ cảnh chưa làm</label>
      </div>
      <div class="row" style="margin-top:12px; justify-content:space-between">
        <div class="row">
          <button class="primary" id="gAll" ${busy() ? "disabled" : ""}>Làm lại tất cả cảnh</button>
          <button id="gTest" ${busy() ? "disabled" : ""}>Thử 6 cảnh đầu</button>
        </div>
        <div class="seg" id="gView">
          <button data-v="both">Gốc | Mới</button><button data-v="new">Chỉ mới</button><button data-v="orig">Chỉ gốc</button>
        </div>
      </div>
      <p class="hint" id="gHint"></p>
    </div>
    <div id="grid" class="grid"></div>`;
  $("#gProv").value = provider;
  const fillStyles = () => {
    const prov = $("#gProv").value, styles = prov === "local" ? S.settings.local_styles : S.settings.ai_styles;
    $("#gStyle").innerHTML = Object.entries(styles).map(([k, v]) => `<option value="${k}" title="${esc(v)}">${esc(prov === "local" ? v : k + " — " + v.slice(0, 48) + "…")}</option>`).join("");
    if (g.style && styles[g.style]) $("#gStyle").value = g.style;
    const vs = S.proj.ai?.story?.visual_style_en;
    if (prov !== "local" && vs && !$("#gCustom").value) $("#gCustom").placeholder = "AI đề xuất: " + vs;
    $$(".ai-only").forEach((el) => el.classList.toggle("hidden", prov === "local"));
    const groups = S.proj.analysis?.groups;
    $("#gHint").textContent = prov === "local"
      ? "Bộ lọc OpenCV chạy ngay trên máy: đổi chất liệu hình, giữ nguyên bố cục."
      : `AI vẽ lại từng ảnh, tốn phí API theo số ảnh. Bật "Gộp cảnh giống nhau" → khoảng ${groups ?? "?"} ảnh thay vì ${S.proj.shots.length}.`;
  };
  $("#gProv").onchange = fillStyles; fillStyles();
  $("#gCustom").ondblclick = (e) => { if (!e.target.value && e.target.placeholder.startsWith("AI đề xuất: ")) e.target.value = e.target.placeholder.slice(12); };
  const opts = (ids) => ({ provider: $("#gProv").value, style: $("#gStyle").value, custom_style: $("#gCustom").value.trim(), extra_prompt: $("#gExtra").value.trim(),
    use_ref: $("#gRef").checked, use_ai_prompt: $("#gAiPrompt").checked, mirror: $("#gMirror").checked, dedupe: $("#gDedupe").checked, only_missing: $("#gMissing").checked, shot_ids: ids || null });
  S.restyleOpts = opts;
  $("#gAll").onclick = () => act(() => api(`/api/jobs/${S.jid}/restyle`, { json: opts() })).then(() => refresh(false));
  $("#gTest").onclick = () => act(() => api(`/api/jobs/${S.jid}/restyle`, { json: { ...opts(S.proj.shots.slice(0, 6).map((s) => s.id)), dedupe: false } })).then(() => refresh(false));
  $("#gView").onclick = (e) => { const b = e.target.closest("button"); if (b) { S.gview = b.dataset.v; renderGrid(); } };
  renderGrid();
}

function renderGrid() {
  const grid = $("#grid"); if (!grid) return;
  $$("#gView button").forEach((b) => b.classList.toggle("on", b.dataset.v === S.gview));
  grid.innerHTML = S.proj.shots.map((s) => {
    const orig = `<img src="${ws(s.thumb)}" loading="lazy">`;
    const neu = s.styled_thumb ? `<img src="${ws(s.styled_thumb, s.v)}" loading="lazy">` : `<div class="ph">chưa làm</div>`;
    const imgs = S.gview === "both" ? orig + neu : S.gview === "new" ? neu : orig;
    return `<div class="shot" data-id="${s.id}">
      <div class="imgs ${S.gview === "both" ? "" : "single"}" data-zoom="${s.id}">${imgs}</div>
      <div class="body">
        <div class="top"><span class="mono">#${s.id} · ${fmtT(s.start)}–${fmtT(s.end)}</span>
          <span class="acts">
            <span class="badge" title="Nhóm bối cảnh">G${s.group}</span>${s.ai_prompt ? `<span class="badge ok" title="${esc(s.ai_prompt)}">AI</span>` : ""}${s.custom ? `<span class="badge warn">ảnh riêng</span>` : ""}
            <button class="icon" data-act="redo" title="Vẽ lại cảnh này">↻</button>
            <button class="icon" data-act="up" title="Tải ảnh của bạn">⬆</button>
            <button class="icon" data-act="reset" title="Bỏ ảnh mới">✕</button>
          </span></div>
        <div class="txt">${esc(s.text || "— không lời —")}</div>
      </div></div>`;
  }).join("");
  grid.onclick = async (e) => {
    const card = e.target.closest(".shot"); if (!card) return;
    const id = +card.dataset.id, s = S.proj.shots.find((x) => x.id === id);
    const b = e.target.closest("button[data-act]");
    if (!b) { if (e.target.closest("[data-zoom]")) zoomShot(s); return; }
    if (b.dataset.act === "redo") { await act(() => api(`/api/jobs/${S.jid}/restyle`, { json: { ...S.restyleOpts([id]), dedupe: false, only_missing: false } })); refresh(false); }
    if (b.dataset.act === "reset") { await act(() => api(`/api/jobs/${S.jid}/shots/${id}/reset`, { method: "POST" })); await refresh(false); renderGrid(); }
    if (b.dataset.act === "up") {
      const inp = document.createElement("input"); inp.type = "file"; inp.accept = "image/*";
      inp.onchange = async () => { const fd = new FormData(); fd.append("file", inp.files[0]);
        await act(() => api(`/api/jobs/${S.jid}/shots/${id}/image`, { method: "POST", body: fd }), "Đã thay ảnh"); await refresh(false); renderGrid(); };
      inp.click();
    }
  };
}

function zoomShot(s) {
  $("#imgCompare").innerHTML = `<div class="cmp">
    <div><div class="cap">Gốc (đã xóa chữ)</div><img src="${ws(s.clean)}"></div>
    <div><div class="cap">Mới</div>${s.styled ? `<img src="${ws(s.styled, s.v)}">` : `<div class="empty">Chưa có</div>`}</div></div>
    <p class="cap">#${s.id} · ${fmtT(s.start)}–${fmtT(s.end)} · ${esc(s.text || "")}</p>
    ${s.ai_prompt ? `<details open><summary>Mô tả cảnh (AI)</summary><p class="mono">${esc(s.ai_prompt)}</p>${s.ai_meta ? `<p class="hint">${esc(Object.entries(s.ai_meta).map(([k, v]) => k + ": " + (Array.isArray(v) ? v.join(", ") : v)).join(" · "))}</p>` : ""}</details>` : ""}
    ${s.prompt ? `<details><summary>Prompt đã gửi</summary><p class="mono">${esc(s.prompt)}</p></details>` : ""}`;
  $("#dlgImage").showModal();
}

/* ------------------------------------------------------------ tab: voice */
function tabVoice() {
  const v = S.proj.voice || {}, items = S.settings.instruct_items;
  const ins = (v.instruct || "").split(",").map((x) => x.trim());
  const sel = (cat) => `<select data-cat="${cat}"><option value="">—</option>${items[cat].map((o) => `<option ${ins.includes(o) ? "selected" : ""}>${o}</option>`).join("")}</select>`;
  const lp = v.last_preview;
  const engine = S.settings.omnivoice_url ? `server từ xa ${esc(S.settings.omnivoice_url)}` : `máy này (${esc(S.settings.omnivoice_device)})`;
  const firstText = (S.proj.segments.find((s) => s.text) || {}).text || "";
  $("#tabBody").innerHTML = `
    <div class="voice-grid">
      <div class="card">
        <h3>Giọng đọc OmniVoice <span class="muted">· chạy trên ${engine} · model ${esc(S.settings.omnivoice_model)}</span></h3>
        ${v.locked ? `<div class="locked">🔒 <b>Đã chốt giọng</b> <span class="muted">(${esc(v.ref_origin || "")} · ${v.ref_dur || "?"}s)</span>
            <audio controls src="${ws(v.ref_audio, v.v)}"></audio><button class="small" id="vUnlock">Bỏ chốt</button></div>
            <p class="hint">Mọi câu sẽ được đọc bằng giọng này (clone từ mẫu đã chốt) để giữ giọng thống nhất.</p>` : ""}
        ${v.suggested && !v.locked ? `<div class="suggest">✨ AI gợi ý giọng kể: <b>${esc(v.suggested.instruct)}</b> · tốc độ ${v.suggested.speed}×
            ${v.suggested.notes ? `<span class="muted">— ${esc(v.suggested.notes)}</span>` : ""}</div>` : ""}
        <div class="seg" id="vMode" style="margin:10px 0">
          <button data-m="design">Thiết kế giọng</button><button data-m="clone">Giọng mẫu của bạn</button><button data-m="auto">Ngẫu nhiên</button>
        </div>
        <div id="vDesign" class="row">
          <label>Giới tính${sel("gender")}</label><label>Tuổi${sel("age")}</label><label>Cao độ${sel("pitch")}</label>
          <label class="check" style="flex:0 0 auto"><input type="checkbox" data-cat="style" ${ins.includes("whisper") ? "checked" : ""}> Thì thầm</label>
        </div>
        <div id="vClone" class="hidden">
          <div class="row">
            <label>File giọng mẫu (3–10 giây, cùng ngôn ngữ)<input type="file" id="vFile" accept="audio/*"></label>
            <label>Lời trong file mẫu (khuyên nhập)<input id="vRefText" value="${esc(v.ref_origin === "upload" ? v.ref_text || "" : "")}"></label>
            <button id="vUpload">Tải lên &amp; chốt</button>
          </div>
          <p class="hint">Chỉ dùng giọng của chính bạn hoặc người đã đồng ý. Điều khoản OmniVoice cấm clone giọng trái phép.</p>
        </div>
        <label style="margin-top:12px">Câu đọc thử<textarea id="vText" rows="2">${esc(lp?.text || firstText)}</textarea></label>
        <div class="row" style="margin-top:10px">
          <button class="primary" id="vPreview" ${busy() ? "disabled" : ""}>▶ Nghe thử</button>
          <button id="vLock" ${lp ? "" : "disabled"}>🔒 Chốt giọng này</button>
          ${lp ? `<audio controls src="${ws(lp.file)}"></audio><span class="muted mono">${lp.dur}s ${esc(lp.instruct || lp.mode)}</span>` : ""}
        </div>
        <p class="hint">Thiết kế giọng của OmniVoice được huấn luyện chủ yếu cho tiếng Trung/Anh → với tiếng Việt hãy nghe thử vài lần, chọn bản ưng nhất rồi <b>Chốt</b>.</p>
      </div>
      <div class="card">
        <h3>Thông số đọc</h3>
        <div class="row">
          <label>Chất lượng<select id="pStep"><option value="16">Nhanh (16 bước)</option><option value="32">Đẹp (32 bước)</option></select></label>
          <label><span>Tốc độ (<span id="pSpeedV">${v.speed ?? 1}</span>×)</span><input type="range" id="pSpeed" min="0.75" max="1.25" step="0.05" value="${v.speed ?? 1}"></label>
        </div>
        <div class="row" style="margin-top:10px">
          <label>Nhịp<select id="pTiming"><option value="natural">Tự nhiên (hình co giãn theo lời)</option><option value="match">Khớp thời lượng câu gốc</option></select></label>
          <label><span>Khoảng nghỉ giữa câu (<span id="pPauseV">${v.pause_scale ?? 1}</span>×)</span><input type="range" id="pPause" min="0.3" max="2" step="0.1" value="${v.pause_scale ?? 1}"></label>
        </div>
        <div id="voiceSummary" style="margin-top:14px"></div>
      </div>
    </div>
    <div class="card script">
      <div class="row" style="justify-content:space-between">
        <h3 style="margin:0">Kịch bản (${S.proj.segments.length} câu) <span class="muted">· sửa trực tiếp, để trống = bỏ câu</span></h3>
        <div class="row">
          <input id="sFilter" placeholder="Tìm trong kịch bản…" style="width:220px" value="${esc(S.filter)}">
          <button id="sSave">Lưu thay đổi</button>
          <button id="sReset" class="ghost">Khôi phục gốc</button>
          <button class="primary" id="sGen" ${busy() ? "disabled" : ""}>🎙 Lồng tiếng các câu</button>
        </div>
      </div>
      <div class="scroll" style="margin-top:10px"><table><thead><tr><th style="width:44px">#</th><th style="width:70px">Gốc</th><th style="width:90px">Ai nói</th><th>Lời đọc</th><th style="width:150px">Âm thanh</th></tr></thead>
      <tbody id="sBody"></tbody></table></div>
    </div>`;

  const mode = v.locked ? "clone" : v.mode || "design";
  const setMode = (m) => { $$("#vMode button").forEach((b) => b.classList.toggle("on", b.dataset.m === m)); $("#vDesign").classList.toggle("hidden", m !== "design"); $("#vClone").classList.toggle("hidden", m !== "clone"); S.vmode = m; };
  setMode(mode);
  if (v.locked) ["#vMode", "#vDesign", "#vClone"].forEach((q) => $(q).classList.add("hidden"));
  $("#vMode").onclick = (e) => { const b = e.target.closest("button"); if (b) setMode(b.dataset.m); };
  $("#pStep").value = String(v.num_step || 32); $("#pTiming").value = v.timing || "natural";
  const instruct = () => [...$$("#vDesign select").map((s) => s.value), $('#vDesign input[data-cat="style"]').checked ? "whisper" : ""].filter(Boolean).join(", ");
  const params = () => ({ num_step: +$("#pStep").value, speed: +$("#pSpeed").value, timing: $("#pTiming").value, pause_scale: +$("#pPause").value });
  const saveCfg = (extra = {}) => api(`/api/jobs/${S.jid}/voice/config`, { json: { ...params(), mode: S.vmode, instruct: instruct(), ...extra } });
  $("#pSpeed").oninput = (e) => ($("#pSpeedV").textContent = e.target.value);
  $("#pPause").oninput = (e) => ($("#pPauseV").textContent = e.target.value);
  ["pStep", "pSpeed", "pTiming", "pPause"].forEach((id) => ($("#" + id).onchange = () => act(saveCfg).then(() => refresh(false)).then(renderVoiceSummary)));

  $("#vPreview").onclick = async () => {
    if (S.vmode === "clone" && !v.ref_audio) return toast("Hãy tải lên giọng mẫu trước", true);
    await act(() => saveCfg());
    const body = { text: $("#vText").value, mode: S.vmode, instruct: S.vmode === "design" ? instruct() : "", ...params() };
    if (v.locked) { body.mode = "clone"; }
    await act(() => api(`/api/jobs/${S.jid}/voice/preview`, { json: body }));
    refresh(false);
  };
  $("#vLock").onclick = () => act(() => api(`/api/jobs/${S.jid}/voice/lock`, { method: "POST" }), "Đã chốt giọng").then(() => refresh(true));
  const ul = $("#vUnlock"); if (ul) ul.onclick = () => act(() => api(`/api/jobs/${S.jid}/voice/unlock`, { method: "POST" })).then(() => refresh(true));
  $("#vUpload").onclick = async () => {
    const f = $("#vFile").files[0]; if (!f) return toast("Chọn file âm thanh", true);
    const fd = new FormData(); fd.append("file", f); fd.append("ref_text", $("#vRefText").value);
    const r = await act(() => api(`/api/jobs/${S.jid}/voice/ref`, { method: "POST", body: fd }), "Đã tải giọng mẫu và chốt");
    if (r && r.warning) toast(r.warning, true);
    refresh(true);
  };

  renderScript();
  $("#sFilter").oninput = (e) => { S.filter = e.target.value; renderScript(); };
  $("#sSave").onclick = saveEdits;
  $("#sReset").onclick = async () => { if (!confirm("Khôi phục toàn bộ kịch bản về lời gốc?")) return; S.edits = {}; await act(() => api(`/api/jobs/${S.jid}/segments`, { json: { reset: true } }), "Đã khôi phục"); refresh(true); };
  $("#sGen").onclick = async () => { await saveEdits(); await act(() => saveCfg()); await act(() => api(`/api/jobs/${S.jid}/voice/generate`, { json: params() })); refresh(false); };
  renderVoiceSummary();
}

async function saveEdits() {
  if (!Object.keys(S.edits).length) return;
  await act(() => api(`/api/jobs/${S.jid}/segments`, { json: { edits: S.edits } }), `Đã lưu ${Object.keys(S.edits).length} câu`);
  S.edits = {}; await refresh(false); renderScript();
}

function renderScript() {
  const body = $("#sBody"); if (!body) return;
  const f = S.filter.toLowerCase();
  const rows = S.proj.segments.filter((s) => !f || (S.edits[s.id] ?? s.text).toLowerCase().includes(f) || s.orig_text.toLowerCase().includes(f));
  body.innerHTML = rows.map((s) => {
    const text = S.edits[s.id] ?? s.text;
    return `<tr data-id="${s.id}" class="${text.trim() ? "" : "off"}">
      <td class="mono muted">${s.id}</td><td class="mono">${fmtT(s.start)}</td>
      <td>${s.speaker && s.speaker !== "narrator" ? `<span class="badge ${s.speaker === "mixed" ? "" : "warn"}">${esc(s.speaker === "mixed" ? "kể + thoại" : s.speaker)}</span>` : `<span class="muted small">kể</span>`}</td>
      <td><textarea rows="1" class="${text !== s.orig_text ? "edited" : ""}" title="Gốc: ${esc(s.orig_text)}${s.ai_text && s.ai_text !== s.orig_text ? "\nAI sửa: " + esc(s.ai_text) : ""}">${esc(text)}</textarea></td>
      <td class="st">${segStatus(s)}</td></tr>`;
  }).join("");
  body.oninput = (e) => {
    const ta = e.target.closest("textarea"); if (!ta) return;
    const id = +ta.closest("tr").dataset.id, s = S.proj.segments.find((x) => x.id === id);
    S.edits[id] = ta.value; ta.classList.toggle("edited", ta.value !== s.orig_text);
    ta.closest("tr").classList.toggle("off", !ta.value.trim());
  };
  body.onclick = async (e) => {
    const b = e.target.closest("button[data-act]"); if (!b) return;
    const id = +b.closest("tr").dataset.id, s = S.proj.segments.find((x) => x.id === id);
    if (b.dataset.act === "play") { const a = new Audio(ws(s.tts.file, s.tts.v)); a.play(); }
    if (b.dataset.act === "regen") { await saveEdits(); await act(() => api(`/api/jobs/${S.jid}/voice/generate`, { json: { segment_ids: [id], force: true } })); refresh(false); }
  };
}
const segStatus = (s) => s.tts ? `<span class="ok mono">✓ ${s.tts.dur.toFixed(1)}s</span> <button class="icon" data-act="play" title="Nghe">▶</button> <button class="icon" data-act="regen" title="Đọc lại">↻</button>`
  : `<span class="muted">–</span> <button class="icon" data-act="regen" title="Đọc câu này">🎙</button>`;
function updateScriptStatus() {
  $$("#sBody tr").forEach((tr) => { const s = S.proj.segments.find((x) => x.id === +tr.dataset.id); if (s) tr.querySelector(".st").innerHTML = segStatus(s); });
  renderVoiceSummary();
}
function renderVoiceSummary() {
  const el = $("#voiceSummary"); if (!el) return;
  const segs = S.proj.segments.filter((s) => (s.text || "").trim());
  const done = segs.filter((s) => s.tts).length, tl = S.proj.timeline, D = S.proj.meta.duration;
  el.innerHTML = `<div class="stats">
      <div class="stat"><div class="v">${done}/${segs.length}</div><div class="k">Câu đã đọc</div></div>
      <div class="stat"><div class="v">${tl ? fmtDur(tl.total) : "–"}</div><div class="k">Thời lượng mới (gốc ${fmtDur(D)})</div></div></div>
    ${tl ? `<p style="margin:10px 0 4px" class="muted">Lời đọc đã ghép:</p><audio controls style="width:100%" src="${ws("voice/narration.wav", Math.round(S.proj.updated || 0))}"></audio>` : `<p class="hint">Bấm "Lồng tiếng các câu" để đọc toàn bộ. Câu đã đọc sẽ không đọc lại trừ khi bạn sửa lời hoặc đổi giọng.</p>`}`;
}

/* ------------------------------------------------------------ tab: export */
function tabExport() {
  const r = S.proj.render || {}, tl = S.proj.timeline;
  const out = r.output, pv = r.preview;
  $("#tabBody").innerHTML = `
    <div class="cols">
      <div class="card">
        <h3>Thiết lập xuất</h3>
        ${tl ? "" : `<div class="warnbox">Chưa lồng tiếng: video sẽ dựng theo nhịp gốc và không có lời đọc.</div>`}
        <div class="row" style="margin-top:10px">
          <label>Độ phân giải<select id="rRes"><option value="1080">1920×1080</option><option value="720">1280×720</option></select></label>
          <label>FPS<select id="rFps"><option>24</option><option>25</option><option>30</option></select></label>
          <label>Bộ mã hóa<select id="rEnc"><option value="libx264">x264 (CPU)</option><option value="h264_nvenc">NVENC (GPU NVIDIA)</option></select></label>
        </div>
        <div class="row" style="margin-top:10px">
          <label><span>Ken Burns (<span id="rKbV">${r.kenburns ?? 0.08}</span>)</span><input type="range" id="rKb" min="0" max="0.2" step="0.01" value="${r.kenburns ?? 0.08}"></label>
          <label><span>Chuyển cảnh mờ (<span id="rXfV">${r.xfade ?? 0.4}</span>s)</span><input type="range" id="rXf" min="0" max="1.2" step="0.1" value="${r.xfade ?? 0.4}"></label>
        </div>
        <div class="row" style="margin-top:10px">
          <label class="check"><input type="checkbox" id="rSubs" ${r.subtitles !== false ? "checked" : ""}> Phụ đề cứng</label>
          <label class="check" title="Câu AI đánh dấu là lời thoại nhân vật sẽ hiện chữ vàng"><input type="checkbox" id="rDialog" ${r.dialog_color !== false ? "checked" : ""}> Lời thoại chữ vàng</label>
          <label>Cỡ chữ phụ đề<select id="rSubSize"><option value="0.04">Nhỏ</option><option value="0.048">Vừa</option><option value="0.058">Lớn</option></select></label>
          <label>Watermark kênh của bạn<input id="rWm" value="${esc(r.watermark || "")}" placeholder="vd: TÊN KÊNH CỦA BẠN"></label>
        </div>
        <fieldset style="margin-top:12px"><legend>Nhạc nền của bạn</legend>
          <div class="row">
            ${r.bgm ? `<span>🎵 ${esc(r.bgm_name || r.bgm)}</span><button class="small danger" id="rBgmDel">Bỏ</button>` : `<label>File nhạc (mp3/wav/m4a)<input type="file" id="rBgm" accept="audio/*"></label>`}
          </div>
          <div class="row">
            <label><span>Âm lượng nhạc (<span id="rBgvV">${r.bgm_volume ?? 0.18}</span>)</span><input type="range" id="rBgv" min="0" max="0.6" step="0.02" value="${r.bgm_volume ?? 0.18}"></label>
            <label class="check"><input type="checkbox" id="rDuck" ${r.ducking !== false ? "checked" : ""}> Tự hạ nhạc khi có lời</label>
          </div>
        </fieldset>
        <div class="row" style="margin-top:14px">
          <button id="rPrev" ${busy() ? "disabled" : ""}>Xem trước 45 giây (720p)</button>
          <button class="primary" id="rGo" ${busy() ? "disabled" : ""}>Xuất video đầy đủ</button>
        </div>
      </div>
      <div>
        <div class="card result">
          <h3>Kết quả</h3>
          ${out ? `<video controls src="${ws(out.file, out.v)}"></video>
            <div class="links" style="margin-top:10px"><a href="${ws(out.file, out.v)}" download>⬇ final.mp4 (${fmtDur(out.duration)})</a>
            <a href="${ws("output/subtitles.srt", out.v)}" download>subtitles.srt</a><a href="${ws("output/script.txt", out.v)}" download>script.txt</a><a href="${ws("output/youtube.txt", out.v)}" download>youtube.txt</a></div>`
            : pv ? `<p class="muted">Bản xem trước:</p><video controls src="${ws(pv.file, pv.v)}"></video>` : `<p class="muted">Chưa xuất video.</p>`}
          ${out && pv ? `<details style="margin-top:10px"><summary>Bản xem trước</summary><video controls src="${ws(pv.file, pv.v)}"></video></details>` : ""}
        </div>
        ${ytKit()}
        <div class="card">
          <h3>Kiểm tra trước khi đăng</h3>
          <ul class="checklist">
            <li>Kịch bản đã viết lại đủ khác (tên, địa danh, chi tiết) — tool chỉ xử lý kỹ thuật.</li>
            <li>Hình mới không còn phụ đề/watermark của kênh gốc.</li>
            <li>Giọng đọc là giọng thiết kế hoặc giọng bạn có quyền dùng.</li>
            <li>Nhạc nền có giấy phép.</li>
            <li>Tiêu đề, mô tả, chương viết mới.</li>
          </ul>
          <div class="warnbox">Đăng lại truyện/hình/âm thanh của kênh khác (kể cả đã đổi hình, đổi giọng) vẫn có thể bị YouTube xử lý vì "nội dung dùng lại" hoặc khiếu nại bản quyền. Hãy dùng cho nội dung của bạn hoặc đã được phép.</div>
        </div>
      </div>
    </div>`;
  $("#rRes").value = String(r.resolution || "1080"); $("#rFps").value = String(r.fps || 25); $("#rEnc").value = r.encoder || "libx264";
  $("#rSubSize").value = String(r.sub_size || 0.048);
  [["rKb", "rKbV"], ["rXf", "rXfV"], ["rBgv", "rBgvV"]].forEach(([a, b]) => ($("#" + a).oninput = (e) => ($("#" + b).textContent = e.target.value)));
  const opts = (preview) => ({ resolution: $("#rRes").value, fps: +$("#rFps").value, encoder: $("#rEnc").value, kenburns: +$("#rKb").value, xfade: +$("#rXf").value,
    subtitles: $("#rSubs").checked, dialog_color: $("#rDialog").checked, sub_size: +$("#rSubSize").value, watermark: $("#rWm").value, bgm_volume: +$("#rBgv").value, ducking: $("#rDuck").checked, preview });
  const bgm = $("#rBgm"); if (bgm) bgm.onchange = async () => { const fd = new FormData(); fd.append("file", bgm.files[0]); await act(() => api(`/api/jobs/${S.jid}/bgm`, { method: "POST", body: fd }), "Đã thêm nhạc nền"); refresh(true); };
  const bd = $("#rBgmDel"); if (bd) bd.onclick = () => act(() => api(`/api/jobs/${S.jid}/bgm`, { method: "DELETE" })).then(() => refresh(true));
  $("#rPrev").onclick = () => act(() => api(`/api/jobs/${S.jid}/render`, { json: opts(true) })).then(() => refresh(false));
  $("#rGo").onclick = () => act(() => api(`/api/jobs/${S.jid}/render`, { json: opts(false) })).then(() => refresh(false));
}

function ytKit() {
  const st = S.proj.ai?.story; if (!st) return "";
  const tl = S.proj.timeline;
  const warp = (t) => { if (!tl) return t; const o = tl.orig, n = tl.new; if (t <= o[0]) return n[0]; for (let i = 1; i < o.length; i++) if (t <= o[i]) return n[i - 1] + (n[i] - n[i - 1]) * (t - o[i - 1]) / Math.max(o[i] - o[i - 1], 1e-6); return n[n.length - 1]; };
  let last = -99; const chapters = [];
  (st.beats || []).forEach((b, i) => { const t = i ? warp(b.start) : 0; if (t - last >= 10) { chapters.push(`${fmtDur(t)} ${b.title}`); last = t; } });
  const text = [...(st.title_ideas || []).map((t) => "• " + t), "", st.description || "", "", ...(chapters.length >= 3 ? chapters : []), "", (st.tags || []).join(", ")].join("\n").trim();
  return `<div class="card"><h3>Bộ đăng YouTube <span class="muted">(AI · chương theo nhịp mới${tl ? "" : " — chưa lồng tiếng nên dùng mốc gốc"})</span></h3>
    <textarea id="ytKit" rows="10" style="width:100%">${esc(text)}</textarea>
    <div class="row" style="margin-top:8px"><button id="ytCopy" class="small">Sao chép</button></div></div>`;
}
document.addEventListener("click", (e) => { if (e.target.id === "ytCopy") navigator.clipboard.writeText($("#ytKit").value).then(() => toast("Đã sao chép")); });

/* ------------------------------------------------------------ settings */
function openSettings() {
  const f = $("#formSettings");
  for (const [k, v] of Object.entries(S.settings)) {
    const el = f.elements[k]; if (!el) continue;
    if (el.type === "checkbox") el.checked = v !== false; else el.value = v ?? "";
  }
  $("#llmTest").textContent = "";
  $("#btnTestLlm").onclick = async () => {
    const out = $("#llmTest"); out.textContent = "Đang thử…"; out.className = "muted";
    await api("/api/settings", { json: settingsBody() }).catch(() => {});
    S.settings = await api("/api/settings");
    const r = await api("/api/settings/test-llm", { method: "POST" }).catch((e) => ({ ok: false, error: e.message }));
    out.className = r.ok ? "ok" : "err";
    out.textContent = r.ok ? `✓ ${r.model} trả lời "${r.reply}" sau ${(r.ms / 1000).toFixed(1)}s` : `✗ ${r.error}`;
  };
  $("#dlgSettings").showModal();
}
function settingsBody() {
  const f = $("#formSettings"), body = Object.fromEntries(new FormData(f).entries());
  $$('input[type="checkbox"][name]', f).forEach((el) => (body[el.name] = el.checked));
  return body;
}
async function saveSettings(e) {
  if (e.submitter && e.submitter.value === "cancel") return;
  e.preventDefault();
  const r = await act(() => api("/api/settings", { json: settingsBody() }), "Đã lưu cài đặt");
  if (r) { S.settings = await api("/api/settings"); $("#dlgSettings").close(); if (S.jid) renderTab(); }
}

boot();
