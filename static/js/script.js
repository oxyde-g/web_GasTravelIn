(function () {
  const passwordInput = document.getElementById('password');
  const toggleBtn = document.getElementById('togglePassword');
  const loginForm = document.getElementById('loginForm');
  const errorEl = document.getElementById('loginError');
  const submitBtn = loginForm ? loginForm.querySelector('button[type="submit"]') : null;
  const UI = window.GasUI;

  function showError(message) {
    if (!errorEl) return;
    errorEl.textContent = message;
    errorEl.hidden = false;
  }

  function hideError() {
    if (!errorEl) return;
    errorEl.textContent = '';
    errorEl.hidden = true;
  }

  // tombol lihat dan tutup password
  if (toggleBtn && passwordInput) {
    toggleBtn.addEventListener('click', () => {
      const isPassword = passwordInput.type === 'password';
      passwordInput.type = isPassword ? 'text' : 'password';
      toggleBtn.textContent = isPassword ? 'Tutup' : 'Lihat';
    });
  }

  if (!loginForm) return;

  loginForm.addEventListener('input', hideError);

  // saat tombol masuk diklik
  loginForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    hideError();

    const email = document.getElementById('email').value.trim().toLowerCase();
    const password = passwordInput ? passwordInput.value : '';
    const rememberEl = document.getElementById('remember');
    const remember = rememberEl ? rememberEl.checked : false;

    if (!email || !password) {
      showError('Email/username dan password wajib diisi.');
      return;
    }

    if (UI) UI.setButtonLoading(submitBtn, true, 'Memproses...');

    try {
      const response = await fetch('/api/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email,
          password,
          remember,
        }),
      });

      const data = await response.json().catch(() => ({}));

      if (response.ok) {
        window.location.href = data.redirect_url; // Masuk /dashboard atau /admin/dashboard
        return;
      }

      showError(data.message || data.error || 'Email/username atau password salah.');
    } catch (err) {
      showError('Tidak dapat terhubung ke server. Periksa koneksi lalu coba lagi.');
    } finally {
      if (UI) UI.setButtonLoading(submitBtn, false);
    }
  });
})();
