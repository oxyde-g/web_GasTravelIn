# Panduan Belajar Manual — GasTravelIn (Flask + MongoDB)

> **Untuk:** Tim Frontend & Backend (belajar ngoding manual, bukan copy-paste AI)  
> **Tenggat:** 31 Desember 2026 (hari ini 27 Desember 2026 — sisa 4 hari)  
> **Urutan baca:** mulai dari [`MULAI_DARI_SINI.md`](MULAI_DARI_SINI.md)  
> **Satu sumber kebenaran:** file ini. File di `frontend/` & `backend/` adalah contoh/arsip kode; kalau ada beda, **ikuti file ini**.

## 0. Kenapa panduan lama terasa belibet?

1. **Dulu baru 4 dari 7 layar** yang punya panduan (Login, Register, Homepage, Detail Paket); Data Peserta, Simulasi Pembayaran, dan Admin Dashboard belum ada (sekarang sudah dilengkapi di panduan ini + ringkasan desain Stitch).
2. **Peta fase & roadmap diulang-ulang** di setiap file, kadang isinya beda.
3. **Kode lengkap di-copy berulang** di banyak dokumen, jadi mirip buku resep, bukan panduan belajar.
4. **Ada kontrak yang saling bertentangan** (nama file, brand, nama gambar, minimal password, request/response register, dll). Semua sudah dikunci di bagian 1.
5. **Ada fitur di luar 7 layar Stitch** (Lacak Reservasi terpisah) yang bikin fokus pecah. Untuk MVP, ini ditunda.

Cara pakai panduan ini: **pahami konsep → tulis kode sendiri → uji pakai checklist → baru lihat contoh di dokumen lama kalau mentok.**

---

## 1. Keputusan yang Dikunci (Jangan Diubah Lagi)

| Hal | Keputusan final |
| :--- | :--- |
| Nama brand di aplikasi | **GasTravelIn** (`GT`). Desain Stitch memakai NusaTrip → pakai hanya sebagai referensi tampilan, ganti teks brand ke GasTravelIn. |
| Nama database | `gastravelin_db` |
| File halaman login | `templates/index.html` (tetap pakai file yang sudah ada, **jangan rename**). Route `/` redirect ke `/login`, `/login` render `index.html`. |
| Minimal password | **6 karakter** di HTML (`minlength="6"`), JS, dan validasi backend. |
| Alur register | Setelah `POST /api/register` sukses `201`, server langsung membuat session → redirect ke `/dashboard` (auto-login). Response: `{ "message": "...", "redirect_url": "/dashboard" }`. |
| Nama gambar | **Pakai underscore**, sama dengan file asli: `raja_ampat.jpg`, `bromo.jpg`, `labuan_bajo.jpg`, `nusa_penida.jpg`. |
| Kursi / stok | Sumber kebenaran = `schedules[].seats_left`. Field `seats` di paket hanya ringkasan (sebaiknya dihitung dari total `seats_left`). |
| Pembayaran | Simulasi saja (tanpa payment gateway). Disimpan di dalam dokumen `bookings` (tidak perlu collection `payments` terpisah). |
| Session Flask | `session["user_id"]`, `session["nama"]`, `session["role"]` (`"admin"` / `"user"`). |
| Path asset di template | Gunakan Jinja: `{{ url_for('static', filename='css/style.css') }}`. `../static/...` bisa jalan tapi tidak konsisten saat route bertingkat. |
| Server uji | **Selalu lewat `python app.py` → `http://127.0.0.1:5000`**. Jangan Live Server untuk `fetch('/api/...')`. |
| Lacak Reservasi | **Ditunda / opsional.** Bukan bagian 7 layar Stitch. Untuk MVP cukup tombolnya diarahkan ke halaman pembayaran atau daftar booking di dashboard admin. |

### Peta 7 Layar Stitch → Fitur Aplikasi

| # | Layar Stitch | Fitur | Route Halaman | Template | File JS/CSS baru | Collection | API utama |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Login | Login + RBAC | `GET /login` | `templates/index.html` | `script.js`, `style.css` (sudah ada) | `users` | `POST /api/login`, `GET /logout` |
| 2 | Daftar Akun | Registrasi | `GET /register` | `templates/register.html` | `register.js`, `style.css` (sudah ada) | `users` | `POST /api/register` |
| 3 | Homepage | Katalog + filter | `GET /dashboard` | `templates/homepage.html` | `homepage.js`, `homepage.css` (sudah ada) | `packages` | `GET /api/packages` |
| 4 | Detail Paket | Detail + pilih jadwal | `GET /paket/<package_id>` | `templates/detail_paket.html` | `detail_paket.js`, `detail_paket.css` | `packages` | `GET /api/packages/<id>` |
| 5 | Data Peserta | Form pemesanan | `GET /booking/<package_id>?schedule_id=...` | `templates/booking.html` | `booking.js`, `booking.css` | `bookings` | `POST /api/bookings` |
| 6 | Simulasi Pembayaran | Bayar simulasi | `GET /pembayaran/<booking_code>` | `templates/payment.html` | `payment.js`, `payment.css` | `bookings` | `GET /api/bookings/<code>`, `POST /api/bookings/<code>/pay` |
| 7 | Admin Dashboard | CRUD paket + kelola booking | `GET /admin/dashboard` | `templates/admin.html` | `admin.js`, `admin.css` | `users`, `packages`, `bookings` | `/api/admin/*` |

