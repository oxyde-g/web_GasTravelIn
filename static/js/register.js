const passwordInput = document.getElementById('password');
const confirmInput = document.getElementById('confirmPassword');
const toggleBtn = document.getElementById('togglePassword');
const toggleConfirmBtn = document.getElementById('toggleConfirmPassword');
const registerForm = document.getElementById('registerForm');

// tombol lihat dan tutup password 
toggleBtn.addEventListener('click', () => {
  const isPassword = passwordInput.type === 'password';
  passwordInput.type = isPassword ? 'text' : 'password';
  toggleBtn.textContent = isPassword ? 'Tutup' : 'Lihat';
});

// tombol lihat dan tutup konfirmasi password
toggleConfirmBtn.addEventListener('click', () => {
  const isPassword = confirmInput.type === 'password';
  confirmInput.type = isPassword ? 'text' : 'password';
  toggleConfirmBtn.textContent = isPassword ? 'Tutup' : 'Lihat';
});

// saat tombol daftar diklik 
registerForm.addEventListener('submit', async (event) => {
  event.preventDefault();

  const nama = document.getElementById('nama').value.trim();
  const email = document.getElementById('email').value.trim().toLowerCase();
  const whatsapp = document.getElementById('whatsapp').value.trim();
  const password = passwordInput.value;
  const confirmPassword = confirmInput.value;
  const agreeTerms = document.getElementById('agreeTerms').checked;

  // pastikan kedua pw(password) sama persis
  if (password !== confirmPassword) {
    alert('Password dan Konfirmasi Password tidak sama.');
    return;
  }

  if (!agreeTerms) {
    alert('Kamu wajib menyetujui syarat & ketentuan.');
    return;
  }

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

    const data = await response.json();

    if (response.ok) {
      window.location.href = data.redirect_url; // Langsung masuk ke /dashboard
    } else {
      alert(data.message || 'Registrasi gagal.');
    }
  } catch (err) {
    alert('Tidak dapat terhubung ke server Python.');
  }
});



