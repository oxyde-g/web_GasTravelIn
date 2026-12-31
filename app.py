import os
from datetime import datetime, timedelta, timezone
from functools import wraps
import random
import re
from dotenv import load_dotenv
from flask import (
    Flask,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for
)
from pymongo import MongoClient, ReturnDocument 
from pymongo.errors import DuplicateKeyError
from werkzeug.security import check_password_hash, generate_password_hash
from bson.objectid import ObjectId
from bson.errors import InvalidId

load_dotenv()
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv("SECRET_KEY", "kunci_awikwok")
app.permanent_session_lifetime = timedelta(days=7)

client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
db = client[os.getenv("DB_NAME", "gastravelin_db")]
users_col = db["users"]
packages_col = db["packages"]
bookings_col = db["bookings"]
audit_col = db["audit_logs"]

# Koordinat fallback untuk destinasi seed, dipakai fitur peta Leaflet/OpenStreetMap.
DESTINATION_COORDINATES = [
    (("labuan bajo", "komodo"), -8.4964, 119.8877),
    (("raja ampat", "waisai"), -0.4333, 130.8167),
    (("nusa penida", "klungkung"), -8.7278, 115.5444),
    (("bromo", "malang"), -7.9425, 112.9530),
    (("yogyakarta", "jogja", "borobudur"), -7.7956, 110.3695),
    (("derawan", "berau", "kakaban"), 2.2795, 118.2427),
    (("dieng", "wonosobo"), -7.2058, 109.9026),
    (("belitung", "tanjung pandan"), -2.7456, 107.6342),
]


def resolve_package_coordinates(doc):
    """Ambil koordinat paket dari field coordinates atau fallback destinasi umum."""
    raw = doc.get("coordinates")
    try:
        if isinstance(raw, dict):
            lat = float(raw.get("lat"))
            lng = float(raw.get("lng", raw.get("lon")))
            if -90 <= lat <= 90 and -180 <= lng <= 180:
                return {"lat": lat, "lng": lng}
        elif isinstance(raw, (list, tuple)) and len(raw) >= 2:
            lat = float(raw[0])
            lng = float(raw[1])
            if -90 <= lat <= 90 and -180 <= lng <= 180:
                return {"lat": lat, "lng": lng}
    except (TypeError, ValueError):
        pass

    teks = " ".join(str(doc.get(k, "")) for k in ("title", "location", "dest_keywords")).lower()
    for keywords, lat, lng in DESTINATION_COORDINATES:
        if any(keyword in teks for keyword in keywords):
            return {"lat": lat, "lng": lng}
    return None


def hitung_sisa_kursi(doc):
    """Total sisa kursi & kapasitas dari semua jadwal aktif paket."""
    schedules = doc.get("schedules") or []
    if schedules:
        total_left = 0
        total_capacity = 0
        for sch in schedules:
            try:
                left = max(0, int(sch.get("seats_left", 0) or 0))
            except (TypeError, ValueError):
                left = 0
            try:
                capacity = int(sch.get("seats_total", left) or 0)
            except (TypeError, ValueError):
                capacity = left
            total_left += left
            total_capacity += max(capacity, left)
        return total_left, total_capacity

    try:
        fallback = max(0, int(doc.get("seats", 0) or 0))
    except (TypeError, ValueError):
        fallback = 0
    return fallback, fallback


# helper
def serialize_package(doc):
    location = doc.get("location", "")
    seats_left, seats_total = hitung_sisa_kursi(doc)
    return {
        "id": str(doc["_id"]),
        "title": doc.get("title", ""),
        "location": location,
        "duration": doc.get("duration") or doc.get("time") or "",
        "month": doc.get("month", ""),
        "price": doc.get("price", 0),
        "seats": doc.get("seats", 0),
        "seats_left": seats_left,
        "seats_total": seats_total,
        "image": doc.get("image", "bromo.jpg"),
        "dest_keywords": doc.get("dest_keywords", location.lower()),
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
        "coordinates": resolve_package_coordinates(doc),
        "schedules": doc.get("schedules", [
            {
                "id": "default",
                "label": "Jadwal Menyesuaikan",
                "seats_left": int(doc.get("seats", 0)),
            }
        ]),
    }


