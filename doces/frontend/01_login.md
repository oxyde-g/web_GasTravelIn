# Frontend Login — GasTravelIn (HTML, CSS, JavaScript)

> ⚠️ **Versi lama.** Kontrak final & langkah belajar manual ada di [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md).

**Bagian:** Frontend | **Fase:** 1 (Auth — Login) | **Target:** 27 Desember 2026 | **Tenggat Akhir Proyek:** 31 Desember 2026  
**Pasangan Backend:** [`../backend/01_login.md`](../backend/01_login.md) | **Panduan Utama:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md)

## 0. Peta Fase & Checklist Fix File Asli Kamu (WAJIB)

| Fase | Scope Frontend | Target | Status |
| :--- | :--- | :--- | :--- |
| **Fase 1** | **Login (`index.html`, `style.css`, `script.js`)** — dokumen ini | **27 Des 2026** | Perlu fix bug kritis |
| **Fase 1** | Registrasi (`register.html`, `register.js`) | 27 Des 2026 | Lihat `02_register.md` |
| **Fase 2** | Homepage & Detail Paket | 27 Des 2026 | Lihat `03_homepage.md` & `04_detail_paket.md` |
| **Fase 3** | Form Pemesanan & Lacak Reservasi | 28 Des 2026 | Belum dimulai |
| **Fase 4** | Admin Panel | 29 Des 2026 | Belum dimulai |
| **Final** | Integrasi Penuh & Demo | **30–31 Des 2026** | **Tenggat Akhir** |

### Bug Kritis yang Wajib Diperbaiki dari File `index.html`, `style.css`, `script.js` Kamu
- [ ] **`script.js`**: Ganti `.ariaValue.trim()` menjadi **`.value.trim()`**.
- [ ] **`script.js`**: Ganti `.Checked` (huruf besar) menjadi **`.checked`** (huruf kecil).
- [ ] **`script.js`**: Ganti tanda kutip tunggal `'...${email}'` menjadi **backtick** `` `...${email}` ``.
- [ ] **`script.js`**: Ganti logika simulasi dengan `fetch('/api/login', { method: 'POST', ... })` agar benar-benar terhubung ke backend Flask.
- [ ] **`index.html`**: Perbaiki typo class `brend-header` → **`brand-header`**. Pastikan backend `app.py` merender `index.html` (atau rename file ke `login.html`).
- [ ] **`style.css`**: Ubah `url('raja_ampat.jpg')` & `url(bromo.jpg)` menjadi **`url('../img/raja_ampat.jpg')`** dan **`url('../img/bromo.jpg')`**.
- [ ] **`style.css`**: Perbaiki properti invalid `text-decoration: 600;` → **`text-decoration: none;`**.

Panduan dan dokumentasi implementasi halaman **Login Split-Screen** untuk proyek **GasTravelIn / NusaTrip** menggunakan **HTML5, CSS3, dan JavaScript murni**. Dirancang agar mudah dipahami dan siap diintegrasikan ke backend **Python Flask + MongoDB**.

---

## Checklist Pekerjaan Frontend Login

- [ ] Siapkan foto `raja_ampat.jpg` di folder yang sama dengan `index.html` dan `style.css`
- [ ] Buat `index.html` (panel kiri branding + panel kanan form login)
- [ ] Pastikan `id="togglePassword"` (huruf **P** besar), `class="brand-header"`, dan `class="form-options"` sesuai
- [ ] Buat `style.css` (layout 50:50 Flexbox, gradasi gelap overlay, tombol *Lihat* di dalam input, responsif HP)
- [ ] Buat `script.js` (toggle *Lihat/Tutup* password + simulasi submit form)
- [ ] Uji di browser desktop dan layar kecil (< 768px)

---

## 1. Struktur Folder (Tahap Frontend)

```text
gastravelin-login/
├── index.html          # Kerangka halaman login
├── style.css           # Styling split-screen 50:50
├── script.js           # Toggle password & validasi submit
└── raja_ampat.jpg      # Foto pemandangan panel kiri
```

