(function () {
  const searchForm = document.getElementById('searchForm');
  const searchDest = document.getElementById('searchDest');
  const searchMonth = document.getElementById('searchMonth');
  const searchDuration = document.getElementById('searchDuration');
  const tourCards = document.querySelectorAll('.tour-card');
  const emptyMsg = document.getElementById('emptyMsg');
  const seeAllBtn = document.getElementById('seeAllBtn');

  if (!searchForm || !searchDest || !searchMonth || !searchDuration) return;

  // Menyaring kartu berdasarkan destinasi, bulan, dan durasi.
  function filterPackages() {
    const keyword = searchDest.value.toLowerCase().trim();
    const month = searchMonth.value;
    const duration = searchDuration.value;
    let visibleCount = 0;

    tourCards.forEach((card) => {
      const matchDest = !keyword || (card.dataset.dest || '').includes(keyword);
      const matchMonth = month === 'semua' || (card.dataset.month || '') === month;
      const matchDuration = duration === 'semua' || card.dataset.duration === duration;

      if (matchDest && matchMonth && matchDuration) {
        card.style.display = 'flex';
        visibleCount += 1;
      } else {
        card.style.display = 'none';
      }
    });

    if (emptyMsg) emptyMsg.hidden = visibleCount > 0;
  }

  // Filter saat tombol "Cari Paket" diklik.
  searchForm.addEventListener('submit', (event) => {
    event.preventDefault();
    filterPackages();
    const katalog = document.getElementById('katalog');
    if (katalog) katalog.scrollIntoView({ behavior: 'smooth' });
  });

  // Tombol "Lihat semua paket" mereset filter.
  if (seeAllBtn) {
    seeAllBtn.addEventListener('click', () => {
      searchDest.value = '';
      searchMonth.value = 'semua';
      searchDuration.value = 'semua';
      filterPackages();
      const katalog = document.getElementById('katalog');
      if (katalog) katalog.scrollIntoView({ behavior: 'smooth' });
    });
  }

  // Tombol "Detail paket" membuka halaman detail sesuai ID paket dari MongoDB.
  document.querySelectorAll('.btn-detail').forEach((btn) => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.id || (btn.closest('.tour-card') && btn.closest('.tour-card').dataset.id);
      if (id) {
        window.location.href = '/paket/' + encodeURIComponent(id);
      }
    });
  });
})();

