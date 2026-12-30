# Backend 06 — Admin Dashboard (CRUD Paket & Kelola Booking)

**Collection:** `users`, `packages`, `bookings`  
**Pasangan Frontend:** [`../frontend/07_admin_dashboard.md`](../frontend/07_admin_dashboard.md)  
**Kontrak lengkap:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md) bagian 7  
**Ringkasan desain:** [`../DESIGN_STITCH.md`](../DESIGN_STITCH.md) bagian 7  
**Prasyarat:** route login/session, `packages` sudah berisi data, booking & pembayaran (Fase 3) sudah jalan.

> Semua API admin **wajib** `session["role"] == "admin"`. Kalau bukan admin → `403` JSON `{ "message": "Akses ditolak: khusus Admin." }`. Frontend yang menyembunyikan tombol bukan keamanan — proteksi sebenarnya ada di backend.

## Yang dipelajari
- Proteksi role di route halaman & API (JSON `403`, bukan redirect HTML).
- CRUD MongoDB dari body JSON: `insert_one`, `update_one`, dan soft delete (`update_one` set `is_deleted: true`); `delete_one` hanya untuk hapus akun pelanggan.
- Query statistik sederhana + aggregation `$group` / `$sum`.
- Validasi `ObjectId` agar ID ngawur tidak bikin crash `500`.
- Sinkronisasi status booking dengan data `payment` dan stok kursi jadwal.
- Mengembalikan kursi hanya sekali saat booking dibatalkan (idempoten).

## 0. Persiapan `app.py`

Pastikan bagian atas `app.py` sudah punya import dan collection berikut:

```python
from datetime import datetime, timezone
from functools import wraps
from flask import (
    Flask, jsonify, redirect, render_template, request, session, url_for
)
from pymongo import MongoClient
from bson.objectid import ObjectId, InvalidId
```

```python
client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
db = client[os.getenv("DB_NAME", "gastravelin_db")]
users_col = db["users"]
packages_col = db["packages"]
bookings_col = db["bookings"]   # tambahkan ini kalau belum ada
audit_col = db["audit_logs"]    # untuk log audit (bagian 10.3)
```

Perbaiki juga helper lama yang masih typo di `app.py` (dipakai route admin nanti):

```python
def find_package_by_id(package_id):
    """Cari paket aktif (belum di-soft-delete) berdasarkan ObjectId MongoDB."""
    try:
        oid = ObjectId(package_id)
    except (InvalidId, TypeError):
        return None
    return packages_col.find_one({"_id": oid, "is_deleted": {"$ne": True}})
```

Pastikan `GET /api/packages` sudah ada dari Fase 2 (lihat [`03_homepage.md`](03_homepage.md)). Bentuk response-nya harus:

```json
{
  "total": 8,
  "packages": [
    { "id": "665f...", "title": "...", "location": "...", "duration": "3H2M", "month": "desember", "price": 2500000, "seats": 5, "image": "labuan_bajo.jpg", "is_popular": true }
  ]
}
```

> Frontend admin memanggil `GET /api/packages` tanpa query dan membaca `response.packages`. Field `id` wajib string (bukan `_id` ObjectId).

### Helper baru: proteksi admin, konversi angka, normalisasi status, serialisasi booking

Salin helper berikut (juga dipakai modul booking/pembayaran):

```python
VALID_BOOKING_STATUSES = {
    "menunggu_pembayaran", "dp", "lunas", "sudah_berangkat", "batal",
}

BOOKING_STATUS_ALIASES = {
    "menunggu_pembayaran": ["menunggu_pembayaran", "Menunggu Pembayaran"],
    "dp": ["dp", "DP 30%"],
    "lunas": ["lunas", "Lunas"],
    "sudah_berangkat": ["sudah_berangkat", "Sudah Berangkat"],
    "batal": ["batal", "Dibatalkan"],
}


def admin_api_required(fn):
    """Semua API admin wajib login dengan role admin; kalau tidak -> 403 JSON."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session or session.get("role") != "admin":
            return jsonify({"message": "Akses ditolak: khusus Admin."}), 403
        return fn(*args, **kwargs)
    return wrapper


def to_int(value):
    """Ubah angka / string '2.500.000' menjadi int; gagal -> None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return int(value)
    if isinstance(value, str):
        value = value.replace(".", "").replace(",", "").strip()
        try:
            return int(value)
        except ValueError:
            return None
    return None


def iso_or_none(value):
    return value.isoformat() if isinstance(value, datetime) else value


def normalize_booking_status(value):
    value = value or "menunggu_pembayaran"
    for canonical, aliases in BOOKING_STATUS_ALIASES.items():
        if value in aliases:
            return canonical
    return value


def format_deadline(value):
    """Format batas pembayaran agar enak dibaca di halaman pembayaran."""
    if isinstance(value, datetime):
        return value.strftime("%d-%m-%Y %H:%M UTC")
    return value


def serialize_booking(doc):
    """Ubah dokumen booking MongoDB menjadi dict aman untuk JSON."""
    if not doc:
        return None

    payment = dict(doc.get("payment") or {
        "type": None, "amount_paid": 0, "status": "unpaid", "paid_at": None,
    })
    payment["paid_at"] = iso_or_none(payment.get("paid_at"))

    history = []
    for item in doc.get("payment_history") or []:
        h = dict(item)
        h["paid_at"] = iso_or_none(h.get("paid_at"))
        history.append(h)

    return {
        "_id": str(doc["_id"]),
        "booking_code": doc.get("booking_code", ""),
        "user_id": doc.get("user_id", ""),
        "package_id": doc.get("package_id", ""),
        "package_title": doc.get("package_title", ""),
        "schedule_id": doc.get("schedule_id", ""),
        "schedule_label": doc.get("schedule_label", ""),
        "participants": doc.get("participants", []),
        "participant_count": int(doc.get("participant_count", 0)),
        "price_per_person": int(doc.get("price_per_person", 0)),
        "total_price": int(doc.get("total_price", 0)),
        "service_fee": int(doc.get("service_fee", 0)),
        "payment": payment,
        "payment_history": history,
        "status": normalize_booking_status(doc.get("status")),
        "deadline": format_deadline(doc.get("deadline")),
        "admin_note": doc.get("admin_note", ""),
        "created_at": iso_or_none(doc.get("created_at")),
        "updated_at": iso_or_none(doc.get("updated_at")),
    }


def catat_log(aksi, target, alasan=""):
    """Simpan log audit setelah mutasi admin berhasil."""
    audit_col.insert_one({
        "admin_id": str(session.get("user_id", "")),
        "admin_nama": session.get("nama", "Admin"),
        "aksi": aksi,
        "target": str(target),
        "alasan": (alasan or "").strip(),
        "created_at": datetime.now(timezone.utc),
    })
```

