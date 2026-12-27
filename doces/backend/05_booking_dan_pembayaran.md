# Backend 05 — Booking (Data Peserta) & Simulasi Pembayaran

**Collection:** `bookings` (pembayaran disimpan di dalam dokumen booking)  
**Pasangan Frontend:** [`../frontend/05_data_peserta.md`](../frontend/05_data_peserta.md), [`../frontend/06_pembayaran.md`](../frontend/06_pembayaran.md)  
**Kontrak lengkap:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md) bagian 6  
**Ringkasan desain:** [`../DESIGN_STITCH.md`](../DESIGN_STITCH.md) bagian 5–6  
**Prasyarat:** `app.py` dengan login/session, koleksi `packages` sudah berisi `schedules`.

## Yang dipelajari
- Validasi input server-side (jangan percaya data browser).
- Mengurangi stok kursi dengan update atomik `find_one_and_update`.
- Membuat kode unik (`TRV-2026-XXXX`).
- Otorisasi kepemilikan data (hanya pemilik booking/admin yang boleh lihat; hanya pemilik yang boleh bayar/batal).
- Menyimpan riwayat pembayaran di dalam dokumen booking.

## Route & API
| Method | Endpoint | Auth | Fungsi |
| :--- | :--- | :--- | :--- |
| `GET` | `/booking/<package_id>?schedule_id=<id>` | login | Render `booking.html` dengan `pkg` dan `schedule` |
| `POST` | `/api/bookings` | login | Buat booking + kurangi kursi |
| `GET` | `/pembayaran/<booking_code>` | login (pemilik/admin) | Render `payment.html` dengan data booking |
| `GET` | `/api/bookings/<booking_code>` | login (pemilik/admin) | JSON detail booking |
| `POST` | `/api/bookings/<booking_code>/pay` | login (pemilik) | Simulasi bayar (`lunas` / `dp`) |
| `POST` | `/api/bookings/<booking_code>/cancel` | login (pemilik) | Batalkan reservasi + kembalikan kursi |

## Langkah implementasi

### 1. Route GET `/booking/<package_id>`
- Cek `"user_id" in session`, kalau tidak redirect `/login`.
- Cari paket pakai `ObjectId` valid; tidak ada → `404`.
- Ambil `schedule_id = request.args.get("schedule_id", "")`; cari di `doc["schedules"]`; tidak ada → `400` atau redirect detail.
- Render `booking.html` dengan `pkg` (data ringkas + id) dan `schedule` (`id`, `label`, `seats_left`).

### 2. POST `/api/bookings`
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
Validasi (sesuai desain Stitch — **tanpa** `contact`, **tanpa** `no_identitas`):
- `participants` harus list, `1 <= len <= 10`; tiap peserta wajib `nama`, `email`, `telepon` (string tidak kosong setelah trim; email minimal mengandung `@`).
- Paket ditemukan; `schedule_id` ada di `doc["schedules"]`.
- `seats_left >= jumlah_peserta`, kalau tidak → `409 {"message": "Kursi tidak mencukupi."}`.

Kurangi kursi secara atomik:
```python
result = packages_col.find_one_and_update(
    {
        "_id": oid,
        "schedules": {"$elemMatch": {"id": schedule_id, "seats_left": {"$gte": jumlah}}},
    },
    {"$inc": {"schedules.$.seats_left": -jumlah}},
    return_document=ReturnDocument.AFTER,
)
if result is None:
    return jsonify({"message": "Kursi tidak mencukupi."}), 409
```
> Baca dan pahami query di atas: filter `$elemMatch` memastikan jadwal yang benar dan stok cukup **dalam satu operasi atomik**.

Hitung harga di server:
- `price_per_person = int(doc["price"])`
- `total_price = price_per_person * jumlah`
- `service_fee = 0`
- `participant_count = jumlah`

Buat kode unik:
- loop: `f"TRV-{tahun}-{acak 4 digit}"` sampai `bookings_col.find_one({"booking_code": code})` bernilai `None`.

Dokumen yang di-insert (lihat skema di panduan utama bagian 2):
- `user_id = str(session["user_id"])`
- `participants = [{nama, email, telepon}, ...]`
- `payment = {"type": None, "amount_paid": 0, "status": "unpaid", "paid_at": None}`
- `payment_history = []`
- `status = "menunggu_pembayaran"`

Kalau insert gagal setelah kursi dikurangi, kembalikan kursi (`$inc` +jumlah) lalu return error `500`.

Response `201`:
```json
{"message": "Booking berhasil dibuat.", "booking_code": "TRV-2026-8841", "redirect_url": "/pembayaran/TRV-2026-8841"}
```

