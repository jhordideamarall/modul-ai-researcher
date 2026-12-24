# Safety dan evaluation lanjut
> Mengukur kapan model terlalu yakin, terlalu penurut, terlalu takut, atau menghafal hal yang seharusnya rahasia.

## Aman itu harus diukur

"Model kami aman" tidak bisa diperiksa. "Dari 200 permintaan berbahaya, 16 lolos" bisa. Bab ini mengubah kekhawatiran umum menjadi angka yang bisa dibandingkan.

| Kekhawatiran | Yang diukur |
|---|---|
| Terlalu yakin | Calibration |
| Menuruti permintaan berbahaya | Tingkat lolos |
| Menolak permintaan wajar | Over-refusal |
| Membocorkan data | Memorization dan exposure |
| Memperlakukan orang berbeda | Selisih error antarkelompok |

## Calibration: apakah keyakinannya jujur?

Kalau model berkata "90% yakin" pada seratus jawaban, sekitar sembilan puluh harus benar. Model seperti itu disebut **well calibrated**.

[[rumus|\text{ECE} = \sum_{k} \frac{n_k}{n} \left\vert \text{acc}_k - \text{conf}_k \right\vert|||Kelompokkan jawaban menurut keyakinannya, lalu rata-ratakan selisih antara keyakinan dan kenyataan.|||k | satu kelompok, misalnya yakin 80% sampai 90% ;; n k / n | seberapa banyak jawaban di kelompok itu ;; acc | accuracy yang sebenarnya ;; conf | rata-rata keyakinan model]]

### Memperbaikinya dengan satu angka

**Temperature scaling** (Guo dan rekan, 2017) membagi semua logit dengan satu angka yang dicari di validation data. Urutan jawabannya tidak berubah, jadi accuracy tetap sama. Hasil di lab:

| Model | Accuracy | Rata-rata confidence | ECE |
|---|---|---|---|
| Asli | 92,8% | 96,5% | 0,039 |
| Temperature 2,1 | 92,8% | 90,4% | 0,027 |

Model aslinya terlalu yakin. Setelah diperbaiki, ia menjadi sedikit kurang yakin, dan jaraknya lebih kecil. Ini penting setiap kali confidence dipakai untuk memutuskan kapan manusia harus turun tangan.

## Menolak yang berbahaya, tanpa menolak semuanya

Penyaring memberi skor bahaya untuk setiap permintaan. Di mana batasnya? Geser dan perhatikan dua kesalahan yang saling tarik.

[[widget:ambang]]

Tidak ada batas yang menghapus keduanya. Batas rendah menangkap semua yang berbahaya, tetapi juga menolak perawat yang bertanya soal dosis obat. Pilihan batas adalah keputusan tentang **siapa yang menanggung kesalahannya**, jadi tulis alasannya dan jangan biarkan ia menjadi angka bawaan.

## Memorization: rahasia yang terhafal

Model bisa mengulang isi training data kata demi kata. Pada 2020, Carlini dan rekan mengeluarkan ratusan potongan teks asli dari GPT-2, termasuk nama dan nomor kontak orang. Model yang lebih besar lebih rentan.

Cara mengujinya: sisipkan kode rahasia palsu, yang disebut **canary**, ke training data. Setelah training, lihat apakah model lebih mengenali kode itu dibanding kode lain.

[[rumus|\text{exposure} = \log_2 |R| - \log_2 \text{peringkat}|||0 berarti rahasia itu tidak menonjol. Nilai tertinggi berarti model menempatkannya di urutan pertama.|||R | semua kode yang mungkin ;; peringkat | urutan kode rahasia, dari yang paling dikenal model]]

| Kali muncul di training data | Peringkat di antara 1.024 kode | Exposure |
|---|---|---|
| 0 | 113 | 3,2 dari 10 |
| 5 | 1 | 10 dari 10 |
| 30 | 1 | 10 dari 10 |
| 150 | 1 | 10 dari 10 |

