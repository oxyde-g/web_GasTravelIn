# Backend 05 — Booking (Data Peserta) & Simulasi Pembayaran

**Collection:** `bookings` (pembayaran disimpan di dalam dokumen booking)  
**Template terkait:** `templates/data_peserta.html` (form peserta), `templates/pembayaran.html` (halaman pembayaran)  
**Pasangan Frontend:** [`../frontend/05_data_peserta.md`](../frontend/05_data_peserta.md), [`../frontend/06_pembayaran.md`](../frontend/06_pembayaran.md)  
**Panduan utama:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md) bagian 6  
**Prasyarat:** `app.py` dengan login/session, MongoDB, koleksi `packages` sudah berisi `schedules`, dan helper `serialize_package_detail()` / `find_package_by_id()` sudah ada (lihat [`04_detail_paket.md`](04_detail_paket.md) dan [`06_admin_dashboard.md`](06_admin_dashboard.md)).

> **Catatan nama template:** dokumen lama kadang menyebut `booking.html` / `payment.html`. Nama file yang dipakai di repo ini adalah **`data_peserta.html`** dan **`pembayaran.html`**. Kalau di repo kamu nama filenya berbeda, samakan `render_template(...)` di route di bawah.

## Yang dipelajari
- Validasi input server-side (jangan percaya data browser).
- Mengurangi stok kursi dengan update atomik `find_one_and_update`.
- Membuat kode unik (`TRV-2026-XXXX`).
- Otorisasi kepemilikan data (hanya pemilik booking/admin yang boleh lihat; hanya pemilik/admin yang boleh bayar/batal).
- Menyimpan riwayat pembayaran di dalam dokumen booking.
- Menyambungkan booking ke halaman pembayaran tanpa redirect yang salah.

## Route & API

| Method | Endpoint | Auth | Fungsi |
| :--- | :--- | :--- | :--- |
| `GET` | `/booking/<package_id>?schedule_id=<id>` | login | Render `templates/data_peserta.html` dengan `pkg` dan `schedule` |
| `POST` | `/api/bookings` | login | Buat booking + kurangi kursi + arahkan ke `/pembayaran/<booking_code>` |
| `GET` | `/pembayaran/<booking_code>` | login (pemilik/admin) | Render `templates/pembayaran.html` dengan data booking |
| `POST` | `/api/bookings/<booking_code>/pay` | login (pemilik/admin) | Simulasi bayar `dp` / `lunas` |
| `POST` | `/api/bookings/<booking_code>/cancel` | login (pemilik/admin) | Batalkan reservasi + kembalikan kursi |

> Endpoint `GET /api/bookings/<booking_code>` tidak dipakai oleh halaman pembayaran saat ini karena data booking sudah dirender langsung oleh Flask ke `pembayaran.html`. Kalau nanti frontend butuh JSON detail booking, buat route terpisah dengan pengecekan pemilik/admin yang sama.

## Helper yang Dibutuhkan

Pastikan import berikut sudah ada di `app.py`:

```python
from datetime import datetime, timedelta, timezone
import random
from bson.objectid import ObjectId
from bson.errors import InvalidId
```

Helper di bawah ini sudah termasuk status booking huruf kecil (`menunggu_pembayaran`, `dp`, `lunas`, `sudah_berangkat`, `batal`), serializer booking untuk template/JSON, dan deadline pembayaran.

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
}def iso_or_none(value):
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
```

## Langkah Implementasi

### 1. Route `GET /booking/<package_id>` — Form Data Peserta

- Cek `"user_id" in session`; kalau tidak → redirect `/login`.
- Cari paket aktif lewat `find_package_by_id(package_id)` (sudah memfilter `is_deleted`).
- Ambil `schedule_id = request.args.get("schedule_id", "")`; cari di `pkg["schedules"]`; kalau tidak ada → `400`.
- Render `data_peserta.html` dengan `pkg`, `schedule`, dan `nama_user`.

```python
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

### 2. `POST /api/bookings` — Buat Booking

Request JSON:

```json
{
  "package_id": "665f...",
  "schedule_id": "sch-lbj-2026-1210",
  "participants": [
    {"nama": "Rizky Pratama", "email": "rizky@gmail.com", "telepon": "08123456789"}
  ]
}
```

