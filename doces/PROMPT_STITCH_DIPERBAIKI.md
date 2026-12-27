# Review Prompt Stitch + Versi yang Diperbaiki

## Ringkasan review prompt lama

Prompt lama sudah punya bagian yang bagus:

- Project ID dan 7 screen ID disebut jelas.
- Setiap screen sudah dipetakan ke path file yang rapi (`screens/.../Nama.html`).
- Ada link ke dokumentasi CLI Stitch.

Yang **kurang / berisiko**:

1. **Tujuan ambigu** — "Get the 7 selected screens" bisa diartikan "unduh HTML", "screenshot", atau "langsung implementasikan ke aplikasi". Agent bisa saja mulai menulis ulang `templates/` padahal kamu ingin belajar coding manual.
2. **Tidak ada batas izin** — tidak disebutkan file/folder mana yang boleh disentuh, jadi agent bisa menimpa kode yang sudah ada.
3. **Tidak ada perintah CLI eksplisit** — CLI-nya ada di `npx @google/stitch@latest`, dan perintah unduhnya `download screen <screen-id> --project <project-id> --html --output <path>`. Tanpa itu agent harus menebak dari dokumentasi.
4. **Tidak ada instruksi login yang aman** — kalau login butuh browser interaktif atau gagal, agent harus berhenti dan lapor, bukan mengarang hasil. Jangan pernah minta agent mencetak token/API key.
5. **Tidak ada validasi hasil** — tidak ada instruksi mengecek file benar-benar ada, tidak kosong, dan melaporkan screen yang gagal.
6. **Kurang konteks pemakaian** — folder `screens/` itu **referensi desain**, bukan halaman produksi. Brand di Stitch tertulis **NusaTrip**, sedangkan aplikasi kalian memakai **GasTravelIn**. Ini harus ditulis eksplisit.

## Prompt siap pakai (copy-paste)

```text
Ambil 7 screen dari project Stitch saya sebagai REFERENSI DESAIN saja (unduh HTML; tambahkan PNG jika mudah). JANGAN mengubah kode aplikasi di templates/, static/, app.py, atau file proyek lain.

Gunakan CLI resmi: npx @google/stitch@latest

Langkah:
1. Cek status login: npx @google/stitch@latest status
2. Jika belum login, jalankan: npx @google/stitch@latest login
   Jika login butuh browser interaktif dan tidak bisa diselesaikan di environment ini, BERHENTI dan laporkan ke saya. Jangan memakai kredensial lain dan jangan mengarang hasil.
3. Jika ada perintah yang error karena beda versi, cek `npx @google/stitch@latest --help` atau https://stitch.google.com/docs/cli/overview/ , lalu laporkan pesan error aslinya.

Project:
- Title: Indonesian Travel Platform Login
- ID: 4603613964812267671

Unduh screen berikut dengan `npx @google/stitch@latest download screen <screen-id> --project 4603613964812267671 --html --output <path>`:
1. Login — NusaTrip | node_3882317361374791831 | screens/login/Login.html
2. Daftar Akun — NusaTrip | node_4240083052245678218 | screens/register/Register.html
3. Homepage — NusaTrip | node_15186968911413472677 | screens/home/Homepage.html
4. Detail Paket — Open Trip Labuan Bajo 3H2M | node_853916811503122177 | screens/package-detail/PackageDetail.html
5. Data Peserta — Open Trip Labuan Bajo 3H2M | node_2480571106602587070 | screens/booking-participants/BookingParticipants.html
6. Simulasi Pembayaran — TRV-2026-8841 | node_8269372553622229895 | screens/payment/PaymentSimulation.html
7. Admin Dashboard — NusaTrip | node_2759309413701864342 | screens/admin-dashboard/AdminDashboard.html

Aturan:
- Buat folder jika belum ada; simpan HTML apa adanya (jangan ditulis ulang/dirapikan otomatis).
- Jangan menimpa templates/ atau static/.
- Verifikasi setiap file ada dan tidak kosong. Jika ada screen ID yang gagal/tidak ditemukan, cek daftar dengan `npx @google/stitch@latest find screens --project 4603613964812267671`, laporkan screen mana yang gagal, dan jangan membuat file palsu.
- Jangan pernah mencetak API key/token ke output.
- Di akhir, laporkan tabel: nama screen, path file, ukuran file, status berhasil/gagal.
```

> Catatan: nama brand di layar Stitch adalah **NusaTrip**, sedangkan aplikasi kalian memakai **GasTravelIn**. Simpan hasil unduhan di `screens/` sebagai referensi tampilan; saat menulis kode manual, ganti teks brand ke **GasTravelIn** dan ikuti kontrak di `doces/PANDUAN_BELAJAR_MANUAL.md`.
>
> Opsional screenshot (kalau perlu membandingkan tampilan):
> `npx @google/stitch@latest download screen <screen-id> --project 4603613964812267671 --format png --output screens/<folder>/<Nama>.png`
