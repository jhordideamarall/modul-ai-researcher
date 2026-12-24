# Training skala besar
> Cara menghitung biaya sebuah model sebelum uangnya keluar, dan cara membaginya ke banyak GPU.

## Scaling law: ramalan dari percobaan kecil

Melatih model besar sangat mahal, jadi peneliti melatih beberapa model kecil dan meramal sisanya. Loss ternyata turun mengikuti pola yang rapi, yang disebut **scaling law**.

[[rumus|L(N) = L_\infty + a \cdot N^{-b}|||Memperbesar model selalu membantu, tapi setiap kelipatan memberi tambahan yang makin kecil.|||L(N) | loss untuk model berukuran N ;; N | jumlah parameter ;; a, b | dua angka yang dicari dari percobaan kecil ;; L∞ | batas bawah: ketidakpastian yang memang ada di dalam data]]

Paper Kaplan dan rekan (2020) menemukan pola ini bertahan pada rentang lebih dari tujuh orde besaran.

### Ramalan bisa meleset

Di lab, pola dicocokkan dari tiga model terkecil, lalu dipakai menebak dua model berikutnya:

| Parameter | Loss sungguhan | Tebakan |
|---|---|---|
| 2.688 | 2,264 | 2,374 (dicocokkan) |
| 8.416 | 2,089 | 1,906 (dicocokkan) |
| 29.088 | 1,438 | 1,502 (dicocokkan) |
| 107.296 | 0,627 | 1,169 |
| 411.168 | 0,474 | 0,903 |

Model keempat jauh lebih baik dari ramalan. Tiga titik terlalu sedikit, dan jumlah step training-nya disamakan untuk semua ukuran. Pelajarannya: laporkan rentang yang benar-benar diuji, dan curigai garis yang ditarik jauh melewati datanya.

## Berapa besar, berapa banyak data?

Biaya training dihitung dalam **FLOP**, yaitu jumlah operasi hitung. Perkiraan yang umum dipakai:

[[rumus|C \approx 6 \cdot N \cdot D|||Setiap token menyentuh setiap parameter sekitar enam kali: dua untuk maju, empat untuk mundur.|||C | total operasi hitung, FLOP ;; N | jumlah parameter ;; D | jumlah token training data]]

Dengan anggaran tetap, kamu harus memilih: model lebih besar, atau data lebih banyak? Pada 2022, tim DeepMind melatih lebih dari 400 model untuk menjawabnya. Model mereka, Chinchilla, punya 70 miliar parameter dan dilatih dengan 1,4 triliun token. Ia mengalahkan Gopher yang berukuran 280 miliar parameter dengan biaya komputasi yang setara.

Aturan praktisnya: sekitar **20 token untuk setiap parameter**.

[[widget:skala]]

Banyak model sekarang sengaja dilatih dengan token jauh lebih banyak dari aturan itu. Alasannya, biaya training dibayar sekali, sedangkan biaya menjawab dibayar setiap hari. Model kecil yang dilatih lebih lama lebih murah untuk dipakai.

## Mengapa memori GPU cepat habis

Saat training, yang disimpan bukan hanya weight:

| Isi memori | Byte per parameter pada 32 bit | Model 7 miliar |
|---|---|---|
| Weight | 4 | 28 GB |
| Gradient | 4 | 28 GB |
| Dua catatan milik Adam | 8 | 56 GB |
| **Total minimal** | **16** | **112 GB** |

Itu belum termasuk activation, yaitu hasil antara yang disimpan untuk backpropagation. Angka 112 GB sudah tidak muat di satu GPU berkapasitas 80 GB.

## Empat cara menghemat

1. **Mixed precision.** Sebagian besar hitungan memakai 16 bit. Hampir dua kali lebih hemat dan lebih cepat.
2. **Gradient accumulation.** Batch besar dipecah menjadi beberapa bagian kecil. Gradient-nya dijumlahkan dulu, baru weight diperbarui sekali.
3. **Activation checkpointing.** Sebagian activation dibuang, lalu dihitung ulang saat mundur. Memori turun, waktu naik.
4. **Quantized optimizer atau LoRA.** Lebih sedikit angka yang harus dicatat oleh Adam.

