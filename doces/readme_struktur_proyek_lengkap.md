# Struktur Folder & Tutorial Lengkap Proyek GasTravelIn (Flask + MongoDB)

Panduan **satu pintu** untuk menyatukan semua bagian proyek (**Login**, **Homepage 8 Kartu**, **Backend User/Role**, dan **Backend Paket Wisata MongoDB**) agar kamu dan tim tidak bingung lagi menaruh file.

---

## 1. Struktur Folder Lengkap Proyek

Gunakan struktur ini di dalam **1 folder utama** bernama `gastravelin-app/`:

```text
gastravelin-app/
├── .env                         # Pengaturan rahasia (SECRET_KEY, MONGO_URI, DB_NAME)
├── .gitignore                   # Mencegah .env, venv/, dan cache ikut ter-push ke GitHub
├── requirements.txt             # Daftar library Python agar teman tim tinggal 1x install
├── seed_users.py                # Skrip isi awal akun Admin & User ke MongoDB (users)
├── seed_packages.py             # Skrip isi awal 8 paket wisata ke MongoDB (packages)
├── app.py                       # Server Flask utama (Login, Session, Homepage, CRUD Paket)
│
├── templates/                   # Khusus file HTML (otomatis dicari oleh Flask)
│   ├── login.html               # Pindahan dari index.html (halaman login 1 pintu)
│   ├── homepage.html            # Pindahan dari homepage.html (tujuan role: user)
│   └── admin.html               # Halaman kelola paket wisata (tujuan role: admin)
│
├── static/                      # Khusus file CSS, JS, dan Gambar
│   ├── css/
│   │   ├── style.css            # CSS untuk login.html
│   │   └── homepage.css         # CSS untuk homepage.html
│   ├── js/
│   │   ├── script.js            # JS untuk login.html (toggle password + fetch /api/login)
│   │   └── homepage.js          # JS untuk homepage.html (filter, 8 kartu, modal detail)
│   └── img/
│       ├── raja_ampat.jpg
│       ├── bromo.jpg
│       ├── labuan-bajo.jpg
│       └── nusa-penida.jpg
│
└── docs/                        # Dokumentasi proyek untuk GitHub (opsional)
    ├── README_Frontend_Login.md
    ├── README_Backend_Login.md
    ├── README_Frontend_Homepage.md
    └── README_Backend_Homepage.md
```

---

## 2. Peta Koleksi Database MongoDB (`gastravelin_db`)

Di dalam **1 database** `gastravelin_db`, cukup siapkan **2 koleksi** utama untuk tahap ini:

| Nama Koleksi | Diisi Oleh | Fungsi Utama |
| :--- | :--- | :--- |
| **`users`** | `seed_users.py` | Menyimpan akun **admin** dan **user** (termasuk `password` hash & `role`). |
| **`packages`** | `seed_packages.py` & Admin | Menyimpan daftar **paket wisata** yang tampil di Homepage & bisa ditambah/dihapus Admin. |

*(Nanti di tahap lanjutan baru ditambah koleksi `bookings` untuk menyimpan pesanan & data peserta grup.)*

---

## 3. Tutorial Urut dari Nol Sampai Jalan

### Langkah 1 — Buat Folder & Virtual Environment Python

Buka terminal, buat folder proyek lalu masuk ke dalamnya:

```bash
mkdir -p gastravelin-app/templates gastravelin-app/static/css gastravelin-app/static/js gastravelin-app/static/img gastravelin-app/docs
cd gastravelin-app
```

Buat file `requirements.txt`:

```text
flask
pymongo
werkzeug
python-dotenv
```

Install semua library sekaligus:

```bash
python3 -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Langkah 2 — Buat `.env` dan `.gitignore`

Isi `.env`:

```env
SECRET_KEY=gastravelin-rahasia-ganti-di-produksi-2026
MONGO_URI=mongodb://localhost:27017/
DB_NAME=gastravelin_db
```

Isi `.gitignore`:

```gitignore
.env
venv/
__pycache__/
*.pyc
```

### Langkah 3 — Pindahkan File Frontend yang Sudah Jadi

| File Kamu Sebelumnya | Pindahkan Ke | Perubahan Kecil yang Wajib |
| :--- | :--- | :--- |
| `index.html` | `templates/login.html` | Pakai `url_for('static', filename='css/style.css')` & `js/script.js` |
| `style.css` | `static/css/style.css` | Ganti `url('raja_ampat.jpg')` → `url('../img/raja_ampat.jpg')` |
| `script.js` | `static/js/script.js` | Ganti `console.log`/`alert` dengan `fetch('/api/login', ...)` |
| `homepage.html` | `templates/homepage.html` | Pakai `url_for('static', ...)` & loop Jinja `{% for p in packages %}` |
| `homepage.css` | `static/css/homepage.css` | Ganti `url('bromo.jpg')` → `url('../img/bromo.jpg')` |
| `homepage.js` | `static/js/homepage.js` | Sudah siap dipakai langsung |
| Semua foto `.jpg` | `static/img/` | Pastikan nama file & huruf besar-kecil sama persis |

### Langkah 4 — Isi Database MongoDB (`seed_users.py` & `seed_packages.py`)

Pastikan service **MongoDB** sudah berjalan (atau pakai URI MongoDB Atlas di `.env`).

1. Buat `seed_users.py` (salin dari **`README_Backend_Login.md`**).
2. Buat `seed_packages.py` (salin dari **`README_Backend_Homepage.md`**).
3. Jalankan keduanya **sekali** di terminal:

```bash
python3 seed_users.py
python3 seed_packages.py
```

Jika berhasil, di MongoDB Compass kamu akan langsung melihat database **`gastravelin_db`** berisi 2 koleksi: **`users`** (2 akun) dan **`packages`** (8 paket wisata).

### Langkah 5 — Satukan Server di `app.py`

Pastikan di dalam `app.py` terdapat semua route ini:

| Route | Method | Tugas | Akses |
| :--- | :--- | :--- | :--- |
| `/` | `GET` | Redirect ke `/login` | Publik |
| `/login` | `GET` | Menampilkan `templates/login.html` | Publik |
| `/api/login` | `POST` | Cek `email`/`username` + password hash, set `session`, balas `redirect_url` | Publik |
| `/dashboard` | `GET` | Ambil `packages` dari MongoDB, render `templates/homepage.html` | Wajib login |
| `/admin/dashboard` | `GET` | Render `templates/admin.html` | Wajib `role == "admin"` |
| `/api/packages` | `GET` | API JSON daftar & filter paket | Publik |
| `/api/admin/packages` | `POST` | Tambah paket baru ke MongoDB | Wajib `role == "admin"` |
| `/api/admin/packages/<id>` | `DELETE` | Hapus paket dari MongoDB | Wajib `role == "admin"` |
| `/logout` | `GET` | Hapus `session` & kembali ke `/login` | Wajib login |

*(Kode lengkap `app.py` tinggal gabungkan dari **`README_Backend_Login.md`** dan Bagian 3 di **`README_Backend_Homepage.md`**.)*

### Langkah 6 — Jalankan & Tes End-to-End

```bash
python3 app.py
```

Buka **`http://127.0.0.1:5000`**, lalu cek urutan ini:

- [ ] Login **`admin@gastravelin.id` / `admin123`** → otomatis masuk ke **`/admin/dashboard`**
- [ ] Login **`rizky@gmail.com` / `user123`** → otomatis masuk ke **`/dashboard`** (Homepage)
- [ ] Homepage menampilkan **3 kartu awal** + tombol **`Lihat Semua Paket (8) →`**
- [ ] Klik **`Lihat Semua Paket (8) →`** → muncul seluruh **8 paket** dari MongoDB
- [ ] Klik **`Detail paket →`** → popup modal detail terbuka sesuai paket
- [ ] Akses `/admin/dashboard` saat login sebagai `rizky` → ditolak **`403 Forbidden`**
- [ ] Klik Logout / akses `/logout` → session bersih & balik ke `/login`

---

## Pembagian Tugas Cepat dengan Tim

- **Frontend (Kamu):** Rapikan folder `templates/` & `static/`, pastikan tampilan Login + Homepage + halaman Admin sesuai desain.
- **Backend (Temanmu):** Siapkan MongoDB, jalankan `seed_users.py` & `seed_packages.py`, lalu lengkapi `app.py` agar Login & CRUD paket wisata terhubung penuh.
