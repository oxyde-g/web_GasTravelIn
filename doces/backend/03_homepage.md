# Backend Homepage & CRUD Paket Wisata — Python Flask + MongoDB

> ⚠️ **Versi lama (arsip belajar).** Kontrak final & langkah belajar manual ada di [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md). Kode route di bagian 3 di bawah sudah disinkronkan dengan backend final (termasuk **soft delete** `is_deleted`); detail admin lengkap ada di [`06_admin_dashboard.md`](06_admin_dashboard.md).

**Bagian:** Backend | **Fase:** 2 (Homepage & CRUD Paket Wisata) | **Target:** 27 Desember 2026 | **Tenggat Akhir Proyek:** 31 Desember 2026  
**Pasangan Frontend:** [`../frontend/03_homepage.md`](../frontend/03_homepage.md) | **Panduan Utama:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md)

## 0. Peta Fase Backend & Sinkronisasi Skema

| Fase | Scope Backend (`app.py` & `seed_packages.py`) | Collection | Target |
| :--- | :--- | :--- | :--- |
| **Fase 1** | Auth: Login & Registrasi | `users` | Lihat `01_login.md` & `02_register.md` |
| **Fase 2** | **`/dashboard`, `/api/packages`, `POST/DELETE /api/admin/packages`** — dokumen ini | `packages` | **27 Des 2026** |
| **Fase 2** | `/paket/<id>`, `/api/packages/<id>` | `packages` | Lihat `04_detail_paket.md` |
| **Fase 3–4** | Booking API & Admin Panel lengkap | `bookings`, `packages` | 28–29 Des 2026 |
| **Final** | Uji End-to-End & Security Check | Semua | **30–31 Des 2026** |

> **Penting:** Untuk fitur Detail Paket (`04_detail_paket.md`), koleksi `packages` akan diperluas dengan field `gallery`, `highlights`, `itinerary`, dan `schedules` tanpa menghapus field lama dari Homepage. Gunakan **1 file `seed_packages.py` versi terbaru** dari `04_detail_paket.md` saat mengisi database akhir.

Panduan backend lanjutan untuk membuat halaman **Homepage NusaTrip / GasTravelIn** menampilkan paket wisata **langsung dari database MongoDB** — sekaligus memungkinkan **Admin menambah dan menghapus destinasi wisata** secara dinamis tanpa menyentuh file HTML.

> **Prasyarat:** Selesaikan terlebih dahulu **`README_Backend_Login.md`** (`app.py`, `.env`, koleksi `users`, dan sistem login *role-based*).

---

## Checklist Pekerjaan Backend Homepage & Admin CRUD

- [ ] Buat koleksi `packages` di MongoDB (`gastravelin_db`)
- [ ] Jalankan `seed_packages.py` untuk mengisi 8 paket awal
- [ ] Ubah route `/dashboard` di `app.py` agar mengambil data paket dari MongoDB (`packages_col.find()`)
- [ ] Buat API publik `GET /api/packages` (dukung filter `dest`, `month`, `duration`)
- [ ] Buat API Admin **`POST /api/admin/packages`** (tambah destinasi baru — khusus `role == "admin"`)
- [ ] Buat API Admin **`DELETE /api/admin/packages/<id>`** (hapus destinasi — khusus `role == "admin"`)
- [ ] Render kartu di `templates/homepage.html` memakai loop Jinja (`{% for p in packages %}`)

---

## 1. Skema Koleksi `packages` di MongoDB

Setiap paket wisata disimpan sebagai 1 dokumen JSON/BSON:

```json
{
  "title": "Open Trip Labuan Bajo 3H2M",
  "location": "Labuan Bajo, NTT",
  "duration": "3H2M",
  "month": "januari",
  "price": 2450000,
  "seats": 3,
  "image": "labuan-bajo.jpg",
  "dest_keywords": "labuan bajo ntt",
  "description": "Sailing kapal phinisi mengunjungi Pulau Padar, Pulau Komodo, Pink Beach, dan Taka Makassar.",
  "is_popular": true,
  "created_at": "2026-12-26T10:40:00Z"
}
```

---

## 2. Mengisi Data Awal 8 Paket (`seed_packages.py`)

