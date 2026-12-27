# Frontend 07 — Admin Dashboard

**Layar Stitch:** Admin Dashboard — NusaTrip (`screens/admin-dashboard/AdminDashboard.html`)  
**Route:** `GET /admin/dashboard`  
**File:** `templates/admin.html`, `static/css/admin.css`, `static/js/admin.js`  
**Pasangan Backend:** [`../backend/06_admin_dashboard.md`](../backend/06_admin_dashboard.md)  
**Kontrak lengkap:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md) bagian 7  
**Ringkasan desain:** [`../DESIGN_STITCH.md`](../DESIGN_STITCH.md) bagian 7

## Yang dipelajari
- Menyusun UI dashboard dari data JSON (`fetch` beberapa endpoint sekaligus).
- Render tabel secara dinamis dari array data.
- Form CRUD (tambah/edit/hapus) yang memanggil API.
- Membaca pesan error API dan menampilkan ke user.

## Struktur halaman minimal (sesuai Stitch)
1. Sidebar/tab admin: brand **GasTravelIn**, menu **Dashboard Ringkas**, **Kelola Paket**, **Reservasi & Log**; tab **Jadwal & Pelanggan** opsional.
2. Profil admin (nama + role) + tombol **Keluar & Login Ulang** (`/logout`) + link **← Kembali ke Beranda**.
3. **Dashboard Ringkas**:
   - 4 kartu statistik dari `GET /api/admin/stats`: Total Paket, Total Booking, Total Pendapatan, Booking Menunggu Pembayaran.
     *(Di Stitch labelnya Total Paket Aktif, Reservasi Aktif, Total Pelanggan, Catatan Log Audit; untuk MVP pakai 4 angka yang disediakan API stats di panduan utama. Kalau mau label persis Stitch, tambah field pendukungnya di backend dulu.)*
   - Tabel **Reservasi Terbaru** (kode, pemesan, paket, jadwal, total, status).
4. **Kelola Paket**:
   - Form **Tambah / Edit Paket Wisata**: Nama Paket, Destinasi, Durasi (`2H1M` / `3H2M` / `4H3M`), Harga / Orang, field pendukung (bulan, seats, image, description, is_popular) + tombol Reset / Simpan Paket.
   - Tabel **Daftar Paket Wisata**: Nama, Destinasi, Durasi, Harga, Status, Aksi Edit / Hapus.
5. **Reservasi & Log**:
   - Tabel **Daftar Reservasi**: Kode, Pemesan, Paket, Jadwal, Total, Status, Aksi Edit.
   - Form **Edit Data Reservasi & Status Pembayaran**: Kode Booking (readonly), Nama Pemesan, Status (`Menunggu` / `DP 30%` / `Lunas` / `Sudah Berangkat` / `Batal`), Alasan Perubahan (opsional), tombol Simpan & Catat Log.
   - Tabel **Log Penghapusan & Perubahan** opsional (kalau belum ada log audit, sembunyikan dulu).
6. **Jadwal & Pelanggan** (opsional, kalau waktu cukup): form tambah jadwal keberangkatan, tabel jadwal aktif, direktori pelanggan.
7. Elemen pesan/status untuk error & sukses.

## Endpoint yang dipakai (`admin.js`)
| Aksi | Endpoint |
| :--- | :--- |
| Load awal statistik | `GET /api/admin/stats` |
| Load daftar paket | `GET /api/packages` |
| Tambah paket | `POST /api/admin/packages` |
| Edit paket | `PUT /api/admin/packages/<id>` |
| Hapus paket | `DELETE /api/admin/packages/<id>` |
| Load booking | `GET /api/admin/bookings` |
| Ubah status booking | `PATCH /api/admin/bookings/<code>/status` body `{status, alasan?}` |

Nilai `status` yang valid: `menunggu_pembayaran`, `dp`, `lunas`, `sudah_berangkat`, `batal`.  
Semua response error berformat `{ "message": "..." }`, tampilkan pesannya.

## Langkah pengerjaan (`admin.js`)
1. Buat fungsi `muatDashboard()` yang memanggil `Promise.all` untuk stats, packages, bookings; render kartu & tabel.
2. Buat fungsi tab sederhana untuk berpindah bagian (Dashboard Ringkas / Kelola Paket / Reservasi & Log) dengan menambah/menghapus class aktif.
3. Render baris tabel dengan `document.createElement` atau template string yang aman (hati-hati XSS; untuk data dari DB sendiri boleh sederhana, tapi jangan masukkan input mentah user tanpa escape).
4. Form tambah/edit paket: kumpulkan field → kirim JSON → kalau sukses panggil `muatDashboard()` lagi.
5. Tombol hapus: `confirm('Hapus paket ...?')` → `fetch DELETE` → refresh.
6. Ubah status booking: `fetch PATCH` → refresh daftar booking & statistik.
7. Tampilkan loading sederhana (misal teks "Memuat...") dan disable tombol saat request.

## Checklist
- [ ] Hanya admin yang bisa membuka `/admin/dashboard`; user biasa ditolak.
- [ ] Statistik sesuai isi MongoDB.
- [ ] Tambah paket → muncul di tabel & homepage.
- [ ] Edit paket → perubahan terlihat di tabel, homepage, dan detail.
- [ ] Hapus paket → hilang dari tabel & homepage.
- [ ] Ubah status booking (termasuk `Menunggu`, `DP 30%`, `Lunas`, `Sudah Berangkat`, `Batal`) → tersimpan di MongoDB dan terlihat di halaman pembayaran user.
- [ ] Tombol Logout berfungsi dan session hilang.
- [ ] Responsif di layar HP (tabel boleh scroll horizontal).
