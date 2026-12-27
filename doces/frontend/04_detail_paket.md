# Frontend 04 — Detail Paket Wisata (GasTravelIn)

**Layar Stitch:** Detail Paket — Open Trip Labuan Bajo 3H2M (`screens/package-detail/PackageDetail.html`)  
**Route:** `GET /paket/<package_id>` (wajib login)  
**File:** `templates/detail_paket.html`, `static/css/detail_paket.css`, `static/js/detail_paket.js`  
**Pasangan Backend:** [`../backend/04_detail_paket.md`](../backend/04_detail_paket.md)  
**Kontrak lengkap:** [`../PANDUAN_BELAJAR_MANUAL.md`](../PANDUAN_BELAJAR_MANUAL.md) bagian 5  
**Ringkasan desain:** [`../DESIGN_STITCH.md`](../DESIGN_STITCH.md) bagian 4

> Dokumen ini sudah disesuaikan dengan desain Stitch. Bedanya dengan file Stitch: brand **NusaTrip → GasTravelIn**, navigasi kanan memakai **akun user seperti homepage** (bukan tulisan Admin Panel), harga/jadwal diambil dari MongoDB lewat Jinja, dan tombol **Pesan Sekarang** diarahkan ke route Flask `/booking/...` (bukan `localStorage`).

## Yang dipelajari
- Menampilkan data paket + jadwal dari variabel Jinja `pkg`.
- Layout galeri asimetris dan grid 2 kolom dengan sidebar sticky.
- Menangani pilihan jadwal dengan radio + class `.selected`.
- Mengarahkan user ke halaman Data Peserta dengan query `schedule_id`.
- Menjaga tampilan tetap konsisten dengan header homepage dan tetap responsif di HP.

## 1. Perbedaan Desain Stitch vs Aplikasi

| Bagian | Di Stitch | Di aplikasi GasTravelIn |
| :--- | :--- | :--- |
| Brand | `N` / NusaTrip | `GT` / **GasTravelIn** |
| Navigasi kanan | Link **Admin Panel** | **Akun user** (`.user-pill` + tombol **Keluar**) seperti homepage |
| Menu `Lacak Reservasi` | Ada | Dihilangkan (fitur ditunda sesuai panduan) |
| Foto galeri | `labuan_bajo_coastline.jpg`, dll. | Hanya file di `static/img/`: `labuan_bajo.jpg`, `raja_ampat.jpg`, `nusa_penida.jpg`, `bromo.jpg` |
| Harga & jadwal | Hardcode | Dari `pkg.price`, `pkg.schedules` (MongoDB) |
| Tombol Pesan Sekarang | Simpan ke `localStorage` | `window.location.href = '/booking/<packageId>?schedule_id=...'` |

> Link Admin Panel **tidak ditampilkan** ke user biasa. Kalau nanti ingin tetap ada untuk admin, bungkus dengan `{% if session.get('role') == 'admin' %}` — jangan tampilkan tanpa syarat.

## 2. Data dari Server (Jinja)

Route backend mengirim `pkg` (hasil `serialize_package_detail`) dan `nama_user`:

```text
pkg = {
  id, title, location, duration, duration_label, price, seats,
  image, gallery: [img1, img2, img3],
  description,
  highlights: ["...", "..."],
  itinerary: [{ day: 1, title: "...", desc: "..." }, ...],
  schedules: [{ id, label, seats_left }, ...],
  is_popular
}
```

Kalau backend mengirim nama variabel user dengan nama lain (misalnya `nama`), samakan saat memanggil `render_template` atau pakai fallback `{{ nama_user or nama or 'Traveler' }}`.

## 3. Struktur Tampilan (sesuai Stitch)

