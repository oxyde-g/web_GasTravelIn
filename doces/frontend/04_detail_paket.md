# Frontend — Halaman Detail Paket Wisata & Roadmap Proyek (GasTravelIn / NusaTrip)

> ⚠️ **Versi lama.** Kontrak final & langkah belajar manual ada di [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md).

**Bagian:** Frontend | **Fase:** 2 (Detail Paket Wisata) | **Target:** 27 Desember 2026 | **Tenggat Akhir Proyek:** 31 Desember 2026  
**Pasangan Backend:** [`../backend/04_detail_paket.md`](../backend/04_detail_paket.md) | **Panduan Utama:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md)

Panduan lengkap halaman **Detail Paket Wisata** (`templates/detail_paket.html`, `static/css/detail_paket.css`, `static/js/detail_paket.js`) beserta **peta fase pengerjaan dan tenggat akhir 31 Desember 2026** agar tim frontend dan backend punya arah yang sama.

## 0. Peta Fase Proyek & Tenggat (Wajib Dibaca Tim)

Proyek ini **satu kesatuan aplikasi utuh** (1 folder `gastravelin-app/`, 1 file `app.py`, 1 database MongoDB `gastravelin_db`). Pengerjaan dipecah menjadi **4 fase** supaya mudah dikerjakan paralel tanpa mengulang dari nol:

| Fase | Fitur & Halaman | Status Saat Ini | Target Selesai | 
| ----- | ----- | ----- | ----- | 
| **Fase 1** | Auth: Login (`index.html` / `login.html`), Register (`register.html`) | Hampir selesai — perlu fix bug `script.js` & CSS | **27 Des 2026** | 
| **Fase 2** | **Homepage (`homepage.html`) & Detail Paket (`detail_paket.html`)** | **Sedang dikerjakan (dokumen ini)** | **27 Des 2026** | 
| **Fase 3** | Form Pemesanan (`booking.html`) + Lacak Reservasi | Berikutnya (route `/booking/<id>` masih placeholder) | **28 Des 2026** | 
| **Fase 4** | Admin Panel (`admin.html`): CRUD paket & status booking | Belum dibuat | **29 Des 2026** | 
| **Final** | Integrasi penuh, rapihin foto, uji role `admin` vs `user`, uji HP | Buffer & demo akhir | **30–31 Des 2026 (Tenggat)** | 

> **Aturan Penting Saat Integrasi:** Jangan uji `fetch('/api/login')` atau `fetch('/api/register')` lewat **VS Code Live Server (`127.0.0.1:5500`)** karena Live Server hanya melayani file statis. Selalu buka aplikasi lewat server Flask: **`http://127.0.0.1:5000`**.

### Checklist Fix File Frontend Lama (Hasil Audit)

Sebelum menggabungkan ke backend Flask, bereskan item berikut di file asli agar tidak crash:

* \[ \] **`script.js`**: ganti `.ariaValue.trim()` → `.value.trim()`, `.Checked` → `.checked`, dan ubah simulasi `alert(...)` menjadi `fetch('/api/login', { method: 'POST', ... })`.

* \[ \] **`index.html`**: sepakati dengan backend apakah file tetap bernama `index.html` atau di-rename menjadi `login.html`; perbaiki typo `brend-header` → `brand-header`.

* \[ \] **`register.html`**: perbaiki typo `inpu-row` → `input-row`, hapus kata nyasar `submit"` pada `<button>`, samakan judul `GasTravelIn`.

* \[ \] **`style.css`**: ubah `url('raja_ampat.jpg')` → `url('../img/raja_ampat.jpg')`, `url(bromo.jpg)` → `url('../img/bromo.jpg')`, dan `text-decoration: 600` → `text-decoration: none`.

* \[ \] **`homepage.html` & `homepage.js`**: samakan `id="seeALLBtn"` → `id="seeAllBtn"`, ubah `href="beranda"` → `href="#beranda"`, tambah penutup `</div>` di kartu Raja Ampat, dan arahkan tombol **Detail paket ->** ke `/paket/{{ p.id }}`.

