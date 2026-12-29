# Frontend 07 — Admin Dashboard

**Layar Stitch:** Admin Dashboard — NusaTrip (`screens/admin-dashboard/AdminDashboard.html`)  
**Route:** `GET /admin/dashboard` (wajib login, role `admin`)  
**File:** `templates/admin.html`, `static/css/admin.css`, `static/js/admin.js`  
**Pasangan Backend:** [`../backend/06_admin_dashboard.md`](../backend/06_admin_dashboard.md)  
**Kontrak lengkap:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md) bagian 7  
**Ringkasan desain:** [`../DESIGN_STITCH.md`](../DESIGN_STITCH.md) bagian 7

> Dokumen ini disesuaikan dengan desain Stitch. Bedanya dengan file Stitch: brand **NusaTrip → GasTravelIn**, akun admin diambil dari **session Flask** (bukan `localStorage`), dan semua data (statistik, paket, booking) diambil dari MongoDB lewat API `/api/admin/*` dan `/api/packages` (bukan data hardcode).

## Yang dipelajari
- Menyusun UI dashboard dari data JSON (`fetch` beberapa endpoint sekaligus dengan `Promise.all`).
- Render tabel secara dinamis dari array data + lookup relasi (`package_id` → nama paket).
- Form CRUD (tambah/edit/hapus paket) yang memanggil API.
- Mengubah status booking lewat `PATCH` dan menangani efeknya (kursi kembali saat `batal`).
- Membaca pesan error API `{ "message": "..." }` dan menampilkannya ke admin.
- Tab navigation sederhana (satu halaman, beberapa panel).
- Proteksi sebenarnya tetap di backend — frontend hanya menyembunyikan/menampilkan UI.

## 1. Perbedaan Desain Stitch vs Aplikasi

| Bagian | Di Stitch | Di aplikasi GasTravelIn |
| :--- | :--- | :--- |
| Brand | `N` / NusaTrip | `GT` / **GasTravelIn** |
| Sumber data admin | `localStorage` (`nusatrip_admin`) | Jinja: `nama_admin` / `nama_user` dari session Flask |
| Statistik & tabel | Hardcode | `GET /api/admin/stats`, `GET /api/packages`, `GET /api/admin/bookings` |
| Logout | Link ke `Login.html` + hapus localStorage | Link `/logout` → session Flask dihapus |
| Kembali ke beranda | Link ke `Homepage.html` | Link `/dashboard` |
| Form paket | Nama, Destinasi, Durasi, Harga | Ditambah **Bulan** & **Kapasitas Kursi** karena wajib di `POST /api/admin/packages` |
| Harga di form | Teks `2.450.000` | Teks, tapi diubah ke angka (`2450000`) sebelum dikirim |
| Hapus reservasi | Hapus baris + log | Tidak ada `DELETE` booking → ubah status ke `batal` (kursi otomatis kembali) |
| Edit nama pemesan | Bisa | Readonly di MVP; `PATCH` hanya mengubah `status` (dan `alasan`) |
| Log audit | Tabel log hardcode | Opsional; belum ada endpoint di kontrak MVP → sembunyikan dulu |
| Tab Jadwal & Pelanggan | Ada isi | Opsional; belum ada endpoint di kontrak MVP → jangan dimasukkan dulu |
| Pesan feedback | `showNotice()` | `showNotice()` dari response API (`data.message`) |

## 2. Data dari Server (Jinja)

Route `GET /admin/dashboard` merender `admin.html` dengan:

- `nama_admin` (nama admin dari session/DB; fallback `{{ nama_admin or nama_user or nama or 'Admin' }}`)

Data lain (statistik, paket, booking) **tidak dikirim lewat Jinja**, tapi di-`fetch` oleh `admin.js` saat halaman dimuat:

| Aksi | Endpoint | Response penting |
| :--- | :--- | :--- |
| Load statistik | `GET /api/admin/stats` | `{ total_packages, total_bookings, total_revenue, pending_bookings }` |
| Load daftar paket | `GET /api/packages` | `{ total, packages: [{ id, title, location, duration, month, price, seats, image, is_popular, ... }] }` |
| Load booking | `GET /api/admin/bookings` | `{ total, bookings: [{ booking_code, package_id, package_title, schedule_id, schedule_label, participants, participant_count, total_price, status, payment, ... }] }` |
| Tambah paket | `POST /api/admin/packages` | body JSON paket → `201 { message, id }` |
| Edit paket | `PUT /api/admin/packages/<id>` | body JSON field yang diubah → `200 { message }` |
| Hapus paket | `DELETE /api/admin/packages/<id>` | `200 { message }` |
| Ubah status booking | `PATCH /api/admin/bookings/<booking_code>/status` | body `{ status, alasan? }` → `200 { message, status }` |