1. **Navbar sticky** — logo kiri (`GT` + GasTravelIn), menu tengah (`Beranda`, `Katalog Paket` aktif), kanan **akun user** (`.user-pill` berisi avatar inisial + nama) dan link **Keluar** ke `/logout`.
2. **Breadcrumb** — `Beranda / Katalog Paket / {{ pkg.title }}`.
3. **Galeri asimetris** — kolom kiri `2fr` berisi 1 foto besar (tinggi 380px); kolom kanan `1fr` berisi 2 foto kecil bertumpuk (masing-masing 184px), radius 8px, border `#e2e8f0`.
4. **Grid konten `1.8fr 1fr`**:
   - **Kiri**:
     - Badge lokasi (mint) + badge durasi (outline).
     - Judul `h1` 28px + deskripsi (`pkg.description`).
     - **Highlight Perjalanan** — grid 2×2 kartu dengan tanda `✓`.
     - **Itinerary** — kartu per hari: header tebal (`Hari 1: ...`) dan body deskripsi dengan border atas.
   - **Kanan**:
     - Kartu **booking** `position: sticky; top: 84px`.
     - Label `Mulai dari`, harga besar 24px `Rp ... / orang`, garis pemisah.
     - Judul **Pilih Jadwal Keberangkatan** + radio card per jadwal dari `pkg.schedules`.
     - Jadwal penuh (`seats_left <= 0`) → radio `disabled` + teks `Kursi penuh`; jadwal tersedia → `Sisa N kursi`.
     - Tombol **Pesan Sekarang** lebar penuh warna primary.
     - Elemen feedback error (tersembunyi) kalau belum pilih jadwal.
5. **Footer gelap** — `© 2026 GasTravelIn` dan `Paket Wisata Nusantara`.

### Design token Stitch

| Fungsi | Nilai |
| :--- | :--- |
| Background halaman | `#f8faf9` |
| Surface / card | `#ffffff` |
| Primary / tombol | `#0f766e` (hover `#0d5f59`) |
| Mint badge / highlight | `#ccfbf1`, teks `#115e59` |
| Teks utama | `#0f172a` |
| Teks muted | `#64748b` |
| Border | `#e2e8f0` |
| Danger | `#dc2626` |
| Radius | `8px` (card), `6px` (input/tombol) |
| Font | `Plus Jakarta Sans` |

## 4. Contoh HTML (`templates/detail_paket.html`)

