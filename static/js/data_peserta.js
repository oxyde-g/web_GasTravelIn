 (function () {
  const form = document.getElementById('bookingForm');
  if (!form) return;

  const stack = document.getElementById('bookingStack');
  const countNum = document.getElementById('countNum');
  const minusBtn = document.getElementById('minusBtn');
  const plusBtn = document.getElementById('plusBtn');
  const summaryPax = document.getElementById('summaryPax');
  const summaryCalc = document.getElementById('summaryCalc');
  const summarySubtotal = document.getElementById('summarySubtotal');
  const summaryTotal = document.getElementById('summaryTotal');
  const bookingError = document.getElementById('bookingError');
  const submitBtn = document.getElementById('submitBtn');
  const UI = window.GasUI;

  const packageId = form.dataset.packageId || '';
  const scheduleId = form.dataset.scheduleId || '';

  // Fallback dipakai saat file dibuka langsung (Live Server) sehingga
  // data-* masih berisi teks Jinja dan bukan angka.
  const rawPrice = Number(form.dataset.price);
  const rawSeats = Number(form.dataset.seatsLeft);
  const pricePerPerson = Number.isNaN(rawPrice) ? 0 : rawPrice;
  const seatsLeft = Number.isNaN(rawSeats) ? 10 : rawSeats;
  const maxPax = Math.max(1, Math.min(10, seatsLeft));

  let paxCount = 1;
  let savedValues = [];

  function formatRp(num) {
    return 'Rp ' + Number(num || 0).toLocaleString('id-ID');
  }

  function showError(message) {
    if (!bookingError) return;
    bookingError.textContent = message;
    bookingError.hidden = false;
  }

  function hideError() {
    if (!bookingError) return;
    bookingError.textContent = '';
    bookingError.hidden = true;
  }

  function createParticipantCard(index, values) {
    const card = document.createElement('section');
    card.className = 'card participant-card';
    card.innerHTML = `
      <div class="card-head">
        <strong>Peserta ${index}</strong>
        ${index === 1 ? '<span class="badge-teal">Pemesan Utama</span>' : ''}
      </div>
      <div class="form-grid">
        <label class="field span-2">Nama Lengkap
          <input type="text" data-field="nama" placeholder="Sesuai KTP / Paspor" required>
        </label>
        <label class="field">Email
          <input type="email" data-field="email" placeholder="nama@email.com" required>
        </label>
        <label class="field">Nomor Telepon / WhatsApp
          <input type="tel" data-field="telepon" placeholder="081234567890" inputmode="numeric" autocomplete="tel" pattern="[0-9]{9,15}" maxlength="15" title="Hanya angka, 9-15 digit" required>
        </label>
      </div>`;

    if (values) {
      card.querySelector('[data-field="nama"]').value = values.nama || '';
      card.querySelector('[data-field="email"]').value = values.email || '';
      card.querySelector('[data-field="telepon"]').value = values.telepon || '';
    }
    return card;
  }

  function saveCurrentValues() {
    savedValues = [];
    stack.querySelectorAll('.participant-card').forEach((card) => {
      savedValues.push({
        nama: card.querySelector('[data-field="nama"]').value,
        email: card.querySelector('[data-field="email"]').value,
        telepon: card.querySelector('[data-field="telepon"]').value,
      });
    });
  }

  function updateSummary() {
    const total = pricePerPerson * paxCount;

    countNum.textContent = paxCount;
    summaryPax.textContent = `${paxCount} Peserta`;
    summaryCalc.textContent = `${formatRp(pricePerPerson)} × ${paxCount} peserta`;
    summarySubtotal.textContent = formatRp(total);
    summaryTotal.textContent = formatRp(total);

    minusBtn.disabled = paxCount <= 1;
    plusBtn.disabled = paxCount >= maxPax;
  }

  function renderParticipants() {
    saveCurrentValues();

    stack.querySelectorAll('.participant-card').forEach((card) => card.remove());

    paxCount = Math.max(1, Math.min(paxCount, maxPax));

    for (let i = 1; i <= paxCount; i++) {
      stack.appendChild(createParticipantCard(i, savedValues[i - 1]));
    }

    updateSummary();
  }

  minusBtn.addEventListener('click', () => {
    if (paxCount <= 1) return;
    hideError();
    paxCount -= 1;
    renderParticipants();
  });

  plusBtn.addEventListener('click', () => {
    if (paxCount >= maxPax) return;
    hideError();
    paxCount += 1;
    renderParticipants();
  });

  function collectParticipants() {
    return Array.from(stack.querySelectorAll('.participant-card')).map((card) => ({
      nama: card.querySelector('[data-field="nama"]').value.trim(),
      email: card.querySelector('[data-field="email"]').value.trim(),
      telepon: card.querySelector('[data-field="telepon"]').value.trim(),
    }));
  }

  function validateParticipants(participants) {
    if (participants.length < 1 || participants.length > 10) {
      return 'Jumlah peserta harus antara 1 sampai 10 orang.';
    }
    if (participants.length > seatsLeft) {
      return `Sisa kursi tidak cukup. Tersedia ${seatsLeft} kursi.`;
    }
    for (let i = 0; i < participants.length; i++) {
      const p = participants[i];
      if (!p.nama || !p.email || !p.telepon) {
        return `Data Peserta ${i + 1} belum lengkap. Nama, email, dan telepon wajib diisi.`;
      }
      if (!p.email.includes('@')) {
        return `Format email Peserta ${i + 1} tidak valid.`;
      }
      if (!/^\d{9,15}$/.test(p.telepon)) {
        return `Nomor telepon Peserta ${i + 1} hanya boleh berisi angka (9-15 digit).`;
      }
    }
    return '';
  }

  // Nomor telepon peserta hanya boleh angka; huruf/spasi/simbol dibuang saat diketik.
  form.addEventListener('input', (event) => {
    hideError();
    const target = event.target;
    if (target && target.matches && target.matches('input[data-field="telepon"]')) {
      const digits = target.value.replace(/\D+/g, '').slice(0, 15);
      if (target.value !== digits) target.value = digits;
    }
  });

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    hideError();

    const participants = collectParticipants();
    const validationError = validateParticipants(participants);
    if (validationError) {
      showError(validationError);
      return;
    }

    if (UI) UI.setButtonLoading(submitBtn, true, 'Memproses reservasi...');

    try {
      const response = await fetch('/api/bookings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          package_id: packageId,
          schedule_id: scheduleId,
          participants,
        }),
      });

      let data = {};
      try {
        data = await response.json();
      } catch (parseError) {
        data = {};
      }

      if (response.ok) {
        window.location.href = data.redirect_url || `/pembayaran/${data.booking_code}`;
        return;
      }

      showError(data.message || data.error || 'Gagal membuat booking. Silakan coba lagi.');
    } catch (error) {
      showError('Tidak dapat terhubung ke server. Periksa koneksi lalu coba lagi.');
    } finally {
      if (UI) UI.setButtonLoading(submitBtn, false);
    }
  });

  renderParticipants();
})();