### 3. GET `/pembayaran/<booking_code>` & GET `/api/bookings/<booking_code>`
- Ambil booking by `booking_code`; tidak ada → `404`.
- Cek izin: `booking["user_id"] == str(session["user_id"]) or session.get("role") == "admin"`; kalau tidak → `403`.
- Route halaman render `payment.html` dengan `booking=...` (serialize `_id`/tanggal bila perlu); route API return JSON booking lengkap (`participants`, `payment`, `payment_history`, `total_price`, `service_fee`, `status`).
- Frontend butuh `total_price`, `payment.amount_paid`, `participants`, `payment_history` untuk menampilkan halaman.

### 4. POST `/api/bookings/<booking_code>/pay`
Request: `{ "type": "lunas" | "dp" }` (tidak ada pilihan bank/QRIS; simulasi saja).

Validasi:
- `type` harus `"lunas"` atau `"dp"`; kalau tidak → `400`.
- Booking tidak ada → `404`; bukan pemilik → `403`.
- Kalau `status in ("lunas", "sudah_berangkat", "batal")` → `400 {"message": "Booking sudah dibayar/dibatalkan."}`.
- Kalau `type == "dp"` dan `status == "dp"` → `400 {"message": "DP sudah dibayar."}` (atau arahkan user melunasi dengan `lunas`).

Aturan nominal (server yang menghitung):
- `type == "dp"` (hanya saat status `menunggu_pembayaran`):
  - `amount = total_price * 30 // 100`
  - `payment.amount_paid = amount`, `payment.status = "dp"`, `payment.type = "dp"` (simpan juga `paid_at`)
  - `booking.status = "dp"`
  - `payment_history.append({"type": "dp", "amount": amount, "paid_at": now})`
- `type == "lunas"`:
  - Kalau status `menunggu_pembayaran`: `amount = total_price`, history type `"lunas"`.
  - Kalau status `dp` (pelunasan): `amount = total_price - payment.amount_paid`, history type `"pelunasan"`.
  - Set `payment.amount_paid = total_price`, `payment.status = "paid"`, `payment.type = "lunas"`, `payment.paid_at = now`
  - `booking.status = "lunas"`
  - `payment_history.append({"type": ..., "amount": amount, "paid_at": now})`

Update dengan `bookings_col.update_one({"booking_code": code}, {"$set": {...}})` termasuk `updated_at`.

Response `200`:
```json
{"message": "Pembayaran simulasi berhasil.", "status": "lunas", "amount_paid": 4900000}
```

### 5. POST `/api/bookings/<booking_code>/cancel`
- Booking tidak ada → `404`; bukan pemilik → `403`.
- Hanya boleh kalau status `menunggu_pembayaran` atau `dp`; kalau `lunas`/`sudah_berangkat`/`batal` → `400 {"message": "Reservasi tidak dapat dibatalkan."}`.
- Update booking: `status = "batal"`, `updated_at = now` (biarkan `payment` tetap sebagai catatan; tidak ada refund nyata karena simulasi).
- Kembalikan kursi ke jadwal paket:
  ```python
  packages_col.update_one(
      {"_id": ObjectId(booking["package_id"]), "schedules.id": booking["schedule_id"]},
      {"$inc": {"schedules.$.seats_left": booking["participant_count"]}},
  )
  ```
- Response `200`: `{"message": "Reservasi dibatalkan."}`.

## Checklist pengujian (Postman/curl atau form)
- [ ] Booking valid → `201`, dokumen `bookings` masuk, `seats_left` jadwal berkurang sesuai jumlah peserta.
- [ ] Booking > sisa kursi → `409`, stok tidak berubah.
- [ ] Booking dengan `participants` kosong / > 10 → `400`.
- [ ] Peserta tanpa `nama`/`email`/`telepon` → `400`.
- [ ] `price`, `total_price`, `service_fee` dihitung server (ubah payload harga dari browser → tetap pakai harga DB).
- [ ] Bayar `dp` → status `dp`, `amount_paid = total_price * 30 // 100`, `payment_history` bertambah.
- [ ] Bayar `lunas` setelah `dp` → status `lunas`, `amount_paid = total_price` (hanya menambah selisih di riwayat).
- [ ] Bayar booking yang sudah lunas/batal → `400`.
- [ ] Batalkan reservasi → status `batal`, kursi jadwal kembali, riwayat tetap ada.
- [ ] User lain akses booking orang lain → `403`.
- [ ] Kode booking tidak bentrok (generate sampai unik).
