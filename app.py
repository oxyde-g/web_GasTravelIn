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
    return packages_col.find_one({"_id": oid})

def serialize_booking(doc):
    if not doc:
        return None
    data = {k: v for k, v in doc.items() if k != "_id"}
    data["id"] = str(doc["_id"])
    for key in ("created_at", "updated_at"):
        if isinstance(data.get(key), datetime()):
            data[key] = data[key].isoformat()
    payment = data.get("payment") or {}
    if isinstance(payment.get("paid_at"), datetime()):
        payment["paid_at"] = payment["paid_at"].isoformat()
    for h in data.get("payment_history", []):
        if isinstance(h.get("paid_at"), datetime()):
            h["paid_at"] = h["paid_at"].isoformat()
    return data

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
    semua_paket = [serialize_package(p) for p in packages_col.find()]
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

    query = {}
    if keyword:
        query["dest_keywords"] = {"$regex": keyword, "$options": "i"}
    if month != "semua":
        query["month"] = month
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
        "payment_proof": [],
        "status": "Menunggu Pembayaran",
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
        "redirect_url": f"/booking/{code}",
    }), 201

@app.route("/pembayaran/<booking_code>")
def pembayaran_page(booking_code):
    if "user_id" not in session:
        return redirect(url_for("login_page"))

    booking = bookings_col.find_one({"booking_code": booking_code})
    if not booking:
        return "Riwayat booking tidak ditemukan.", 404
    if booking.get("user_id") != str(session["user_id"]) and session.get("role") != "admin":
        return "Akses ditolak", 403

    return render_template(
        "pembayaran.html",
        booking=serialize_booking(booking),
        nama_user=session.get("nama", "Traveler"),
    )

@app.route("/api/bookings/<booking_code>", methods=["GET"])
def api_booking_detail(booking_code):
    if "user_id" not in session:
        return jsonify({"message": "Silahkan lakukan login terlebih dahulu"}), 401

    booking = bookings_col.find_one({"booking_code": booking_code})
    if not booking:
        return jsonify({"message": "Riwayat booking tidak ditemukan"}), 404
    if booking.get("user_id") != str(session["user_id"]) and session.get("role") != "admin":
        return jsonify({"message": "Akses ditolak."}), 403

    return jsonify(serialize_booking(booking)), 200

@app.route("/api/bookings/<booking_code>/pay", methods=["POST"])
def api_pay_booking(booking_code):
    if "user_id" not in session:
        return jsonify({"message": "Silahkan lakukan login terlebih dahulu."}), 401

    booking = bookings_col.find_one({"booking_code": booking_code})
    if not booking:
        return jsonify({"message": "Riwayat booking tydak ditemukan."}), 404
    if booking.get("user_id") != str(session["user_id"]):
        return jsonify({"message": "Akes tidak diperkenankan."}), 403

    data = request.get_json(silent=True) or {}
    pay_type = data.get("type")
    if pay_type not in ("lunas", "dp"):
        return jsonify({"message": "Pembayaran tidak valid."}), 400

    status = booking.get("status")
    if status in ("lunas", "sudah_berangkat", "batal"):
        return jsonify({"message": "Booking tercatat sudah dibayar/dibatalkan."}), 400

    total_price = int(booking.get("booking_price", 0))
    payment = booking.get("payment") or {
        "type": None, "amount_paid": 0, "status": "unpaid", "paid_at": None
    }
    history = booking.get("payment_history", [])
    now = datetime.now(timezone.utc)

    if pay_type == "dp":
        if status != "menunggu_pembayaran" or payment.get("status") == "dp":
            return jsonify({"message": "DP tercatat sudah dibayar."}), 400
        amount = total_price * 30 // 100
        payment.update({"amount_paid": amount, "status": "dp", "type": "dp", "paid_at": now})
        history.append({"type": "dp", "amount": amount, "paid_at": now})
        new_status = "dp"
    else:
        if status == "dp":
            amount = total_price - int(payment.get("amount_paid", 0))
            history_type = "pelunasan"
        else:
            amount = total_price
            history_type = "lunas"
        payment.update({"amount_paid": total_price, "status": "paid", "type": "lunas", "paid_at": now})
        history.append({"type": history_type, "amount": amount, "paid_at": now})
        new_status = "lunas"

    bookings_col.update_one(
        {"booking_code": booking_code},
        {"$set": {
            "payment": payment,
            "payment_history": history, 
            "status": new_status,
            "updated_at": now,
        }},
    )

    return jsonify({
        "message": "Pembayaran Berhasil (simulasi).",
        "status": new_status,
        "amount_paid": payment["amount_paid"],
    }), 200

@app.route("/api/bookings/<booking_code>/cancel", methods=["POST"])
def api_cancel_booking(booking_code):
    if "user_id" not in session:
        return jsonify({"message": "Silahkan lakukan login terlebih dahulu."}), 401

    booking = bookings_col.find_one({"booking_code": booking_code})
    if not booking:
        return jsonify({"message": "Riwayat booking tidak ditemukan."}), 404
    if booking.get("user_id") != str(session["user_id"]):
        return jsonify({"message": "Akses ditolak."}), 403
    if booking.get("status") not in ("menunggu_pembayaran", "dp"):
        return jsonify({"message": "Reservasi tidak dapat dibatalkan"}), 400

    now = datetime.now(timezone.utc)
    bookings_col.update_one(
        {"booking_code": booking_code},
        {"$set": {"status": "batal", "updated_at": now}},
    )

    try:
        oid = ObjectId(booking["package_id"])
    except(InvalidId, TypeError):
        oid = None
    if oid:
        packages_col.update_one(
            {"_id": oid, "schedules.id": booking["schedule_id"]},
            {"$inc": {"schedules.$.seats_left": int(booking.get("participant_count", 0))}},
        )
    return jsonify({"message": "Reservasi berhasil dibatalkan."}), 200

if __name__ == "__main__":
    app.run(debug=True, port=5000)
