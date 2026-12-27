# Backend 06 — Admin Dashboard (CRUD Paket & Kelola Booking)

**Collection:** `users`, `packages`, `bookings`  
**Pasangan Frontend:** [`../frontend/07_admin_dashboard.md`](../frontend/07_admin_dashboard.md)  
**Kontrak lengkap:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md) bagian 7  
**Ringkasan desain:** [`../DESIGN_STITCH.md`](../DESIGN_STITCH.md) bagian 7  
**Prasyarat:** route login/session, packages, bookings sudah jalan.

## Yang dipelajari
- Proteksi role di halaman & API (frontend menyembunyikan tombol bukan keamanan).
- CRUD MongoDB (insert, update, delete) dari JSON.
- Query statistik sederhana.
- Validasi ID `ObjectId` agar tidak crash `500`.

## Helper otorisasi (tulis sendiri)
Di setiap API admin:
```python
if session.get("role") != "admin":
    return jsonify({"message": "Akses ditolak: khusus Admin."}), 403
```
Di route halaman `/admin/dashboard`:
- belum login → redirect `/login`
- login tapi role bukan admin → `403` (atau redirect `/dashboard` dengan pesan)
- admin → render `admin.html` dengan data user admin (nama dari session/DB)

## Route & API
| Method | Endpoint | Fungsi |
| :--- | :--- | :--- |
| `GET` | `/admin/dashboard` | Render `admin.html` (khusus admin) |
| `GET` | `/api/admin/stats` | Statistik dashboard |
| `GET` | `/api/packages` | List paket (sudah ada) |
| `POST` | `/api/admin/packages` | Tambah paket |
| `PUT` | `/api/admin/packages/<id>` | Edit paket |
| `DELETE` | `/api/admin/packages/<id>` | Hapus paket |
| `GET` | `/api/admin/bookings` | List semua booking (opsional filter `?status=`) |
| `PATCH` | `/api/admin/bookings/<booking_code>/status` | Ubah status booking |

## Detail implementasi

### 1. `GET /api/admin/stats`
Hitung dari MongoDB:
- `total_packages = packages_col.count_documents({})`
- `total_bookings = bookings_col.count_documents({})`
- `pending_bookings = bookings_col.count_documents({"status": "menunggu_pembayaran"})`
- `total_revenue`: jumlahkan `payment.amount_paid` dari booking yang `status != "batal"`. Bisa pakai loop Python sederhana atau aggregation `$group`/`$sum`.

Response:
```json
{"total_packages": 8, "total_bookings": 3, "total_revenue": 3675000, "pending_bookings": 1}
```

### 2. `POST /api/admin/packages`
- Validasi field wajib: `title`, `location`, `duration`, `month`, `price`, `seats`; konversi `price` & `seats` ke int (tangani error `400` kalau bukan angka).
- Field `image` default `labuan_bajo.jpg`; pastikan file ada di `static/img/`.
- `dest_keywords = f"{title} {location}".lower()`.
- Field detail lain (`duration_label`, `gallery`, `highlights`, `itinerary`, `schedules`) beri default aman. **Penting:** minimal buat 1 jadwal default di `schedules` (misal `id` unik dari slug/tanggal, `label` sesuai bulan, `seats_left = seats`) jika form belum mengirim jadwal, supaya halaman detail & booking tidak error.
- Insert, response `201 {"message": "...", "id": "<id>"}`.

### 3. `PUT /api/admin/packages/<id>`
- Validasi `ObjectId`; invalid → `400 {"message": "ID paket tidak valid."}`.
- Ambil body JSON, hanya update field yang dikirim (pakai `$set`); konversi angka bila perlu; update `updated_at`.
- Kalau `matched_count == 0` → `404`.
- Kalau `seats` diubah, jaga konsistensi: sebaiknya jangan menimpa `schedules[].seats_left` yang sudah berjalan (atau hitung ulang `seats` sebagai total sisa bila perlu). Untuk MVP, update `seats` ringkasan saja atau biarkan; yang dipakai booking tetap `schedules[].seats_left`.
- Response `200 {"message": "..."}`.