```html
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{ pkg.title }} — GasTravelIn</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='css/detail_paket.css') }}">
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
        <a href="/dashboard#katalog" class="active">Katalog Paket</a>
      </nav>

      <!-- Akun user seperti homepage, BUKAN tulisan Admin Panel -->
      <div class="nav-actions">
        <span class="user-pill">
          <span class="avatar-circle">{{ ((nama_user or nama or 'Traveler')[:2])|upper }}</span>
          <span>{{ nama_user or nama or 'Traveler' }}</span>
        </span>
        <a href="/logout" class="link-logout">Keluar</a>
      </div>
    </div>
  </header>

  <main class="container main">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <a href="/dashboard">Beranda</a> /
      <a href="/dashboard#katalog">Katalog Paket</a> /
      <strong>{{ pkg.title }}</strong>
    </nav>

    <section class="gallery">
      <img class="gallery-main"
        src="{{ url_for('static', filename='img/' ~ (pkg.gallery[0] if pkg.gallery else pkg.image)) }}"
        alt="{{ pkg.title }}">
      <div class="gallery-side">
        <img src="{{ url_for('static', filename='img/' ~ (pkg.gallery[1] if pkg.gallery and pkg.gallery|length > 1 else pkg.image)) }}" alt="Destinasi {{ pkg.title }}">
        <img src="{{ url_for('static', filename='img/' ~ (pkg.gallery[2] if pkg.gallery and pkg.gallery|length > 2 else pkg.image)) }}" alt="Destinasi {{ pkg.title }}">
      </div>
    </section>

    <div class="layout">
      <div class="stack">
        <header class="detail-head">
          <div class="tags">
            <span class="tag">{{ pkg.location }}</span>
            <span class="tag tag-outline">{{ pkg.duration_label or pkg.duration }}</span>
          </div>
          <h1>{{ pkg.title }}</h1>
          <p class="detail-desc">{{ pkg.description }}</p>
        </header>

        <section>
          <h2>Highlight Perjalanan</h2>
          <div class="highlight-grid">
            {% if pkg.highlights %}
              {% for item in pkg.highlights %}
                <div class="highlight-item">✓ {{ item }}</div>
              {% endfor %}
            {% else %}
              <div class="highlight-item">✓ Itinerary terkurasi selama perjalanan</div>
              <div class="highlight-item">✓ Pemandu lokal berpengalaman</div>
              <div class="highlight-item">✓ Harga transparan tanpa biaya tersembunyi</div>
              <div class="highlight-item">✓ Jadwal keberangkatan pasti</div>
            {% endif %}
          </div>
        </section>

        <section>
          <h2>Itinerary</h2>
          {% if pkg.itinerary %}
            {% for day in pkg.itinerary %}
              <div class="acc-item">
                <div class="acc-head">Hari {{ day.day }}: {{ day.title }}</div>
                <div class="acc-body">{{ day.desc }}</div>
              </div>
            {% endfor %}
          {% else %}
            <div class="acc-item">
              <div class="acc-head">Itinerary menyesuaikan jadwal keberangkatan</div>
              <div class="acc-body">Detail perjalanan akan diinformasikan oleh pemandu sebelum keberangkatan.</div>
            </div>
          {% endif %}
        </section>
      </div>

      <aside class="card booking-card" id="bookingCard" data-package-id="{{ pkg.id }}">
        <div class="price-block">
          <div class="price-label">Mulai dari</div>
          <span class="price-big tabular">Rp {{ "{:,.0f}".format(pkg.price)|replace(',', '.') }}</span>
          <span class="price-unit">/ orang</span>
        </div>

        <div>
          <div class="schedule-title">Pilih Jadwal Keberangkatan</div>
          <div id="scheduleList">
            {% if pkg.schedules %}
              {% for sch in pkg.schedules %}
                <label class="schedule-option{% if loop.first and sch.seats_left > 0 %} selected{% endif %}">
                  <input
                    type="radio"
                    name="schedule"
                    value="{{ sch.id }}"
                    data-seats="{{ sch.seats_left }}"
                    {% if loop.first and sch.seats_left > 0 %}checked{% endif %}
                    {% if sch.seats_left <= 0 %}disabled{% endif %}
                  >
                  <div>
                    <strong class="tabular">{{ sch.label }}</strong>
                    <div class="schedule-seats">
                      {% if sch.seats_left > 0 %}Sisa {{ sch.seats_left }} kursi{% else %}Kursi penuh{% endif %}
                    </div>
                  </div>
                </label>
              {% endfor %}
            {% else %}
              <p class="schedule-seats">Belum ada jadwal keberangkatan tersedia.</p>
            {% endif %}
          </div>
        </div>

        <button type="button" id="bookBtn" class="btn-primary">Pesan Sekarang</button>
        <p id="bookingFeedback" class="feedback" hidden></p>
      </aside>
    </div>
  </main>

  <footer class="footer">
    <div class="container footer-inner">
      <span>© 2026 GasTravelIn</span>
      <span>Paket Wisata Nusantara</span>
    </div>
  </footer>

  <script src="{{ url_for('static', filename='js/detail_paket.js') }}"></script>
</body>
</html>
```

## 5. CSS Penting (`static/css/detail_paket.css`)

Gunakan token Stitch. Bagian inti yang wajib ada:

