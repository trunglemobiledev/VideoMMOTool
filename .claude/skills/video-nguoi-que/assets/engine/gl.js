// Bộ dựng hình WebGL2 nhỏ gọn cho video người que: khối 3D phẳng màu + nhân vật 2D dựng đứng.
// Không phụ thuộc thư viện ngoài. Mọi thứ vẽ theo thời gian t nên render lại luôn ra y hệt.
'use strict';
const V = {
  sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
  add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
  mul: (a, s) => [a[0] * s, a[1] * s, a[2] * s],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  len: a => Math.hypot(a[0], a[1], a[2]),
  norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  mix: (a, b, k) => a.map((v, i) => v + (b[i] - v) * k),
};
const M4 = {
  mul(a, b) { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; },
  persp(fovDeg, asp, n, f) { const t = 1 / Math.tan(fovDeg * Math.PI / 360); return new Float32Array([t / asp, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]); },
  ortho(r, n, f) { return new Float32Array([1 / r, 0, 0, 0, 0, 1 / r, 0, 0, 0, 0, -2 / (f - n), 0, 0, 0, -(f + n) / (f - n), 1]); },
  look(e, c, roll = 0) {
    const z = V.norm(V.sub(e, c)); let up = Math.abs(z[1]) > 0.999 ? [0, 0, -1] : [0, 1, 0];
    let x = V.norm(V.cross(up, z)), y = V.cross(z, x);
    if (roll) { const k = Math.cos(roll), s = Math.sin(roll), nx = V.add(V.mul(x, k), V.mul(y, s)); y = V.add(V.mul(y, k), V.mul(x, -s)); x = nx; }
    return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -V.dot(x, e), -V.dot(y, e), -V.dot(z, e), 1]);
  },
  // T * Ry * Rx * Rz * S ; góc tính bằng độ
  trs(p, r, s) {
    const [rx, ry, rz] = r.map(d => d * Math.PI / 180), cx = Math.cos(rx), sx = Math.sin(rx), cy = Math.cos(ry), sy = Math.sin(ry), cz = Math.cos(rz), sz = Math.sin(rz);
    return new Float32Array([(cy * cz + sy * sx * sz) * s[0], cx * sz * s[0], (-sy * cz + cy * sx * sz) * s[0], 0,
      (-cy * sz + sy * sx * cz) * s[1], cx * cz * s[1], (sy * sz + cy * sx * cz) * s[1], 0,
      sy * cx * s[2], -sx * s[2], cy * cx * s[2], 0, p[0], p[1], p[2], 1]);
  },
  pt(m, p) { const w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15]; return [(m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w, (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w, (m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]) / w, w]; },
};
const _hex = {};
function rgb(h) { // '#rrggbb' -> tuyến tính
  if (Array.isArray(h)) return h;
  if (_hex[h]) return _hex[h];
  let s = String(h).replace('#', ''); if (s.length === 3) s = [...s].map(c => c + c).join('');
  const n = parseInt(s, 16); if (Number.isNaN(n)) return [0.5, 0.5, 0.5];
  return _hex[h] = [n >> 16 & 255, n >> 8 & 255, n & 255].map(v => Math.pow(v / 255, 2.2));
}

const VS = `#version 300 es
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec2 aU;
uniform mat4 uM,uVP,uLVP; uniform vec3 uS; uniform vec2 uRep; uniform float uBox;
out vec3 vW,vN; out vec2 vU; out vec4 vL; out float vFace;
void main(){ vec4 w=uM*vec4(aP,1.); vW=w.xyz; vN=normalize(mat3(uM)*(aN/(uS*uS)));
 vU=aU; if(uRep.x>0.){ vec2 d=abs(aN.x)>.5?uS.zy:abs(aN.y)>.5?uS.xz:uS.xy; vU=aU*(uBox>.5?d:vec2(1.))/uRep; }
 vFace=aN.z; vL=uLVP*vec4(w.xyz+vN*.03,1.); gl_Position=uVP*w; }`;
