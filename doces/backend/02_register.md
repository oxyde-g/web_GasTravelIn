# Backend Registrasi Akun — GasTravelIn (Python Flask + MongoDB)

> ⚠️ **Versi lama.** Kontrak final & langkah belajar manual ada di [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md).

**Bagian:** Backend | **Fase:** 1 (Auth — Registrasi) | **Target:** 27 Desember 2026 | **Tenggat Akhir Proyek:** 31 Desember 2026  
**Pasangan Frontend:** [`../frontend/02_register.md`](../frontend/02_register.md) | **Panduan Utama:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md)

## 0. Peta Fase & Kontrak API Registrasi

| Fase | Scope Backend (`app.py` & MongoDB) | Collection | Target |
| :--- | :--- | :--- | :--- |
| **Fase 1** | **`GET /register`, `POST /api/register`** — dokumen ini | `users` | **27 Des 2026** |
| **Fase 1** | `/`, `/login`, `POST /api/login`, `/logout` | `users` | Lihat `01_login.md` |
| **Fase 2** | Homepage & Detail Paket API | `packages` | Lihat `03_homepage.md` & `04_detail_paket.md` |
| **Fase 3–4** | Booking API & Admin CRUD API | `bookings`, `packages` | 28–29 Des 2026 |
| **Final** | Uji End-to-End & Security Check | Semua | **30–31 Des 2026** |

### Kontrak Request & Response `POST /api/register`
- **Request JSON (dikirim dari `register.js`):** `nama`, `username`, `email`, `whatsapp`, `password`
- **Response `201 Created`:** `{ "success": true, "message": "Registrasi berhasil! Silakan masuk." }`
- **Response `400 Bad Request`:** Validasi kosong / password kurang dari 6 karakter
- **Response `409 Conflict`:** `email` atau `username` sudah terdaftar di koleksi `users`
- **Default Role:** Selalu paksa `"role": "user"` di server (jangan terima `role` dari body request agar user tidak bisa daftar jadi admin!)

## 1. Kode Tambahan di `app.py`

Tetap memakai koleksi **`users`** dan nama field `session` yang sama (`user_id`, `nama`, `role`), cukup ditambah penyimpanan `whatsapp` dan otomatis membuat `username` dari bagian depan email (sehingga **tidak perlu mengubah form login maupun struktur database**):

```
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash


@app.route("/register", methods=["GET"])
def register_page():
    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))
    if session.get("role") == "user":
        return redirect(url_for("user_dashboard"))
    return render_template("register.html")


@app.route("/api/register", methods=["POST"])
def api_register():
    data = request.get_json() or {}
    nama = (data.get("nama") or "").strip()
    email = (data.get("email") or "").strip().lower()
    whatsapp = (data.get("whatsapp") or "").strip()
    password = data.get("password") or ""
    confirm_password = data.get("confirm_password") or ""
    agree_terms = bool(data.get("agree_terms", False))

    if not nama or not email or not whatsapp or not password:
        return jsonify({"message": "Semua kolom wajib diisi."}), 400

    if len(password) < 4:
        return jsonify({"message": "Password minimal 4 karakter."}), 400

    if password != confirm_password:
        return jsonify({"message": "Konfirmasi password tidak cocok."}), 400

    if not agree_terms:
        return jsonify({"message": "Wajib menyetujui syarat & ketentuan."}), 400

    if users_col.find_one({"email": email}):
        return jsonify({"message": "Email sudah terdaftar. Silakan masuk."}), 409

    # Buat username otomatis dari email (menjaga kompatibilitas unique index username)
    base_username = email.split("@")[0]
    username = base_username
    counter = 1
    while users_col.find_one({"username": username}):
        username = f"{base_username}{counter}"
        counter += 1

    akun_baru = {
        "nama": nama,
        "username": username,
        "email": email,
        "whatsapp": whatsapp,
        "password": generate_password_hash(password),
        "role": "user",  # Dikunci 'user' demi keamanan
        "created_at": datetime.now(timezone.utc),
    }

    result = users_col.insert_one(akun_baru)

    session.clear()
    session["user_id"] = str(result.inserted_id)
    session["nama"] = nama
    session["role"] = "user"

    return jsonify({
        "message": "Registrasi berhasil.",
        "redirect_url": "/dashboard",
    }), 201

```


## 2. Checklist Pengujian Backend Registrasi

- [ ] Pastikan `seed_users.py` sudah membuat unique index pada `email` dan `username` di koleksi `users`.
- [ ] Akses `GET http://127.0.0.1:5000/register` merender `templates/register.html` tanpa error `500`.
- [ ] Tes `POST /api/register` lewat Postman/Thunder Client atau form langsung → mengembalikan HTTP `201`.
- [ ] Cek MongoDB Compass (`gastravelin_db.users`): field `password` **wajib ter-hash** (dimulai dengan `scrypt:` / `pbkdf2:`), dan `role` bernilai `"user"`.
- [ ] Daftar ulang dengan email/username yang sama → backend menolak dengan HTTP `409 Conflict`.
- [ ] Akun baru tersebut bisa langsung dipakai login di `POST /api/login` (`01_login.md`).