def find_package_by_id(package_id):
    """Cari paket aktif (belum di-soft-delete) berdasarkan ObjectId MongoDB."""
    try:
        oid = ObjectId(package_id)
    except (InvalidId, TypeError):
        return None
    return packages_col.find_one({"_id": oid, "is_deleted": {"$ne": True}})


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


def iso_or_none(value):
    return value.isoformat() if isinstance(value, datetime) else value


def normalize_booking_status(value):
    value = value or "menunggu_pembayaran"
    for canonical, aliases in BOOKING_STATUS_ALIASES.items():
        if value in aliases:
            return canonical
    return value


def format_deadline(value):
    """Format batas pembayaran agar enak dibaca manusia."""
    if isinstance(value, datetime):
        return value.strftime("%d-%m-%Y %H:%M UTC")
    return value


def serialize_booking(doc):
    """Ubah dokumen booking MongoDB menjadi dict aman untuk JSON/template.

    `deadline` sengaja tetap ISO supaya countdown di pembayaran.js bisa
    mem-parse-nya dengan new Date(); versi manusia disediakan di deadline_label.
    """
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
        "package_image": doc.get("package_image", "labuan_bajo.jpg"),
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
        "deadline": iso_or_none(doc.get("deadline")),
        "deadline_label": format_deadline(doc.get("deadline")),
        "admin_note": doc.get("admin_note", ""),
        "created_at": iso_or_none(doc.get("created_at")),
        "updated_at": iso_or_none(doc.get("updated_at")),
    }


def booking_milik_user_atau_admin(booking):
    """True kalau booking milik user yang sedang login atau user adalah admin."""
    if session.get("role") == "admin":
        return True
    return booking.get("user_id") == str(session.get("user_id", ""))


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


def render_error_page(kode, judul, pesan):
    """Render halaman error HTML yang responsif (bukan untuk endpoint API)."""
    return render_template("error.html", kode=kode, judul=judul, pesan=pesan), kode


# Mulai API
@app.route('/')
def index():
    return redirect(url_for('login_page'))