> **Akun uji dari seed:** Admin `admin@gastravelin.id` / `admin123` (`admin`) · User `rizky@gmail.com` / `user123` (`user`). Login bisa pakai email atau username.

### Struktur Folder Final (yang dipakai di panduan ini)

```text
gastravelin-app/
├── .env                      # MONGO_URI, SECRET_KEY, DB_NAME
├── .gitignore
├── requirements.txt          # flask, pymongo, python-dotenv, werkzeug
├── app.py                    # SATU server Flask untuk semua route & API
├── seed_users.py
├── seed_packages.py
├── templates/
│   ├── index.html            # Login
│   ├── register.html         # Registrasi
│   ├── homepage.html         # Homepage
│   ├── detail_paket.html     # Detail Paket
│   ├── booking.html          # Data Peserta
│   ├── payment.html          # Simulasi Pembayaran
│   └── admin.html            # Admin Dashboard
├── static/
│   ├── css/  style.css, homepage.css, detail_paket.css, booking.css, payment.css, admin.css
│   ├── js/   script.js, register.js, homepage.js, detail_paket.js, booking.js, payment.js, admin.js
│   └── img/  raja_ampat.jpg, bromo.jpg, labuan_bajo.jpg, nusa_penida.jpg
├── screens/                  # 7 HTML Stitch hasil unduhan (referensi visual, read-only)
└── doces/                    # Dokumentasi
```

> **Desain Stitch sudah diunduh** ke folder `screens/` (7 file HTML sesuai peta layar di atas). Ringkasan token warna, komponen, dan perbedaan desain vs kontrak ada di [`DESIGN_STITCH.md`](DESIGN_STITCH.md). Ingat: `screens/` hanya referensi tampilan — jangan dicopy langsung ke `templates/`; tulis ulang kode manual dengan brand **GasTravelIn** dan data dari Flask/Jinja/MongoDB.

---

## 2. Model Data MongoDB

### `users`
```json
{
  "_id": "ObjectId",
  "nama": "Rizky Pratama",
  "username": "rizky",
  "email": "rizky@gmail.com",
  "whatsapp": "081234567890",
  "password": "scrypt:...",
  "role": "user",
  "created_at": "ISODate"
}
```
- Index unik: `email` dan `username`.
- `role` **tidak boleh** diterima dari body request register; selalu paksa `"user"`.

### `packages`
```json
{
  "_id": "ObjectId",
  "title": "Open Trip Labuan Bajo 3H2M",
  "location": "Labuan Bajo, NTT",
  "duration": "3H2M",
  "duration_label": "3 Hari 2 Malam",
  "month": "januari",
  "price": 2450000,
  "seats": 9,
  "image": "labuan_bajo.jpg",
  "gallery": ["labuan_bajo.jpg", "bromo.jpg", "raja_ampat.jpg"],
  "dest_keywords": "labuan bajo ntt komodo padar",
  "description": "...",
  "is_popular": true,
  "highlights": ["Trekking Pulau Padar", "..."],
  "itinerary": [{"day": 1, "title": "Penjemputan", "desc": "..."}],
  "schedules": [
    {"id": "sch-lbj-2026-1210", "label": "10 Des – 12 Des 2026", "seats_left": 3},
    {"id": "sch-lbj-2026-1224", "label": "24 Des – 26 Des 2026", "seats_left": 6}
  ],
  "created_at": "ISODate"
}
```
- Semua paket di seed wajib punya `schedules` (minimal 2 jadwal) dan `gallery` (3 nama file gambar yang **benar-benar ada** di `static/img/`; kalau belum ada foto lain, gelangi pakai gambar yang sudah ada).

