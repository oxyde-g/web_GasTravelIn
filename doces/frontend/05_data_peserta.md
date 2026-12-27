# Frontend 05 — Data Peserta (Booking)

**Layar Stitch:** Data Peserta — Open Trip Labuan Bajo 3H2M (`screens/booking-participants/BookingParticipants.html`)  
**Route:** `GET /booking/<package_id>?schedule_id=<id>`  
**File:** `templates/booking.html`, `static/css/booking.css`, `static/js/booking.js`  
**Pasangan Backend:** [`../backend/05_booking_dan_pembayaran.md`](../backend/05_booking_dan_pembayaran.md)  
**Kontrak lengkap:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md) bagian 6  
**Ringkasan desain:** [`../DESIGN_STITCH.md`](../DESIGN_STITCH.md) bagian 5

## Yang dipelajari
- Form dinamis berdasarkan jumlah peserta (render kartu peserta dengan DOM).
- Counter jumlah peserta (− / +) dengan batas 1–10 dan sisa kursi.
- Mengumpulkan data form menjadi array of object `participants`.
- `fetch` POST JSON + menangani response `201/400/409`.
- Validasi di browser (UX) vs validasi di server (keamanan).

## Data dari server (Jinja)
Halaman ini dirender route Flask dengan variabel:
- `pkg`: `{id, title, location, duration, price, image}`
- `schedule`: `{id, label, seats_left}`

Tampilkan ringkasan: judul paket, jadwal, harga per orang (`Rp ...`), sisa kursi.

## Struktur halaman minimal (sesuai Stitch)
1. Navbar (link Beranda `/dashboard`, Katalog Paket).
2. Breadcrumb: Beranda / nama paket / Data Peserta.
3. Stepper: **1 Data Peserta → 2 Pembayaran**.
4. Judul **Jumlah & Data Peserta** + catatan "Maksimal 10 peserta per 1 kali pemesanan".
5. Counter **Jumlah Peserta** (− / angka / +), minimal 1, maksimal `min(10, seats_left)`.
6. Untuk setiap peserta, kartu berisi field:
   - **Nama Lengkap**
   - **Email**
   - **Nomor Telepon / WhatsApp**
   - Peserta 1 diberi label **Pemesan Utama**.
   - Tidak perlu field `no_identitas`/NIK dan tidak perlu form kontak terpisah (ikuti desain Stitch).
7. Kartu **Ringkasan Pemesanan**: nama paket, jadwal, jumlah peserta, `Rp harga × jumlah peserta`, **Total Tagihan** (hanya tampilan; server tetap hitung ulang).
8. Tombol **Lanjut ke Pembayaran →**.

## Langkah JavaScript (`booking.js`)
1. Simpan `packageId`, `scheduleId`, `pricePerPerson`, dan `seatsLeft` dari atribut/data yang dirender server (misal `data-package-id`, `data-schedule-id` di elemen form).
2. Buat fungsi `renderPeserta(jumlah)` yang membuat ulang kartu peserta sesuai jumlah (data yang sudah diketik dipertahankan kalau memungkinkan, atau simpan state array peserta di JS). Beri `name`/`data-field` yang jelas untuk `nama`, `email`, `telepon`.
3. Pasang event di tombol − dan +; update angka jumlah peserta, total estimasi, dan tombol nonaktif jika mencapai batas.
4. Saat submit form:
   - `event.preventDefault()`;
   - ambil semua kartu peserta dari DOM menjadi array `participants: [{nama, email, telepon}]`;
   - validasi cepat: minimal 1 peserta, semua field terisi, jumlah peserta ≤ sisa kursi;
   - kirim `fetch('/api/bookings', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })`;
   - tombol submit `disabled = true` selama request;
   - kalau `response.ok` → `window.location.href = data.redirect_url`;
   - kalau gagal → tampilkan `data.message` di elemen error, aktifkan tombol lagi.

## Bentuk payload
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

## Checklist
- [ ] Halaman terbuka hanya setelah login (route backend yang redirect).
- [ ] Counter peserta menambah/mengurangi kartu peserta antara 1 sampai 10 (dan tidak melebihi sisa kursi).
- [ ] Peserta 1 berlabel **Pemesan Utama**; tiap peserta punya input nama, email, telepon.
- [ ] Ringkasan total berubah saat jumlah peserta diubah (`harga × jumlah`).
- [ ] Submit berhasil → pindah ke `/pembayaran/<booking_code>`.
- [ ] Submit dengan kursi tidak cukup → pesan error dari server tampil, tidak pindah halaman.
- [ ] Data yang dikirim di Network tab (`F12 → Network`) sesuai payload di atas (tanpa field lama seperti `contact` / `no_identitas`).