* \[ \] **`homepage.css`**: ganti `@import` font `Roboto` menjadi `Plus Jakarta Sans`.

## 1. Letak File (Struktur Folder Tetap)

```
gastravelin-app/
├── templates/
│   ├── index.html            # (atau login.html) Halaman Login
│   ├── register.html         # Halaman Registrasi
│   ├── homepage.html         # Kartu "Detail paket ->" diarahkan ke /paket/<id>
│   └── detail_paket.html     # [BARU] Halaman detail paket wisata
├── static/
│   ├── css/
│   │   ├── style.css         # Dipakai Login & Register
│   │   ├── homepage.css      # Tetap (tidak diubah kecuali @import font)
│   │   └── detail_paket.css  # [BARU] Styling khusus halaman detail paket
│   ├── js/
│   │   ├── script.js         # Logic Login (fetch /api/login)
│   │   ├── register.js       # Logic Register (sudah siap fetch /api/register)
│   │   ├── homepage.js       # Filter & tombol lihat semua paket
│   │   └── detail_paket.js   # [BARU] Interaksi pilih jadwal & tombol Pesan Sekarang
│   └── img/
│       ├── labuan_bajo.jpg   # Foto utama (besar kiri)
│       ├── pink_beach.jpg    # Foto kanan atas (opsional, bisa pakai foto lain sementara)
│       └── phinisi_deck.jpg  # Foto kanan bawah (opsional, bisa pakai foto lain sementara)

```

> **Catatan Nama Brand:** Di file implementasi dipakai **GasTravelIn** (`GT`), sedangkan di desain Figma tertulis **NusaTrip** (`N`). Keduanya mengacu pada proyek yang sama.

## 2. Bedah Komponen Tampilan (Sesuai Desain)

1. **Navbar Atas (`sticky`)**: Logo kiri (`GT` + GasTravelIn), menu tengah (`Beranda`, `Katalog Paket` aktif dengan garis bawah hijau `#0D7367`, `Lacak Reservasi`), dan sisi kanan (`Admin Panel`).

2. **Breadcrumb**: `Beranda / Katalog Paket / Open Trip Labuan Bajo 3H2M`.

3. **Galeri Foto Asimetris (2 Kolom)**:

   * Kolom kiri (`2fr`): 1 foto besar tinggi penuh.

   * Kolom kanan (`1fr`): 2 foto kecil ditumpuk atas-bawah.

4. **Area Konten Utama (Grid `1.75fr 1fr`)**:

   * **Kolom Kiri**: Badge lokasi (`#CCF9EC` / `#0D7367`) & badge durasi, judul `h1`, deskripsi singkat, **Highlight Perjalanan** (grid 2×2 kartu centang `✓`), dan **Itinerary** (daftar kartu Hari 1, Hari 2, Hari 3).

   * **Kolom Kanan (`position: sticky`)**: Kartu harga `Mulai dari Rp 2.450.000 /orang`, pilihan jadwal keberangkatan (kartu radio warna mint `#E6F7F5` + border `#0D7367` saat aktif), dan tombol **Pesan Sekarang**.

## 3. Kode HTML (`templates/detail_paket.html`)