@app.route('/login', methods=['GET'])
def login_page():
    if session.get('role') == 'admin':
        return redirect(url_for('admin_dashboard'))
    elif session.get('role') == 'user':
        return redirect(url_for('user_dashboard'))
    return render_template('login.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    identifier = (data.get('email') or "").strip().lower()
    password = data.get("password") or ""
    remember = bool(data.get("remember", False))

    if not identifier or not password:
        return jsonify({"message": "Email/Username dan password harus diisi."}), 400

    # opsi login dengan username atau email (username tidak case-sensitive)
    user = users_col.find_one({
        "$or": [
            {"email": identifier},
            {"username": {"$regex": f"^{re.escape(identifier)}$", "$options": "i"}},
        ]
    })

    if not user or not check_password_hash(user["password"], password):
        return jsonify({"message": "Email/Username atau password salah."}), 401

    session.clear()
    session.permanent = remember
    session['user_id'] = str(user["_id"])
    session['nama'] = user["nama"]
    session['role'] = user["role"]

    tujuan = "/admin/dashboard" if user["role"] == "admin" else "/dashboard"

    return jsonify({
        "message": "Login berhasil.",
        "nama": user["nama"],
        "role": user["role"],
        "redirect_url": tujuan
    }), 200

@app.route("/register", methods=["GET"])
def register_page():
    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))
    elif session.get("role") == "user":
        return redirect(url_for("user_dashboard"))
    return render_template("register.html")

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    nama = (data.get("nama") or "").strip()
    email = (data.get("email") or "").strip().lower()
    whatsapp_raw = (data.get("whatsapp") or "").strip()
    whatsapp = re.sub(r"[\s\-().]", "", whatsapp_raw)
    password = data.get("password") or ""
    confirm_password = data.get("confirm_password") or ""
    agree_terms = bool(data.get("agree_terms", False))

    if not nama or not email or not whatsapp or not password:
        return jsonify({"message": "Semua kolom data harus diisi."}), 400

    if not re.fullmatch(r"[0-9]{9,15}", whatsapp):
        return jsonify({"message": "Nomor WhatsApp hanya boleh berisi angka (9-15 digit)."}), 400

    if len(password) < 4:
        return jsonify({"message": "Password harus memiliki minimal 4 karakter."}), 400

    if password != confirm_password:
        return jsonify({"message": "Konfirmasi password tidak sesuai."}), 400

    if not agree_terms:
        return jsonify({"message": "Wajib untuk menyetujui syarat dan ketentuan."}), 400

    if users_col.find_one({"email": email}):
        return jsonify({"message": "Email sudah pernah terdaftar."}), 409

    # buat username otomatis dari email
    base_username = email.split("@")[0]
    username = base_username
    counter = 1
    while users_col.find_one({"username": username}):
        username = f"{base_username}{counter}"
        counter += 1

    user_baru = {
        "nama": nama,
        "username": username,
        "email": email,
        "whatsapp": whatsapp,
        "password": generate_password_hash(password),
        "role": "user",
        "created_at": datetime.now(timezone.utc)
    }
    try:
        result = users_col.insert_one(user_baru)
    except DuplicateKeyError:
        return jsonify({"message": "Email atau username sudah pernah terdaftar."}), 409

    session.clear()
    session["user_id"] = str(result.inserted_id)
    session["nama"] = nama
    session["role"] = "user"

    return jsonify({
        "success": True,
        "message": "Registrasi berhasil.",
        "redirect_url": "/dashboard"
    }), 201

@app.route("/dashboard")
def user_dashboard():
    if "user_id" not in session or session.get("role") != "user":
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

@app.route("/lacak", methods=["GET"])
@app.route("/lacak-reservasi", methods=["GET"])
def lacak_reservasi():
    if "user_id" not in session or session.get("role") != "user":
        return redirect(url_for("login_page"))

    kode = (request.args.get("kode") or "").strip()
    query = {"user_id": str(session["user_id"])}
    if kode:
        query["booking_code"] = {"$regex": re.escape(kode), "$options": "i"}

    docs = bookings_col.find(query).sort("created_at", -1)
    bookings = [serialize_booking(doc) for doc in docs]
    error = None
    if kode and not bookings:
        error = f"Kode booking '{kode}' tidak ditemukan."

    return render_template(
        "lacak_reservasi.html",
        nama_user=session.get("nama"),
        bookings=bookings,
        error=error,
    )

@app.route("/admin/dashboard")
def admin_dashboard():
    if "user_id" not in session:
        return redirect(url_for("login_page"))
    if session.get("role") != "admin":
        return redirect(url_for("user_dashboard"))
    return render_template("admin_dashboard.html", nama=session.get("nama"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))

# api publik untuk ngeliat paket wisata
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
    catat_log("hapus_paket", judul, "Delete")
    return jsonify({"message": "Paket wisata berhasil dihapus."}), 200


# ============================================================
# API ADMIN — STATISTIK & BOOKING
# ============================================================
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


# ============================================================
# API ADMIN — JADWAL KEBERANGKATAN
# ============================================================
@app.route("/api/admin/schedules", methods=["GET"])
@admin_api_required
def api_admin_list_schedules():
    hasil = []
    for pkg in packages_col.find({"is_deleted": {"$ne": True}}):
        for sch in pkg.get("schedules") or []:
            left = int(sch.get("seats_left", 0) or 0)
            total = int(sch.get("seats_total", left) or 0)
            hasil.append({
                "package_id": str(pkg["_id"]),
                "package_title": pkg.get("title", ""),
                "schedule_id": sch.get("id", ""),
                "label": sch.get("label", ""),
                "seats_total": total,
                "seats_left": left,
                "filled": max(total - left, 0),
            })

    return jsonify({"total": len(hasil), "schedules": hasil}), 200


