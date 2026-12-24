# Isi LLM modern
> Transformer di bab 7 adalah versi 2017. Bab ini membahas perubahan yang membuatnya lebih cepat, lebih hemat, dan sanggup membaca teks panjang.

## Apa yang berubah sejak 2017

Kerangkanya sama: attention, MLP, residual, dan normalisasi. Yang berganti adalah bagian-bagiannya.

| Bagian | Versi 2017 | Yang umum sekarang | Alasannya |
|---|---|---|---|
| Posisi | Ditambahkan ke embedding | RoPE | Yang penting adalah jarak antartoken |
| Normalisasi | LayerNorm | RMSNorm | Hasil setara, hitungannya lebih sedikit |
| Activation | ReLU | SwiGLU | Loss lebih rendah pada ukuran yang sama |
| Key dan value | Satu per head | GQA, dipakai bersama | Memori saat menjawab jauh lebih kecil |
| MLP | Satu, padat | Mixture of experts pada sebagian model | Kapasitas besar, biaya per token kecil |

Kalau kamu membaca laporan teknis sebuah model terbuka, tabel ini cukup untuk memahami bagian arsitekturnya.

## RoPE: posisi sebagai putaran

Di bab 7, posisi ditambahkan ke embedding. **Rotary position embedding (RoPE)** memakai cara lain: query dan key diputar, dan besar putarannya mengikuti posisi token.

[[rumus|q_m \cdot k_n = |q||k|\cos(\theta_0 + (m - n)\,\omega)|||Setelah diputar, kecocokan dua token bergantung pada jarak di antara mereka, bukan pada posisi mutlaknya.|||m, n | posisi kedua token ;; ω | kecepatan putar pasangan angka itu ;; θ₀ | sudut awal di antara keduanya ;; q · k | dot product, skor kecocokannya]]

### Contoh kecil

Misalkan setiap posisi memutar 10 derajat. Token di posisi 3 diputar 30 derajat, dan token di posisi 5 diputar 50 derajat. Selisihnya 20 derajat. Sekarang geser keduanya ke posisi 103 dan 105. Putarannya menjadi 1.030 dan 1.050 derajat, dan selisihnya tetap 20 derajat. Skornya sama.

Vector-nya panjang, jadi angkanya dipecah menjadi pasangan. Setiap pasangan berputar dengan kecepatan berbeda. Pasangan yang cepat peka terhadap jarak dekat, dan yang lambat peka terhadap jarak jauh.

## KV cache: jangan menghitung dua kali

Saat menjawab, model menghasilkan satu token, lalu mengulang untuk token berikutnya. Key dan value dari token lama tidak pernah berubah. Menyimpannya disebut **KV cache**.

Hasil pengukuran di lab, satu layer attention:

| Token yang dihasilkan | Tanpa cache | Dengan cache |
|---|---|---|
| 128 | 0,016 detik | 0,001 detik |
| 512 | 0,260 detik | 0,007 detik |
| 1.024 | 1,496 detik | 0,021 detik |

Token menjadi dua kali lipat, tetapi waktu tanpa cache naik hampir enam kali. Dengan cache naik tiga kali.

### Bayarannya adalah memori

[[rumus|\text{memori} = 2 \cdot L \cdot H \cdot d \cdot T \cdot b|||Setiap layer menyimpan key dan value untuk setiap token. Makin panjang percakapan, makin besar cache-nya.|||2 | satu untuk key, satu untuk value ;; L | jumlah layer ;; H | jumlah head yang menyimpan key dan value ;; d | panjang vector per head ;; T | jumlah token di dalam konteks ;; b | byte per angka]]

Model dengan 32 layer, 32 head, dan vector 128 per head, pada konteks 8.192 token dan 2 byte per angka, butuh **4,3 GB hanya untuk satu percakapan**. Inilah sebabnya layanan AI membatasi panjang konteks.

**Grouped-query attention (GQA)** membuat beberapa query berbagi key dan value yang sama. Kalau 32 head hanya memakai 8 pasang key dan value, cache tadi turun menjadi 1,1 GB. Paper aslinya melaporkan mutu yang mendekati multi-head biasa.

## Quantization: menyimpan angka dengan lebih kasar

Weight biasanya disimpan dengan 16 atau 32 bit. **Quantization** membulatkannya ke pilihan yang lebih sedikit, misalnya 256 nilai untuk 8 bit.

