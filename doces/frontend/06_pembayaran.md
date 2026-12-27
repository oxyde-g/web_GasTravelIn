# Frontend 06 — Simulasi Pembayaran (GasTravelIn)

**Layar Stitch:** Simulasi Pembayaran — TRV-2026-8841 (`screens/payment/PaymentSimulation.html`)  
**Route:** `GET /pembayaran/<booking_code>` (wajib login, hanya pemilik/admin)  
**File:** `templates/payment.html`, `static/css/payment.css`, `static/js/payment.js`  
**Pasangan Backend:** [`../backend/05_booking_dan_pembayaran.md`](../backend/05_booking_dan_pembayaran.md)  
**Kontrak lengkap:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md) bagian 6  
**Ringkasan desain:** [`../DESIGN_STITCH.md`](../DESIGN_STITCH.md) bagian 6

> Dokumen ini sudah disesuaikan dengan desain Stitch. Bedanya dengan file Stitch: brand **NusaTrip → GasTravelIn**, navigasi kanan memakai **akun user seperti homepage** (bukan tulisan Admin Panel), menu `Lacak Reservasi` dihilangkan (fitur ditunda), dan semua data diambil dari MongoDB lewat Jinja/`fetch` (bukan `localStorage`).

## Yang dipelajari
- Menampilkan data booking dari server (Jinja + data-* untuk JS).
- Mengubah tampilan berdasarkan state (`menunggu_pembayaran` / `dp` / `lunas` / `sudah_berangkat` / `batal`).
- Menghitung nominal tampilan: Lunas, DP **30%**, sisa tagihan.
- `fetch` POST + menangani kasus sudah dibayar (`400`) dan akses ditolak (`403`).
- Konfirmasi sebelum aksi penting (bayar / batalkan).
- Membedakan validasi tampilan (UX) vs perhitungan sebenarnya di server.

## 1. Perbedaan Desain Stitch vs Aplikasi

| Bagian | Di Stitch | Di aplikasi GasTravelIn |
| :--- | :--- | :--- |
| Brand | `N` / NusaTrip | `GT` / **GasTravelIn** |
| Navigasi kanan | Link **Admin Panel** | **Akun user** (`.user-pill` + tombol **Keluar**) seperti homepage |
| Menu `Lacak Reservasi` | Ada (aktif) | Dihilangkan (fitur ditunda sesuai panduan) |
| Sumber data | Hardcode + `localStorage` | Variabel Jinja `booking` dari MongoDB |
| Tombol bayar | Link ke halaman sukses statis | `fetch POST /api/bookings/<code>/pay` |
| Cicil / Bayar Sebagian | Input nominal bebas | MVP memakai **DP 30%** (`type: "dp"`); input nominal hanya pelengkap tampilan |
| Batalkan | Link ke Homepage | `confirm()` → `POST /api/bookings/<code>/cancel` |
| Gambar ringkasan | `labuan_bajo_coastline.jpg` | Ambil dari `booking.package_image` atau fallback `labuan_bajo.jpg` |

> Link Admin Panel **tidak ditampilkan** ke user biasa. Kalau nanti ingin tetap ada untuk admin, bungkus dengan `{% if session.get('role') == 'admin' %}`.

## 2. Data dari Server (Jinja)

Route `GET /pembayaran/<booking_code>` merender `payment.html` dengan `booking` (sesuai skema `bookings` di panduan utama):

```text
booking = {
  booking_code, package_id, package_title, package_image,
  schedule_id, schedule_label,
  participants: [{ nama, email, telepon }, ...],
  participant_count, price_per_person, total_price, service_fee,
  status,            # menunggu_pembayaran | dp | lunas | sudah_berangkat | batal
  payment: { type, amount_paid, status, paid_at },
  payment_history: [{ type, amount, paid_at }, ...],
  created_at, updated_at
}
```

Variabel navbar: `nama_user` (kalau backend mengirim `nama`, pakai fallback `{{ nama_user or nama or 'Traveler' }}`).

Nilai turunan yang dihitung di tampilan:
- `amountPaid = booking.payment.amount_paid or 0`
- `sisa = max(0, total_price - amountPaid)`
- `dp = total_price * 30 // 100` (contoh 4.900.000 → 1.470.000)

## 3. Struktur Tampilan (sesuai Stitch)