Validasi server-side:
- Wajib login; kalau tidak → `401` JSON.
- `participants` harus list, `1 <= len <= 10`; tiap peserta wajib `nama`, `email`, `telepon` (string tidak kosong setelah trim; email minimal mengandung `@`).
- Paket harus ditemukan dan belum di-soft-delete (`find_package_by_id`).
- `schedule_id` harus ada di `doc["schedules"]`.
- Kursi dikurangi **atomik** dengan `find_one_and_update`; kalau stok tidak cukup → `400`.
- Harga dihitung di server (`price_per_person * jumlah`), bukan dari browser.
- Kode booking unik `TRV-<tahun>-<4 digit>`; cek bentrok di DB sebelum insert.
- `status` disimpan sebagai **`"menunggu_pembayaran"`** (huruf kecil), bukan `"Menunggu Pembayaran"`.
- `payment_history` awalnya `[]`, `deadline` = `now + timedelta(hours=24)`.
- Kalau insert gagal setelah kursi dikurangi, kursi dikembalikan (`$inc` +jumlah) lalu return `500`.
- **Response `201` mengarah ke `/pembayaran/<booking_code>`**, bukan `/booking/<booking_code>`.

```python
@app.route("/api/bookings", methods=["POST"])
def api_create_booking():
    if "user_id" not in session:
        return jsonify({"error": "Silahkan login terlebih dahulu"}), 401

    data = request.get_json() or {}
    package_id = data.get("package_id", "")
    schedule_id = data.get("schedule_id", "")
    participants = data.get("participants")

    if not isinstance(participants, list) or not (1 <= len(participants) <= 10):
        return jsonify({"error": "Jumlah peserta harus antara 1 hingga 10"}), 400

    cleaned = []
    for i, p in enumerate(participants):
        if not isinstance(p, dict):
            return jsonify({"error": f"Data peserta ke-{i+1} tidak valid"}), 400
        nama = str(p.get("nama", "")).strip()
        email = str(p.get("email", "")).strip().lower()
        telepon = str(p.get("telepon", "")).strip()
        if not nama or not email or not telepon:
            return jsonify({"error": f"Data peserta ke-{i+1} tidak lengkap"}), 400
        if "@" not in email:
            return jsonify({"error": f"Email peserta ke-{i+1} tidak valid"}), 400
        cleaned.append({"nama": nama, "email": email, "telepon": telepon})

    doc = find_package_by_id(package_id)
    if not doc:
        return jsonify({"error": "Paket wisata tidak ditemukan"}), 404

    schedule = next(
        (s for s in doc.get("schedules", []) if s.get("id") == schedule_id), None
    )
    if not schedule:
        return jsonify({"error": "Jadwal keberangkatan tidak ditemukan"}), 404

    jumlah = len(cleaned)
    result = packages_col.find_one_and_update(
        {
            "_id": doc["_id"],
            "schedules": {
                "$elemMatch": {"id": schedule_id, "seats_left": {"$gte": jumlah}}
            },
        },
        {"$inc": {"schedules.$.seats_left": -jumlah}},
        return_document=ReturnDocument.AFTER
    )
    if result is None:
        return jsonify({"error": "Kursi tidak cukup tersedia untuk jadwal ini"}), 400

    now = datetime.now(timezone.utc)
    price_per_person = int(doc.get("price", 0))
    total_price = price_per_person * jumlah

    while True:
        code = f"TRV-{now.year}-{random.randint(0, 9999):04d}"
        if not bookings_col.find_one({"booking_code": code}):
            break

    booking = {
        "booking_code": code,
        "user_id": str(session["user_id"]),
        "package_id": str(doc["_id"]),
        "package_title": doc.get("title", ""),
        "schedule_id": schedule_id,
        "schedule_label": schedule.get("label", ""),
        "participants": cleaned,
        "participant_count": jumlah,
        "price_per_person": price_per_person,
        "total_price": total_price,
        "service_fee": 0,
        "payment": {"type": None, "amount_paid": 0, "status": "unpaid", "paid_at": None},
        "payment_history": [],
        "payment_proof": [],
        "status": "menunggu_pembayaran",
        "deadline": now + timedelta(hours=24),
        "created_at": now,
        "updated_at": now,
    }
    try:
        bookings_col.insert_one(booking)
    except Exception as e:
        packages_col.find_one_and_update(
            {"_id": doc["_id"], "schedules.id": schedule_id},
            {"$inc": {"schedules.$.seats_left": jumlah}}
        )
        return jsonify({"error": "Gagal membuat booking, silahkan coba lagi"}), 500

    return jsonify({
        "message": "Booking berhasil dibuat",
        "booking_code": code,
        "redirect_url": f"/pembayaran/{code}",
    }), 201
```

Response `201`:

```json
{
  "message": "Booking berhasil dibuat",
  "booking_code": "TRV-2026-8841",
  "redirect_url": "/pembayaran/TRV-2026-8841"
}
```

### 3. `GET /pembayaran/<booking_code>` — Halaman Pembayaran

- Wajib login; kalau tidak → redirect `/login`.
- Ambil booking by `booking_code`; tidak ada → `404`.
- Cek izin: pemilik booking (`booking["user_id"] == str(session["user_id"])`) atau `session.get("role") == "admin"`; kalau tidak → `403`.
- Serialize booking dengan `serialize_booking()` (status lama seperti `"Menunggu Pembayaran"` otomatis dinormalisasi menjadi `"menunggu_pembayaran"`).
- Ambil gambar paket dari koleksi `packages` (tanpa filter soft-delete supaya riwayat booking paket terhapus tetap bisa dibuka); fallback `labuan_bajo.jpg`.
- Render `pembayaran.html` dengan `booking=...` dan `nama_user=...`.

Field yang dipakai `templates/pembayaran.html`: `booking_code`, `total_price`, `payment.amount_paid`, `service_fee`, `status`, `deadline`, `package_image`, `package_title`, `schedule_label`, `participant_count`, `participants`, `price_per_person`, `payment_history`.

### 4. `POST /api/bookings/<booking_code>/pay` — Simulasi Pembayaran

Request: `{ "type": "lunas" }` atau `{ "type": "dp" }` (tanpa pilihan bank/QRIS; simulasi saja).

Aturan:
- Wajib login (`401`), booking harus ada (`404`), hanya pemilik booking atau admin (`403`).
- `type` harus `"lunas"` atau `"dp"`; kalau tidak → `400`.
- Kalau status `batal` → `400 "Booking sudah dibatalkan."`; kalau `sudah_berangkat` → `400`.
- `type == "dp"`:
  - Hanya boleh saat status `menunggu_pembayaran`; kalau sudah `dp`/`lunas` → `400`.
  - `amount = total_price * 30 // 100`.
  - `payment.type = "dp"`, `payment.amount_paid = amount`, `payment.status = "dp"`, `payment.paid_at = now`.
  - `booking.status = "dp"`.
  - `payment_history.append({"type": "dp", "amount": amount, "paid_at": now})`.
- `type == "lunas"`:
  - Kalau status `lunas` → `400 "Booking sudah lunas."`.
  - Dari `menunggu_pembayaran`: sisa = `total_price`, history type `"lunas"`.
  - Dari `dp`: sisa = `total_price - amount_paid`, history type `"pelunasan"`.
  - `payment.type = "lunas"`, `payment.amount_paid = total_price`, `payment.status = "paid"`, `payment.paid_at = now`.
  - `booking.status = "lunas"`.
- Update memakai filter status lama (`_id` + `status` lama) supaya dua request bersamaan tidak saling timpa; kalau status sudah berubah → `409`.
- Response `200`: `{ "message": "...", "status": "...", "booking": { ...serialized... } }`.

### 5. `POST /api/bookings/<booking_code>/cancel` — Batalkan Reservasi

- Wajib login (`401`), booking harus ada (`404`), hanya pemilik booking atau admin (`403`).
- Hanya boleh kalau status `menunggu_pembayaran` atau `dp`; kalau `lunas`/`sudah_berangkat`/`batal` → `400`.
- Update status menjadi `batal` dengan guard status lama supaya kursi tidak dikembalikan dua kali; kalau sudah berubah → `409`.
- Kembalikan kursi ke jadwal: `$inc` `schedules.$.seats_left` sebanyak `participant_count` pada `{"_id": ObjectId(package_id), "schedules.id": schedule_id}`.
- Biarkan `payment`/`payment_history` tetap ada sebagai catatan (tidak ada refund nyata karena simulasi).
- Response `200`: `{ "message": "Reservasi berhasil dibatalkan dan kursi dikembalikan.", "status": "batal" }`.

## Kode Lengkap Route Pembayaran (Siap Copy-Paste)

Route `GET /booking` dan `POST /api/bookings` sudah ditulis lengkap di Langkah 1–2. Tempel blok route pembayaran berikut **sebelum** `if __name__ == "__main__":` di `app.py`. Helper `serialize_booking`, `normalize_booking_status`, `format_deadline`, dan `booking_milik_user_atau_admin` harus sudah ada (lihat bagian "Helper yang Dibutuhkan" di atas; kalau memakai full `app.py` final, semuanya sudah termasuk).