const FS = `#version 300 es
precision highp float; precision highp sampler2DShadow;
in vec3 vW,vN; in vec2 vU; in vec4 vL; in float vFace; out vec4 o;
uniform vec3 uC,uSun,uL,uSky,uGnd,uEye,uFog; uniform float uFogD,uEm,uTexOn,uAO,uA; uniform sampler2D uT; uniform sampler2DShadow uSh;
float sh(){ vec3 p=vL.xyz/vL.w*.5+.5; if(p.x<0.||p.x>1.||p.y<0.||p.y>1.||p.z>1.) return 1.;
 float s=0.; for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++) s+=texture(uSh,vec3(p.xy+vec2(i,j)*.00062,p.z-.0012)); return s/25.; }
void main(){ vec3 n=normalize(vN); vec3 a=uC; float em=uEm;
 if(uTexOn>.5&&(uTexOn<1.5||vFace>.5)){ vec4 t=texture(uT,vU); a=mix(a,pow(t.rgb/max(t.a,.001),vec3(2.2)),t.a); }
 else if(uTexOn>1.5) em=0.;
 float d=max(dot(n,uL),0.)*sh();
 vec3 am=mix(uGnd,uSky,n.y*.5+.5); float ao=1.;
 if(uAO>.5&&abs(n.y)<.5) ao=mix(.72,1.,smoothstep(0.,.9,vW.y));
 vec3 c=a*(am*ao+uSun*d); c=mix(c,a*max(em,1.),step(.001,em)*min(1.,em));
 float f=1.-exp(-length(uEye-vW)*uFogD); c=mix(c,uFog,f*(1.-min(em,1.)*.6)); o=vec4(c,uA); }`;
const DFS = `#version 300 es
precision highp float; void main(){}`;
const SVS = `#version 300 es
layout(location=0) in vec3 aP; layout(location=2) in vec2 aU; uniform mat4 uVP; uniform vec3 uO,uX,uY; out vec2 vU; out vec3 vW;
void main(){ vU=aU; vW=uO+uX*aP.x+uY*aP.y; gl_Position=uVP*vec4(vW,1.); }`;
const SFS = `#version 300 es
precision highp float; in vec2 vU; in vec3 vW; out vec4 o; uniform sampler2D uT; uniform vec3 uK,uFog,uEye; uniform float uA,uFogD,uCut;
void main(){ vec4 t=texture(uT,vU); if(uCut>.5){ if(t.a<.5) discard; o=vec4(1); return; } if(t.a<.004) discard;
 vec3 c=pow(t.rgb/t.a,vec3(2.2))*uK; float f=1.-exp(-length(uEye-vW)*uFogD); c=mix(c,uFog,f*.8); o=vec4(c*t.a*uA,t.a*uA); }`;
const QVS = `#version 300 es
out vec2 u; void main(){ u=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(u*2.-1.,0,1); }`;
const BFS = `#version 300 es
precision highp float; in vec2 u; out vec4 o; uniform vec3 uTop,uBot; uniform vec2 uH; void main(){ float k=clamp((u.y-uH.x)/max(uH.y-uH.x,.001),0.,1.); o=vec4(mix(uBot,uTop,k),1); }`;
const GFS = `#version 300 es
precision highp float; in vec2 u; out vec4 o; uniform sampler2D uT; uniform vec2 uD; uniform float uTh;
void main(){ vec3 c=vec3(0); float w=0.; for(int i=-6;i<=6;i++){ float g=exp(-float(i*i)/14.); vec3 s=texture(uT,u+uD*float(i)).rgb; if(uTh>0.) s=max(s-uTh,0.); c+=min(s,vec3(4.))*g; w+=g; } o=vec4(c/w,1); }`;
const CFS = `#version 300 es
precision highp float; in vec2 u; out vec4 o; uniform sampler2D uT,uB,uO; uniform vec2 uDir; uniform vec3 uFl; uniform float uZoom,uFade,uVig,uSat,uAsp;
vec3 g(vec2 p){ p=abs(p); p=1.-abs(1.-p); return texture(uT,p).rgb; }
void main(){ vec3 c=vec3(0);
 if(abs(uDir.x)+abs(uDir.y)+abs(uZoom)>.0005){ for(int i=0;i<20;i++){ float k=float(i)/19.-.5; vec2 p=u+uDir*k; p=(p-.5)*(1.+uZoom*(k+.5))+.5; c+=g(p); } c/=20.; } else c=g(u);
 c+=texture(uB,u).rgb*.55; vec2 q=(u-.5)*vec2(max(uAsp,.8),1./max(min(uAsp,1.),.8)); c*=1.-uVig*smoothstep(.25,1.1,length(q)*1.25);
 c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,uSat); c=mix(c,uFl,uFade);
 vec3 h=max(c-.72,0.); c=min(c,.72)+.28*(h/(h+.28)); c=pow(c,vec3(1./2.2));
 vec4 t=texture(uO,vec2(u.x,1.-u.y)); c=c*(1.-t.a)+t.rgb; 
 float r=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453); o=vec4(c+(r-.5)/255.,1); }`;