---

## 2. Struktur HTML (`index.html`)

```html
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Masuk — GasTravelIn</title>
  <link rel="stylesheet" href="style.css" />
</head>
<body>

  <main class="login-container">

    <!-- Panel Kiri: Foto & Branding -->
    <section class="left-panel">
      <div class="overlay">
        <div class="brand-content">
          <div class="brand-header">
            <div class="logo-box">GT</div>
            <h1 class="brand-name">GasTravelIn</h1>
          </div>
          <p class="brand-tagline">
            Jelajahi destinasi impian dengan jadwal pasti dan harga transparan.
          </p>
        </div>
      </div>
    </section>

    <!-- Panel Kanan: Form Login -->
    <section class="right-panel">
      <div class="form-wrapper">

        <div class="info-banner">
          Masuk untuk melanjutkan ke GasTravelIn.
        </div>

        <h2 class="form-title">Selamat datang kembali</h2>

        <form id="loginForm">

          <!-- Input Email / Username -->
          <div class="input-group">
            <label for="email">Email / Username</label>
            <input
              type="text"
              id="email"
              name="email"
              placeholder="Masukkan email atau username"
              required
            />
          </div>

          <!-- Input Password + Tombol Lihat -->
          <div class="input-group">
            <label for="password">Password</label>
            <div class="password-box">
              <input
                type="password"
                id="password"
                name="password"
                placeholder="Masukkan password"
                required
              />
              <!-- type="button" wajib agar tidak men-submit form -->
              <button type="button" id="togglePassword" class="toggle-btn">
                Lihat
              </button>
            </div>
          </div>

          <!-- Ingat Saya & Lupa Password -->
          <div class="form-options">
            <label class="remember-me">
              <input type="checkbox" id="remember" name="remember" checked />
              <span>Ingat saya</span>
            </label>
            <a href="#" class="forgot-link">Lupa Password</a>
          </div>

          <button type="submit" class="btn-submit">Masuk</button>

        </form>
      </div>
    </section>

  </main>

  <script src="script.js"></script>
</body>
</html>
```

### Catatan Atribut Penting
- `required` → mewajibkan kolom diisi sebelum form dikirim.
- `checked` → membuat checkbox *Ingat saya* otomatis tercentang di awal.
- `type="text"` pada email → supaya user bisa login memakai **username** tanpa tanda `@`.
- `type="button"` pada tombol *Lihat* → mencegah klik *Lihat* me-reload halaman.

---

## 3. Styling CSS (`style.css`)

