# Frontend Registrasi Akun — GasTravelIn (HTML, CSS, JavaScript)

> ⚠️ **Versi lama.** Kontrak final & langkah belajar manual ada di [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md).

**Bagian:** Frontend | **Fase:** 1 (Auth — Registrasi) | **Target:** 27 Desember 2026 | **Tenggat Akhir Proyek:** 31 Desember 2026  
**Pasangan Backend:** [`../backend/02_register.md`](../backend/02_register.md) | **Panduan Utama:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md)

## 0. Peta Fase & Checklist Fix File Asli Kamu (WAJIB)

| Fase | Scope Frontend | Target | Status |
| :--- | :--- | :--- | :--- |
| **Fase 1** | **Registrasi (`register.html`, `style.css`, `register.js`)** — dokumen ini | **27 Des 2026** | Perlu fix minor HTML |
| **Fase 1** | Login (`index.html`, `style.css`, `script.js`) | 27 Des 2026 | Lihat `01_login.md` |
| **Fase 2** | Homepage & Detail Paket | 27 Des 2026 | Lihat `03_homepage.md` & `04_detail_paket.md` |
| **Fase 3–4** | Booking, Lacak Reservasi & Admin Panel | 28–29 Des 2026 | Menyusul |
| **Final** | Integrasi Penuh & Demo | **30–31 Des 2026** | **Tenggat Akhir** |

### Bug Minor yang Wajib Diperbaiki dari File `register.html` & `register.js` Kamu
- [ ] **`register.html`**: Perbaiki typo class `inpu-row` → **`input-row`**.
- [ ] **`register.html`**: Hapus atribut nyasar `submit"` di `<button type="submit" submit" class="btn-submit">` menjadi **`<button type="submit" class="btn-submit">`**.
- [ ] **`register.html`**: Ganti judul `Daftar Akun NusaTrip` → **`Daftar Akun GasTravelIn`** agar seragam.
- [ ] **`register.js`**: **Sudah 100% siap terhubung ke backend** (ID sudah cocok dan sudah memakai `fetch('/api/register', { method: 'POST', ... })`).

## Struktur Folder Tetap 100% Sama (Tidak Berubah)

* Tidak ada folder baru.

* `templates/login.html` → cukup tambah 1 link *"Daftar sekarang"* di bawah tombol **Masuk**.

* `templates/register.html` → 1 file HTML di folder `templates/` yang sudah ada.

* `static/css/style.css` → pakai file CSS Login yang sama (tambah \~10 baris untuk baris 2 kolom Email & No. WhatsApp + background Bromo).

* `static/js/register.js` → 1 file JS di folder `static/js/` yang sudah ada.

* `app.py` → tambah route `GET /register` dan `POST /api/register`.

## 1. Tambahan di `templates/login.html`

Letakkan tepat di bawah tombol `<button type="submit" class="btn-submit">Masuk</button>` di dalam `</form>`:

```
<p class="auth-switch">
  Belum punya akun? <a href="/register">Daftar sekarang</a>
</p>

```

## 2. Tambahan Kecil di `static/css/style.css`

Tambahkan baris berikut di bagian paling bawah `static/css/style.css` (tidak mengganggu tampilan halaman Login):

```
/* Background panel kiri khusus halaman Register (pakai foto Bromo) */
.left-panel.register-bg {
  background-image: url('../img/bromo.jpg');
}

/* Baris 2 kolom sejajar untuk Email & No. WhatsApp */
.input-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

/* Checkbox syarat & ketentuan */
.terms-check {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12.5px;
  color: #4b5563;
  margin: 4px 0 18px;
  cursor: pointer;
}

.terms-check input[type="checkbox"] {
  width: 15px;
  height: 15px;
  accent-color: #2563eb;
  cursor: pointer;
}

/* Link pindah halaman Login <-> Register */
.auth-switch {
  margin-top: 16px;
  text-align: center;
  font-size: 13px;
  color: #6b7280;
}

.auth-switch a {
  color: #0d7367;
  font-weight: 600;
  text-decoration: none;
}

.auth-switch a:hover {
  text-decoration: underline;
}

@media (max-width: 520px) {
  .input-row {
    grid-template-columns: 1fr;
  }
}

```

## 3. Frontend: `templates/register.html`

