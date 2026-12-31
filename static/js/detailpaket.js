(function () {
  const bookingCard = document.getElementById('bookingCard');
  const options = document.querySelectorAll('.schedule-option');
  const radios = document.querySelectorAll('input[name="schedule"]');
  const bookBtn = document.getElementById('bookBtn');
  const feedback = document.getElementById('bookingFeedback');
  const UI = window.GasUI;

  function escapeHtml(value) {
    return String(value ?? '').replace(/[&<>"']/g, (ch) => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
    })[ch]);
  }

  function hideFeedback() {
    if (!feedback) return;
    feedback.textContent = '';
    feedback.hidden = true;
  }

  function showFeedback(message) {
    if (!feedback) return;
    feedback.textContent = message;
    feedback.hidden = false;
  }

  function markSelected(radio) {
    options.forEach((opt) => opt.classList.remove('selected'));
    const label = radio.closest('.schedule-option');
    if (label) label.classList.add('selected');
  }

  radios.forEach((radio) => {
    radio.addEventListener('change', () => {
      hideFeedback();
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
      if (!selected || selected.disabled) {
        showFeedback('Pilih jadwal keberangkatan yang tersedia terlebih dahulu.');
        return;
      }

      const packageId = bookingCard.dataset.packageId;
      const scheduleId = selected.value;
      hideFeedback();
      if (UI) UI.setButtonLoading(bookBtn, true, 'Membuka halaman pemesanan...');
      window.location.href = '/booking/' + encodeURIComponent(packageId)
        + '?schedule_id=' + encodeURIComponent(scheduleId);
    });
  }

  // ============================================================
  // Peta lokasi destinasi — Leaflet + OpenStreetMap (API publik)
  // ============================================================
  const mapEl = document.getElementById('destinationMap');
  const mapLoading = document.getElementById('mapLoading');
  const mapError = document.getElementById('mapError');

  function showMapError(message) {
    if (mapLoading) mapLoading.hidden = true;
    if (!mapError) return;
    mapError.textContent = message;
    mapError.hidden = false;
  }

  function setMapLoadingText(text) {
    if (!mapLoading) return;
    const label = mapLoading.lastElementChild;
    if (label) label.textContent = text;
  }

  function initDestinationMap(lat, lng, label) {
    if (!window.L) {
      showMapError('Peta interaktif belum bisa dimuat karena library Leaflet tidak tersedia. Gunakan tautan OpenStreetMap di atas.');
      return;
    }

    try {
      if (mapLoading) mapLoading.hidden = true;

      const map = window.L.map(mapEl, {
        scrollWheelZoom: false,
        attributionControl: true,
      }).setView([lat, lng], 10);

      window.L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors',
      }).addTo(map);

      window.L.marker([lat, lng]).addTo(map)
        .bindPopup(
          '<strong>' + escapeHtml(label || 'Destinasi wisata') + '</strong><br>' +
          '<span>Destinasi wisata GasTravelIn</span>'
        )
        .openPopup();

      mapEl.classList.add('map-ready');
      if (mapError) mapError.hidden = true;
    } catch (err) {
      showMapError('Terjadi kendala saat menampilkan peta. Gunakan tautan OpenStreetMap di atas.');
    }
  }

  function cariKoordinatLaluTampilkan(location) {
    if (!location) {
      showMapError('Lokasi destinasi belum tersedia untuk ditampilkan di peta.');
      return;
    }

    setMapLoadingText('Mencari koordinat destinasi...');
    const controller = window.AbortController ? new AbortController() : null;
    const timer = setTimeout(() => {
      if (controller) controller.abort();
    }, 8000);

    fetch('https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&q=' + encodeURIComponent(location), {
      headers: { Accept: 'application/json', 'Accept-Language': 'id' },
      signal: controller ? controller.signal : undefined,
    })
      .then((response) => {
        if (!response.ok) throw new Error('HTTP ' + response.status);
        return response.json();
      })
      .then((results) => {
        if (!Array.isArray(results) || !results.length) throw new Error('Lokasi tidak ditemukan');
        const lat = parseFloat(results[0].lat);
        const lng = parseFloat(results[0].lon);
        if (!Number.isFinite(lat) || !Number.isFinite(lng)) throw new Error('Koordinat tidak valid');
        initDestinationMap(lat, lng, results[0].display_name || location);
      })
      .catch((err) => {
        const prefix = err && err.name === 'AbortError'
          ? 'Pencarian lokasi terlalu lama. '
          : 'Koordinat destinasi tidak ditemukan otomatis. ';
        showMapError(prefix + 'Gunakan tautan OpenStreetMap di atas untuk melihat lokasinya.');
      })
      .finally(() => clearTimeout(timer));
  }

  if (mapEl) {
    const lat = parseFloat(mapEl.dataset.lat);
    const lng = parseFloat(mapEl.dataset.lng);
    const location = mapEl.dataset.location || '';

    if (Number.isFinite(lat) && Number.isFinite(lng)) {
      initDestinationMap(lat, lng, location);
    } else {
      cariKoordinatLaluTampilkan(location);
    }
  }
})();
