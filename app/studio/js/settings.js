/* VideoMMO Studio — settings dialog (models, API keys). */
(function () {
  'use strict';
  const App = window.App;
  const { h, toast, modal, field } = App.ui;
  const api = App.api;

  App.openSettings = () => {
    const s = App.state.settings || {};
    const inp = (key, ph, type) => h('input', { class: 'input', type: type || 'text', value: s[key] || '', placeholder: ph || '', dataset: { key }, autocomplete: 'off', spellcheck: false });
    const dev = h('select', { class: 'select', dataset: { key: 'omnivoice_device' } },
      [['auto', 'Tự động (GPU nếu ≥ 6 GB)'], ['cuda', 'GPU (CUDA)'], ['cpu', 'CPU (chậm)']].map(([v, l]) => h('option', { value: v, selected: s.omnivoice_device === v }, l)));

    const sw = (key, label, sub) => { const t = App.ui.toggle(label, s[key] !== false, () => {}, sub); t.input.dataset.key = key; return t; };
    const testOut = h('span', { class: 'hint', style: 'margin:0' });
    const testBtn = h('button', { class: 'btn sm', onclick: async () => {
      testBtn.disabled = true;
      testOut.textContent = 'Đang lưu và gọi thử…';
      try {
        Object.assign(App.state.settings, await api.post('/api/settings', collect()));
        const r = await api.post('/api/settings/test-llm');
        testOut.textContent = r.ok ? `Kết nối tốt · ${r.model} · ${r.ms} ms` : 'Lỗi: ' + r.error;
        testOut.style.color = r.ok ? 'var(--green)' : 'var(--red)';
      } catch (e) { testOut.textContent = 'Lỗi: ' + e.message; testOut.style.color = 'var(--red)'; }
      testBtn.disabled = false;
    } }, App.ui.icon('link', 15), 'Kiểm tra kết nối');

    const body = h('div', { class: 'settings-grid' },
      h('div', { class: 'settings-sec' }, h('div', { class: 'section-title' }, App.ui.icon('sparkle', 15), 'AI phân tích truyện')),
      field('API key', inp('llm_api_key', 'Chưa nhập', 'password')),
      field('Model', inp('llm_model', 'deepseek-v4.1-flash')),
      h('div', { class: 'full' }, field('Base URL', inp('llm_base_url', 'https://opencode.ai/inference/go/openai/v1'), 'Bất kỳ dịch vụ chat nào tương thích OpenAI.')),
      sw('llm_auto', 'Tự chạy sau khi phân tích video', 'Tóm tắt truyện, sửa lỗi lời kể, viết mô tả cảnh'),
      sw('llm_vision', 'Cho AI xem khung hình', 'Mô tả cảnh sát hình hơn, tốn thêm token'),
      h('div', { class: 'full' }, field('Model dịch (Thái / Anh)', inp('tr_model', 'để trống = dùng model ở trên (DeepSeek)'), 'Dịch lời kể, tên nhân vật, chương và bộ đăng YouTube. Dùng cùng API key và Base URL.')),
      h('div', { class: 'full row' }, testBtn, testOut),

      h('div', { class: 'settings-sec' }, h('div', { class: 'section-title' }, App.ui.icon('mic', 15), 'Giọng đọc OmniVoice')),
      field('Model', inp('omnivoice_model', 'k2-fsa/OmniVoice'), 'Có thể đổi sang bản fine-tune tiếng Việt.'),
      field('Thiết bị chạy', dev),
      h('div', { class: 'full' }, field('OmniVoice URL (máy GPU / Colab)', inp('omnivoice_url', 'https://xxxx.trycloudflare.com'),
        'Để trống = chạy ngay trên máy này. Điền URL của omnivoice_server.py nếu bạn chạy trên máy có GPU.')),

      h('div', { class: 'settings-sec' }, h('div', { class: 'section-title' }, App.ui.icon('brush', 15), 'Vẽ lại hình bằng AI')),
      field('Gemini API key', inp('gemini_api_key', 'Chưa nhập', 'password')),
      field('Gemini model', inp('gemini_model', 'gemini-2.5-flash-image')),
      field('OpenAI API key', inp('openai_api_key', 'Chưa nhập', 'password')),
      field('OpenAI model', inp('openai_model', 'gpt-image-1')),
      h('div', { class: 'full' }, field('OpenAI base URL', inp('openai_base_url', 'https://api.openai.com/v1'), 'Dùng được với dịch vụ tương thích OpenAI.')),

      h('div', { class: 'settings-sec' }, h('div', { class: 'section-title' }, App.ui.icon('subtitle', 15), 'Nhận dạng giọng nói')),
      h('div', { class: 'full' }, field('Whisper model', inp('whisper_model', 'openai/whisper-large-v3-turbo'), 'Chỉ dùng khi video không có phụ đề.')),
      h('div', { class: 'full hint' }, 'API key được lưu trong settings.json trên máy bạn và chỉ gửi tới nhà cung cấp tương ứng khi phân tích hoặc vẽ hình. ',
        h('a', { href: '/classic/', target: '_blank', rel: 'noopener' }, 'Mở giao diện cũ')));

    function collect() {
      const patch = {};
      body.querySelectorAll('[data-key]').forEach((el) => { patch[el.dataset.key] = el.type === 'checkbox' ? el.checked : el.value.trim(); });
      return patch;
    }

    modal({
      title: 'Cài đặt',
      size: 'wide',
      body,
      actions: [
        { label: 'Đóng', class: 'ghost' },
        {
          label: 'Lưu cài đặt', class: 'primary', icon: 'check',
          onClick: async (close) => {
            try {
              const pub = await api.post('/api/settings', collect());
              Object.assign(App.state.settings, pub);
              toast('Đã lưu cài đặt', 'ok');
              App.emit('settings', App.state.settings);
              close();
            } catch (e) {
              toast(e.message, 'err');
            }
          },
        },
      ],
    });
  };
})();
