import os
from datetime import datetime, timedelta, timezone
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
from pymongo import MongoClient
from werkzeug.security import check_password_hash, generate_password_hash
from bson.objectid import ObjectId, InvalidId

load_dotenv()
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv("SECRET_KEY", "kunci_awikwok")
app.permanent_session_lifetime = timedelta(days=7)

client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
db = client[os.getenv("DB_NAME", "gastravelin_db")]
users_col = db["users"]
packages_col = db["packages"]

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
    """ubah dokumen mongodb biar aman buat template, json"""
    if not doc:
        return None

    image_default = doc.get("image", "labuan_bajo.jpg")
    gallery = doc.get("gallery") or ["image_default", "image_default", "image_default"]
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
    try:
        oid = ObjectId(package_id)
    except (InvalidID, TypeError):
        return None
    return package_col.find_one({"_id": oid})
        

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

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))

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
    return render_template("admin.html", nama=session.get("nama"))

@app.route("/packages/<package_id>")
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
    

if __name__ == "__main__":
    app.run(debug=True, port=5000)