```
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{ pkg.title }} - GasTravelIn</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='css/detail_paket.css') }}">
</head>
<body>

  <!-- Navbar Atas -->
  <header class="navbar">
    <div class="nav-container">
      <a href="/dashboard" class="nav-brand">
        <div class="logo-box">GT</div>
        <span>GasTravelIn</span>
      </a>

      <nav class="nav-menu">
        <a href="/dashboard" class="nav-link">Beranda</a>
        <a href="/dashboard#katalog" class="nav-link active">Katalog Paket</a>
        <a href="#" class="nav-link">Lacak Reservasi</a>
      </nav>

      <a href="/admin/dashboard" class="nav-admin-link">Admin Panel</a>
    </div>
  </header>

  <main class="detail-container">
    <!-- Breadcrumb -->
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <a href="/dashboard">Beranda</a>
      <span>/</span>
      <a href="/dashboard#katalog">Katalog Paket</a>
      <span>/</span>
      <span class="crumb-current">{{ pkg.title }}</span>
    </nav>

    <!-- Galeri Foto Asimetris -->
    <section class="gallery-grid">
      <div class="gallery-main">
        <img src="{{ url_for('static', filename='img/' ~ pkg.gallery[0]) }}" alt="{{ pkg.title }}">
      </div>
      <div class="gallery-side">
        <img src="{{ url_for('static', filename='img/' ~ pkg.gallery[1]) }}" alt="Destinasi 2">
        <img src="{{ url_for('static', filename='img/' ~ pkg.gallery[2]) }}" alt="Destinasi 3">
      </div>
    </section>

    <!-- Konten 2 Kolom: Detail Kiri + Kartu Pesan Sticky Kanan -->
    <section class="content-grid">
      <!-- Kolom Kiri -->
      <div class="detail-left">
        <div class="badges-row">
          <span class="badge-location">{{ pkg.location }}</span>
          <span class="badge-duration">{{ pkg.duration_label }}</span>
        </div>

        <h1 class="detail-title">{{ pkg.title }}</h1>
        <p class="detail-desc">{{ pkg.description }}</p>

        <!-- Highlight Perjalanan -->
        <div class="detail-block">
          <h2 class="block-title">Highlight Perjalanan</h2>
          <div class="highlight-grid">
            {% for item in pkg.highlights %}
            <div class="highlight-card">
              <span class="check-icon">✓</span>
              <span>{{ item }}</span>
            </div>
            {% endfor %}
          </div>
        </div>

        <!-- Itinerary -->
        <div class="detail-block">
          <h2 class="block-title">Itinerary</h2>
          <div class="itinerary-list">
            {% for day in pkg.itinerary %}
            <div class="itinerary-card">
              <h3 class="itinerary-title">Hari {{ day.day }}: {{ day.title }}</h3>
              <p class="itinerary-desc">{{ day.desc }}</p>
            </div>
            {% endfor %}
          </div>
        </div>
      </div>

      <!-- Kolom Kanan (Sticky Booking Card) -->
      <aside class="booking-sidebar">
        <div class="booking-card" id="bookingCard" data-package-id="{{ pkg.id }}">
          <span class="price-label">Mulai dari</span>
          <p class="price-big">
            Rp {{ "{:,.0f}".format(pkg.price).replace(",", ".") }}
            <span class="price-unit">/orang</span>
          </p>

          <p class="schedule-heading">Pilih Jadwal Keberangkatan</p>
          <div class="schedule-list" id="scheduleList">
            {% for sch in pkg.schedules %}
            <label class="schedule-option {% if loop.first %}selected{% endif %}">
              <input
                type="radio"
                name="schedule"
                value="{{ sch.id }}"
                data-seats="{{ sch.seats_left }}"
                {% if loop.first %}checked{% endif %}
                {% if sch.seats_left <= 0 %}disabled{% endif %}
              >
              <div class="schedule-info">
                <span class="schedule-date">{{ sch.label }}</span>
                <span class="schedule-seats">
                  {% if sch.seats_left > 0 %}
                    Sisa {{ sch.seats_left }} kursi
                  {% else %}
                    Kursi penuh
                  {% endif %}
                </span>
              </div>
            </label>
            {% endfor %}
          </div>

          <button type="button" class="btn-book" id="bookBtn">Pesan Sekarang</button>
          <p class="booking-feedback" id="bookingFeedback" hidden></p>
        </div>
      </aside>
    </section>
  </main>

  <script src="{{ url_for('static', filename='js/detail_paket.js') }}"></script>
</body>
</html>

```

## 4. Kode CSS (`static/css/detail_paket.css`)

