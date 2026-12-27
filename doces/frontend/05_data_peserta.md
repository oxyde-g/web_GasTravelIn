# Frontend 05 — Data Peserta (Booking)

**Layar Stitch:** Data Peserta — Open Trip Labuan Bajo 3H2M (`screens/booking-participants/BookingParticipants.html`)  
**Route:** `GET /booking/<package_id>?schedule_id=<id>` (wajib login)  
**File:** `templates/booking.html`, `static/css/booking.css`, `static/js/booking.js`  
**Pasangan Backend:** [`../backend/05_booking_dan_pembayaran.md`](../backend/05_booking_dan_pembayaran.md)  
**Kontrak lengkap:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md) bagian 6  
**Ringkasan desain:** [`../DESIGN_STITCH.md`](../DESIGN_STITCH.md) bagian 5

> Desain mengikuti Stitch, dengan brand **GasTravelIn**, navbar kanan memakai **akun user seperti homepage** (bukan tulisan Admin Panel), dan data dikirim ke Flask `POST /api/bookings` (bukan `localStorage`).

## Yang dipelajari
- Form dinamis berdasarkan jumlah peserta (render kartu peserta dengan DOM).
- Counter jumlah peserta (− / +) dengan batas 1–10 dan sisa kursi.
- Mengumpulkan data form menjadi array of object `participants`.
- `fetch` POST JSON + menangani response `201/400/409`.
- Validasi di browser (UX) vs validasi di server (keamanan).
- Mempertahankan data yang sudah diketik saat jumlah peserta berubah.

## 1. Data dari Server (Jinja)

Route `GET /booking/<package_id>?schedule_id=<id>` merender `booking.html` dengan:

- `pkg`: `{ id, title, location, duration, price, image }`
- `schedule`: `{ id, label, seats_left }`
- `nama_user`: nama user login untuk navbar

Kalau backend mengirim nama user dengan variabel `nama`, pakai fallback `{{ nama_user or nama or 'Traveler' }}`.

## 2. Struktur Tampilan (sesuai Stitch)

1. **Navbar sticky** — logo `GT` + **GasTravelIn**, menu `Beranda` (`/dashboard`) dan `Katalog Paket` (`/dashboard#katalog`), kanan **akun user** (`.user-pill` + `.avatar-circle` inisial + nama) dan link **Keluar** (`/logout`).
2. **Breadcrumb** — `Beranda / {{ pkg.title }} / Data Peserta` (`{{ pkg.title }}` link ke `/paket/{{ pkg.id }}`).
3. **Page head**:
   - Kiri: judul `Jumlah & Data Peserta`, subjudul `Maksimal 10 peserta per 1 kali pemesanan untuk penerbitan e-tiket.`
   - Kanan: stepper `1 Data Peserta › 2 Pembayaran` (badge langkah 1 aktif warna primary, langkah 2 abu-abu).
4. **Layout grid `1.8fr 1fr`**:
   - **Kolom kiri (`.stack`)**:
     - Kartu counter: teks `Jumlah Peserta`, info `Sisa {{ schedule.seats_left }} kursi • Maksimal 10 orang per pemesanan.`, tombol bulat persegi `−`, angka jumlah, tombol `+`.
     - Kartu peserta dibuat dinamis oleh JS. Tiap kartu:
       - Header: `Peserta N`; khusus peserta 1 ada badge mint `Pemesan Utama`.
       - Field: **Nama Lengkap** (span 2 kolom, placeholder `Sesuai KTP / Paspor`), **Email** (`nama@email.com`), **Nomor Telepon / WhatsApp** (`0812-xxxx-xxxx`).
       - Tidak ada field NIK/no_identitas dan tidak ada bagian kontak terpisah.
   - **Kolom kanan (`.summary-card`, sticky)**:
     - Judul `Ringkasan Pemesanan`.
     - Info paket: thumbnail 76×60, nama paket, jadwal (`schedule.label`), jumlah peserta (warna primary).
     - Baris `Rp harga × N peserta` dan subtotal.
     - Garis pemisah + baris `Total Tagihan` (angka besar warna primary).
     - Elemen error (tersembunyi) untuk pesan gagal dari server.
     - Tombol **Lanjut ke Pembayaran →** lebar penuh.
5. **Footer gelap** — `© 2026 GasTravelIn` dan `Data Peserta Pemesanan`.