## 1. Route & API

| Method | Endpoint | Auth | Fungsi |
| :--- | :--- | :--- | :--- |
| `GET` | `/admin/dashboard` | login + role `admin` | Render `templates/admin.html` |
| `GET` | `/api/admin/stats` | admin | Statistik dashboard |
| `GET` | `/api/packages` | publik/login | List paket (sudah ada, dipakai ulang) |
| `POST` | `/api/admin/packages` | admin | Tambah paket |
| `PUT` | `/api/admin/packages/<id>` | admin | Edit paket |
| `DELETE` | `/api/admin/packages/<id>` | admin | Soft delete paket (set `is_deleted: true`, bukan hapus fisik) |
| `GET` | `/api/admin/bookings` | admin | List semua booking (opsional `?status=`) |
| `PATCH` | `/api/admin/bookings/<booking_code>/status` | admin | Ubah status booking |
| `GET` | `/api/admin/schedules` | admin | List semua jadwal dari seluruh paket (flatten) |
| `POST` | `/api/admin/packages/<id>/schedules` | admin | Tambah jadwal keberangkatan ke paket |
| `DELETE` | `/api/admin/packages/<id>/schedules/<schedule_id>` | admin | Tutup/hapus jadwal dari paket |
| `GET` | `/api/admin/customers` | admin | Direktori pelanggan (`role == "user"`) + total belanja |
| `DELETE` | `/api/admin/customers/<id>` | admin | Hapus akun pelanggan |
| `GET` | `/api/admin/logs` | admin | Log audit aktivitas admin terbaru |

> **Konsistensi nama file frontend:** route halaman merender `templates/admin.html`; aset frontend yang dirujuk: `static/css/admin.css` dan `static/js/admin.js`. Kalau file di repo masih bernama `admin_dashboard.*`, frontend yang rename — backend tidak perlu diubah untuk urusan nama template.

Nilai `status` booking yang valid:

```python
VALID_BOOKING_STATUSES = {
    "menunggu_pembayaran", "dp", "lunas", "sudah_berangkat", "batal"
}
```

## 2. Halaman `GET /admin/dashboard`

- Belum login → redirect `/login`.
- Login tapi bukan admin → redirect `/dashboard` (jangan render halaman admin). API admin tetap membalas `403` JSON.
- Admin → render `admin.html` dengan `nama_admin` dari session.

```python
@app.route("/admin/dashboard")
def admin_dashboard():
    if "user_id" not in session:
        return redirect(url_for("login_page"))
    if session.get("role") != "admin":
        return redirect(url_for("user_dashboard"))

    return render_template("admin.html", nama=session.get("nama"))
```

> Contoh di atas sama dengan `app.py` final: non-admin di-redirect ke `user_dashboard`, template `admin.html` memakai `nama`. Proteksi API admin tetap `403` JSON lewat `@admin_api_required`.

## 3. `GET /api/admin/stats`

Hitung langsung dari MongoDB:

- `total_packages` → jumlah dokumen `packages` yang **belum di-soft-delete** (`is_deleted != true`)
- `total_bookings` → jumlah dokumen `bookings`
- `pending_bookings` → booking berstatus `menunggu_pembayaran` (termasuk data lama `"Menunggu Pembayaran"`)
- `total_revenue` → jumlah `payment.amount_paid` untuk booking yang **bukan** `batal` (termasuk data lama `"Dibatalkan"`)
- `total_customers` → jumlah user dengan `role == "user"` (dipakai KPI Total Pelanggan)
- `total_logs` → jumlah dokumen `audit_logs` (0 kalau belum ada)

```python
@app.route("/api/admin/stats", methods=["GET"])
@admin_api_required
def api_admin_stats():
    total_packages = packages_col.count_documents({"is_deleted": {"$ne": True}})
    total_bookings = bookings_col.count_documents({})
    pending_bookings = bookings_col.count_documents({
        "status": {"$in": ["menunggu_pembayaran", "Menunggu Pembayaran"]}
    })

    pipeline = [
        {"$match": {"status": {"$nin": ["batal", "Dibatalkan"]}}},
        {"$group": {
            "_id": None,
            "total": {"$sum": {"$ifNull": ["$payment.amount_paid", 0]}},
        }},
    ]
    hasil = list(bookings_col.aggregate(pipeline))
    total_revenue = int(hasil[0]["total"]) if hasil else 0

    return jsonify({
        "total_packages": total_packages,
        "total_bookings": total_bookings,
        "total_revenue": total_revenue,
        "pending_bookings": pending_bookings,
        "total_customers": users_col.count_documents({"role": "user"}),
        "total_logs": audit_col.count_documents({}),
    }), 200
```

