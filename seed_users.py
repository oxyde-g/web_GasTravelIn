import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from pymongo import MongoClient
from werkzeug.security import generate_password_hash

load_dotenv()
client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
db = client[os.getenv("DB_NAME", "gastravelin_db")]
users_col = db["users"]

# existing users preventing duplicates
users_col.create_index("email", unique=True)
users_col.create_index("username", unique=True)

akun_awal = [
    {
        "nama": "Admin",
        "username": "admin",
        "email": "admin@gastravelin.com",
        "password": generate_password_hash("admin123"),
        "role": "admin",
        "created_at": datetime.now(timezone.utc),
    },
    {
        "nama": "Rizky Pratama",
        "username": "Rizky",
        "email": "rizky@email.com",
        "password": generate_password_hash("user123"),
        "role": "user",
        "created_at": datetime.now(timezone.utc),
    },
]

for akun in akun_awal:
    if not users_col.find_one({"email": akun["email"]}):
        users_col.insert_one(akun)
        print(f"Berhasil menambahkan User {akun['username']}, dengan role {akun['role']}")
    else:
        print(f"User {akun['username']} sudah ada")