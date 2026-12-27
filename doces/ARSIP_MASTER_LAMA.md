# Panduan Master & Peta Fase Proyek GasTravelIn / NusaTrip (Flask + MongoDB)

> ⚠️ **Dokumen versi lama (arsip referensi kode).** Ada beberapa kontrak yang sudah diperbarui. Untuk panduan belajar manual yang berlaku, baca **[`PANDUAN_BELAJAR_MANUAL.md`](PANDUAN_BELAJAR_MANUAL.md)**.

> **Tenggat Akhir Proyek:** **31 Desember 2026** (Sisa 4 hari dari 27 Desember 2026)  
> **Folder Utama:** `gastravelin-app/` (1 folder proyek, 1 server Flask `app.py`, 1 database MongoDB `gastravelin_db`)

File ini adalah **pintu masuk utama folder `docs/`** supaya pembagian tugas **Frontend** dan **Backend** langsung jelas. Tim Frontend cukup baca folder `docs/frontend/`, dan tim Backend cukup baca folder `docs/backend/`.

## 1. Peta Fase, Tenggat & Pembagian File `docs/`

| Fase | Fitur | Target | Panduan Frontend (`docs/frontend/`) | Panduan Backend (`docs/backend/`) |
| :--- | :--- | :--- | :--- | :--- |
| **Fase 1** | **Login** (RBAC `admin` / `user`) | **27 Des 2026** | `01_fase1_login/README.md` | `01_fase1_login/README.md` |
| **Fase 1** | **Registrasi Akun** | **27 Des 2026** | `02_fase1_registrasi/README.md` | `02_fase1_registrasi/README.md` |
| **Fase 2** | **Homepage & Katalog** | **27 Des 2026** | `03_fase2_homepage/README.md` | `03_fase2_homepage/README.md` |
| **Fase 2** | **Detail Paket Wisata** | **27 Des 2026** | `04_fase2_detail_paket/README.md` | `04_fase2_detail_paket/README.md` |
| **Fase 3** | **Form Pemesanan & Lacak Reservasi** | **28 Des 2026** | *(menyusul: `05_fase3_booking_lacak/`)* | *(menyusul: `05_fase3_booking_lacak/`)* |
| **Fase 4** | **Admin Panel (CRUD Paket & Status Order)** | **29 Des 2026** | *(menyusul: `06_fase4_admin_panel/`)* | *(menyusul: `06_fase4_admin_panel/`)* |
| **Final** | **Integrasi End-to-End, Gambar & Uji Demo** | **30–31 Des 2026** | Tes semua halaman via Flask | Tes semua API, role & MongoDB |

## 2. Struktur Folder Proyek Lengkap (Terkunci)

Jangan ganti nama folder, nama koleksi MongoDB, atau key session agar semua file bisa langsung nyambung:

```text
gastravelin-app/
├── .env                          # MONGO_URI & SECRET_KEY (jangan di-push ke GitHub)
├── .gitignore
├── requirements.txt              # flask, pymongo, python-dotenv, werkzeug
├── app.py                        # Server Flask utama (semua route halaman & /api/*)
├── seed_users.py                 # Seed akun admin & user (Fase 1)
├── seed_packages.py              # Seed 8 paket wisata + detail lengkap (Fase 2)
├── templates/
│   ├── index.html                # Login (atau login.html — pastikan cocok dengan app.py)
│   ├── register.html             # Registrasi (Fase 1)
│   ├── homepage.html             # Homepage & katalog (Fase 2)
│   ├── detail_paket.html         # Detail paket wisata (Fase 2)
│   ├── booking.html              # Form pemesanan (Fase 3)
│   └── admin.html                # Admin panel (Fase 4)
├── static/
│   ├── css/
│   │   ├── style.css             # Login & Registrasi
│   │   ├── homepage.css          # Homepage
│   │   └── detail_paket.css      # Detail Paket
│   ├── js/
│   │   ├── script.js             # Login
│   │   ├── register.js           # Registrasi
│   │   ├── homepage.js           # Homepage
│   │   └── detail_paket.js       # Detail Paket
│   └── img/                      # Semua gambar lokal (samakan nama file dengan seed_packages.py!)
└── docs/
    ├── README_MASTER_PROYEK.md   # File ini
    ├── frontend/                 # Khusus tim Frontend
    │   ├── 01_fase1_login/README.md
    │   ├── 02_fase1_registrasi/README.md
    │   ├── 03_fase2_homepage/README.md
    │   └── 04_fase2_detail_paket/README.md
    └── backend/                  # Khusus tim Backend
        ├── 01_fase1_login/README.md
        ├── 02_fase1_registrasi/README.md
        ├── 03_fase2_homepage/README.md
        └── 04_fase2_detail_paket/README.md
```