### Perbedaan dengan Stitch

| Bagian | Stitch | Aplikasi |
| :--- | :--- | :--- |
| Navbar kanan | Admin Panel | Akun user seperti homepage + Keluar |
| Link Katalog Paket | `HomepageCatalog.html` | `/dashboard#katalog` |
| Counter | Link pindah halaman | Tombol JS yang menambah/mengurangi kartu |
| Data peserta | Hardcode Rizky/Nadia | Input user, dinamis 1–10 |
| Submit | Form GET ke PaymentSimulation | `fetch POST /api/bookings` lalu redirect ke `data.redirect_url` |
| Batas peserta | 10 | `min(10, schedule.seats_left)` |

### Design token Stitch

`--bg: #f8faf9`, `--surface: #ffffff`, `--surface-subtle: #f1f5f9`, `--primary: #0f766e`, `--primary-hover: #0d5f59`, `--primary-soft: #ccfbf1`, `--primary-soft-text: #115e59`, `--text: #0f172a`, `--text-muted: #64748b`, `--border: #e2e8f0`, `--danger: #dc2626`; radius `8px`/`6px`; font `Plus Jakarta Sans`.

## 3. Contoh HTML (`templates/booking.html`)

```html
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Data Peserta — {{ pkg.title }} — GasTravelIn</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='css/booking.css') }}">
</head>
<body>

  <header class="navbar">
    <div class="container nav-inner">
      <a href="/dashboard" class="brand">
        <span class="brand-icon">GT</span>
        <span>GasTravelIn</span>
      </a>

      <nav class="nav-links" aria-label="Navigasi utama">
        <a href="/dashboard">Beranda</a>
        <a href="/dashboard#katalog" class="active">Katalog Paket</a>
      </nav>

      <div class="nav-actions">
        <span class="user-pill">
          <span class="avatar-circle">{{ ((nama_user or nama or 'Traveler')[:2])|upper }}</span>
          <span>{{ nama_user or nama or 'Traveler' }}</span>
        </span>
        <a href="/logout" class="link-logout">Keluar</a>
      </div>
    </div>
  </header>

  <main class="container main">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <a href="/dashboard">Beranda</a> /
      <a href="/paket/{{ pkg.id }}">{{ pkg.title }}</a> /
      <strong>Data Peserta</strong>
    </nav>

    <div class="page-head">
      <div>
        <h1>Jumlah &amp; Data Peserta</h1>
        <p class="sub">Maksimal 10 peserta per 1 kali pemesanan untuk penerbitan e-tiket.</p>
      </div>
      <div class="stepper">
        <span class="step-badge step-active">1</span> Data Peserta
        <span class="step-sep">›</span>
        <span class="step-badge step-idle">2</span> Pembayaran
      </div>
    </div>

    <form id="bookingForm" class="layout" novalidate
      data-package-id="{{ pkg.id }}"
      data-schedule-id="{{ schedule.id }}"
      data-price="{{ pkg.price }}"
      data-seats-left="{{ schedule.seats_left }}">

      <div class="stack" id="bookingStack">
        <section class="card stepper-row" id="counterCard">
          <div>
            <strong>Jumlah Peserta</strong>
            <p class="sub">Sisa {{ schedule.seats_left }} kursi • Maksimal 10 orang per pemesanan.</p>
          </div>
          <div class="counter">
            <button type="button" id="minusBtn" class="btn-icon" aria-label="Kurangi peserta">−</button>
            <span class="count-num tabular" id="countNum">1</span>
            <button type="button" id="plusBtn" class="btn-icon" aria-label="Tambah peserta">+</button>
          </div>
        </section>
        <!-- Kartu peserta di-render oleh booking.js -->
      </div>

      <aside class="card summary-card">
        <h2>Ringkasan Pemesanan</h2>
        <div class="summary-pkg">
          <img src="{{ url_for('static', filename='img/' ~ (pkg.image if pkg.image is defined and pkg.image else 'labuan_bajo.jpg')) }}" alt="{{ pkg.title }}">
          <div>
            <strong>{{ pkg.title }}</strong>
            <div class="sub tabular">{{ schedule.label }}</div>
            <div class="summary-pax" id="summaryPax">1 Peserta</div>
          </div>
        </div>

        <div class="row-between">
          <span class="sub tabular" id="summaryCalc">Rp {{ "{:,.0f}".format(pkg.price)|replace(',', '.') }} × 1 peserta</span>
          <strong class="tabular" id="summarySubtotal">Rp {{ "{:,.0f}".format(pkg.price)|replace(',', '.') }}</strong>
        </div>

        <div class="row-between total-row">
          <strong>Total Tagihan</strong>
          <strong class="tabular total-value" id="summaryTotal">Rp {{ "{:,.0f}".format(pkg.price)|replace(',', '.') }}</strong>
        </div>

        <p id="bookingError" class="form-error" hidden></p>
        <button type="submit" id="submitBtn" class="btn-primary">Lanjut ke Pembayaran →</button>
      </aside>
    </form>
  </main>

  <footer class="footer">
    <div class="container footer-inner">
      <span>© 2026 GasTravelIn</span>
      <span>Data Peserta Pemesanan</span>
    </div>
  </footer>

  <script src="{{ url_for('static', filename='js/booking.js') }}"></script>
</body>
</html>
```