```
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
  background-color: #f8fafc;
  color: #111827;
  line-height: 1.5;
}

.navbar {
  background-color: #ffffff;
  border-bottom: 1px solid #e5e7eb;
  position: sticky;
  top: 0;
  z-index: 40;
}

.nav-container {
  max-width: 1120px;
  margin: 0 auto;
  padding: 0 24px;
  height: 68px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
  color: #111827;
  font-weight: 700;
  font-size: 18px;
}

.logo-box {
  width: 34px;
  height: 34px;
  background-color: #ccf9ec;
  color: #0d7367;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 14px;
}

.nav-menu {
  display: flex;
  align-items: center;
  gap: 28px;
  height: 100%;
}

.nav-link {
  text-decoration: none;
  color: #4b5563;
  font-weight: 500;
  font-size: 14px;
  height: 100%;
  display: flex;
  align-items: center;
  border-bottom: 2px solid transparent;
  transition: color 0.2s ease, border-color 0.2s ease;
}

.nav-link:hover,
.nav-link.active {
  color: #0d7367;
  font-weight: 600;
  border-bottom-color: #0d7367;
}

.nav-admin-link {
  text-decoration: none;
  color: #0d7367;
  font-size: 13px;
  font-weight: 600;
}

.nav-admin-link:hover {
  text-decoration: underline;
}

.detail-container {
  max-width: 1120px;
  margin: 0 auto;
  padding: 20px 24px 64px;
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #6b7280;
  margin-bottom: 18px;
  flex-wrap: wrap;
}

.breadcrumb a {
  text-decoration: none;
  color: #6b7280;
}

.breadcrumb a:hover {
  color: #0d7367;
}

.crumb-current {
  color: #111827;
  font-weight: 700;
}

.gallery-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 12px;
  margin-bottom: 28px;
  height: 360px;
}

.gallery-main {
  border-radius: 12px;
  overflow: hidden;
  background-color: #e5e7eb;
}

.gallery-main img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.gallery-side {
  display: grid;
  grid-template-rows: 1fr 1fr;
  gap: 12px;
  min-height: 0;
}

.gallery-side img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 12px;
  display: block;
  background-color: #e5e7eb;
}

.content-grid {
  display: grid;
  grid-template-columns: 1.75fr 1fr;
  gap: 28px;
  align-items: start;
}

.badges-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.badge-location {
  background-color: #ccf9ec;
  color: #0d7367;
  font-size: 11px;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 9999px;
}

.badge-duration {
  background-color: #f1f5f9;
  color: #475569;
  font-size: 11px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 9999px;
}

.detail-title {
  font-size: 28px;
  font-weight: 700;
  color: #111827;
  letter-spacing: -0.4px;
  margin-bottom: 10px;
}

.detail-desc {
  font-size: 14px;
  color: #6b7280;
  line-height: 1.6;
  margin-bottom: 28px;
}

.detail-block {
  margin-bottom: 28px;
}

.block-title {
  font-size: 17px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 14px;
}

.highlight-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.highlight-card {
  background-color: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 12px 14px;
  font-size: 13px;
  color: #374151;
  display: flex;
  align-items: center;
  gap: 8px;
}

.check-icon {
  color: #0d7367;
  font-weight: 700;
  flex-shrink: 0;
}

.itinerary-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.itinerary-card {
  background-color: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  overflow: hidden;
}

.itinerary-title {
  font-size: 14px;
  font-weight: 700;
  color: #111827;
  padding: 12px 16px;
  border-bottom: 1px solid #f1f5f9;
}

.itinerary-desc {
  font-size: 13px;
  color: #6b7280;
  padding: 12px 16px;
}

.booking-sidebar {
  position: sticky;
  top: 90px;
}

.booking-card {
  background-color: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 22px;
  box-shadow: 0 8px 20px rgba(15, 23, 42, 0.05);
}

.price-label {
  display: block;
  font-size: 12px;
  color: #6b7280;
  margin-bottom: 2px;
}

.price-big {
  font-size: 24px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 18px;
}

.price-unit {
  font-size: 13px;
  font-weight: 500;
  color: #6b7280;
}

.schedule-heading {
  font-size: 13px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 10px;
}

.schedule-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 18px;
}

.schedule-option {
  display: flex;
  align-items: center;
  gap: 10px;
  border: 1.5px solid #e5e7eb;
  border-radius: 8px;
  padding: 12px;
  cursor: pointer;
  background-color: #ffffff;
  transition: border-color 0.2s ease, background-color 0.2s ease;
}

.schedule-option:hover {
  border-color: #0d7367;
}

.schedule-option.selected {
  border-color: #0d7367;
  background-color: #e6f7f5;
}

.schedule-option input[type="radio"] {
  accent-color: #0d7367;
  width: 16px;
  height: 16px;
  cursor: pointer;
}

.schedule-info {
  display: flex;
  flex-direction: column;
}

.schedule-date {
  font-size: 13px;
  font-weight: 700;
  color: #111827;
}

.schedule-seats {
  font-size: 12px;
  color: #6b7280;
}

.btn-book {
  width: 100%;
  padding: 12px;
  background-color: #0d7367;
  color: #ffffff;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.btn-book:hover {
  background-color: #0a5a50;
}

.booking-feedback {
  margin-top: 10px;
  font-size: 12px;
  color: #dc2626;
  text-align: center;
}

@media (max-width: 900px) {
  .content-grid {
    grid-template-columns: 1fr;
  }

  .booking-sidebar {
    position: static;
  }

  .gallery-grid {
    height: auto;
    grid-template-columns: 1fr;
  }

  .gallery-side {
    grid-template-rows: none;
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 640px) {
  .nav-menu {
    display: none;
  }

  .highlight-grid {
    grid-template-columns: 1fr;
  }

  .detail-title {
    font-size: 22px;
  }
}

```

