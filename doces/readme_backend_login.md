# Backend Login Role-Based — GasTravelIn (Python Flask + MongoDB)

Panduan implementasi fitur **Login 1 Pintu (Role-Based Access Control)** untuk proyek **GasTravelIn / NusaTrip** menggunakan **Python Flask** dan **MongoDB**. Akun **Admin** dan **User** masuk lewat satu halaman login yang sama, lalu otomatis diarahkan ke halaman masing-masing berdasarkan field `role` di database.

## Checklist Pekerjaan Backend & Database

* \[ \] Setup MongoDB (`gastravelin_db`) & koleksi `users`

* \[ \] Pasang *unique index* pada field `email` dan `username`

* \[ \] Jalankan `seed_users.py` untuk membuat 1 akun **Admin** dan 1 akun **User** (password di-hash)

* \[ \] Buat file `.env` untuk menyimpan `SECRET_KEY` dan `MONGO_URI` (jangan di-push ke GitHub!)

* \[ \] Implementasikan `app.py` (route `/`, `/login`, `/api/login`, `/dashboard`, `/admin/dashboard`, `/logout`)

* \[ \] Pasang proteksi session & cek `role == "admin"` pada halaman admin

* \[ \] Pindahkan file frontend ke folder `templates/` dan `static/`, lalu hubungkan `script.js` via `fetch('/api/login')`

## 1. Struktur Folder Proyek

```
gastravelin-app/
├── .env                  # Rahasia lokal (SECRET_KEY & MONGO_URI) -> masuk .gitignore
├── .gitignore
├── seed_users.py         # Skrip isi awal akun Admin & User ke MongoDB
├── app.py                # Server Flask + API Login & Session
├── templates/
│   ├── login.html        # Pindahan dari index.html
│   ├── homepage.html     # Pindahan dari homepage.html (tujuan role user)
│   └── admin.html        # Halaman khusus admin (tujuan role admin)
└── static/
    ├── css/
    │   ├── style.css
    │   └── homepage.css
    ├── js/
    │   ├── script.js
    │   └── homepage.js
    └── img/
        ├── raja_ampat.jpg
        ├── bromo.jpg
        ├── labuan-bajo.jpg
        └── nusa-penida.jpg

```

## 2. Instalasi & Konfigurasi

Install library Python yang dibutuhkan:

```
pip install flask pymongo werkzeug python-dotenv

```

Buat file `.env` di folder utama:

```
SECRET_KEY=gastravelin-rahasia-ganti-di-produksi-2026
MONGO_URI=mongodb://localhost:27017/
DB_NAME=gastravelin_db

```

Pastikan `.gitignore` minimal berisi:

```
.env
__pycache__/
*.pyc
venv/

```

## 3. Database MongoDB (`seed_users.py`)

Skema dokumen pada koleksi `users`:

```
{
  "nama": "Admin GasTravelIn",
  "username": "admin",
  "email": "admin@gastravelin.id",
  "password": "<hasil-hash-werkzeug>",
  "role": "admin",
  "created_at": "2026-12-26T10:30:00Z"
}

```

Buat file `seed_users.py` (cukup dijalankan **sekali** di awal untuk akun uji coba):

```
import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from pymongo import MongoClient
from werkzeug.security import generate_password_hash

load_dotenv()
client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017/"))
db = client[os.getenv("DB_NAME", "gastravelin_db")]
users_col = db["users"]

# Mencegah email atau username kembar
users_col.create_index("email", unique=True)
users_col.create_index("username", unique=True)

akun_awal = [
    {
        "nama": "Admin GasTravelIn",
        "username": "admin",
        "email": "admin@gastravelin.id",
        "password": generate_password_hash("admin123"),
        "role": "admin",
        "created_at": datetime.now(timezone.utc),
    },
    {
        "nama": "Rizky Pratama",
        "username": "rizky",
        "email": "rizky@gmail.com",
        "password": generate_password_hash("user123"),
        "role": "user",
        "created_at": datetime.now(timezone.utc),
    },
]

for akun in akun_awal:
    if not users_col.find_one({"email": akun["email"]}):
        users_col.insert_one(akun)
        print(f"Berhasil membuat akun: {akun['email']} (role: {akun['role']})")
    else:
        print(f"Akun sudah ada, dilewati: {akun['email']}")

```

## 4. Server & API Login Flask (`app.py`)

