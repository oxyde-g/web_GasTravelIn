# Frontend Homepage — NusaTrip / GasTravelIn (HTML, CSS, JS)

> ⚠️ **Versi lama.** Kontrak final & langkah belajar manual ada di [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md).

**Bagian:** Frontend | **Fase:** 2 (Homepage & Katalog Paket) | **Target:** 27 Desember 2026 | **Tenggat Akhir Proyek:** 31 Desember 2026  
**Pasangan Backend:** [`../backend/03_homepage.md`](../backend/03_homepage.md) | **Panduan Utama:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md)

## 0. Peta Fase & Checklist Fix File Asli Kamu (WAJIB)

| Fase | Scope Frontend | Target | Status |
| :--- | :--- | :--- | :--- |
| **Fase 1** | Login & Registrasi | 27 Des 2026 | Lihat `01_login.md` & `02_register.md` |
| **Fase 2** | **Homepage (`homepage.html`, `homepage.css`, `homepage.js`)** — dokumen ini | **27 Des 2026** | Perlu fix ID JS & link Detail Paket |
| **Fase 2** | Detail Paket (`detail_paket.html`, `.css`, `.js`) | 27 Des 2026 | Lihat `04_detail_paket.md` |
| **Fase 3–4** | Booking, Lacak Reservasi & Admin Panel | 28–29 Des 2026 | Menyusul |
| **Final** | Integrasi Penuh & Demo | **30–31 Des 2026** | **Tenggat Akhir** |

### Bug yang Wajib Diperbaiki dari File `homepage.html`, `homepage.css`, `homepage.js` Kamu
- [ ] **`homepage.html` & `homepage.js`**: Samakan ID tombol **`id="seeALLBtn"`** → **`id="seeAllBtn"`** (beda kapital bikin JS crash!).
- [ ] **`homepage.html`**: Perbaiki `href="beranda"` pada logo → **`href="#beranda"`**.
- [ ] **`homepage.html`**: Pastikan tag **`</div>`** penutup `.card-body` pada kartu **Raja Ampat** tidak hilang.
- [ ] **`homepage.html`**: Saat integrasi backend, ubah tombol `Detail paket ->` (yang tadinya membuka modal statis) menjadi link **`<a href="/paket/{{ p.id }}" class="btn-detail">Detail paket →</a>`**, dan looping kartu dengan Jinja `{% for p in packages %}`.
- [ ] **`homepage.css`**: Ubah `@import` font dari `Roboto` ke **`Plus Jakarta Sans`**.
- [ ] **Nama File Gambar**: Samakan penulisan file gambar antara `static/img/` dan `seed_packages.py` (misal konsisten pakai `labuan_bajo.jpg` dengan underscore, bukan `labuan-bajo.jpg`).

Panduan implementasi halaman **Homepage** sesuai desain asli (navbar atas, hero banner Bromo, kotak pencarian mengambang, kartu Destinasi Populer lengkap dengan **fitur 8 kartu pada tombol `Lihat Semua Paket (8) →`**, popup modal detail paket, Cara Pesan, dan footer gelap).

---

## Checklist Pekerjaan Frontend Homepage

- [ ] Siapkan foto lokal: `bromo.jpg`, `labuan-bajo.jpg`, `raja-ampat.jpg`, `nusa-penida.jpg`
- [ ] Buat `homepage.html` (termasuk Kartu 1–3 utama + Kartu 4–8 berlabel `extra-card`)
- [ ] Buat `homepage.css` (layout responsif + `.extra-card { display: none; }`)
- [ ] Buat `homepage.js` (filter pencarian, sakelar `showAll` 3 ↔ 8 kartu, popup detail paket, klik footer)
- [ ] Uji seluruh tombol di browser desktop dan layar kecil

---

## 1. Struktur Folder

Simpan satu folder dengan halaman Login (`index.html`):

```text
gastravelin-app/
├── index.html
├── style.css
├── script.js
├── homepage.html
├── homepage.css
├── homepage.js
├── bromo.jpg
├── labuan-bajo.jpg
├── raja-ampat.jpg
└── nusa-penida.jpg
```