1. **Navbar sticky** — logo `GT` + **GasTravelIn**, menu `Beranda` (`/dashboard`) dan `Katalog Paket` (`/dashboard#katalog`), kanan **akun user** (`.user-pill` + `.avatar-circle` inisial + nama) dan link **Keluar** (`/logout`).
2. **Top status** — kiri: label `Kode Booking` + kode `TRV-...` (font mono, tabular); kanan: badge status (kuning untuk `menunggu_pembayaran`/`dp`, mint untuk `lunas`, merah untuk `batal`).
3. **Banner deadline** (latar kuning lembut `#fef3c7`, teks `#92400e`) — `Selesaikan pembayaran sebelum <strong>...</strong>` + kotak countdown `01:42:18` (boleh statis dulu, nanti hidup dengan JS).
4. **Layout grid `1.4fr 1fr`**:
   - **Kiri (kartu `Pilih Opsi Pembayaran`)**:
     - Subjudul `Simulasi pembayaran instan tanpa unggah bukti transfer.`
     - **Opsi 1 — Bayar Lunas** (radio `pay_opt=full`, default terpilih): judul + nominal sisa tagihan warna primary; keterangan `Status reservasi langsung menjadi Lunas.`
     - **Opsi 2 — Cicil / Bayar Sebagian** (radio `pay_opt=partial`): keterangan `Sisa tagihan dapat dilunasi sebelum batas waktu.` + input teks `Masukkan nominal, misal Rp 1.500.000` (sesuai Stitch; lihat catatan DP 30% di bawah).
     - Tombol **Konfirmasi Pembayaran Lunas (Rp ...)** lebar penuh warna primary.
     - Tombol **Simulasi Bayar DP 30% (Rp ...) →** lebar penuh, border primary, teks primary.
     - Tombol **Batalkan Reservasi** lebar penuh, border `#e2e8f0`, teks danger.
   - **Kanan (3 kartu bertumpuk)**:
     - **Ringkasan Reservasi**: thumbnail 76×60, nama paket, jadwal, `N Peserta`; baris `Rp harga × N peserta`, `Biaya layanan Rp 0`, `Sudah dibayar Rp ...`, lalu garis pemisah + `Sisa tagihan` besar warna primary.
     - **Daftar Peserta (N Orang)**: daftar bernomor `1. Nama` dengan keterangan kanan `Ketua Rombongan` untuk peserta pertama.
     - **Riwayat Pembayaran**: jika kosong tampil `Belum ada pembayaran tercatat untuk reservasi ini.`; jika ada, tampil tiap transaksi (tipe, nominal, waktu).
5. **Footer gelap** — `© 2026 GasTravelIn` dan `Simulasi Pembayaran`.
6. **Teks simulasi** — `Ini simulasi pembayaran — tidak ada uang sungguhan yang ditransfer.` (boleh di subjudul kartu atau bawah tombol).

### Design token Stitch

| Fungsi | Nilai |
| :--- | :--- |
| Background halaman | `#f8faf9` |
| Surface / card | `#ffffff` |
| Primary / tombol | `#0f766e` (hover `#0d5f59`) |
| Mint / lunas | `#ccfbf1`, teks `#115e59` |
| Kuning / pending | `#fef3c7`, teks `#92400e` |
| Danger / batal | `#dc2626` |
| Teks utama | `#0f172a` |
| Teks muted | `#64748b` |
| Border | `#e2e8f0` |
| Radius | `8px` (card), `6px` (input/tombol) |
| Font | `Plus Jakarta Sans` |