```css
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
  --bg: #f8faf9;
  --surface: #ffffff;
  --primary: #0f766e;
  --primary-hover: #0d5f59;
  --primary-soft: #ccfbf1;
  --primary-soft-text: #115e59;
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
.container { max-width: 1200px; width: 100%; margin: 0 auto; padding: 0 24px; }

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
.nav-links a {
  text-decoration: none; color: var(--text-muted); font-weight: 600;
  padding: 18px 0; border-bottom: 2px solid transparent;
}
.nav-links a:hover, .nav-links a.active { color: var(--primary); border-bottom-color: var(--primary); }
.nav-actions { display: flex; align-items: center; gap: 12px; }
.user-pill {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 4px 12px 4px 4px; border-radius: 999px;
  border: 1px solid var(--border); background: var(--surface);
  font-size: 13px; font-weight: 600;
}
.avatar-circle {
  width: 28px; height: 28px; border-radius: 50%;
  background: var(--primary); color: #fff; font-size: 11px;
  display: inline-flex; align-items: center; justify-content: center;
}
.link-logout { color: var(--text-muted); font-size: 13px; font-weight: 600; text-decoration: none; }
.link-logout:hover { color: var(--primary); }

/* Konten */
.main { padding: 28px 0 56px; flex: 1; }
.breadcrumb { display: flex; flex-wrap: wrap; gap: 8px; font-size: 13px; color: var(--text-muted); margin-bottom: 20px; }
.breadcrumb a { color: var(--text-muted); text-decoration: none; }
.breadcrumb strong { color: var(--text); }

.gallery { display: grid; grid-template-columns: 2fr 1fr; gap: 12px; margin-bottom: 32px; }
.gallery img { width: 100%; object-fit: cover; border-radius: var(--radius); border: 1px solid var(--border); display: block; }
.gallery-main { height: 380px; }
.gallery-side { display: grid; gap: 12px; }
.gallery-side img { height: 184px; }

.layout { display: grid; grid-template-columns: 1.8fr 1fr; gap: 28px; align-items: start; }
.stack { display: flex; flex-direction: column; gap: 24px; }
.card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 20px; }

.tags { display: flex; gap: 8px; margin-bottom: 10px; }
.tag { padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; background: var(--primary-soft); color: var(--primary-soft-text); }
.tag-outline { background: var(--surface); border: 1px solid var(--border); color: var(--text-muted); }
h1 { font-size: 28px; font-weight: 700; margin-bottom: 8px; }
h2 { font-size: 18px; font-weight: 700; margin-bottom: 12px; }
.detail-desc { color: var(--text-muted); }

.highlight-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.highlight-item { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 14px; font-size: 13px; }

.acc-item { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-sm); overflow: hidden; margin-bottom: 10px; }
.acc-head { padding: 14px 16px; font-size: 14px; font-weight: 700; }
.acc-body { padding: 12px 16px 14px; border-top: 1px solid var(--border); color: var(--text-muted); font-size: 13px; }

/* Kartu booking sticky */
.booking-card { position: sticky; top: 84px; display: flex; flex-direction: column; gap: 16px; }
.price-block { padding-bottom: 14px; border-bottom: 1px solid var(--border); }
.price-label { font-size: 12px; color: var(--text-muted); }
.price-big { font-size: 24px; font-weight: 700; }
.price-unit { color: var(--text-muted); }
.schedule-title { font-weight: 700; margin-bottom: 10px; }
.schedule-option {
  display: flex; align-items: center; gap: 10px; padding: 12px;
  border: 1px solid var(--border); border-radius: var(--radius-sm);
  margin-bottom: 8px; cursor: pointer;
}
.schedule-option.selected { border-color: var(--primary); background: #f0fdfa; }
.schedule-option input { accent-color: var(--primary); }
.schedule-seats { font-size: 12px; color: var(--text-muted); }

.btn-primary {
  display: inline-flex; justify-content: center; align-items: center;
  width: 100%; padding: 11px 16px; border: none; border-radius: var(--radius-sm);
  background: var(--primary); color: #fff; font-family: inherit;
  font-size: 14px; font-weight: 600; text-decoration: none; cursor: pointer;
}
.btn-primary:hover { background: var(--primary-hover); }
.btn-primary:disabled { opacity: .6; cursor: not-allowed; }
.feedback { color: #dc2626; font-size: 13px; }

.footer { background: #0f172a; color: #fff; padding: 28px 0; font-size: 13px; }
.footer-inner { display: flex; justify-content: space-between; gap: 12px; }

@media (max-width: 900px) {
  .gallery, .layout, .highlight-grid { grid-template-columns: 1fr; }
  .gallery-main { height: 240px; }
  .gallery-side img { height: 140px; }
  .booking-card { position: static; }
  .nav-links { display: none; }
}
```