---

## 2. Struktur HTML (`homepage.html`)

```html
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Homepage — NusaTrip</title>
  <link rel="stylesheet" href="homepage.css" />
</head>
<body>

  <!-- 1. Navbar Atas -->
  <header class="navbar">
    <div class="nav-container">
      <a href="#beranda" class="nav-brand">
        <div class="logo-box">N</div>
        <span>NusaTrip</span>
      </a>

      <nav class="nav-menu">
        <a href="#beranda" class="nav-link active">Beranda</a>
        <a href="#katalog" class="nav-link">Katalog Paket</a>
        <a href="#" class="nav-link" data-page="Lacak Reservasi">Lacak Reservasi</a>
        <a href="#" class="nav-link" data-page="Admin Panel">Admin Panel</a>
      </nav>

      <button type="button" class="user-pill" id="profileBtn">
        <span class="avatar-circle">RP</span>
        <span class="user-name">Rizky Pratama</span>
      </button>
    </div>
  </header>

  <!-- 2. Hero Banner -->
  <section class="hero" id="beranda">
    <div class="hero-overlay">
      <div class="hero-content">
        <h1 class="hero-title">Eksplorasi Keindahan Nusantara</h1>
        <p class="hero-subtitle">
          Paket tur terkurasi dengan jadwal pasti, pemandu lokal terpercaya,
          dan harga transparan tanpa biaya tersembunyi.
        </p>
      </div>
    </div>
  </section>

  <!-- 3. Kotak Pencarian Mengambang -->
  <section class="search-section">
    <form class="search-card" id="searchForm">
      <div class="search-field">
        <label for="searchDest">Destinasi</label>
        <input type="text" id="searchDest" placeholder="Cari Labuan Bajo, Raja Ampat, Bali..." />
      </div>

      <div class="search-field">
        <label for="searchMonth">Bulan Keberangkatan</label>
        <select id="searchMonth">
          <option value="semua">Semua Bulan</option>
          <option value="januari">Januari</option>
          <option value="februari">Februari</option>
          <option value="maret">Maret</option>
        </select>
      </div>

      <div class="search-field">
        <label for="searchDuration">Durasi</label>
        <select id="searchDuration">
          <option value="semua">Semua Durasi</option>
          <option value="2H1M">2H1M</option>
          <option value="3H2M">3H2M</option>
          <option value="4H3M">4H3M</option>
        </select>
      </div>

      <button type="submit" class="btn-search">Cari Paket</button>
    </form>
  </section>

  <!-- 4. Destinasi Populer (3 kartu tampil awal, +5 extra-card saat "Lihat Semua") -->
  <main class="container" id="katalog">
    <div class="section-header">
      <h2 class="section-title">Destinasi Populer</h2>
      <button type="button" class="link-all" id="seeAllBtn">
        Lihat Semua Paket (8) →
      </button>
    </div>

    <div class="cards-grid" id="packageGrid">
      <!-- Kartu 1–3 (Tampil awal) -->
      <article class="tour-card" data-dest="labuan bajo ntt" data-duration="3H2M" data-month="januari" data-title="Open Trip Labuan Bajo 3H2M" data-location="Labuan Bajo, NTT • 3H2M" data-price="Rp 2.450.000" data-seats="Sisa 3 kursi" data-desc="Sailing kapal phinisi mengunjungi Pulau Padar, Pulau Komodo, Pink Beach, dan Taka Makassar.">
        <div class="card-image">
          <img src="labuan-bajo.jpg" alt="Open Trip Labuan Bajo 3H2M" />
          <span class="seat-badge seat-warn">Sisa 3 kursi</span>
        </div>
        <div class="card-body">
          <p class="card-meta">Labuan Bajo, NTT • 3H2M</p>
          <h3 class="card-title">Open Trip Labuan Bajo 3H2M</h3>
          <div class="card-footer">
            <div><span class="price-label">Mulai dari</span><p class="price-value">Rp 2.450.000</p></div>
            <button type="button" class="btn-detail">Detail paket →</button>
          </div>
        </div>
      </article>

      <article class="tour-card" data-dest="raja ampat waisai papua barat" data-duration="4H3M" data-month="februari" data-title="Ekspedisi Raja Ampat 4H3M" data-location="Waisai, Papua Barat • 4H3M" data-price="Rp 5.890.000" data-seats="Sisa 5 kursi" data-desc="Menjelajahi Piaynemo, Telaga Bintang, Wayag, dan snorkeling di spot terumbu karang terbaik dunia.">
        <div class="card-image">
          <img src="raja-ampat.jpg" alt="Ekspedisi Raja Ampat 4H3M" />
          <span class="seat-badge seat-ok">Sisa 5 kursi</span>
        </div>
        <div class="card-body">
          <p class="card-meta">Waisai, Papua Barat • 4H3M</p>
          <h3 class="card-title">Ekspedisi Raja Ampat 4H3M</h3>
          <div class="card-footer">
            <div><span class="price-label">Mulai dari</span><p class="price-value">Rp 5.890.000</p></div>
            <button type="button" class="btn-detail">Detail paket →</button>
          </div>
        </div>
      </article>

      <article class="tour-card" data-dest="nusa penida klungkung bali" data-duration="2H1M" data-month="maret" data-title="Eksplorasi Nusa Penida 2H1M" data-location="Klungkung, Bali • 2H1M" data-price="Rp 1.350.000" data-seats="Sisa 2 kursi" data-desc="Paket lengkap Kelingking Beach, Angel's Billabong, Broken Beach, dan Crystal Bay termasuk fast boat PP.">
        <div class="card-image">
          <img src="nusa-penida.jpg" alt="Eksplorasi Nusa Penida 2H1M" />
          <span class="seat-badge seat-warn">Sisa 2 kursi</span>
        </div>
        <div class="card-body">
          <p class="card-meta">Klungkung, Bali • 2H1M</p>
          <h3 class="card-title">Eksplorasi Nusa Penida 2H1M</h3>
          <div class="card-footer">
            <div><span class="price-label">Mulai dari</span><p class="price-value">Rp 1.350.000</p></div>
            <button type="button" class="btn-detail">Detail paket →</button>
          </div>
        </div>
      </article>

      <!-- Kartu 4–8 (Disembunyikan dulu oleh .extra-card) -->
      <article class="tour-card extra-card" data-dest="bromo malang jawa timur" data-duration="2H1M" data-month="januari" data-title="Bromo Sunrise Tour 2H1M" data-location="Malang, Jawa Timur • 2H1M" data-price="Rp 950.000" data-seats="Sisa 6 kursi" data-desc="Trip jeep 4x4 melihat sunrise di Penanjakan, Kawah Bromo, dan Pasir Berbisik.">
        <div class="card-image">
          <img src="bromo.jpg" alt="Bromo Sunrise Tour 2H1M" />
          <span class="seat-badge seat-ok">Sisa 6 kursi</span>
        </div>
        <div class="card-body">
          <p class="card-meta">Malang, Jawa Timur • 2H1M</p>
          <h3 class="card-title">Bromo Sunrise Tour 2H1M</h3>
          <div class="card-footer">
            <div><span class="price-label">Mulai dari</span><p class="price-value">Rp 950.000</p></div>
            <button type="button" class="btn-detail">Detail paket →</button>
          </div>
        </div>
      </article>

      <article class="tour-card extra-card" data-dest="yogyakarta jogja borobudur" data-duration="3H2M" data-month="februari" data-title="Jelajah Budaya Yogyakarta 3H2M" data-location="DI Yogyakarta • 3H2M" data-price="Rp 1.250.000" data-seats="Sisa 4 kursi" data-desc="Kunjungan Candi Borobudur, Prambanan, Malioboro, dan wisata kuliner khas Jogja.">
        <div class="card-image">
          <img src="bromo.jpg" alt="Jelajah Budaya Yogyakarta 3H2M" />
          <span class="seat-badge seat-ok">Sisa 4 kursi</span>
        </div>
        <div class="card-body">
          <p class="card-meta">DI Yogyakarta • 3H2M</p>
          <h3 class="card-title">Jelajah Budaya Yogyakarta 3H2M</h3>
          <div class="card-footer">
            <div><span class="price-label">Mulai dari</span><p class="price-value">Rp 1.250.000</p></div>
            <button type="button" class="btn-detail">Detail paket →</button>
          </div>
        </div>
      </article>

      <article class="tour-card extra-card" data-dest="derawan kalimantan timur" data-duration="4H3M" data-month="maret" data-title="Pulau Derawan & Kakaban 4H3M" data-location="Berau, Kaltim • 4H3M" data-price="Rp 3.450.000" data-seats="Sisa 3 kursi" data-desc="Berenang bersama ubur-ubur tidak menyengat di Danau Kakaban dan snorkeling di Maratua.">
        <div class="card-image">
          <img src="raja-ampat.jpg" alt="Pulau Derawan & Kakaban 4H3M" />
          <span class="seat-badge seat-warn">Sisa 3 kursi</span>
        </div>
        <div class="card-body">
          <p class="card-meta">Berau, Kaltim • 4H3M</p>
          <h3 class="card-title">Pulau Derawan & Kakaban 4H3M</h3>
          <div class="card-footer">
            <div><span class="price-label">Mulai dari</span><p class="price-value">Rp 3.450.000</p></div>
            <button type="button" class="btn-detail">Detail paket →</button>
          </div>
        </div>
      </article>

      <article class="tour-card extra-card" data-dest="dieng wonosobo jawa tengah" data-duration="2H1M" data-month="januari" data-title="Negeri Atas Awan Dieng 2H1M" data-location="Wonosobo, Jateng • 2H1M" data-price="Rp 790.000" data-seats="Sisa 7 kursi" data-desc="Menikmati Bukit Sikunir, Telaga Warna, dan Kompleks Candi Arjuna.">
        <div class="card-image">
          <img src="bromo.jpg" alt="Negeri Atas Awan Dieng 2H1M" />
          <span class="seat-badge seat-ok">Sisa 7 kursi</span>
        </div>
        <div class="card-body">
          <p class="card-meta">Wonosobo, Jateng • 2H1M</p>
          <h3 class="card-title">Negeri Atas Awan Dieng 2H1M</h3>
          <div class="card-footer">
            <div><span class="price-label">Mulai dari</span><p class="price-value">Rp 790.000</p></div>
            <button type="button" class="btn-detail">Detail paket →</button>
          </div>
        </div>
      </article>

      <article class="tour-card extra-card" data-dest="belitung bangka" data-duration="3H2M" data-month="februari" data-title="Eksotisme Pulau Belitung 3H2M" data-location="Tanjung Pandan, Babel • 3H2M" data-price="Rp 1.890.000" data-seats="Sisa 2 kursi" data-desc="Island hopping Pulau Lengkuas, Pantai Tanjung Tinggi, dan wisata Danau Kaolin.">
        <div class="card-image">
          <img src="nusa-penida.jpg" alt="Eksotisme Pulau Belitung 3H2M" />
          <span class="seat-badge seat-warn">Sisa 2 kursi</span>
        </div>
        <div class="card-body">
          <p class="card-meta">Tanjung Pandan, Babel • 3H2M</p>
          <h3 class="card-title">Eksotisme Pulau Belitung 3H2M</h3>
          <div class="card-footer">
            <div><span class="price-label">Mulai dari</span><p class="price-value">Rp 1.890.000</p></div>
            <button type="button" class="btn-detail">Detail paket →</button>
          </div>
        </div>
      </article>
    </div>

    <p id="emptyMsg" class="empty-msg" hidden>
      Paket yang kamu cari belum ditemukan. Coba ubah kata kunci atau klik "Lihat Semua Paket (8) →".
    </p>

    <!-- 5. Cara Pesan -->
    <section class="steps-section">
      <h2 class="section-title">Cara Pesan</h2>
      <div class="steps-grid">
        <div class="step-card">
          <div class="step-num">1</div>
          <h3 class="step-title">Pilih Paket & Jadwal</h3>
          <p class="step-desc">Bandingkan destinasi dan tanggal keberangkatan yang tersedia.</p>
        </div>
        <div class="step-card">
          <div class="step-num">2</div>
          <h3 class="step-title">Isi Data Peserta</h3>
          <p class="step-desc">Masukkan data diri hingga maksimal 10 peserta per pemesanan.</p>
        </div>
        <div class="step-card">
          <div class="step-num">3</div>
          <h3 class="step-title">Bayar & Terima E-Tiket</h3>
          <p class="step-desc">Pilih lunas atau cicilan dengan status reservasi real-time.</p>
        </div>
      </div>
    </section>
  </main>

  <!-- 6. Footer Gelap -->
  <footer class="footer">
    <div class="footer-container">
      <div class="footer-grid">
        <div>
          <h4 class="footer-brand">NusaTrip</h4>
          <p class="footer-text">Platform reservasi tur dan perjalanan terkurasi di seluruh Indonesia.</p>
        </div>
        <div>
          <h4 class="footer-heading">Destinasi Populer</h4>
          <ul class="footer-links">
            <li><a href="#katalog" class="footer-filter" data-keyword="labuan bajo">Labuan Bajo</a></li>
            <li><a href="#katalog" class="footer-filter" data-keyword="raja ampat">Raja Ampat</a></li>
            <li><a href="#katalog" class="footer-filter" data-keyword="nusa penida">Nusa Penida</a></li>
          </ul>
        </div>
        <div>
          <h4 class="footer-heading">Layanan</h4>
          <ul class="footer-links">
            <li><a href="#katalog">Katalog Paket</a></li>
            <li><a href="#" data-page="Lacak Reservasi">Lacak Reservasi</a></li>
            <li><a href="#" data-page="Kebijakan Pembatalan">Kebijakan Pembatalan</a></li>
          </ul>
        </div>
        <div>
          <h4 class="footer-heading">Kontak</h4>
          <ul class="footer-links">
            <li>halo@nusatrip.id</li>
            <li>+62 21 5095 4420</li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© 2026 NusaTrip. Seluruh hak cipta dilindungi.</span>
      </div>
    </div>
  </footer>

  <!-- 7. Popup Modal Detail Paket -->
  <div class="modal-backdrop" id="detailModal" hidden>
    <div class="modal-box">
      <button type="button" class="modal-close" id="closeModalBtn">×</button>
      <span class="seat-badge seat-ok" id="modalSeats">Sisa kursi</span>
      <p class="card-meta" id="modalLocation" style="margin-top: 10px;"></p>
      <h3 class="modal-title" id="modalTitle"></h3>
      <p class="modal-desc" id="modalDesc"></p>
      <div class="modal-actions">
        <div>
          <span class="price-label">Mulai dari</span>
          <p class="price-value" id="modalPrice"></p>
        </div>
        <button type="button" class="btn-search" id="bookNowBtn">Pesan Sekarang</button>
      </div>
    </div>
  </div>

  <script src="homepage.js"></script>
</body>
</html>
```

