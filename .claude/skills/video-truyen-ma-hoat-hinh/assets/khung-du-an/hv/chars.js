/* VideoMMO HTML-video: parametric flat-vector characters (SVG strings).
   A character is a JSON spec; every frame only toggles small groups (mouth, eyes), so the
   SVG is built once per scene. Coordinates: feet at y=0, x centred, adult ≈ 450 units tall. */
(function (HV) {
  "use strict";
  const OUT = 'stroke="rgba(40,24,14,.55)" stroke-width="3" stroke-linejoin="round"';
  const INK = "#22160f";

  HV.shade = function (hex, k) {
    // k < 0 darker, k > 0 lighter
    let c = (hex || "#888").replace("#", "");
    if (c.length === 3) c = c.split("").map((x) => x + x).join("");
    const n = parseInt(c, 16);
    let r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
    const f = (v) => Math.max(0, Math.min(255, Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k)));
    r = f(r); g = f(g); b = f(b);
    return "#" + ((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1);
  };
  HV.rng = function (seed) {
    let a = (seed >>> 0) || 1;
    return function () { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  };
  HV.hash = function (s) { let h = 2166136261; for (const ch of String(s)) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };

  const AGE = {
    child:   { leg: 64,  torso: 92,  head: 56, body: 70,  arm: 82,  armW: 16, legW: 18 },
    teen:    { leg: 118, torso: 130, head: 57, body: 84,  arm: 118, armW: 18, legW: 22 },
    adult:   { leg: 150, torso: 158, head: 59, body: 96,  arm: 140, armW: 20, legW: 24 },
    middle:  { leg: 146, torso: 158, head: 60, body: 106, arm: 138, armW: 21, legW: 25 },
    elderly: { leg: 134, torso: 148, head: 59, body: 96,  arm: 128, armW: 19, legW: 23 },
  };
  HV.EXPRS = ["neutral", "happy", "sad", "angry", "scared", "surprised", "worried", "crying", "sleepy", "smirk"];
  HV.HAIRS = ["short", "spiky", "side", "bun", "long", "braid", "bob", "bald", "khan", "non", "topknot"];
  HV.TOPS = ["shirt", "ao_ba_ba", "ao_dai", "robe", "dress", "tshirt", "sweater", "plaid", "vest", "thai_blouse", "pha_sin"];
  HV.EXTRAS = ["beard", "long_beard", "mustache", "glasses", "stubble", "wrinkles", "blush", "freckles", "scar", "earrings", "ghost", "khan_tran", "khan_ran", "don_ganh", "non_la", "den_bao", "mai_cheo", "mu_tuong", "bong_be", "be_song", "khan_hong", "khan_tang", "non_ni", "cut_tay"];

  HV.defaultSpec = function (s) {
    s = Object.assign({}, s || {});
    s.gender = s.gender === "female" ? "female" : "male";
    s.age = AGE[s.age] ? s.age : "adult";
    const old = s.age === "elderly";
    s.skin = s.skin || ((s.extras || []).includes("ghost") ? "#cfd8dc" : "#e6bf94");
    s.hair = HV.HAIRS.includes(s.hair) ? s.hair : (s.gender === "female" ? (old ? "bun" : s.age === "child" ? "bob" : "long") : (old ? "bald" : s.age === "child" ? "spiky" : "short"));
    s.hair_color = s.hair_color || (old ? "#d9d6cf" : "#1f1712");
    s.top = HV.TOPS.includes(s.top) ? s.top : (s.gender === "female" ? (s.age === "child" ? "dress" : "ao_ba_ba") : "shirt");
    s.top_color = s.top_color || (s.gender === "female" ? "#c98d8d" : "#9fb4c8");
    s.bottom_color = s.bottom_color || (s.gender === "female" ? "#3d3530" : "#40454f");
    s.extras = Array.isArray(s.extras) ? s.extras.filter((x) => HV.EXTRAS.includes(x)) : [];
    if (old && !s.extras.includes("wrinkles")) s.extras.push("wrinkles");
    return s;
  };

  function geom(s, pose) {
    const a = Object.assign({}, AGE[s.age]);
    if (s.gender === "female") { a.body *= 0.9; a.legW *= 0.9; }
    const sit = pose === "sit";
    const hip = sit ? 30 : a.leg;
    const top = -(hip + a.torso);
    const neck = s.age === "child" ? 8 : 14;
    const rx = a.head * 0.93, ry = a.head * 1.04;
    const hy = top - neck - ry * 0.92;
    return { ...a, sit, hip, top, neck, rx, ry, hy };
  }

  /* ---------------------------------------------------------------- parts */
  function hairBack(s, g) {
    const { rx, ry, hy } = g, c = s.hair_color;
    if (s.hair === "long")
      return `<path d="M${-rx * 1.12},${hy - ry * 0.35} Q${-rx * 1.25},${hy + ry * 1.9} ${-rx * 0.95},${hy + ry * 2.05} L${rx * 0.95},${hy + ry * 2.05} Q${rx * 1.25},${hy + ry * 1.9} ${rx * 1.12},${hy - ry * 0.35} Z" fill="${HV.shade(c, -0.12)}" ${OUT}/>`;
    if (s.hair === "bob")
      return `<path d="M${-rx * 1.12},${hy - ry * 0.3} Q${-rx * 1.2},${hy + ry * 0.95} ${-rx * 0.9},${hy + ry * 0.98} L${rx * 0.9},${hy + ry * 0.98} Q${rx * 1.2},${hy + ry * 0.95} ${rx * 1.12},${hy - ry * 0.3} Z" fill="${HV.shade(c, -0.12)}" ${OUT}/>`;
    return "";
  }

  function hairFront(s, g) {
    const { rx, ry, hy } = g, c = s.hair_color, d = HV.shade(c, -0.25);
    const cap = (fringe) => `<path d="M${-rx * 1.04},${hy + ry * 0.05} C${-rx * 1.12},${hy - ry * 1.28} ${rx * 1.12},${hy - ry * 1.28} ${rx * 1.04},${hy + ry * 0.05} ${fringe} Z" fill="${c}" ${OUT}/><path d="M${-rx * 0.62},${hy - ry * 0.62} Q${-rx * 0.35},${hy - ry * 0.9} ${rx * 0.05},${hy - ry * 0.92} M${rx * 0.3},${hy - ry * 0.86} Q${rx * 0.62},${hy - ry * 0.74} ${rx * 0.76},${hy - ry * 0.5}" stroke="${HV.shade(c, 0.28)}" stroke-width="4" fill="none" stroke-linecap="round" opacity=".55"/>`;
    const plainFringe = `L${rx * 0.9},${hy - ry * 0.28} Q${rx * 0.2},${hy - ry * 0.6} ${-rx * 0.35},${hy - ry * 0.42} Q${-rx * 0.8},${hy - ry * 0.3} ${-rx * 0.92},${hy - ry * 0.05}`;
    switch (s.hair) {
      case "short": return cap(plainFringe);
      case "side": return cap(`L${rx * 0.92},${hy - ry * 0.3} Q${rx * 0.4},${hy - ry * 0.75} ${-rx * 0.6},${hy - ry * 0.35} L${-rx * 0.95},${hy}`);
      case "spiky": {
        let z = "";
        for (let i = 0; i <= 6; i++) { const x = rx * 0.9 - (i * rx * 1.8) / 6; z += `L${x},${hy - ry * (i % 2 ? 0.25 : 0.45)} `; }
        return cap(z);
      }
      case "topknot":
        return cap(plainFringe) + `<circle cx="0" cy="${hy - ry * 1.05}" r="${rx * 0.28}" fill="${c}" ${OUT}/>`;
      case "bun":
        return `<circle cx="0" cy="${hy - ry * 1.02}" r="${rx * 0.42}" fill="${c}" ${OUT}/>` +
          `<path d="M${-rx * 0.25},${hy - ry * 1.3} L${rx * 0.5},${hy - ry * 0.85}" stroke="${HV.shade(c, -0.4)}" stroke-width="4"/>` +
          cap(`L${rx * 0.95},${hy - ry * 0.2} Q0,${hy - ry * 0.78} ${-rx * 0.95},${hy - ry * 0.2}`);
      case "long": case "braid": case "bob": {
        let out = cap(`L${rx * 0.98},${hy - ry * 0.1} Q${rx * 0.5},${hy - ry * 0.62} 0,${hy - ry * 0.7} Q${-rx * 0.5},${hy - ry * 0.62} ${-rx * 0.98},${hy - ry * 0.1}`);
        if (s.hair === "bob") out = cap(`L${rx * 0.95},${hy - ry * 0.25} L${-rx * 0.95},${hy - ry * 0.25}`);
        if (s.hair === "braid") {
          for (const sd of [-1, 1]) {
            const n = s.age === "child" ? 4 : 5, x0 = sd * rx * 0.98, y0 = hy + ry * 0.62, ye = y0 + n * 20;
            for (let i = 0; i < n; i++) out += `<ellipse cx="${x0 + (i % 2 ? 4 : -4)}" cy="${y0 + i * 20}" rx="12" ry="13" fill="${c}" ${OUT}/>`;
            out += `<path d="M${x0 - 6},${ye} L${x0},${ye + 24} L${x0 + 6},${ye} Z" fill="${c}" ${OUT}/><path d="M${x0},${ye - 6} l-15,-9 v18 Z M${x0},${ye - 6} l15,-9 v18 Z" fill="#d6322c" ${OUT}/>`;
          }
        }
        return out;
      }
      case "bald": {
        if (s.age !== "elderly" && s.age !== "middle") return "";
        return `<ellipse cx="${-rx * 0.98}" cy="${hy - ry * 0.05}" rx="${rx * 0.16}" ry="${ry * 0.28}" fill="${c}" ${OUT}/>` +
          `<ellipse cx="${rx * 0.98}" cy="${hy - ry * 0.05}" rx="${rx * 0.16}" ry="${ry * 0.28}" fill="${c}" ${OUT}/>`;
      }
      case "khan": {
        const y0 = hy - ry * 1.12, y1 = hy - ry * 0.42, w = rx * 1.1;
        let o = `<path d="M${-w},${y1} L${-w * 0.98},${y0 + 10} Q${-w * 0.9},${y0} ${-w * 0.7},${y0} L${w * 0.7},${y0} Q${w * 0.9},${y0} ${w * 0.98},${y0 + 10} L${w},${y1} Q0,${y1 + 14} ${-w},${y1} Z" fill="#1d1c22" ${OUT}/>`;
        for (let i = 1; i < 5; i++) { const y = y0 + ((y1 - y0) * i) / 5; o += `<path d="M${-w * 0.97},${y} Q0,${y + 7} ${w * 0.97},${y}" stroke="#3a3946" stroke-width="3" fill="none"/>`; }
        return o;
      }
      case "non": {
        const base = hy - ry * 0.55, apex = hy - ry * 1.95, w = rx * 1.75;
        let o = cap(plainFringe);
        o += `<path d="M${-w},${base} L0,${apex} L${w},${base} Q0,${base + 16} ${-w},${base} Z" fill="#dcc48d" ${OUT}/>`;
        for (let i = 1; i < 4; i++) { const k = i / 4; o += `<path d="M${-w * k},${apex + (base - apex) * k} Q0,${apex + (base - apex) * k + 6 * k} ${w * k},${apex + (base - apex) * k}" stroke="#b79d62" stroke-width="2.5" fill="none"/>`; }
        return o;
      }
    }
    return cap(plainFringe);
  }

  function eyes(s, g, expr, look) {
    const { rx, ry, hy } = g, ex = rx * 0.38, ey = hy + ry * 0.04;
    // look phải là SỐ (-1 trái .. 0 giữa .. +1 phải). Nếu chuỗi kiểu "right" thì NaN
    // sẽ xoá luôn cả hai mắt (lỗi "một con mắt"). Ép số an toàn, không bao giờ NaN:
    const lk = typeof look === "number" && Number.isFinite(look) ? look : 0;
    const lx = Math.max(-1, Math.min(1, lk)) * 4;
    const big = expr === "scared" || expr === "surprised";
    const iris = s.eye || (s.extras.includes("ghost") ? "#8fb7c9" : "#4a2c1a"), lash = s.gender === "female" && s.age !== "elderly";
    const lid = (x) => `<path d="M${x - 11.5},${ey - 3} Q${x},${ey - 14.5} ${x + 11.5},${ey - 3}" stroke="${INK}" stroke-width="3.4" fill="none" stroke-linecap="round"/>` + (lash ? `<path d="M${x + (x < 0 ? -11 : 11)},${ey - 4} l${x < 0 ? -6 : 6},-5" stroke="${INK}" stroke-width="2.8" stroke-linecap="round"/>` : "");
    const dot = (x) => `<ellipse cx="${x}" cy="${ey}" rx="11" ry="10.5" fill="#fbf7f0"/><circle cx="${x + lx}" cy="${ey + 0.5}" r="7.2" fill="${iris}"/><circle cx="${x + lx}" cy="${ey + 0.5}" r="4" fill="${INK}"/><circle cx="${x + lx + 2.4}" cy="${ey - 2.6}" r="2.1" fill="#fff"/>` + lid(x);
    const bigEye = (x) => `<circle cx="${x}" cy="${ey}" r="13" fill="#fff" stroke="${INK}" stroke-width="2.5"/><circle cx="${x + lx * 1.5}" cy="${ey + 1}" r="6" fill="${iris}"/><circle cx="${x + lx * 1.5}" cy="${ey + 1}" r="3.4" fill="${INK}"/><circle cx="${x + lx * 1.5 + 2}" cy="${ey - 1.5}" r="1.7" fill="#fff"/><path d="M${x - 9},${ey + 18} q9,5 18,0" stroke="${HV.shade(s.skin, -0.25)}" stroke-width="2.2" fill="none" stroke-linecap="round"/>`;
    const arc = (x, up) => `<path d="M${x - 9},${ey + (up ? 3 : -1)} Q${x},${ey + (up ? -7 : 7)} ${x + 9},${ey + (up ? 3 : -1)}" stroke="${INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`;
    let open;
    if (expr === "happy" || expr === "crying") open = arc(-ex, true) + arc(ex, true);
    else if (expr === "sleepy") open = `<path d="M${-ex - 9},${ey + 2} L${-ex + 9},${ey + 2} M${ex - 9},${ey + 2} L${ex + 9},${ey + 2}" stroke="${INK}" stroke-width="3.5" stroke-linecap="round"/>`;
    else open = big ? bigEye(-ex) + bigEye(ex) : dot(-ex) + dot(ex);
    const closed = arc(-ex, false) + arc(ex, false);
    // brows
    const by = ey - (big ? 26 : 20), bl = 11;
    const ang = { angry: 18, sad: -16, worried: -14, crying: -18, scared: -12, surprised: 0, smirk: 6 }[expr] || 0;
    const lift = expr === "surprised" ? -6 : 0;
    const brow = (x, side) => `<path d="M${x - bl},${by + lift + side * ang * 0.35} L${x + bl},${by + lift - side * ang * 0.35}" stroke="${HV.shade(s.hair_color === "#d9d6cf" ? "#8a8378" : s.hair_color, 0)}" stroke-width="4.5" stroke-linecap="round"/>`;
    const brows = brow(-ex, -1) + brow(ex, 1);
    let tears = "";
    if (expr === "crying") tears = `<path d="M${-ex},${ey + 8} q-5,16 0,22 q5,-6 0,-22Z M${ex},${ey + 8} q-5,16 0,22 q5,-6 0,-22Z" fill="#7cc4f2" stroke="#3d8bbf" stroke-width="1.5"/>`;
    return `<g class="eo">${open}</g><g class="ec" style="display:none">${closed}</g>${brows}${tears}`;
  }

  function mouths(s, g, expr) {
    const { ry, hy } = g, ria = s.extras.includes("mustache"), my = hy + ry * (ria ? 0.58 : 0.5), red = "#7a2a22";
    const m = {
      neutral: `<path d="M-10,${my} Q0,${my + 3} 10,${my}" stroke="${INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`,
      happy: `<path d="M-15,${my - 3} Q0,${my + 18} 15,${my - 3} Z" fill="${red}" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round"/>`,
      smirk: `<path d="M-10,${my + 2} Q4,${my + 5} 13,${my - 4}" stroke="${INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`,
      sad: `<path d="M-11,${my + 5} Q0,${my - 6} 11,${my + 5}" stroke="${INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`,
      angry: `<path d="M-12,${my + 3} L-4,${my} L4,${my + 3} L12,${my}" stroke="${INK}" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`,
      worried: `<path d="M-12,${my + 2} q6,-5 12,0 t12,0" stroke="${INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`,
      scared: `<path d="M-13,${my + 9} Q-14,${my - 6} 0,${my - 6} Q14,${my - 6} 13,${my + 9} Q0,${my + 15} -13,${my + 9} Z" fill="${red}" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round"/><path d="M-9.5,${my - 1.5} Q0,${my - 4.5} 9.5,${my - 1.5} L9,${my + 1.5} Q0,${my - 0.5} -9,${my + 1.5} Z" fill="#fff"/>`,
      surprised: `<ellipse cx="0" cy="${my + 3}" rx="8" ry="11" fill="${red}" stroke="${INK}" stroke-width="2.5"/>`,
      crying: `<path d="M-14,${my + 9} Q0,${my - 8} 14,${my + 9} Z" fill="${red}" stroke="${INK}" stroke-width="2.5"/>`,
      sleepy: `<ellipse cx="0" cy="${my + 2}" rx="5" ry="4" fill="${red}" stroke="${INK}" stroke-width="2"/>`,
    };
    const rest = m[expr] || m.neutral;
    const half = `<ellipse cx="0" cy="${my + 2}" rx="10" ry="5.5" fill="${red}" stroke="${INK}" stroke-width="2.5"/>`;
    const open = `<ellipse cx="0" cy="${my + 4}" rx="11" ry="10" fill="${red}" stroke="${INK}" stroke-width="2.5"/><ellipse cx="0" cy="${my + 9}" rx="6" ry="3" fill="#d36a64"/>`;
    return `<g class="m0">${rest}</g><g class="m1" style="display:none">${half}</g><g class="m2" style="display:none">${open}</g>`;
  }

  function faceExtras(s, g) {
    const { rx, ry, hy } = g, ex = s.extras, skinD = HV.shade(s.skin, -0.22);
    let o = `<path d="M-3,${hy + ry * 0.22} q4,6 7,0" stroke="${skinD}" stroke-width="3" fill="none" stroke-linecap="round"/>`; // nose
    if (ex.includes("blush") || s.age === "child" || (s.gender === "female" && s.age !== "elderly"))
      o += `<ellipse cx="${-rx * 0.55}" cy="${hy + ry * 0.33}" rx="10" ry="6" fill="#e88a7d" opacity=".35"/><ellipse cx="${rx * 0.55}" cy="${hy + ry * 0.33}" rx="10" ry="6" fill="#e88a7d" opacity=".35"/>`;
    if (ex.includes("wrinkles"))
      o += `<path d="M${-rx * 0.4},${hy - ry * 0.42} q${rx * 0.4},-6 ${rx * 0.8},0 M${-rx * 0.3},${hy - ry * 0.3} q${rx * 0.3},-5 ${rx * 0.6},0 M${-rx * 0.62},${hy + ry * 0.18} q8,5 16,0 M${rx * 0.46},${hy + ry * 0.18} q8,5 16,0 M${-rx * 0.35},${hy + ry * 0.55} q-6,6 -4,12 M${rx * 0.35},${hy + ry * 0.55} q6,6 4,12" stroke="${skinD}" stroke-width="2.5" fill="none" stroke-linecap="round"/>`;
    if (ex.includes("freckles") || ex.includes("stubble")) {
      const r = HV.rng(HV.hash(s.name || "x")), dots = [];
      const n = ex.includes("stubble") ? 26 : 10;
      for (let i = 0; i < n; i++) {
        const ang = Math.PI * (0.15 + 0.7 * r()), rr = 0.55 + 0.4 * r();
        const x = Math.cos(ang) * rx * rr * (r() < 0.5 ? -1 : 1) * 0.95, y = hy + Math.sin(ang) * ry * rr * 0.9;
        dots.push(`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="1.8"/>`);
      }
      o += `<g fill="${ex.includes("stubble") ? "#3b2a20" : "#b0704f"}" opacity=".55">${dots.join("")}</g>`;
    }
    if (ex.includes("mustache"))
      o += `<path d="M-18,${hy + ry * 0.42} Q-9,${hy + ry * 0.3} 0,${hy + ry * 0.38} Q9,${hy + ry * 0.3} 18,${hy + ry * 0.42} Q9,${hy + ry * 0.48} 0,${hy + ry * 0.42} Q-9,${hy + ry * 0.48} -18,${hy + ry * 0.42}Z" fill="${s.hair_color}" ${OUT}/>`;
    if (ex.includes("beard"))
      o += `<path d="M-14,${hy + ry * 0.72} Q0,${hy + ry * 1.25} 14,${hy + ry * 0.72} Q0,${hy + ry * 0.86} -14,${hy + ry * 0.72}Z" fill="${s.hair_color}" ${OUT}/>`;
    if (ex.includes("long_beard"))
      o += `<path d="M-16,${hy + ry * 0.7} Q-6,${hy + ry * 1.9} 0,${hy + ry * 2.05} Q6,${hy + ry * 1.9} 16,${hy + ry * 0.7} Q0,${hy + ry * 0.85} -16,${hy + ry * 0.7}Z" fill="${s.hair_color}" ${OUT}/>`;
    if (ex.includes("scar")) o += `<path d="M${rx * 0.2},${hy - ry * 0.15} l14,22 M${rx * 0.3},${hy - ry * 0.02} l10,-3" stroke="#9a4a3c" stroke-width="3"/>`;
    if (ex.includes("earrings")) o += `<circle cx="${-rx * 1.0}" cy="${hy + ry * 0.35}" r="4" fill="#e2c35a"/><circle cx="${rx * 1.0}" cy="${hy + ry * 0.35}" r="4" fill="#e2c35a"/>`;
    return o;
  }

  function glasses(s, g) {
    if (!s.extras.includes("glasses")) return "";
    const { rx, ry, hy } = g, ex = rx * 0.38, ey = hy + ry * 0.04;
    return `<g fill="rgba(255,255,255,.12)" stroke="#2b2b2b" stroke-width="3"><circle cx="${-ex}" cy="${ey}" r="16"/><circle cx="${ex}" cy="${ey}" r="16"/><path d="M${-ex + 16},${ey} L${ex - 16},${ey}" fill="none"/></g>`;
  }

  function body(s, g, pose) {
    const { body: w, hip, top, torso, armW, arm, legW } = g;
    const c = s.top_color, cd = HV.shade(c, -0.18), b = s.bottom_color, shoe = "#2a211c";
    const skin = s.skin, skinD = HV.shade(skin, -0.12);
    let legs = "", torsoExtra = "", over = "";
    const lx = w * 0.22;
    if (g.sit) {
      const k = w * 0.98, kd = HV.shade(b, 0.08);
      legs = `<path d="M${-w * .3},-40 Q${-k},-44 ${-k - 6},-16 Q${-k},4 ${-w * .1},-2 L${w * .34},-6 L${w * .2},-30 Z" fill="${b}" ${OUT}/>` +
        `<ellipse cx="${w * .42}" cy="-7" rx="19" ry="10" fill="${s.skin}" ${OUT}/>` +
        `<path d="M${w * .3},-40 Q${k},-44 ${k + 6},-16 Q${k},4 ${w * .1},0 L${-w * .3},-4 L${-w * .16},-28 Z" fill="${kd}" ${OUT}/>` +
        `<ellipse cx="${-w * .4}" cy="-5" rx="19" ry="10" fill="${s.skin}" ${OUT}/>`;
    } else {
      legs = "";
    }
    const F = { bare: [skin, skin], one: ["#d6322c", skin], red: ["#d6322c", "#d6322c"] }[s.feet] || [shoe, shoe]; // chân: trái khung, phải khung
    if (!g.sit) {
      const ong = (cx, k) => `<rect x="${cx - legW * 0.36}" y="-26" width="${legW * 0.72}" height="20" fill="${skinD}"/><path d="M${cx - legW / 2 - 1},${-hip} L${cx + legW / 2 + 1},${-hip} L${cx + legW / 2 + 3},-20 L${cx - legW / 2 - 3},-20 Z" fill="${b}" ${OUT}/><path d="M${cx + legW * 0.12},${-hip + 26} L${cx + legW * 0.2},-30" stroke="#000" stroke-width="3" opacity=".16"/>` +
        `<rect x="${cx - legW / 2 - (k ? 6 : 4)}" y="-13" width="${legW + 10}" height="10" rx="5" fill="${skin}" ${OUT}/><rect x="${cx - legW / 2 - (k ? 8 : 6)}" y="-6" width="${legW + 14}" height="8" rx="4" fill="${F[k]}" ${OUT}/><path d="M${cx - 6},-5 L${cx + 1},-14 L${cx + 8},-5" stroke="${F[k]}" stroke-width="4" fill="none"/>`;
      legs += `<g class="leg-l">${ong(-lx, 0)}</g><g class="leg-r">${ong(lx, 1)}</g>`;
    }

    const torsoPath = (x0, x1, y0, y1, flare = 0) =>
      `M${x0 - flare},${y1} L${x0},${y0 + 24} Q${x0},${y0} ${x0 + 24},${y0} L${x1 - 24},${y0} Q${x1},${y0} ${x1},${y0 + 24} L${x1 + flare},${y1} Z`;
    let torsoEnd = -hip + 4;
    if (s.top === "robe") torsoEnd = g.sit ? -hip + 10 : -16;
    if (s.top === "ao_dai") torsoEnd = g.sit ? -hip + 6 : -hip * 0.38;
    const flare = s.top === "robe" ? 16 : s.top === "ao_dai" ? 6 : 0;
    if (s.top === "dress" && !g.sit) {
      over += `<path d="M${-w / 2},${-hip + 4} L${-w * 0.68},${-hip * 0.4} Q0,${-hip * 0.32} ${w * 0.68},${-hip * 0.4} L${w / 2},${-hip + 4} Z" fill="${cd}" ${OUT}/>`;
    }
    if (s.top === "pha_sin") {
      // ผ้าถุง: tube skirt in bottom_color with woven hem band + folded waistband; blouse sits on top
      const hem = HV.shade(b, 0.3), topY = -hip - 8, botY = g.sit ? -6 : -8;
      const k = g.sit ? 0.06 : 0.16;
      over += `<path d="M${-w / 2 - 4},${topY} L${w / 2 + 4},${topY} L${w / 2 + 12 + w * k},${botY} L${-w / 2 - 12 - w * k},${botY} Z" fill="${b}" ${OUT}/>`;
      over += `<rect x="${-w / 2 - 8 - w * k * 0.75}" y="${botY - 22}" width="${w + 16 + w * k * 1.5}" height="12" fill="${hem}" opacity=".9"/>` +
        `<rect x="${-w / 2 - 5 - w * k * 0.3}" y="${botY - 44}" width="${w + 10 + w * k * 0.6}" height="5" fill="${hem}" opacity=".6"/>`;
      over += `<rect x="${-w / 2 - 4}" y="${topY - 4}" width="${w + 8}" height="16" rx="5" fill="${HV.shade(b, -0.25)}" ${OUT}/>`;
    }
    const torsoSvg = `<path d="${torsoPath(-w / 2, w / 2, top, torsoEnd, flare)}" fill="${c}" ${OUT}/>` +
      `<path d="M${w * 0.18},${top + 6} L${w / 2 - 6},${top + 10} L${w / 2 + flare - 4},${torsoEnd - 3} L${w * 0.18},${torsoEnd - 3} Z" fill="#000" opacity=".08"/>`;
    // details
    const nep = `<path d="M${-w * 0.36},${torsoEnd - 14} Q${-w * 0.22},${torsoEnd - 46} ${-w * 0.3},${torsoEnd - 78} M${w * 0.34},${torsoEnd - 10} Q${w * 0.24},${torsoEnd - 40} ${w * 0.36},${torsoEnd - 66} M${-w * 0.4},${top + 40} q10,10 6,26" stroke="${cd}" stroke-width="3.2" fill="none" stroke-linecap="round" opacity=".75"/><path d="M${-w / 2 - flare + 3},${torsoEnd - 7} L${w / 2 + flare - 3},${torsoEnd - 7}" stroke="${cd}" stroke-width="3" opacity=".8"/>`;
    const ran = s.extras.includes("khan_ran") ? (() => { let k = `<path d="M${-w * 0.36},${top - 6} Q0,${top + 30} ${w * 0.36},${top - 6} L${w * 0.4},${top + 16} Q0,${top + 56} ${-w * 0.4},${top + 16} Z M${w * 0.2},${top + 26} L${w * 0.36},${top + 20} L${w * 0.34},${top + 112} L${w * 0.14},${top + 110} Z" fill="#e9e6dc" ${OUT}/>`; for (let i = 0; i < 6; i++) k += `<rect x="${-w * 0.32 + i * w * 0.115}" y="${top + 8 + Math.sin(i / 5 * Math.PI) * 18}" width="7" height="13" fill="#2b2a30"/>`; for (let i = 0; i < 4; i++) k += `<path d="M${w * 0.17},${top + 42 + i * 17} L${w * 0.34},${top + 42 + i * 17}" stroke="#2b2a30" stroke-width="5" stroke-dasharray="6 5"/>`; return k; })() : "";
    const neckY = top;
    switch (s.top) {
      case "shirt":
        torsoExtra = `<path d="M-14,${neckY} L0,${neckY + 26} L14,${neckY} L22,${neckY + 14} L0,${neckY + 32} L-22,${neckY + 14} Z" fill="${HV.shade(c, 0.35)}" ${OUT}/>` +
          [0, 1, 2].map((i) => `<circle cx="0" cy="${neckY + 50 + i * 34}" r="3" fill="${cd}"/>`).join("");
        break;
      case "ao_ba_ba":
        torsoExtra = `<path d="M-12,${neckY} Q0,${neckY + 14} 12,${neckY}" stroke="${cd}" stroke-width="3" fill="none"/>` +
          [0, 1, 2, 3].map((i) => `<circle cx="0" cy="${neckY + 26 + i * 30}" r="3.2" fill="${cd}"/>`).join("") +
          `<rect x="${-w / 2 + 10}" y="${torsoEnd - 46}" width="26" height="22" rx="3" fill="none" stroke="${cd}" stroke-width="2.5"/><rect x="${w / 2 - 36}" y="${torsoEnd - 46}" width="26" height="22" rx="3" fill="none" stroke="${cd}" stroke-width="2.5"/>`;
        break;
      case "ao_dai":
        torsoExtra = `<rect x="-16" y="${neckY - 12}" width="32" height="16" rx="5" fill="${c}" ${OUT}/><path d="M0,${neckY + 4} Q${w * 0.3},${neckY + 30} ${w * 0.42},${neckY + 52}" stroke="${cd}" stroke-width="3" fill="none"/>`;
        break;
      case "robe":
        torsoExtra = `<rect x="-15" y="${neckY - 12}" width="30" height="14" rx="5" fill="${c}" ${OUT}/><path d="M0,${neckY + 2} Q${w * 0.28},${neckY + 26} ${w * 0.36},${neckY + 50} L${w * 0.36},${torsoEnd - 4}" stroke="${HV.shade(c, 0.25)}" stroke-width="3" fill="none"/>` +
          [0, 1, 2].map((i) => `<circle cx="${w * 0.36}" cy="${neckY + 70 + i * 40}" r="3" fill="${HV.shade(c, 0.4)}"/>`).join("");
        break;
      case "tshirt":
        torsoExtra = `<path d="M-14,${neckY} Q0,${neckY + 16} 14,${neckY}" stroke="${cd}" stroke-width="3" fill="none"/>`;
        break;
      case "sweater":
        torsoExtra = `<rect x="${-w / 2 + 2}" y="${torsoEnd - 16}" width="${w - 4}" height="12" fill="${cd}"/><path d="M-16,${neckY} Q0,${neckY + 18} 16,${neckY}" stroke="${cd}" stroke-width="6" fill="none"/>`;
        break;
      case "plaid": {
        let lines = "";
        for (let x = -w / 2 + 16; x < w / 2; x += 20) lines += `<path d="M${x},${top + 4} L${x},${torsoEnd - 4}" stroke="${HV.shade(c, 0.35)}" stroke-width="3" opacity=".7"/>`;
        for (let y = top + 18; y < torsoEnd; y += 22) lines += `<path d="M${-w / 2 + 3},${y} L${w / 2 - 3},${y}" stroke="${cd}" stroke-width="3" opacity=".6"/>`;
        torsoExtra = lines + `<path d="M-14,${neckY} L0,${neckY + 22} L14,${neckY}" stroke="${cd}" stroke-width="3" fill="none"/>`;
        break;
      }
      case "vest":
        torsoExtra = `<path d="M-14,${neckY} L0,${neckY + 40} L14,${neckY} L${w / 2 - 4},${neckY + 8} L${w / 2 - 4},${torsoEnd - 4} L4,${torsoEnd - 4} L0,${neckY + 40} L-4,${torsoEnd - 4} L${-w / 2 + 4},${torsoEnd - 4} L${-w / 2 + 4},${neckY + 8} Z" fill="${HV.shade(c, -0.35)}" opacity=".85"/>`;
        break;
      case "dress":
        torsoExtra = `<path d="M-14,${neckY} Q0,${neckY + 16} 14,${neckY}" stroke="${cd}" stroke-width="3" fill="none"/>`;
        break;
      case "thai_blouse":
        // เสื้อคอกลม + สไบเฉียง (sash from left shoulder to right hip) + row of front buttons
        torsoExtra = `<path d="M-13,${neckY} Q0,${neckY + 15} 13,${neckY}" stroke="${HV.shade(c, 0.35)}" stroke-width="4" fill="none"/>` +
          `<path d="M${-w * 0.34},${neckY + 6} L${w * 0.38},${torsoEnd - 30} L${w * 0.42},${torsoEnd - 4} L${w * 0.2},${torsoEnd - 4} L${-w * 0.42},${neckY + 26} Z" fill="${HV.shade(c, 0.32)}" ${OUT}/>` +
          [0, 1, 2, 3].map((i) => `<circle cx="0" cy="${neckY + 26 + i * 30}" r="3" fill="${cd}"/>`).join("");
        break;
      case "pha_sin":
        torsoExtra = `<path d="M-13,${neckY} Q0,${neckY + 14} 13,${neckY}" stroke="${cd}" stroke-width="3" fill="none"/>` +
          `<path d="M0,${neckY + 18} L0,${torsoEnd - 4}" stroke="${cd}" stroke-width="2.5"/>`;
        break;
    }
    // arms
    const sleeve = s.top === "tshirt" ? skin : c;
    // two-segment arms: [upper angle, forearm angle] in degrees, positive = towards the body centre
    const POSES = { down: [4, 2], hold: [12, 78], face: [14, 162], up: [-158, -6], point: [-88, 0], akimbo: [-32, 70], pray: [16, 96], wave: [-150, -28] };
    const armSvg = (side) => {
      const x = side * (w / 2 + armW / 2 - 3), y0 = top + 10;
      const mot = g.arms === "point" || g.arms === "wave"; // chỉ / vẫy: một tay, phía đang nhìn
      const [u, f] = (mot && side !== g.phia ? POSES.down : POSES[g.arms]) || POSES.down;
      const sgn = side < 0 ? -1 : 1; // SVG rotate(+) swings a right-side arm inwards
      const L1 = arm * 0.52, L2 = arm * 0.5;
      const short = s.top === "tshirt";
      // cut_tay: mất bàn tay phải (bên trái khung hình) - tay áo xẹp, trống
      if (side < 0 && s.extras.includes("cut_tay")) return `<g transform="translate(${x},${y0}) rotate(-4)"><g class="arm-l"><path d="M${-armW / 2},${-armW * 0.2} Q0,${-armW * 0.7} ${armW / 2},${-armW * 0.2} L${armW * 0.36},${L1 + L2 * 0.72} Q0,${L1 + L2 * 0.84} ${-armW * 0.4},${L1 + L2 * 0.7} Z" fill="${c}" ${OUT}/><path d="M${-armW * 0.2},${L1 * 0.7} q${armW * 0.3},10 ${armW * 0.4},-4 M${-armW * 0.24},${L1 * 1.2} q${armW * 0.3},9 ${armW * 0.44},-3" stroke="${cd}" stroke-width="3" fill="none"/><ellipse cx="${-armW * 0.02}" cy="${L1 + L2 * 0.73}" rx="${armW * 0.38}" ry="4.4" fill="#120c08"/></g></g>`;
      return `<g transform="translate(${x},${y0})"><g class="arm-${side < 0 ? "l" : "r"}"><g transform="rotate(${(sgn * u).toFixed(1)})">` +
        `<rect x="${-armW / 2}" y="${-armW / 2}" width="${armW}" height="${L1 + armW}" rx="${armW / 2}" fill="${short ? c : c}" ${OUT}/>` +
        `<g transform="translate(0,${L1}) rotate(${(sgn * f).toFixed(1)})">` +
        `<rect x="${-armW / 2 + 1}" y="${-armW / 2}" width="${armW - 2}" height="${L2 + armW / 2}" rx="${armW / 2}" fill="${sleeve}" ${OUT}/>` +
        `<path d="M${-armW * 0.52},${L2 - armW * 0.4} L${armW * 0.52},${L2 - armW * 0.4} Q${armW * 0.72},${L2 + armW * 0.2} ${armW * 0.5},${L2 + armW * 0.78} Q0,${L2 + armW * 1.06} ${-armW * 0.5},${L2 + armW * 0.78} Q${-armW * 0.72},${L2 + armW * 0.2} ${-armW * 0.52},${L2 - armW * 0.4} Z" fill="${skin}" ${OUT}/><path d="M${-armW * 0.2},${L2 + armW * 0.34} L${-armW * 0.18},${L2 + armW * 0.84} M${armW * 0.14},${L2 + armW * 0.34} L${armW * 0.14},${L2 + armW * 0.86}" stroke="${skinD}" stroke-width="2.4" stroke-linecap="round"/><path d="M${-sgn * armW * 0.5},${L2} q${-sgn * armW * 0.5},${armW * 0.16} ${-sgn * armW * 0.34},${armW * 0.6}" stroke="${skin}" stroke-width="${armW * 0.36}" fill="none" stroke-linecap="round"/><path d="M${-armW / 2 + 2},${L2 - armW * 0.42} L${armW / 2 - 2},${L2 - armW * 0.42}" stroke="${short ? "none" : cd}" stroke-width="3.4"/></g></g></g></g>`;
    };
    const neck = `<rect x="${-g.head * 0.22}" y="${top - g.neck - 8}" width="${g.head * 0.44}" height="${g.neck + 14}" fill="${skinD}"/>`;
    return { legs, neck, torso: torsoSvg + nep + over + torsoExtra + ran, armsBack: "", arms: armSvg(-1) + armSvg(1) };
  }

  /* ---------------------------------------------------------------- public */
  HV.character = function (spec, opt) {
    const s = HV.defaultSpec(spec);
    opt = opt || {};
    const expr = HV.EXPRS.includes(opt.expr) ? opt.expr : "neutral";
    const pose = opt.pose === "sit" ? "sit" : "stand";
    const g = geom(s, pose);
    g.arms = opt.arms || ({ crying: "face", scared: "hold", worried: "hold" }[expr] || "down");
    g.phia = Number(opt.look) < 0 ? -1 : 1;
    const b = body(s, g, pose);
    const { rx, ry, hy } = g;
    const head = `<ellipse cx="${-rx * 0.98}" cy="${hy + ry * 0.08}" rx="${rx * 0.17}" ry="${ry * 0.22}" fill="${s.skin}" ${OUT}/>` +
      `<ellipse cx="${rx * 0.98}" cy="${hy + ry * 0.08}" rx="${rx * 0.17}" ry="${ry * 0.22}" fill="${s.skin}" ${OUT}/>` +
      `<ellipse cx="0" cy="${hy}" rx="${rx}" ry="${ry}" fill="${s.skin}" ${OUT}/>` +
      `<ellipse cx="${rx * 0.35}" cy="${hy + ry * 0.2}" rx="${rx * 0.55}" ry="${ry * 0.7}" fill="#000" opacity=".05"/>`;
    const ghost = s.extras.includes("ghost");
    const vai = hy + ry * 1.12, L = (d, w, c) => `<path d="${d}" fill="none" stroke="#15110f" stroke-width="${w + 7}" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
    const thung = (x) => L(`M${x},${vai + 14} L${x - 34},-118 M${x},${vai + 14} L${x + 34},-118`, 3, "#c9b98a") + `<path d="M${x - 44},-120 L${x + 44},-120 L${x + 35},-24 L${x - 35},-24 Z" fill="#9fb0b4" ${OUT}/><ellipse cx="${x}" cy="-120" rx="44" ry="10" fill="#6fb0c4" ${OUT}/><path d="M${x - 40},-84 L${x + 40},-84" stroke="#6d7f86" stroke-width="4"/>`;
    const vat = (s.extras.includes("don_ganh") ? `<g>${L(`M-176,${vai + 16} Q0,${vai - 16} 176,${vai + 16}`, 11, "#c9a45c")}${thung(-160)}${thung(160)}</g>` : "") +
      (s.extras.includes("non_la") ? `<path d="M0,${hy - ry * 1.62} L${rx * 1.62},${hy - ry * 0.34} Q0,${hy - ry * 0.02} ${-rx * 1.62},${hy - ry * 0.34} Z" fill="#e2cf9a" ${OUT}/><path d="M${-rx * 0.54},${hy - ry * 1.18} Q0,${hy - ry * 1.04} ${rx * 0.54},${hy - ry * 1.18} M${-rx * 1.08},${hy - ry * 0.76} Q0,${hy - ry * 0.54} ${rx * 1.08},${hy - ry * 0.76}" fill="none" stroke="#b89c5e" stroke-width="4"/>` : "") +
      (s.extras.includes("den_bao") ? `<g transform="translate(${g.phia * g.body * 1.12},${-g.hip * 0.98})">${L("M-20,14 Q0,-26 20,14", 3, "#8c9296")}<circle cx="0" cy="44" r="92" fill="#ffd98a" opacity=".22"/><rect x="-19" y="16" width="38" height="50" rx="12" fill="#ffe9a8" ${OUT}/><path d="M0,60 q-13,-16 0,-34 q13,18 0,34 Z" fill="#ff9d2e"/><rect x="-23" y="62" width="46" height="18" rx="4" fill="#5f7f86" ${OUT}/><rect x="-16" y="6" width="32" height="12" rx="3" fill="#5f7f86" ${OUT}/></g>` : "") +
      (s.extras.includes("bong_be") ? `<g transform="translate(0,${vai + 96})">${L("M-78,-24 Q-96,40 -20,48", 24, s.skin)}<g transform="rotate(-9)"><path d="M-92,-6 Q-96,-58 -44,-60 Q30,-66 96,-22 Q124,4 98,26 Q30,54 -50,46 Q-90,38 -92,-6 Z" fill="${s.extras.includes("khan_hong") ? "#e8a0a8" : "#efe6d0"}" ${OUT}/><path d="M-30,44 Q10,0 40,-56 M20,48 Q56,14 84,-30" fill="none" stroke="#b8a888" stroke-width="5"/><circle cx="-56" cy="-8" r="33" fill="${s.extras.includes("be_song") ? "#efc4a0" : "#e6dccb"}" ${OUT}/><path d="M-70,-8 q6,5 12,0 M-50,-8 q6,5 12,0 M-60,8 q5,4 10,0" fill="none" stroke="#15110f" stroke-width="4" stroke-linecap="round"/><path d="M-84,-22 Q-72,-46 -48,-42 Q-28,-38 -24,-18" fill="none" stroke="#b8a888" stroke-width="7"/></g>${L("M84,-30 Q104,44 20,40", 24, s.skin)}</g>` : "") +
      (s.extras.includes("mai_cheo") ? `<g>${L(`M${g.phia * g.body * 0.98},${hy - ry * 0.7} L${g.phia * g.body * 0.98},-70`, 9, "#a8794a")}<path d="M${g.phia * g.body * 0.98 - 19},-80 Q${g.phia * g.body * 0.98 - 24},-6 ${g.phia * g.body * 0.98},0 Q${g.phia * g.body * 0.98 + 24},-6 ${g.phia * g.body * 0.98 + 19},-80 Z" fill="#8a6238" ${OUT}/></g>` : "");
    const H = Math.ceil(-hy + ry * 2.2 + 20);
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-200 ${-H} 400 ${H + 8}" width="400" height="${H + 8}" style="overflow:visible${ghost ? ";opacity:.62" : ""}">` +
      (ghost ? `<defs><linearGradient id="gh${HV.hash(s.name || "")}" x1="0" y1="0" x2="0" y2="1"><stop offset="0.55" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="gm${HV.hash(s.name || "")}"><rect x="-200" y="${-H}" width="400" height="${H + 8}" fill="url(#gh${HV.hash(s.name || "")})"/></mask></defs><g mask="url(#gm${HV.hash(s.name || "")})">` : "<g>") +
      `<ellipse cx="0" cy="2" rx="${g.body * 0.75}" ry="9" fill="#000" opacity=".22"/>` +
      `<g class="body">${hairBack(s, g)}${b.legs}${b.neck}${b.torso}${b.arms}</g>` +
      `<g class="head" style="transform-box:fill-box">${head}${faceExtras(s, g)}${eyes(s, g, expr, opt.look)}${mouths(s, g, expr)}${glasses(s, g)}${hairFront(s, g)}${s.extras.includes("khan_tran") ? `<path d="M${-rx*1.03},${hy-ry*.36} Q0,${hy-ry*.74} ${rx*1.03},${hy-ry*.36} L${rx*1.05},${hy-ry*.12} Q0,${hy-ry*.5} ${-rx*1.05},${hy-ry*.12} Z" fill="#c9a0a4" ${OUT}/>` : ""}${s.extras.includes("khan_tang") ? `<path d="M${-rx*1.03},${hy-ry*.36} Q0,${hy-ry*.74} ${rx*1.03},${hy-ry*.36} L${rx*1.05},${hy-ry*.12} Q0,${hy-ry*.5} ${-rx*1.05},${hy-ry*.12} Z" fill="#f6f3ea" ${OUT}/>` : ""}${s.extras.includes("non_ni") ? `<path d="M${-rx*.92},${hy-ry*.42} Q${-rx*.96},${hy-ry*1.34} 0,${hy-ry*1.36} Q${rx*.96},${hy-ry*1.34} ${rx*.92},${hy-ry*.42} Z" fill="#4a4238" ${OUT}/><path d="M${-rx*1.42},${hy-ry*.36} Q0,${hy-ry*.78} ${rx*1.42},${hy-ry*.36} Q0,${hy-ry*.06} ${-rx*1.42},${hy-ry*.36} Z" fill="#5a5044" ${OUT}/><path d="M${-rx*.9},${hy-ry*.6} Q0,${hy-ry*.84} ${rx*.9},${hy-ry*.6}" stroke="#2a241c" stroke-width="8" fill="none"/>` : ""}${s.extras.includes("mu_tuong") ? `<path d="M${-rx*1.12},${hy-ry*.06} Q${-rx*1.2},${hy-ry*.7} ${-rx*.66},${hy-ry*.96} Q${-rx*.44},${hy-ry*1.5} 0,${hy-ry*1.66} Q${rx*.44},${hy-ry*1.5} ${rx*.66},${hy-ry*.96} Q${rx*1.2},${hy-ry*.7} ${rx*1.12},${hy-ry*.06} Q${rx*.6},${hy-ry*.5} 0,${hy-ry*.52} Q${-rx*.6},${hy-ry*.5} ${-rx*1.12},${hy-ry*.06} Z" fill="#d8a83a" ${OUT}/>` + [[0,-1.2,"#d8322a"],[-.5,-.74,"#3f9ac0"],[.5,-.74,"#3f9ac0"],[0,-.76,"#f6f0e0"],[-.88,-.4,"#d8322a"],[.88,-.4,"#d8322a"]].map(([a,b,f]) => `<circle cx="${rx*a}" cy="${hy+ry*b}" r="${rx*.13}" fill="${f}" ${OUT}/>`).join("") : ""}</g>` +
      `</g>${vat}</svg>`;
    return { svg, height: H, headY: hy, headTop: -hy + ry * 1.08, hip: g.hip, expr };
  };
})(window.HV = window.HV || {});