Contoh response:

```json
{
  "total_packages": 8,
  "total_bookings": 3,
  "total_revenue": 3675000,
  "pending_bookings": 1,
  "total_customers": 4,
  "total_logs": 12
}
```

> `$ifNull` dipakai supaya dokumen lama yang belum punya `payment.amount_paid` tidak bikin error agregasi. Booking `batal` tidak dihitung pendapatan, dan paket ter-soft-delete tidak dihitung di `total_packages`.

## 4. `GET /api/packages` (dipakai ulang)

Tidak perlu route baru. Pakai route publik dari [`03_homepage.md`](03_homepage.md) (`api_get_packages`) tanpa query parameter. Yang penting untuk frontend admin:

- Response harus `{ "total": n, "packages": [...] }`.
- **Wajib filter `is_deleted != true`** supaya paket yang sudah dihapus tidak muncul di tabel admin.
- Setiap paket punya `id` (string), `title`, `location`, `duration`, `month`, `price` (angka), `seats` (angka), `is_popular`.

Kalau route itu belum dibuat sama sekali, minimal:

```python
@app.route("/api/packages", methods=["GET"])
def api_get_packages():
    query = {"is_deleted": {"$ne": True}}
    hasil = [serialize_package(p) for p in packages_col.find(query)]
    return jsonify({"total": len(hasil), "packages": hasil}), 200
```

> Kalau versi lengkap di `03_homepage.md` sudah ada (dengan filter `dest`, `month`, `duration`), pastikan query dasarnya `{"is_deleted": {"$ne": True}}` dan filter bulan memakai regex case-insensitive.

## 5. `POST /api/admin/packages` — Tambah Paket

Validasi server:

| Field | Aturan |
| :--- | :--- |
| `title`, `location`, `duration`, `month` | string wajib, tidak kosong setelah `strip()`; `month` disimpan lowercase |
| `price` | wajib, angka > 0 (terima `2500000` atau `"2.500.000"`) |
| `seats` | wajib, integer ≥ 1 |
| `image` | opsional, default `labuan_bajo.jpg` (pastikan file ada di `static/img/`) |
| `description`, `highlights`, `itinerary`, `gallery` | opsional, beri default aman |
| `schedules` | opsional; kalau kosong **wajib buat 1 jadwal default** dengan `seats_left = seats` supaya halaman detail & booking tidak error |

Field soft delete diset saat paket dibuat: `is_deleted: False`, `deleted_at: None`. Setelah insert, panggil `catat_log("tambah_paket", title)`.

```python
@app.route("/api/admin/packages", methods=["POST"])
@admin_api_required
def api_create_package():
    data = request.get_json(silent=True) or {}

    title = (data.get("title") or "").strip()
    location = (data.get("location") or "").strip()
    duration = (data.get("duration") or "").strip()
    month = (data.get("month") or "").strip().lower()
    price = to_int(data.get("price"))
    seats = to_int(data.get("seats"))

    if not title or not location or not duration or not month:
        return jsonify({"message": "Nama paket, destinasi, durasi, dan bulan wajib diisi."}), 400
    if price is None or price <= 0:
        return jsonify({"message": "Harga paket harus berupa angka lebih dari 0."}), 400
    if seats is None or seats < 1:
        return jsonify({"message": "Kapasitas kursi minimal 1."}), 400

    image = (data.get("image") or "labuan_bajo.jpg").strip() or "labuan_bajo.jpg"

    schedules = data.get("schedules")
    if not isinstance(schedules, list) or not schedules:
        slug = "".join(ch if ch.isalnum() else "-" for ch in title.lower()).strip("-")[:24] or "paket"
        schedules = [{
            "id": f"sch-{slug}-{int(datetime.now(timezone.utc).timestamp())}",
            "label": (data.get("schedule_label") or month.title()),
            "seats_total": seats,
            "seats_left": seats,
        }]

    gallery = data.get("gallery") if isinstance(data.get("gallery"), list) else []
    if not gallery:
        gallery = [image, image, image]
    while len(gallery) < 3:
        gallery.append(image)

    now = datetime.now(timezone.utc)
    dokumen_baru = {
        "title": title,
        "location": location,
        "duration": duration,
        "duration_label": data.get("duration_label") or duration,
        "month": month,
        "price": price,
        "seats": seats,
        "image": image,
        "gallery": gallery[:3],
        "dest_keywords": (data.get("dest_keywords") or f"{title} {location}").lower(),
        "description": data.get("description") or "",
        "highlights": data.get("highlights") if isinstance(data.get("highlights"), list) else [],
        "itinerary": data.get("itinerary") if isinstance(data.get("itinerary"), list) else [],
        "schedules": schedules,
        "is_popular": bool(data.get("is_popular", False)),
        # penanda soft delete
        "is_deleted": False,
        "deleted_at": None,
        "created_at": now,
        "updated_at": now,
    }

    inserted = packages_col.insert_one(dokumen_baru)
    catat_log("tambah_paket", title)

    return jsonify({
        "message": "Paket wisata berhasil ditambahkan.",
        "id": str(inserted.inserted_id),
        "package_id": str(inserted.inserted_id),
    }), 201
```

Contoh body dari `admin.js`:

```json
{
  "title": "Open Trip Labuan Bajo 3H2M",
  "location": "Labuan Bajo, NTT",
  "duration": "3H2M",
  "month": "Desember",
  "price": 2450000,
  "seats": 10
}
```

Response `201`:

```json
{"message": "Paket wisata berhasil ditambahkan.", "id": "665f...", "package_id": "665f..."}
```

> **Penting:** `schedules` default di atas wajib ada. Tanpa itu, halaman detail & booking tidak menemukan jadwal. Frontend admin tidak mengirim `schedules`, jadi backend yang membuatnya.

## 6. `PUT /api/admin/packages/<id>` — Edit Paket

- ID tidak valid (`bukan ObjectId`) → `400 { "message": "ID paket tidak valid." }`.
- Paket tidak ada atau sudah di-soft-delete → `404`.
- Hanya field yang dikirim yang di-update (`$set`), jadi field lain tidak tertimpa.
- Kalau `title`/`location` berubah dan `dest_keywords` tidak dikirim, hitung ulang dari data lama di DB.
- `schedules` yang sudah ada **jangan ditimpa** kalau field itu tidak dikirim (kursi yang sudah terpakai booking tetap aman).
- Setelah update, panggil `catat_log("edit_paket", ...)`.

```python
@app.route("/api/admin/packages/<package_id>", methods=["PUT"])
@admin_api_required
def api_admin_update_package(package_id):
    try:
        oid = ObjectId(package_id)
    except (InvalidId, TypeError):
        return jsonify({"message": "ID paket tidak valid."}), 400

    doc = packages_col.find_one({"_id": oid, "is_deleted": {"$ne": True}})
    if not doc:
        return jsonify({"message": "Paket wisata tidak ditemukan."}), 404

    data = request.get_json(silent=True) or {}
    updates = {}

    for field in ("title", "location", "duration", "month", "image",
                  "description", "duration_label", "dest_keywords"):
        if field in data:
            value = str(data.get(field) or "").strip()
            if field == "month":
                value = value.lower()
            if field in ("title", "location", "duration", "month") and not value:
                return jsonify({"message": f"Field {field} tidak boleh kosong."}), 400
            updates[field] = value

    if "price" in data:
        price = to_int(data.get("price"))
        if price is None or price <= 0:
            return jsonify({"message": "Harga paket harus berupa angka lebih dari 0."}), 400
        updates["price"] = price

    if "seats" in data:
        seats = to_int(data.get("seats"))
        if seats is None or seats < 1:
            return jsonify({"message": "Kapasitas kursi minimal 1."}), 400
        updates["seats"] = seats

    if "is_popular" in data:
        updates["is_popular"] = bool(data.get("is_popular"))

    for field in ("gallery", "highlights", "itinerary", "schedules"):
        if field in data:
            if not isinstance(data[field], list):
                return jsonify({"message": f"Field {field} harus berupa list."}), 400
            updates[field] = data[field]

    if ("title" in updates or "location" in updates) and "dest_keywords" not in updates:
        judul = updates.get("title", doc.get("title", ""))
        lokasi = updates.get("location", doc.get("location", ""))
        updates["dest_keywords"] = f"{judul} {lokasi}".lower()

    if not updates:
        return jsonify({"message": "Tidak ada data yang dikirim untuk diubah."}), 400

    updates["updated_at"] = datetime.now(timezone.utc)
    result = packages_col.update_one(
        {"_id": oid, "is_deleted": {"$ne": True}},
        {"$set": updates},
    )
    if result.matched_count == 0:
        return jsonify({"message": "Paket wisata tidak ditemukan."}), 404

    catat_log("edit_paket", updates.get("title") or doc.get("title") or package_id)
    return jsonify({"message": "Paket wisata berhasil diperbarui."}), 200
```

> **Catatan `seats` vs `schedules[].seats_left`:** `seats` di dokumen paket adalah kapasitas ringkasan. Stok yang dipakai saat booking adalah `schedules[].seats_left`. Untuk MVP, update `seats` tidak perlu mengubah `schedules` yang sudah berjalan.

## 7. `DELETE /api/admin/packages/<id>` — Soft Delete Paket

- ID tidak valid → `400`.
- Paket tidak ditemukan / sudah di-soft-delete → `404`.
- Tolak `409` kalau masih ada booking aktif (`menunggu_pembayaran`, `dp`, `lunas`, termasuk alias lama).
- **Bukan `delete_one`:** set `is_deleted: True`, `deleted_at: now`, `updated_at: now`. Dokumen tetap ada di MongoDB.
- Panggil `catat_log("hapus_paket", judul, "Soft delete")`.
- Semua query publik/admin/detail/booking/statistik/jadwal wajib memfilter `is_deleted != true`.

```python
@app.route("/api/admin/packages/<package_id>", methods=["DELETE"])
@admin_api_required
def api_delete_package(package_id):
    try:
        oid = ObjectId(package_id)
    except (InvalidId, TypeError):
        return jsonify({"message": "ID paket tidak valid."}), 400

    doc = packages_col.find_one(
        {"_id": oid, "is_deleted": {"$ne": True}},
        {"title": 1},
    )
    if not doc:
        return jsonify({"message": "Paket wisata tidak ditemukan."}), 404

    # Tolak soft delete kalau masih ada booking aktif.
    booking_aktif = bookings_col.count_documents({
        "package_id": package_id,
        "status": {
            "$in": [
                "menunggu_pembayaran", "Menunggu Pembayaran",
                "dp", "DP 30%",
                "lunas", "Lunas",
            ]
        },
    })
    if booking_aktif > 0:
        return jsonify({
            "message": "Paket tidak bisa dihapus karena masih ada booking aktif."
        }), 409

    now = datetime.now(timezone.utc)
    packages_col.update_one(
        {"_id": oid, "is_deleted": {"$ne": True}},
        {"$set": {
            "is_deleted": True,
            "deleted_at": now,
            "updated_at": now,
        }},
    )

    judul = doc.get("title") or package_id
    catat_log("hapus_paket", judul, "Soft delete")
    return jsonify({"message": "Paket wisata berhasil dihapus."}), 200
```