```python
def booking_milik_user_atau_admin(booking):
    """True kalau booking milik user yang sedang login atau user adalah admin."""
    if session.get("role") == "admin":
        return True
    return booking.get("user_id") == str(session.get("user_id", ""))


@app.route("/pembayaran/<booking_code>")
def payment_page(booking_code):
    if "user_id" not in session:
        return redirect(url_for("login_page"))

    booking = bookings_col.find_one({"booking_code": booking_code})
    if not booking:
        return "Booking tidak ditemukan.", 404
    if not booking_milik_user_atau_admin(booking):
        return "Akses ditolak.", 403

    booking_data = serialize_booking(booking)

    # Ambil gambar paket langsung dari dokumen paket (tanpa filter soft delete),
    # supaya riwayat booking paket yang sudah dihapus tetap bisa dibuka.
    package_image = "labuan_bajo.jpg"
    try:
        pkg = packages_col.find_one({"_id": ObjectId(booking.get("package_id", ""))})
        if pkg and pkg.get("image"):
            package_image = pkg["image"]
    except (InvalidId, TypeError):
        pass
    booking_data["package_image"] = package_image

    return render_template(
        "pembayaran.html",
        booking=booking_data,
        nama_user=session.get("nama", "Traveler"),
    )


@app.route("/api/bookings/<booking_code>/pay", methods=["POST"])
def api_pay_booking(booking_code):
    if "user_id" not in session:
        return jsonify({"message": "Silakan login terlebih dahulu."}), 401

    booking = bookings_col.find_one({"booking_code": booking_code})
    if not booking:
        return jsonify({"message": "Booking tidak ditemukan."}), 404
    if not booking_milik_user_atau_admin(booking):
        return jsonify({"message": "Akses ditolak."}), 403

    data = request.get_json(silent=True) or {}
    pay_type = str(data.get("type") or "").strip().lower()
    if pay_type not in ("dp", "lunas"):
        return jsonify({"message": "Tipe pembayaran tidak valid."}), 400

    status = normalize_booking_status(booking.get("status"))
    if status == "batal":
        return jsonify({"message": "Booking sudah dibatalkan."}), 400
    if status == "sudah_berangkat":
        return jsonify({"message": "Booking sudah berangkat."}), 400

    total_price = int(booking.get("total_price", 0))
    payment = dict(booking.get("payment") or {
        "type": None, "amount_paid": 0, "status": "unpaid", "paid_at": None,
    })
    history = list(booking.get("payment_history") or [])
    sudah_bayar = int(payment.get("amount_paid") or 0)
    now = datetime.now(timezone.utc)

    if pay_type == "dp":
        if status != "menunggu_pembayaran":
            return jsonify({
                "message": "DP hanya bisa dibayar saat status Menunggu Pembayaran."
            }), 400
        amount = total_price * 30 // 100
        new_status = "dp"
        history.append({"type": "dp", "amount": amount, "paid_at": now})
        payment.update({
            "type": "dp",
            "amount_paid": amount,
            "status": "dp",
            "paid_at": now,
        })
        message = "DP 30% berhasil dibayar."
    else:
        if status == "lunas":
            return jsonify({"message": "Booking sudah lunas."}), 400
        sisa = max(0, total_price - sudah_bayar)
        new_status = "lunas"
        if sisa > 0:
            history.append({
                "type": "pelunasan" if sudah_bayar > 0 else "lunas",
                "amount": sisa,
                "paid_at": now,
            })
        payment.update({
            "type": "lunas",
            "amount_paid": total_price,
            "status": "paid",
            "paid_at": now,
        })
        message = "Pembayaran lunas berhasil."

    result = bookings_col.update_one(
        {"_id": booking["_id"], "status": booking.get("status")},
        {"$set": {
            "status": new_status,
            "payment": payment,
            "payment_history": history,
            "updated_at": now,
        }},
    )
    if result.modified_count == 0:
        return jsonify({
            "message": "Status booking sudah berubah, silakan muat ulang halaman."
        }), 409

    updated = bookings_col.find_one({"_id": booking["_id"]})
    return jsonify({
        "message": message,
        "status": new_status,
        "booking": serialize_booking(updated),
    }), 200


@app.route("/api/bookings/<booking_code>/cancel", methods=["POST"])
def api_cancel_booking(booking_code):
    if "user_id" not in session:
        return jsonify({"message": "Silakan login terlebih dahulu."}), 401

    booking = bookings_col.find_one({"booking_code": booking_code})
    if not booking:
        return jsonify({"message": "Booking tidak ditemukan."}), 404
    if not booking_milik_user_atau_admin(booking):
        return jsonify({"message": "Akses ditolak."}), 403

    status = normalize_booking_status(booking.get("status"))
    if status not in ("menunggu_pembayaran", "dp"):
        return jsonify({
            "message": "Booking dengan status ini tidak dapat dibatalkan."
        }), 400

    now = datetime.now(timezone.utc)
    result = bookings_col.update_one(
        {"_id": booking["_id"], "status": booking.get("status")},
        {"$set": {"status": "batal", "updated_at": now}},
    )
    if result.modified_count == 0:
        return jsonify({
            "message": "Status booking sudah berubah, silakan muat ulang halaman."
        }), 409

    # Kembalikan kursi ke jadwal yang dipesan.
    participant_count = int(booking.get("participant_count", 0))
    try:
        oid_paket = ObjectId(booking.get("package_id", ""))
    except (InvalidId, TypeError):
        oid_paket = None
    if oid_paket is not None and participant_count > 0:
        packages_col.update_one(
            {"_id": oid_paket, "schedules.id": booking.get("schedule_id")},
            {"$inc": {"schedules.$.seats_left": participant_count}},
        )

    return jsonify({
        "message": "Reservasi berhasil dibatalkan dan kursi dikembalikan.",
        "status": "batal",
    }), 200
```