Nilai `status` booking yang valid: `menunggu_pembayaran`, `dp`, `lunas`, `sudah_berangkat`, `batal`.  
Semua error API berformat `{ "message": "..." }` — tampilkan pesannya di `#globalNotice`.

## 3. Struktur Tampilan (sesuai Stitch)

1. **Sidebar kiri (240px)**:
   - Brand: ikon `GT` + **GasTravelIn** + tag kecil `Admin Panel`.
   - Menu tab: **Dashboard Ringkas**, **Kelola Paket**, **Reservasi & Log** (tab **Jadwal & Pelanggan** opsional, belum ada endpoint di kontrak MVP).
   - Bawah: kotak admin (avatar inisial + nama + role), tombol **Keluar & Login Ulang** (`/logout`), link **← Kembali ke Beranda** (`/dashboard`).
2. **Topbar**: judul tab aktif (berubah saat pindah tab) + pill `Sesi: <nama> (Admin)`.
3. **Konten**: banner notice `#globalNotice` (sukses/error dari API), lalu 3 panel tab:
   - **Tab 1 — Dashboard Ringkas**:
     - 4 kartu KPI: **Total Paket**, **Total Booking**, **Total Pendapatan**, **Menunggu Pembayaran**.
       *(Di Stitch labelnya Total Paket Aktif, Reservasi Aktif, Total Pelanggan, Catatan Log Audit; untuk MVP pakai 4 angka dari `/api/admin/stats`. Kalau mau label persis Stitch, tambah field pendukung di backend dulu.)*
     - Tabel **Reservasi Terbaru**: 3 booking teratas — kolom Kode, Pemesan, Paket, Jadwal, Total, Status. Tombol **Kelola Reservasi →** pindah ke tab Reservasi.
   - **Tab 2 — Kelola Paket**:
     - Form **Tambah / Edit Paket Wisata**: Nama Paket, Destinasi, Durasi (`2H1M` / `3H2M` / `4H3M`), Harga / Orang, **Bulan**, **Kapasitas Kursi** + tombol Reset / Simpan Paket. Ada input hidden `pkgEditId` untuk mode edit.
     - Tabel **Daftar Paket Wisata**: Nama, Destinasi, Durasi, Harga, Status, Aksi **Edit** / **Hapus**.
   - **Tab 3 — Reservasi & Log**:
     - Form **Edit Data Reservasi & Status Pembayaran**: Kode Booking (readonly), Nama Pemesan (readonly), Status (`Menunggu` / `DP 30%` / `Lunas` / `Sudah Berangkat` / `Batal`), Alasan Perubahan (opsional), tombol **Simpan & Catat Log**.
     - Tabel **Daftar Reservasi**: Kode, Pemesan, Paket, Jadwal, Total, Status, Aksi **Edit** (mengisi form di atas).
     - Tabel Log Audit opsional — sembunyikan dulu kalau belum ada endpoint log.

### Design token Stitch

`--bg: #f8faf9`, `--surface: #ffffff`, `--surface-subtle: #f1f5f9`, `--primary: #0f766e`, `--primary-hover: #0d5f59`, `--primary-soft: #ccfbf1`, `--primary-soft-text: #115e59`, `--accent-soft: #fef3c7`, `--accent-text: #92400e`, `--danger: #dc2626`, `--text: #0f172a`, `--text-muted: #64748b`, `--border: #e2e8f0`; radius `8px` (card) / `6px` (input, tombol); font `Plus Jakarta Sans`.

## 4. Contoh HTML (`templates/admin.html`)

