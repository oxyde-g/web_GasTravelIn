import os
from datetime import datetime, timedelta, timezone
import random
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

# helper
def serialize_package(doc):
    location = doc.get("location", "")
    return {
        "id": str(doc["_id"]),
        "title": doc.get("title", ""),
        "location": location,
        "duration": doc.get("duration") or doc.get("time") or "",
        "month": doc.get("month", ""),
        "price": doc.get("price", 0),
        "seats": doc.get("seats", 0),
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
    data = request.get_json()
    identifier = (data.get('email') or "").strip().lower()
    password = data.get("password") or ""
    remember = bool(data.get("remember", False))

    if not identifier or not password:
        return jsonify({"error": "Email/Username dan password harus diisi"}), 400

    # opsi login dengan username atau email
    user = users_col.find_one({
        "$or": [{"email": identifier}, {"username": identifier}]
    })

    if not user or not check_password_hash(user["password"], password):
        return jsonify({"error": "Email/Username atau password salah"}), 401

    session.clear()
    session.permanent = remember
    session['user_id'] = str(user["_id"])
    session['nama'] = user["nama"]
    session['role'] = user["role"]

    tujuan = "/admin/dashboard" if user["role"] == "admin" else "/dashboard"

    return jsonify({
        "message": "Login berhasil",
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
    data = request.get_json() or {}
    nama = (data.get("nama") or "").strip()
    email = (data.get("email") or "").strip().lower()
    whatsapp = (data.get("whatsapp") or "").strip()
    password = data.get("password") or ""
    confirm_password = data.get("confirm_password") or ""
    agree_terms = bool(data.get("agree_terms", False))

    if not nama or not email or not whatsapp or not password:
        return jsonify({"error": "Semua kolom data harus diisi"}), 400

    if len(password) < 4:
        return jsonify({"error": "Password harus memiliki minimal 4 karakter"}), 400

    if password != confirm_password:
        return jsonify({"error" : "Konfirmasi password tidak sesuai"}), 400

    if not agree_terms:
        return jsonify({"error": "Wajib untuk menyetujui syarat dan ketentuan"}), 400

    if users_col.find_one({"email": email}):
        return jsonify({"error": "Email sudah pernah terdaftar"}), 400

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
    result = users_col.insert_one(user_baru)

    session.clear()
    session["user_id"] = str(result.inserted_id)
    session["nama"] = nama
    session["role"] = "user"

    return jsonify({
        "message": "Registrasi berhasil",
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

# api admin untuk nambah  paket wisata
@app.route("/api/admin/packages", methods=["POST"])
def api_create_package():
    if session.get("role") != "admin":
        return jsonify({"error": "Akses role ditolak"}), 403

    data = request.get_json() or {}
    wajib = {"title", "location", "duration", "month", "price", "seats"}
    if any(not data.get(k) for k in wajib):
        return jsonify({"error": "Semua kolom wajib diisi"}), 400

    dokumen_baru = {
        "title": data["title"].strip(),
        "location": data["location"].strip(),
        "duration": data["duration"].strip(),
        "month": data["month"].strip(),
        "price": int(data["price"]),
        "seats": int(data["seats"]),
        "image": data.get("image", "bromo.jpg"), # buat default, diganti nanti
        "dest_keywords": f"{data['title'].lower()} {data['location'].lower()}",
        "description": data.get("description", "").strip(),
        "is_popular": bool(data.get("is_popular", False)),
        "created_at": datetime.now(timezone.utc)
    }

    inserted = packages_col.insert_one(dokumen_baru)
    return jsonify({
        "message": "Paket wisata berhasil ditambahkan",
        "package_id": str(inserted.inserted_id)
    }), 201

# api admin untuk hapus paket wisata
@app.route("/api/admin/packages/<package_id>", methods=["DELETE"])
def api_delete_package(package_id):
    if session.get("role") != "admin":
        return jsonify({"error": "Akses role ditolak"}), 403

    try:
        oid = ObjectId(package_id)
    except Exception:
        return jsonify({"error": "ID paket tidak valid"}), 400

    hasil = packages_col.delete_one({"_id": oid})
    if hasil.deleted_count == 0:
        return jsonify({"error": "Paket tidak ditemukan"}), 404

    return jsonify({"message": "Paket berhasil dihapus"}), 200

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
        return "Booking tidak ditemukan.", 404
    if not booking_milik_user_atau_admin(booking):
        return "Akses ditolak.", 403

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

if __name__ == "__main__":
    app.run(debug=True, port=5000)