## 4. CSS Penting (`static/css/booking.css`)

```css
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
  --bg: #f8faf9;
  --surface: #ffffff;
  --surface-subtle: #f1f5f9;
  --primary: #0f766e;
  --primary-hover: #0d5f59;
  --primary-soft: #ccfbf1;
  --primary-soft-text: #115e59;
  --danger: #dc2626;
  --text: #0f172a;
  --text-muted: #64748b;
  --border: #e2e8f0;
  --radius: 8px;
  --radius-sm: 6px;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
  background: var(--bg);
  color: var(--text);
  font-size: 14px;
  line-height: 1.5;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.tabular { font-variant-numeric: tabular-nums; }
.container { max-width: 1200px; width: 100%; margin: 0 auto; padding: 0 24px; }

/* Navbar + akun user (sama seperti homepage) */
.navbar { position: sticky; top: 0; z-index: 30; background: var(--surface); border-bottom: 1px solid var(--border); }
.nav-inner { height: 64px; display: flex; align-items: center; justify-content: space-between; gap: 20px; }
.brand { display: inline-flex; align-items: center; gap: 10px; text-decoration: none; color: inherit; font-weight: 700; font-size: 18px; }
.brand-icon {
  width: 34px; height: 34px; border-radius: var(--radius-sm);
  background: var(--primary-soft); border: 1px solid var(--border);
  color: var(--primary); display: inline-flex; align-items: center; justify-content: center; font-weight: 700;
}
.nav-links { display: flex; gap: 24px; }
.nav-links a { text-decoration: none; color: var(--text-muted); font-weight: 600; padding: 18px 0; border-bottom: 2px solid transparent; }
.nav-links a:hover, .nav-links a.active { color: var(--primary); border-bottom-color: var(--primary); }
.nav-actions { display: flex; align-items: center; gap: 12px; }
.user-pill {
  display: inline-flex; align-items: center; gap: 8px; padding: 4px 12px 4px 4px;
  border-radius: 999px; border: 1px solid var(--border); background: var(--surface);
  font-size: 13px; font-weight: 600;
}
.avatar-circle {
  width: 28px; height: 28px; border-radius: 50%; background: var(--primary); color: #fff;
  font-size: 11px; display: inline-flex; align-items: center; justify-content: center;
}
.link-logout { color: var(--text-muted); font-size: 13px; font-weight: 600; text-decoration: none; }
.link-logout:hover { color: var(--primary); }

.main { padding: 28px 0 56px; flex: 1; }
.breadcrumb { display: flex; flex-wrap: wrap; gap: 8px; font-size: 13px; color: var(--text-muted); margin-bottom: 16px; }
.breadcrumb a { color: var(--text-muted); text-decoration: none; }
.breadcrumb strong { color: var(--text); }

.page-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 16px; margin-bottom: 24px; }
h1 { font-size: 24px; font-weight: 700; }
.sub { color: var(--text-muted); font-size: 13px; }

.stepper {
  display: inline-flex; align-items: center; gap: 10px;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius-sm); padding: 8px 14px; font-size: 13px; font-weight: 600;
}
.step-badge { width: 22px; height: 22px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 700; }
.step-active { background: var(--primary); color: #fff; }
.step-idle { background: var(--surface-subtle); color: var(--text); border: 1px solid var(--border); }
.step-sep { color: var(--text-muted); }

.layout { display: grid; grid-template-columns: 1.8fr 1fr; gap: 28px; align-items: start; }
.stack { display: flex; flex-direction: column; gap: 18px; }
.card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 20px; }

.stepper-row { display: flex; align-items: center; justify-content: space-between; gap: 16px; }
.counter { display: inline-flex; align-items: center; gap: 12px; }
.btn-icon {
  width: 38px; height: 38px; border-radius: var(--radius-sm); border: 1px solid var(--border);
  background: var(--surface); font-family: inherit; font-size: 18px; font-weight: 700;
  color: var(--text); display: inline-flex; align-items: center; justify-content: center; cursor: pointer;
}
.btn-icon:hover { border-color: var(--primary); color: var(--primary); }
.btn-icon:disabled { opacity: .4; cursor: not-allowed; }
.count-num { font-size: 20px; font-weight: 700; min-width: 28px; text-align: center; }

.card-head {
  display: flex; justify-content: space-between; align-items: center;
  padding-bottom: 12px; border-bottom: 1px solid var(--border); margin-bottom: 14px;
}
.badge-teal { background: var(--primary-soft); color: var(--primary-soft-text); padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }

.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.span-2 { grid-column: span 2; }
label.field { display: flex; flex-direction: column; gap: 5px; font-size: 13px; font-weight: 600; }
input {
  width: 100%; padding: 9px 12px; border: 1px solid var(--border);
  border-radius: var(--radius-sm); font-family: inherit; font-size: 14px; color: var(--text); background: var(--surface);
}
input:focus { outline: none; border-color: var(--primary); box-shadow: 0 0 0 3px rgba(15, 118, 110, .14); }

.summary-card { position: sticky; top: 84px; display: flex; flex-direction: column; gap: 16px; }
.summary-card h2 { font-size: 18px; }
.summary-pkg { display: flex; gap: 12px; padding-bottom: 14px; border-bottom: 1px solid var(--border); }
.summary-pkg img { width: 76px; height: 60px; object-fit: cover; border-radius: var(--radius-sm); border: 1px solid var(--border); }
.summary-pax { color: var(--primary); font-weight: 600; font-size: 13px; }
.row-between { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; }
.total-row { padding-top: 12px; border-top: 1px solid var(--border); }
.total-value { font-size: 20px; color: var(--primary); }

.form-error {
  color: var(--danger); background: #fee2e2; border: 1px solid #fecaca;
  border-radius: var(--radius-sm); padding: 8px 10px; font-size: 13px; font-weight: 500;
}
.btn-primary {
  display: inline-flex; justify-content: center; align-items: center; width: 100%;
  padding: 11px 16px; border: none; border-radius: var(--radius-sm);
  background: var(--primary); color: #fff; font-family: inherit; font-size: 14px; font-weight: 600; cursor: pointer;
}
.btn-primary:hover { background: var(--primary-hover); }
.btn-primary:disabled { opacity: .65; cursor: not-allowed; }

.footer { background: #0f172a; color: #fff; padding: 28px 0; font-size: 13px; }
.footer-inner { display: flex; justify-content: space-between; gap: 12px; }

@media (max-width: 900px) {
  .layout, .form-grid { grid-template-columns: 1fr; }
  .span-2 { grid-column: span 1; }
  .summary-card { position: static; }
  .nav-links { display: none; }
}
```