```html
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Admin Panel — GasTravelIn</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='css/admin.css') }}">
</head>
<body>

  <div class="app">
    <aside class="sidebar">
      <div>
        <a href="/admin/dashboard" class="brand">
          <span class="brand-icon">GT</span>
          <div>
            <span class="brand-name">GasTravelIn</span>
            <span class="brand-tag">Admin Panel</span>
          </div>
        </a>

        <nav class="nav" aria-label="Navigasi admin">
          <button type="button" class="nav-btn active" data-tab="ringkasan">Dashboard Ringkas</button>
          <button type="button" class="nav-btn" data-tab="paket">Kelola Paket</button>
          <button type="button" class="nav-btn" data-tab="reservasi">Reservasi &amp; Log</button>
        </nav>
      </div>

      <div class="sidebar-footer">
        <div class="admin-box">
          <span class="avatar">{{ (nama_admin or nama_user or nama or 'Admin')[:2]|upper }}</span>
          <div>
            <span class="admin-name">{{ nama_admin or nama_user or nama or 'Admin' }}</span>
            <span class="admin-role">Admin</span>
          </div>
        </div>
        <a href="/logout" class="btn btn-sm">Keluar &amp; Login Ulang</a>
        <a href="/dashboard" class="btn btn-sm">← Kembali ke Beranda</a>
      </div>
    </aside>

    <div class="main-wrap">
      <header class="topbar">
        <h1 class="topbar-title" id="topbarTitle">Dashboard Operasional</h1>
        <div class="topbar-right">
          <span class="session-pill">Sesi: <strong>{{ nama_admin or nama_user or nama or 'Admin' }} (Admin)</strong></span>
        </div>
      </header>

      <main class="content">
        <div id="globalNotice" class="notice" role="status"></div>

        <!-- TAB 1: RINGKASAN -->
        <div id="tab-ringkasan" class="tab-panel active">
          <section class="kpi-grid">
            <div class="card">
              <span class="kpi-label">Total Paket</span>
              <span class="kpi-value tabular" id="kpiPkg">—</span>
              <span class="kpi-note">Sinkron ke Beranda</span>
            </div>
            <div class="card">
              <span class="kpi-label">Total Booking</span>
              <span class="kpi-value tabular" id="kpiBooking">—</span>
              <span class="kpi-note">Semua reservasi</span>
            </div>
            <div class="card">
              <span class="kpi-label">Total Pendapatan</span>
              <span class="kpi-value tabular" id="kpiRevenue">—</span>
              <span class="kpi-note">Dari booking tidak batal</span>
            </div>
            <div class="card">
              <span class="kpi-label">Menunggu Pembayaran</span>
              <span class="kpi-value tabular" id="kpiPending">—</span>
              <span class="kpi-note">Perlu verifikasi</span>
            </div>
          </section>

          <section class="section-col">
            <div class="section-head">
              <div>
                <h2 class="section-title">Reservasi Terbaru</h2>
                <p class="section-sub">Pantau status pembayaran dan kelola di tab Reservasi &amp; Log.</p>
              </div>
              <button type="button" class="btn btn-sm js-go-tab" data-tab="reservasi">Kelola Reservasi →</button>
            </div>
            <div class="table-box">
              <table>
                <thead>
                  <tr><th>Kode</th><th>Pemesan</th><th>Paket</th><th>Jadwal</th><th>Total</th><th>Status</th></tr>
                </thead>
                <tbody id="overviewBookingBody"></tbody>
              </table>
            </div>
          </section>
        </div>

        <!-- TAB 2: KELOLA PAKET -->
        <div id="tab-paket" class="tab-panel">
          <section class="card">
            <h2 class="section-title" id="pkgFormTitle">Tambah / Edit Paket Wisata</h2>
            <p class="section-sub" style="margin-bottom:14px;">Kelola paket wisata yang tampil di katalog pengguna.</p>
            <form id="pkgForm" class="form-grid">
              <input type="hidden" id="pkgEditId" value="">
              <label class="field">Nama Paket
                <input id="pkgName" type="text" placeholder="Contoh: Open Trip Labuan Bajo 3H2M" required>
              </label>
              <label class="field">Destinasi
                <input id="pkgLocation" type="text" placeholder="Contoh: Labuan Bajo, NTT" required>
              </label>
              <label class="field">Durasi
                <select id="pkgDuration">
                  <option value="2H1M">2H1M</option>
                  <option value="3H2M" selected>3H2M</option>
                  <option value="4H3M">4H3M</option>
                </select>
              </label>
              <label class="field">Harga / Orang (Rp)
                <input id="pkgPrice" type="text" placeholder="2.450.000" required>
              </label>
              <label class="field">Bulan
                <input id="pkgMonth" type="text" placeholder="Contoh: Desember" required>
              </label>
              <label class="field">Kapasitas Kursi
                <input id="pkgSeats" type="number" min="1" value="10" required>
              </label>
              <div class="form-actions">
                <button type="reset" id="pkgResetBtn" class="btn">Reset</button>
                <button type="submit" class="btn btn-primary">Simpan Paket</button>
              </div>
            </form>
          </section>

          <section class="section-col">
            <h2 class="section-title" id="pkgListTitle">Daftar Paket Wisata</h2>
            <div class="table-box">
              <table>
                <thead>
                  <tr><th>Nama Paket</th><th>Destinasi</th><th>Durasi</th><th>Harga / Orang</th><th>Status</th><th class="text-right">Aksi</th></tr>
                </thead>
                <tbody id="pkgBody"></tbody>
              </table>
            </div>
          </section>
        </div>

        <!-- TAB 3: RESERVASI & LOG -->
        <div id="tab-reservasi" class="tab-panel">
          <section class="card">
            <h2 class="section-title" style="margin-bottom:4px;">Edit Data Reservasi &amp; Status Pembayaran</h2>
            <p class="section-sub" style="margin-bottom:14px;">Pilih reservasi dari tabel di bawah untuk mengubah status. Perubahan tercatat lewat alasan.</p>
            <form id="resForm" class="form-grid">
              <label class="field">Kode Booking
                <input id="resCode" type="text" placeholder="Pilih dari tabel" readonly>
              </label>
              <label class="field">Nama Pemesan
                <input id="resName" type="text" placeholder="—" readonly>
              </label>
              <label class="field">Status Pembayaran
                <select id="resStatus">
                  <option value="menunggu_pembayaran">Menunggu</option>
                  <option value="dp">DP 30%</option>
                  <option value="lunas">Lunas</option>
                  <option value="sudah_berangkat">Sudah Berangkat</option>
                  <option value="batal">Batal</option>
                </select>
              </label>
              <label class="field">Alasan Perubahan
                <input id="resReason" type="text" placeholder="Misal: Verifikasi transfer lunas">
              </label>
              <div class="form-actions">
                <button type="submit" class="btn btn-primary">Simpan &amp; Catat Log</button>
              </div>
            </form>
          </section>

          <section class="section-col">
            <h2 class="section-title" id="bookingListTitle">Daftar Reservasi</h2>
            <div class="table-box">
              <table>
                <thead>
                  <tr><th>Kode</th><th>Pemesan</th><th>Paket</th><th>Jadwal</th><th>Total</th><th>Status</th><th class="text-right">Aksi</th></tr>
                </thead>
                <tbody id="bookingBody"></tbody>
              </table>
            </div>
          </section>
        </div>
      </main>
    </div>
  </div>

  <script src="{{ url_for('static', filename='js/admin.js') }}"></script>
</body>
</html>
```