### 4. `DELETE /api/admin/packages/<id>`
- Validasi `ObjectId`; `deleted_count == 0` → `404`.
- Response `200 {"message": "..."}`.
- (Opsional) tolak hapus kalau masih ada booking aktif untuk paket itu, atau biarkan booking historis tetap tersimpan.

### 5. `GET /api/admin/bookings`
- Query `status` opsional (validasi nilainya: `menunggu_pembayaran`, `dp`, `lunas`, `sudah_berangkat`, `batal`).
- Ambil `bookings_col.find(query).sort("created_at", -1)`.
- Serialize `_id` dan `booking_code` sebagai string; response `{ "total": ..., "bookings": [...] }`.
- Nama pemesan untuk tabel admin = `participants[0]["nama"]` (pemesan utama).

### 6. `PATCH /api/admin/bookings/<booking_code>/status`
- Body `{ "status": "menunggu_pembayaran"|"dp"|"lunas"|"sudah_berangkat"|"batal", "alasan": "opsional" }`.
- Status tidak valid → `400`; booking tidak ada → `404`.
- Untuk MVP, `batal` bersifat final (jangan aktifkan lagi dari form admin) supaya kursi tidak terhitung dua kali.
- Sinkronkan pembayaran:
  - `status == "lunas"` → set `payment.status = "paid"`, `payment.amount_paid = total_price`, `payment.type = "lunas"`, `payment.paid_at = now` (tambahkan history `"lunas"` hanya kalau sebelumnya belum ada pembayaran; kalau sudah `dp`, catat `"pelunasan"` sebesar selisih).
  - `status == "dp"` → set `payment.status = "dp"`, `payment.amount_paid = total_price * 30 // 100`, `payment.type = "dp"` (tambahkan history `"dp"` bila sebelumnya belum ada pembayaran).
  - `status == "batal"` dan sebelumnya bukan `batal` → kembalikan kursi ke jadwal (`$inc` +`participant_count` pada `schedules.$.seats_left`).
  - `status == "sudah_berangkat"` → set status saja; biarkan `payment` sesuai data (idealnya hanya untuk booking yang sudah lunas).
- Simpan juga `admin_note`/`alasan` bila ingin dipakai (opsional), `updated_at = now`.
- Response `200 {"message": "...", "status": "..."}`.

### 7. Fitur opsional dari desain Stitch (kalau waktu cukup)
- **Tambah/hapus jadwal keberangkatan** (tab Jadwal & Pelanggan): butuh endpoint tambahan, misal `POST /api/admin/packages/<id>/schedules` dan `DELETE /api/admin/packages/<id>/schedules/<schedule_id>`. Pastikan jadwal yang masih dipakai booking tidak dihapus sembarangan.
- **Direktori pelanggan**: daftar user role `user` + total belanja (agregasi booking lunas).
- **Log audit**: catatan siapa mengubah apa dan kapan; bisa disimpan di collection baru `audit_logs` atau diabaikan dulu untuk MVP.

## Checklist pengujian
- [ ] Admin bisa buka `/admin/dashboard`; user biasa mendapat `403`.
- [ ] Tanpa login akses `/api/admin/stats` → `403` JSON (bukan HTML redirect).
- [ ] `POST/PUT/DELETE` paket bekerja dan perubahan tampil di homepage/detail.
- [ ] Paket baru dari admin punya minimal 1 `schedules` sehingga bisa dibooking.
- [ ] ID ngawur `/api/admin/packages/123` → `400`, bukan crash `500`.
- [ ] `GET /api/admin/bookings` menampilkan booking hasil flow user (termasuk nama pemesan = peserta pertama).
- [ ] Ubah status booking ke `lunas` → `payment.status=paid`, `amount_paid=total_price`.
- [ ] Ubah status ke `dp` → `amount_paid` = 30% total.
- [ ] Status `batal` mengembalikan kursi jadwal dan tidak bisa dibatalkan dua kali.
- [ ] Total pendapatan di stats tidak menghitung booking `batal`.