@app.route("/api/admin/packages/<package_id>/schedules", methods=["POST"])
@admin_api_required
def api_admin_add_schedule(package_id):
    try:
        oid = ObjectId(package_id)
    except (InvalidId, TypeError):
        return jsonify({"message": "ID paket tidak valid."}), 400

    pkg = packages_col.find_one({"_id": oid, "is_deleted": {"$ne": True}})
    if not pkg:
        return jsonify({"message": "Paket wisata tidak ditemukan."}), 404

    data = request.get_json(silent=True) or {}
    label = str(data.get("label") or "").strip()
    if not label:
        return jsonify({"message": "Label jadwal wajib diisi."}), 400

    seats_left = to_int(data.get("seats_left"))
    if seats_left is None or seats_left < 1:
        return jsonify({"message": "Kapasitas kursi minimal 1."}), 400

    seats_total = to_int(data.get("seats_total"))
    if seats_total is None or seats_total < seats_left:
        seats_total = seats_left

    judul = pkg.get("title", "")
    slug = "".join(ch if ch.isalnum() else "-" for ch in judul.lower()).strip("-")[:20] or "paket"
    dipakai = {s.get("id") for s in (pkg.get("schedules") or [])}
    while True:
        schedule_id = f"sch-{slug}-{random.randint(1000, 9999)}"
        if schedule_id not in dipakai:
            break

    jadwal = {
        "id": schedule_id,
        "label": label,
        "seats_total": seats_total,
        "seats_left": seats_left,
    }
    now = datetime.now(timezone.utc)
    packages_col.update_one(
        {"_id": oid, "is_deleted": {"$ne": True}},
        {
            "$push": {"schedules": jadwal},
            "$set": {"updated_at": now},
        },
    )
    catat_log("tambah_jadwal", schedule_id, f"{judul} - {label}")
    return jsonify({
        "message": "Jadwal ditambahkan.",
        "schedule_id": schedule_id,
    }), 201


@app.route("/api/admin/packages/<package_id>/schedules/<schedule_id>", methods=["DELETE"])
@admin_api_required
def api_admin_delete_schedule(package_id, schedule_id):
    try:
        oid = ObjectId(package_id)
    except (InvalidId, TypeError):
        return jsonify({"message": "ID paket tidak valid."}), 400

    pkg = packages_col.find_one({"_id": oid, "is_deleted": {"$ne": True}})
    if not pkg:
        return jsonify({"message": "Paket wisata tidak ditemukan."}), 404

    schedules = pkg.get("schedules") or []
    if not any(s.get("id") == schedule_id for s in schedules):
        return jsonify({"message": "Jadwal tidak ditemukan."}), 404

    booking_aktif = bookings_col.count_documents({
        "package_id": package_id,
        "schedule_id": schedule_id,
        "status": {"$nin": ["batal", "Dibatalkan"]},
    })
    if booking_aktif > 0:
        return jsonify({"message": "Jadwal masih dipakai booking aktif."}), 409

    now = datetime.now(timezone.utc)
    packages_col.update_one(
        {"_id": oid, "is_deleted": {"$ne": True}},
        {
            "$pull": {"schedules": {"id": schedule_id}},
            "$set": {"updated_at": now},
        },
    )
    catat_log("tutup_jadwal", schedule_id, pkg.get("title", ""))
    return jsonify({"message": "Jadwal ditutup."}), 200