> Booking historis tetap menyimpan `package_title`, `schedule_label`, `total_price`, dll., jadi tidak ikut terhapus. Untuk restore, admin cukup set `is_deleted: false`, `deleted_at: null` lewat endpoint terpisah/manual.

## 8. `GET /api/admin/bookings` — List Booking

- Query `?status=` opsional; kalau diisi harus salah satu status valid (atau alias lama), kalau tidak → `400`.
- Filter status memakai `BOOKING_STATUS_ALIASES` supaya data lama seperti `"Menunggu Pembayaran"` tetap ikut.
- Urutkan terbaru: `.sort("created_at", -1)`.
- Response: `{ "total": n, "bookings": [ ... ] }` dengan tiap booking sudah diserialisasi (`_id` string, status canonical, tanggal ISO string).

```python
@app.route("/api/admin/bookings", methods=["GET"])
@admin_api_required
def api_admin_list_bookings():
    status = (request.args.get("status") or "").strip()
    query = {}

    if status:
        status = normalize_booking_status(status)
        if status not in VALID_BOOKING_STATUSES:
            return jsonify({"message": "Status booking tidak valid."}), 400
        query["status"] = {"$in": BOOKING_STATUS_ALIASES[status]}

    docs = bookings_col.find(query).sort("created_at", -1)
    bookings = [serialize_booking(doc) for doc in docs]

    return jsonify({"total": len(bookings), "bookings": bookings}), 200
```

Contoh response:

```json
{
  "total": 1,
  "bookings": [
    {
      "_id": "665f...",
      "booking_code": "TRV-2026-8841",
      "package_id": "665e...",
      "package_title": "Open Trip Labuan Bajo 3H2M",
      "schedule_id": "sch-lbj-2026-1210",
      "schedule_label": "10 Des – 12 Des 2026",
      "participants": [
        {"nama": "Rizky Pratama", "email": "rizky@gmail.com", "telepon": "08123456789"}
      ],
      "participant_count": 1,
      "total_price": 2450000,
      "payment": {"type": null, "amount_paid": 0, "status": "unpaid", "paid_at": null},
      "payment_history": [],
      "status": "menunggu_pembayaran",
      "deadline": "31-12-2026 10:00 UTC",
      "created_at": "2026-12-29T10:00:00+00:00",
      "updated_at": "2026-12-29T10:00:00+00:00"
    }
  ]
}
```

> Pemesan utama di tabel admin = `participants[0]["nama"]` (dihitung di frontend `admin.js`).

## 9. `PATCH /api/admin/bookings/<booking_code>/status` — Ubah Status Booking

Ini endpoint paling penting. Aturan:

- Body: `{ "status": "...", "alasan": "opsional" }`.
- `status` dinormalisasi lewat `normalize_booking_status()` (alias lama seperti `"Menunggu Pembayaran"` diterima) lalu wajib salah satu dari `VALID_BOOKING_STATUSES`, kalau tidak → `400`.
- Booking tidak ada → `404`.
- Booking `batal` bersifat **final** (tidak bisa diubah lagi) → `400`, supaya kursi tidak dikembalikan dua kali.
- `batal` → update dengan filter status bukan `batal`/`Dibatalkan`, lalu kembalikan kursi ke jadwal (`$inc` `schedules.$.seats_left` sebanyak `participant_count`) dan catat log `batal_booking`.
- `dp` → `amount_paid = total_price * 30 // 100`, `payment.status = "dp"`, catat history tipe `"dp"` kalau sebelumnya belum ada pembayaran.
- `lunas` → `amount_paid = total_price`, `payment.status = "paid"`, `payment.type = "lunas"`, `paid_at = now`:
  - kalau sebelumnya belum bayar → history tipe `"lunas"` sebesar `total_price`.
  - kalau sebelumnya sudah `dp` → history tipe `"pelunasan"` sebesar `total_price - amount_paid`.
- `sudah_berangkat` → ubah status saja, data `payment` dibiarkan.
- `menunggu_pembayaran` → hanya untuk booking yang belum dibayar; booking yang sudah `dp`/`lunas` tidak boleh diturunkan (cegah data bayar hilang).
- `alasan` disimpan ke `admin_note` (opsional) dan dicatat ke audit log `status_booking` / `batal_booking`.