## 5. CSS Penting (`static/css/admin.css`)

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
  --accent-soft: #fef3c7;
  --accent-text: #92400e;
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
}

.tabular { font-variant-numeric: tabular-nums; }
.app { display: flex; min-height: 100vh; }

/* Sidebar */
.sidebar {
  width: 240px; flex-shrink: 0; background: var(--surface); border-right: 1px solid var(--border);
  display: flex; flex-direction: column; justify-content: space-between;
}
.brand {
  height: 64px; padding: 0 18px; border-bottom: 1px solid var(--border);
  display: flex; align-items: center; gap: 10px; text-decoration: none; color: inherit;
}
.brand-icon {
  width: 32px; height: 32px; border-radius: var(--radius-sm); background: var(--primary-soft);
  border: 1px solid var(--border); display: inline-flex; align-items: center; justify-content: center;
  font-weight: 700; color: var(--primary);
}
.brand-name { font-weight: 700; font-size: 15px; display: block; line-height: 1.2; }
.brand-tag { font-size: 11px; font-weight: 600; color: var(--primary); }

.nav { padding: 12px; display: flex; flex-direction: column; gap: 4px; }
.nav-btn {
  display: flex; align-items: center; justify-content: space-between; width: 100%;
  padding: 9px 12px; border-radius: var(--radius-sm); border: none; background: transparent;
  color: var(--text-muted); font-family: inherit; font-weight: 500; font-size: 13px;
  text-align: left; cursor: pointer;
}
.nav-btn:hover { background: var(--bg); color: var(--text); }
.nav-btn.active { background: var(--primary-soft); color: var(--primary-soft-text); font-weight: 600; }

.sidebar-footer { padding: 14px; border-top: 1px solid var(--border); display: flex; flex-direction: column; gap: 8px; }
.admin-box {
  display: flex; align-items: center; gap: 10px; padding: 8px 10px;
  background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius-sm);
}
.avatar {
  width: 32px; height: 32px; border-radius: 50%; background: var(--primary); color: #fff;
  font-weight: 700; font-size: 12px; display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.admin-name { font-weight: 600; font-size: 13px; display: block; }
.admin-role { font-size: 11px; color: var(--text-muted); }

/* Main */
.main-wrap { flex: 1; min-width: 0; display: flex; flex-direction: column; }
.topbar {
  height: 64px; background: var(--surface); border-bottom: 1px solid var(--border);
  padding: 0 28px; display: flex; align-items: center; justify-content: space-between; gap: 16px;
}
.topbar-title { font-size: 18px; font-weight: 700; }
.topbar-right { display: flex; align-items: center; gap: 10px; }
.session-pill { padding: 5px 12px; border-radius: 999px; border: 1px solid var(--border); background: var(--bg); font-size: 12px; font-weight: 500; }

.content { padding: 28px; display: flex; flex-direction: column; gap: 24px; }
.tab-panel { display: none; flex-direction: column; gap: 24px; }
.tab-panel.active { display: flex; }
.section-col { display: flex; flex-direction: column; gap: 12px; }

.section-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; }
.section-title { font-size: 17px; font-weight: 700; }
.section-sub { font-size: 13px; color: var(--text-muted); margin-top: 2px; }

