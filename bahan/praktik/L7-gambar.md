# Gambar dan diffusion
> Bagaimana transformer melihat gambar, dan bagaimana gambar baru lahir dari bintik-bintik acak.

## Gambar juga bisa jadi token

Transformer membaca deretan token. Supaya gambar bisa dibaca, potong menjadi kotak-kotak kecil yang disebut **patch**. Setiap patch diratakan menjadi satu vector, lalu diperlakukan seperti token.

Gambar 224 × 224 dengan patch 16 × 16 menjadi 14 × 14 = **196 token**. Setiap token berisi 16 × 16 × 3 = 768 angka, karena ada tiga warna. Inilah **Vision Transformer (ViT)** dari Dosovitskiy dan rekan, dengan judul paper yang pas: "An Image is Worth 16x16 Words".

### Harga detail

Patch 8 × 8 menghasilkan 784 token, empat kali lebih banyak. Biaya attention naik enam belas kali. Itulah sebabnya AI sering gagal membaca tulisan kecil di foto: gambarnya sudah dikecilkan sebelum masuk model.

## Menyatukan gambar dan kata

Bagaimana mesin tahu bahwa foto bolu dan kata "bolu" adalah hal yang sama? **Contrastive learning** melatih dua encoder sekaligus, satu untuk gambar dan satu untuk teks. Pasangan yang benar ditarik mendekat, dan yang salah didorong menjauh.

[[rumus|\mathcal{L}_i = -\log \frac{e^{\,s_{ii} / \tau}}{\sum_j e^{\,s_{ij} / \tau}}|||Untuk setiap gambar, tebak teks mana yang menjadi pasangannya di antara semua teks dalam batch.|||s ij | cosine similarity gambar ke-i dengan teks ke-j ;; s ii | kemiripan dengan pasangan yang benar ;; τ | temperature, makin kecil makin tegas]]

Kamu sudah mengenal rumus ini. Ia cross-entropy dari bab 3, dengan teks lain di batch sebagai pilihan yang salah.

**CLIP** dari OpenAI (2021) memakai cara ini pada 400 juta pasang gambar dan teks. Hasilnya bisa mengenali benda tanpa dilatih khusus: bandingkan fotonya dengan kalimat "foto bolu" dan "foto donat", lalu pilih yang paling dekat.

## Diffusion: belajar membersihkan

Generator gambar seperti Stable Diffusion memakai ide yang terdengar aneh: rusak gambarnya pelan-pelan sampai menjadi noise murni, lalu latih model untuk **membersihkannya**.

[[rumus|x_t = \sqrt{\bar\alpha_t}\, x_0 + \sqrt{1 - \bar\alpha_t}\, \epsilon|||Campur gambar asli dengan noise. Makin besar t, makin sedikit gambar aslinya yang tersisa.|||x₀ | gambar asli ;; ε | noise, bintik acak ;; ᾱ t | sisa gambar asli di tahap t, dari 1 turun ke 0 ;; x t | hasil campurannya]]

Setiap titik adalah satu "gambar" yang sangat sederhana, hanya dua angka. Data aslinya membentuk cincin. Geser untuk merusaknya.

[[widget:noise]]

### Yang dilatih sebenarnya sederhana

Ambil data, campur dengan noise yang kamu ketahui, lalu minta model menebak noise-nya. Loss-nya selisih kuadrat biasa.

[[rumus|\mathcal{L} = \| \epsilon - \epsilon_\theta(x_t, t) \|^2|||Model melihat gambar yang sudah kotor dan menebak bagian mana yang kotoran.|||ε | noise yang benar-benar ditambahkan ;; ε θ | tebakan model ;; x t | gambar yang sudah tercampur ;; t | tahap ke berapa, supaya model tahu seberapa kotor]]

## Membuat gambar baru

Mulai dari noise murni. Minta model menebak noise-nya, buang sedikit, lalu ulangi. Di lab, model kecil melakukannya dalam 100 langkah:

| Tahap | Rata-rata jarak ke cincin |
|---|---|
| Noise murni | 0,569 |
| Sisa 50 langkah | 0,566 |
| Sisa 20 langkah | 0,315 |
| Selesai | 0,084 |
| Data asli | 0,041 |

Separuh pertama hampir tidak mengubah jarak rata-ratanya. Bentuknya baru muncul di akhir. Hasilnya mendekati data asli, tetapi masih dua kali lebih kabur.

## Dari teks menjadi gambar

Tiga tambahan mengubah mainan ini menjadi generator gambar sungguhan:

1. **Conditioning.** Embedding teks ikut masuk ke model, sehingga tebakan noise mengikuti deskripsinya.
2. **Classifier-free guidance.** Model menebak dua kali, dengan dan tanpa teks, lalu selisihnya diperbesar.
3. **Latent space.** Diffusion dilakukan pada versi gambar yang sudah dipadatkan, bukan pada setiap piksel. Jauh lebih murah.

[[rumus|\hat\epsilon = \epsilon_\varnothing + w\,(\epsilon_c - \epsilon_\varnothing)|||Lihat ke mana teks menarik tebakannya, lalu tarik lebih kuat ke arah itu.|||ε ∅ | tebakan tanpa teks ;; ε c | tebakan dengan teks ;; w | kekuatan tarikannya]]

Nilai $w$ yang tinggi membuat gambar lebih patuh pada teks, tetapi kurang beragam dan kadang terlalu tajam.

## Menilai gambar buatan mesin

| Pertanyaan | Cara mengukur | Kelemahannya |
|---|---|---|
| Apakah terlihat nyata? | FID: jarak antara kumpulan gambar asli dan buatan | Butuh ribuan gambar, dan peka terhadap jumlahnya |
| Apakah sesuai teksnya? | CLIP score | Lemah untuk jumlah benda dan posisi |
| Apakah disukai? | Orang memilih satu dari dua | Mahal, dan bergantung siapa penilainya |
| Apakah menyalin? | Cari gambar terdekat di training data | Sulit tanpa akses ke datanya |

[[lab:lab19_gambar|Tulis pemotong patch, contrastive loss, dan pencampur noise. Lalu latih model diffusion yang menggambar cincin dari bintik acak.]]

## Latihan

?? Gambar 256 × 256 dipotong dengan patch 32 × 32. Berapa token?
=> 8 × 8 = 64 token.
=! 64 token | #64
=? 64

?? Dalam batch berisi 4 pasang, semua embedding bernilai sama. Berapa contrastive loss-nya?
=> Model hanya bisa menebak 1 dari 4, jadi loss-nya ln 4 = 1,39.
=! ln 4, sekitar 1,39 | #1.39|ln ?\(?4
=? 1,39

?? Model diffusion tidak pernah disuruh menggambar cincin. Dari mana bentuknya muncul?
=> Dari tebakan noise-nya. Untuk menebak noise dengan benar, model harus tahu di mana data biasanya berada. Membuang noise berulang kali berarti bergerak sedikit demi sedikit ke tempat data itu, yaitu cincin.
=! Dari menebak dan membuang noise | noise|bintik|kotor ;; Model belajar di mana data biasanya berada | data|pola|belajar|tempat|distribu|letak|posisi
=? dari nebak noise nya, jadi dia tau letak datanya di mana
