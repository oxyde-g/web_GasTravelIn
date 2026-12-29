import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
db = client[os.getenv("DB_NAME", "gastravelin_db")]
packages_col = db["packages"]

# paket_awal = [
#     {
#         "title": "Paket Wisata Labuan Bajo",
#         "location": "Labuan Bajo, Nusa Tenggara Timur",
#         "time": "3H2M",
#         "month": "Agustus",
#         "price": 2500000,
#         "seats": 5,
#         "image": "labuan_bajo.jpg",
#         "dest_keywords": "labuan bajo ntt",
#         "description": "Pinisi Labuan Bajo melewati pulau-pulau indah di sekitar Labuan Bajo, termasuk Pulau Komodo, Pulau Rinca, dan Pulau Padar. Nikmati snorkeling di perairan yang jernih dan jelajahi keindahan alam bawah laut.",
#         "is_popular": True,       
#     },
#     {
#         "title": "Ekspedisi Raja Ampat 4H3M",
#         "location": "Waisai, Papua Barat",
#         "duration": "4H3M",
#         "month": "februari",
#         "price": 5890000,
#         "seats": 5,
#         "image": "raja-ampat.jpg",
#         "dest_keywords": "raja ampat waisai papua barat",
#         "description": "Menjelajahi Piaynemo, Telaga Bintang, Wayag, dan snorkeling di spot terumbu karang terbaik dunia.",
#         "is_popular": True,
#     },
#     {
#         "title": "Eksplorasi Nusa Penida 2H1M",
#         "location": "Klungkung, Bali",
#         "duration": "2H1M",
#         "month": "maret",
#         "price": 1350000,
#         "seats": 2,
#         "image": "nusa-penida.jpg",
#         "dest_keywords": "nusa penida klungkung bali",
#         "description": "Kelingking Beach, Angel's Billabong, Broken Beach, dan Crystal Bay termasuk fast boat PP.",
#         "is_popular": True,
#     },
#     {
#         "title": "Bromo Sunrise Tour 2H1M",
#         "location": "Malang, Jawa Timur",
#         "duration": "2H1M",
#         "month": "januari",
#         "price": 950000,
#         "seats": 6,
#         "image": "bromo.jpg",
#         "dest_keywords": "bromo malang jawa timur",
#         "description": "Trip jeep 4x4 melihat sunrise di Penanjakan, Kawah Bromo, dan Pasir Berbisik.",
#         "is_popular": False,
#     },
#     {
#         "title": "Jelajah Budaya Yogyakarta 3H2M",
#         "location": "DI Yogyakarta",
#         "duration": "3H2M",
#         "month": "februari",
#         "price": 1250000,
#         "seats": 4,
#         "image": "bromo.jpg",
#         "dest_keywords": "yogyakarta jogja borobudur",
#         "description": "Kunjungan Candi Borobudur, Prambanan, Malioboro, dan wisata kuliner khas Jogja.",
#         "is_popular": False,
#     },
#     {
#         "title": "Pulau Derawan & Kakaban 4H3M",
#         "location": "Berau, Kaltim",
#         "duration": "4H3M",
#         "month": "maret",
#         "price": 3450000,
#         "seats": 3,
#         "image": "raja-ampat.jpg",
#         "dest_keywords": "derawan kalimantan timur",
#         "description": "Berenang bersama ubur-ubur tidak menyengat di Danau Kakaban dan snorkeling di Maratua.",
#         "is_popular": False,
#     },
#     {
#         "title": "Negeri Atas Awan Dieng 2H1M",
#         "location": "Wonosobo, Jateng",
#         "duration": "2H1M",
#         "month": "januari",
#         "price": 790000,
#         "seats": 7,
#         "image": "bromo.jpg",
#         "dest_keywords": "dieng wonosobo jawa tengah",
#         "description": "Menikmati Bukit Sikunir, Telaga Warna, dan Kompleks Candi Arjuna.",
#         "is_popular": False,
#     },
#     {
#         "title": "Eksotisme Pulau Belitung 3H2M",
#         "location": "Tanjung Pandan, Babel",
#         "duration": "3H2M",
#         "month": "februari",
#         "price": 1890000,
#         "seats": 2,
#         "image": "nusa-penida.jpg",
#         "dest_keywords": "belitung bangka",
#         "description": "Island hopping Pulau Lengkuas, Pantai Tanjung Tinggi, dan wisata Danau Kaolin.",
#         "is_popular": False,
#     },
# ]

# for p in paket_awal:
#     if not packages_col.find_one({"title": p["title"]}):
#         p["created_at"] = datetime.now(timezone.utc)
#         packages_col.insert_one(p)
#         print(f"Berhasil menambahkan Paket Wisata {p['title']}")
#     else:
#         print(f"Paket dengan nama {p['title']} sudah ada")

packages_col.update_one(
    {"title": "Paket Wisata Labuan Bajo"},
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