```css
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
  background-color: #f9fbfb;
  color: #111827;
  min-height: 100vh;
}

/* Split-screen 50:50 */
.login-container {
  display: flex;
  min-height: 100vh;
  width: 100%;
}

/* Panel Kiri */
.left-panel {
  flex: 1;
  background-image: url('raja_ampat.jpg');
  background-size: cover;
  background-position: center;
  position: relative;
}

.overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    to top,
    rgba(10, 25, 35, 0.85) 0%,
    rgba(10, 25, 35, 0.25) 45%,
    rgba(10, 25, 35, 0.05) 100%
  );
  display: flex;
  align-items: flex-end;
  padding: 40px 44px;
}

.brand-content {
  max-width: 380px;
  color: #ffffff;
}

.brand-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.logo-box {
  width: 38px;
  height: 38px;
  background-color: #ffffff;
  color: #0d7367;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 18px;
}

.brand-name {
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.3px;
}

.brand-tagline {
  font-size: 14px;
  line-height: 1.5;
  color: rgba(255, 255, 255, 0.88);
}

/* Panel Kanan */
.right-panel {
  flex: 1;
  background-color: #f9fbfb;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 32px;
}

.form-wrapper {
  width: 100%;
  max-width: 390px;
}

.info-banner {
  background-color: #ccf9ec;
  color: #0f5f56;
  font-size: 13px;
  font-weight: 500;
  padding: 11px 14px;
  border-radius: 6px;
  margin-bottom: 24px;
}

.form-title {
  font-size: 24px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 22px;
  letter-spacing: -0.4px;
}

.input-group {
  margin-bottom: 16px;
}

.input-group label {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 6px;
}

.input-group input {
  width: 100%;
  padding: 11px 14px;
  font-size: 14px;
  font-family: inherit;
  color: #111827;
  background-color: #ffffff;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  outline: none;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.input-group input:focus {
  border-color: #0d7367;
  box-shadow: 0 0 0 3px rgba(13, 115, 103, 0.14);
}

.input-group input::placeholder {
  color: #9ca3af;
}

/* Tombol Lihat di dalam input password */
.password-box {
  position: relative;
}

.password-box input {
  padding-right: 60px;
}

.toggle-btn {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%); /* Tepat di tengah vertikal */
  background: none;
  border: none;
  color: #0d7367;
  font-size: 13px;
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
}

.toggle-btn:hover {
  color: #084d45;
}

.form-options {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 14px 0 22px;
  font-size: 13px;
}

.remember-me {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #374151;
  cursor: pointer;
}

.remember-me input[type="checkbox"] {
  width: 15px;
  height: 15px;
  accent-color: #2563eb;
  cursor: pointer;
}

.forgot-link {
  color: #0d7367;
  text-decoration: none;
  font-weight: 500;
}

.forgot-link:hover {
  text-decoration: underline;
}

.btn-submit {
  width: 100%;
  padding: 12px;
  background-color: #0d7367;
  color: #ffffff;
  font-size: 14px;
  font-weight: 600;
  font-family: inherit;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.btn-submit:hover {
  background-color: #0a5a50;
}

/* Responsif layar HP */
@media (max-width: 768px) {
  .left-panel {
    display: none;
  }

  .right-panel {
    padding: 24px 20px;
  }
}
```

---

## 4. Logika JavaScript (`script.js`)

```javascript
// 1. Ambil elemen HTML berdasarkan id
const passwordInput = document.getElementById('password');
const toggleBtn = document.getElementById('togglePassword');
const loginForm = document.getElementById('loginForm');

// 2. Toggle Lihat / Tutup password
toggleBtn.addEventListener('click', () => {
  const isPassword = passwordInput.type === 'password';
  passwordInput.type = isPassword ? 'text' : 'password';
  toggleBtn.textContent = isPassword ? 'Tutup' : 'Lihat';
});

// 3. Simulasi submit (saat backend siap, ganti console.log & alert dengan fetch ke /api/login)
loginForm.addEventListener('submit', (event) => {
  event.preventDefault(); // Mencegah reload otomatis

  const email = document.getElementById('email').value.trim();
  const remember = document.getElementById('remember').checked;

  console.log('Data dikirim:', { email, remember });
  alert(`Simulasi login berhasil untuk: ${email}`);
});
```

---

## 5. Checklist Pengujian

| Skenario Uji | Aksi | Hasil yang Diharapkan |
| :--- | :--- | :--- |
| Tampilan Desktop | Buka `index.html` di layar lebar | Layar terbelah 50:50, logo & foto di kiri, form di tengah kanan |
| Toggle Password | Ketik password, klik **Lihat** | Password terbaca & label berubah jadi **Tutup** |
| Validasi Kosong | Klik **Masuk** tanpa mengisi | Browser menampilkan peringatan kolom wajib diisi |
| Simulasi Submit | Isi email & password, klik **Masuk** | Data tampil di Console (`F12`) & muncul alert |
| Responsif HP | Perkecil layar `< 768px` | Foto kiri tersembunyi, form memenuhi layar |

---

## Integrasi ke Backend Flask

Lihat file **`README_Backend_Login.md`** untuk memindahkan file ini ke `templates/login.html`, `static/css/style.css`, `static/js/script.js`, dan `static/img/raja_ampat.jpg`.
