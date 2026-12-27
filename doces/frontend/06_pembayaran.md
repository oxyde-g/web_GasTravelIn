# Frontend 06 — Simulasi Pembayaran

**Layar Stitch:** Simulasi Pembayaran — TRV-2026-8841 (`screens/payment/PaymentSimulation.html`)  
**Route:** `GET /pembayaran/<booking_code>`  
**File:** `templates/payment.html`, `static/css/payment.css`, `static/js/payment.js`  
**Pasangan Backend:** [`../backend/05_booking_dan_pembayaran.md`](../backend/05_booking_dan_pembayaran.md)  
**Kontrak lengkap:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md) bagian 6  
**Ringkasan desain:** [`../DESIGN_STITCH.md`](../DESIGN_STITCH.md) bagian 6

## Yang dipelajari
- Menampilkan data booking dari server.
- Mengubah tampilan berdasarkan state (`menunggu_pembayaran` / `dp` / `lunas` / `sudah_berangkat` / `batal`).
- Menghitung nominal DP **30%** di sisi tampilan (server tetap menghitung ulang saat menyimpan).
- `fetch` POST + menangani kasus sudah dibayar (`400`) dan akses ditolak (`403`).
- Konfirmasi sebelum aksi penting (bayar / batalkan).

## Data dari server (Jinja)
Route `/pembayaran/<booking_code>` merender halaman dengan variabel `booking`:
- `booking_code`, `package_title`, `schedule_label`
- `participant_count`, `price_per_person`, `total_price`, `service_fee` (0)
- `status` (`menunggu_pembayaran` / `dp` / `lunas` / `sudah_berangkat` / `batal`)
- `payment`: `{type, amount_paid, status, paid_at}`
- `payment_history`: array `{type, amount, paid_at}` (awal kosong)
- `participants`: array `{nama, email, telepon}`

## Struktur halaman minimal (sesuai Stitch)
1. Navbar (Beranda, Katalog Paket).
2. Header: **Kode Booking** `TRV-...`, badge status (misal kuning untuk `menunggu_pembayaran`, hijau untuk `lunas`), teks deadline + countdown (boleh statis dulu).
3. **Pilih Opsi Pembayaran** ("Simulasi pembayaran instan tanpa unggah bukti transfer"):
   - Kartu **Bayar Lunas — Rp total** + tombol **Konfirmasi Pembayaran Lunas**.
   - Kartu **Cicil / Bayar Sebagian** dengan **DP 30% — Rp total×30%** + tombol **Simulasi Bayar DP 30% (Rp ...) →**.
   - Kalau status sudah `dp`: nonaktifkan opsi DP dan tombol Lunas berubah menjadi pelunasan sisa tagihan (tetap kirim `type: "lunas"`).
   - Link/teks **Batalkan Reservasi**.
4. **Ringkasan Reservasi**: nama paket, jadwal, jumlah peserta, `Rp harga × peserta`, **Biaya layanan Rp 0**, **Sudah dibayar Rp ...**, **Sisa tagihan Rp ...**.
5. **Daftar Peserta (N Orang)**: nomor + nama peserta; peserta pertama bisa diberi catatan **Ketua Rombongan**.
6. **Riwayat Pembayaran**: kalau kosong tampil "Belum ada pembayaran tercatat untuk reservasi ini."; kalau ada, tampil tiap transaksi (tipe, nominal, waktu).
7. Teks jelas: **"Ini simulasi pembayaran — tidak ada uang sungguhan yang ditransfer."**
8. Tombol bayar dinonaktifkan kalau status `lunas`, `sudah_berangkat`, atau `batal`; tidak ada pilihan bank/QRIS di desain Stitch.

## Langkah JavaScript (`payment.js`)
1. Ambil `bookingCode`, `totalPrice`, `amountPaid`, `serviceFee` dari atribut data di elemen halaman.
2. Hitung nominal tampilan di JS:
   - `lunas = totalPrice`
   - `dp = Math.floor(totalPrice * 0.30)` (contoh 4.900.000 → 1.470.000)
   - `sisa = Math.max(0, totalPrice - amountPaid)`
   - format rupiah sederhana: `'Rp ' + angka.toLocaleString('id-ID')`.
3. Tombol **Konfirmasi Pembayaran Lunas** → `POST /api/bookings/<code>/pay` body `{ "type": "lunas" }`.
4. Tombol **Simulasi Bayar DP 30%** → `POST /api/bookings/<code>/pay` body `{ "type": "dp" }`.
5. Link **Batalkan Reservasi** → `confirm(...)` → `POST /api/bookings/<code>/cancel`.
6. Saat request: disable tombol; kalau `response.ok` → tampilkan pesan sukses dan status baru (boleh reload halaman supaya data dari server tampil); kalau gagal → tampilkan `data.message`.

## Checklist
- [ ] Buka `/pembayaran/TRV-2026-8841` (atau kode hasil booking) menampilkan ringkasan yang benar.
- [ ] Nominal Lunas dan DP **30%** tampil benar (4.900.000 → 1.470.000).
- [ ] Bayar Lunas → status di halaman berubah jadi `lunas` dan di MongoDB `bookings.status` ikut berubah.
- [ ] Bayar DP → status `dp`, `payment.amount_paid` = 30% total, riwayat pembayaran bertambah.
- [ ] Setelah DP, melunasi sisa → status `lunas`, `amount_paid = total_price`, riwayat bertambah.
- [ ] Bayar lagi setelah lunas → tombol tidak bisa / server menolak `400` dengan pesan jelas.
- [ ] Batalkan Reservasi → status `batal` dan kursi jadwal kembali.
- [ ] User lain yang membuka kode booking orang lain ditolak `403`.
- [ ] Tampilan rapi di HP (desktop dan < 640px).