[[rumus|w \approx s \cdot \text{round}(w / s)|||Bagi dengan skala, bulatkan, lalu kalikan kembali. Error-nya paling besar setengah skala.|||w | weight asli ;; s | skala, jarak antara dua nilai yang bisa disimpan]]

Pilih jumlah bit-nya. Titik adalah weight, dan garis tegak adalah nilai yang boleh dipakai. Angka loss berasal dari GPT mini yang benar-benar di-quantize di lab.

[[widget:bit]]

Sampai 6 bit, loss hampir tidak bergerak. Pada 4 bit mulai naik, dan pada 2 bit model rusak total. Untuk model 7 miliar parameter, selisihnya nyata: 28 GB pada 32 bit, 7 GB pada 8 bit, dan 3,5 GB pada 4 bit. Itu batas antara butuh server dan cukup laptop.

:::penting Hati-hati menyimpulkan
Loss rata-rata bisa terlihat aman sementara kemampuan tertentu turun, misalnya matematika atau bahasa yang jarang. Selalu ukur pada tugasmu sendiri.
:::

## Mixture of experts

Pada **mixture of experts (MoE)**, satu MLP besar diganti beberapa MLP yang disebut expert. Sebuah **router** memilih beberapa expert untuk setiap token.

Contohnya Mixtral 8x7B: total sekitar 47 miliar parameter, tetapi hanya sekitar 13 miliar yang dipakai untuk satu token, karena router memilih 2 dari 8 expert di setiap layer.

| | Model padat | Mixture of experts |
|---|---|---|
| Hitungan per token | Semua parameter | Sebagian kecil |
| Memori | Sesuai ukuran | Semua expert tetap harus dimuat |
| Risiko saat training | Lebih stabil | Router bisa selalu memilih expert yang sama |

Expert jarang berupa "ahli matematika" atau "ahli bahasa" yang rapi. Pembagiannya dipelajari sendiri dan sering sulit ditafsirkan.

[[lab:lab13_arsitektur|Tulis RoPE, attention dengan KV cache, quantization, dan router. Ukur kapan quantization mulai merusak model.]]

## Kesalahan yang sering terjadi

| Yang terlihat | Penyebabnya |
|---|---|
| Hasil dengan cache berbeda dari tanpa cache | Posisi token baru dihitung dari 0, bukan melanjutkan |
| Quantization per matrix jauh lebih buruk | Satu nilai ekstrem membuat skala semua baris menjadi kasar. Pakai skala per baris |
| Model MoE "13 miliar aktif" tidak muat di GPU | Memori dihitung dari 47 miliar, bukan dari yang aktif |
| Konteks 128 ribu token tersedia, tetapi jawaban meleset | Muat tidak berarti dipakai dengan baik. Lihat bab Lanjut 4 |

## Latihan

?? Model punya 40 layer, 40 head, vector 128 per head, dan 2 byte per angka. Berapa memori KV cache untuk 1.000 token?
=> 2 × 40 × 40 × 128 × 1.000 × 2 = 819 juta byte, sekitar 0,82 GB.
=! Sekitar 0,82 GB | #0.82|#819|#819200000|#820
=? 0,82 GB

?? Mengapa KV cache mempercepat jawaban, tetapi tidak dipakai saat training?
=> Saat menjawab, token muncul satu per satu, jadi key dan value lama bisa dipakai ulang. Saat training, semua token sudah tersedia dan dihitung sekaligus dengan causal mask, jadi tidak ada yang perlu disimpan untuk langkah berikutnya.
=! Key dan value lama dipakai ulang | ulang|simpan|lama|lagi|satu per satu ;; Saat training semua token dihitung sekaligus | sekaligus|semua|bareng|bersamaan|paralel
=? key value lama ga perlu dihitung lagi. kalau training semua token diproses bareng

?? Sebuah tim menurunkan model ke 4 bit dan melaporkan loss rata-rata hanya naik sedikit. Sudah aman dipakai?
=> Belum tentu. Loss rata-rata bisa menyembunyikan penurunan di kemampuan tertentu. Uji model asli dan versi 4 bit pada tugas yang akan dipakai, dengan soal yang sama, lalu hitung selisih berpasangan seperti di bab 9.
=! [tidak] Uji pada tugas yang akan dipakai | tugas|uji|test|tes\b|kemampuan|matematika|kasus
=? belum, harus dites di tugas yang mau dipakai
