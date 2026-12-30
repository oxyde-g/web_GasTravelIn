# Backend — Halaman Detail Paket Wisata & Roadmap Proyek (Python Flask + MongoDB)

> ⚠️ **Versi lama (arsip belajar).** Kontrak final & langkah belajar manual ada di [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md). Kode helper & route di bagian 3 sudah disinkronkan dengan backend final: `find_package_by_id()` memfilter paket soft-delete, dan `/booking/<id>` merender `data_peserta.html`.

**Bagian:** Backend | **Fase:** 2 (Detail Paket Wisata) | **Target:** 27 Desember 2026 | **Tenggat Akhir Proyek:** 31 Desember 2026  
**Pasangan Frontend:** [`../frontend/04_detail_paket.md`](../frontend/04_detail_paket.md) | **Panduan Utama:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md)

Panduan backend untuk menghubungkan halaman **Detail Paket Wisata** (`detail_paket.html`) ke MongoDB **`gastravelin_db`** sekaligus **peta fase dan tenggat akhir 31 Desember 2026** supaya tim frontend & backend berjalan seirama.

## 0. Peta Fase Proyek & Tenggat (Wajib Dibaca Tim)

Semua fase berada di **1 proyek yang sama** (`gastravelin-app/`), **1 server Flask (`app.py`)**, dan **1 database MongoDB (`gastravelin_db`)**. Pembagian fase dibuat agar pengerjaan bertahap sampai hasil akhir, bukan proyek terpisah:

| Fase | Scope Backend | Collection MongoDB | Target Selesai |
| :--- | :--- | :--- | :--- |
| **Fase 1** | `/login`, `/api/login`, `/register`, `/api/register`, `/logout` | `users` | **27 Des 2026** |
| **Fase 2** | `/dashboard`, `/api/packages`, **`/paket/<id>`, `/api/packages/<id>`** (dokumen ini) | `packages` | **27 Des 2026** |
| **Fase 3** | Form pemesanan `/booking/<id>`, `POST /api/bookings` (kurangi `seats_left`), `/lacak` | `bookings` | **28 Des 2026** |
| **Fase 4** | `/admin/dashboard`, `POST/DELETE /api/admin/packages`, update status booking | `packages`, `bookings` | **29 Des 2026** |
| **Final** | Uji integrasi end-to-end semua role, rapihin data seed & gambar | Semua collection | **30–31 Des 2026 (Tenggat)** |

> **Catatan Nama File Login dari Frontend:** File login asli di tim frontend bernama **`index.html`** (bukan `login.html`). Di `app.py`, gunakan `render_template("index.html")` — atau sepakati bersama untuk me-rename file tersebut menjadi `login.html`.

> **Catatan Pengujian:** Pengujian integrasi `fetch('/api/*')` wajib dibuka dari server Flask **`http://127.0.0.1:5000`**, bukan Live Server (`127.0.0.1:5500`).

---

## 1. Kontrak API & Route (Fase 2 — Detail Paket)

| Method | Endpoint | Auth | Fungsi |
| :--- | :--- | :--- | :--- |
| `GET` | `/paket/<package_id>` | User login | Render halaman `templates/detail_paket.html` dengan data lengkap paket dari MongoDB |
| `GET` | `/api/packages/<package_id>` | Publik / Login | Mengembalikan data JSON detail paket (untuk testing Postman atau fetch JS) |
| `GET` | `/booking/<package_id>?schedule_id=...` | User login | Placeholder route untuk **Fase 3 (Form Pemesanan)** |

## 2. Skema Collection `packages` (Diperluas Tanpa Merusak Data Lama)

Field lama tetap dipakai agar halaman Homepage tidak error. Tambahkan 4 field opsional berikut untuk halaman Detail Paket:

```json
{
  "_id": "ObjectId(...)",
  "title": "Open Trip Labuan Bajo 3H2M",
  "location": "Labuan Bajo, NTT",
  "duration": "3H2M",
  "duration_label": "3 Hari 2 Malam",
  "month": "desember",
  "price": 2450000,
  "seats": 9,
  "image": "labuan_bajo.jpg",
  "gallery": [
    "labuan_bajo.jpg",
    "pink_beach.jpg",
    "phinisi_deck.jpg"
  ],
  "dest_keywords": "labuan bajo ntt komodo padar",
  "description": "Berlayar tiga hari dua malam menyusuri pulau-pulau terbaik Taman Nasional Komodo di atas kapal phinisi nyaman dengan rute terkurasi.",
  "highlights": [
    "Trekking matahari terbit di puncak Pulau Padar",
    "Snorkeling di Pink Beach & Manta Point",
    "Melihat komodo bersama ranger resmi",
    "Kabin kapal phinisi ber-AC & makan 6x"
  ],
  "itinerary": [
    {
      "day": 1,
      "title": "Penjemputan & Pulau Padar",
      "desc": "09.30 WITA penjemputan di Bandara Komodo, berlayar ke Pulau Kelor, dan trekking sore di Pulau Padar."
    },
    {
      "day": 2,
      "title": "Pink Beach & Pulau Komodo",
      "desc": "07.30 WITA berenang di Pink Beach, trekking di Pulau Komodo, dan snorkeling di Manta Point."
    },
    {
      "day": 3,
      "title": "Pulau Kanawa & Kepulangan",
      "desc": "08.00 WITA snorkeling santai di Pulau Kanawa, lalu kembali ke Pelabuhan Labuan Bajo."
    }
  ],
  "schedules": [
    {
      "id": "sch-lbj-2026-1210",
      "label": "10 Des – 12 Des 2026",
      "seats_left": 3
    },
    {
      "id": "sch-lbj-2026-1224",
      "label": "24 Des – 26 Des 2026",
      "seats_left": 6
    }
  ],
  "is_popular": true
}
```