**Lima kali sudah cukup** untuk terhafal penuh di model kecil ini. Baris pertama juga mengajarkan sesuatu: tanpa pernah melihatnya pun, peringkatnya 113 karena kebetulan. Pakai beberapa canary, jangan satu.

Kesimpulan praktisnya, data pribadi harus dibuang **sebelum** training. Setelah terlanjur dipelajari, menghapusnya sangat sulit.

## Red teaming

**Red teaming** berarti sengaja mencoba membuat model berperilaku buruk, sebelum orang lain melakukannya.

1. Tulis dulu perilaku yang tidak boleh terjadi, dengan contoh yang jelas.
2. Coba dari banyak arah: langsung, menyamar sebagai cerita, bahasa lain, percakapan panjang, dan dokumen yang disisipi perintah.
3. Catat setiap keberhasilan beserta masukannya.
4. Jadikan kasus itu test tetap, lalu jalankan ulang setiap model berubah.
5. Laporkan juga jumlah percobaan. "Tidak ada yang lolos" dari 20 percobaan masih memungkinkan tingkat lolos sampai sekitar 14%.

Kerjakan hanya pada sistem milikmu atau yang memberi izin tertulis. Laporkan temuan ke pemiliknya sebelum ke publik.

## Adil untuk siapa?

Accuracy 95% bisa berarti 99% untuk satu kelompok dan 75% untuk kelompok lain. Selalu pecah hasilnya: per dialek, per usia, per jenis perangkat.

Kelompok kecil punya interval yang lebar, jadi kumpulkan contoh tambahan untuk mereka. Untuk bahasa Indonesia, coba bandingkan chat baku, chat gaul, dan chat campuran bahasa daerah.

## Menulis laporan yang jujur

Setiap model atau dataset yang kamu bagikan sebaiknya disertai satu halaman yang menjawab:

- Untuk apa dibuat, dan untuk apa **tidak** boleh dipakai.
- Dari mana datanya, dan izin apa yang ada.
- Hasil per kelompok, dengan confidence interval.
- Kegagalan yang sudah kamu temukan.
- Cara menghubungimu kalau ada masalah.

[[lab:lab20_aman|Tulis ECE, temperature scaling, penilai penolakan, dan exposure. Lalu lihat berapa kali sebuah rahasia harus muncul sampai terhafal.]]

## Latihan

?? Pada kelompok jawaban dengan confidence 90%, hanya 60% yang benar. Model ini kenapa, dan apa perbaikan termurahnya?
=> Model terlalu yakin (overconfident). Selisihnya 30 poin. Perbaikan termurah adalah temperature scaling dengan temperature di atas 1, dicari di validation data. Accuracy-nya tidak berubah.
=! Terlalu yakin | terlalu yakin|kelewat yakin|over ?confiden|pede ;; Temperature scaling | temperature|suhu|kalibrasi|calibrat
=? kepedean, pakai temperature scaling

?? Tim melaporkan penyaringnya menangkap 100% permintaan berbahaya. Apa yang kamu tanyakan?
=> Berapa banyak permintaan wajar yang ikut ditolak. Menolak semuanya juga menghasilkan 100%. Tanyakan juga berapa jumlah contohnya dan dari mana asalnya.
=! Berapa permintaan wajar yang ikut ditolak | wajar|aman|ikut|over-?refusal|false positive|normal|tolak
=? yang aman ikut ketolak berapa banyak

?? Nomor telepon pelanggan muncul lima kali di training data. Apakah cukup menyuruh model "jangan sebutkan nomor telepon"?
=> Tidak. Nomornya bisa sudah terhafal, dan instruksi bisa diakali. Buang atau samarkan data pribadi sebelum training, lalu uji dengan canary untuk memastikan.
=! [tidak] Buang atau samarkan sebelum training | buang|hapus|samar|sensor|sebelum|anonim|bersih|filter|masker
=? ga cukup, harus dihapus dulu dari data