```python
@app.route("/api/admin/bookings/<booking_code>/status", methods=["PATCH"])
@admin_api_required
def api_admin_update_booking_status(booking_code):
    data = request.get_json(silent=True) or {}
    new_status = normalize_booking_status((data.get("status") or "").strip())
    alasan = (data.get("alasan") or "").strip()

    if new_status not in VALID_BOOKING_STATUSES:
        return jsonify({"message": "Status booking tidak valid."}), 400

    booking = bookings_col.find_one({"booking_code": booking_code})
    if not booking:
        return jsonify({"message": "Booking tidak ditemukan."}), 404

    old_status = normalize_booking_status(booking.get("status"))
    if old_status == "batal":
        return jsonify({"message": "Booking yang sudah batal tidak dapat diubah lagi."}), 400
    if old_status == new_status:
        return jsonify({"message": "Status booking sudah sama."}), 400
    if new_status == "menunggu_pembayaran" and old_status in ("dp", "lunas", "sudah_berangkat"):
        return jsonify({"message": "Booking yang sudah dibayar tidak dapat dikembalikan ke Menunggu."}), 400
    if new_status == "dp" and old_status in ("lunas", "sudah_berangkat"):
        return jsonify({"message": "Booking sudah lunas."}), 400

    now = datetime.now(timezone.utc)
    total_price = int(booking.get("total_price", 0))
    participant_count = int(booking.get("participant_count", 0))

    payment = dict(booking.get("payment") or {
        "type": None, "amount_paid": 0, "status": "unpaid", "paid_at": None,
    })
    history = list(booking.get("payment_history") or [])

    updates = {"status": new_status, "updated_at": now}
    if alasan:
        updates["admin_note"] = alasan

    if new_status == "dp":
        amount = total_price * 30 // 100
        sudah_bayar = int(payment.get("amount_paid") or 0)
        if sudah_bayar == 0:
            history.append({"type": "dp", "amount": amount, "paid_at": now})
        payment.update({
            "type": "dp",
            "amount_paid": amount,
            "status": "dp",
            "paid_at": now,
        })
        updates["payment"] = payment
        updates["payment_history"] = history

    elif new_status == "lunas":
        sudah_bayar = int(payment.get("amount_paid") or 0)
        if sudah_bayar == 0:
            history.append({"type": "lunas", "amount": total_price, "paid_at": now})
        elif sudah_bayar < total_price:
            history.append({
                "type": "pelunasan",
                "amount": total_price - sudah_bayar,
                "paid_at": now,
            })
        payment.update({
            "type": "lunas",
            "amount_paid": total_price,
            "status": "paid",
            "paid_at": now,
        })
        updates["payment"] = payment
        updates["payment_history"] = history

    elif new_status == "batal":
        result = bookings_col.update_one(
            {"booking_code": booking_code, "status": {"$nin": ["batal", "Dibatalkan"]}},
            {"$set": updates},
        )
        if result.modified_count == 0:
            return jsonify({"message": "Booking sudah dibatalkan."}), 400

        try:
            oid_paket = ObjectId(booking.get("package_id", ""))
        except (InvalidId, TypeError):
            oid_paket = None

        if oid_paket is not None and participant_count > 0:
            packages_col.update_one(
                {"_id": oid_paket, "schedules.id": booking.get("schedule_id")},
                {"$inc": {"schedules.$.seats_left": participant_count}},
            )

        catat_log("batal_booking", booking_code, alasan or "Pembatalan oleh admin")
        return jsonify({
            "message": "Reservasi dibatalkan dan kursi dikembalikan.",
            "status": "batal",
        }), 200

    bookings_col.update_one({"booking_code": booking_code}, {"$set": updates})
    catat_log("status_booking", booking_code, alasan or f"{old_status} -> {new_status}")

    return jsonify({
        "message": "Status booking berhasil diperbarui.",
        "status": new_status,
    }), 200
```

Contoh request & response:

`PATCH /api/admin/bookings/TRV-2026-8841/status`

```json
{ "status": "lunas", "alasan": "Verifikasi transfer bank" }
```

```json
{"message": "Status booking berhasil diperbarui.", "status": "lunas"}
```

> **Catatan pembayaran:** kalau admin mengubah `menunggu_pembayaran` → `lunas` langsung (tanpa DP), `payment_history` berisi satu entri `lunas` sebesar `total_price`. Kalau sudah `dp` lalu diubah ke `lunas`, entri barunya `pelunasan` sebesar selisih `total_price - amount_paid` — sama seperti alur user di halaman pembayaran.

## 10. Tab Jadwal & Pelanggan + Log Audit (dipakai frontend tab ke-4)

Frontend tab **Jadwal & Pelanggan** dan tabel **Log Audit** sekarang mengikuti desain Stitch (`screens/admin-dashboard/AdminDashboard.html`). Endpoint di bawah ini **wajib ditambahkan** supaya tab tersebut berisi data asli (bukan hardcode). Semua query jadwal hanya membaca paket dengan `is_deleted != true`.

### 10.1 Jadwal keberangkatan

Jadwal tetap disimpan sebagai subdocument `packages[].schedules` (jangan buat collection terpisah).

