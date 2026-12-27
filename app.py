import os
from datetime import timedelta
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

load_dotenv()
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv("SECRET_KEY", "kunci_awikwok")
app.permanent_session_lifetime = timedelta(days=7)

client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
db = client[os.getenv("DB_NAME", "gastravelin_db")]
users_col = db["users"]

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

@app.route("/dashboard")
def user_dashboard():
    if "user_id" not in session or session.get("role") != "user":
        return redirect(url_for("login_page"))
    return render_template("homepage.html", nama=session.get("nama"))

@app.route("/admin/dashboard")
def admin_dashboard():
    if "user_id" not in session:
        return redirect(url_for("login_page"))
    if session.get("role") != "admin":
        return redirect(url_for("user_dashboard"))
    return render_template("admin.html", nama=session.get("nama"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))

if __name__ == "__main__":
    app.run(debug=True, port=5000)
