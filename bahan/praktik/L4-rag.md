# RAG dan pencarian
> Memberi model catatan yang tepat sebelum ia menjawab, dan mengukur apakah catatannya memang ketemu.

## Mengapa model perlu membuka catatan

LLM hanya tahu isi training data-nya. Ia tidak tahu stok hari ini, dan ia tetap menjawab dengan yakin. **Retrieval-augmented generation (RAG)** mencari dokumen yang relevan dulu, lalu memasukkannya ke dalam prompt.

Alurnya empat langkah: potong dokumen, cari potongan yang cocok, susun prompt, lalu jawab dengan menyebut sumbernya.

Sebagian besar kegagalan RAG terjadi di langkah kedua. Kalau catatan yang benar tidak ketemu, model sebaik apa pun tidak bisa menolong.

## Memotong dokumen

Dokumen dipotong menjadi bagian kecil yang disebut **chunk**. Ukurannya adalah pertukaran:

| Potongan | Kelebihan | Kekurangan |
|---|---|---|
| Kecil | Pencarian tajam | Konteksnya terpotong. "Tidak berlaku hari libur" kehilangan subjeknya |
| Besar | Konteks utuh | Banyak isi yang tidak relevan ikut masuk |

Potongan yang bersebelahan biasanya dibuat **tumpang tindih**, supaya kalimat di perbatasan tidak hilang. Lebih baik lagi, potong mengikuti struktur dokumen, yaitu per judul atau per pertanyaan. Sertakan judulnya di setiap potongan.

## Dua cara mencari

**Pencarian kata** mencocokkan kata yang sama. Standarnya **BM25**: kata langka bernilai tinggi, kata yang diulang-ulang nilainya melandai, dan dokumen panjang tidak diuntungkan.

[[rumus|\text{skor} = \sum_{t} \text{idf}(t) \cdot \frac{f \,(k_1 + 1)}{f + k_1\left(1 - b + b \frac{|d|}{\text{rata}}\right)}|||Jumlahkan nilai setiap kata yang cocok. Kata langka lebih berharga, dan pengulangan makin lama makin tidak berarti.|||t | setiap kata di pertanyaan ;; idf(t) | seberapa langka kata itu ;; f | berapa kali muncul di dokumen ;; k₁, b | setelan, biasanya 1,5 dan 0,75 ;; |d| / rata | panjang dokumen dibanding rata-rata]]

**Pencarian vector** mengubah pertanyaan dan dokumen menjadi embedding, lalu membandingkan arahnya seperti di bab 1. Ia bisa menemukan makna yang sama dengan kata berbeda.

Coba keduanya pada 12 catatan toko. Pilih pertanyaan atau tulis sendiri.

[[widget:cari]]

"Bisa ditulisin nama?" gagal di pencarian kata, karena catatannya berbunyi "tulisan di atas kue". Versi vector di sini masih sederhana, dibuat dari potongan huruf. Embedding model sungguhan memahami lebih banyak, misalnya bahwa "diabetes" berhubungan dengan "gula rendah".

## Menggabungkan dua peringkat

Skor BM25 dan skor vector punya satuan berbeda, jadi tidak bisa langsung dijumlahkan. **Reciprocal rank fusion (RRF)** hanya memakai posisinya.

[[rumus|\text{RRF}(d) = \sum_{i} \frac{1}{k + \text{posisi}_i(d)}|||Dokumen yang konsisten berada di atas akan mengalahkan dokumen yang hanya menang di satu pencarian.|||d | dokumen yang dinilai ;; posisi | urutan dokumen itu di pencarian ke-i ;; k | peredam, biasanya 60]]

Contoh: dokumen P ada di posisi 1 dan 10, jadi skornya 1/61 + 1/70 = 0,0307. Dokumen Q ada di posisi 2 dan 2, jadi 1/62 + 1/62 = 0,0323. Q menang karena konsisten.

## Mengukur pencarian

Ukur pencarian **terpisah** dari jawaban. Kamu butuh daftar pertanyaan dan dokumen yang benar untuk masing-masing.

- **Recall@k**: berapa persen pertanyaan yang dokumen benarnya masuk k teratas.
- **MRR**: rata-rata dari 1 dibagi posisi dokumen benar. Posisi 1 bernilai 1, dan posisi 4 bernilai 0,25.

