const searchForm = document.getElementById('searchForm');
const searchDest = document.getElementById('searchDest');
const searchMonth = document.getElementById('searchMonth');
const searchDuration = document.getElementById('searchDuration');
const tourCards = document.querySelectorAll('.tour-card');
const emptyMsg = document.getElementById('emptyMsg');
const seeAllBtn = document.getElementById('seeAllBtn');

// elemen popup detail paket
const detailModal = document.getElementById('detailModal');
const closeModalBtn = document.getElementById('closeModalBtn');
const modalTitle = document.getElementById('modalTitle');
const modalLocation = document.getElementById('modalLocation');
const modalDesc = document.getElementById('modalDesc');
const modalPrice = document.getElementById('modalPrice');
const modalSeats = document.getElementById('modalSeats');
const bookNowBtn = document.getElementById('bookNowBtn');

// fungsi menyaring kartu berdasarkan bulan durasai 
function filterPackages() {
  const keyword = searchDest.value.toLowerCase().trim();
  const month = searchMonth.value;
  const duration = searchDuration.value;
  let visibleCount = 0;

  tourCards.forEach((card) => {
    const matchDest = !keyword || card.dataset.dest.includes(keyword);
    const matchMonth = month === 'semua' || card.dataset.month === month;
    const matchDuration = duration === 'semua' || card.dataset.duration === duration;

    if (matchDest && matchMonth && matchDuration) {
      card.style.display = 'flex';
      visibleCount++;
    } else {
      card.style.display = 'none';
    }
  });

  emptyMsg.hidden = visibleCount > 0;
}

// filter saat tom,bol cari paket di klik
searchForm.addEventListener('submit', (event) => {
  event.preventDefault();
  filterPackages();
  document.getElementById('katalog').scrollIntoView({ behavior: 'smooth' });
});

// tombol lihat paket semua
seeAllBtn.addEventListener('click', () => {
  searchDest.value = '';
  searchMonth.value = 'semua';
  searchDuration.value = 'semua';
  filterPackages();
  alert('Semua paket populer ditampilkan. (5 paket lainnya akan dimuat dari MongoDB di tahap backend Python.)');
});


