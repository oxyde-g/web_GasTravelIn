(function () {
  const bookingCard = document.getElementById('bookingCard');
  const options = document.querySelectorAll('.schedule-option');
  const radios = document.querySelectorAll('input[name="schedule"]');
  const bookBtn = document.getElementById('bookBtn');
  const feedback = document.getElementById('bookingFeedback');
  const UI = window.GasUI;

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
})();