## 3. Urutan Pengerjaan Langkah demi Langkah (Dari Nol → Jalan)

### Langkah 1 — Setup Awal (Tim Backend)
1. Buat folder `gastravelin-app/` sesuai struktur di atas dan aktifkan virtual environment Python (`venv`).
2. Install library: `pip install flask pymongo python-dotenv werkzeug`.
3. Pastikan MongoDB aktif secara lokal (`mongod`) atau siapkan URL MongoDB Atlas di `.env`:
   ```env
   MONGO_URI=mongodb://localhost:27017/
   SECRET_KEY=gastravelin_secret_key_rahasia_2026
   ```

### Langkah 2 — Rapikan File Frontend Fase 1 & 2 (Tim Frontend)
Kerjakan berurutan mengikuti file di `docs/frontend/`:
1. **Fase 1 Login** (`01_fase1_login/README.md`): Perbaiki bug di `script.js` (`.value`, `.checked`, backticks, `fetch('/api/login')`), `index.html` (`brand-header`), dan `style.css` (`url('../img/...')`, `text-decoration: none;`).
2. **Fase 1 Registrasi** (`02_fase1_registrasi/README.md`): Perbaiki `register.html` (`input-row`, hapus `submit"` nyasar, ubah judul ke **GasTravelIn**). `register.js` sudah siap dipakai.
3. **Fase 2 Homepage** (`03_fase2_homepage/README.md`): Samakan `id="seeAllBtn"` di `homepage.html` & `homepage.js`, perbaiki `href="#beranda"`, tutup tag `</div>` kartu Raja Ampat, ubah `@import` ke `Plus Jakarta Sans`, dan arahkan tombol `Detail paket ->` ke `/paket/{{ p.id }}`.
4. **Fase 2 Detail Paket** (`04_fase2_detail_paket/README.md`): Buat `detail_paket.html`, `detail_paket.css`, dan `detail_paket.js`, serta samakan nama file gambar di `static/img/` (hindari beda `_` vs `-`, misal pilih `labuan_bajo.jpg` konsisten).

### Langkah 3 — Isi Database MongoDB (Tim Backend)
Kerjakan berurutan mengikuti file di `docs/backend/`:
1. Jalankan `python seed_users.py` untuk membuat akun uji coba:
   - **Admin:** `admin@gastravelin.id` / `admin123` (`role: "admin"`)
   - **User:** `rizky@gmail.com` / `user123` (`role: "user"`)
2. Jalankan `python seed_packages.py` untuk mengisi 8 paket wisata beserta `gallery`, `highlights`, `itinerary`, dan `schedules` ke koleksi `packages`.

### Langkah 4 — Jalankan Server & Tes Integrasi (WAJIB via Flask!)
> **PENTING:** Jangan tes `fetch('/api/*')` lewat VS Code Live Server (`127.0.0.1:5500`). Wajib jalankan lewat Flask:
```bash
python app.py
```
Buka browser di **`http://127.0.0.1:5000`**, lalu cek alur:
1. **Login (`/` atau `/login`)** sebagai user → masuk ke `/dashboard` (`homepage.html`).
2. **Register (`/register`)** akun baru → cek data masuk ke MongoDB `gastravelin_db.users` dengan password ter-hash.
3. **Homepage (`/dashboard`)** → filter destinasi/bulan/durasi jalan, klik **`Detail paket ->`** → masuk ke `/paket/<id>`.
4. **Detail Paket (`/paket/<id>`)** → ganti radio jadwal → klik **Pesan Sekarang** → mengarah ke `/booking/<id>?schedule_id=...`.

## 4. Kontrak Bersama Database & Session

- **Database:** `gastravelin_db`
- **Collections:** `users`, `packages`, *(Fase 3: `bookings`)*
- **Session Keys Flask:** `session["user_id"]`, `session["nama"]`, `session["role"]`
- **Penamaan Brand:** Gunakan **GasTravelIn** (`GT`) secara konsisten di seluruh tampilan akhir (referensi Figma lama memakai nama NusaTrip).