---

## 3. Styling CSS (`homepage.css`)

```css
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
  background-color: #f8fafc;
  color: #111827;
  line-height: 1.5;
}

/* Navbar */
.navbar { background: #fff; border-bottom: 1px solid #e5e7eb; position: sticky; top: 0; z-index: 40; }
.nav-container { max-width: 1120px; margin: 0 auto; padding: 0 24px; height: 68px; display: flex; align-items: center; justify-content: space-between; gap: 16px; }
.nav-brand { display: flex; align-items: center; gap: 10px; text-decoration: none; color: #111827; font-weight: 700; font-size: 18px; }
.logo-box { width: 34px; height: 34px; background: #ccf9ec; color: #0d7367; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 16px; }
.nav-menu { display: flex; align-items: center; gap: 28px; height: 100%; }
.nav-link { text-decoration: none; color: #4b5563; font-size: 14px; font-weight: 500; height: 100%; display: flex; align-items: center; border-bottom: 2px solid transparent; transition: 0.2s; }
.nav-link:hover, .nav-link.active { color: #0d7367; font-weight: 600; border-bottom-color: #0d7367; }
.user-pill { display: flex; align-items: center; gap: 8px; background: #fff; border: 1px solid #e5e7eb; border-radius: 999px; padding: 4px 14px 4px 5px; cursor: pointer; font-family: inherit; font-size: 13px; font-weight: 600; color: #111827; }
.avatar-circle { width: 28px; height: 28px; border-radius: 50%; background: #0d7367; color: #fff; font-size: 11px; display: flex; align-items: center; justify-content: center; }

/* Hero */
.hero { background-image: url('bromo.jpg'); background-size: cover; background-position: center; min-height: 360px; }
.hero-overlay { min-height: 360px; background: linear-gradient(to right, rgba(15,23,42,0.78) 0%, rgba(15,23,42,0.45) 55%, rgba(15,23,42,0.15) 100%); display: flex; align-items: center; }
.hero-content { max-width: 1120px; width: 100%; margin: 0 auto; padding: 0 24px 40px; color: #fff; }
.hero-title { font-size: 36px; font-weight: 700; letter-spacing: -0.5px; margin-bottom: 12px; }
.hero-subtitle { max-width: 520px; font-size: 15px; color: rgba(255,255,255,0.9); }

/* Floating Search Card */
.search-section { max-width: 1120px; margin: -38px auto 0; padding: 0 24px; position: relative; z-index: 10; }
.search-card { background: #fff; border: 1px solid #e5e7eb; border-radius: 12px; padding: 18px 20px; box-shadow: 0 10px 25px rgba(15,23,42,0.08); display: grid; grid-template-columns: 1.6fr 1fr 1fr auto; gap: 14px; align-items: end; }
.search-field label { display: block; font-size: 12px; font-weight: 600; color: #374151; margin-bottom: 6px; }
.search-field input, .search-field select { width: 100%; padding: 10px 12px; border: 1px solid #d1d5db; border-radius: 8px; font-size: 13px; font-family: inherit; background: #fff; outline: none; }
.search-field input:focus, .search-field select:focus { border-color: #0d7367; box-shadow: 0 0 0 3px rgba(13,115,103,0.14); }
.btn-search { padding: 10px 22px; background: #0d7367; color: #fff; border: none; border-radius: 8px; font-size: 13px; font-weight: 600; font-family: inherit; cursor: pointer; white-space: nowrap; transition: 0.2s; }
.btn-search:hover { background: #0a5a50; }

/* Destinasi Populer */
.container { max-width: 1120px; margin: 0 auto; padding: 48px 24px 64px; }
.section-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.section-title { font-size: 22px; font-weight: 700; color: #111827; }
.link-all { background: none; border: none; color: #0d7367; font-size: 13px; font-weight: 600; font-family: inherit; cursor: pointer; }
.link-all:hover { text-decoration: underline; }
.cards-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px; }
.tour-card { background: #fff; border: 1px solid #e5e7eb; border-radius: 12px; overflow: hidden; display: flex; flex-direction: column; transition: transform 0.2s, box-shadow 0.2s; }
.tour-card:hover { transform: translateY(-3px); box-shadow: 0 10px 24px rgba(15,23,42,0.08); }
.extra-card { display: none; } /* Sembunyikan kartu 4–8 di awal */
.card-image { position: relative; height: 185px; background: #e5e7eb; }
.card-image img { width: 100%; height: 100%; object-fit: cover; display: block; }
.seat-badge { position: absolute; top: 12px; left: 12px; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 700; }
.seat-warn { background: #fef3c7; color: #92400e; }
.seat-ok { background: #ccf9ec; color: #0f5f56; }
.card-body { padding: 16px; display: flex; flex-direction: column; flex: 1; }
.card-meta { font-size: 12px; color: #6b7280; margin-bottom: 6px; }
.card-title { font-size: 16px; font-weight: 700; color: #111827; margin-bottom: 18px; }
.card-footer { margin-top: auto; display: flex; align-items: flex-end; justify-content: space-between; padding-top: 12px; border-top: 1px solid #f3f4f6; }
.price-label { display: block; font-size: 11px; color: #6b7280; }
.price-value { font-size: 15px; font-weight: 700; color: #111827; }
.btn-detail { background: none; border: none; color: #0d7367; font-size: 13px; font-weight: 600; font-family: inherit; cursor: pointer; }
.btn-detail:hover { text-decoration: underline; }
.empty-msg { text-align: center; padding: 32px 16px; color: #6b7280; font-size: 14px; }

/* Cara Pesan */
.steps-section { margin-top: 52px; }
.steps-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-top: 18px; }
.step-card { background: #fff; border: 1px solid #e5e7eb; border-radius: 10px; padding: 20px; }
.step-num { width: 28px; height: 28px; background: #ccf9ec; color: #0d7367; border-radius: 6px; font-size: 13px; font-weight: 700; display: flex; align-items: center; justify-content: center; margin-bottom: 12px; }
.step-title { font-size: 15px; font-weight: 700; margin-bottom: 6px; }
.step-desc { font-size: 13px; color: #6b7280; }

/* Footer */
.footer { background: #0f172a; color: #cbd5e1; padding: 48px 24px 24px; }
.footer-container { max-width: 1120px; margin: 0 auto; }
.footer-grid { display: grid; grid-template-columns: 1.5fr 1fr 1fr 1fr; gap: 32px; padding-bottom: 32px; border-bottom: 1px solid rgba(255,255,255,0.12); }
.footer-brand, .footer-heading { color: #fff; font-size: 14px; font-weight: 700; margin-bottom: 12px; }
.footer-text { font-size: 13px; color: #94a3b8; max-width: 260px; }
.footer-links { list-style: none; display: flex; flex-direction: column; gap: 8px; font-size: 13px; color: #94a3b8; }
.footer-links a { color: #94a3b8; text-decoration: none; }
.footer-links a:hover { color: #fff; }
.footer-bottom { padding-top: 20px; font-size: 12px; color: #64748b; }

/* Modal Detail Paket */
.modal-backdrop { position: fixed; inset: 0; background: rgba(15,23,42,0.6); display: flex; align-items: center; justify-content: center; padding: 20px; z-index: 100; }
.modal-backdrop[hidden] { display: none; }
.modal-box { background: #fff; border-radius: 12px; max-width: 460px; width: 100%; padding: 26px; position: relative; }
.modal-box .seat-badge { position: static; display: inline-block; }
.modal-close { position: absolute; top: 14px; right: 16px; background: none; border: none; font-size: 24px; color: #6b7280; cursor: pointer; }
.modal-title { font-size: 20px; font-weight: 700; margin-bottom: 8px; }
.modal-desc { font-size: 14px; color: #4b5563; margin-bottom: 22px; }
.modal-actions { display: flex; align-items: center; justify-content: space-between; padding-top: 16px; border-top: 1px solid #e5e7eb; }

/* Responsif */
@media (max-width: 900px) {
  .search-card, .cards-grid, .steps-grid, .footer-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 640px) {
  .nav-menu { display: none; }
  .hero-title { font-size: 26px; }
  .search-card, .cards-grid, .steps-grid, .footer-grid { grid-template-columns: 1fr; }
}
```