```python
import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017/"))
db = client[os.getenv("DB_NAME", "gastravelin_db")]
packages_col = db["packages"]

paket_awal = [
    {
        "title": "Open Trip Labuan Bajo 3H2M",
        "location": "Labuan Bajo, NTT",
        "duration": "3H2M",
        "month": "januari",
        "price": 2450000,
        "seats": 3,
        "image": "labuan-bajo.jpg",
        "dest_keywords": "labuan bajo ntt",
        "description": "Sailing kapal phinisi mengunjungi Pulau Padar, Pulau Komodo, Pink Beach, dan Taka Makassar.",
        "is_popular": True,
    },
    {
        "title": "Ekspedisi Raja Ampat 4H3M",
        "location": "Waisai, Papua Barat",
        "duration": "4H3M",
        "month": "februari",
        "price": 5890000,
        "seats": 5,
        "image": "raja-ampat.jpg",
        "dest_keywords": "raja ampat waisai papua barat",
        "description": "Menjelajahi Piaynemo, Telaga Bintang, Wayag, dan snorkeling di spot terumbu karang terbaik dunia.",
        "is_popular": True,
    },
    {
        "title": "Eksplorasi Nusa Penida 2H1M",
        "location": "Klungkung, Bali",
        "duration": "2H1M",
        "month": "maret",
        "price": 1350000,
        "seats": 2,
        "image": "nusa-penida.jpg",
        "dest_keywords": "nusa penida klungkung bali",
        "description": "Kelingking Beach, Angel's Billabong, Broken Beach, dan Crystal Bay termasuk fast boat PP.",
        "is_popular": True,
    },
    {
        "title": "Bromo Sunrise Tour 2H1M",
        "location": "Malang, Jawa Timur",
        "duration": "2H1M",
        "month": "januari",
        "price": 950000,
        "seats": 6,
        "image": "bromo.jpg",
        "dest_keywords": "bromo malang jawa timur",
        "description": "Trip jeep 4x4 melihat sunrise di Penanjakan, Kawah Bromo, dan Pasir Berbisik.",
        "is_popular": False,
    },
    {
        "title": "Jelajah Budaya Yogyakarta 3H2M",
        "location": "DI Yogyakarta",
        "duration": "3H2M",
        "month": "februari",
        "price": 1250000,
        "seats": 4,
        "image": "bromo.jpg",
        "dest_keywords": "yogyakarta jogja borobudur",
        "description": "Kunjungan Candi Borobudur, Prambanan, Malioboro, dan wisata kuliner khas Jogja.",
        "is_popular": False,
    },
    {
        "title": "Pulau Derawan & Kakaban 4H3M",
        "location": "Berau, Kaltim",
        "duration": "4H3M",
        "month": "maret",
        "price": 3450000,
        "seats": 3,
        "image": "raja-ampat.jpg",
        "dest_keywords": "derawan kalimantan timur",
        "description": "Berenang bersama ubur-ubur tidak menyengat di Danau Kakaban dan snorkeling di Maratua.",
        "is_popular": False,
    },
    {
        "title": "Negeri Atas Awan Dieng 2H1M",
        "location": "Wonosobo, Jateng",
        "duration": "2H1M",
        "month": "januari",
        "price": 790000,
        "seats": 7,
        "image": "bromo.jpg",
        "dest_keywords": "dieng wonosobo jawa tengah",
        "description": "Menikmati Bukit Sikunir, Telaga Warna, dan Kompleks Candi Arjuna.",
        "is_popular": False,
    },
    {
        "title": "Eksotisme Pulau Belitung 3H2M",
        "location": "Tanjung Pandan, Babel",
        "duration": "3H2M",
        "month": "februari",
        "price": 1890000,
        "seats": 2,
        "image": "nusa-penida.jpg",
        "dest_keywords": "belitung bangka",
        "description": "Island hopping Pulau Lengkuas, Pantai Tanjung Tinggi, dan wisata Danau Kaolin.",
        "is_popular": False,
    },
]

for p in paket_awal:
    if not packages_col.find_one({"title": p["title"]}):
        p["created_at"] = datetime.now(timezone.utc)
        packages_col.insert_one(p)
        print(f"Berhasil menambahkan paket: {p['title']}")
    else:
        print(f"Paket sudah ada, dilewati: {p['title']}")
```

Jalankan sekali di terminal:

```bash
python3 seed_packages.py
```

---

## 3. Penambahan Route di `app.py`

Pastikan import dan collection berikut sudah ada di `app.py`:

```python
from datetime import datetime, timezone
from functools import wraps
from bson.objectid import ObjectId
from bson.errors import InvalidId
from pymongo import ReturnDocument

packages_col = db["packages"]
bookings_col = db["bookings"]
audit_col = db["audit_logs"]
```

Helper `admin_api_required`, `to_int`, `catat_log`, dan konstanta status booking ada di [`06_admin_dashboard.md`](06_admin_dashboard.md) bagian 0. Kode route di bawah ini sudah versi final: semua query paket memfilter `is_deleted != true`, `POST` membuat paket dengan `is_deleted: false` + jadwal default, `DELETE` melakukan **soft delete** (bukan `delete_one`), dan setiap mutasi admin dicatat ke audit log.