> **Catatan Cicil / Bayar Sebagian:** sesuai kontrak [`PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md) bagian 6, endpoint `pay` hanya menerima `type: "lunas" | "dp"` dan DP selalu **30%**. Jadi tombol DP mengirim `{ "type": "dp" }` tanpa nominal dari input. Kalau nanti mau cicilan bebas, backend harus diubah dulu (simpan `amount` dari request dan validasi `0 < amount <= sisa`).

## 4. Contoh HTML (`templates/payment.html`)

```html
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Pembayaran {{ booking.booking_code }} — GasTravelIn</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='css/payment.css') }}">
</head>
<body>

  <header class="navbar">
    <div class="container nav-inner">
      <a href="/dashboard" class="brand">
        <span class="brand-icon">GT</span>
        <span>GasTravelIn</span>
      </a>

      <nav class="nav-links" aria-label="Navigasi utama">
        <a href="/dashboard">Beranda</a>
        <a href="/dashboard#katalog">Katalog Paket</a>
      </nav>

      <!-- Akun user seperti homepage, BUKAN Admin Panel -->
      <div class="nav-actions">
        <span class="user-pill">
          <span class="avatar-circle">{{ ((nama_user or nama or 'Traveler')[:2])|upper }}</span>
          <span>{{ nama_user or nama or 'Traveler' }}</span>
        </span>
        <a href="/logout" class="link-logout">Keluar</a>
      </div>
    </div>
  </header>

  <main class="container main"
    id="paymentRoot"
    data-booking-code="{{ booking.booking_code }}"
    data-total-price="{{ booking.total_price }}"
    data-amount-paid="{{ booking.payment.amount_paid or 0 }}"
    data-service-fee="{{ booking.service_fee or 0 }}"
    data-status="{{ booking.status }}">

    <section>
      <div class="top-status">
        <div>
          <span class="sub">Kode Booking</span>
          <h1 class="mono tabular">{{ booking.booking_code }}</h1>
        </div>
        <span class="badge badge-{{ booking.status }}">
          {% if booking.status == 'menunggu_pembayaran' %}Menunggu Pembayaran
          {% elif booking.status == 'dp' %}Dibayar DP 30%
          {% elif booking.status == 'lunas' %}Lunas
          {% elif booking.status == 'sudah_berangkat' %}Sudah Berangkat
          {% else %}Dibatalkan{% endif %}
        </span>
      </div>

      {% if booking.status in ['menunggu_pembayaran', 'dp'] %}
      <div class="banner" style="margin-top:14px;">
        <span>Selesaikan pembayaran sebelum <strong>{{ booking.deadline or 'batas waktu yang ditentukan' }}</strong></span>
        <span class="mono tabular countdown" id="countdown">--:--:--</span>
      </div>
      {% endif %}
    </section>

    <div class="layout">
      <section class="card">
        <div>
          <h2 class="card-title">Pilih Opsi Pembayaran</h2>
          <p class="sub">Simulasi pembayaran instan tanpa unggah bukti transfer.</p>
        </div>

        <label class="pay-option selected" id="optFull">
          <input type="radio" name="pay_opt" value="full" checked>
          <div style="flex:1;">
            <div class="row-between">
              <strong>Bayar Lunas</strong>
              <strong class="tabular text-primary" id="fullPrice">Rp {{ "{:,.0f}".format(booking.total_price - (booking.payment.amount_paid or 0))|replace(',', '.') }}</strong>
            </div>
            <div class="sub">Status reservasi langsung menjadi Lunas.</div>
          </div>
        </label>

        <label class="pay-option" id="optPartial">
          <input type="radio" name="pay_opt" value="partial"
            {% if booking.status == 'dp' or booking.status == 'lunas' or booking.status == 'batal' or booking.status == 'sudah_berangkat' %}disabled{% endif %}>
          <div style="flex:1;">
            <strong>Cicil / Bayar Sebagian</strong>
            <div class="sub">Sisa tagihan dapat dilunasi sebelum batas waktu.</div>
            <input type="text" id="partialInput" placeholder="Masukkan nominal, misal Rp 1.500.000" inputmode="numeric">
          </div>
        </label>

        <div class="action-col">
          <button type="button" id="payFullBtn" class="btn-primary"
            {% if booking.status in ['lunas', 'sudah_berangkat', 'batal'] %}disabled{% endif %}>
            Konfirmasi Pembayaran Lunas (Rp {{ "{:,.0f}".format(booking.total_price - (booking.payment.amount_paid or 0))|replace(',', '.') }})
          </button>

          <button type="button" id="payDpBtn" class="btn-outline-primary"
            {% if booking.status != 'menunggu_pembayaran' %}disabled{% endif %}>
            Simulasi Bayar DP 30% (Rp {{ "{:,.0f}".format((booking.total_price * 30 // 100))|replace(',', '.') }}) →
          </button>

          <button type="button" id="cancelBtn" class="btn-danger-ghost"
            {% if booking.status not in ['menunggu_pembayaran', 'dp'] %}disabled{% endif %}>
            Batalkan Reservasi
          </button>
        </div>

        <p id="paymentError" class="form-error" hidden></p>
        <p class="sub">Ini simulasi pembayaran — tidak ada uang sungguhan yang ditransfer.</p>
      </section>

      <aside class="aside-col">
        <div class="card">
          <h2 class="card-title-sm">Ringkasan Reservasi</h2>
          <div class="summary-pkg">
            <img src="{{ url_for('static', filename='img/' ~ (booking.package_image if booking.package_image is defined and booking.package_image else 'labuan_bajo.jpg')) }}" alt="{{ booking.package_title }}">
            <div>
              <strong>{{ booking.package_title }}</strong>
              <div class="sub tabular">{{ booking.schedule_label }}</div>
              <div class="summary-pax tabular">{{ booking.participant_count }} Peserta</div>
            </div>
          </div>

          <div class="row-between">
            <span class="sub tabular">Rp {{ "{:,.0f}".format(booking.price_per_person)|replace(',', '.') }} × {{ booking.participant_count }} peserta</span>
            <strong class="tabular">Rp {{ "{:,.0f}".format(booking.total_price)|replace(',', '.') }}</strong>
          </div>
          <div class="row-between">
            <span class="sub">Biaya layanan</span>
            <strong class="tabular">Rp {{ "{:,.0f}".format(booking.service_fee or 0)|replace(',', '.') }}</strong>
          </div>
          <div class="row-between">
            <span class="sub">Sudah dibayar</span>
            <strong class="tabular" id="paidRow">Rp {{ "{:,.0f}".format(booking.payment.amount_paid or 0)|replace(',', '.') }}</strong>
          </div>
          <div class="row-between total-row">
            <strong>Sisa tagihan</strong>
            <strong class="tabular total-value" id="remainingRow">Rp {{ "{:,.0f}".format(booking.total_price - (booking.payment.amount_paid or 0))|replace(',', '.') }}</strong>
          </div>
        </div>

        <div class="card">
          <h2 class="card-title-sm">Daftar Peserta ({{ booking.participant_count }} Orang)</h2>
          <div class="participant-list">
            {% for p in booking.participants %}
              <div class="row-between">
                <span>{{ loop.index }}. {{ p.nama }}</span>
                {% if loop.first %}
                  <span class="sub">Ketua Rombongan</span>
                {% else %}
                  <span class="sub">Peserta</span>
                {% endif %}
              </div>
            {% else %}
              <div class="sub">Belum ada data peserta.</div>
            {% endfor %}
          </div>
        </div>

        <div class="card">
          <h2 class="card-title-sm">Riwayat Pembayaran</h2>
          {% if booking.payment_history %}
            <div class="history-list">
              {% for h in booking.payment_history %}
                <div class="row-between">
                  <span>
                    <strong>
                      {% if h.type == 'dp' %}DP 30%
                      {% elif h.type == 'pelunasan' %}Pelunasan
                      {% else %}Lunas{% endif %}
                    </strong>
                    <span class="sub tabular">{{ h.paid_at }}</span>
                  </span>
                  <strong class="tabular">Rp {{ "{:,.0f}".format(h.amount)|replace(',', '.') }}</strong>
                </div>
              {% endfor %}
            </div>
          {% else %}
            <div class="sub">Belum ada pembayaran tercatat untuk reservasi ini.</div>
          {% endif %}
        </div>
      </aside>
    </div>
  </main>

  <footer class="footer">
    <div class="container footer-inner">
      <span>© 2026 GasTravelIn</span>
      <span>Simulasi Pembayaran</span>
    </div>
  </footer>

  <script src="{{ url_for('static', filename='js/payment.js') }}"></script>
</body>
</html>
```

## 5. CSS Penting (`static/css/payment.css`)

```css
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
  --bg: #f8faf9;
  --surface: #ffffff;
  --primary: #0f766e;
  --primary-hover: #0d5f59;
  --primary-soft: #ccfbf1;
  --primary-soft-text: #115e59;
  --accent-soft: #fef3c7;
  --accent-text: #92400e;
  --danger: #dc2626;
  --text: #0f172a;
  --text-muted: #64748b;
  --border: #e2e8f0;
  --radius: 8px;
  --radius-sm: 6px;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
  background: var(--bg);
  color: var(--text);
  font-size: 14px;
  line-height: 1.5;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.tabular { font-variant-numeric: tabular-nums; }
.mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
.container { max-width: 1200px; width: 100%; margin: 0 auto; padding: 0 24px; }
.text-primary { color: var(--primary); }

/* Navbar + akun user (sama seperti homepage) */
.navbar { position: sticky; top: 0; z-index: 30; background: var(--surface); border-bottom: 1px solid var(--border); }
.nav-inner { height: 64px; display: flex; align-items: center; justify-content: space-between; gap: 20px; }
.brand { display: inline-flex; align-items: center; gap: 10px; text-decoration: none; color: inherit; font-weight: 700; font-size: 18px; }
.brand-icon {
  width: 34px; height: 34px; border-radius: var(--radius-sm);
  background: var(--primary-soft); border: 1px solid var(--border);
  color: var(--primary); display: inline-flex; align-items: center; justify-content: center; font-weight: 700;
}
.nav-links { display: flex; gap: 24px; }
.nav-links a { text-decoration: none; color: var(--text-muted); font-weight: 600; padding: 18px 0; border-bottom: 2px solid transparent; }
.nav-links a:hover, .nav-links a.active { color: var(--primary); border-bottom-color: var(--primary); }
.nav-actions { display: flex; align-items: center; gap: 12px; }
.user-pill {
  display: inline-flex; align-items: center; gap: 8px; padding: 4px 12px 4px 4px;
  border-radius: 999px; border: 1px solid var(--border); background: var(--surface);
  font-size: 13px; font-weight: 600;
}
.avatar-circle {
  width: 28px; height: 28px; border-radius: 50%; background: var(--primary); color: #fff;
  font-size: 11px; display: inline-flex; align-items: center; justify-content: center;
}
.link-logout { color: var(--text-muted); font-size: 13px; font-weight: 600; text-decoration: none; }
.link-logout:hover { color: var(--primary); }

.main { padding: 28px 0 56px; flex: 1; display: flex; flex-direction: column; gap: 24px; }
.top-status { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; }
h1 { font-size: 24px; font-weight: 700; }
.sub { color: var(--text-muted); font-size: 13px; }

.badge {
  padding: 6px 14px; border-radius: 999px; font-size: 13px; font-weight: 600;
  display: inline-flex; align-items: center;
  background: var(--accent-soft); color: var(--accent-text);
}
.badge-lunas, .badge-sudah_berangkat { background: var(--primary-soft); color: var(--primary-soft-text); }
.badge-batal { background: #fee2e2; color: var(--danger); }

.banner {
  padding: 14px 18px; border-radius: var(--radius-sm); border: 1px solid var(--border);
  background: var(--accent-soft); color: var(--accent-text);
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px;
}
.countdown { background: #fff; padding: 4px 10px; border-radius: 4px; font-weight: 700; color: var(--text); }

.layout { display: grid; grid-template-columns: 1.4fr 1fr; gap: 24px; align-items: start; }
.aside-col { display: flex; flex-direction: column; gap: 18px; }
.card {
  background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 22px; display: flex; flex-direction: column; gap: 16px;
}
.card-title { font-size: 18px; font-weight: 700; }
.card-title-sm { font-size: 16px; font-weight: 700; }

.pay-option {
  display: flex; align-items: flex-start; gap: 12px; padding: 16px;
  border: 1px solid var(--border); border-radius: var(--radius-sm); cursor: pointer;
}
.pay-option.selected { border-color: var(--primary); background: #f0fdfa; }
.pay-option input { accent-color: var(--primary); margin-top: 3px; }
input[type="text"] {
  width: 100%; padding: 9px 12px; border: 1px solid var(--border);
  border-radius: var(--radius-sm); font-family: inherit; font-size: 14px; margin-top: 8px;
}
input[type="text"]:focus { outline: none; border-color: var(--primary); box-shadow: 0 0 0 3px rgba(15, 118, 110, .14); }

.action-col { display: flex; flex-direction: column; gap: 8px; }
.btn-primary, .btn-outline-primary, .btn-danger-ghost {
  display: inline-flex; justify-content: center; align-items: center;
  width: 100%; padding: 11px 16px; border-radius: var(--radius-sm);
  font-family: inherit; font-size: 14px; font-weight: 600; text-decoration: none; cursor: pointer;
}
.btn-primary { border: none; background: var(--primary); color: #fff; }
.btn-primary:hover { background: var(--primary-hover); }
.btn-outline-primary { border: 1px solid var(--primary); background: var(--surface); color: var(--primary); }
.btn-outline-primary:hover { background: #f0fdfa; }
.btn-danger-ghost { border: 1px solid var(--border); background: var(--surface); color: var(--danger); }
.btn-danger-ghost:hover { border-color: var(--danger); }
.btn-primary:disabled, .btn-outline-primary:disabled, .btn-danger-ghost:disabled {
  opacity: .55; cursor: not-allowed; background: var(--surface); color: var(--text-muted); border-color: var(--border);
}

.row-between { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; }
.summary-pkg { display: flex; gap: 12px; padding-bottom: 14px; border-bottom: 1px solid var(--border); }
.summary-pkg img {
  width: 76px; height: 60px; object-fit: cover;
  border-radius: var(--radius-sm); border: 1px solid var(--border);
}
.summary-pax { color: var(--primary); font-weight: 600; font-size: 13px; }
.total-row { padding-top: 12px; border-top: 1px solid var(--border); }
.total-value { font-size: 20px; color: var(--primary); }
.participant-list, .history-list { display: flex; flex-direction: column; gap: 8px; font-size: 13px; }

.form-error {
  color: var(--danger); background: #fee2e2; border: 1px solid #fecaca;
  border-radius: var(--radius-sm); padding: 8px 10px; font-size: 13px; font-weight: 500;
}

.footer { background: #0f172a; color: #fff; padding: 28px 0; font-size: 13px; }
.footer-inner { display: flex; justify-content: space-between; gap: 12px; }

@media (max-width: 900px) {
  .layout { grid-template-columns: 1fr; }
  .nav-links { display: none; }
}
```

## 6. Alur JavaScript (`static/js/payment.js`)

1. Ambil `bookingCode`, `totalPrice`, `amountPaid`, `serviceFee`, `status` dari `data-*` pada `#paymentRoot`.
2. Hitung nominal tampilan:
   - `remaining = Math.max(0, totalPrice - amountPaid)`
   - `dp = Math.floor(totalPrice * 0.30)` (contoh 4.900.000 → 1.470.000)
   - format rupiah: `'Rp ' + angka.toLocaleString('id-ID')`.
3. Radio `input[name="pay_opt"]` berubah → pindahkan class `.selected` ke label `.pay-option` yang dipilih.
4. Tombol **Konfirmasi Pembayaran Lunas** → `POST /api/bookings/<code>/pay` body `{ "type": "lunas" }`.
5. Tombol **Simulasi Bayar DP 30%** → `POST /api/bookings/<code>/pay` body `{ "type": "dp" }`. (Input nominal di opsi Cicil tidak dikirim karena backend MVP memakai DP 30% tetap.)
6. Link **Batalkan Reservasi** → `confirm(...)` → `POST /api/bookings/<code>/cancel`.
7. Saat request: disable semua tombol; kalau `response.ok` → tampilkan pesan sukses lalu `window.location.reload()` supaya data dari server tampil; kalau gagal → tampilkan `data.message` di `#paymentError`.
8. Kalau status `dp`: tombol DP nonaktif dan tombol Lunas berarti pelunasan sisa tagihan (tetap kirim `{ "type": "lunas" }`).
9. Kalau status `lunas`, `sudah_berangkat`, atau `batal`: semua tombol aksi nonaktif.

Contoh inti JS:

```js
(function () {
  const root = document.getElementById('paymentRoot');
  if (!root) return;

  const bookingCode = root.dataset.bookingCode;
  const totalPrice = Number(root.dataset.totalPrice) || 0;
  const amountPaid = Number(root.dataset.amountPaid) || 0;
  const remaining = Math.max(0, totalPrice - amountPaid);
  const dpAmount = Math.floor(totalPrice * 30 / 100);

  const payOptions = document.querySelectorAll('.pay-option');
  const radios = document.querySelectorAll('input[name="pay_opt"]');
  const payFullBtn = document.getElementById('payFullBtn');
  const payDpBtn = document.getElementById('payDpBtn');
  const cancelBtn = document.getElementById('cancelBtn');
  const errorEl = document.getElementById('paymentError');
  const actionButtons = [payFullBtn, payDpBtn, cancelBtn].filter(Boolean);

  function formatRp(num) {
    return 'Rp ' + Number(num || 0).toLocaleString('id-ID');
  }

  function showError(message) {
    if (!errorEl) return;
    errorEl.textContent = message;
    errorEl.hidden = false;
  }

  function setLoading(isLoading) {
    actionButtons.forEach((btn) => {
      if (isLoading) btn.dataset.wasDisabled = btn.disabled ? '1' : '';
      btn.disabled = isLoading || btn.dataset.wasDisabled === '1';
    });
  }

  radios.forEach((radio) => {
    radio.addEventListener('change', () => {
      payOptions.forEach((opt) => opt.classList.remove('selected'));
      const label = radio.closest('.pay-option');
      if (label) label.classList.add('selected');
      if (errorEl) errorEl.hidden = true;
    });
  });

  async function postJson(url, body) {
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: body ? JSON.stringify(body) : undefined,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.message || 'Permintaan gagal.');
    return data;
  }

  async function pay(type) {
    if (!bookingCode) return;
    if (errorEl) errorEl.hidden = true;
    setLoading(true);
    try {
      await postJson('/api/bookings/' + encodeURIComponent(bookingCode) + '/pay', { type });
      window.location.reload();
    } catch (err) {
      showError(err.message);
      setLoading(false);
    }
  }

  if (payFullBtn) {
    payFullBtn.addEventListener('click', () => {
      const label = remaining > 0 ? 'Melunasi sisa tagihan ' + formatRp(remaining) + '?' : 'Konfirmasi pembayaran?';
      if (confirm(label)) pay('lunas');
    });
  }

  if (payDpBtn) {
    payDpBtn.addEventListener('click', () => {
      if (confirm('Bayar DP 30% sebesar ' + formatRp(dpAmount) + '?')) pay('dp');
    });
  }

  if (cancelBtn) {
    cancelBtn.addEventListener('click', async () => {
      if (!bookingCode) return;
      if (!confirm('Batalkan reservasi ' + bookingCode + '?')) return;
      if (errorEl) errorEl.hidden = true;
      setLoading(true);
      try {
        await postJson('/api/bookings/' + encodeURIComponent(bookingCode) + '/cancel');
        window.location.reload();
      } catch (err) {
        showError(err.message);
        setLoading(false);
      }
    });
  }
})();
```

## 7. Checklist Pengujian

- [ ] Halaman hanya bisa dibuka setelah login; user lain yang membuka kode booking orang lain ditolak `403`.
- [ ] Navbar menampilkan **GasTravelIn**, menu Beranda/Katalog Paket, dan **akun user seperti homepage** (bukan tulisan Admin Panel) + tombol Keluar.
- [ ] Kode booking, badge status, dan banner deadline tampil sesuai data dari server.
- [ ] Ringkasan menampilkan paket, jadwal, jumlah peserta, `Rp harga × peserta`, biaya layanan Rp 0, sudah dibayar, dan sisa tagihan yang benar.
- [ ] Daftar peserta menampilkan nomor + nama; peserta pertama berlabel **Ketua Rombongan**.
- [ ] Nominal Lunas dan DP **30%** tampil benar (4.900.000 → 1.470.000).
- [ ] Klik radio opsi pembayaran → border & background mint pindah ke opsi tersebut.
- [ ] Bayar Lunas → status berubah jadi `lunas`, `payment.amount_paid = total_price`, riwayat bertambah, tombol nonaktif.
- [ ] Bayar DP → status `dp`, `payment.amount_paid` = 30% total, riwayat bertambah, opsi DP nonaktif.
- [ ] Setelah DP, tombol Lunas melunasi sisa → status `lunas`, `amount_paid = total_price`, riwayat mencatat `pelunasan`.
- [ ] Bayar lagi setelah lunas → ditolak `400` dengan pesan jelas.
- [ ] Batalkan Reservasi → status `batal` dan kursi jadwal kembali; konfirmasi muncul sebelum request.
- [ ] Riwayat kosong menampilkan teks `Belum ada pembayaran tercatat untuk reservasi ini.`
- [ ] Tampilan rapi di HP (layout 1 kolom, nav-links disembunyikan).