Hasil di lab, 24 pertanyaan pelanggan:

| Pencarian | Recall@1 | Recall@3 | MRR |
|---|---|---|---|
| BM25 | 54% | 67% | 0,63 |
| Vector potongan huruf | 71% | 88% | 0,80 |
| Gabungan RRF | 62% | 75% | 0,72 |

Gabungan **tidak** menang di sini. BM25 terlalu lemah untuk pertanyaan sehari-hari dan malah menyeret hasil gabungannya. Nasihat umum "hybrid search selalu lebih baik" harus diuji di datamu. Ingat juga bab 9: dengan 24 pertanyaan, selisih tiga soal sudah 12 poin.

## Menyusun jawabannya

Prompt RAG yang baik memuat empat hal: instruksi untuk hanya memakai catatan, catatan bernomor, pertanyaannya, dan apa yang harus dilakukan kalau jawabannya tidak ada.

```text
Jawab hanya dari catatan di bawah. Sebutkan nomor catatannya.
Kalau jawabannya tidak ada, katakan tidak tahu dan tawarkan bicara dengan admin.

[1] Toko buka setiap hari pukul 08.00 sampai 21.00. Hari besar tutup.
[2] Alamat toko di Jalan Melati nomor 12, sebelah apotek.

Pertanyaan: lebaran buka nggak?
```

### Letak catatan ikut berpengaruh

Paper "Lost in the Middle" (Liu dan rekan) menemukan bahwa model paling baik memakai informasi yang ada di awal atau akhir konteks, dan jauh lebih buruk kalau letaknya di tengah. Jadi memasukkan 50 potongan bukan jalan aman. Kirim sedikit potongan yang tepat.

## Menilai jawabannya

| Yang ditanyakan | Kalau gagal, perbaiki |
|---|---|
| Apakah catatan yang benar ketemu? | Pemotongan atau pencarian |
| Apakah jawaban didukung catatan? Disebut **faithfulness** | Prompt atau model |
| Apakah jawaban menjawab pertanyaannya? | Prompt |
| Apakah ia mengaku tidak tahu saat catatannya tidak ada? | Prompt, dan ambang skor pencarian |

Selalu masukkan pertanyaan yang jawabannya memang **tidak ada** ke dalam test. Tanpa itu, kamu tidak pernah melihat kebiasaan mengarangnya.

:::penting Hak akses
Pencarian harus menyaring dokumen berdasarkan siapa yang bertanya, sebelum potongannya masuk ke prompt. Meminta model merahasiakan sesuatu bukan pengaman.
:::

[[lab:lab16_rag|Tulis pemotong dokumen, BM25, recall@k, MRR, dan RRF. Bandingkan tiga pencarian pada 24 pertanyaan pelanggan.]]

## Latihan

?? Chatbot RAG salah menjawab harga. Apa yang kamu periksa pertama kali?
=> Potongan yang diambil. Lihat apakah catatan harga yang benar ada di hasil pencarian. Kalau tidak ada, perbaiki pemotongan atau pencariannya. Kalau ada, barulah periksa prompt dan modelnya.
=! Periksa potongan yang diambil | potong|pencarian|retriev|dokumen|catatan|chunk|ketemu|diambil|keambil
=? cek dulu dokumen yang keambil bener apa ngga

?? Dokumen benar ada di posisi 1, 2, dan 4 untuk tiga pertanyaan. Berapa MRR dan recall@3?
=> MRR = (1 + 0,5 + 0,25) / 3 = 0,58. Recall@3 = 2 dari 3 = 67%, karena posisi 4 berada di luar tiga teratas.
=! MRR 0,58 | #0.58 ;; Recall@3 67% | #67|#0.67|#66.7|2 dari 3|2/3|dua dari tiga
=? mrr 0,58 recall 67%

?? Rekanmu ingin memasukkan 60 potongan sekaligus "supaya aman". Setuju?
=> Tidak. Informasi di tengah konteks panjang lebih sering terlewat, biaya dan waktu naik, dan potongan yang salah bisa ikut dipakai. Lebih baik perbaiki pencarian, lalu kirim sedikit potongan yang tepat.
=! [tidak] Isi di tengah mudah terlewat, atau biayanya naik | tengah|lewat|biaya|mahal|lambat|relevan|salah
=? jangan, yang di tengah sering kelewat
