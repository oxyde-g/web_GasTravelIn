# Backend Homepage & CRUD Paket Wisata — Python Flask + MongoDB

> ⚠️ **Versi lama.** Kontrak final & langkah belajar manual ada di [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md).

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

Tambahkan import `ObjectId` dan koleksi `packages_col`, lalu tambahkan route berikut ke `app.py`:

```python
from datetime import datetime, timezone
from bson import ObjectId

packages_col = db["packages"]


# Helper: ubah dokumen MongoDB menjadi dict JSON-friendly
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


# 1. Render Homepage Dinamis dari MongoDB (menggantikan /dashboard sebelumnya)
@app.route("/dashboard")
def user_dashboard():
    if "user_id" not in session:
        return redirect(url_for("login_page"))

    semua_paket = [serialize_package(p) for p in packages_col.find()]
    return render_template(
        "homepage.html",
        nama_user=session.get("nama"),
        packages=semua_paket,
        total_packages=len(semua_paket),
    )


# 2. API Publik: Ambil & filter paket wisata
@app.route("/api/packages", methods=["GET"])
def api_get_packages():
    keyword = (request.args.get("dest") or "").strip().lower()
    month = request.args.get("month") or "semua"
    duration = request.args.get("duration") or "semua"

    query = {}
    if keyword:
        query["dest_keywords"] = {"$regex": keyword, "$options": "i"}
    if month != "semua":
        query["month"] = month
    if duration != "semua":
        query["duration"] = duration

    hasil = [serialize_package(p) for p in packages_col.find(query)]
    return jsonify({"total": len(hasil), "packages": hasil}), 200


# 3. API Admin: Tambah Paket Baru (WAJIB role == "admin")
@app.route("/api/admin/packages", methods=["POST"])
def api_create_package():
    if session.get("role") != "admin":
        return jsonify({"message": "Akses ditolak: khusus Admin."}), 403

    data = request.get_json() or {}
    wajib = ("title", "location", "duration", "month", "price", "seats")
    if any(not data.get(k) for k in wajib):
        return jsonify({"message": "Semua kolom wajib diisi."}), 400

    dokumen_baru = {
        "title": data["title"].strip(),
        "location": data["location"].strip(),
        "duration": data["duration"].strip(),
        "month": data["month"].strip().lower(),
        "price": int(data["price"]),
        "seats": int(data["seats"]),
        "image": data.get("image", "bromo.jpg"),
        "dest_keywords": f"{data['title']} {data['location']}".lower(),
        "description": data.get("description", "").strip(),
        "is_popular": bool(data.get("is_popular", False)),
        "created_at": datetime.now(timezone.utc),
    }

    inserted = packages_col.insert_one(dokumen_baru)
    return jsonify({
        "message": "Paket berhasil ditambahkan.",
        "id": str(inserted.inserted_id),
    }), 201


# 4. API Admin: Hapus Paket (WAJIB role == "admin")
@app.route("/api/admin/packages/<package_id>", methods=["DELETE"])
def api_delete_package(package_id):
    if session.get("role") != "admin":
        return jsonify({"message": "Akses ditolak: khusus Admin."}), 403

    try:
        oid = ObjectId(package_id)
    except Exception:
        return jsonify({"message": "ID paket tidak valid."}), 400

    hasil = packages_col.delete_one({"_id": oid})
    if hasil.deleted_count == 0:
        return jsonify({"message": "Paket tidak ditemukan."}), 404

    return jsonify({"message": "Paket berhasil dihapus."}), 200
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
| Hapus paket dari Admin | `DELETE /api/admin/packages/<id>` | Data terhapus dari MongoDB; kartu langsung hilang dari Homepage |
| User biasa coba hapus paket | `DELETE /api/admin/packages/<id>` (role `user`) | Ditolak server dengan **`403 Forbidden`** |
| Cari via API | `GET /api/packages?dest=raja` | Mengembalikan JSON paket Raja Ampat |