class GL {
  constructor(canvas) {
    this.cv = canvas; this.W = canvas.width; this.H = canvas.height;
    const g = this.g = canvas.getContext('webgl2', { antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    if (!g) throw new Error('Khong co WebGL2');
    g.getExtension('EXT_color_buffer_float'); g.getExtension('OES_texture_float_linear'); this.aniso = g.getExtension('EXT_texture_filter_anisotropic');
    this.pM = this.prog(VS, FS); this.pD = this.prog(VS, DFS); this.pS = this.prog(SVS, SFS);
    this.pB = this.prog(QVS, BFS); this.pG = this.prog(QVS, GFS); this.pC = this.prog(QVS, CFS);
    this.geo = { box: this.mesh(...GL.box()), cyl: this.mesh(...GL.cyl(1)), cone: this.mesh(...GL.cyl(0)), taper: this.mesh(...GL.cyl(0.72)), sph: this.mesh(...GL.sph()), quad: this.mesh([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0], [0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], [0, 1, 1, 1, 1, 0, 0, 0], [0, 1, 2, 0, 2, 3]), prism: this.mesh(...GL.prism()) };
    this.tex = new Map(); this.white = this.mkTex(1); this.empty = g.createVertexArray();
    this.initFBO();
  }
  prog(v, f) {
    const g = this.g, p = g.createProgram();
    for (const [t, s] of [[g.VERTEX_SHADER, v], [g.FRAGMENT_SHADER, f]]) { const h = g.createShader(t); g.shaderSource(h, s); g.compileShader(h); if (!g.getShaderParameter(h, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(h)); g.attachShader(p, h); }
    g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(p));
    const u = {}; for (let i = 0; i < g.getProgramParameter(p, g.ACTIVE_UNIFORMS); i++) { const n = g.getActiveUniform(p, i).name; u[n] = g.getUniformLocation(p, n); }
    return { p, u };
  }
  mesh(P, N, U, I) {
    const g = this.g, a = g.createVertexArray(); g.bindVertexArray(a);
    [[P, 3], [N, 3], [U, 2]].forEach(([d, n], i) => { g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array(d), g.STATIC_DRAW); g.enableVertexAttribArray(i); g.vertexAttribPointer(i, n, g.FLOAT, false, 0, 0); });
    g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ELEMENT_ARRAY_BUFFER, new Uint16Array(I), g.STATIC_DRAW); g.bindVertexArray(null); return { a, n: I.length };
  }
  // các khối đơn vị: đáy ở y=0, cao 1, tâm x,z = 0
  static box() {
    const P = [], N = [], U = [], I = [];
    for (const [n, a, b] of [[[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [-1, 0, 0], [0, 1, 0]], [[1, 0, 0], [0, 0, -1], [0, 1, 0]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [[0, 1, 0], [1, 0, 0], [0, 0, -1]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]]]) {
      const k = P.length / 3; for (const [s, t] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { for (let i = 0; i < 3; i++) P.push((n[i] + a[i] * s + b[i] * t) / 2 + (i === 1 ? .5 : 0)); N.push(...n); U.push((s + 1) / 2, (1 - t) / 2); } I.push(k, k + 1, k + 2, k, k + 2, k + 3);
    } return [P, N, U, I];
  }
  static prism() { // mái nhà: tam giác mặt trước, kéo dài theo z
    const P = [], N = [], U = [], I = [], q = (v, n) => { const k = P.length / 3; v.forEach((p, i) => { P.push(...p); N.push(...n); U.push(i === 1 || i === 2 ? 1 : 0, i > 1 ? 0 : 1); }); for (let i = 2; i < v.length; i++) I.push(k, k + i - 1, k + i); };
    const a = .5, s = V.norm([1, .5, 0]);
    q([[-a, 0, a], [a, 0, a], [0, 1, a]], [0, 0, 1]); q([[a, 0, -a], [-a, 0, -a], [0, 1, -a]], [0, 0, -1]);
    q([[a, 0, a], [a, 0, -a], [0, 1, -a], [0, 1, a]], s); q([[-a, 0, -a], [-a, 0, a], [0, 1, a], [0, 1, -a]], [-s[0], s[1], 0]); return [P, N, U, I];
  }
  static cyl(top) {
    const P = [], N = [], U = [], I = [], n = 40;
    for (let i = 0; i <= n; i++) { const a = i / n * 2 * Math.PI, c = Math.sin(a), s = Math.cos(a), k = (1 - top) * .5, l = Math.hypot(1, k); P.push(c / 2, 0, s / 2, c / 2 * top, 1, s / 2 * top); N.push(c / l, k / l, s / l, c / l, k / l, s / l); U.push(i / n, 1, i / n, 0); if (i < n) { const b = i * 2; I.push(b, b + 2, b + 3, b, b + 3, b + 1); } }
    for (const [y, r, ny] of [[1, top, 1], [0, 1, -1]]) { if (!r) continue; const k = P.length / 3; P.push(0, y, 0); N.push(0, ny, 0); U.push(.5, .5); for (let i = 0; i <= n; i++) { const a = i / n * 2 * Math.PI; P.push(Math.sin(a) / 2 * r, y, Math.cos(a) / 2 * r); N.push(0, ny, 0); U.push(.5 + Math.sin(a) / 2, .5 + Math.cos(a) / 2); if (i < n) ny > 0 ? I.push(k, k + 1 + i, k + 2 + i) : I.push(k, k + 2 + i, k + 1 + i); } }
    return [P, N, U, I];
  }
  static sph() { const P = [], N = [], U = [], I = [], a = 28, b = 18; for (let j = 0; j <= b; j++) for (let i = 0; i <= a; i++) { const t = j / b * Math.PI, f = i / a * 2 * Math.PI, n = [Math.sin(t) * Math.sin(f), Math.cos(t), Math.sin(t) * Math.cos(f)]; P.push(n[0] / 2, n[1] / 2 + .5, n[2] / 2); N.push(...n); U.push(i / a, j / b); if (i < a && j < b) { const k = j * (a + 1) + i; I.push(k, k + a + 1, k + a + 2, k, k + a + 2, k + 1); } } return [P, N, U, I]; }
  mkTex() { const g = this.g, t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, 1, 1, 0, g.RGBA, g.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 0])); return t; }
  upload(t, src, mip, repeat) {
    const g = this.g; g.bindTexture(g.TEXTURE_2D, t); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, src);
    const w = repeat ? g.REPEAT : g.CLAMP_TO_EDGE; g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, w); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, w);
    g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MAG_FILTER, g.LINEAR); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, mip ? g.LINEAR_MIPMAP_LINEAR : g.LINEAR);
    if (mip) { g.generateMipmap(g.TEXTURE_2D); if (this.aniso) g.texParameterf(g.TEXTURE_2D, this.aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8); }
  }
  // texture tĩnh vẽ bằng canvas, nhớ theo khoá
  canvasTex(key, w, h, draw, repeat) {
    let e = this.tex.get(key); if (e) return e;
    if (this.tex.size > 400) { for (const [k, v] of this.tex) { this.g.deleteTexture(v); this.tex.delete(k); if (this.tex.size < 250) break; } }
    const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
    e = this.mkTex(); this.upload(e, c, true, repeat); this.tex.set(key, e); return e;
  }
  target(w, h, fmt) {
    const g = this.g, t = g.createTexture(), f = g.createFramebuffer(); g.bindTexture(g.TEXTURE_2D, t);
    g.texStorage2D(g.TEXTURE_2D, 1, fmt, w, h); for (const [p, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, p, v);
    g.bindFramebuffer(g.FRAMEBUFFER, f); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, t, 0); return { t, f, w, h };
  }
  initFBO() {
    const g = this.g, W = this.W, H = this.H;
    this.ms = g.createFramebuffer(); g.bindFramebuffer(g.FRAMEBUFFER, this.ms);
    for (const [a, f] of [[g.COLOR_ATTACHMENT0, g.RGBA16F], [g.DEPTH_ATTACHMENT, g.DEPTH_COMPONENT24]]) { const r = g.createRenderbuffer(); g.bindRenderbuffer(g.RENDERBUFFER, r); g.renderbufferStorageMultisample(g.RENDERBUFFER, 4, f, W, H); g.framebufferRenderbuffer(g.FRAMEBUFFER, a, g.RENDERBUFFER, r); }
    this.rt = this.target(W, H, g.RGBA16F); const bw = W >> 2, bh = H >> 2; this.b1 = this.target(bw, bh, g.RGBA16F); this.b2 = this.target(bw, bh, g.RGBA16F);
    this.SZ = 2048; this.sh = g.createTexture(); g.bindTexture(g.TEXTURE_2D, this.sh); g.texStorage2D(g.TEXTURE_2D, 1, g.DEPTH_COMPONENT24, this.SZ, this.SZ);
    for (const [p, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_COMPARE_MODE, g.COMPARE_REF_TO_TEXTURE], [g.TEXTURE_COMPARE_FUNC, g.LEQUAL], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, p, v);
    this.shF = g.createFramebuffer(); g.bindFramebuffer(g.FRAMEBUFFER, this.shF); g.framebufferTexture2D(g.FRAMEBUFFER, g.DEPTH_ATTACHMENT, g.TEXTURE_2D, this.sh, 0); g.drawBuffers([g.NONE]);
    this.ov = this.mkTex();
  }
  drawMesh(m, P) {
    const g = this.g, u = P.u, s = m.s; if (!s[0] || !s[1] || !s[2]) return; g.uniformMatrix4fv(u.uM, false, m.mat || (m.mat = M4.trs(m.p, m.r || [0, 0, 0], s))); if (u.uS) g.uniform3fv(u.uS, s.map(v => Math.max(1e-4, Math.abs(v))));
    if (u.uC) {
      g.uniform3fv(u.uC, rgb(m.c)); g.uniform1f(u.uEm, m.em || 0); g.uniform1f(u.uAO, m.ao === false ? 0 : 1); g.uniform1f(u.uA, 1);
      g.uniform1f(u.uTexOn, m.tex ? (m.front ? 2 : 1) : 0); g.uniform2fv(u.uRep, m.rep || [0, 0]); g.uniform1f(u.uBox, m.g === 'box' ? 1 : 0);
      if (m.tex) { g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, m.tex); }
    } const o = this.geo[m.g]; g.bindVertexArray(o.a); g.drawElements(g.TRIANGLES, o.n, g.UNSIGNED_SHORT, 0);
  }
  // f: {eye,at,fov,roll,meshes,sprites,light,post,overlay}
  frame(f) {
    const g = this.g, L = f.light, W = this.W, H = this.H, dir = V.norm(L.dir);
    const c = f.focus, R = f.shadowR || 9, lv = M4.look(V.add(c, V.mul(dir, 25)), c), lvp = M4.mul(M4.ortho(R, 1, 60), lv);
    const vp = M4.mul(M4.persp(f.fov, W / H, .08, 260), M4.look(f.eye, f.at, f.roll || 0));
    g.enable(g.DEPTH_TEST); g.disable(g.BLEND); g.disable(g.CULL_FACE); g.depthMask(true);
    // 1. bóng đổ
    g.bindFramebuffer(g.FRAMEBUFFER, this.shF); g.viewport(0, 0, this.SZ, this.SZ); g.clear(g.DEPTH_BUFFER_BIT);
    g.useProgram(this.pD.p); g.uniformMatrix4fv(this.pD.u.uVP, false, lvp);
    for (const m of f.meshes) if (m.cast !== false && !(m.em > .5)) this.drawMesh(m, this.pD);
    const S = this.pS; g.useProgram(S.p); g.uniformMatrix4fv(S.u.uVP, false, lvp); g.uniform1f(S.u.uCut, 1); g.activeTexture(g.TEXTURE0);
    const lx = V.norm(V.cross([0, 1, 0], dir)), q = this.geo.quad; g.bindVertexArray(q.a);
    for (const s of f.sprites) if (s.cast) { g.bindTexture(g.TEXTURE_2D, s.tex); g.uniform3fv(S.u.uO, s.p); g.uniform3fv(S.u.uX, V.mul(lx, s.w * (s.flip ? -1 : 1))); g.uniform3fv(S.u.uY, [0, s.h, 0]); g.drawElements(g.TRIANGLES, q.n, g.UNSIGNED_SHORT, 0); }
    // 2. cảnh chính
    g.bindFramebuffer(g.FRAMEBUFFER, this.ms); g.viewport(0, 0, W, H); g.clear(g.DEPTH_BUFFER_BIT | g.COLOR_BUFFER_BIT);
    g.disable(g.DEPTH_TEST); g.depthMask(false); g.useProgram(this.pB.p); g.bindVertexArray(this.empty); g.uniform3fv(this.pB.u.uTop, rgb(L.top)); g.uniform3fv(this.pB.u.uBot, rgb(L.bot));
    const hz = M4.pt(vp, [f.eye[0] + (f.at[0] - f.eye[0]) * 40, 0, f.eye[2] + (f.at[2] - f.eye[2]) * 40])[1] * .5 + .5; g.uniform2f(this.pB.u.uH, hz, hz + .75); g.drawArrays(g.TRIANGLES, 0, 3);
    g.enable(g.DEPTH_TEST); g.depthMask(true); const P = this.pM, u = P.u; g.useProgram(P.p);
    g.uniformMatrix4fv(u.uVP, false, vp); g.uniformMatrix4fv(u.uLVP, false, lvp); g.uniform3fv(u.uSun, L.sun); g.uniform3fv(u.uL, dir); g.uniform3fv(u.uSky, L.sky); g.uniform3fv(u.uGnd, L.gnd); g.uniform3fv(u.uEye, f.eye); g.uniform3fv(u.uFog, rgb(L.fog)); g.uniform1f(u.uFogD, L.fogD);
    g.uniform1i(u.uT, 0); g.uniform1i(u.uSh, 1); g.activeTexture(g.TEXTURE1); g.bindTexture(g.TEXTURE_2D, this.sh);
    for (const m of f.meshes) this.drawMesh(m, P);
    g.useProgram(S.p); g.uniformMatrix4fv(S.u.uVP, false, vp); g.uniform1f(S.u.uCut, 0); g.uniform3fv(S.u.uFog, rgb(L.fog)); g.uniform1f(S.u.uFogD, L.fogD); g.uniform3fv(S.u.uEye, f.eye); g.activeTexture(g.TEXTURE0);
    g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA); g.depthMask(false); g.bindVertexArray(q.a);
    const fw = V.norm(V.sub(f.at, f.eye)), pitch = fw[1];
    const list = f.sprites.map(s => ({ s, d: V.dot(V.sub(s.p, f.eye), fw) - (s.bias || 0) })).filter(e => e.d > .1).sort((a, b) => b.d - a.d);
    for (const { s } of list) {
      const to = V.sub(f.eye, s.p), yaw = s.yaw != null ? s.yaw * Math.PI / 180 : Math.atan2(to[0], to[2]); let x = [Math.cos(yaw), 0, -Math.sin(yaw)], y = [0, 1, 0];
      const n = [Math.sin(yaw), 0, Math.cos(yaw)]; if (s.yaw == null && !s.flat) { const k = -pitch * .55; y = V.norm([-n[0] * -k * -1, 1, -n[2] * -k * -1].map((v, i) => i === 1 ? 1 : -n[i] * k)); }
      if (s.flat) { x = [1, 0, 0]; y = [0, 0, -1]; } if (s.rot) { const a = s.rot * Math.PI / 180, k = Math.cos(a), w = Math.sin(a), nx = V.add(V.mul(x, k), V.mul(y, w)); y = V.add(V.mul(y, k), V.mul(x, -w)); x = nx; }
      const o = s.pivot ? V.add(s.p, V.mul(y, -s.h * s.pivot)) : s.p;
      g.bindTexture(g.TEXTURE_2D, s.tex); g.uniform3fv(S.u.uO, o); g.uniform3fv(S.u.uX, V.mul(x, s.w * (s.flip ? -1 : 1))); g.uniform3fv(S.u.uY, V.mul(y, s.h)); g.uniform3fv(S.u.uK, s.k || L.char); g.uniform1f(S.u.uA, s.a == null ? 1 : s.a); g.drawElements(g.TRIANGLES, q.n, g.UNSIGNED_SHORT, 0);
    }
    g.depthMask(true); g.disable(g.BLEND); g.disable(g.DEPTH_TEST);
    g.bindFramebuffer(g.READ_FRAMEBUFFER, this.ms); g.bindFramebuffer(g.DRAW_FRAMEBUFFER, this.rt.f); g.blitFramebuffer(0, 0, W, H, 0, 0, W, H, g.COLOR_BUFFER_BIT, g.NEAREST);
    // 3. bloom + hậu kỳ
    g.bindVertexArray(this.empty); const G = this.pG; g.useProgram(G.p); g.uniform1i(G.u.uT, 0); g.viewport(0, 0, this.b1.w, this.b1.h);
    const pass = (dst, src, dx, dy, th) => { g.bindFramebuffer(g.FRAMEBUFFER, dst.f); g.bindTexture(g.TEXTURE_2D, src.t); g.uniform2f(G.u.uD, dx, dy); g.uniform1f(G.u.uTh, th); g.drawArrays(g.TRIANGLES, 0, 3); };
    const k = 1.6 / this.b1.w, l = 1.6 / this.b1.h; pass(this.b1, this.rt, k, 0, .8); pass(this.b2, this.b1, 0, l, 0); pass(this.b1, this.b2, k * 3, 0, 0); pass(this.b2, this.b1, 0, l * 3, 0);
    const o = f.post || {}, C = this.pC; g.bindFramebuffer(g.FRAMEBUFFER, null); g.viewport(0, 0, W, H); g.useProgram(C.p);
    [[this.rt.t, C.u.uT], [this.b2.t, C.u.uB], [this.ov, C.u.uO]].forEach(([t, n], i) => { g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, t); g.uniform1i(n, i); });
    g.uniform2fv(C.u.uDir, o.dir || [0, 0]); g.uniform1f(C.u.uZoom, o.zoom || 0); g.uniform1f(C.u.uFade, o.fade || 0); g.uniform3fv(C.u.uFl, o.fcol || [0, 0, 0]); g.uniform1f(C.u.uVig, o.vig == null ? .34 : o.vig); g.uniform1f(C.u.uSat, o.sat == null ? 1.05 : o.sat); g.uniform1f(C.u.uAsp, W / H); g.drawArrays(g.TRIANGLES, 0, 3); g.activeTexture(g.TEXTURE0);
  }
}
