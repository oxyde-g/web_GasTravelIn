(function () {
  const root = document.getElementById('paymentRoot');
  if (!root) return;

  const UI = window.GasUI;
  const bookingCode = root.dataset.bookingCode;
  const deadline = root.dataset.deadline;
  const countdownEl = document.getElementById('countdown');
  if (deadline && countdownEl) {
    const end = new Date(deadline).getTime();
    function tick() {
      const diff = end - Date.now();
      if (diff <= 0) { countdownEl.textContent = '00:00:00'; return; }
      const h = Math.floor(diff / 3600000);
      const m = Math.floor((diff % 3600000) / 60000);
      const s = Math.floor((diff % 60000) / 1000);
      countdownEl.textContent = [h, m, s].map((v) => String(v).padStart(2, '0')).join(':');
      setTimeout(tick, 1000);
    }
    tick();
  }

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

  let loadingSnapshot = null;

  function formatRp(num) {
    return 'Rp ' + Number(num || 0).toLocaleString('id-ID');
  }

  function showError(message) {
    if (!errorEl) return;
    errorEl.textContent = message;
    errorEl.hidden = false;
  }

  function hideError() {
    if (!errorEl) return;
    errorEl.textContent = '';
    errorEl.hidden = true;
  }

  function setLoading(isLoading, activeBtn, label) {
    if (isLoading) {
      loadingSnapshot = actionButtons.map((btn) => ({ btn, disabled: btn.disabled }));
      if (UI && activeBtn) UI.setButtonLoading(activeBtn, true, label || 'Memproses...');
      actionButtons.forEach((btn) => { btn.disabled = true; });
      return;
    }

    if (UI && activeBtn) UI.setButtonLoading(activeBtn, false);
    if (loadingSnapshot) {
      loadingSnapshot.forEach(({ btn, disabled }) => { btn.disabled = disabled; });
      loadingSnapshot = null;
    }
  }

  radios.forEach((radio) => {
    radio.addEventListener('change', () => {
      payOptions.forEach((opt) => opt.classList.remove('selected'));
      const label = radio.closest('.pay-option');
      if (label) label.classList.add('selected');
      hideError();
    });
  });

  async function postJson(url, body) {
    let res;
    try {
      res = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: body ? JSON.stringify(body) : undefined,
      });
    } catch (networkError) {
      throw new Error('Tidak dapat terhubung ke server. Periksa koneksi lalu coba lagi.');
    }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.message || data.error || 'Permintaan gagal.');
    return data;
  }

  async function pay(type) {
    if (!bookingCode) return;
    hideError();
    const activeBtn = type === 'dp' ? payDpBtn : payFullBtn;
    setLoading(true, activeBtn, type === 'dp' ? 'Memproses DP...' : 'Memproses pembayaran...');
    try {
      await postJson('/api/bookings/' + encodeURIComponent(bookingCode) + '/pay', { type });
      window.location.reload();
    } catch (err) {
      showError(err.message || 'Pembayaran gagal. Silakan coba lagi.');
      setLoading(false, activeBtn);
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
      hideError();
      setLoading(true, cancelBtn, 'Membatalkan...');
      try {
        await postJson('/api/bookings/' + encodeURIComponent(bookingCode) + '/cancel');
        window.location.reload();
      } catch (err) {
        showError(err.message || 'Pembatalan gagal. Silakan coba lagi.');
        setLoading(false, cancelBtn);
      }
    });
  }
})();
