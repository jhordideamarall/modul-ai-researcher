# Bahan mentah

Pembaca hanya butuh `index.html` di folder atasnya. Folder ini dipakai kalau isinya mau diubah.

- `cerita.txt`: naskah 12 bab cerita
- `praktik/` dan `gampang.txt`: naskah bagian praktik dan kalimat sederhananya
- `latihan/` dan `template/`: kode latihan beserta kuncinya, dan lembar kerja
- `data/`: chat fiktif dan AI kecil yang dipakai permainan
- `tampilan/`: warna, huruf, animasi, dan permainan

Setelah mengubah sesuatu, jalankan dari folder utama untuk membuat ulang `index.html`:

    uv run --no-project --with markdown --with latex2mathml --with pygments bahan/rakit.py

Untuk menguji penilai jawaban tertulis: `node bahan/uji_nilai.js`