## 5. Alur JavaScript (`static/js/booking.js`)

1. Ambil `packageId`, `scheduleId`, `pricePerPerson`, `seatsLeft` dari `data-*` pada `#bookingForm`.
2. Hitung `maxPax = Math.min(10, seatsLeft)`, minimal `1`.
3. `renderParticipants()`:
   - Simpan dulu isi input kartu peserta yang ada ke array `savedValues` (supaya ketikan tidak hilang saat tambah/kurang peserta).
   - Hapus kartu `.participant-card` lama, pertahankan kartu counter.
   - Buat ulang kartu `Peserta 1..paxCount`; peserta 1 diberi badge `Pemesan Utama`.
   - Update angka counter, label peserta di ringkasan, subtotal (`harga × jumlah`), total tagihan, dan disable tombol −/＋ di batas.
4. Event tombol `#minusBtn` dan `#plusBtn`: ubah `paxCount` dalam batas lalu panggil `renderParticipants()`.
5. Saat submit:
   - `event.preventDefault()`, sembunyikan error.
   - Kumpulkan tiap kartu menjadi `{ nama, email, telepon }` (trim).
   - Validasi cepat: nama/email/telepon wajib, email mengandung `@`, jumlah peserta 1–10 dan ≤ `seatsLeft`.
   - Disable tombol submit.
   - `fetch('/api/bookings', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ package_id, schedule_id, participants }) })`.
   - Kalau `response.ok` → `window.location.href = data.redirect_url || '/pembayaran/' + data.booking_code`.
   - Kalau gagal → tampilkan `data.message` di `#bookingError`, aktifkan tombol lagi.