## 6. JavaScript (`static/js/detail_paket.js`)

Alur:
1. Saat radio jadwal berubah → hapus `.selected` dari semua `.schedule-option`, lalu tambah ke label radio yang dipilih.
2. Kalau belum ada radio terpilih tetapi ada jadwal tersedia, pilih otomatis jadwal tersedia pertama (supaya jadwal pertama yang penuh tidak membuat tombol error).
3. Saat **Pesan Sekarang** diklik:
   - Ambil radio `input[name="schedule"]:checked`.
   - Kalau tidak ada → tampilkan pesan di `#bookingFeedback`.
   - Ambil `bookingCard.dataset.packageId` dan nilai radio (`schedule_id`).
   - Redirect ke `/booking/<packageId>?schedule_id=<scheduleId>` dengan `encodeURIComponent`.

```js
(function () {
  const bookingCard = document.getElementById('bookingCard');
  const options = document.querySelectorAll('.schedule-option');
  const radios = document.querySelectorAll('input[name="schedule"]');
  const bookBtn = document.getElementById('bookBtn');
  const feedback = document.getElementById('bookingFeedback');

  function markSelected(radio) {
    options.forEach((opt) => opt.classList.remove('selected'));
    const label = radio.closest('.schedule-option');
    if (label) label.classList.add('selected');
  }

  radios.forEach((radio) => {
    radio.addEventListener('change', () => {
      if (feedback) feedback.hidden = true;
      markSelected(radio);
    });
  });

  let checked = document.querySelector('input[name="schedule"]:checked');
  if (!checked) {
    const firstAvailable = document.querySelector('input[name="schedule"]:not(:disabled)');
    if (firstAvailable) {
      firstAvailable.checked = true;
      markSelected(firstAvailable);
    }
  }

  if (bookBtn && bookingCard) {
    bookBtn.addEventListener('click', () => {
      const selected = document.querySelector('input[name="schedule"]:checked');
      if (!selected) {
        if (feedback) {
          feedback.textContent = 'Pilih jadwal keberangkatan yang tersedia terlebih dahulu.';
          feedback.hidden = false;
        }
        return;
      }

      const packageId = bookingCard.dataset.packageId;
      const scheduleId = selected.value;
      window.location.href = '/booking/' + encodeURIComponent(packageId)
        + '?schedule_id=' + encodeURIComponent(scheduleId);
    });
  }
})();
```

## 7. Checklist Pengujian
- [ ] Halaman hanya bisa dibuka setelah login (route backend redirect ke `/login`).
- [ ] Navbar menampilkan **GasTravelIn**, menu Beranda/Katalog Paket, dan **akun user seperti homepage** (bukan tulisan Admin Panel).
- [ ] Nama user & inisial avatar tampil dari session/Jinja; tombol **Keluar** mengarah ke `/logout`.
- [ ] Breadcrumb menampilkan nama paket dari database.
- [ ] Galeri tampil 1 foto besar kiri + 2 foto kecil kanan di desktop, dan menumpuk rapi di HP.
- [ ] Badge lokasi & durasi, deskripsi, highlight, dan itinerary terisi dari `pkg`.
- [ ] Harga tampil format rupiah (`Rp 2.450.000`).
- [ ] Jadwal dari `pkg.schedules`; jadwal penuh berstatus disabled dan bertuliskan `Kursi penuh`.
- [ ] Klik radio jadwal lain → border & background mint pindah ke jadwal tersebut.
- [ ] Klik **Pesan Sekarang** → URL `/booking/<package_id>?schedule_id=<schedule_id>`.
- [ ] Sidebar booking tetap sticky saat scroll desktop dan turun ke bawah di layar kecil.
- [ ] Tidak ada link mati ke Admin Panel, Lacak Reservasi, atau file gambar yang tidak ada di `static/img/`.
