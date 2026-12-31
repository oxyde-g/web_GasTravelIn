(function () {
  const UI = window.GasUI;
  const dateElements = document.querySelectorAll('time.js-format-date');

  dateElements.forEach((el) => {
    const iso = el.getAttribute('datetime');
    const date = new Date(iso);

    if (Number.isNaN(date.getTime())) return;

    el.textContent = new Intl.DateTimeFormat('id-ID', {
      day: 'numeric',
      month: 'long',
      year: 'numeric',
      timeZone: 'Asia/Jakarta',
    }).format(date);
  });

  const searchForm = document.querySelector('form.search-box');
  const searchBtn = searchForm ? searchForm.querySelector('button[type="submit"]') : null;
  if (searchForm && searchBtn) {
    searchForm.addEventListener('submit', () => {
      if (UI) UI.setButtonLoading(searchBtn, true, 'Mencari...');
    });
  }
})();
