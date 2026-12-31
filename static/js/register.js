(function () {
  const passwordInput = document.getElementById('password');
  const confirmInput = document.getElementById('confirmPassword');
  const whatsappInput = document.getElementById('whatsapp');
  const toggleBtn = document.getElementById('togglePassword');
  const toggleConfirmBtn = document.getElementById('toggleConfirmPassword');
  const registerForm = document.getElementById('registerForm');
  const errorEl = document.getElementById('registerError');
  const submitBtn = registerForm ? registerForm.querySelector('button[type="submit"]') : null;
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

  // tombol lihat dan tutup password utama
  if (toggleBtn && passwordInput) {
    toggleBtn.addEventListener('click', () => {
      const isPassword = passwordInput.type === 'password';
      passwordInput.type = isPassword ? 'text' : 'password';
      toggleBtn.textContent = isPassword ? 'Tutup' : 'Lihat';
    });
  }

  // tombol lihat dan tutup konfirmasi password
  if (toggleConfirmBtn && confirmInput) {
    toggleConfirmBtn.addEventListener('click', () => {
      const isPassword = confirmInput.type === 'password';
      confirmInput.type = isPassword ? 'text' : 'password';
      toggleConfirmBtn.textContent = isPassword ? 'Tutup' : 'Lihat';
    });
  }

  // Nomor WhatsApp hanya boleh angka (maksimal 15 digit).
  if (whatsappInput) {
    whatsappInput.addEventListener('input', () => {
      const digits = whatsappInput.value.replace(/\D+/g, '').slice(0, 15);
      if (whatsappInput.value !== digits) whatsappInput.value = digits;
    });
  }

  if (!registerForm) return;

  registerForm.addEventListener('input', hideError);

  // saat tombol daftar diklik
  registerForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    hideError();

    const nama = document.getElementById('nama').value.trim();
    const email = document.getElementById('email').value.trim().toLowerCase();
    const whatsapp = whatsappInput ? whatsappInput.value.trim() : '';
    const password = passwordInput ? passwordInput.value : '';
    const confirmPassword = confirmInput ? confirmInput.value : '';
    const agreeTermsEl = document.getElementById('agreeTerms');
    const agreeTerms = agreeTermsEl ? agreeTermsEl.checked : false;

    if (!nama || !email || !whatsapp || !password || !confirmPassword) {
      showError('Semua kolom wajib diisi.');
      return;
    }

    if (!/^\d{9,15}$/.test(whatsapp)) {
      showError('Nomor WhatsApp hanya boleh berisi angka (9-15 digit).');
      return;
    }

    // pastikan kedua pw (password) sama persis
    if (password !== confirmPassword) {
      showError('Password dan Konfirmasi Password tidak sama.');
      return;
    }

    if (!agreeTerms) {
      showError('Kamu wajib menyetujui syarat & ketentuan.');
      return;
    }

    if (UI) UI.setButtonLoading(submitBtn, true, 'Mendaftar...');

    try {
      const response = await fetch('/api/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          nama,
          email,
          whatsapp,
          password,
          confirm_password: confirmPassword,
          agree_terms: agreeTerms,
        }),
      });

      const data = await response.json().catch(() => ({}));

      if (response.ok) {
        window.location.href = data.redirect_url; // Langsung masuk ke /dashboard
        return;
      }

      showError(data.message || data.error || 'Registrasi gagal. Silakan coba lagi.');
    } catch (err) {
      showError('Tidak dapat terhubung ke server. Periksa koneksi lalu coba lagi.');
    } finally {
      if (UI) UI.setButtonLoading(submitBtn, false);
    }
  });
})();
