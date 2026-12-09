/* VideoMMO HTML-video player.
   Everything on screen is a pure function of t → HV.seek(t) is deterministic, so the
   renderer can capture any frame in any order; HV.play() runs the same thing in real time. */
(function (HV) {
  "use strict";
  const W = 1920, H = 1080;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = (k) => { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
  const noise = (x, s) => { const i = Math.floor(x), f = x - i; const r = (n) => { const v = Math.sin((n + s * 131.7) * 12.9898) * 43758.5453; return v - Math.floor(v); }; return lerp(r(i), r(i + 1), f * f * (3 - 2 * f)); };
  const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  let PLAN = null, ROOT = null, SETS = {}, LIVE = new Map(), pending = [];
  const css = `
  #hvstage{position:absolute;left:0;top:0;width:${W}px;height:${H}px;overflow:hidden;background:#000;transform-origin:0 0;font-family:"Segoe UI","Be Vietnam Pro",Arial,sans-serif}
  .hv-scene{position:absolute;inset:0;overflow:hidden}
  .hv-cam{position:absolute;inset:0;transform-origin:50% 50%;will-change:transform}
  .hv-bg,.hv-bg svg,.hv-bg img{position:absolute;inset:0;width:${W}px;height:${H}px;object-fit:cover}
  .hv-actor{position:absolute;transform-origin:50% 100%}
  .hv-actor>svg{display:block;width:100%;height:100%}
  .hv-o{position:absolute;inset:0;pointer-events:none}
  #hvsub{position:absolute;left:8%;right:8%;bottom:${H * 0.065}px;text-align:center;color:#fff;font-weight:700;line-height:1.28;
    text-shadow:0 0 4px #000,0 0 4px #000,2px 2px 0 #000,-2px 2px 0 #000,2px -2px 0 #000,-2px -2px 0 #000,0 3px 8px rgba(0,0,0,.8)}
  #hvsub.dlg{color:#ffd44d}
  #hvspk{position:absolute;padding:4px 14px 5px;background:rgba(22,15,10,.88);color:#ffd44d;font-weight:700;border-radius:5px;border-left:4px solid #ffd44d;white-space:nowrap;transform:translateX(-50%)}
  #hvwm{position:absolute;right:${W * 0.025}px;top:${H * 0.03}px;color:rgba(255,255,255,.72);font-weight:800;letter-spacing:.08em;text-align:right;text-shadow:0 1px 3px rgba(0,0,0,.6)}
  #hvcard{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;background:radial-gradient(ellipse at center,rgba(0,0,0,.55),rgba(0,0,0,.82));color:#f4ead2;text-align:center}
  #hvcard .k{font-size:${H * 0.03}px;letter-spacing:.35em;color:#d9a441;font-weight:700;margin-bottom:${H * 0.02}px}
  #hvcard .t{font-size:${H * 0.075}px;font-weight:800;max-width:80%;line-height:1.15;text-shadow:0 4px 20px rgba(0,0,0,.7)}
  #hvcard .l{width:${W * 0.12}px;height:3px;background:#d9a441;margin-top:${H * 0.03}px}
  `;

  HV.init = function (plan, root) {
    PLAN = plan;
    ROOT = root || document.body;
    ROOT.innerHTML = `<style>${css}</style><div id="hvstage"><div id="hvscenes"></div><div id="hvcard" style="display:none"></div>
      <div id="hvsubwrap"><div id="hvspk" style="display:none"></div><div id="hvsub"></div></div><div id="hvwm"></div></div>`;
    const st = PLAN.style || {};
    const fs = (st.sub_size || 0.046) * H;
    $("#hvsub").style.fontSize = fs + "px";
    $("#hvspk").style.fontSize = fs * 0.52 + "px";
    $("#hvwm").textContent = PLAN.watermark || "";
    $("#hvwm").style.fontSize = H * 0.026 + "px";
    SETS = {}; LIVE.forEach((v) => v.el.remove()); LIVE = new Map();
    lastCue = -2; lastCard = -2; // overlay DOM was rebuilt
    (PLAN.scenes || []).forEach((s, i) => (s._i = i));
    HV.fit();
    return HV.duration();
  };
  const $ = (q) => ROOT.querySelector(q);
  HV.duration = () => (PLAN ? PLAN.duration || (PLAN.scenes.length ? PLAN.scenes[PLAN.scenes.length - 1].end : 0) : 0);
  HV.fit = function (w, h) {
    const st = ROOT && ROOT.querySelector("#hvstage"); if (!st) return;
    w = w || ROOT.clientWidth || window.innerWidth; h = h || ROOT.clientHeight || window.innerHeight;
    st.style.transform = `scale(${Math.min(w / W, h / H)})`;
  };

  /* ------------------------------------------------------------ sets & actors */
  function setOf(id) {
    if (SETS[id]) return SETS[id];
    const d = (PLAN.sets || {})[id] || { template: "room" };
    let r;
    if (d.image) r = { html: `<img src="${esc(d.image)}" decoding="sync">`, floor: d.floor || 1000, scale: d.scale || 1.15, anchors: {}, image: true };
    else if (d.svg) r = { html: d.svg, floor: d.floor || 1000, scale: d.scale || 1.2, anchors: d.anchors || {} };
    else { const s = HV.set(d.template, d.params || {}); r = { html: s.svg, floor: s.floor, scale: s.scale, anchors: s.anchors }; }
    if (d.floor) r.floor = d.floor; if (d.scale) r.scale = d.scale;
    return (SETS[id] = r);
  }

  function actorGeom(a, set, ch) {
    const depth = clamp(+a.depth || 0, 0, 1);
    const s = set.scale * (1 - depth * 0.32) * (a.size || 1);
    let floor = set.floor - depth * 150;
    if (a.pose === "sit" && set.anchors && set.anchors.seat) floor = set.anchors.seat + ch.hip * s * 0.92;
    return { s, floor, depth };
  }

  function buildScene(sc) {
    const set = setOf(sc.set);
    const el = document.createElement("div");
    el.className = "hv-scene";
    const actors = (sc.actors || []).map((a, k) => {
      const spec = Object.assign({ name: a.cast }, (PLAN.cast || {})[a.cast] || {});
      const ch = HV.character(spec, { expr: a.expr, pose: a.pose, look: a.look, arms: a.arms });
      const g = actorGeom(a, set, ch);
      return { a, ch, g, k, ph: (HV.hash(sc.id + ":" + a.cast) % 1000) / 159 };
    }).sort((p, q) => q.g.depth - p.g.depth);
    let html = `<div class="hv-cam"><div class="hv-bg">${set.html}</div>`;
    for (const it of actors) {
      const { ch, g } = it, w = 400 * g.s, h = (ch.height + 8) * g.s;
      html += `<div class="hv-actor" data-k="${it.k}" style="left:${(it.a.x ?? 0.5) * W - w / 2}px;top:${g.floor - ch.height * g.s}px;width:${w}px;height:${h}px">${ch.svg}</div>`;
    }
    html += `<div class="hv-o fx-in"></div></div><div class="hv-o fx-out"></div>`;
    el.innerHTML = html;
    actors.forEach((it) => {
      it.el = el.querySelector(`.hv-actor[data-k="${it.k}"]`);
      it.eo = it.el.querySelector(".eo"); it.ec = it.el.querySelector(".ec");
      it.m = [0, 1, 2].map((i) => it.el.querySelector(".m" + i));
      it.head = it.el.querySelector(".head");
      it.mouth = 0; it.blink = false;
    });
    const fx = buildFx(sc, set, el);
    el.querySelectorAll("img").forEach((img) => { if (!img.complete) pending.push(img.decode().catch(() => {})); });
    return { el, sc, set, actors, cam: el.querySelector(".hv-cam"), fx };
  }

  /* ------------------------------------------------------------ effects */
  let GRAIN = null;
  function grain() {
    if (GRAIN) return GRAIN;
    const c = document.createElement("canvas"); c.width = c.height = 256;
    const x = c.getContext("2d"), d = x.createImageData(256, 256), r = HV.rng(7);
    for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
    x.putImageData(d, 0, 0); return (GRAIN = c.toDataURL());
  }
  function buildFx(sc, set, el) {
    const fx = new Set(sc.fx || []), inn = el.querySelector(".fx-in"), out = el.querySelector(".fx-out"), parts = [];
    const add = (host, style, kind) => { const d = document.createElement("div"); d.className = "hv-o"; d.style.cssText = style; host.appendChild(d); parts.push({ d, kind }); return d; };
    if (fx.has("sepia")) add(out, "background:#9b7a4c;mix-blend-mode:color;opacity:.75", "static");
    if (fx.has("night")) add(out, "background:#1d2a66;mix-blend-mode:multiply;opacity:.62", "static");
    if (fx.has("cold")) add(out, "background:#5f86b8;mix-blend-mode:multiply;opacity:.38", "static");
    if (fx.has("dark")) add(out, "background:#000;opacity:.38", "static");
    if (fx.has("red")) add(out, "background:#b3121b;mix-blend-mode:multiply;opacity:.4", "red");
    if (fx.has("lamp")) {
      add(out, "background:#2a1a40;mix-blend-mode:multiply;opacity:.55", "static");
      add(out, `background:radial-gradient(circle at ${(sc.lampx ?? 0.5) * 100}% 55%,rgba(255,190,90,.55),rgba(255,160,60,0) 45%);mix-blend-mode:screen`, "lamp");
    }
    if (fx.has("rays")) add(inn, `background:linear-gradient(115deg,rgba(255,240,200,0) 30%,rgba(255,240,200,.16) 38%,rgba(255,240,200,0) 46%,rgba(255,240,200,0) 52%,rgba(255,240,200,.12) 58%,rgba(255,240,200,0) 64%);mix-blend-mode:screen`, "rays");
    if (fx.has("fog")) {
      add(out, "background:radial-gradient(ellipse 60% 20% at 30% 78%,rgba(220,225,235,.38),transparent 70%),radial-gradient(ellipse 55% 18% at 75% 85%,rgba(220,225,235,.32),transparent 70%);width:140%", "fog");
    }
    if (fx.has("rain")) {
      const svg = `<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><g stroke='rgba(200,215,235,.55)' stroke-width='2'><path d='M10 0 l-8 40'/><path d='M60 30 l-8 40'/><path d='M110 10 l-8 40'/><path d='M140 80 l-8 40'/><path d='M40 100 l-8 40'/><path d='M90 120 l-8 40'/></g></svg>`;
      add(out, `background:url("data:image/svg+xml;utf8,${encodeURIComponent(svg)}");background-size:160px 160px;opacity:.8`, "rain");
      add(out, "background:#2b3550;mix-blend-mode:multiply;opacity:.35", "static");
    }
    if (fx.has("smoke") || fx.has("dust")) {
      const c = document.createElement("canvas"); c.width = W; c.height = H; c.className = "hv-o"; inn.appendChild(c);
      parts.push({ d: c, kind: "particles", smoke: fx.has("smoke") ? (set.anchors.smoke || [960, 600]) : null, dust: fx.has("dust") });
    }
    if (fx.has("flicker")) add(out, "background:#000", "flicker");
    if (fx.has("lightning")) add(out, "background:#e8f0ff;mix-blend-mode:screen", "lightning");
    if (fx.has("glow")) add(out, "background:radial-gradient(circle at 50% 45%,rgba(190,230,255,.35),transparent 55%);mix-blend-mode:screen", "glow");
    const vig = fx.has("vignette") || fx.has("night") || fx.has("red") || fx.has("lamp") || fx.has("sepia") ? 0.7 : 0.35;
    add(out, `background:radial-gradient(ellipse at center,rgba(0,0,0,0) 52%,rgba(0,0,0,${vig}) 100%)`, "static");
    if (fx.has("grain") || fx.has("sepia")) add(out, `background:url(${grain()});opacity:.07;mix-blend-mode:overlay`, "grain");
    return parts;
  }
  function tickFx(L, t, lt) {
    for (const p of L.fx) {
      const st = p.d.style;
      switch (p.kind) {
        case "red": st.opacity = (0.32 + 0.12 * Math.sin(t * 3.1)).toFixed(3); break;
        case "lamp": st.opacity = (0.85 + 0.15 * noise(t * 6, 3)).toFixed(3); break;
        case "rays": st.opacity = (0.75 + 0.25 * Math.sin(t * 0.7)).toFixed(3); break;
        case "fog": st.transform = `translateX(${-((lt * 18) % 380)}px)`; break;
        case "rain": st.backgroundPosition = `${(t * -160) % 160}px ${(t * 1400) % 160}px`; break;
        case "flicker": st.opacity = (0.08 + 0.32 * Math.pow(noise(t * 9, 5), 3)).toFixed(3); break;
        case "lightning": { const k = lt % 6; st.opacity = (k > 1.2 && k < 1.32) || (k > 1.45 && k < 1.52) ? 0.85 : 0; break; }
        case "grain": st.backgroundPosition = `${Math.floor(HV.rng(Math.floor(t * 25))() * 256)}px ${Math.floor(HV.rng(Math.floor(t * 25) + 9)() * 256)}px`; break;
        case "particles": drawParticles(p, t); break;
      }
    }
  }
  function drawParticles(p, t) {
    const x = p.d.getContext("2d"); x.clearRect(0, 0, W, H);
    if (p.smoke) {
      const [sx, sy] = p.smoke;
      for (let i = 0; i < 26; i++) {
        const life = 4.5, k = ((t + i * (life / 26)) % life) / life;
        const y = sy - k * 300, xx = sx + Math.sin(k * 7 + i) * (8 + k * 30) + (i % 3 - 1) * 10;
        x.fillStyle = `rgba(225,225,225,${(0.22 * Math.sin(Math.PI * k)).toFixed(3)})`;
        x.beginPath(); x.arc(xx, y, 6 + k * 26, 0, 7); x.fill();
      }
    }
    if (p.dust) {
      const r = HV.rng(13);
      for (let i = 0; i < 60; i++) {
        const bx = r() * W, by = r() * H, sp = 6 + r() * 14;
        const xx = (bx + Math.sin(t * 0.3 + i) * 40 + t * sp) % W, yy = (by + Math.cos(t * 0.25 + i) * 30 - t * sp * 0.4 + H * 10) % H;
        x.fillStyle = `rgba(255,236,190,${(0.25 + 0.35 * noise(t + i, i)).toFixed(3)})`;
        x.beginPath(); x.arc(xx, yy, 1.5 + (i % 3), 0, 7); x.fill();
      }
    }
  }

  /* ------------------------------------------------------------ camera */
  function camState(L, lt, dur) {
    const sc = L.sc, c = sc.camera || {}, preset = c.preset || "push_in";
    let fx = 0.5, fy = 0.5;
    if (c.focus != null) {
      const it = L.actors.find((q) => q.a.cast === c.focus) || L.actors[c.focus];
      if (it) { fx = it.a.x ?? 0.5; fy = (it.g.floor - it.ch.height * it.g.s * 0.8) / H; }
    } else if (Array.isArray(c.at)) { fx = c.at[0]; fy = c.at[1]; }
    const amt = c.amount || 1;
    let a, b;
    switch (preset) {
      case "static": a = b = { z: 1, x: 0.5, y: 0.5 }; break;
      case "wide": a = { z: 1, x: 0.5, y: 0.5 }; b = { z: 1 + 0.035 * amt, x: 0.5, y: 0.5 }; break;
      case "pull_out": a = { z: 1 + 0.16 * amt, x: fx, y: fy }; b = { z: 1.02, x: 0.5, y: 0.5 }; break;
      case "pan_left": a = { z: 1.14, x: 0.58, y: 0.5 }; b = { z: 1.14, x: 0.42, y: 0.5 }; break;
      case "pan_right": a = { z: 1.14, x: 0.42, y: 0.5 }; b = { z: 1.14, x: 0.58, y: 0.5 }; break;
      case "tilt_up": a = { z: 1.15, x: 0.5, y: 0.6 }; b = { z: 1.15, x: 0.5, y: 0.4 }; break;
      case "close": a = { z: 1.42 * amt, x: fx, y: fy }; b = { z: 1.5 * amt, x: fx, y: fy }; break;
      case "medium": a = { z: 1.2, x: fx, y: fy }; b = { z: 1.26, x: fx, y: fy }; break;
      default: a = { z: 1.0, x: 0.5, y: 0.5 }; b = { z: 1 + 0.13 * amt, x: fx, y: fy }; // push_in
    }
    const k = ease(lt / Math.max(dur, 0.1));
    const z = Math.max(1, lerp(a.z, b.z, k));
    const cx = clamp(lerp(a.x, b.x, k), 0.5 / z, 1 - 0.5 / z), cy = clamp(lerp(a.y, b.y, k), 0.5 / z, 1 - 0.5 / z);
    let sx = 0, sy = 0;
    if (preset === "shake" || (sc.fx || []).includes("shake")) { sx = (noise(lt * 14, 1) - 0.5) * 18; sy = (noise(lt * 13, 2) - 0.5) * 14; }
    return `translate(${((0.5 - cx) * W * z + sx).toFixed(2)}px,${((0.5 - cy) * H * z + sy).toFixed(2)}px) scale(${z.toFixed(5)})`;
  }

  /* ------------------------------------------------------------ actors per frame */
  const MOUTH_SEQ = [0, 1, 2, 1, 2, 2, 1, 0, 1, 2, 0, 1];
  function tickActors(L, t, lt, dur) {
    for (const it of L.actors) {
      const a = it.a, ph = it.ph;
      let dx = 0, dy = Math.sin(lt * 2.1 + ph) * 2.2, sy = 1 + 0.007 * Math.sin(lt * 1.7 + ph), rot = 0;
      const act = a.action || "idle";
      const baseX = (a.x ?? 0.5) * W;
      const walk = (from, k) => { dx = (from - (a.x ?? 0.5)) * W * (1 - ease(k)); if (k < 1) dy -= Math.abs(Math.sin(lt * 9)) * 10; };
      if (act === "walk_in_left") walk(-0.15, lt / 1.6);
      else if (act === "walk_in_right") walk(1.15, lt / 1.6);
      else if (act === "walk_out_left" || act === "walk_out_right") {
        const k = (lt - (dur - 1.8)) / 1.6;
        if (k > 0) { dx = ((act === "walk_out_left" ? -0.18 : 1.18) - (a.x ?? 0.5)) * W * ease(k); dy -= Math.abs(Math.sin(lt * 9)) * 10; }
      } else if (act === "tremble" || act === "shake") { dx = (noise(lt * 22, ph) - 0.5) * 7; }
      else if (act === "jump") { if (lt < 0.6) dy -= Math.sin((lt / 0.6) * Math.PI) * 46; }
      else if (act === "bow") { rot = 0; sy = 1 - 0.06 * (0.5 - 0.5 * Math.cos(lt * 2.2)); }
      else if (act === "sway") { rot = Math.sin(lt * 1.3 + ph) * 2.2; }
      else if (act === "float") { dy = -18 + Math.sin(lt * 1.4 + ph) * 12; }
      it.el.style.transform = `translate(${dx.toFixed(1)}px,${dy.toFixed(1)}px) rotate(${rot.toFixed(2)}deg) scaleY(${sy.toFixed(4)})`;
      // eyes
      const period = 3.1 + (ph % 1.7);
      const blink = a.expr !== "happy" && a.expr !== "sleepy" && a.expr !== "crying" && ((lt + ph * 2) % period) < 0.13;
      if (blink !== it.blink && it.eo) { it.eo.style.display = blink ? "none" : ""; it.ec.style.display = blink ? "" : "none"; it.blink = blink; }
      // mouth
      let m = 0;
      if (a.talk && a.talk.some(([s, e]) => t >= s && t < e - 0.05)) m = MOUTH_SEQ[(Math.floor(t * 11) + Math.floor(ph * 7)) % MOUTH_SEQ.length];
      if (m !== it.mouth && it.m[0]) { it.m.forEach((g, i) => (g.style.display = i === m ? "" : "none")); it.mouth = m; }
      if (it.head) {
        const nod = act === "nod" ? Math.sin(lt * 6) * 3 : m ? Math.sin(t * 5 + ph) * 1.4 : 0;
        it.head.setAttribute("transform", nod ? `rotate(${nod.toFixed(2)} 0 ${it.ch.headY + 50})` : "");
      }
    }
  }

  /* ------------------------------------------------------------ overlays */
  let lastCue = -2, lastCard = -2;
  function tickOverlays(t) {
    const cues = PLAN.cues || [];
    let ci = -1;
    for (let lo = 0, hi = cues.length - 1; lo <= hi;) { const mid = (lo + hi) >> 1; if (cues[mid].start <= t) { ci = mid; lo = mid + 1; } else hi = mid - 1; }
    if (ci >= 0 && t >= cues[ci].end) ci = -1;
    if (ci !== lastCue) {
      lastCue = ci;
      const sub = $("#hvsub"), spk = $("#hvspk");
      if (ci < 0) { sub.textContent = ""; spk.style.display = "none"; }
      else {
        const c = cues[ci], dlg = !!c.dialog && (PLAN.style || {}).dialog_color !== false;
        sub.textContent = c.text; sub.className = dlg ? "dlg" : "";
        if (dlg && c.label) {
          spk.textContent = c.label; spk.style.display = "";
          const fs = parseFloat(sub.style.fontSize);
          const lines = Math.max(1, Math.round(sub.offsetHeight / (fs * 1.28)));
          spk.style.bottom = H * 0.065 + lines * fs * 1.28 + 10 + "px";
          spk.style.left = clamp(c.sx ?? 0.5, 0.15, 0.85) * W + "px";
        } else spk.style.display = "none";
      }
    }
    const cards = PLAN.cards || [];
    const k = cards.findIndex((c) => t >= c.start && t < c.end);
    const card = $("#hvcard");
    if (k !== lastCard) {
      lastCard = k;
      if (k < 0) card.style.display = "none";
      else { card.style.display = ""; card.innerHTML = `${cards[k].kicker ? `<div class="k">${esc(cards[k].kicker)}</div>` : ""}<div class="t">${esc(cards[k].title)}</div><div class="l"></div>`; }
    }
    if (k >= 0) { const c = cards[k]; card.style.opacity = Math.min(1, (t - c.start) / 0.6, (c.end - t) / 0.6).toFixed(3); }
  }

  /* ------------------------------------------------------------ seek */
  HV.seek = function (t) {
    if (!PLAN) return Promise.resolve();
    const scenes = PLAN.scenes;
    const xf = PLAN.xfade ?? 0.5;
    const vis = [];
    for (let lo = 0, hi = scenes.length - 1, i = -1; ;) {
      if (lo > hi) { i = Math.max(0, hi); for (let j = Math.max(0, i - 1); j <= Math.min(scenes.length - 1, i + 1); j++) { const s = scenes[j]; if (t >= s.start - xf / 2 && t < s.end + xf / 2) vis.push(s); } break; }
      const mid = (lo + hi) >> 1; if (scenes[mid].start <= t) lo = mid + 1; else hi = mid - 1;
    }
    if (!vis.length && scenes.length) vis.push(scenes[t < scenes[0].start ? 0 : scenes.length - 1]);
    const keep = new Set(vis.map((s) => s._i));
    for (const [i, L] of LIVE) if (!keep.has(i)) { L.el.remove(); LIVE.delete(i); }
    const host = $("#hvscenes");
    vis.forEach((s, n) => {
      let L = LIVE.get(s._i);
      if (!L) { L = buildScene(s); LIVE.set(s._i, L); }
      if (L.el.parentNode !== host || host.children[n] !== L.el) host.insertBefore(L.el, host.children[n] || null);
      const lt = t - s.start, dur = s.end - s.start;
      L.el.style.opacity = n === 0 ? 1 : ease((t - (s.start - xf / 2)) / Math.max(xf, 0.01)).toFixed(3);
      L.cam.style.transform = camState(L, lt + xf / 2, dur + xf);
      tickActors(L, t, lt, dur);
      tickFx(L, t, lt);
    });
    tickOverlays(t);
    if (pending.length) { const p = Promise.all(pending); pending = []; return p; }
    return Promise.resolve();
  };

  /* ------------------------------------------------------------ realtime */
  let raf = 0;
  HV.play = function (audio, onTick) {
    cancelAnimationFrame(raf);
    const t0 = performance.now(), base = audio ? audio.currentTime : 0;
    const loop = () => {
      const t = audio && !audio.paused ? audio.currentTime : base + (performance.now() - t0) / 1000;
      HV.seek(t); if (onTick) onTick(t);
      if (t < HV.duration() && (!audio || !audio.paused || !audio.src)) raf = requestAnimationFrame(loop);
    };
    raf = requestAnimationFrame(loop);
  };
  HV.stop = () => cancelAnimationFrame(raf);
})(window.HV = window.HV || {});
