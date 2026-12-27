# Ringkasan Desain Stitch (7 Layar) — Integrasi ke Panduan

File referensi hasil unduhan Stitch ada di folder `screens/` (bukan template final — hanya referensi visual):

- `screens/login/Login.html`
- `screens/register/Register.html`
- `screens/home/Homepage.html`
- `screens/package-detail/PackageDetail.html`
- `screens/booking-participants/BookingParticipants.html`
- `screens/payment/PaymentSimulation.html`
- `screens/admin-dashboard/AdminDashboard.html`

> Semua layar Stitch memakai brand **NusaTrip** dan font **Plus Jakarta Sans**. Di aplikasi kalian, ganti teks brand menjadi **GasTravelIn** (keputusan final di `PANDUAN_BELAJAR_MANUAL.md`).

## Design token utama (dari CSS Stitch)

| Fungsi | Warna Stitch | Catatan kode lama |
| :--- | :--- | :--- |
| Primary / tombol | `#0f766e` (hover `#0d5f59`) | Kode lama memakai `#0d7367` / `#0a5a50` (mirip) |
| Background halaman | `#f8faf9` | Kode lama `#f8fafc` / `#f9fbfb` |
| Teks utama | `#0f172a` | `#111827` |
| Teks muted | `#64748b` / `#475569` | `#6b7280` |
| Border | `#e2e8f0` / `#e5e7eb` | `#e5e7eb` |
| Mint badge / highlight | `#ccfbf1`, teks `#115e59` | `#ccf9ec`, `#0f5f56` |
| Warning badge | `#fef3c7`, teks `#92400e` | sama |
| Danger | `#dc2626` | sama |

**Saran:** untuk halaman baru (`booking`, `payment`, `admin`) pakai token Stitch (`#0f766e`, `#ccfbf1`, `#f8faf9`) supaya seragam dengan desain. Jangan mencampur dua set warna dalam satu halaman; kalau mau seragam total, ganti juga `style.css`/`homepage.css` lama ke token Stitch.

## Ringkasan per layar

### 1. Login — `screens/login/Login.html`
- Judul: **Selamat datang kembali**.
- Input: **Email / Username**, **Password** + tombol **Lihat**.
- Opsi: checkbox **Ingat saya**, link **Lupa password?**.
- Tombol utama **Masuk**; link **Daftar sekarang** ke halaman register.
- Brand di panel kiri: NusaTrip (ganti GasTravelIn).

### 2. Daftar Akun — `screens/register/Register.html`
- Judul: **Daftar Akun NusaTrip** → ganti **Daftar Akun GasTravelIn**.
- Field: **Nama Lengkap**, **Email**, **No. WhatsApp**, **Password** + **Lihat**, **Konfirmasi Password**.
- Checkbox **Saya menyetujui syarat & ketentuan layanan**.
- Tombol **Daftar Sekarang**; link **Masuk di sini**.
- Tidak ada field username (backend generate otomatis dari email).

### 3. Homepage — `screens/home/Homepage.html`
- Navbar: logo, **Beranda**, **Katalog Paket**, **Lacak Reservasi**, **Admin Panel**, profil **Rizky Pratama**.
- Hero: **Eksplorasi Keindahan Nusantara**.
- Pencarian: **Destinasi**, **Bulan** (Semua Bulan, Desember 2026, Januari 2027), **Durasi** (Semua, 2H1M, 3H2M, 4H3M), tombol **Cari Paket**.
- **Destinasi Populer**: 3 kartu awal (Labuan Bajo, Raja Ampat, Nusa Penida) + link **Lihat Semua Paket (8) →**.
  - Di Stitch, link ini menuju layar terpisah `HomepageCatalog` yang **tidak termasuk 7 layar yang dipilih**.
  - Untuk MVP: tampilkan 8 kartu inline seperti panduan lama (`extra-card`), atau buat halaman katalog terpisah kalau waktu cukup.
- Bagian **Cara Pesan** (3 langkah) + footer gelap.

### 4. Detail Paket — `screens/package-detail/PackageDetail.html`
- Breadcrumb: Beranda / Katalog Paket / Open Trip Labuan Bajo 3H2M.
- Galeri asimetris 3 foto (1 besar kiri, 2 kecil kanan).
- Badge: `Labuan Bajo, NTT` dan `3 Hari 2 Malam`; judul **Open Trip Labuan Bajo 3H2M** + deskripsi.
- **Highlight Perjalanan**: 4 item dengan ikon ✓.
- **Itinerary**: 3 hari (Penjemputan & Pulau Padar; Pink Beach & Pulau Komodo; Pulau Kanawa & Kepulangan).
- Sidebar sticky: **Mulai dari Rp 2.450.000 / orang**, **Pilih Jadwal Keberangkatan**:
  - `10 Des – 12 Des 2026` — Sisa 3 kursi
  - `24 Des – 24 Des 2026` — Sisa 6 kursi (di data Stitch tertulis 24–26 Des 2026)
- Tombol **Pesan Sekarang** → halaman Data Peserta.

### 5. Data Peserta — `screens/booking-participants/BookingParticipants.html`
- Stepper: **1 Data Peserta → 2 Pembayaran**.
- Judul: **Jumlah & Data Peserta**; catatan "Maksimal 10 peserta per 1 kali pemesanan".
- Counter **Jumlah Peserta** (− / angka / +), misal 2, maksimal 10.
- Tiap peserta punya field: **Nama Lengkap**, **Email**, **Nomor Telepon / WhatsApp**.
  - Peserta 1 diberi label **Pemesan Utama**.
  - **Tidak ada** field `no_identitas`/NIK dan **tidak ada** bagian kontak terpisah di desain Stitch.
