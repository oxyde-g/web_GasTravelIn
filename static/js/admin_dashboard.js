(function () {
  const noticeEl = document.getElementById('globalNotice');
  const state = { packages: [], bookings: [], schedules: [], customers: [], logs: [] };
  const UI = window.GasUI;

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
    jadwal: 'Jadwal Keberangkatan & Pelanggan',
  };
  const KPI_VALUE_IDS = ['kpiPkg', 'kpiBooking', 'kpiCust', 'kpiPending', 'kpiRevenue'];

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
    if (!noticeEl) return;
    noticeEl.textContent = message;
    noticeEl.classList.toggle('notice-error', isError);
    noticeEl.classList.add('show');
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => noticeEl.classList.remove('show'), 4000);
  }

  async function api(url, options = {}) {
    const opts = Object.assign({}, options);
    if (opts.body) {
      opts.headers = Object.assign({ 'Content-Type': 'application/json' }, opts.headers || {});
    }

    let res;
    try {
      res = await fetch(url, opts);
    } catch (networkError) {
      throw new Error('Tidak dapat terhubung ke server. Periksa koneksi lalu coba lagi.');
    }

    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.message || data.error || 'Permintaan gagal.');
    return data;
  }

  async function runWithButton(button, loadingText, action) {
    if (!button || !UI) return action();
    UI.setButtonLoading(button, true, loadingText);
    try {
      return await action();
    } finally {
      UI.setButtonLoading(button, false);
    }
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

  // Retry semua data yang gagal dimuat dari tombol pada state error.
  document.addEventListener('click', (event) => {
    if (event.target.closest('.js-retry')) muatDashboard(true);
  });

  // ---------- Loading / error helpers ----------
  function stateRow(colspan, message, kind, showRetry) {
    const classes = ['table-state'];
    if (kind === 'loading') classes.push('table-state-inline');
    if (kind === 'error') classes.push('table-state-error');
    const icon = kind === 'loading' ? '<span class="btn-spinner" aria-hidden="true"></span>' : '';
    const retry = showRetry ? '<button type="button" class="btn btn-sm js-retry">Coba Lagi</button>' : '';
    return `<tr><td colspan="${colspan}" class="empty"><div class="${classes.join(' ')}">${icon}<span>${esc(message)}</span>${retry}</div></td></tr>`;
  }

  function setTableState(id, colspan, message, kind = 'loading', showRetry = false) {
    const body = document.getElementById(id);
    if (body) body.innerHTML = stateRow(colspan, message, kind, showRetry);
  }

  function setKpiLoading() {
    KPI_VALUE_IDS.forEach((id) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.textContent = '—';
      el.classList.add('is-loading-value');
      el.setAttribute('aria-busy', 'true');
    });
  }

  function clearKpiLoading() {
    KPI_VALUE_IDS.forEach((id) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.classList.remove('is-loading-value');
      el.removeAttribute('aria-busy');
    });
  }

  function setLoadingState() {
    setKpiLoading();
    setTableState('pkgBody', 6, 'Memuat paket wisata...');
    setTableState('overviewBookingBody', 6, 'Memuat reservasi...');
    setTableState('bookingBody', 7, 'Memuat reservasi...');
    setTableState('schedBody', 5, 'Memuat jadwal...');
    setTableState('custBody', 5, 'Memuat pelanggan...');
    setTableState('overviewLogBody', 4, 'Memuat log audit...');
    setTableState('logBody', 4, 'Memuat log audit...');
    document.getElementById('pkgListTitle').textContent = 'Daftar Paket Wisata';
    document.getElementById('bookingListTitle').textContent = 'Daftar Reservasi';
    document.getElementById('custTitle').textContent = 'Direktori Pelanggan';
  }

  // ---------- Render ----------
  function renderStats(stats) {
    clearKpiLoading();
    document.getElementById('kpiPkg').textContent = (stats.total_packages || 0) + ' Paket';
    document.getElementById('kpiBooking').textContent = (stats.total_bookings || 0) + ' Booking';
    document.getElementById('kpiRevenue').textContent = 'Pendapatan ' + formatRp(stats.total_revenue);
    document.getElementById('kpiCust').textContent =
      stats.total_customers == null ? '—' : stats.total_customers + ' Orang';
    document.getElementById('kpiPending').textContent = (stats.pending_bookings || 0) + ' Booking';
  }

  function renderStatsError() {
    clearKpiLoading();
    KPI_VALUE_IDS.forEach((id) => {
      const el = document.getElementById(id);
      if (el) {
        el.textContent = '—';
        el.title = 'Gagal memuat statistik';
      }
    });
  }

  function renderPackages(errorMessage) {
    const body = document.getElementById('pkgBody');
    document.getElementById('pkgListTitle').textContent =
      'Daftar Paket Wisata' + (errorMessage ? '' : ' (' + state.packages.length + ')');

    if (errorMessage) {
      body.innerHTML = stateRow(6, 'Gagal memuat paket wisata: ' + errorMessage, 'error', true);
      return;
    }

    if (!state.packages.length) {
      body.innerHTML = stateRow(6, 'Belum ada paket wisata.', 'empty', false);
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
    const canCancel = status === 'menunggu_pembayaran' || status === 'dp';
    const action = withAction
      ? `<td class="text-right"><div class="actions">
          <button type="button" class="btn btn-sm btn-edit-res" data-code="${esc(b.booking_code)}">Edit</button>
          ${canCancel ? `<button type="button" class="btn btn-sm btn-danger btn-cancel-res" data-code="${esc(b.booking_code)}">Batalkan</button>` : ''}
        </div></td>`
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

  function renderBookings(errorMessage) {
    const overview = document.getElementById('overviewBookingBody');
    const body = document.getElementById('bookingBody');
    document.getElementById('bookingListTitle').textContent =
      'Daftar Reservasi' + (errorMessage ? '' : ' (' + state.bookings.length + ' Booking)');

    if (errorMessage) {
      const row = stateRow(6, 'Gagal memuat reservasi: ' + errorMessage, 'error', true);
      const row7 = stateRow(7, 'Gagal memuat reservasi: ' + errorMessage, 'error', true);
      overview.innerHTML = row;
      body.innerHTML = row7;
      return;
    }

    if (!state.bookings.length) {
      overview.innerHTML = stateRow(6, 'Belum ada reservasi.', 'empty', false);
      body.innerHTML = stateRow(7, 'Belum ada reservasi.', 'empty', false);
      return;
    }

    overview.innerHTML = state.bookings.slice(0, 3).map((b) => bookingRow(b, false)).join('');
    body.innerHTML = state.bookings.map((b) => bookingRow(b, true)).join('');
  }

  async function muatDashboard(showLoading = true) {
    if (showLoading) setLoadingState();

    const urls = {
      stats: '/api/admin/stats',
      packages: '/api/packages',
      bookings: '/api/admin/bookings',
      schedules: '/api/admin/schedules',
      customers: '/api/admin/customers',
      logs: '/api/admin/logs',
    };
    const keys = Object.keys(urls);
    const results = await Promise.allSettled(keys.map((k) => api(urls[k])));
    const data = {};
    const errors = {};
    results.forEach((r, i) => {
      const key = keys[i];
      if (r.status === 'fulfilled') {
        data[key] = r.value;
      } else {
        errors[key] = (r.reason && (r.reason.message || r.reason.error)) || 'Permintaan gagal.';
      }
    });

    if (data.packages) state.packages = data.packages.packages || [];
    if (data.bookings) state.bookings = data.bookings.bookings || [];
    if (data.schedules) state.schedules = data.schedules.schedules || [];
    if (data.customers) state.customers = data.customers.customers || [];
    if (data.logs) state.logs = data.logs.logs || [];

    if (data.stats) renderStats(data.stats);
    else renderStatsError();

    renderPackages(errors.packages || null);
    renderBookings(errors.bookings || null);
    renderSchedules(data.schedules ? true : null, errors.schedules || null);
    renderCustomers(data.customers ? true : null, errors.customers || null);
    renderLogs(data.logs ? true : null, errors.logs || null);
    renderSchedPackageOptions(errors.packages || null);

    const firstErrorKey = Object.keys(errors)[0];
    if (firstErrorKey) {
      showNotice('Sebagian data gagal dimuat: ' + errors[firstErrorKey], true);
    }
  }

  // ---------- Kelola Paket ----------
  const pkgForm = document.getElementById('pkgForm');
  const pkgEditId = document.getElementById('pkgEditId');
  const pkgFormTitle = document.getElementById('pkgFormTitle');
  const pkgSubmitBtn = pkgForm.querySelector('button[type="submit"]');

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
      document.getElementById('pkgMonth').value = String(pkg.month || 'desember').toLowerCase();
      document.getElementById('pkgSeats').value = pkg.seats ?? 10;
      pkgFormTitle.textContent = 'Edit Paket Wisata';
      switchTab('paket');
      document.getElementById('pkgName').focus();
      return;
    }

    if (delBtn) {
      const pkg = state.packages.find((p) => p.id === delBtn.dataset.id);
      if (!pkg) return;
      if (!confirm('Hapus paket "' + pkg.title + '"? Paket akan disembunyikan dari homepage dan katalog (soft delete).')) return;
      await runWithButton(delBtn, 'Menghapus...', async () => {
        try {
          await api('/api/admin/packages/' + encodeURIComponent(pkg.id), { method: 'DELETE' });
          showNotice('Paket "' + pkg.title + '" dihapus (soft delete).');
          await muatDashboard(false);
        } catch (err) {
          showNotice(err.message, true);
        }
      });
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

    await runWithButton(pkgSubmitBtn, 'Menyimpan...', async () => {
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
        await muatDashboard(false);
      } catch (err) {
        showNotice(err.message, true);
      }
    });
  });

  // ---------- Kelola Reservasi ----------
  const resForm = document.getElementById('resForm');
  const resCode = document.getElementById('resCode');
  const resName = document.getElementById('resName');
  const resStatus = document.getElementById('resStatus');
  const resReason = document.getElementById('resReason');
  const resSubmitBtn = resForm.querySelector('button[type="submit"]');

  document.getElementById('bookingBody').addEventListener('click', async (event) => {
    const cancelBtn = event.target.closest('.btn-cancel-res');
    if (cancelBtn) {
      const code = cancelBtn.dataset.code;
      if (!confirm('Batalkan reservasi ' + code + '? Kursi akan dikembalikan.')) return;
      await runWithButton(cancelBtn, 'Membatalkan...', async () => {
        try {
          await api('/api/admin/bookings/' + encodeURIComponent(code) + '/status', {
            method: 'PATCH', body: JSON.stringify({ status: 'batal', alasan: 'Dibatalkan admin' }),
          });
          showNotice('Reservasi ' + code + ' dibatalkan.');
          await muatDashboard(false);
        } catch (err) {
          showNotice(err.message, true);
        }
      });
      return;
    }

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

    await runWithButton(resSubmitBtn, 'Menyimpan...', async () => {
      try {
        await api('/api/admin/bookings/' + encodeURIComponent(code) + '/status', {
          method: 'PATCH', body: JSON.stringify(body),
        });
        showNotice('Perubahan reservasi ' + code + ' disimpan.');
        resForm.reset();
        await muatDashboard(false);
      } catch (err) {
        showNotice(err.message, true);
      }
    });
  });

  // ---------- Log Audit ----------
  function formatWaktu(value) {
    if (!value) return '-';
    const d = new Date(value);
    return isNaN(d) ? String(value) : d.toLocaleString('id-ID');
  }

  function renderLogs(available, errorMessage) {
    const overview = document.getElementById('overviewLogBody');
    const body = document.getElementById('logBody');
    if (errorMessage) {
      const message = 'Gagal memuat log audit: ' + errorMessage;
      overview.innerHTML = stateRow(4, message, 'error', true);
      body.innerHTML = stateRow(4, message, 'error', true);
      return;
    }
    if (!available) {
      overview.innerHTML = stateRow(4, 'Log audit belum tersedia di backend.', 'empty', false);
      body.innerHTML = stateRow(4, 'Log audit belum tersedia di backend.', 'empty', false);
      return;
    }
    if (!state.logs.length) {
      overview.innerHTML = stateRow(4, 'Belum ada aktivitas admin.', 'empty', false);
      body.innerHTML = stateRow(4, 'Belum ada aktivitas admin.', 'empty', false);
      return;
    }
    const row = (log) => `<tr>
      <td><strong>${esc(log.target || '-')}</strong></td>
      <td>${esc(log.aksi || '-')}${log.alasan ? ' • ' + esc(log.alasan) : ''}</td>
      <td class="tabular">${esc(formatWaktu(log.created_at))}</td>
      <td><span class="badge badge-neutral">${esc(log.admin_nama || '-')}</span></td>
    </tr>`;
    overview.innerHTML = state.logs.slice(0, 3).map(row).join('');
    body.innerHTML = state.logs.map(row).join('');
  }

  // ---------- Jadwal Keberangkatan ----------
  function renderSchedPackageOptions(errorMessage) {
    const select = document.getElementById('schedPkg');
    if (!select) return;
    const selected = select.value;
    if (errorMessage) {
      select.innerHTML = '<option value="">Gagal memuat paket wisata</option>';
      return;
    }
    if (!state.packages.length) {
      select.innerHTML = '<option value="">Belum ada paket wisata</option>';
      return;
    }
    select.innerHTML = state.packages.map((p) =>
      `<option value="${esc(p.id)}">${esc(p.title)}</option>`).join('');
    if (selected && state.packages.some((p) => p.id === selected)) select.value = selected;
  }

  function renderSchedules(available, errorMessage) {
    const body = document.getElementById('schedBody');
    if (errorMessage) {
      body.innerHTML = stateRow(5, 'Gagal memuat jadwal: ' + errorMessage, 'error', true);
      return;
    }
    if (!available) {
      body.innerHTML = stateRow(5, 'Fitur jadwal belum tersedia di backend.', 'empty', false);
      return;
    }
    if (!state.schedules.length) {
      body.innerHTML = stateRow(5, 'Belum ada jadwal keberangkatan.', 'empty', false);
      return;
    }
    body.innerHTML = state.schedules.map((s) => {
      const total = Number(s.seats_total ?? s.seats_left ?? 0);
      const left = Number(s.seats_left ?? 0);
      const filled = s.filled != null ? Number(s.filled) : Math.max(total - left, 0);
      const status = left > 0
        ? `<span class="badge ${left <= 3 ? 'badge-amber' : 'badge-teal'}">Sisa ${left} kursi</span>`
        : '<span class="badge badge-danger">Penuh</span>';
      return `<tr>
        <td class="tabular"><strong>${esc(s.label)}</strong></td>
        <td>${esc(s.package_title || '-')}</td>
        <td class="tabular">${filled} / ${total} kursi</td>
        <td>${status}</td>
        <td class="text-right"><button type="button" class="btn btn-sm btn-danger btn-del-sched"
          data-package-id="${esc(s.package_id)}" data-schedule-id="${esc(s.schedule_id)}">Tutup</button></td>
      </tr>`;
    }).join('');
  }

  const schedForm = document.getElementById('schedForm');
  const schedSubmitBtn = schedForm.querySelector('button[type="submit"]');

  schedForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const packageId = document.getElementById('schedPkg').value;
    const label = document.getElementById('schedDate').value.trim();
    const seatsLeft = Number(document.getElementById('schedCap').value);
    if (!packageId) return showNotice('Pilih paket wisata terlebih dahulu.', true);
    if (!label) return showNotice('Tanggal/label jadwal wajib diisi.', true);
    if (!Number.isInteger(seatsLeft) || seatsLeft < 1) return showNotice('Kapasitas minimal 1.', true);

    await runWithButton(schedSubmitBtn, 'Menambah...', async () => {
      try {
        await api('/api/admin/packages/' + encodeURIComponent(packageId) + '/schedules', {
          method: 'POST', body: JSON.stringify({ label, seats_left: seatsLeft }),
        });
        showNotice('Jadwal baru ditambahkan.');
        event.target.reset();
        await muatDashboard(false);
      } catch (err) {
        showNotice(err.message, true);
      }
    });
  });

  document.getElementById('schedBody').addEventListener('click', async (event) => {
    const btn = event.target.closest('.btn-del-sched');
    if (!btn) return;
    if (!confirm('Tutup jadwal ini?')) return;
    await runWithButton(btn, 'Menutup...', async () => {
      try {
        await api('/api/admin/packages/' + encodeURIComponent(btn.dataset.packageId) +
          '/schedules/' + encodeURIComponent(btn.dataset.scheduleId), { method: 'DELETE' });
        showNotice('Jadwal ditutup.');
        await muatDashboard(false);
      } catch (err) {
        showNotice(err.message, true);
      }
    });
  });

  // ---------- Direktori Pelanggan ----------
  function renderCustomers(available, errorMessage) {
    const body = document.getElementById('custBody');
    document.getElementById('custTitle').textContent =
      'Direktori Pelanggan' + (available && !errorMessage ? ' (' + state.customers.length + ' Orang)' : '');
    if (errorMessage) {
      body.innerHTML = stateRow(5, 'Gagal memuat pelanggan: ' + errorMessage, 'error', true);
      return;
    }
    if (!available) {
      body.innerHTML = stateRow(5, 'Fitur pelanggan belum tersedia di backend.', 'empty', false);
      return;
    }
    if (!state.customers.length) {
      body.innerHTML = stateRow(5, 'Belum ada pelanggan terdaftar.', 'empty', false);
      return;
    }
    body.innerHTML = state.customers.map((c) => `<tr>
      <td><strong>${esc(c.nama)}</strong></td>
      <td>${esc(c.email || '-')}</td>
      <td class="tabular">${esc(c.whatsapp || '-')}</td>
      <td class="tabular"><strong>${formatRp(c.total_spend)}</strong></td>
      <td class="text-right"><button type="button" class="btn btn-sm btn-danger btn-del-cust"
        data-id="${esc(c.id)}">Hapus</button></td>
    </tr>`).join('');
  }

  document.getElementById('custBody').addEventListener('click', async (event) => {
    const btn = event.target.closest('.btn-del-cust');
    if (!btn) return;
    if (!confirm('Hapus pelanggan ini? Tindakan ini tidak bisa dibatalkan.')) return;
    await runWithButton(btn, 'Menghapus...', async () => {
      try {
        await api('/api/admin/customers/' + encodeURIComponent(btn.dataset.id), { method: 'DELETE' });
        showNotice('Pelanggan dihapus.');
        await muatDashboard(false);
      } catch (err) {
        showNotice(err.message, true);
      }
    });
  });

  muatDashboard(true);
})();
