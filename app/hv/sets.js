/* VideoMMO HTML-video: flat-vector backgrounds (1920×1080 SVG strings), all drawn in code.
   HV.set(template, params) → {svg, floor, scale, anchors}
   floor = y (px) where actors stand; scale = actor scale at the front row. */
(function (HV) {
  "use strict";
  const W = 1920, H = 1080;
  const sh = (c, k) => HV.shade(c, k);
  const OUT = 'stroke="rgba(30,18,10,.45)" stroke-width="3" stroke-linejoin="round"';

  HV.SKY = {
    day: ["#86bde6", "#d8ecf7"], dawn: ["#6f82b9", "#f2c497"], dusk: ["#3f3c6e", "#e7a173"],
    night: ["#070b1f", "#232b55"], storm: ["#2c3240", "#5b6170"],
  };
  const sky = (id, time) => {
    const [a, b] = HV.SKY[time] || HV.SKY.day;
    return `<linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
  };
  function stars(seed, n, ymax) {
    const r = HV.rng(seed); let o = "";
    for (let i = 0; i < n; i++) o += `<circle cx="${(r() * W).toFixed(0)}" cy="${(r() * ymax).toFixed(0)}" r="${(0.8 + r() * 1.8).toFixed(1)}" fill="#fff" opacity="${(0.35 + r() * 0.6).toFixed(2)}"/>`;
    return o;
  }
  function moonSun(time, x, y) {
    if (time === "night" || time === "storm") return time === "storm" ? "" : `<circle cx="${x}" cy="${y}" r="58" fill="#f3ecc8" opacity=".95"/><circle cx="${x + 22}" cy="${y - 12}" r="56" fill="#0d132c" opacity=".0"/>`;
    if (time === "dusk") return `<circle cx="${x}" cy="${y + 220}" r="70" fill="#f6c77a" opacity=".9"/>`;
    if (time === "dawn") return `<circle cx="${x}" cy="${y + 240}" r="64" fill="#fde2a4" opacity=".9"/>`;
    return `<circle cx="${x}" cy="${y}" r="52" fill="#fff4c4"/>`;
  }
  const hills = (y, c, amp, seed) => {
    const r = HV.rng(seed); let d = `M0,${H} L0,${y}`;
    for (let x = 0; x <= W; x += 240) d += ` Q${x + 120},${y - amp * (0.4 + r())} ${x + 240},${y + (r() - 0.5) * amp * 0.4}`;
    return `<path d="${d} L${W},${H} Z" fill="${c}"/>`;
  };
  const palm = (x, y, s, c) => {
    let o = `<path d="M${x},${y} Q${x + 20 * s},${y - 200 * s} ${x + 6 * s},${y - 380 * s}" stroke="${c}" stroke-width="${10 * s}" fill="none" stroke-linecap="round"/>`;
    const tx = x + 6 * s, ty = y - 380 * s;
    [[-170, 40], [-120, -30], [-60, -60], [0, -70], [60, -55], [120, -25], [170, 45]].forEach(([dx, dy]) => {
      o += `<path d="M${tx},${ty} Q${tx + dx * 0.5 * s},${ty + (dy - 50) * s} ${tx + dx * s},${ty + (dy + 40) * s}" stroke="${c}" stroke-width="${7 * s}" fill="none" stroke-linecap="round"/>`;
    });
    return o;
  };
  const bamboo = (x, y, h, c, seed) => {
    const r = HV.rng(seed); let o = "";
    for (let i = 0; i < 5; i++) {
      const bx = x + i * 16 + r() * 8, top = y - h * (0.75 + r() * 0.3);
      o += `<path d="M${bx},${y} Q${bx + 18},${(y + top) / 2} ${bx + 30 + r() * 20},${top}" stroke="${c}" stroke-width="6" fill="none"/>`;
      for (let k = 0; k < 4; k++) o += `<ellipse cx="${bx + 20 + r() * 40}" cy="${top + k * 40 + r() * 20}" rx="38" ry="12" fill="${c}" transform="rotate(${-20 + r() * 40} ${bx + 20},${top + k * 40})"/>`;
    }
    return o;
  };
  const tree = (x, y, s, trunk, leaf) =>
    `<rect x="${x - 14 * s}" y="${y - 170 * s}" width="${28 * s}" height="${170 * s}" fill="${trunk}"/>` +
    `<circle cx="${x}" cy="${y - 220 * s}" r="${95 * s}" fill="${leaf}"/><circle cx="${x - 80 * s}" cy="${y - 170 * s}" r="${70 * s}" fill="${leaf}"/><circle cx="${x + 80 * s}" cy="${y - 175 * s}" r="${72 * s}" fill="${leaf}"/>`;
  const house = (x, y, w, h, wall, roof) =>
    `<rect x="${x}" y="${y - h}" width="${w}" height="${h}" fill="${wall}" ${OUT}/>` +
    `<path d="M${x - 30},${y - h + 6} L${x + w / 2},${y - h - h * 0.75} L${x + w + 30},${y - h + 6} Z" fill="${roof}" ${OUT}/>` +
    `<rect x="${x + w * 0.4}" y="${y - h * 0.62}" width="${w * 0.2}" height="${h * 0.62}" fill="${sh(wall, -0.55)}"/>` +
    `<rect x="${x + w * 0.1}" y="${y - h * 0.65}" width="${w * 0.18}" height="${h * 0.25}" fill="${sh(wall, -0.45)}"/><rect x="${x + w * 0.72}" y="${y - h * 0.65}" width="${w * 0.18}" height="${h * 0.25}" fill="${sh(wall, -0.45)}"/>`;
  const dashes = (x, y, w, n, c, vertical) => {
    let o = "";
    for (let i = 0; i < n; i++) {
      const t = (i + 0.5) / n;
      o += vertical ? `<rect x="${x - 7}" y="${y + t * w - 7}" width="14" height="11" rx="2" fill="${c}"/>` : `<rect x="${x + t * w - 12}" y="${y - 6}" width="20" height="12" rx="2" fill="${c}"/>`;
    }
    return o;
  };

  /* ------------------------------------------------------------ interior props */
  const P = {};
  P.door = (p) => `<rect x="70" y="250" width="190" height="500" fill="#1a110c" ${OUT}/><rect x="58" y="238" width="214" height="20" fill="#3d2519"/>` +
    `<path d="M70,258 L260,258 L260,330 Q210,420 165,330 Q120,420 70,330 Z" fill="#7d211b" ${OUT}/>`;
  P.window = (p) => {
    const t = p.time || "day";
    return `<defs>${sky("ws", t)}</defs><rect x="1660" y="240" width="210" height="330" fill="url(#ws)"/>` +
      `<path d="M1660,500 Q1720,440 1780,480 Q1830,450 1870,470 L1870,570 L1660,570 Z" fill="${t === "night" ? "#18233a" : "#4f7a4f"}"/>` +
      (t === "night" ? `<circle cx="1820" cy="320" r="22" fill="#f3ecc8"/>` : "") +
      `<rect x="1650" y="232" width="230" height="346" fill="none" stroke="#3a2419" stroke-width="16"/><path d="M1765,240 L1765,570 M1660,405 L1870,405" stroke="#3a2419" stroke-width="9"/>`;
  };
  P.clock = () => `<rect x="1430" y="300" width="80" height="210" rx="10" fill="#4b2c1e" ${OUT}/><circle cx="1470" cy="350" r="30" fill="#efe6cf" ${OUT}/>` +
    `<path d="M1470,350 L1470,330 M1470,350 L1484,356" stroke="#222" stroke-width="4" stroke-linecap="round"/><path d="M1470,385 L1470,470" stroke="#c9a24a" stroke-width="3"/><circle class="pend" cx="1470" cy="472" r="12" fill="#c9a24a"/>`;
  P.altar = () => {
    let o = `<rect x="820" y="190" width="280" height="64" fill="#7e1d15" ${OUT}/><rect x="832" y="200" width="256" height="44" fill="none" stroke="#d6aa45" stroke-width="3"/>${dashes(840, 222, 240, 5, "#d6aa45")}`;
    o += `<rect x="625" y="270" width="44" height="330" fill="#8a1d16" ${OUT}/>${dashes(647, 285, 300, 9, "#d6aa45", true)}`;
    o += `<rect x="1251" y="270" width="44" height="330" fill="#8a1d16" ${OUT}/>${dashes(1273, 285, 300, 9, "#d6aa45", true)}`;
    o += `<rect x="902" y="300" width="116" height="150" fill="#2b1a12" ${OUT}/><rect x="914" y="312" width="92" height="126" fill="#d9d2c0"/>` +
      `<circle cx="960" cy="360" r="24" fill="#9a958a"/><path d="M922,438 Q960,378 998,438 Z" fill="#9a958a"/>`;
    o += `<rect x="740" y="520" width="440" height="230" fill="#6e1b14" ${OUT}/><rect x="725" y="505" width="470" height="24" fill="#4e130e" ${OUT}/>`;
    for (let i = 0; i < 3; i++) o += `<rect x="${762 + i * 140}" y="548" width="120" height="180" fill="#8b261c" stroke="#d6aa45" stroke-width="3"/><circle cx="${822 + i * 140}" cy="640" r="6" fill="#d6aa45"/>`;
    o += `<ellipse cx="960" cy="500" rx="34" ry="12" fill="#b48a3c" ${OUT}/><path d="M935,500 Q960,470 985,500" fill="#c99d48"/>`;
    o += `<path d="M952,492 L948,430 M960,492 L960,425 M968,492 L972,430" stroke="#6b2b17" stroke-width="3"/><circle cx="948" cy="430" r="3" fill="#ff7a2f"/><circle cx="960" cy="425" r="3" fill="#ff7a2f"/><circle cx="972" cy="430" r="3" fill="#ff7a2f"/>`;
    for (const x of [835, 1085]) o += `<path d="M${x - 14},505 L${x - 10},455 L${x + 10},455 L${x + 14},505 Z" fill="#d8d3c4" ${OUT}/>` +
      [[-16, 435], [0, 422], [16, 435], [-8, 440], [8, 440]].map(([dx, y]) => `<circle cx="${x + dx}" cy="${y}" r="10" fill="#f2b632"/>`).join("") +
      `<path d="M${x},455 L${x - 12},440 M${x},455 L${x + 12},440 M${x},455 L${x},428" stroke="#4d7a3a" stroke-width="3"/>`;
    o += `<ellipse cx="1030" cy="500" rx="30" ry="8" fill="#c9a24a"/><circle cx="1020" cy="488" r="10" fill="#d9472f"/><circle cx="1038" cy="486" r="9" fill="#f2a33a"/>`;
    return o;
  };
  P.bench = () => `<path d="M520,800 L1400,800 L1440,850 L480,850 Z" fill="#a0663d" ${OUT}/><rect x="480" y="850" width="960" height="34" fill="#6e4127" ${OUT}/>` +
    `<rect x="510" y="884" width="22" height="60" fill="#4e2d1b"/><rect x="1388" y="884" width="22" height="60" fill="#4e2d1b"/>` +
    [0, 1, 2, 3, 4].map((i) => `<path d="M${560 + i * 180},806 L${552 + i * 185},846" stroke="#8a5532" stroke-width="3"/>`).join("");
  P.table = () => `<rect x="1180" y="640" width="260" height="22" fill="#6b3f26" ${OUT}/><rect x="1200" y="662" width="16" height="100" fill="#4e2d1b"/><rect x="1404" y="662" width="16" height="100" fill="#4e2d1b"/>` +
    `<ellipse cx="1300" cy="628" rx="34" ry="22" fill="#e6dfcf" ${OUT}/><path d="M1334,620 q18,-4 22,-16" stroke="#e6dfcf" stroke-width="7" fill="none"/><circle cx="1250" cy="632" r="10" fill="#e6dfcf" ${OUT}/>`;
  P.lamp = () => `<defs><radialGradient id="lg"><stop offset="0" stop-color="#ffd27a" stop-opacity=".55"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient></defs>` +
    `<circle class="glow" cx="1330" cy="560" r="260" fill="url(#lg)"/><path d="M1310,640 L1350,640 L1342,610 L1318,610 Z" fill="#b8862f" ${OUT}/><ellipse cx="1330" cy="585" rx="16" ry="28" fill="#f8e7b0" opacity=".8" ${OUT}/><path d="M1330,600 q-6,-14 0,-24 q6,10 0,24Z" fill="#ff9a2f"/>`;
  P.calendar = () => `<rect x="380" y="320" width="90" height="120" fill="#f1ece0" ${OUT}/><rect x="380" y="320" width="90" height="34" fill="#c0392b"/><rect x="398" y="370" width="54" height="40" fill="#c0392b" opacity=".75"/>`;
  P.portrait = () => `<rect x="1480" y="280" width="110" height="140" fill="#3a2419" ${OUT}/><rect x="1492" y="292" width="86" height="116" fill="#cfc6b2"/><circle cx="1535" cy="335" r="20" fill="#8f897b"/><path d="M1500,408 Q1535,350 1570,408Z" fill="#8f897b"/>`;
  P.bed = () => `<path d="M1260,520 L1880,520 L1880,760 L1260,760 Z" fill="#f1efe6" opacity=".35" ${OUT}/><rect x="1260" y="700" width="620" height="60" fill="#7a4a2c" ${OUT}/>` +
    `<rect x="1280" y="660" width="580" height="44" rx="10" fill="#d9cdb2"/><rect x="1300" y="640" width="120" height="34" rx="12" fill="#efe9da" ${OUT}/>`;
  P.tv = () => `<rect x="300" y="540" width="250" height="190" rx="18" fill="#3b3f46" ${OUT}/><rect x="322" y="560" width="206" height="150" rx="10" fill="#6d93b5"/><path d="M380,540 L340,470 M470,540 L520,470" stroke="#333" stroke-width="5"/><rect x="290" y="730" width="270" height="20" fill="#5a3a26"/>`;
  P.plant = () => `<path d="M1795,760 L1785,690 L1855,690 L1845,760Z" fill="#b5673e" ${OUT}/>` + [-40, -15, 10, 35].map((d, i) => `<ellipse cx="${1820 + d}" cy="${640 - (i % 2) * 30}" rx="16" ry="52" fill="#3f7d4a" transform="rotate(${d * 0.8} ${1820 + d},${690})"/>`).join("");
  P.board = () => `<rect x="840" y="250" width="300" height="200" fill="#e9d7a8" stroke="#6b4a2a" stroke-width="10"/>` + [0, 1, 2, 3, 4].map((i) => `<rect x="870" y="${285 + i * 32}" width="${200 - (i % 2) * 60}" height="10" fill="#8a7a5c"/>`).join("");
  P.chairs = () => [0, 1].map((i) => `<rect x="${1040 + i * 120}" y="600" width="90" height="120" rx="40" fill="#d1a25a" ${OUT}/><rect x="${1040 + i * 120}" y="700" width="90" height="16" fill="#9a6a34"/><rect x="${1048 + i * 120}" y="716" width="8" height="40" fill="#555"/><rect x="${1114 + i * 120}" y="716" width="8" height="40" fill="#555"/>`).join("");
  P.shelf = () => `<rect x="360" y="420" width="220" height="16" fill="#5b3925"/><rect x="360" y="520" width="220" height="16" fill="#5b3925"/>` +
    [0, 1, 2, 3].map((i) => `<rect x="${375 + i * 52}" y="${370 + (i % 2) * 6}" width="34" height="${50 - (i % 2) * 6}" rx="6" fill="${["#9b6b4a", "#c49a6c", "#6e8b8a", "#a35a4a"][i]}"/>`).join("");

  /* ------------------------------------------------------------ templates */
  const T = {};

  T.room = (p) => {
    const wall = p.wall || "#b99b76", floor = p.floor || "#7d3f33", wood = "#3c2418";
    let o = `<rect width="${W}" height="760" fill="${wall}"/>`;
    for (let x = 0; x < W; x += 64) o += `<path d="M${x},60 L${x},750" stroke="${sh(wall, -0.1)}" stroke-width="3"/>`;
    o += `<rect width="${W}" height="64" fill="${wood}"/><rect y="56" width="${W}" height="14" fill="${sh(wood, 0.15)}"/>`;
    o += `<rect y="760" width="${W}" height="320" fill="${floor}"/>`;
    for (let i = 1; i < 9; i++) { const y = 760 + 320 * Math.pow(i / 9, 1.5); o += `<path d="M0,${y} L${W},${y}" stroke="${sh(floor, -0.15)}" stroke-width="3"/>`; }
    for (let i = -8; i <= 8; i++) o += `<path d="M${960 + i * 120},760 L${960 + i * 330},1080" stroke="${sh(floor, -0.12)}" stroke-width="3"/>`;
    o += `<rect y="742" width="${W}" height="22" fill="${sh(wood, 0.05)}"/>`;
    o += `<rect x="290" y="60" width="52" height="700" fill="${wood}"/><rect x="1578" y="60" width="52" height="700" fill="${wood}"/>`;
    const props = p.props || ["door", "window", "clock"];
    for (const k of props) if (P[k]) o += P[k](p);
    const anchors = {};
    if (props.includes("altar")) anchors.smoke = [960, 420];
    if (props.includes("bench")) anchors.seat = 846;
    if (props.includes("bed")) anchors.seat = anchors.seat || 690;
    return { svg: o, floor: 1000, scale: 1.22, anchors };
  };

  T.ward = (p) => {
    const wall = p.wall || "#d6dcc3", floor = "#e7e2d4";
    let o = `<rect width="${W}" height="740" fill="${wall}"/><rect y="460" width="${W}" height="280" fill="${sh(wall, -0.12)}"/><rect y="452" width="${W}" height="12" fill="#b9b49b"/>`;
    o += `<rect y="740" width="${W}" height="340" fill="${floor}"/>`;
    for (let i = 1; i < 8; i++) { const y = 740 + 340 * Math.pow(i / 8, 1.5); o += `<path d="M0,${y} L${W},${y}" stroke="#cfc8b5" stroke-width="3"/>`; }
    for (let i = -8; i <= 8; i++) o += `<path d="M${960 + i * 130},740 L${960 + i * 330},1080" stroke="#cfc8b5" stroke-width="3"/>`;
    o += `<defs>${sky("wsk", p.time || "day")}</defs><rect x="1300" y="160" width="520" height="440" fill="url(#wsk)"/><circle cx="1700" cy="280" r="40" fill="#f5e08a"/>` +
      `<path d="M1300,520 Q1400,440 1520,500 Q1640,450 1820,510 L1820,600 L1300,600Z" fill="#6f9a5e"/><rect x="1290" y="150" width="540" height="460" fill="none" stroke="#f4f2ea" stroke-width="18"/><path d="M1560,160 L1560,600 M1300,380 L1820,380" stroke="#f4f2ea" stroke-width="10"/>`;
    const props = p.props || ["board", "tv", "chairs", "plant"];
    for (const k of props) if (P[k]) o += P[k](p);
    return { svg: o, floor: 1010, scale: 1.18, anchors: {} };
  };

  T.road = (p) => {
    const t = p.time || "dusk";
    let o = `<defs>${sky("sk", t)}</defs><rect width="${W}" height="${H}" fill="url(#sk)"/>`;
    if (t === "night") o += stars(7, 120, 500);
    o += moonSun(t, 1500, 180);
    o += hills(560, t === "night" ? "#1b2a3a" : "#5f7f5a", 60, 3) + hills(610, t === "night" ? "#22364a" : "#6f9963", 40, 5);
    o += `<rect y="600" width="${W}" height="480" fill="${t === "night" ? "#23402f" : "#6c9a52"}"/>`;
    o += `<path d="M900,600 L1020,600 L1480,${H} L440,${H} Z" fill="${t === "night" ? "#2b2c33" : "#4f5059"}"/>`;
    o += `<path d="M900,600 L440,${H} L360,${H} L880,600Z" fill="${t === "night" ? "#5a3f36" : "#b47b62"}"/>`;
    for (let i = 0; i < 9; i++) { const k = i / 9, k2 = (i + 0.45) / 9; const y1 = 600 + 480 * k * k, y2 = 600 + 480 * k2 * k2; o += `<path d="M960,${y1} L960,${y2}" stroke="#e8e2d0" stroke-width="${3 + 14 * k}"/>`; }
    const pc = t === "night" ? "#0e1a14" : "#2f4f34";
    [[120, 760, 1.1], [380, 660, 0.7], [600, 620, 0.42], [1560, 770, 1.15], [1340, 660, 0.72], [1200, 625, 0.45], [800, 605, 0.25], [1110, 605, 0.25]].forEach(([x, y, s]) => (o += palm(x, y, s, pc)));
    return { svg: o, floor: 1040, scale: 1.25, anchors: {} };
  };

  T.village = (p) => {
    const t = p.time || "day";
    let o = `<defs>${sky("sk", t)}</defs><rect width="${W}" height="${H}" fill="url(#sk)"/>` + (t === "night" ? stars(11, 90, 420) : "") + moonSun(t, 300, 170);
    o += hills(520, t === "night" ? "#1a2638" : "#7a9a74", 50, 9);
    o += bamboo(60, 640, 360, t === "night" ? "#132218" : "#3f6b3f", 4) + bamboo(1640, 640, 380, t === "night" ? "#132218" : "#3f6b3f", 8);
    o += `<rect y="630" width="${W}" height="450" fill="${t === "night" ? "#2a3326" : "#a3946a"}"/>`;
    o += house(420, 700, 360, 190, t === "night" ? "#6b6152" : "#d8c9a3", "#8b3b2c") + house(1120, 690, 300, 160, t === "night" ? "#5f5749" : "#cbbb93", "#7a3326");
    o += `<path d="M820,1080 Q900,820 960,700 L1040,700 Q1040,820 1160,1080Z" fill="${t === "night" ? "#3a3528" : "#c9b07a"}"/>`;
    for (let x = 0; x < 380; x += 36) o += `<rect x="${x}" y="720" width="12" height="90" fill="#6b4f2f"/>`;
    o += `<path d="M0,740 L380,740 M0,780 L380,780" stroke="#6b4f2f" stroke-width="6"/>`;
    o += `<path d="M1500,860 Q1560,700 1640,860Z" fill="#c9a24a" ${OUT}/><path d="M1700,880 Q1770,720 1840,880Z" fill="#c29a43" ${OUT}/>`;
    return { svg: o, floor: 1040, scale: 1.2, anchors: {} };
  };

  T.field = (p) => {
    const t = p.time || "day";
    let o = `<defs>${sky("sk", t)}</defs><rect width="${W}" height="${H}" fill="url(#sk)"/>` + moonSun(t, 1500, 160);
    o += hills(470, "#6f8f7a", 70, 21) + `<rect y="520" width="${W}" height="560" fill="#8db255"/>`;
    for (let i = 0; i < 14; i++) { const y = 520 + 560 * Math.pow(i / 14, 1.6); o += `<path d="M0,${y} L${W},${y}" stroke="${i % 2 ? "#a8c565" : "#7ca04a"}" stroke-width="${2 + i * 1.4}"/>`; }
    o += `<path d="M300,1080 L900,520 L940,520 L420,1080Z" fill="#b29a66"/>`;
    o += tree(1650, 560, 0.7, "#5b4430", "#4b6f3e") + tree(180, 540, 0.55, "#5b4430", "#557a43");
    o += `<path d="M1300,560 L1300,500 L1360,470 L1420,500 L1420,560Z" fill="#c9a96d" ${OUT}/><path d="M1290,505 L1360,450 L1430,505Z" fill="#a37f45" ${OUT}/>`;
    return { svg: o, floor: 1040, scale: 1.15, anchors: {} };
  };

  T.river = (p) => {
    const t = p.time || "day";
    let o = `<defs>${sky("sk", t)}</defs><rect width="${W}" height="${H}" fill="url(#sk)"/>` + (t === "night" ? stars(31, 90, 380) : "") + moonSun(t, 1450, 150);
    o += hills(470, t === "night" ? "#17233a" : "#5d7f68", 40, 33) + `<rect y="480" width="${W}" height="60" fill="${t === "night" ? "#142019" : "#3e6a45"}"/>`;
    for (let i = 0; i < 12; i++) o += tree(80 + i * 160, 520, 0.35 + ((i * 37) % 5) * 0.04, "#3e2f22", t === "night" ? "#0f1c14" : "#35593a");
    o += `<rect y="540" width="${W}" height="360" fill="${t === "night" ? "#1c2c48" : "#5f8fae"}"/>`;
    for (let i = 0; i < 18; i++) o += `<path d="M${(i * 233) % W},${560 + (i * 47) % 320} l${60 + (i % 4) * 20},0" stroke="${t === "night" ? "#3d5a85" : "#9cc3d8"}" stroke-width="4" stroke-linecap="round"/>`;
    o += `<path d="M700,700 Q960,760 1220,700 L1180,740 Q960,790 740,740Z" fill="#5a3a24" ${OUT}/><path d="M860,700 Q960,640 1060,700Z" fill="#c9a66b" ${OUT}/>`;
    o += `<path d="M0,1080 L0,880 Q480,840 960,900 Q1440,860 1920,880 L1920,1080Z" fill="${t === "night" ? "#2b3526" : "#8a7a4f"}"/>`;
    for (let i = 0; i < 30; i++) o += `<path d="M${30 + i * 64},${900 + (i % 3) * 8} q${(i % 2 ? 10 : -10)},-60 ${i % 2 ? 4 : -4},-110" stroke="#4f6b37" stroke-width="5" fill="none"/>`;
    return { svg: o, floor: 1050, scale: 1.12, anchors: {} };
  };

  T.forest = (p) => {
    const t = p.time || "night";
    const dark = t === "night" || t === "storm";
    let o = `<defs>${sky("sk", t)}</defs><rect width="${W}" height="${H}" fill="url(#sk)"/>` + (dark ? moonSun("night", 1500, 140) : "");
    const layers = dark ? ["#16222a", "#101a1f", "#0a1114"] : ["#5c7a5c", "#3f5e43", "#2b4530"];
    layers.forEach((c, li) => {
      const r = HV.rng(50 + li);
      for (let i = 0; i < 14 - li * 3; i++) {
        const x = r() * W, w = 30 + li * 18 + r() * 20, top = 120 + li * 40 + r() * 140;
        o += `<rect x="${x}" y="${top}" width="${w}" height="${H}" fill="${c}"/><ellipse cx="${x + w / 2}" cy="${top}" rx="${120 + li * 40}" ry="${90 + li * 25}" fill="${c}"/>`;
      }
    });
    o += `<rect y="900" width="${W}" height="180" fill="${dark ? "#0c1310" : "#3e3a26"}"/>`;
    return { svg: o, floor: 1050, scale: 1.1, anchors: {} };
  };

  T.graveyard = (p) => {
    const t = p.time || "night";
    let o = `<defs>${sky("sk", t)}</defs><rect width="${W}" height="${H}" fill="url(#sk)"/>` + stars(77, 100, 420) + moonSun("night", 1450, 170);
    o += hills(600, "#18242a", 60, 71) + `<rect y="650" width="${W}" height="430" fill="#24301f"/>`;
    o += `<path d="M260,660 Q240,420 300,260 M300,260 Q260,220 200,230 M300,300 Q360,250 420,270 M280,380 Q220,360 180,380" stroke="#0e1512" stroke-width="16" fill="none" stroke-linecap="round"/>`;
    const r = HV.rng(91);
    for (let i = 0; i < 9; i++) {
      const x = 380 + i * 160 + r() * 40, y = 720 + (i % 3) * 70, s = 0.7 + (i % 3) * 0.2;
      o += `<path d="M${x - 50 * s},${y} L${x - 50 * s},${y - 110 * s} Q${x},${y - 160 * s} ${x + 50 * s},${y - 110 * s} L${x + 50 * s},${y}Z" fill="#6d7070" ${OUT}/><ellipse cx="${x}" cy="${y + 8}" rx="${85 * s}" ry="${18 * s}" fill="#3b4a33"/>`;
    }
    return { svg: o, floor: 1050, scale: 1.15, anchors: {} };
  };

  T.temple = (p) => {
    const t = p.time || "day";
    let o = `<defs>${sky("sk", t)}</defs><rect width="${W}" height="${H}" fill="url(#sk)"/>` + (t === "night" ? stars(13, 80, 300) : "") + moonSun(t, 1650, 140);
    o += `<rect y="700" width="${W}" height="380" fill="${t === "night" ? "#3a3530" : "#c9b994"}"/>`;
    o += `<rect x="460" y="420" width="1000" height="300" fill="${t === "night" ? "#5a3a2c" : "#b5583f"}" ${OUT}/>`;
    o += `<path d="M380,440 Q400,400 360,370 L1560,370 Q1520,400 1540,440 Z" fill="#6b4a3a" ${OUT}/><path d="M420,380 Q440,300 400,270 L1520,270 Q1480,300 1500,380Z" fill="#7d5544" ${OUT}/>`;
    for (let i = 0; i < 6; i++) o += `<rect x="${520 + i * 170}" y="440" width="34" height="280" fill="#8e2a1e" ${OUT}/>`;
    o += `<rect x="830" y="520" width="260" height="200" fill="#2a1a12"/><rect x="420" y="700" width="1080" height="30" fill="#8c8576" ${OUT}/><rect x="380" y="730" width="1160" height="30" fill="#7d776a" ${OUT}/>`;
    o += tree(180, 760, 1.1, "#4b3a2a", t === "night" ? "#1d2d22" : "#3f6a3a") + tree(1760, 760, 0.95, "#4b3a2a", t === "night" ? "#1d2d22" : "#46703f");
    for (const x of [700, 1220]) o += `<path d="M${x},330 L${x},360" stroke="#333" stroke-width="3"/><ellipse class="lantern" cx="${x}" cy="385" rx="22" ry="28" fill="#d8402c" ${OUT}/>`;
    return { svg: o, floor: 1050, scale: 1.12, anchors: {} };
  };

  T.stage = (p) => {
    let o = `<rect width="${W}" height="${H}" fill="#1a120e"/><rect x="200" y="150" width="1520" height="560" fill="#dccfae"/>`;
    o += `<path d="M200,560 Q600,420 960,500 Q1320,420 1720,560 L1720,710 L200,710Z" fill="#9db07c"/><path d="M500,520 Q960,300 1420,520Z" fill="#b8835a" opacity=".85"/>` +
      `<circle cx="420" cy="420" r="40" fill="#7c8f5c"/><circle cx="1500" cy="420" r="40" fill="#7c8f5c"/>`;
    o += `<rect x="640" y="160" width="640" height="56" fill="#e9dfc4" stroke="#6b4a2a" stroke-width="4"/>${dashes(660, 188, 600, 8, "#6b4a2a")}`;
    o += `<path d="M120,80 L420,80 Q380,400 300,760 L120,760Z" fill="#7a1c17" ${OUT}/><path d="M1800,80 L1500,80 Q1540,400 1620,760 L1800,760Z" fill="#7a1c17" ${OUT}/>`;
    o += `<rect x="0" y="0" width="${W}" height="100" fill="#5c1511"/><rect x="100" y="700" width="1720" height="70" fill="#7b4a2c" ${OUT}/><rect y="770" width="${W}" height="310" fill="#120c09"/>`;
    for (const x of [560, 1360]) o += `<ellipse class="lantern" cx="${x}" cy="240" rx="26" ry="32" fill="#e0a64a" opacity=".9"/>`;
    for (let i = 0; i < 14; i++) o += `<circle cx="${80 + i * 140}" cy="${1030 + (i % 2) * 18}" r="44" fill="#0a0705"/>`;
    return { svg: o, floor: 735, scale: 1.0, anchors: {} };
  };

  T.kitchen = (p) => {
    let o = `<rect width="${W}" height="${H}" fill="#6b5137"/>`;
    for (let x = 0; x < W; x += 48) o += `<path d="M${x},0 L${x},760" stroke="#5a432c" stroke-width="5"/>`;
    o += `<rect y="760" width="${W}" height="320" fill="#4a3a2a"/>`;
    o += `<rect x="700" y="560" width="520" height="200" fill="#8a5a3a" ${OUT}/><ellipse cx="830" cy="560" rx="90" ry="22" fill="#2a1d14"/><ellipse cx="1090" cy="560" rx="90" ry="22" fill="#2a1d14"/>` +
      `<path d="M760,560 Q830,470 900,560Z" fill="#3a3a3a" ${OUT}/><path d="M1020,560 Q1090,480 1160,560Z" fill="#555" ${OUT}/>` +
      `<rect x="780" y="660" width="100" height="70" rx="10" fill="#1a0f0a"/><path class="fire" d="M800,730 Q830,660 860,730Z" fill="#ff8a2f"/>`;
    o += `<rect x="300" y="380" width="260" height="16" fill="#3e2a1b"/>` + [0, 1, 2].map((i) => `<ellipse cx="${340 + i * 90}" cy="352" rx="34" ry="34" fill="${["#9c5b3a", "#7a7a6a", "#a8774f"][i]}" ${OUT}/>`).join("");
    for (let i = 0; i < 8; i++) o += `<rect x="${1660 + (i % 4) * 20}" y="${700 + Math.floor(i / 4) * 18}" width="200" height="16" rx="7" fill="#8a6a44"/>`;
    return { svg: o, floor: 1010, scale: 1.2, anchors: { smoke: [830, 520], seat: 900 } };
  };

  T.bedroom = (p) => {
    const r = T.room({ ...p, wall: p.wall || "#a88f72", floor: p.floor || "#6a4a35", props: p.props || ["window", "bed", "lamp", "shelf"] });
    return r;
  };

  T.street = (p) => {
    const t = p.time || "day";
    let o = `<defs>${sky("sk", t)}</defs><rect width="${W}" height="${H}" fill="url(#sk)"/>` + moonSun(t, 1700, 120);
    const cols = ["#e3c27a", "#9fc0b8", "#e0a38f", "#c9c3e0", "#d7d08b", "#a7c58f"];
    for (let i = 0; i < 8; i++) {
      const x = i * 250 - 40, h = 380 + ((i * 53) % 4) * 60;
      o += `<rect x="${x}" y="${740 - h}" width="240" height="${h}" fill="${cols[i % 6]}" ${OUT}/><rect x="${x + 20}" y="${740 - h + 30}" width="200" height="50" fill="${sh(cols[(i + 2) % 6], -0.3)}"/>`;
      for (let k = 0; k < 2; k++) o += `<rect x="${x + 30 + k * 100}" y="${740 - h + 120}" width="70" height="80" fill="${t === "night" ? "#f2d27a" : "#5d6f80"}"/>`;
      o += `<rect x="${x + 60}" y="620" width="120" height="120" fill="#3b3b3b"/>`;
    }
    o += `<rect y="740" width="${W}" height="80" fill="#a7a296"/><rect y="820" width="${W}" height="260" fill="#55565c"/>`;
    for (let i = 0; i < 8; i++) o += `<rect x="${i * 260 + 40}" y="940" width="150" height="12" fill="#e9e4d2"/>`;
    return { svg: o, floor: 1040, scale: 1.15, anchors: {} };
  };

  T.sky = (p) => {
    const t = p.time || "night";
    let o = `<defs>${sky("sk", t)}</defs><rect width="${W}" height="${H}" fill="url(#sk)"/>` + (t === "night" ? stars(5, 220, 900) : "") + moonSun(t, 1300, 300);
    o += hills(860, t === "night" ? "#0d1424" : "#4f6f5a", 80, 41);
    o += house(300, 930, 220, 110, "#121826", "#0b0f19") + house(1400, 940, 260, 120, "#121826", "#0b0f19");
    return { svg: o, floor: 1050, scale: 1.1, anchors: {} };
  };

  T.plain = (p) => ({ svg: `<rect width="${W}" height="${H}" fill="${p.color || "#14100d"}"/>`, floor: 1020, scale: 1.2, anchors: {} });

  HV.TEMPLATES = Object.keys(T).concat(["image", "svg"]);
  HV.PROPS = Object.keys(P);
  HV.TIMES = Object.keys(HV.SKY).concat(["lamp"]);

  HV.set = function (template, params) {
    params = Object.assign({}, params || {});
    if (params.time === "lamp") params.time = "night";
    const f = T[template] || T.room;
    const r = f(params);
    r.svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" preserveAspectRatio="xMidYMid slice">${r.svg}</svg>`;
    return r;
  };
})(window.HV = window.HV || {});