### Contoh gradient accumulation

Kamu ingin batch 64, tetapi GPU hanya muat 16. Jalankan empat kali 16. Loss setiap bagian adalah rata-rata 16 contoh, jadi harus dibagi 4 sebelum `backward()`. Tanpa pembagian itu, gradient-nya empat kali terlalu besar, sama seperti menaikkan learning rate empat kali tanpa sadar.

## Membagi kerja ke banyak GPU

| Cara | Yang dibagi | Kapan dipakai |
|---|---|---|
| Data parallel | Contoh. Setiap GPU menyimpan model utuh | Model masih muat di satu GPU |
| Sharded data parallel | Contoh, gradient, dan catatan Adam | Weight muat, tetapi catatan training tidak |
| Tensor parallel | Isi matrix di dalam satu layer | Satu layer terlalu besar |
| Pipeline parallel | Layer. GPU 1 memegang layer awal, dan seterusnya | Model sangat dalam |

Model besar menggabungkan beberapa cara sekaligus. Musuh utamanya adalah waktu tunggu: GPU yang saling mengirim data tidak sedang menghitung.

### Memperkirakan lama training

Bagi total FLOP dengan kecepatan nyata semua GPU. Misalnya biaya $10^{21}$ FLOP, 8 GPU, dan masing-masing mencapai $3 \times 10^{14}$ operasi per detik dalam praktik. Hasilnya sekitar 417.000 detik, atau 4,8 hari. Pakai kecepatan yang kamu ukur sendiri, karena angka di brosur hampir tidak pernah tercapai.

[[lab:lab14_skala|Hitung parameter, memori, dan anggaran training. Tulis gradient accumulation, lalu cocokkan scaling law dan lihat di mana ia meleset.]]

## Data lebih menentukan dari ukuran

Skala tidak menolong kalau datanya buruk. Pekerjaan yang jarang terlihat, tetapi menghabiskan banyak waktu:

- **Deduplication.** Teks yang berulang membuat model menghafal dan membuang komputasi.
- **Filtering.** Membuang halaman kosong, spam, dan teks rusak.
- **Decontamination.** Mengeluarkan soal benchmark dari training data, seperti di bab 10.
- **Izin dan privasi.** Dari mana datanya, dan siapa yang ada di dalamnya.

## Latihan

?? Kamu punya anggaran 1,2 × 10²⁰ FLOP. Dengan aturan 20 token per parameter, berapa ukuran modelnya?
=> C = 6 × N × 20N = 120 N². Jadi N² = 10¹⁸, dan N = 10⁹, yaitu 1 miliar parameter dengan 20 miliar token.
=! 1 miliar parameter | 1 miliar|satu miliar|1 ?b\b|10\^9|10⁹|1e9|1 billion|1[.,]000[.,]000[.,]000
=? 1 miliar

?? Berapa memori minimal untuk weight, gradient, dan Adam pada model 3 miliar parameter dengan 32 bit?
=> 3 miliar × 16 byte = 48 GB, belum termasuk activation.
=! 48 GB | #48
=? 48 GB

?? Rekanmu mencocokkan scaling law pada model 1 juta sampai 10 juta parameter, lalu meramal loss model 10 miliar. Apa keberatanmu?
=> Ramalannya melompat seribu kali di luar rentang yang diuji. Pola bisa berubah, batas bawah loss bisa ikut bermain, dan datanya mungkin tidak cukup untuk model sebesar itu. Uji dulu di ukuran antara, dan laporkan ketidakpastiannya.
=! Ramalannya jauh di luar rentang yang diuji | luar|jauh|lompat|rentang|ekstrapol|extrapol|kali|terlalu ;; Uji dulu di ukuran antara | antara|uji|coba|tengah|test|bertahap
=? kejauhan, harusnya coba dulu di ukuran tengah misal 100 juta
