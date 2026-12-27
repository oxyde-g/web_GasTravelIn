const passwordInput = document.getElementById('password');
const toggleBtn = document.getElementById('togglePassword');
const loginForm = document.getElementById('loginForm');

// tombol lihat dan tutup password
toggleBtn.addEventListener('click', () => {
  const isPassword = passwordInput.type === 'password';
  passwordInput.type = isPassword ? 'text' : 'password';
  toggleBtn.textContent = isPassword ? 'Tutup' : 'Lihat';
});

// saat tombol masuk diklik
loginForm.addEventListener('submit', async (event) => {
  event.preventDefault();

  const email = document.getElementById('email').value.trim().toLowerCase();
  const password = passwordInput.value;
  const remember = document.getElementById('remember').checked;

  if (!email || !password) {
    alert('Email/username dan password wajib diisi.');
    return;
  }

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

    const data = await response.json();

    if (response.ok) {
      window.location.href = data.redirect_url; // Masuk /dashboard atau /admin/dashboard
    } else {
      alert(data.message || 'Email/username atau password salah.');
    }
  } catch (err) {
    alert('Tidak dapat terhubung ke server Python.');
  }
});