### `bookings`
```json
{
  "_id": "ObjectId",
  "booking_code": "TRV-2026-8841",
  "user_id": "<string ObjectId user>",
  "package_id": "<string ObjectId package>",
  "package_title": "Open Trip Labuan Bajo 3H2M",
  "schedule_id": "sch-lbj-2026-1210",
  "schedule_label": "10 Des – 12 Des 2026",
  "participants": [
    {"nama": "Rizky Pratama", "email": "rizky@gmail.com", "telepon": "0812..."}
  ],
  "participant_count": 1,
  "price_per_person": 2450000,
  "total_price": 2450000,
  "service_fee": 0,
  "payment": {
    "type": null,
    "amount_paid": 0,
    "status": "unpaid",
    "paid_at": null
  },
  "payment_history": [],
  "status": "menunggu_pembayaran",
  "created_at": "ISODate",
  "updated_at": "ISODate"
}
```
- Peserta pertama (`participants[0]`) adalah **pemesan utama** (di desain Stitch tidak ada form kontak terpisah).
- `status` booking: `menunggu_pembayaran` → `dp` / `lunas` / `sudah_berangkat` / `batal`.
- `payment.status`: `unpaid` → `dp` / `paid`. DP = **30%** dari `total_price` (sesuai desain Stitch).
- `payment_history` menyimpan riwayat pembayaran (array of object `{type, amount, paid_at}`; kosong di awal).
- Harga **selalu dihitung ulang di server** dari `packages.price`; jangan percaya `total_price` dari browser.

---

## 3. Aturan Belajar Ngoding Manual (Tim)

1. **Bagi tugas jelas:** Frontend pegang HTML/CSS/JS (`templates/`, `static/`), Backend pegang `app.py`, seed, dan query MongoDB. Setiap perubahan kontrak API ditulis dulu di chat/issue sebelum dikoding.
2. **Satu fitur = satu langkah kecil.** Contoh: jangan bikin semua API sekaligus; bikin `POST /api/login` dulu, tes di browser/curl, baru lanjut.
3. **Tes API duluan tanpa UI** (Thunder Client/Postman/curl atau `fetch` di console) sebelum menghubungkan form.
4. **Baca pesan error dengan teliti:** error JS muncul di Console (`F12`), error Python di terminal Flask, error DB di MongoDB Compass/mongosh. Tulis 1 baris penyebab sebelum mencari solusi.
5. **Dilarang copy-paste satu file penuh.** Kalau ambil contoh dari dokumen lama, ketik ulang bagian yang perlu saja dan pastikan paham tiap barisnya.
6. **Commit kecil & sering** setiap satu fitur berhasil, contoh pesan: `feat: POST /api/login + fetch dari form login`.
7. **Kalau macet > 20 menit**, tulis: "saya mau X, yang sudah dicoba Y, error Z" lalu tanya pasangan. Jangan langsung minta kode jadi.
8. **Cek ulang 7 layar**: setiap fitur harus bisa didemokan lewat Flask, bukan hanya di file statis.

---

## 4. Rencana 4 Hari (27–31 Desember 2026)

| Hari | Frontend | Backend | Target selesai |
| :--- | :--- | :--- | :--- |
| **Hari 1 — 27 Des** | Selesaikan 4 layar yang ada: perbaiki bug Login/Register/Homepage (bagian 5), buat halaman Detail Paket dari referensi Stitch. | Setup venv + `.env` + `seed_users.py`; buat `app.py` inti (login, register, logout, dashboard); `seed_packages.py` lengkap; API packages & detail. | Login, register, homepage, detail paket jalan lewat Flask; data tampil dari MongoDB. |
| **Hari 2 — 28 Des** | Buat `booking.html` (Data Peserta) + `payment.html` (Simulasi Pembayaran) dari referensi Stitch; sambungkan `detail_paket.js` → `/booking/...`. | Route booking + pembayaran: validasi, generate kode TRV, kurangi kursi atomik, simpan booking, update status bayar. | Alur detail → isi peserta → bayar simulasi → status berubah di MongoDB. |
| **Hari 3 — 29 Des** | Buat `admin.html` + `admin.css` + `admin.js` sesuai layar Admin Dashboard Stitch: kartu statistik, tabel paket, tabel booking. | API admin: stats, CRUD paket (POST/PUT/DELETE), list booking, update status booking, proteksi role admin; sambungkan link Admin Panel di navbar. | Admin bisa tambah/edit/hapus paket & ubah status booking; user biasa ditolak. |
| **Hari 4 — 30–31 Des** | Rapikan responsif HP, gambar, teks brand GasTravelIn, cek semua tombol/link; siapkan alur demo. | Uji end-to-end semua skenario, seed data demo rapi, cek hash password & role, `debug=False` untuk demo. | Semua checklist bagian 9 lolos; siap demo. |