```python
# helper
def serialize_package(doc):
    return {
        "id": str(doc["_id"]),
        "title": doc["title"],
        "location": doc["location"],
        "duration": doc["duration"],
        "month": doc["month"],
        "price": doc["price"],
        "seats": doc["seats"],
        "image": doc.get("image", "bromo.jpg"),
        "dest_keywords": doc.get("dest_keywords", doc["location"].lower()),
        "description": doc.get("description", ""),
        "is_popular": doc.get("is_popular", False),
    }

def serialize_package_detail(doc):
    """Ubah dokumen MongoDB menjadi dictionary yang aman untuk template & JSON."""
    if not doc:
        return None

    image_default = doc.get("image", "labuan_bajo.jpg")
    gallery = doc.get("gallery") or [image_default, image_default, image_default]
    while len(gallery) < 3:
        gallery.append(image_default)

    return {
        "id": str(doc["_id"]),
        "title": doc.get("title", ""),
        "location": doc.get("location", ""),
        "duration": doc.get("duration", ""),
        "duration_label": doc.get("duration_label") or doc.get("duration", ""),
        "price": int(doc.get("price", 0)),
        "seats": int(doc.get("seats", 0)),
        "image": image_default,
        "gallery": gallery[:3],
        "description": doc.get("description", ""),
        "highlights": doc.get("highlights", []),
        "itinerary": doc.get("itinerary", []),
        "schedules": doc.get("schedules", [
            {
                "id": "default",
                "label": "Jadwal Menyesuaikan",
                "seats_left": int(doc.get("seats", 0)),
            }
        ]),
    }


def find_package_by_id(package_id):
    """Cari paket berdasarkan ObjectId MongoDB, cegah crash jika ID tidak valid."""
    try:
        oid = ObjectId(package_id)
    except (InvalidId, TypeError):
        return None
    return packages_col.find_one({"_id": oid, "is_deleted": {"$ne": True}})


@app.route("/dashboard")
def user_dashboard():
    if "user_id" not in session:
        return redirect(url_for("login_page"))
    semua_paket = [
        serialize_package(p)
        for p in packages_col.find({"is_deleted": {"$ne": True}})
    ]
    return render_template(
        "homepage.html",
        nama=session.get("nama"),
        packages=semua_paket,
        total_packages=len(semua_paket)
    )


@app.route("/api/packages", methods=["GET"])
def get_packages():
    keyword = request.args.get("dest", "").strip().lower()
    month = request.args.get("month") or "semua"
    duration = request.args.get("duration") or "semua"

    query = {"is_deleted": {"$ne": True}}
    if keyword:
        query["dest_keywords"] = {"$regex": keyword, "$options": "i"}
    if month != "semua":
        query["month"] = {"$regex": f"^{month}$", "$options": "i"}
    if duration != "semua":
        query["duration"] = duration

    hasil = [serialize_package(p) for p in packages_col.find(query)]

    return jsonify({"total": len(hasil), "packages": hasil}), 200

# ============================================================
# API ADMIN — PAKET (CRUD + SOFT DELETE)
# ============================================================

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

---

## 4. Template Dinamis Jinja di `templates/homepage.html`

Ganti angka statis **`(8)`** di tombol *Lihat Semua Paket* dengan jumlah asli dari MongoDB:

```html
<button type="button" class="link-all" id="seeAllBtn">
  Lihat Semua Paket ({{ total_packages }}) →
</button>
```

Ganti 8 blok `<article>` manual menjadi **1 loop Jinja** ini:

```html
<div class="cards-grid" id="packageGrid">
  {% for p in packages %}
  <article
    class="tour-card {% if loop.index > 3 %}extra-card{% endif %}"
    data-dest="{{ p.dest_keywords }}"
    data-duration="{{ p.duration }}"
    data-month="{{ p.month }}"
    data-title="{{ p.title }}"
    data-location="{{ p.location }} • {{ p.duration }}"
    data-price="Rp {{ '{:,.0f}'.format(p.price).replace(',', '.') }}"
    data-seats="Sisa {{ p.seats }} kursi"
    data-desc="{{ p.description }}"
  >
    <div class="card-image">
      <img src="{{ url_for('static', filename='img/' ~ p.image) }}" alt="{{ p.title }}" />
      <span class="seat-badge {% if p.seats <= 3 %}seat-warn{% else %}seat-ok{% endif %}">
        Sisa {{ p.seats }} kursi
      </span>
    </div>
    <div class="card-body">
      <p class="card-meta">{{ p.location }} • {{ p.duration }}</p>
      <h3 class="card-title">{{ p.title }}</h3>
      <div class="card-footer">
        <div>
          <span class="price-label">Mulai dari</span>
          <p class="price-value">Rp {{ '{:,.0f}'.format(p.price).replace(',', '.') }}</p>
        </div>
        <button type="button" class="btn-detail">Detail paket →</button>
      </div>
    </div>
  </article>
  {% endfor %}
</div>
```

---

## 5. Checklist Pengujian CRUD Admin → User

| Skenario Uji | Endpoint / Aksi | Hasil yang Diharapkan |
| :--- | :--- | :--- |
| Tampil awal Homepage | `GET /dashboard` | Menampilkan 3 kartu awal + tombol **`Lihat Semua Paket (8) →`** |
| Tambah paket dari Admin | `POST /api/admin/packages` | Data tersimpan di MongoDB; jumlah di Homepage otomatis jadi `(9)` |
| Hapus paket dari Admin | `DELETE /api/admin/packages/<id>` | Soft delete (`is_deleted: true`, `deleted_at` terisi); dokumen tetap di MongoDB; kartu hilang dari Homepage |
| User biasa coba hapus paket | `DELETE /api/admin/packages/<id>` (role `user`) | Ditolak server dengan **`403 Forbidden`** |
| Cari via API | `GET /api/packages?dest=raja` | Mengembalikan JSON paket Raja Ampat |