# ============================================================
# API ADMIN — DIREKTORI PELANGGAN & LOG AUDIT
# ============================================================
@app.route("/api/admin/customers", methods=["GET"])
@admin_api_required
def api_admin_list_customers():
    spend_rows = bookings_col.aggregate([
        {"$match": {"status": {"$nin": ["batal", "Dibatalkan"]}}},
        {"$group": {
            "_id": "$user_id",
            "total": {"$sum": {"$ifNull": ["$payment.amount_paid", 0]}},
        }},
    ])
    spend_map = {row["_id"]: int(row["total"]) for row in spend_rows}

    customers = []
    for user in users_col.find({"role": "user"}).sort("nama", 1):
        uid = str(user["_id"])
        customers.append({
            "id": uid,
            "nama": user.get("nama", ""),
            "email": user.get("email", ""),
            "whatsapp": user.get("whatsapp") or "-",
            "total_spend": spend_map.get(uid, 0),
        })

    return jsonify({"total": len(customers), "customers": customers}), 200


@app.route("/api/admin/customers/<customer_id>", methods=["DELETE"])
@admin_api_required
def api_admin_delete_customer(customer_id):
    try:
        oid = ObjectId(customer_id)
    except (InvalidId, TypeError):
        return jsonify({"message": "ID pelanggan tidak valid."}), 400

    user = users_col.find_one({"_id": oid})
    if not user:
        return jsonify({"message": "Pelanggan tidak ditemukan."}), 404
    if user.get("role") != "user":
        return jsonify({"message": "Akun admin tidak dapat dihapus."}), 403

    uid = str(user["_id"])
    booking_aktif = bookings_col.count_documents({
        "user_id": uid,
        "status": {"$nin": ["batal", "Dibatalkan"]},
    })
    if booking_aktif > 0:
        return jsonify({"message": "Pelanggan masih punya booking aktif."}), 409

    users_col.delete_one({"_id": oid})
    catat_log("hapus_pelanggan", user.get("nama") or uid)
    return jsonify({"message": "Pelanggan dihapus."}), 200


@app.route("/api/admin/logs", methods=["GET"])
@admin_api_required
def api_admin_logs():
    total = audit_col.count_documents({})
    docs = list(audit_col.find({}).sort("created_at", -1).limit(50))
    logs = [{
        "admin_nama": doc.get("admin_nama", ""),
        "aksi": doc.get("aksi", ""),
        "target": doc.get("target", ""),
        "alasan": doc.get("alasan", ""),
        "created_at": iso_or_none(doc.get("created_at")),
    } for doc in docs]

    return jsonify({"total": total, "logs": logs}), 200

# Route halaman Detail Paket (HTML)
@app.route("/paket/<package_id>")
def detail_paket(package_id):
    if "user_id" not in session:
        return redirect(url_for("login_page"))

    doc = find_package_by_id(package_id)
    if not doc:
        return render_error_page(
            404,
            "Paket Tidak Ditemukan",
            "Paket wisata yang kamu cari tidak tersedia atau sudah dihapus.",
        )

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
        return render_error_page(
            404,
            "Paket Tidak Ditemukan",
            "Paket wisata yang kamu cari tidak tersedia atau sudah dihapus.",
        )

    pkg = serialize_package_detail(doc)
    selected_schedule = next(
        (s for s in pkg["schedules"] if s["id"] == schedule_id), None
    )
    if not selected_schedule:
        return render_error_page(
            400,
            "Jadwal Tidak Ditemukan",
            "Jadwal keberangkatan yang dipilih tidak tersedia. Silakan kembali dan pilih jadwal lain.",
        )

    return render_template(
        "data_peserta.html",
        pkg=pkg,
        schedule=selected_schedule,
        nama_user=session.get("nama", "Traveler"),
    )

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
        telepon = re.sub(r"[\s\-().]", "", str(p.get("telepon", "")).strip())
        if not nama or not email or not telepon:
            return jsonify({"error": f"Data peserta ke-{i+1} tidak lengkap"}), 400
        if "@" not in email:
            return jsonify({"error": f"Email peserta ke-{i+1} tidak valid"}), 400
        if not re.fullmatch(r"[0-9]{9,15}", telepon):
            return jsonify({"error": f"Nomor telepon peserta ke-{i+1} harus berupa angka 9-15 digit"}), 400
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
        return jsonify({"error": "Kursi tidak cukup tersedia untuk jadwal ini"}), 409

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
        "package_image": doc.get("image", "bromo.jpg"),
        "schedule_id": schedule_id,
        "schedule_label": schedule.get("label", ""),
        "participants": cleaned,
        "participant_count": jumlah,
        "price_per_person": price_per_person,
        "total_price": total_price,
        "service_fee": 0,
        "payment": {"type": None, "amount_paid": 0, "status": "unpaid", "paid_at": None},
        "payment_history": [],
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