> Kalau waktu mepet: prioritaskan alur utama (login → homepage → detail → booking → bayar → admin). Fitur opsional boleh dipotong, tapi jangan ubah kontrak data di bagian 1–2.

---

## 5. Fase 1 & 2 — Perbaiki 4 Layar yang Sudah Ada

### 5.1 Bug nyata di kode saat ini (wajib dihitung)

**Login (`templates/index.html`, `static/js/script.js`, `static/css/style.css`)** — referensi desain `screens/login/Login.html`
- [ ] `index.html`: typo class `brend-header` → `brand-header`; ubah `href`/`src` asset ke `url_for`.
- [ ] `index.html`: tambahkan link `Belum punya akun? /register` (sudah ada — cek tetap tampil).
- [ ] `script.js`: `.ariaValue` → `.value`; `.Checked` → `.checked`; `'...${email}'` → backtick; ganti `alert` simulasi dengan `fetch('/api/login', ...)`.
- [ ] `script.js`: tangani response: kalau `response.ok` → `window.location.href = data.redirect_url`; kalau gagal → tampilkan `data.message` (boleh `alert` dulu, nanti upgrade ke elemen error).
- [ ] `style.css`: `url('raja_ampat.jpg')` → `url('../img/raja_ampat.jpg')`; `url(bromo.jpg)` → `url('../img/bromo.jpg')`; `text-decoration: 600` → `text-decoration: none`.

**Register (`templates/register.html`, `static/js/register.js`)** — referensi desain `screens/register/Register.html`
- [ ] `register.html`: typo `inpu-row` → `input-row`; hapus atribut nyasar `submit"` di tombol; judul `Daftar Akun NusaTrip` → `Daftar Akun GasTravelIn`; `minlength="4"` → `minlength="6"` (dua input password).
- [ ] `register.js`: sudah memanggil `POST /api/register`; pastikan redirect memakai `data.redirect_url` dan tampilkan `data.message` saat gagal.

**Homepage (`templates/homepage.html`, `static/js/homepage.js`, `static/css/homepage.css`)** — referensi desain `screens/home/Homepage.html`
- [ ] `homepage.html`: `id="seeALLBtn"` → `id="seeAllBtn"` (JS sudah mencari `seeAllBtn`; tanpa ini JS error dan tombol tidak jalan).
- [ ] `homepage.html`: `href="beranda"` pada logo → `href="#beranda"`; lengkapi tag `</div>` penutup `.card-body` pada kartu Raja Ampat.
- [ ] `homepage.css`: font `Roboto` → `Plus Jakarta Sans`; sesuaikan nama gambar (pakai underscore).
- [ ] `homepage.js`: pastikan tombol `Lihat Semua Paket` benar-benar menampilkan 8 kartu (lihat panduan lama [`frontend/03_homepage.md`](frontend/03_homepage.md) untuk logika `extra-card`), bukan hanya `alert`. Kalau nanti pakai Jinja loop, logika ini tetap dipakai.
- [ ] `homepage.js`: tombol `Detail paket` harus mengarah ke halaman detail (`window.location.href = '/paket/<id>'`) atau link `<a href="/paket/{{ p.id }}">`. Modal statis boleh dihapus untuk MVP.

**Backend inti (`app.py`)**
- [ ] Satu file `app.py` saja. Hati-hati: contoh di dokumen lama mendefinisikan `@app.route("/dashboard")` dua kali (versi 01 dan 03). Di proyek final cukup **satu** fungsi yang mengambil paket dari MongoDB.
- [ ] `POST /api/login`: request `{email, password, remember}`; `email` boleh berisi email atau username; response sukses `{message, role, nama, redirect_url}`; gagal `400`/`401` `{message}`.
- [ ] `POST /api/register`: request `{nama, email, whatsapp, password, confirm_password, agree_terms}`; validasi panjang password **>= 6**; buat `username` otomatis dari prefix email (+ angka kalau bentrok); paksa `role="user"`; response `201` `{message, redirect_url:"/dashboard"}`; duplikat email `409`.
- [ ] `GET /api/packages`: dukung query `dest`, `month`, `duration`; response `{total, packages}`.
- [ ] `GET /api/packages/<id>`: return detail paket; ID tidak valid → `404` JSON, bukan crash `500`.
- [ ] `GET /paket/<package_id>`: wajib login; render `detail_paket.html` dengan data paket + jadwal.