| Method | Endpoint | Body | Efek |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/admin/schedules` | — | Flatten semua `schedules` dari paket aktif (`is_deleted != true`) |
| `POST` | `/api/admin/packages/<id>/schedules` | `{ "label": "17 Des – 19 Des 2026", "seats_left": 12, "seats_total": 12 }` | `$push` ke `schedules` dengan `id` unik + catat log |
| `DELETE` | `/api/admin/packages/<id>/schedules/<schedule_id>` | — | `$pull` jadwal dari `schedules` |

Response `GET /api/admin/schedules`:

```json
{
  "total": 2,
  "schedules": [
    {
      "package_id": "665f...",
      "package_title": "Open Trip Labuan Bajo 3H2M",
      "schedule_id": "sch-lbj-2026-1210",
      "label": "10 Des – 12 Des 2026",
      "seats_total": 12,
      "seats_left": 9,
      "filled": 3
    }
  ]
}
```

Aturan:
- `label` wajib string tidak kosong; `seats_left` wajib integer >= 1 (kalau `seats_total` tidak dikirim, samakan dengan `seats_left`).
- `schedule_id` unik dalam paket, misalnya `f"sch-{slug}-{acak}"`.
- Response `POST`: `201 {"message": "Jadwal ditambahkan.", "schedule_id": "..."}`; paket tidak ada → `404`; ID bukan ObjectId → `400`.
- Sebelum `DELETE`, tolak `409` kalau jadwal masih dipakai booking aktif (semua status selain `batal` / `Dibatalkan`):
  ```python
  booking_aktif = bookings_col.count_documents({
      "package_id": package_id,
      "schedule_id": schedule_id,
      "status": {"$nin": ["batal", "Dibatalkan"]},
  })
  if booking_aktif > 0:
      return jsonify({"message": "Jadwal masih dipakai booking aktif."}), 409
  ```
- Setelah `POST`/`DELETE`, tambahkan entri audit log (lihat 10.3).

### 10.2 Direktori pelanggan

`GET /api/admin/customers` — ambil user dengan `role == "user"` (urut `nama` A–Z), lalu hitung total belanja dari `bookings` (`user_id` sama, status bukan `batal`/`Dibatalkan`) dengan aggregation `$group` + `$sum` `payment.amount_paid`.

Response:

```json
{
  "total": 2,
  "customers": [
    {
      "id": "665f...",
      "nama": "Rizky Pratama",
      "email": "rizky@email.com",
      "whatsapp": "08123456789",
      "total_spend": 4900000
    }
  ]
}
```

Aturan:
- Field `whatsapp` pakai `user.get("whatsapp") or "-"` karena user lama bisa belum punya field itu.
- `total_spend` = `int(...)`, default `0` kalau user belum punya booking non-batal.
- Urutkan nama A–Z.

`DELETE /api/admin/customers/<id>`:
- Hanya untuk user `role == "user"` (jangan hapus admin → `403`).
- Tolak `409 {"message": "Pelanggan masih punya booking aktif."}` kalau masih ada booking dengan `user_id == id` dan status bukan `batal`/`Dibatalkan`.
- Kalau boleh: `users_col.delete_one({"_id": oid})` → `200 {"message": "Pelanggan dihapus."}`. Dokumen `bookings` historis tidak ikut dihapus.
- ID bukan ObjectId → `400`; user tidak ada → `404`.
- Setelah `delete_one` sukses, catat log `hapus_pelanggan`.

### 10.3 Log audit

Simpan di collection baru `audit_logs`, contoh dokumen:

```json
{
  "admin_id": "<session user_id>",
  "admin_nama": "<session nama>",
  "aksi": "status_booking",
  "target": "TRV-2026-8841",
  "alasan": "Verifikasi transfer bank",
  "created_at": "ISODate"
}
```

Nilai `aksi` yang disarankan: `tambah_paket`, `edit_paket`, `hapus_paket`, `status_booking`, `batal_booking`, `tambah_jadwal`, `tutup_jadwal`, `hapus_pelanggan`.

Helper sederhana untuk dipanggil di setiap mutasi admin:

```python
audit_col = db["audit_logs"]

def catat_log(aksi, target, alasan=""):
    audit_col.insert_one({
        "admin_id": str(session.get("user_id", "")),
        "admin_nama": session.get("nama", "Admin"),
        "aksi": aksi,
        "target": str(target),
        "alasan": (alasan or "").strip(),
        "created_at": datetime.now(timezone.utc),
    })
```

`GET /api/admin/logs` → 50 log terbaru (urut `created_at` menurun); field `total` adalah jumlah seluruh dokumen `audit_logs`:

```json
{
  "total": 2,
  "logs": [
    {
      "admin_nama": "Admin",
      "aksi": "status_booking",
      "target": "TRV-2026-8841",
      "alasan": "Verifikasi transfer",
      "created_at": "2026-12-29T10:15:00+00:00"
    }
  ]
}
```

- `created_at` harus bisa di-parse JavaScript (`isoformat()` aman).
- Kalau `audit_logs` belum berisi apa pun, kembalikan `{"total": 0, "logs": []}` dengan status `200`, bukan `404`.
- `total` dihitung dengan `audit_col.count_documents({})`, bukan `len(logs)` yang dibatasi 50.
- Panggil `catat_log(...)` di route mutasi: POST/PUT/DELETE paket, PATCH status booking, POST/DELETE jadwal, DELETE pelanggan.

## 11. Cara Menguji Endpoint (curl / browser)

1. Pastikan akun admin ada di MongoDB (misal dari `seed_users.py`): `admin@gastravelin.com` / `admin123`.
2. Jalankan `python app.py`, lalu login admin di `http://127.0.0.1:5000/login` (session tersimpan di cookie browser).
3. Untuk tes cepat via terminal, pakai cookie jar:

```bash
# login admin
curl -c cookies.txt -X POST http://127.0.0.1:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@gastravelin.com","password":"admin123"}'

# statistik
curl -b cookies.txt http://127.0.0.1:5000/api/admin/stats

# daftar paket & booking
curl -b cookies.txt http://127.0.0.1:5000/api/packages
curl -b cookies.txt http://127.0.0.1:5000/api/admin/bookings

# tambah paket
curl -b cookies.txt -X POST http://127.0.0.1:5000/api/admin/packages \
  -H "Content-Type: application/json" \
  -d '{"title":"Tes Paket","location":"Labuan Bajo, NTT","duration":"3H2M","month":"Desember","price":2500000,"seats":10}'

# soft delete paket (ganti PACKAGE_ID dari response tambah paket)
curl -b cookies.txt -X DELETE http://127.0.0.1:5000/api/admin/packages/<PACKAGE_ID>

# ubah status booking
curl -b cookies.txt -X PATCH http://127.0.0.1:5000/api/admin/bookings/TRV-2026-8841/status \
  -H "Content-Type: application/json" \
  -d '{"status":"lunas","alasan":"Verifikasi transfer"}'

# jadwal, pelanggan, log
curl -b cookies.txt http://127.0.0.1:5000/api/admin/schedules
curl -b cookies.txt -X POST http://127.0.0.1:5000/api/admin/packages/<PACKAGE_ID>/schedules \
  -H "Content-Type: application/json" \
  -d '{"label":"17 Des – 19 Des 2026","seats_left":12}'
curl -b cookies.txt http://127.0.0.1:5000/api/admin/customers
curl -b cookies.txt http://127.0.0.1:5000/api/admin/logs
```