```
import os
from datetime import timedelta
from dotenv import load_dotenv
from flask import (
    Flask,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from pymongo import MongoClient
from werkzeug.security import check_password_hash

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "kunci-darurat-dev")
app.permanent_session_lifetime = timedelta(days=7)

client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017/"))
db = client[os.getenv("DB_NAME", "gastravelin_db")]
users_col = db["users"]


@app.route("/")
def index():
    return redirect(url_for("login_page"))


@app.route("/login", methods=["GET"])
def login_page():
    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))
    if session.get("role") == "user":
        return redirect(url_for("user_dashboard"))
    return render_template("login.html")


@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json() or {}
    identifier = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    remember = bool(data.get("remember", False))

    if not identifier or not password:
        return jsonify({"message": "Email/username dan password wajib diisi."}), 400

    # Login bisa memakai email ATAU username
    user = users_col.find_one({
        "$or": [{"email": identifier}, {"username": identifier}]
    })

    if not user or not check_password_hash(user["password"], password):
        return jsonify({"message": "Email/username atau password salah."}), 401

    session.clear()
    session.permanent = remember
    session["user_id"] = str(user["_id"])
    session["nama"] = user["nama"]
    session["role"] = user["role"]

    tujuan = "/admin/dashboard" if user["role"] == "admin" else "/dashboard"

    return jsonify({
        "message": "Login berhasil.",
        "role": user["role"],
        "nama": user["nama"],
        "redirect_url": tujuan,
    }), 200


@app.route("/dashboard")
def user_dashboard():
    if "user_id" not in session:
        return redirect(url_for("login_page"))
    return render_template("homepage.html", nama_user=session.get("nama"))


@app.route("/admin/dashboard")
def admin_dashboard():
    if "user_id" not in session:
        return redirect(url_for("login_page"))
    if session.get("role") != "admin":
        return "Akses ditolak: Halaman ini khusus Admin.", 403
    return render_template("admin.html", nama_user=session.get("nama"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)

```

## 5. Integrasi Frontend (`templates/` & `static/`)

### `templates/login.html`

```
<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}" />
<!-- ... isi form login tetap sama ... -->
<script src="{{ url_for('static', filename='js/script.js') }}"></script>

```

### `static/css/style.css`

```
background-image: url('../img/raja_ampat.jpg');

```

### `static/js/script.js`

Bagian ambil elemen & tombol **Lihat/Tutup** password tetap sama. Ganti bagian `submit` menjadi:

```
loginForm.addEventListener('submit', async (event) => {
  event.preventDefault();

  const email = document.getElementById('email').value.trim();
  const password = passwordInput.value;
  const remember = document.getElementById('remember').checked;

  try {
    const response = await fetch('/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password, remember }),
    });

    const data = await response.json();

    if (response.ok) {
      window.location.href = data.redirect_url;
    } else {
      alert(data.message || 'Gagal masuk. Coba lagi.');
    }
  } catch (err) {
    alert('Tidak dapat terhubung ke server Python.');
  }
});

```

### `templates/admin.html` (Sementara untuk Uji Coba)

```
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <title>Admin Panel — GasTravelIn</title>
</head>
<body style="font-family: sans-serif; padding: 40px;">
  <h1>Halo Admin, {{ nama_user }}!</h1>
  <p>Halaman pengelolaan paket wisata MongoDB.</p>
  <a href="/logout">Keluar (Logout)</a>
</body>
</html>

```

## 6. Menjalankan & Menguji Aplikasi

```
python3 seed_users.py
python3 app.py

```

Buka **`http://127.0.0.1:5000`**, lalu cek skenario berikut:

| Skenario | Input / Aksi | Hasil yang Diharapkan | 
| ----- | ----- | ----- | 
| Login Admin | `admin@gastravelin.id` / `admin123` | Redirect ke `/admin/dashboard` | 
| Login User (Email) | `rizky@gmail.com` / `user123` | Redirect ke `/dashboard` | 
| Login User (Username) | `rizky` / `user123` | Redirect ke `/dashboard` | 
| Password Salah | `rizky@gmail.com` / `salah999` | Error `401` *"Email/username atau password salah."* | 
| Proteksi Role | Login sebagai `rizky`, akses `/admin/dashboard` | Ditolak `403 Akses ditolak` | 
| Logout | Akses `/logout` | Session dihapus & kembali ke `/login` | 

## Catatan Keamanan Produksi

* Set `debug=False` di `app.py` sebelum hosting.

* Ganti `SECRET_KEY` di `.env` dengan string acak panjang.

* Gunakan HTTPS dan pastikan `.env` tidak pernah ter-commit ke GitHub.