---

## 4. Logika JavaScript (`homepage.js`)

```javascript
const searchForm = document.getElementById('searchForm');
const searchDest = document.getElementById('searchDest');
const searchMonth = document.getElementById('searchMonth');
const searchDuration = document.getElementById('searchDuration');
const tourCards = document.querySelectorAll('.tour-card');
const emptyMsg = document.getElementById('emptyMsg');
const seeAllBtn = document.getElementById('seeAllBtn');

const detailModal = document.getElementById('detailModal');
const closeModalBtn = document.getElementById('closeModalBtn');
const modalTitle = document.getElementById('modalTitle');
const modalLocation = document.getElementById('modalLocation');
const modalDesc = document.getElementById('modalDesc');
const modalPrice = document.getElementById('modalPrice');
const modalSeats = document.getElementById('modalSeats');
const bookNowBtn = document.getElementById('bookNowBtn');

// Sakelar: false = tampil 3 kartu, true = tampil 8 kartu
let showAll = false;

function filterPackages() {
  const keyword = searchDest.value.toLowerCase().trim();
  const month = searchMonth.value;
  const duration = searchDuration.value;
  const sedangCari = keyword !== '' || month !== 'semua' || duration !== 'semua';
  let visibleCount = 0;

  tourCards.forEach((card) => {
    const matchDest = !keyword || card.dataset.dest.includes(keyword);
    const matchMonth = month === 'semua' || card.dataset.month === month;
    const matchDuration = duration === 'semua' || card.dataset.duration === duration;
    const bolehTampil = !card.classList.contains('extra-card') || showAll || sedangCari;

    if (matchDest && matchMonth && matchDuration && bolehTampil) {
      card.style.display = 'flex';
      visibleCount++;
    } else {
      card.style.display = 'none';
    }
  });

  emptyMsg.hidden = visibleCount > 0;
}

searchForm.addEventListener('submit', (event) => {
  event.preventDefault();
  filterPackages();
  document.getElementById('katalog').scrollIntoView({ behavior: 'smooth' });
});

seeAllBtn.addEventListener('click', () => {
  showAll = !showAll;
  searchDest.value = '';
  searchMonth.value = 'semua';
  searchDuration.value = 'semua';
  seeAllBtn.textContent = showAll ? 'Tampilkan Sedikit ↑' : 'Lihat Semua Paket (8) →';
  filterPackages();
});

let selectedPackage = '';
document.querySelectorAll('.btn-detail').forEach((btn) => {
  btn.addEventListener('click', () => {
    const card = btn.closest('.tour-card');
    selectedPackage = card.dataset.title;
    modalTitle.textContent = card.dataset.title;
    modalLocation.textContent = card.dataset.location;
    modalDesc.textContent = card.dataset.desc;
    modalPrice.textContent = card.dataset.price;
    modalSeats.textContent = card.dataset.seats;
    detailModal.hidden = false;
  });
});

closeModalBtn.addEventListener('click', () => (detailModal.hidden = true));
detailModal.addEventListener('click', (e) => {
  if (e.target === detailModal) detailModal.hidden = true;
});

bookNowBtn.addEventListener('click', () => {
  detailModal.hidden = true;
  alert(`Lanjut ke formulir pemesanan untuk: ${selectedPackage}`);
});

document.querySelectorAll('.footer-filter').forEach((link) => {
  link.addEventListener('click', () => {
    searchDest.value = link.dataset.keyword;
    searchMonth.value = 'semua';
    searchDuration.value = 'semua';
    filterPackages();
  });
});

document.querySelectorAll('[data-page]').forEach((link) => {
  link.addEventListener('click', (e) => {
    e.preventDefault();
    alert(`Halaman "${link.dataset.page}" akan dihubungkan pada tahap berikutnya.`);
  });
});

document.getElementById('profileBtn').addEventListener('click', () => {
  if (confirm('Kembali ke halaman Login?')) window.location.href = 'index.html';
});
```

---

## 5. Checklist Pengujian

| Aksi | Hasil yang Diharapkan |
| :--- | :--- |
| Buka `homepage.html` pertama kali | Tampil 3 kartu populer (*Labuan Bajo, Raja Ampat, Nusa Penida*) |
| Klik **Lihat Semua Paket (8) →** | Muncul semua 8 kartu; tombol berubah jadi **Tampilkan Sedikit ↑** |
| Ketik `"Derawan"` → klik **Cari Paket** | Langsung menemukan *Pulau Derawan & Kakaban 4H3M* |
| Klik **Detail paket →** | Popup detail terbuka dengan harga, sisa kursi, & tombol **Pesan Sekarang** |
| Klik destinasi di Footer | Otomatis memfilter kartu tersebut di katalog |
