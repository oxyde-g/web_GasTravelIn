(function () {
  const noticeEl = document.getElementById('globalNotice');
  const state = { packages: [], bookings: [] };

  const STATUS_LABEL = {
    menunggu_pembayaran: 'Menunggu',
    dp: 'DP 30%',
    lunas: 'Lunas',
    sudah_berangkat: 'Sudah Berangkat',
    batal: 'Batal',
  };
  const STATUS_BADGE = {
    menunggu_pembayaran: 'badge-amber',
    dp: 'badge-amber',
    lunas: 'badge-teal',
    sudah_berangkat: 'badge-teal',
    batal: 'badge-danger',
  };
  const TAB_TITLES = {
    ringkasan: 'Dashboard Operasional',
    paket: 'Kelola Paket Wisata',
    reservasi: 'Reservasi, Pembayaran & Log Audit',
  };

  let noticeTimer = null;

  function formatRp(num) {
    return 'Rp ' + Number(num || 0).toLocaleString('id-ID');
  }

  function esc(value) {
    return String(value ?? '').replace(/[&<>"']/g, (ch) => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
    })[ch]);
  }

  function showNotice(message, isError = false) {
    noticeEl.textContent = message;
    noticeEl.classList.toggle('notice-error', isError);
    noticeEl.classList.add('show');
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => noticeEl.classList.remove('show'), 3500);
  }

  async function api(url, options = {}) {
    const opts = Object.assign({}, options);
    if (opts.body) {
      opts.headers = Object.assign({ 'Content-Type': 'application/json' }, opts.headers || {});
    }
    const res = await fetch(url, opts);
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.message || data.error || 'Permintaan gagal.');
    return data;
  }

  // ---------- Tab navigation ----------
  function switchTab(tabId) {
    document.querySelectorAll('.nav-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.tab === tabId);
    });
    document.querySelectorAll('.tab-panel').forEach((panel) => {
      panel.classList.toggle('active', panel.id === 'tab-' + tabId);
    });
    document.getElementById('topbarTitle').textContent = TAB_TITLES[tabId] || 'Admin Panel';
  }

  document.querySelectorAll('.nav-btn, .js-go-tab').forEach((btn) => {
    btn.addEventListener('click', () => switchTab(btn.dataset.tab));
  });

  // ---------- Render ----------
  function renderStats(stats) {
    document.getElementById('kpiPkg').textContent = (stats.total_packages || 0) + ' Paket';
    document.getElementById('kpiBooking').textContent = (stats.total_bookings || 0) + ' Booking';
    document.getElementById('kpiRevenue').textContent = formatRp(stats.total_revenue);
    document.getElementById('kpiPending').textContent = (stats.pending_bookings || 0) + ' Booking';
  }

  function renderPackages() {
    const body = document.getElementById('pkgBody');
    document.getElementById('pkgListTitle').textContent =
      'Daftar Paket Wisata (' + state.packages.length + ')';

    if (!state.packages.length) {
      body.innerHTML = '<tr><td colspan="6" class="empty">Belum ada paket wisata.</td></tr>';
      return;
    }

    body.innerHTML = state.packages.map((p) => `
      <tr>
        <td><strong>${esc(p.title)}</strong></td>
        <td>${esc(p.location)}</td>
        <td>${esc(p.duration)}</td>
        <td class="tabular"><strong>${formatRp(p.price)}</strong></td>
        <td><span class="badge badge-teal">${p.is_popular ? 'Populer' : 'Aktif'}</span></td>
        <td class="text-right"><div class="actions">
          <button type="button" class="btn btn-sm btn-edit-pkg" data-id="${esc(p.id)}">Edit</button>
          <button type="button" class="btn btn-sm btn-danger btn-del-pkg" data-id="${esc(p.id)}">Hapus</button>
        </div></td>
      </tr>`).join('');
  }

  function bookingRow(b, withAction) {
    const pemesan = (b.participants && b.participants[0] && b.participants[0].nama) || '-';
    const pkg = state.packages.find((p) => p.id === b.package_id);
    const paket = b.package_title || (pkg && pkg.title) || '-';
    const jadwal = b.schedule_label || b.schedule_id || '-';
    const status = b.status || 'menunggu_pembayaran';
    const badge = STATUS_BADGE[status] || 'badge-neutral';
    const action = withAction
      ? `<td class="text-right"><button type="button" class="btn btn-sm btn-edit-res" data-code="${esc(b.booking_code)}">Edit</button></td>`
      : '';
    return `<tr>
      <td class="tabular"><strong>${esc(b.booking_code)}</strong></td>
      <td>${esc(pemesan)}</td>
      <td>${esc(paket)}</td>
      <td class="tabular">${esc(jadwal)}</td>
      <td class="tabular"><strong>${formatRp(b.total_price)}</strong></td>
      <td><span class="badge ${badge}">${esc(STATUS_LABEL[status] || status)}</span></td>
      ${action}
    </tr>`;
  }

  function renderBookings() {
    const overview = document.getElementById('overviewBookingBody');
    const body = document.getElementById('bookingBody');
    document.getElementById('bookingListTitle').textContent =
      'Daftar Reservasi (' + state.bookings.length + ' Booking)';

    if (!state.bookings.length) {
      overview.innerHTML = '<tr><td colspan="6" class="empty">Belum ada reservasi.</td></tr>';
      body.innerHTML = '<tr><td colspan="7" class="empty">Belum ada reservasi.</td></tr>';
      return;
    }

    overview.innerHTML = state.bookings.slice(0, 3).map((b) => bookingRow(b, false)).join('');
    body.innerHTML = state.bookings.map((b) => bookingRow(b, true)).join('');
  }

  async function muatDashboard() {
    try {
      const [stats, pkgRes, bookRes] = await Promise.all([
        api('/api/admin/stats'),
        api('/api/packages'),
        api('/api/admin/bookings'),
      ]);
      state.packages = pkgRes.packages || [];
      state.bookings = bookRes.bookings || [];
      renderStats(stats);
      renderPackages();
      renderBookings();
    } catch (err) {
      showNotice(err.message, true);
    }
  }

  // ---------- Kelola Paket ----------
  const pkgForm = document.getElementById('pkgForm');
  const pkgEditId = document.getElementById('pkgEditId');
  const pkgFormTitle = document.getElementById('pkgFormTitle');

  function resetPkgForm() {
    pkgForm.reset();
    pkgEditId.value = '';
    pkgFormTitle.textContent = 'Tambah / Edit Paket Wisata';
  }

  document.getElementById('pkgResetBtn').addEventListener('click', () => {
    setTimeout(() => { pkgEditId.value = ''; pkgFormTitle.textContent = 'Tambah / Edit Paket Wisata'; }, 0);
  });

  document.getElementById('pkgBody').addEventListener('click', async (event) => {
    const editBtn = event.target.closest('.btn-edit-pkg');
    const delBtn = event.target.closest('.btn-del-pkg');

    if (editBtn) {
      const pkg = state.packages.find((p) => p.id === editBtn.dataset.id);
      if (!pkg) return;
      pkgEditId.value = pkg.id;
      document.getElementById('pkgName').value = pkg.title || '';
      document.getElementById('pkgLocation').value = pkg.location || '';
      document.getElementById('pkgDuration').value = pkg.duration || '3H2M';
      document.getElementById('pkgPrice').value = pkg.price ?? '';
      document.getElementById('pkgMonth').value = pkg.month || '';
      document.getElementById('pkgSeats').value = pkg.seats ?? 10;
      pkgFormTitle.textContent = 'Edit Paket Wisata';
      switchTab('paket');
      document.getElementById('pkgName').focus();
      return;
    }

    if (delBtn) {
      const pkg = state.packages.find((p) => p.id === delBtn.dataset.id);
      if (!pkg) return;
      if (!confirm('Hapus paket "' + pkg.title + '"?')) return;
      try {
        await api('/api/admin/packages/' + encodeURIComponent(pkg.id), { method: 'DELETE' });
        showNotice('Paket "' + pkg.title + '" dihapus.');
        await muatDashboard();
      } catch (err) {
        showNotice(err.message, true);
      }
    }
  });

  pkgForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    const editId = pkgEditId.value.trim();
    const price = Number(document.getElementById('pkgPrice').value.replace(/[^\d]/g, ''));
    const seats = Number(document.getElementById('pkgSeats').value);

    if (!price || price <= 0) {
      showNotice('Harga paket tidak valid.', true);
      return;
    }
    if (!Number.isInteger(seats) || seats < 1) {
      showNotice('Kapasitas kursi minimal 1.', true);
      return;
    }

    const payload = {
      title: document.getElementById('pkgName').value.trim(),
      location: document.getElementById('pkgLocation').value.trim(),
      duration: document.getElementById('pkgDuration').value,
      month: document.getElementById('pkgMonth').value.trim(),
      price,
      seats,
    };

    try {
      if (editId) {
        await api('/api/admin/packages/' + encodeURIComponent(editId), {
          method: 'PUT', body: JSON.stringify(payload),
        });
        showNotice('Paket "' + payload.title + '" diperbarui.');
      } else {
        await api('/api/admin/packages', {
          method: 'POST', body: JSON.stringify(payload),
        });
        showNotice('Paket "' + payload.title + '" ditambahkan.');
      }
      resetPkgForm();
      await muatDashboard();
    } catch (err) {
      showNotice(err.message, true);
    }
  });

  // ---------- Kelola Reservasi ----------
  const resForm = document.getElementById('resForm');
  const resCode = document.getElementById('resCode');
  const resName = document.getElementById('resName');
  const resStatus = document.getElementById('resStatus');
  const resReason = document.getElementById('resReason');

  document.getElementById('bookingBody').addEventListener('click', (event) => {
    const btn = event.target.closest('.btn-edit-res');
    if (!btn) return;
    const booking = state.bookings.find((b) => b.booking_code === btn.dataset.code);
    if (!booking) return;

    resCode.value = booking.booking_code;
    resName.value = (booking.participants && booking.participants[0] && booking.participants[0].nama) || '-';
    resStatus.value = booking.status || 'menunggu_pembayaran';
    resReason.value = '';
    resForm.scrollIntoView({ behavior: 'smooth', block: 'center' });
  });

  resForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const code = resCode.value.trim();
    if (!code) {
      showNotice('Pilih reservasi dari tabel terlebih dahulu.', true);
      return;
    }

    const body = { status: resStatus.value };
    const reason = resReason.value.trim();
    if (reason) body.alasan = reason;

    try {
      await api('/api/admin/bookings/' + encodeURIComponent(code) + '/status', {
        method: 'PATCH', body: JSON.stringify(body),
      });
      showNotice('Perubahan reservasi ' + code + ' disimpan.');
      resForm.reset();
      await muatDashboard();
    } catch (err) {
      showNotice(err.message, true);
    }
  });

  muatDashboard();
})();