## 5. Kode JavaScript (`static/js/detail_paket.js`)

```
const scheduleInputs = document.querySelectorAll('input[name="schedule"]');
const scheduleOptions = document.querySelectorAll(".schedule-option");
const bookBtn = document.getElementById("bookBtn");
const bookingCard = document.getElementById("bookingCard");
const bookingFeedback = document.getElementById("bookingFeedback");

// 1. Ganti tampilan highlight hijau saat user memilih jadwal lain
scheduleInputs.forEach((input) => {
  input.addEventListener("change", () => {
    scheduleOptions.forEach((opt) => opt.classList.remove("selected"));
    const activeLabel = input.closest(".schedule-option");
    if (activeLabel) {
      activeLabel.classList.add("selected");
    }
    bookingFeedback.hidden = true;
  });
});

// 2. Aksi tombol "Pesan Sekarang"
bookBtn.addEventListener("click", () => {
  const selected = document.querySelector('input[name="schedule"]:checked');

  if (!selected) {
    bookingFeedback.textContent = "Pilih jadwal keberangkatan terlebih dahulu.";
    bookingFeedback.hidden = false;
    return;
  }

  const seatsLeft = Number(selected.dataset.seats);
  if (seatsLeft <= 0) {
    bookingFeedback.textContent = "Maaf, kursi untuk jadwal ini sudah penuh.";
    bookingFeedback.hidden = false;
    return;
  }

  const packageId = bookingCard.dataset.packageId;
  const scheduleId = selected.value;

  // Arahkan ke halaman form pemesanan (Fase 3)
  window.location.href = `/booking/${packageId}?schedule_id=${encodeURIComponent(scheduleId)}`;
});

```

## 6. Checklist Pengujian Frontend

* \[ \] Galeri tampil 1 foto besar di kiri dan 2 foto kecil bertumpuk di kanan.

* \[ \] Klik radio jadwal kedua → border dan background mint (`#E6F7F5`) berpindah ke jadwal kedua.

* \[ \] Saat halaman di-scroll di desktop, kartu harga di kanan tetap menempel (`sticky`).

* \[ \] Di layar HP (`< 640px`), kartu booking turun ke bawah dan highlight menjadi 1 kolom.

* \[ \] Klik **Pesan Sekarang** mengarahkan URL ke `/booking/<id>?schedule_id=<sch_id>`.
