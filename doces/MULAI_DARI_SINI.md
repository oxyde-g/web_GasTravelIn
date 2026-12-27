# Mulai Dari Sini

> **Baca ini dulu sebelum buka file lain.** Ini urutan baca yang pas dengan progres repo kalian sekarang (27 Des 2026).

## Progres repo saat ini

| Bagian | Status di repo |
| :--- | :--- |
| Frontend Login | Ada (`templates/index.html`, `static/css/style.css`, `static/js/script.js`) — masih ada bug |
| Frontend Register | Ada (`templates/register.html`, `static/js/register.js`) — masih ada bug minor |
| Frontend Homepage | Ada (`templates/homepage.html`, `homepage.css`, `homepage.js`) — masih 3 kartu, ada bug ID |
| Frontend Detail Paket | **Belum ada** |
| Frontend Data Peserta, Pembayaran, Admin | **Belum ada** (panduan + referensi desain Stitch sudah siap) |
| Backend (`app.py`, `seed_users.py`, `seed_packages.py`) | **Belum ada di repo** |
| Desain referensi Stitch (7 layar HTML) | Sudah diunduh di `screens/` — lihat ringkasannya di [`DESIGN_STITCH.md`](DESIGN_STITCH.md) |
| `.env`, `static/img/`, `templates/` | Sudah ada |

**Kesimpulan:** kalian **tidak perlu mulai dari nol untuk frontend** (pakai file yang sudah ada, perbaiki bug-nya), tapi **backend mulai dari nol** (`app.py` + seed + koneksi MongoDB).

## Urutan baca & kerja

### Langkah 0 — Pahami gambaran besar (15–20 menit)
1. Baca [`PANDUAN_BELAJAR_MANUAL.md`](PANDUAN_BELAJAR_MANUAL.md) bagian **0–4**:
   - keputusan yang dikunci,
   - peta 7 layar Stitch → route/file/API,
   - model data MongoDB,
   - pembagian tugas dan rencana 4 hari.
2. Lihat ringkasan desain 7 layar Stitch (warna, komponen, perbedaan dengan kontrak MVP) di [`DESIGN_STITCH.md`](DESIGN_STITCH.md). Kalau perlu buka file referensinya di `screens/`. Prompt unduh ulang ada di [`PROMPT_STITCH_DIPERBAIKI.md`](PROMPT_STITCH_DIPERBAIKI.md).

### Langkah 1 — Hari ini: Fase 1 & 2
- **Tim Frontend:**
  1. [`frontend/01_login.md`](frontend/01_login.md) — perbaiki bug login dulu.
  2. [`frontend/02_register.md`](frontend/02_register.md) — perbaiki bug register.
  3. [`frontend/03_homepage.md`](frontend/03_homepage.md) — perbaiki homepage (lihat juga koreksi di panduan utama bagian 5).
  4. [`frontend/04_detail_paket.md`](frontend/04_detail_paket.md) — buat halaman detail paket.
- **Tim Backend (paralel):**
  1. [`backend/01_login.md`](backend/01_login.md) — setup `.env`, `seed_users.py`, `app.py` inti (login/session/logout).
  2. [`backend/02_register.md`](backend/02_register.md) — `GET /register`, `POST /api/register`.
  3. [`backend/03_homepage.md`](backend/03_homepage.md) — `seed_packages.py`, `/dashboard`, `GET /api/packages`.
  4. [`backend/04_detail_paket.md`](backend/04_detail_paket.md) — `/paket/<id>`, `GET /api/packages/<id>`, route booking placeholder.

> Catatan: file `frontend/01–04` dan `backend/01–04` adalah **arsip contoh kode lama**. Kalau ada yang beda dengan `PANDUAN_BELAJAR_MANUAL.md`, ikuti panduan utama.

### Langkah 2 — Hari 2: Data Peserta & Pembayaran
- Frontend: [`frontend/05_data_peserta.md`](frontend/05_data_peserta.md), lalu [`frontend/06_pembayaran.md`](frontend/06_pembayaran.md)
- Backend: [`backend/05_booking_dan_pembayaran.md`](backend/05_booking_dan_pembayaran.md)
- Detail kontrak lengkap ada di `PANDUAN_BELAJAR_MANUAL.md` bagian 6.

### Langkah 3 — Hari 3: Admin Dashboard
- Frontend: [`frontend/07_admin_dashboard.md`](frontend/07_admin_dashboard.md)
- Backend: [`backend/06_admin_dashboard.md`](backend/06_admin_dashboard.md)
- Detail kontrak ada di `PANDUAN_BELAJAR_MANUAL.md` bagian 7.

### Langkah 4 — Hari 4: Uji akhir & demo
- Jalankan checklist di `PANDUAN_BELAJAR_MANUAL.md` bagian 9.

## Aturan penting biar nggak bingung lagi

- **Satu acuan:** `PANDUAN_BELAJAR_MANUAL.md`. File lain cuma contoh/arsip.
- **Urutan kerja:** pahami konsep → tulis sendiri → tes lewat Flask (`http://127.0.0.1:5000`) → cek checkpoint.
- **Jangan mulai dari halaman baru** sebelum login + register + homepage bisa jalan lewat Flask.
- `ARSIP_MASTER_LAMA.md` adalah file lama yang sudah tidak dipakai; boleh diabaikan.