Contoh inti JS:

```js
const form = document.getElementById('bookingForm');
const packageId = form.dataset.packageId;
const scheduleId = form.dataset.scheduleId;
const pricePerPerson = Number(form.dataset.price) || 0;
const seatsLeft = Number(form.dataset.seatsLeft) || 0;
const maxPax = Math.min(10, seatsLeft);

let paxCount = 1;
let savedValues = [];

function formatRp(num) {
  return 'Rp ' + Number(num || 0).toLocaleString('id-ID');
}

function createParticipantCard(index, values) {
  const card = document.createElement('section');
  card.className = 'card participant-card';
  card.innerHTML = `
    <div class="card-head">
      <strong>Peserta ${index}</strong>
      ${index === 1 ? '<span class="badge-teal">Pemesan Utama</span>' : ''}
    </div>
    <div class="form-grid">
      <label class="field span-2">Nama Lengkap
        <input type="text" data-field="nama" placeholder="Sesuai KTP / Paspor" required>
      </label>
      <label class="field">Email
        <input type="email" data-field="email" placeholder="nama@email.com" required>
      </label>
      <label class="field">Nomor Telepon / WhatsApp
        <input type="tel" data-field="telepon" placeholder="0812-xxxx-xxxx" required>
      </label>
    </div>`;
  if (values) {
    card.querySelector('[data-field="nama"]').value = values.nama || '';
    card.querySelector('[data-field="email"]').value = values.email || '';
    card.querySelector('[data-field="telepon"]').value = values.telepon || '';
  }
  return card;
}
```

Lalu lanjutkan sendiri bagian `saveCurrentValues()`, `renderParticipants()`, event tombol, dan submit `fetch('/api/bookings')` sesuai alur di atas.

### Bentuk payload

```json
{
  "package_id": "<id>",
  "schedule_id": "<id>",
  "participants": [
    { "nama": "...", "email": "...", "telepon": "..." }
  ]
}
```

> Peserta pertama adalah pemesan utama. Metode & tipe pembayaran dipilih di halaman Simulasi Pembayaran, jadi tidak dikirim saat membuat booking. Backend otomatis membuat status `menunggu_pembayaran`.

## 6. Checklist
- [ ] Halaman terbuka hanya setelah login (route backend redirect ke `/login`).
- [ ] Navbar menampilkan **akun user seperti homepage** (bukan tulisan Admin Panel) + tombol Keluar.
- [ ] Breadcrumb menampilkan Beranda / nama paket (link ke detail) / Data Peserta.
- [ ] Stepper `1 Data Peserta › 2 Pembayaran` tampil benar.
- [ ] Counter peserta menambah/mengurangi kartu antara 1 sampai `min(10, sisa kursi)`; tombol nonaktif di batas.
- [ ] Data yang sudah diketik tidak hilang saat menambah/mengurangi peserta.
- [ ] Peserta 1 berlabel **Pemesan Utama**; tiap peserta punya input nama, email, telepon.
- [ ] Ringkasan total berubah saat jumlah peserta diubah (`harga × jumlah`).
- [ ] Submit berhasil → pindah ke `/pembayaran/<booking_code>`; tombol disabled saat request.
- [ ] Submit dengan kursi tidak cukup → pesan error dari server tampil, tidak pindah halaman.
- [ ] Data yang dikirim di Network tab (`F12 → Network`) sesuai payload di atas (tanpa field lama seperti `contact` / `no_identitas`).
- [ ] Tampilan rapi di HP (layout 1 kolom, summary di bawah).