**Detail Paket (`templates/detail_paket.html`, `static/css/detail_paket.css`, `static/js/detail_paket.js`)** — referensi desain `screens/package-detail/PackageDetail.html`
- [ ] Buat 3 file baru mengikuti contoh lama [`frontend/04_detail_paket.md`](frontend/04_detail_paket.md) + tampilan Stitch, tapi **samakan nama gambar** dengan isi `static/img/` dan brand **GasTravelIn**.
- [ ] `detail_paket.js`: radio jadwal → pindahkan class `selected`; tombol **Pesan Sekarang** → `window.location.href = '/booking/' + packageId + '?schedule_id=' + encodeURIComponent(scheduleId)`.
- [ ] Seed semua 8 paket punya `schedules`, `highlights`, `itinerary`, `gallery`; jangan hanya Labuan Bajo.

**Checkpoint Fase 1–2**
- [ ] `python seed_users.py` lalu `python app.py` → buka `http://127.0.0.1:5000`.
- [ ] Login user → `/dashboard`; login admin → `/admin/dashboard`; password salah → pesan error, bukan redirect.
- [ ] Register akun baru → data di MongoDB `users` password ter-hash, role `user`, langsung masuk `/dashboard`.
- [ ] User login akses `/admin/dashboard` → ditolak (`403`).
- [ ] Homepage menampilkan paket dari DB; filter destinasi/bulan/durasi jalan; klik Detail → `/paket/<id>`.
- [ ] Detail menampilkan gambar, highlight, itinerary, jadwal; klik Pesan Sekarang → URL `/booking/...?...`.

---

## 6. Fase 3 — Data Peserta & Simulasi Pembayaran (Manual)

### 6.1 Yang dipelajari
- Form dinamis (tambah/hapus baris peserta dengan JavaScript DOM).
- Validasi ganda: frontend untuk UX, backend untuk keamanan.
- `fetch` POST JSON + menangani status `400/403/404/409`.
- MongoDB atomic update (`find_one_and_update`) untuk mengurangi stok kursi tanpa bentrok.

### 6.2 Kontrak API

**`POST /api/bookings`** (wajib login)
Request:
```json
{
  "package_id": "665f...",
  "schedule_id": "sch-lbj-2026-1210",
  "participants": [
    {"nama": "Rizky Pratama", "email": "rizky@gmail.com", "telepon": "0812..."}
  ]
}
```
Validasi server:
- `participants` minimal 1, maksimal 10; tiap peserta wajib `nama`, `email`, `telepon`.
- Paket ada; `schedule_id` ada di paket; `seats_left >= jumlah peserta` (kalau tidak → `409`).
- Hitung `price_per_person`, `total_price = price_per_person * jumlah`, `service_fee = 0` dari data paket di DB.
- Kurangi kursi secara atomik sebelum/saat insert:
  ```python
  # contoh pola, tulis dan pahami sendiri:
  # filter: _id paket DAN schedules cocok id DAN seats_left >= jumlah
  # update: $inc schedules.$.seats_left sebesar -jumlah
  ```
  Kalau hasil update `None` → stok tidak cukup. Kalau insert booking gagal setelah kursi dikurangi, kembalikan kursi (`$inc` positif) — ini latihan error handling.
- Generate `booking_code` unik format `TRV-2026-XXXX` (cek bentrok di DB sebelum insert).
- Simpan `status="menunggu_pembayaran"`, `payment.status="unpaid"`, `payment_history=[]`.
- Response `201`: `{ "message": "Booking berhasil dibuat.", "booking_code": "TRV-2026-8841", "redirect_url": "/pembayaran/TRV-2026-8841" }`.

**`GET /api/bookings/<booking_code>`** (wajib login; hanya pemilik booking atau admin)
Response `200`: data booking lengkap (termasuk `payment`, `payment_history`, `total_price`, `participants`). Tidak ditemukan → `404`; bukan pemilik → `403`.

**`POST /api/bookings/<booking_code>/pay`** (wajib login; hanya pemilik)
Request: `{ "type": "lunas" | "dp" }` (simulasi saja; tidak ada pilihan bank/QRIS).
- Kalau `type == "dp"`: hanya saat status `menunggu_pembayaran`; `amount_paid = total_price * 30 // 100` (contoh: 4.900.000 → DP Rp 1.470.000), `payment.status="dp"`, `booking.status="dp"`. Kalau sudah `dp` → `400 "DP sudah dibayar."`
- Kalau `type == "lunas"`:
  - dari `menunggu_pembayaran` → `amount_paid = total_price`, `payment.status="paid"`, `booking.status="lunas"`;
  - dari `dp` (pelunasan) → tambah selisih `total_price - payment.amount_paid` ke riwayat, lalu set `amount_paid = total_price`, `payment.status="paid"`, `booking.status="lunas"`.
