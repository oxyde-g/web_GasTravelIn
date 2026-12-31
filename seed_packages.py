import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
db = client[os.getenv("DB_NAME", "gastravelin_db")]
packages_col = db["packages"]


def buat_jadwal(daftar):
    """Ubah tuple (id, label, kapasitas) menjadi dokumen schedule."""
    return [
        {
            "id": schedule_id,
            "label": label,
            "seats_total": kapasitas,
            "seats_left": kapasitas,
        }
        for schedule_id, label, kapasitas in daftar
    ]


# Semua gambar di bawah ini harus ada di static/img/.
paket_awal = [
    {
        "title": "Paket Wisata Labuan Bajo",
        "location": "Labuan Bajo, Nusa Tenggara Timur",
        "duration": "3H2M",
        "duration_label": "3 Hari 2 Malam",
        "month": "Agustus",
        "price": 2500000,
        "seats": 5,
        "image": "labuan_bajo.jpg",
        "gallery": ["labuan_bajo.jpg", "nusa_penida.jpg", "bromo.jpg"],
        "dest_keywords": "labuan bajo ntt",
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
        "schedules": buat_jadwal([
            ("sch-lbj-2026-1210", "10 Des – 12 Des 2026", 3),
            ("sch-lbj-2026-1224", "24 Des – 26 Des 2026", 6),
        ]),
        "is_popular": True,
    },
    {
        "title": "Ekspedisi Raja Ampat 4H3M",
        "location": "Waisai, Papua Barat",
        "duration": "4H3M",
        "duration_label": "4 Hari 3 Malam",
        "month": "februari",
        "price": 5890000,
        "seats": 5,
        "image": "raja_ampat.jpg",
        "gallery": ["raja_ampat.jpg", "labuan_bajo.jpg", "nusa_penida.jpg"],
        "dest_keywords": "raja ampat waisai papua barat",
        "description": "Menjelajahi Piaynemo, Telaga Bintang, Wayag, dan snorkeling di spot terumbu karang terbaik dunia.",
        "schedules": buat_jadwal([
            ("sch-ra-2027-0110", "10 Jan – 13 Jan 2027", 4),
            ("sch-ra-2027-0221", "21 Feb – 24 Feb 2027", 5),
        ]),
        "is_popular": True,
    },
    {
        "title": "Eksplorasi Nusa Penida 2H1M",
        "location": "Klungkung, Bali",
        "duration": "2H1M",
        "duration_label": "2 Hari 1 Malam",
        "month": "maret",
        "price": 1350000,
        "seats": 2,
        "image": "nusa_penida.jpg",
        "gallery": ["nusa_penida.jpg", "labuan_bajo.jpg", "bromo.jpg"],
        "dest_keywords": "nusa penida klungkung bali",
        "description": "Kelingking Beach, Angel's Billabong, Broken Beach, dan Crystal Bay termasuk fast boat PP.",
        "schedules": buat_jadwal([
            ("sch-np-2027-0115", "15 Jan – 16 Jan 2027", 2),
            ("sch-np-2027-0205", "5 Feb – 6 Feb 2027", 2),
        ]),
        "is_popular": True,
    },
    {
        "title": "Bromo Sunrise Tour 2H1M",
        "location": "Malang, Jawa Timur",
        "duration": "2H1M",
        "duration_label": "2 Hari 1 Malam",
        "month": "januari",
        "price": 950000,
        "seats": 6,
        "image": "bromo.jpg",
        "gallery": ["bromo.jpg", "labuan_bajo.jpg", "nusa_penida.jpg"],
        "dest_keywords": "bromo malang jawa timur",
        "description": "Trip jeep 4x4 melihat sunrise di Penanjakan, Kawah Bromo, dan Pasir Berbisik.",
        "schedules": buat_jadwal([
            ("sch-bromo-2027-0112", "12 Jan – 13 Jan 2027", 6),
            ("sch-bromo-2027-0126", "26 Jan – 27 Jan 2027", 6),
        ]),
        "is_popular": False,
    },
    {
        "title": "Jelajah Budaya Yogyakarta 3H2M",
        "location": "DI Yogyakarta",
        "duration": "3H2M",
        "duration_label": "3 Hari 2 Malam",
        "month": "februari",
        "price": 1250000,
        "seats": 4,
        "image": "bromo.jpg",
        "gallery": ["bromo.jpg", "nusa_penida.jpg", "labuan_bajo.jpg"],
        "dest_keywords": "yogyakarta jogja borobudur",
        "description": "Kunjungan Candi Borobudur, Prambanan, Malioboro, dan wisata kuliner khas Jogja.",
        "schedules": buat_jadwal([
            ("sch-jogja-2027-0118", "18 Jan – 20 Jan 2027", 4),
            ("sch-jogja-2027-0208", "8 Feb – 10 Feb 2027", 4),
        ]),
        "is_popular": False,
    },
    {
        "title": "Pulau Derawan & Kakaban 4H3M",
        "location": "Berau, Kaltim",
        "duration": "4H3M",
        "duration_label": "4 Hari 3 Malam",
        "month": "maret",
        "price": 3450000,
        "seats": 3,
        "image": "raja_ampat.jpg",
        "gallery": ["raja_ampat.jpg", "labuan_bajo.jpg", "nusa_penida.jpg"],
        "dest_keywords": "derawan kalimantan timur",
        "description": "Berenang bersama ubur-ubur tidak menyengat di Danau Kakaban dan snorkeling di Maratua.",
        "schedules": buat_jadwal([
            ("sch-drw-2027-0114", "14 Jan – 17 Jan 2027", 3),
            ("sch-drw-2027-0225", "25 Feb – 28 Feb 2027", 3),
        ]),
        "is_popular": False,
    },
    {
        "title": "Negeri Atas Awan Dieng 2H1M",
        "location": "Wonosobo, Jateng",
        "duration": "2H1M",
        "duration_label": "2 Hari 1 Malam",
        "month": "januari",
        "price": 790000,
        "seats": 7,
        "image": "bromo.jpg",
        "gallery": ["bromo.jpg", "labuan_bajo.jpg", "raja_ampat.jpg"],
        "dest_keywords": "dieng wonosobo jawa tengah",
        "description": "Menikmati Bukit Sikunir, Telaga Warna, dan Kompleks Candi Arjuna.",
        "schedules": buat_jadwal([
            ("sch-dieng-2027-0117", "17 Jan – 18 Jan 2027", 7),
            ("sch-dieng-2027-0207", "7 Feb – 8 Feb 2027", 7),
        ]),
        "is_popular": False,
    },
    {
        "title": "Eksotisme Pulau Belitung 3H2M",
        "location": "Tanjung Pandan, Babel",
        "duration": "3H2M",
        "duration_label": "3 Hari 2 Malam",
        "month": "februari",
        "price": 1890000,
        "seats": 2,
        "image": "nusa_penida.jpg",
        "gallery": ["nusa_penida.jpg", "labuan_bajo.jpg", "bromo.jpg"],
        "dest_keywords": "belitung bangka",
        "description": "Island hopping Pulau Lengkuas, Pantai Tanjung Tinggi, dan wisata Danau Kaolin.",
        "schedules": buat_jadwal([
            ("sch-blit-2027-0113", "13 Jan – 15 Jan 2027", 4),
            ("sch-blit-2027-0210", "10 Feb – 12 Feb 2027", 5),
        ]),
        "is_popular": False,
    },
]


