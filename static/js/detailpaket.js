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