- Tambahkan entri ke `payment_history` (`{type, amount, paid_at}`), isi `payment.type`, `payment.paid_at`, `updated_at`.
- Kalau status sudah `lunas`, `sudah_berangkat`, atau `batal` → `400` "Booking sudah dibayar/dibatalkan".
- Response `200`: `{ "message": "Pembayaran simulasi berhasil.", "status": "lunas", "amount_paid": 4900000 }`.

**`POST /api/bookings/<booking_code>/cancel`** (wajib login; hanya pemilik)
- Hanya boleh kalau status `menunggu_pembayaran` atau `dp`; kalau `lunas`/`sudah_berangkat`/`batal` → `400`.
- Set `status="batal"`, `updated_at=now`; data `payment` & `payment_history` dibiarkan sebagai catatan (simulasi tanpa refund).
- Kembalikan kursi ke jadwal (`$inc` +`participant_count` di `schedules.$.seats_left`).
- Response `200`: `{ "message": "Reservasi dibatalkan." }`.

### 6.3 Frontend — Data Peserta (`booking.html`, `booking.css`, `booking.js`)
1. Tampilkan stepper `1 Data Peserta → 2 Pembayaran`, judul **Jumlah & Data Peserta**, dan ringkasan paket + jadwal dari server Jinja.
2. Counter **Jumlah Peserta** (− / +) 1–10; setiap peserta punya field **Nama Lengkap**, **Email**, **Nomor Telepon / WhatsApp**; Peserta 1 berlabel **Pemesan Utama**. (Tidak perlu field NIK/kontak terpisah — ikuti desain Stitch.)
3. Tampilkan kartu **Ringkasan Pemesanan** (paket, jadwal, jumlah peserta, `harga × peserta`, total tagihan) yang ikut berubah saat jumlah peserta diubah. Server tetap menghitung ulang harga.
4. Saat submit: kumpulkan data peserta dari DOM → validasi sederhana → `fetch('/api/bookings', {method:'POST', ...})` → kalau `201` arahkan ke `data.redirect_url`; kalau gagal tampilkan `data.message`.
5. Disable tombol **Lanjut ke Pembayaran** saat request berjalan agar tidak dobel klik.

### 6.4 Frontend — Simulasi Pembayaran (`payment.html`, `payment.css`, `payment.js`)
1. Server render `payment.html` dengan data booking (atau JS ambil dari `/api/bookings/<code>`).
2. Tampilkan: kode booking `TRV-...`, badge status, deadline/countdown (boleh statis dulu), ringkasan reservasi (paket, jadwal, jumlah peserta, `harga × peserta`, biaya layanan Rp 0, sudah dibayar, sisa tagihan), daftar peserta, dan riwayat pembayaran.
3. Pilihan pembayaran sesuai Stitch: **Bayar Lunas** (`total_price`) atau **Cicil / Bayar Sebagian** dengan **DP 30%** (`total_price * 30 // 100`). Tampilkan nominal pada tombol.
4. Tombol **Konfirmasi Pembayaran Lunas** / **Simulasi Bayar DP 30%** → `POST /api/bookings/<code>/pay` body `{type:"lunas"|"dp"}` → tampilkan state sukses dan status baru; kalau sudah `lunas`/`sudah_berangkat`/`batal`, tombol dinonaktifkan. Kalau status `dp`, nonaktifkan opsi DP dan tombol Lunas menjadi pelunasan sisa tagihan.
5. Link **Batalkan Reservasi** → konfirmasi → `POST /api/bookings/<code>/cancel` → status `batal`.
6. Teks jelas: "Simulasi pembayaran instan tanpa unggah bukti transfer — tidak ada uang sungguhan yang ditransfer."

### 6.5 Checkpoint Fase 3
- [ ] Detail paket → pilih jadwal → klik Pesan Sekarang membuka form Data Peserta dengan paket & jadwal benar.
- [ ] Isi 2 peserta (nama, email, telepon), submit → muncul kode booking dan pindah ke `/pembayaran/<kode>`; di MongoDB `bookings` ada dokumennya dan `seats_left` jadwal berkurang 2.
- [ ] Ringkasan total di halaman = `Rp harga × 2` (contoh 2.450.000 × 2 = 4.900.000).
- [ ] Coba booking melebihi sisa kursi → `409`, tidak ada booking tersimpan, kursi tidak berubah.
- [ ] Bayar `dp` → status booking `dp`, `payment.amount_paid` = **30%** total (4.900.000 → 1.470.000); `payment_history` bertambah.
- [ ] Bayar `dp` lalu `lunas` → status `lunas`, `amount_paid = total_price`, riwayat mencatat pelunasan selisih.
- [ ] Bayar lagi setelah `lunas` → ditolak `400`.
- [ ] Batalkan reservasi → status `batal` dan kursi kembali.
- [ ] User lain buka `/pembayaran/<kode>` booking orang lain → `403`.
- [ ] Refresh halaman pembayaran tidak error; data tetap tampil.