.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  padding: 8px 14px; border-radius: var(--radius-sm); border: 1px solid var(--border);
  background: var(--surface); color: var(--text); font-family: inherit; font-size: 13px; font-weight: 600;
  text-decoration: none; cursor: pointer;
}
.btn-primary { background: var(--primary); border-color: var(--primary); color: #fff; }
.btn-primary:hover { background: var(--primary-hover); }
.btn-danger { color: var(--danger); }
.btn:disabled { opacity: .6; cursor: not-allowed; }
.btn-sm { padding: 5px 10px; font-size: 12px; }

.kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; }
.card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 18px; }
.kpi-label { font-size: 12px; color: var(--text-muted); font-weight: 500; }
.kpi-value { font-size: 22px; font-weight: 700; margin-top: 6px; display: block; }
.kpi-note { font-size: 12px; color: var(--primary); margin-top: 4px; display: block; }

.form-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; align-items: end; }
label.field { display: flex; flex-direction: column; gap: 5px; font-size: 12px; font-weight: 600; color: var(--text-muted); }
input, select {
  width: 100%; padding: 8px 10px; border: 1px solid var(--border); border-radius: var(--radius-sm);
  font-family: inherit; font-size: 13px; color: var(--text); background: var(--surface);
}
input:focus, select:focus { outline: none; border-color: var(--primary); box-shadow: 0 0 0 3px rgba(15, 118, 110, .14); }
input[readonly] { background: var(--bg); color: var(--text-muted); }
.form-actions { grid-column: 1 / -1; display: flex; gap: 8px; justify-content: flex-end; }

.table-box { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); overflow-x: auto; }
table { width: 100%; border-collapse: collapse; text-align: left; }
th { background: var(--bg); border-bottom: 1px solid var(--border); padding: 11px 16px; font-size: 12px; font-weight: 600; color: var(--text-muted); }
td { padding: 12px 16px; border-bottom: 1px solid var(--border); font-size: 13px; vertical-align: middle; }
tr:last-child td { border-bottom: none; }
.text-right { text-align: right; }
.actions { display: inline-flex; gap: 6px; justify-content: flex-end; }
.empty { text-align: center; color: var(--text-muted); padding: 18px; }