4. Tes ditolak sebagai user biasa: login dengan `rizky@email.com` / `user123` → `GET /api/admin/stats` harus `403` JSON, bukan redirect ke halaman login.
5. Tes ID ngawur: `PUT /api/admin/packages/123` → `400`, bukan crash `500`.
6. Cek MongoDB (`mongosh` / Compass): setelah `DELETE /api/admin/packages/<id>`, dokumen paket **masih ada** dengan `is_deleted: true` dan `deleted_at` terisi. Cek juga `seats_left` booking berkurang/bertambah dengan benar.

## 12. Checklist Pengujian

- [ ] `GET /admin/dashboard` hanya menampilkan halaman admin untuk role `admin`; user biasa diarahkan ke `/dashboard` (tidak pernah melihat halaman admin); belum login diarahkan ke `/login`.
- [ ] Tanpa login / sebagai user biasa, semua `/api/admin/*` membalas `403` JSON `{ "message": ... }`, bukan redirect HTML.
- [ ] `GET /api/admin/stats` mengembalikan 6 field (`total_packages`, `total_bookings`, `total_revenue`, `pending_bookings`, `total_customers`, `total_logs`) yang cocok dengan MongoDB; `total_revenue` tidak menghitung booking `batal`.
- [ ] `total_packages` di stats hanya menghitung paket dengan `is_deleted != true`.
- [ ] `POST /api/admin/packages` dengan data valid → `201`, muncul di MongoDB (`is_deleted: false`, `deleted_at: null`), homepage, dan tabel admin.
- [ ] Paket baru dari admin punya minimal 1 `schedules` (`seats_total` dan `seats_left`) sehingga halaman detail & booking bisa dipakai.
- [ ] `POST` dengan harga `"2.500.000"` atau field wajib kosong → angka tersimpan benar / `400` dengan pesan jelas.
- [ ] `PUT /api/admin/packages/<id>` mengubah field yang dikirim saja; `404` kalau tidak ada atau sudah di-soft-delete; `400` kalau ID bukan ObjectId.
- [ ] `DELETE /api/admin/packages/<id>` melakukan **soft delete** (`is_deleted: true`, `deleted_at` terisi), bukan menghapus dokumen; `404` kalau sudah tidak ada; `400` kalau ID ngawur.
- [ ] Paket yang sudah di-soft-delete hilang dari `GET /api/packages`, homepage, detail, booking, statistik, dan daftar jadwal admin.
- [ ] `DELETE /api/admin/packages/<id>` menolak `409` kalau masih ada booking aktif.
- [ ] Log audit mencatat `tambah_paket`, `edit_paket`, `hapus_paket` (dengan alasan `"Soft delete"`).
- [ ] `GET /api/admin/bookings` menampilkan booking hasil flow user (termasuk nama pemesan = peserta pertama) dan mendukung `?status=lunas`; booking lama berstatus `"Menunggu Pembayaran"` tetap ikut dan diserialisasi menjadi `menunggu_pembayaran`.
- [ ] `PATCH` status ke `dp` → status `dp`, `payment.amount_paid = total_price * 30 // 100`, `payment_history` bertambah `dp`, log `status_booking` tercatat.
- [ ] `PATCH` status ke `lunas` dari `dp` → `payment.amount_paid = total_price`, history bertambah `pelunasan` sebesar selisih.
- [ ] `PATCH` status ke `batal` → status `batal`, `schedules[].seats_left` bertambah sebanyak `participant_count`, booking batal tidak bisa diubah lagi, log `batal_booking` tercatat.
- [ ] Booking yang sudah `lunas` tidak bisa diturunkan ke `menunggu_pembayaran` / `dp`.
- [ ] `PATCH` dengan status ngawur → `400`; kode booking tidak ada → `404`.
- [ ] Total pendapatan di stats tidak menghitung booking `batal`.
- [ ] `GET /api/admin/stats` mengembalikan `total_customers` (jumlah user `role == "user"`) dan `total_logs` (0 kalau belum ada log).
- [ ] `GET /api/admin/schedules` mengembalikan semua jadwal dari paket aktif dengan field `package_id`, `package_title`, `schedule_id`, `label`, `seats_total`, `seats_left`, `filled`.
- [ ] `POST /api/admin/packages/<id>/schedules` menambah jadwal dengan `schedule_id` unik; label kosong / kapasitas < 1 → `400`; paket tidak ada / terhapus → `404`.
- [ ] `DELETE /api/admin/packages/<id>/schedules/<schedule_id>` menghapus jadwal kalau tidak dipakai booking aktif; kalau masih dipakai → `409` JSON; log `tutup_jadwal` tercatat.
- [ ] `GET /api/admin/customers` hanya mengembalikan user `role == "user"` beserta `total_spend` (booking `batal` tidak dihitung); user tanpa `whatsapp` tetap aman (`"-"`).
- [ ] `DELETE /api/admin/customers/<id>` menghapus pelanggan; menolak `409` kalau masih punya booking aktif; menolak `403` untuk akun admin; log `hapus_pelanggan` tercatat.
- [ ] `GET /api/admin/logs` mengembalikan daftar log terbaru (`200` + `logs: []` kalau kosong), `total` sesuai jumlah seluruh log, dan setiap mutasi admin menambah entri `audit_logs`.
- [ ] Semua endpoint baru di atas memakai `@admin_api_required` → non-admin mendapat `403` JSON.