```
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Daftar Akun — NusaTrip</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}" />
</head>
<body>

  <main class="login-container">

    <!-- Panel Kiri: Foto Bromo & Branding -->
    <section class="left-panel register-bg">
      <div class="overlay">
        <div class="brand-content">
          <div class="brand-header">
            <div class="logo-box">N</div>
            <h1 class="brand-name">NusaTrip</h1>
          </div>
          <p class="brand-tagline">
            Buat akun baru untuk memesan paket wisata Nusantara dengan mudah dan memantau status perjalananmu.
          </p>
        </div>
      </div>
    </section>

    <!-- Panel Kanan: Form Daftar Akun -->
    <section class="right-panel">
      <div class="form-wrapper">

        <div class="info-banner">
          Buat akun baru untuk mulai memesan paket wisata.
        </div>

        <h2 class="form-title">Daftar Akun NusaTrip</h2>

        <form id="registerForm">

          <!-- Nama Lengkap -->
          <div class="input-group">
            <label for="nama">Nama Lengkap</label>
            <input
              type="text"
              id="nama"
              name="nama"
              placeholder="Contoh: Rizky Pratama"
              required
            />
          </div>

          <!-- Email & No. WhatsApp (Sejajar 2 Kolom) -->
          <div class="input-row">
            <div class="input-group">
              <label for="email">Email</label>
              <input
                type="email"
                id="email"
                name="email"
                placeholder="nama@email.com"
                required
              />
            </div>

            <div class="input-group">
              <label for="whatsapp">No. WhatsApp</label>
              <input
                type="tel"
                id="whatsapp"
                name="whatsapp"
                placeholder="0812-xxxx-xxxx"
                required
              />
            </div>
          </div>

          <!-- Password + Tombol Lihat -->
          <div class="input-group">
            <label for="password">Password</label>
            <div class="password-box">
              <input
                type="password"
                id="password"
                name="password"
                placeholder="Minimal 4 karakter"
                minlength="4"
                required
              />
              <button type="button" id="togglePassword" class="toggle-btn">Lihat</button>
            </div>
          </div>

          <!-- Konfirmasi Password -->
          <div class="input-group">
            <label for="confirmPassword">Konfirmasi Password</label>
            <input
              type="password"
              id="confirmPassword"
              name="confirmPassword"
              placeholder="Ulangi password"
              minlength="4"
              required
            />
          </div>

          <!-- Syarat & Ketentuan -->
          <label class="terms-check">
            <input type="checkbox" id="agreeTerms" checked required />
            <span>Saya menyetujui syarat & ketentuan layanan NusaTrip.</span>
          </label>

          <button type="submit" class="btn-submit">Daftar Sekarang</button>
        </form>

        <p class="auth-switch">
          Sudah punya akun? <a href="/login">Masuk di sini</a>
        </p>

      </div>
    </section>

  </main>

  <script src="{{ url_for('static', filename='js/register.js') }}"></script>
</body>
</html>

```

## 4. JavaScript: `static/js/register.js`

```
const passwordInput = document.getElementById('password');
const confirmInput = document.getElementById('confirmPassword');
const toggleBtn = document.getElementById('togglePassword');
const registerForm = document.getElementById('registerForm');

// 1. Toggle Lihat / Tutup password
toggleBtn.addEventListener('click', () => {
  const isPassword = passwordInput.type === 'password';
  passwordInput.type = isPassword ? 'text' : 'password';
  toggleBtn.textContent = isPassword ? 'Tutup' : 'Lihat';
});

// 2. Validasi & kirim pendaftaran ke Flask
registerForm.addEventListener('submit', async (event) => {
  event.preventDefault();

  const nama = document.getElementById('nama').value.trim();
  const email = document.getElementById('email').value.trim().toLowerCase();
  const whatsapp = document.getElementById('whatsapp').value.trim();
  const password = passwordInput.value;
  const confirmPassword = confirmInput.value;
  const agreeTerms = document.getElementById('agreeTerms').checked;

  // Cek kecocokan password sebelum dikirim ke server
  if (password !== confirmPassword) {
    alert('Password dan Konfirmasi Password tidak sama.');
    return;
  }

  if (!agreeTerms) {
    alert('Kamu wajib menyetujui syarat & ketentuan terlebih dahulu.');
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
      window.location.href = data.redirect_url; // Masuk otomatis ke /dashboard
    } else {
      alert(data.message || 'Registrasi gagal.');
    }
  } catch (err) {
    alert('Tidak dapat terhubung ke server Python.');
  }
});

```


## 5. Checklist Pengujian Frontend Registrasi

- [ ] Link **Daftar di sini** pada halaman login berhasil membuka `/register`.
- [ ] Form menampilkan pesan error saat field kosong, password < 6 karakter, atau konfirmasi password tidak sama.
- [ ] Tombol **Daftar Sekarang** menampilkan state loading lalu redirect ke halaman login setelah respons sukses `201`.
- [ ] Tampilan tetap rapi di layar laptop maupun HP (responsive).
- [ ] Semua pengujian submit `POST /api/register` dijalankan lewat server Flask **`http://127.0.0.1:5000/register`**, bukan Live Server.