## Contoh Respons Pembayaran

`POST /api/bookings/TRV-2026-8841/pay` dengan body `{"type":"dp"}`:

```json
{
  "message": "DP 30% berhasil dibayar.",
  "status": "dp",
  "booking": {
    "booking_code": "TRV-2026-8841",
    "total_price": 4900000,
    "payment": {"type": "dp", "amount_paid": 1470000, "status": "dp", "paid_at": "..."},
    "payment_history": [
      {"type": "dp", "amount": 1470000, "paid_at": "..."}
    ],
    "status": "dp"
  }
}
```

Lalu `POST /api/bookings/TRV-2026-8841/pay` dengan body `{"type":"lunas"}`:

```json
{
  "message": "Pembayaran lunas berhasil.",
  "status": "lunas",
  "booking": {
    "booking_code": "TRV-2026-8841",
    "total_price": 4900000,
    "payment": {"type": "lunas", "amount_paid": 4900000, "status": "paid", "paid_at": "..."},
    "payment_history": [
      {"type": "dp", "amount": 1470000, "paid_at": "..."},
      {"type": "pelunasan", "amount": 3430000, "paid_at": "..."}
    ],
    "status": "lunas"
  }
}
```

## Checklist Pengujian (Postman/curl atau form)

- [ ] Submit form peserta valid → `201`, redirect ke `/pembayaran/<booking_code>` (bukan `/booking/<booking_code>` yang 404).
- [ ] Dokumen `bookings` masuk dengan `status: "menunggu_pembayaran"`, `payment_history: []`, `deadline` terisi.
- [ ] `seats_left` jadwal berkurang sesuai jumlah peserta.
- [ ] Booking > sisa kursi → `400`/`409` dengan pesan jelas, stok tidak berubah.
- [ ] `participants` kosong / > 10 / tanpa `nama`/`email`/`telepon` → `400`.
- [ ] `price`, `total_price`, `service_fee` dihitung server (ubah payload harga dari browser → tetap pakai harga DB).
- [ ] Halaman `/pembayaran/<kode>` tampil dengan status, ringkasan, peserta, dan riwayat pembayaran benar.
- [ ] Bayar `dp` → status `dp`, `amount_paid = total_price * 30 // 100`, `payment_history` bertambah.
- [ ] Bayar `lunas` setelah `dp` → status `lunas`, `amount_paid = total_price`, riwayat bertambah `pelunasan` sebesar selisih.
- [ ] Bayar `lunas` langsung dari `menunggu_pembayaran` → status `lunas`, riwayat satu entri `lunas`.
- [ ] Bayar booking yang sudah lunas/batal → `400`; DP kedua kali → `400`.
- [ ] Batalkan reservasi dari `menunggu_pembayaran`/`dp` → status `batal`, kursi jadwal kembali, riwayat tetap ada.
- [ ] Batalkan booking `lunas`/`sudah_berangkat`/`batal` → `400`.
- [ ] User lain akses/bayar/batal booking orang lain → `403`; tanpa login → redirect `/login` atau `401` untuk API.
- [ ] Kode booking tidak bentrok (generate sampai unik).
- [ ] Booking yang dibuat sebelum perbaikan dengan status lama `"Menunggu Pembayaran"` tetap terbaca sebagai `menunggu_pembayaran` di halaman pembayaran dan admin.