---

## 7. Fase 4 — Admin Dashboard (Manual)

### 7.1 Yang dipelajari
- Otorisasi berbasis role di route & API (bukan cuma sembunyikan tombol).
- CRUD MongoDB dari form HTML (`POST`/`PUT`/`DELETE`).
- Menampilkan data dinamis + statistik sederhana dengan agregasi/query.

### 7.2 Kontrak API Admin (semua wajib `session["role"] == "admin"`, kalau tidak → `403` JSON `{message}`)
| Method | Endpoint | Fungsi | Request / Response |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/admin/stats` | Ringkasan dashboard | `{total_packages, total_bookings, total_revenue, pending_bookings}`. `total_revenue` = jumlah `payment.amount_paid` untuk booking yang tidak `batal`. |
| `GET` | `/api/packages` | List paket untuk tabel admin | Sudah ada; bisa dipakai ulang. |
| `POST` | `/api/admin/packages` | Tambah paket | Body field paket (title, location, duration, month, price, seats, image, description, is_popular, dll). Response `201 {message, id}`. |
| `PUT` | `/api/admin/packages/<id>` | Edit paket | Body field yang diubah; response `200 {message}`; ID tidak valid `400`; tidak ada `404`. |
| `DELETE` | `/api/admin/packages/<id>` | Hapus paket | Response `200 {message}`; `404` kalau tidak ada. |
| `GET` | `/api/admin/bookings` | List semua booking | Bisa query `?status=lunas`; response `{total, bookings}`. |
| `PATCH` | `/api/admin/bookings/<code>/status` | Ubah status booking | Body `{status: "menunggu_pembayaran"|"dp"|"lunas"|"sudah_berangkat"|"batal", alasan?: string}`; response `200 {message, status}`. Kalau `batal`, kembalikan kursi ke jadwal. |

> Catatan: `GET /admin/dashboard` untuk non-admin → `403` atau redirect `/dashboard` dengan pesan. Untuk API selalu `403` JSON.

> **Fitur Stitch yang opsional (kerjakan kalau waktu cukup):** tab **Jadwal & Pelanggan** (tambah/hapus jadwal keberangkatan, direktori pelanggan) dan **Log Audit** (catatan perubahan admin). Untuk MVP 4 hari, prioritaskan Dashboard Ringkas + Kelola Paket + Reservasi & Log (status booking). Detail lengkap desain ada di [`DESIGN_STITCH.md`](DESIGN_STITCH.md).

### 7.3 Langkah Frontend Admin (`admin.html`, `admin.css`, `admin.js`)
1. Ambil tampilan dari `screens/admin-dashboard/AdminDashboard.html`. Sesuaikan brand ke GasTravelIn dan pakai `url_for`.
2. Struktur minimal: sidebar/tab admin + profil + tombol logout; 4 kartu statistik; tabel Paket Wisata (Tambah, Edit, Hapus); tabel Booking (kode, pemesan, paket, jadwal, total, status, aksi ubah status).
3. `admin.js` saat halaman load: `Promise.all([fetch('/api/admin/stats'), fetch('/api/packages'), fetch('/api/admin/bookings')])` → render DOM.
4. Form tambah/edit paket: kirim JSON ke API admin; setelah sukses refresh tabel + statistik. Konfirmasi `confirm()` sebelum hapus/ubah status.
5. Form Edit Data Reservasi: field status (`Menunggu`, `DP 30%`, `Lunas`, `Sudah Berangkat`), opsional alasan perubahan; kirim `PATCH` → refresh.
6. Tampilkan pesan error dari `data.message` kalau status bukan 2xx.
7. Sembunyikan menu Admin Panel di homepage untuk role user (pakai Jinja `{% if session.role == 'admin' %}`), tapi ingat proteksi tetap di backend.

### 7.4 Checkpoint Fase 4
- [ ] Login admin → `/admin/dashboard` tampil statistik & tabel dari DB.
- [ ] Tambah paket baru dari admin → muncul di homepage dan jumlah paket bertambah.
- [ ] Edit harga/judul paket → homepage & detail ikut berubah.
- [ ] Hapus paket → hilang dari homepage/detail.
- [ ] Admin ubah status booking (termasuk `DP 30%`, `Lunas`, `Sudah Berangkat`) → tercermin di halaman pembayaran user.
- [ ] Login sebagai user biasa lalu akses `/admin/dashboard` dan `/api/admin/stats` → ditolak (`403`).
- [ ] Logout dari admin → session hilang, tidak bisa kembali ke dashboard admin.

---

## 8. Koreksi Kontrak dari Panduan Lama (Biar Tidak Bingung)

| Topik | Panduan lama / kode lama | Yang berlaku sekarang |
| :--- | :--- | :--- |
| Nama brand | Campur NusaTrip & GasTravelIn | **GasTravelIn** di semua tampilan; NusaTrip hanya referensi Stitch. |
| File login | `login.html` di dokumen, `index.html` di repo | **`templates/index.html`**. |
| Nama gambar | `labuan-bajo.jpg` (strip) di seed/dokumen vs `labuan_bajo.jpg` (underscore) di repo | **Underscore**, sesuaikan semua kode. |
| Minimal password | 4 di HTML/backend, 6 di checklist | **6 karakter** di HTML, JS, backend. |
| Request register | Kontrak lama menyebut `username`; `register.js` tidak mengirimnya | **Tidak perlu field username** di form; backend generate otomatis. |
| Response register | Kontrak lama `{success:true, message}`; kode mengembalikan `{message, redirect_url}` | **`{message, redirect_url:"/dashboard"}`** status `201`, auto-login. |
| Setelah register | Checklist lama bilang redirect ke login; kode auto-login | **Auto-login ke `/dashboard`**. |
| Homepage tombol lihat semua | Dokumen lama minta ubah `seeALLBtn` → `seeAllBtn`; aktual `homepage.js` sudah `seeAllBtn` | Samakan HTML ke **`id="seeAllBtn"`**. |
| Jumlah kartu homepage | Panduan lama 8 kartu; file aktual baru 3 | Implementasikan 8 kartu (atau render dari DB) dengan `extra-card` untuk 5 kartu tambahan. |
| Detail gallery | Seed memakai `pink_beach.jpg`, `phinisi_deck.jpg` yang belum ada | Pakai gambar yang ada di `static/img/` atau tambahkan file aslinya. |
| `app.py` `/dashboard` | Ada 2 definisi route di dokumen berbeda | **Satu** definisi route di `app.py` final. |
| Lacak Reservasi | Disebut sebagai fitur fase 3 | **Ditunda** (tidak ada di 7 layar Stitch); fokus ke Data Peserta + Pembayaran + Admin. |
| `style.css` register bg | `url(bromo.jpg)` | `url('../img/bromo.jpg')`. |

---

## 9. Checklist Demo Akhir (30–31 Des)

- [ ] `pip install -r requirements.txt`, `.env` ada, `seed_users.py` & `seed_packages.py` sudah jalan.
- [ ] `python app.py` → aplikasi bisa dibuka di `http://127.0.0.1:5000`.
- [ ] Alur user: login → homepage → filter → detail → pilih jadwal → isi data peserta → bayar simulasi → status berubah.
- [ ] Alur admin: login admin → dashboard → tambah/edit/hapus paket → ubah status booking.
- [ ] Proteksi: user tidak bisa buka admin (halaman & API); user tidak bisa bayar booking orang lain; tidak bisa daftar sebagai admin.
- [ ] Data di MongoDB sesuai (password hash, role, booking, kursi berkurang).
- [ ] Semua gambar tampil, tidak ada error di Console browser, tampilan HP tidak rusak.
- [ ] Ganti `debug=False` saat demo/hosting dan pastikan `.env` tidak ter-commit.

---

## 10. Referensi Lama yang Masih Berguna (Hati-hati Kontradiksinya)

- Contoh kode panjang HTML/CSS/JS: [`frontend/`](frontend/) (01–04 arsip lama, 05–07 panduan ringkas)
- Contoh kode Flask/PyMongo: [`backend/`](backend/) (01–04 arsip lama, 05–06 panduan ringkas)
- Ringkasan desain 7 layar Stitch + token warna + pemetaan MVP: [`DESIGN_STITCH.md`](DESIGN_STITCH.md)
- File referensi desain Stitch hasil unduhan: `screens/` (read-only, brand NusaTrip → ganti GasTravelIn)
- Urutan baca & progres repo: [`MULAI_DARI_SINI.md`](MULAI_DARI_SINI.md)
- Prompt ambil screen Stitch yang sudah diperbaiki: [`PROMPT_STITCH_DIPERBAIKI.md`](PROMPT_STITCH_DIPERBAIKI.md)
- Arsip master lama: [`ARSIP_MASTER_LAMA.md`](ARSIP_MASTER_LAMA.md) (boleh diabaikan)

Kalau menemukan potongan kode lama yang bertentangan dengan tabel bagian 8, **kalahkan yang lama dan ikuti panduan ini**.