@app.route("/pembayaran/<booking_code>")
def pembayaran_page(booking_code):
    if "user_id" not in session:
        return redirect(url_for("login_page"))

    booking = bookings_col.find_one({"booking_code": booking_code})
    if not booking:
        return render_error_page(
            404,
            "Reservasi Tidak Ditemukan",
            "Kode booking tersebut tidak terdaftar. Periksa kembali kode reservasi kamu.",
        )
    if not booking_milik_user_atau_admin(booking):
        return render_error_page(
            403,
            "Akses Ditolak",
            "Kamu tidak memiliki izin untuk melihat atau membayar reservasi ini.",
        )

    booking_data = serialize_booking(booking)

    # Ambil gambar paket dari dokumen paket (tanpa filter soft-delete)
    # supaya riwayat booking paket yang sudah dihapus tetap bisa dibuka.
    package_image = booking.get("package_image") or "labuan_bajo.jpg"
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


@app.route("/api/bookings/<booking_code>", methods=["GET"])
def api_booking_detail(booking_code):
    if "user_id" not in session:
        return jsonify({"message": "Silakan login terlebih dahulu."}), 401

    booking = bookings_col.find_one({"booking_code": booking_code})
    if not booking:
        return jsonify({"message": "Booking tidak ditemukan."}), 404
    if not booking_milik_user_atau_admin(booking):
        return jsonify({"message": "Akses ditolak."}), 403

    return jsonify(serialize_booking(booking)), 200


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

    # Guard status lama supaya dua request bersamaan tidak saling timpa.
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
        "amount_paid": payment["amount_paid"],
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


# ============================================================
# ERROR HANDLERS — JSON untuk /api/*, halaman responsif untuk UI
# ============================================================
def _api_request():
    return request.path.startswith("/api/")


@app.errorhandler(400)
def handle_bad_request(error):
    if _api_request():
        return jsonify({"message": "Permintaan tidak valid."}), 400
    return render_error_page(
        400,
        "Permintaan Tidak Valid",
        "Permintaan yang dikirim tidak valid atau datanya belum lengkap.",
    )


@app.errorhandler(403)
def handle_forbidden(error):
    if _api_request():
        return jsonify({"message": "Akses ditolak."}), 403
    return render_error_page(
        403,
        "Akses Ditolak",
        "Kamu tidak memiliki izin untuk membuka halaman ini.",
    )


@app.errorhandler(404)
def handle_not_found(error):
    if _api_request():
        return jsonify({"message": "Endpoint atau data tidak ditemukan."}), 404
    return render_error_page(
        404,
        "Halaman Tidak Ditemukan",
        "Halaman yang kamu cari tidak tersedia atau alamatnya sudah berubah.",
    )


@app.errorhandler(405)
def handle_method_not_allowed(error):
    if _api_request():
        return jsonify({"message": "Metode HTTP tidak diizinkan untuk endpoint ini."}), 405
    return render_error_page(
        405,
        "Metode Tidak Diizinkan",
        "Halaman ini tidak dapat diakses dengan cara tersebut.",
    )


@app.errorhandler(500)
def handle_server_error(error):
    if _api_request():
        return jsonify({"message": "Terjadi kesalahan pada server."}), 500
    return render_error_page(
        500,
        "Terjadi Kesalahan Server",
        "Maaf, terjadi kendala saat memproses permintaanmu. Silakan coba lagi beberapa saat lagi.",
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