.badge { display: inline-flex; align-items: center; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; white-space: nowrap; }
.badge-teal { background: var(--primary-soft); color: var(--primary-soft-text); }
.badge-amber { background: var(--accent-soft); color: var(--accent-text); }
.badge-neutral { background: var(--surface-subtle); color: #334155; }
.badge-danger { background: #fee2e2; color: #b91c1c; }

.notice {
  padding: 10px 14px; border-radius: var(--radius-sm); background: var(--primary-soft);
  color: var(--primary-soft-text); font-size: 13px; font-weight: 600; display: none;
}
.notice.show { display: block; }
.notice.notice-error { background: #fee2e2; color: #b91c1c; }

@media (max-width: 1024px) {
  .kpi-grid, .form-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

@media (max-width: 768px) {
  .app { flex-direction: column; }
  .sidebar { width: 100%; border-right: none; border-bottom: 1px solid var(--border); }
  .nav { flex-direction: row; overflow-x: auto; }
  .nav-btn { width: auto; white-space: nowrap; }
  .sidebar-footer { flex-direction: row; flex-wrap: wrap; align-items: center; }
  .topbar { padding: 0 18px; }
  .content { padding: 18px; }
  .form-grid { grid-template-columns: 1fr; }
}
```

## 6. Alur JavaScript (`static/js/admin.js`)

1. **State & helper**: simpan `packages = []`, `bookings = []`; buat `formatRp()`, `esc()` (escape HTML untuk data dari DB), `showNotice()` (tampil 3 detik, warna merah kalau error), dan `api(url, options)` yang membungkus `fetch` + parsing JSON + melempar `Error(data.message)` saat `!response.ok`.
2. **Tab navigation**: klik `.nav-btn` / `.js-go-tab` → toggle class `.active` pada tombol dan panel `#tab-<nama>`, ganti `#topbarTitle` sesuai judul tab.
3. **`muatDashboard()`**: `Promise.all([fetch('/api/admin/stats'), fetch('/api/packages'), fetch('/api/admin/bookings')])` → simpan package & booking ke state, lalu render semuanya. Kalau gagal, tampilkan pesan error di `#globalNotice`.
4. **`renderStats(stats)`**: isi 4 KPI (`total_packages`, `total_bookings`, `formatRp(total_revenue)`, `pending_bookings`).
5. **`renderPackages()`**: isi `#pkgBody` dari state. Tiap baris punya tombol Edit & Hapus dengan `data-id`. Status badge: `Populer` kalau `is_popular`, selain itu `Aktif`.
6. **`renderBookings()`**: isi `#bookingBody` dan 3 baris pertama ke `#overviewBookingBody`. Pemesan = `participants[0].nama`; nama paket pakai `booking.package_title` (atau lookup `state.packages` lewat `package_id`); jadwal pakai `booking.schedule_label` (atau `schedule_id`). Badge status:
   - `menunggu_pembayaran`, `dp` → `badge-amber`
   - `lunas`, `sudah_berangkat` → `badge-teal`
   - `batal` → `badge-danger`
7. **Form paket (`#pkgForm`)**:
   - Harga dari input teks `2.450.000` dibersihkan dulu: `Number(value.replace(/[^\d]/g, ''))` → kirim angka `2450000`.
   - Kalau `#pkgEditId` kosong → `POST /api/admin/packages`; kalau ada isinya → `PUT /api/admin/packages/<id>`.
   - Body minimal: `{ title, location, duration, month, price, seats }` (field lain memakai default backend).
   - Sukses → reset form, `muatDashboard()` lagi.
   - Tombol Edit di tabel mengisi form (termasuk `#pkgEditId`) dan fokus ke Nama Paket; tombol Reset mengosongkan `#pkgEditId` dan judul form.
   - Tombol Hapus: `confirm('Hapus paket "..."?')` → `DELETE /api/admin/packages/<id>` → refresh.
8. **Form reservasi (`#resForm`)**:
   - Tombol Edit di tabel booking mengisi `#resCode`, `#resName`, `#resStatus` dari booking terpilih.
   - Submit → `PATCH /api/admin/bookings/<code>/status` body `{ status, alasan }` (kirim `alasan` hanya kalau diisi) → refresh semua data (karena status `batal` mengembalikan kursi dan memengaruhi stats).
9. **Semua request**: disable tombol submit saat proses (opsional tapi disarankan), tangani error jaringan (`catch`) dengan pesan di notice.

Contoh inti JS:

```js
(function () {
  const noticeEl = document.getElementById('globalNotice');
  const state = { packages: [], bookings: [] };

  const STATUS_LABEL = {
    menunggu_pembayaran: 'Menunggu',
    dp: 'DP 30%',
    lunas: 'Lunas',
    sudah_berangkat: 'Sudah Berangkat',
    batal: 'Batal',
  };
  const STATUS_BADGE = {
    menunggu_pembayaran: 'badge-amber',
    dp: 'badge-amber',
    lunas: 'badge-teal',
    sudah_berangkat: 'badge-teal',
    batal: 'badge-danger',
  };
  const TAB_TITLES = {
    ringkasan: 'Dashboard Operasional',
    paket: 'Kelola Paket Wisata',
    reservasi: 'Reservasi, Pembayaran & Log Audit',
  };

  let noticeTimer = null;

  function formatRp(num) {
    return 'Rp ' + Number(num || 0).toLocaleString('id-ID');
  }

  function esc(value) {
    return String(value ?? '').replace(/[&<>"']/g, (ch) => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
    })[ch]);
  }

  function showNotice(message, isError = false) {
    noticeEl.textContent = message;
    noticeEl.classList.toggle('notice-error', isError);
    noticeEl.classList.add('show');
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => noticeEl.classList.remove('show'), 3500);
  }

  async function api(url, options = {}) {
    const opts = Object.assign({}, options);
    if (opts.body) {
      opts.headers = Object.assign({ 'Content-Type': 'application/json' }, opts.headers || {});
    }
    const res = await fetch(url, opts);
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.message || data.error || 'Permintaan gagal.');
    return data;
  }

  // ---------- Tab navigation ----------
  function switchTab(tabId) {
    document.querySelectorAll('.nav-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.tab === tabId);
    });
    document.querySelectorAll('.tab-panel').forEach((panel) => {
      panel.classList.toggle('active', panel.id === 'tab-' + tabId);
    });
    document.getElementById('topbarTitle').textContent = TAB_TITLES[tabId] || 'Admin Panel';
  }

  document.querySelectorAll('.nav-btn, .js-go-tab').forEach((btn) => {
    btn.addEventListener('click', () => switchTab(btn.dataset.tab));
  });

  // ---------- Render ----------
  function renderStats(stats) {
    document.getElementById('kpiPkg').textContent = (stats.total_packages || 0) + ' Paket';
    document.getElementById('kpiBooking').textContent = (stats.total_bookings || 0) + ' Booking';
    document.getElementById('kpiRevenue').textContent = formatRp(stats.total_revenue);
    document.getElementById('kpiPending').textContent = (stats.pending_bookings || 0) + ' Booking';
  }

  function renderPackages() {
    const body = document.getElementById('pkgBody');
    document.getElementById('pkgListTitle').textContent =
      'Daftar Paket Wisata (' + state.packages.length + ')';

    if (!state.packages.length) {
      body.innerHTML = '<tr><td colspan="6" class="empty">Belum ada paket wisata.</td></tr>';
      return;
    }

    body.innerHTML = state.packages.map((p) => `
      <tr>
        <td><strong>${esc(p.title)}</strong></td>
        <td>${esc(p.location)}</td>
        <td>${esc(p.duration)}</td>
        <td class="tabular"><strong>${formatRp(p.price)}</strong></td>
        <td><span class="badge badge-teal">${p.is_popular ? 'Populer' : 'Aktif'}</span></td>
        <td class="text-right"><div class="actions">
          <button type="button" class="btn btn-sm btn-edit-pkg" data-id="${esc(p.id)}">Edit</button>
          <button type="button" class="btn btn-sm btn-danger btn-del-pkg" data-id="${esc(p.id)}">Hapus</button>
        </div></td>
      </tr>`).join('');
  }

  function bookingRow(b, withAction) {
    const pemesan = (b.participants && b.participants[0] && b.participants[0].nama) || '-';
    const pkg = state.packages.find((p) => p.id === b.package_id);
    const paket = b.package_title || (pkg && pkg.title) || '-';
    const jadwal = b.schedule_label || b.schedule_id || '-';
    const status = b.status || 'menunggu_pembayaran';
    const badge = STATUS_BADGE[status] || 'badge-neutral';
    const action = withAction
      ? `<td class="text-right"><button type="button" class="btn btn-sm btn-edit-res" data-code="${esc(b.booking_code)}">Edit</button></td>`
      : '';
    return `<tr>
      <td class="tabular"><strong>${esc(b.booking_code)}</strong></td>
      <td>${esc(pemesan)}</td>
      <td>${esc(paket)}</td>
      <td class="tabular">${esc(jadwal)}</td>
      <td class="tabular"><strong>${formatRp(b.total_price)}</strong></td>
      <td><span class="badge ${badge}">${esc(STATUS_LABEL[status] || status)}</span></td>
      ${action}
    </tr>`;
  }

  function renderBookings() {
    const overview = document.getElementById('overviewBookingBody');
    const body = document.getElementById('bookingBody');
    document.getElementById('bookingListTitle').textContent =
      'Daftar Reservasi (' + state.bookings.length + ' Booking)';

    if (!state.bookings.length) {
      overview.innerHTML = '<tr><td colspan="6" class="empty">Belum ada reservasi.</td></tr>';
      body.innerHTML = '<tr><td colspan="7" class="empty">Belum ada reservasi.</td></tr>';
      return;
    }

    overview.innerHTML = state.bookings.slice(0, 3).map((b) => bookingRow(b, false)).join('');
    body.innerHTML = state.bookings.map((b) => bookingRow(b, true)).join('');
  }

  async function muatDashboard() {
    try {
      const [stats, pkgRes, bookRes] = await Promise.all([
        api('/api/admin/stats'),
        api('/api/packages'),
        api('/api/admin/bookings'),
      ]);
      state.packages = pkgRes.packages || [];
      state.bookings = bookRes.bookings || [];
      renderStats(stats);
      renderPackages();
      renderBookings();
    } catch (err) {
      showNotice(err.message, true);
    }
  }

  // ---------- Kelola Paket ----------
  const pkgForm = document.getElementById('pkgForm');
  const pkgEditId = document.getElementById('pkgEditId');
  const pkgFormTitle = document.getElementById('pkgFormTitle');

  function resetPkgForm() {
    pkgForm.reset();
    pkgEditId.value = '';
    pkgFormTitle.textContent = 'Tambah / Edit Paket Wisata';
  }

  document.getElementById('pkgResetBtn').addEventListener('click', () => {
    setTimeout(() => { pkgEditId.value = ''; pkgFormTitle.textContent = 'Tambah / Edit Paket Wisata'; }, 0);
  });

  document.getElementById('pkgBody').addEventListener('click', async (event) => {
    const editBtn = event.target.closest('.btn-edit-pkg');
    const delBtn = event.target.closest('.btn-del-pkg');

    if (editBtn) {
      const pkg = state.packages.find((p) => p.id === editBtn.dataset.id);
      if (!pkg) return;
      pkgEditId.value = pkg.id;
      document.getElementById('pkgName').value = pkg.title || '';
      document.getElementById('pkgLocation').value = pkg.location || '';
      document.getElementById('pkgDuration').value = pkg.duration || '3H2M';
      document.getElementById('pkgPrice').value = pkg.price ?? '';
      document.getElementById('pkgMonth').value = pkg.month || '';
      document.getElementById('pkgSeats').value = pkg.seats ?? 10;
      pkgFormTitle.textContent = 'Edit Paket Wisata';
      switchTab('paket');
      document.getElementById('pkgName').focus();
      return;
    }

    if (delBtn) {
      const pkg = state.packages.find((p) => p.id === delBtn.dataset.id);
      if (!pkg) return;
      if (!confirm('Hapus paket "' + pkg.title + '"?')) return;
      try {
        await api('/api/admin/packages/' + encodeURIComponent(pkg.id), { method: 'DELETE' });
        showNotice('Paket "' + pkg.title + '" dihapus.');
        await muatDashboard();
      } catch (err) {
        showNotice(err.message, true);
      }
    }
  });

  pkgForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    const editId = pkgEditId.value.trim();
    const price = Number(document.getElementById('pkgPrice').value.replace(/[^\d]/g, ''));
    const seats = Number(document.getElementById('pkgSeats').value);

    if (!price || price <= 0) {
      showNotice('Harga paket tidak valid.', true);
      return;
    }
    if (!Number.isInteger(seats) || seats < 1) {
      showNotice('Kapasitas kursi minimal 1.', true);
      return;
    }

    const payload = {
      title: document.getElementById('pkgName').value.trim(),
      location: document.getElementById('pkgLocation').value.trim(),
      duration: document.getElementById('pkgDuration').value,
      month: document.getElementById('pkgMonth').value.trim(),
      price,
      seats,
    };

    try {
      if (editId) {
        await api('/api/admin/packages/' + encodeURIComponent(editId), {
          method: 'PUT', body: JSON.stringify(payload),
        });
        showNotice('Paket "' + payload.title + '" diperbarui.');
      } else {
        await api('/api/admin/packages', {
          method: 'POST', body: JSON.stringify(payload),
        });
        showNotice('Paket "' + payload.title + '" ditambahkan.');
      }
      resetPkgForm();
      await muatDashboard();
    } catch (err) {
      showNotice(err.message, true);
    }
  });

  // ---------- Kelola Reservasi ----------
  const resForm = document.getElementById('resForm');
  const resCode = document.getElementById('resCode');
  const resName = document.getElementById('resName');
  const resStatus = document.getElementById('resStatus');
  const resReason = document.getElementById('resReason');

  document.getElementById('bookingBody').addEventListener('click', (event) => {
    const btn = event.target.closest('.btn-edit-res');
    if (!btn) return;
    const booking = state.bookings.find((b) => b.booking_code === btn.dataset.code);
    if (!booking) return;

    resCode.value = booking.booking_code;
    resName.value = (booking.participants && booking.participants[0] && booking.participants[0].nama) || '-';
    resStatus.value = booking.status || 'menunggu_pembayaran';
    resReason.value = '';
    resForm.scrollIntoView({ behavior: 'smooth', block: 'center' });
  });

  resForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const code = resCode.value.trim();
    if (!code) {
      showNotice('Pilih reservasi dari tabel terlebih dahulu.', true);
      return;
    }

    const body = { status: resStatus.value };
    const reason = resReason.value.trim();
    if (reason) body.alasan = reason;

    try {
      await api('/api/admin/bookings/' + encodeURIComponent(code) + '/status', {
        method: 'PATCH', body: JSON.stringify(body),
      });
      showNotice('Perubahan reservasi ' + code + ' disimpan.');
      resForm.reset();
      await muatDashboard();
    } catch (err) {
      showNotice(err.message, true);
    }
  });

  muatDashboard();
})();
```

## 7. Checklist Pengujian

- [ ] Hanya admin yang bisa membuka `/admin/dashboard`; user biasa ditolak (`403` / redirect dengan pesan).
- [ ] Tanpa login, API admin (`/api/admin/*`) membalas `403` JSON, bukan redirect HTML.
- [ ] Statistik di 4 kartu sesuai isi MongoDB (total pendapatan tidak menghitung booking `batal`).
- [ ] Tabel paket terisi dari `GET /api/packages`; tombol Edit mengisi form, Reset mengosongkan mode edit.
- [ ] Tambah paket dengan harga `2.500.000` → tersimpan sebagai angka `2500000`, muncul di tabel & homepage.
- [ ] Edit paket → perubahan terlihat di tabel, homepage, dan detail.
- [ ] Hapus paket → konfirmasi muncul, paket hilang dari tabel & homepage.
- [ ] Paket baru punya minimal 1 `schedules` (backend) sehingga bisa dibooking di halaman detail.
- [ ] Tabel reservasi terisi dari `GET /api/admin/bookings`; pemesan = peserta pertama, paket & jadwal tampil benar.
- [ ] Klik Edit reservasi → form terisi; submit → `PATCH` status terkirim dengan `status` yang benar (`menunggu_pembayaran` / `dp` / `lunas` / `sudah_berangkat` / `batal`).
- [ ] Ubah status ke `dp` → `payment.amount_paid` = 30% total; ke `lunas` → `amount_paid = total_price`.
- [ ] Ubah status ke `batal` → kursi jadwal kembali dan booking tidak bisa dibatalkan dua kali.
- [ ] Pesan error dari API (misal ID tidak valid, field kosong) tampil di `#globalNotice` dengan warna error.
- [ ] Tombol **Keluar & Login Ulang** mengarah ke `/logout` dan session hilang; tombol kembali mengarah ke `/dashboard`.
- [ ] Tampilan rapi di HP (sidebar jadi atas, tabel bisa scroll horizontal).