- Kartu **Ringkasan Pemesanan**: nama paket, jadwal, jumlah peserta, `Rp 2.450.000 × 2 peserta`, **Total Tagihan Rp 4.900.000**.
- Tombol **Lanjut ke Pembayaran →**.
- Referensi varian jumlah peserta (1–10) ada di screen lain (`Data Peserta (N Orang)`), tidak perlu diunduh semua.

### 6. Simulasi Pembayaran — `screens/payment/PaymentSimulation.html`
- Header: **Kode Booking TRV-2026-8841**, badge **Menunggu Pembayaran**, deadline + countdown (contoh: "Selesaikan pembayaran sebelum 24 Nov 2026, 10.00 WIB", `01:42:18`).
- **Pilih Opsi Pembayaran** ("Simulasi pembayaran instan tanpa unggah bukti transfer"):
  - **Bayar Lunas — Rp 4.900.000** → tombol **Konfirmasi Pembayaran Lunas**.
  - **Cicil / Bayar Sebagian** → tombol **Simulasi Bayar DP 30% (Rp 1.470.000) →**.
  - Link **Batalkan Reservasi**.
- **Ringkasan Reservasi**: paket, jadwal, jumlah peserta, `Rp 2.450.000 × 2 peserta`, **Biaya layanan Rp 0**, **Sudah dibayar Rp 0**, **Sisa tagihan Rp 4.900.000**.
- **Daftar Peserta (2 Orang)**: `1. Rizky Pratama — Ketua Rombongan`, `2. Budi Setiawan — Dewasa`.
- **Riwayat Pembayaran**: "Belum ada pembayaran tercatat untuk reservasi ini."
- **Penting:** DP di desain Stitch adalah **30%**, bukan 50%. Tidak ada pilihan bank/QRIS di layar ini.

### 7. Admin Dashboard — `screens/admin-dashboard/AdminDashboard.html`
- Sidebar/tab: **Dashboard Ringkas**, **Kelola Paket**, **Reservasi & Log**, **Jadwal & Pelanggan**.
- Profil admin: **Andini Sari (Admin)**, tombol **Keluar & Login Ulang**, link **← Kembali ke Beranda**.
- **Dashboard Ringkas**: 4 kartu — Total Paket Aktif, Reservasi Aktif, Total Pelanggan, Catatan Log Audit; tabel **Reservasi Terbaru** dan **Log Aktivitas Admin Terbaru**.
- **Kelola Paket**: form **Tambah / Edit Paket Wisata** (Nama Paket, Destinasi, Durasi 2H1M/3H2M/4H3M, Harga / Orang, tombol Reset/Simpan) + tabel **Daftar Paket Wisata** (Nama, Destinasi, Durasi, Harga, Status, Aksi Edit/Hapus).
- **Reservasi & Log**: form **Edit Data Reservasi & Status Pembayaran** (Kode Booking, Nama Pemesan, Status: **Menunggu / DP 30% / Lunas / Sudah Berangkat**, Alasan Perubahan, tombol Simpan & Catat Log) + tabel **Daftar Reservasi Aktif** + **Log Penghapusan & Perubahan**.
- **Jadwal & Pelanggan**: form **Tambah Jadwal Keberangkatan** (Paket Wisata, Tanggal, Kapasitas, + Tambah Jadwal), tabel jadwal aktif, dan **Direktori Pelanggan** (Nama, Email, WhatsApp, Total Belanja, Hapus).

## Prioritas implementasi (waktu 4 hari)

| Layar | Wajib (MVP) | Opsional / kalau waktu cukup |
| :--- | :--- | :--- |
| Login, Register, Homepage, Detail | Semua alur utama sesuai panduan | Katalog terpisah untuk "Lihat Semua Paket (8)" |
| Data Peserta | Counter jumlah peserta, field nama/email/telepon per peserta, ringkasan, submit | Validasi email per peserta lebih ketat |
| Pembayaran | Opsi Lunas & DP 30%, ringkasan + sisa tagihan, daftar peserta, riwayat sederhana, batalkan reservasi | Countdown deadline real-time, halaman e-tiket sukses |
| Admin | Dashboard stats, CRUD paket, daftar reservasi, ubah status (Menunggu/DP 30%/Lunas/Sudah Berangkat) | Log audit, tambah jadwal, direktori pelanggan, hapus reservasi |

## Konsekuensi kontrak data (sudah disesuaikan di panduan utama)

- `participants[]`: `{ "nama", "email", "telepon" }` (bukan `no_identitas`).
- Tidak ada objek `contact` terpisah; peserta pertama = pemesan utama (tetap ambil `email`/`telepon` dari peserta 1).
- DP = **30%** dari `total_price` (`total_price * 30 // 100`), tidak ada `method` bank/QRIS di layar Stitch.
- Status booking: `menunggu_pembayaran`, `dp`, `lunas`, `sudah_berangkat`, `batal`.
- Ada aksi **Batalkan Reservasi** (owner) → status `batal` + kembalikan kursi.
- Booking menyimpan `service_fee = 0`, `payment_history = []`.