def gabung_jadwal_lama(jadwal_lama, jadwal_seed):
    """Pertahankan seats_left lama, lengkapi seats_total dari seed kalau belum ada."""
    kapasitas_seed = {s["id"]: s["seats_total"] for s in jadwal_seed}
    hasil = []
    for item in jadwal_lama:
        s = dict(item)
        if "seats_total" not in s:
            s["seats_total"] = kapasitas_seed.get(
                s.get("id"), int(s.get("seats_left", 0))
            )
        hasil.append(s)
    return hasil


def seed():
    now = datetime.now(timezone.utc)

    for paket in paket_awal:
        lama = packages_col.find_one({"title": paket["title"]})

        if lama is None:
            baru = dict(paket)
            baru["is_deleted"] = False
            baru["deleted_at"] = None
            baru["created_at"] = now
            baru["updated_at"] = now
            packages_col.insert_one(baru)
            print(f"[tambah] {paket['title']}")
            continue

        if lama.get("is_deleted") is True:
            print(f"[lewati] {paket['title']} (sudah di-soft-delete)")
            continue

        perubahan = {
            key: value
            for key, value in paket.items()
            if key != "schedules"
        }
        perubahan["updated_at"] = now
        perubahan.setdefault("is_deleted", False)
        perubahan.setdefault("deleted_at", None)

        jadwal_lama = lama.get("schedules") or []
        if jadwal_lama:
            perubahan["schedules"] = gabung_jadwal_lama(jadwal_lama, paket["schedules"])
        else:
            perubahan["schedules"] = paket["schedules"]

        packages_col.update_one({"_id": lama["_id"]}, {"$set": perubahan})
        print(f"[update] {paket['title']} ({len(perubahan['schedules'])} jadwal)")


if __name__ == "__main__":
    seed()
    print("Seed paket selesai.")
