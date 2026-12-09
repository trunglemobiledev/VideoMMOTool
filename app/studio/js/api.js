/* VideoMMO Studio — thin wrapper over the FastAPI backend. */
(function () {
  'use strict';
  const App = (window.App = window.App || {});

  async function req(method, path, body, isForm) {
    const opt = { method, headers: {} };
    if (body !== undefined) {
      if (isForm) opt.body = body;
      else { opt.headers['Content-Type'] = 'application/json'; opt.body = JSON.stringify(body); }
    }
    let res;
    try {
      res = await fetch(path, opt);
    } catch (e) {
      throw new Error('Không kết nối được máy chủ. Hãy kiểm tra cửa sổ chạy VideoMMO Studio.');
    }
    let data = null;
    const text = await res.text();
    try { data = text ? JSON.parse(text) : null; } catch (e) { data = text; }
    if (!res.ok) {
      const d = data && data.detail;
      const msg = typeof d === 'string' ? d : Array.isArray(d) ? d.map((x) => x.msg).join('; ') : `Lỗi ${res.status}`;
      const err = new Error(msg);
      err.status = res.status;
      throw err;
    }
    return data;
  }

  const J = (jid) => '/api/jobs/' + encodeURIComponent(jid);

  App.api = {
    get: (p) => req('GET', p),
    post: (p, b) => req('POST', p, b === undefined ? {} : b),
    del: (p) => req('DELETE', p),
    upload(p, file, fields) {
      const fd = new FormData();
      fd.append('file', file);
      for (const k in fields || {}) fd.append(k, fields[k]);
      return req('POST', p, fd, true);
    },
    J,
    /** URL of a file inside the project's workspace folder (cache-busted). */
    ws(jid, rel, v) {
      if (!rel) return '';
      return '/ws/' + encodeURIComponent(jid) + '/' + rel.split('/').map(encodeURIComponent).join('/') + (v != null ? '?v=' + v : '');
    },
  };
})();