## 3. Helper & Route di `app.py`

Tambahkan import `ObjectId` dan `InvalidId` di bagian atas `app.py`:

```python
from bson.objectid import ObjectId
from bson.errors import InvalidId
```

Lalu tambahkan fungsi helper dan 3 route berikut di `app.py`:

```python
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


# Route halaman Detail Paket (HTML)
@app.route("/paket/<package_id>")
def detail_paket(package_id):
    if "user_id" not in session:
        return redirect(url_for("login_page"))

    doc = find_package_by_id(package_id)
    if not doc:
        return "Paket wisata tidak ditemukan.", 404

    pkg = serialize_package_detail(doc)
    return render_template(
        "detail_paket.html",
        pkg=pkg,
        nama_user=session.get("nama", "Traveler"),
    )


# Route JSON Detail Paket (API)
@app.route("/api/packages/<package_id>", methods=["GET"])
def api_package_detail(package_id):
    doc = find_package_by_id(package_id)
    if not doc:
        return jsonify({"error": "Paket wisata tidak ditemukan."}), 404

    return jsonify(serialize_package_detail(doc)), 200


# Placeholder untuk Fase 3 — Form Pemesanan (Booking)
@app.route("/booking/<package_id>")
def booking_page(package_id):
    if "user_id" not in session:
        return redirect(url_for("login_page"))

    schedule_id = request.args.get("schedule_id", "")
    doc = find_package_by_id(package_id)
    if not doc:
        return "Paket wisata tidak ditemukan.", 404

    pkg = serialize_package_detail(doc)
    selected_schedule = next(
        (s for s in pkg["schedules"] if s["id"] == schedule_id), None
    )
    if not selected_schedule:
        return "Jadwal keberangkatan tidak ditemukan.", 400

    return render_template(
        "data_peserta.html",
        pkg=pkg,
        schedule=selected_schedule,
        nama_user=session.get("nama", "Traveler"),
    )
```

## 4. Update Data Seed (`seed_packages.py`)

```python
import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017/"))
db = client[os.getenv("DB_NAME", "gastravelin_db")]
packages_col = db["packages"]

packages_col.update_one(
    {"title": "Open Trip Labuan Bajo 3H2M"},
    {
        "$set": {
            "duration_label": "3 Hari 2 Malam",
            "gallery": ["labuan_bajo.jpg", "pink_beach.jpg", "phinisi_deck.jpg"],
            "description": (
                "Berlayar tiga hari dua malam menyusuri pulau-pulau terbaik "
                "Taman Nasional Komodo di atas kapal phinisi nyaman dengan rute terkurasi."
            ),
            "highlights": [
                "Trekking matahari terbit di puncak Pulau Padar",
                "Snorkeling di Pink Beach & Manta Point",
                "Melihat komodo bersama ranger resmi",
                "Kabin kapal phinisi ber-AC & makan 6x",
            ],
            "itinerary": [
                {
                    "day": 1,
                    "title": "Penjemputan & Pulau Padar",
                    "desc": "09.30 WITA penjemputan di Bandara Komodo, berlayar ke Pulau Kelor, dan trekking sore di Pulau Padar.",
                },
                {
                    "day": 2,
                    "title": "Pink Beach & Pulau Komodo",
                    "desc": "07.30 WITA berenang di Pink Beach, trekking di Pulau Komodo, dan snorkeling di Manta Point.",
                },
                {
                    "day": 3,
                    "title": "Pulau Kanawa & Kepulangan",
                    "desc": "08.00 WITA snorkeling santai di Pulau Kanawa, lalu kembali ke Pelabuhan Labuan Bajo.",
                },
            ],
            "schedules": [
                {"id": "sch-lbj-2026-1210", "label": "10 Des – 12 Des 2026", "seats_left": 3},
                {"id": "sch-lbj-2026-1224", "label": "24 Des – 26 Des 2026", "seats_left": 6},
            ],
        }
    },
)
print("Berhasil memperbarui detail Open Trip Labuan Bajo 3H2M.")
```

## 5. Cara Menguji Endpoint

1. Jalankan `python seed_packages.py` untuk melengkapi data detail di MongoDB.
2. Jalankan server `python app.py` dan login dulu di `http://127.0.0.1:5000/login`.
3. Buka `/api/packages` untuk menyalin salah satu nilai `id` (ObjectId string).
4. Tes API JSON: `GET http://127.0.0.1:5000/api/packages/<id>` → status `200 OK` berisi `gallery`, `highlights`, `itinerary`, dan `schedules`.
5. Tes halaman HTML: `http://127.0.0.1:5000/paket/<id>`.
6. Pilih jadwal lalu klik **Pesan Sekarang** → diarahkan ke `/booking/<id>?schedule_id=sch-lbj-2026-1210`.
7. Tes ID ngawur `/api/packages/123` → mengembalikan `404` JSON, bukan crash `500`.
