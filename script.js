// mengambil elemen berdasarkan atribut pada html
const passwordInput = document.getElementById('password');
const toggleBtn = document.getElementById('togglePassword');
const loginForm = document.getElementById('loginForm');



// mengaktifkan interaksi pada tombol lihat atau tutup password
toggleBtn.addEventListener('click', () => {
    const isPassword = passwordInput.type === 'password';

    // ini untuk mengembalikan dari menyembunyikan password menjadi teks biasa
    passwordInput.type = isPassword ? 'text' : 'password';

    // untuk label tombol agar sesuai kondisi 
    toggleBtn.textContent = isPassword ? 'Tutup' : 'Lihat';
});

// saat tombol masuk di klik 
loginForm.addEventListener('submit',(event) => {
    event.preventDefault(); // mencegah browser me reload secara otomatis
    const email = document.getElementById('email').ariaValue.trim();
    const remember = document.getElementById('remember').Checked;
    
    // untuk console log atau tekan f12 di browser
    console.log('Data dikirim:',{email, remember});

    // notifikasi semenetara sebelum di sambungin backend
    alert('simulasi login berhasil untuk: ${email}');

});