# Interpretability
> Membuka model yang sudah jadi dan mencari tahu di mana sebuah keputusan dibuat.

## Mengapa membongkar isinya

Menguji keluaran memberi tahu **apa** yang dilakukan model. **Interpretability** mencari tahu **bagaimana**. Ini berguna saat model benar karena alasan yang salah, seperti AI COVID di bagian cerita yang membaca posisi pasien, bukan paru-parunya.

Bidang ini cocok untuk peneliti independent. Model kecil sudah cukup, dan pertanyaannya masih banyak yang terbuka.

## Residual stream: papan tulis bersama

Bayangkan setiap token punya papan tulis. Setiap layer membaca papan itu, lalu **menambahkan** catatannya. Itulah residual connection di bab 7, dan papannya disebut **residual stream**.

Karena semua layer menulis di papan yang sama, kamu bisa memotret isinya di antara dua layer. Semua teknik di bab ini adalah cara membaca atau mengubah potret itu.

## Probing: apakah informasinya ada di sana?

Ambil isi papan tulis, lalu latih classifier sederhana untuk menebak sesuatu darinya. Kalau berhasil, informasinya memang tersimpan. Classifier ini disebut **probe**.

Di lab, probe diminta menebak apakah dua huruf sebelumnya adalah vokal:

| Layer | Accuracy probe | Label diacak | Loss logit lens |
|---|---|---|---|
| Embedding | 71% | 65% | 4,07 |
| Layer 1 | 81% | 65% | 2,38 |
| Layer 2 | 77% | 65% | 0,43 |

### Mengapa perlu label acak

65% terlihat lumayan, padahal itu hasil dari label yang **diacak**. Probe cukup menebak kelas terbanyak. Jadi temuan sebenarnya di layer 1 adalah selisihnya, 16 poin. Pembanding seperti ini diusulkan Hewitt dan Liang (2019) dengan nama control task.

Naik dari 71% ke 81% masuk akal: embedding hanya tahu huruf saat ini, dan attention di layer 1 membawa kabar dari huruf sebelumnya.

## Logit lens: menebak lebih awal

Apa yang terjadi kalau model dipaksa menjawab di tengah jalan? **Logit lens** mengambil isi papan tulis di suatu layer dan langsung melewatkannya ke head terakhir.

Kolom kanan di tabel tadi menunjukkan hasilnya. Tebakan membaik dari 4,07 ke 2,38, lalu 0,43. Sebagian besar jawabannya baru terbentuk di layer terakhir.

## Activation patching: menguji sebab-akibat

Probe hanya menunjukkan bahwa informasi **ada**. Belum tentu model memakainya. Untuk membuktikan sebab-akibat, kamu harus mengubah sesuatu, persis seperti ablation di bab 11.

**Activation patching** memakai dua masukan. "sewa " biasanya dilanjutkan "k" (kamera), dan "cuci " dilanjutkan "s" (sepatu). Jalankan "cuci ", tetapi tempelkan potongan ingatan dari "sewa " di satu tempat. Kalau tebakannya berpindah, tempat itu memang menentukan.

[[rumus|\text{efek} = \frac{\Delta_{\text{tambal}} - \Delta_{\text{rusak}}}{\Delta_{\text{bersih}} - \Delta_{\text{rusak}}}|||0% berarti tempelan itu tidak berpengaruh. 100% berarti tebakannya berpindah penuh.|||Δ | logit "k" dikurangi logit "s" ;; bersih | menjalankan "sewa " apa adanya ;; rusak | menjalankan "cuci " apa adanya ;; tambal | "cuci " dengan satu tempelan dari "sewa "]]

Setiap kotak adalah satu percobaan sungguhan di GPT mini. Ketuk untuk membaca artinya.

[[widget:tambal]]

### Membaca petanya

Di embedding, pengaruhnya tersebar di huruf-huruf awal. Setelah layer 1, sebagian sudah pindah ke spasi terakhir, dengan pengaruh 52%. Setelah layer 2, seluruhnya ada di spasi terakhir, karena dari sanalah tebakan dibuat. Kamu baru saja melihat attention memindahkan informasi.

## Circuit: dari titik menjadi mesin

Kalau patching dilakukan per head, kamu bisa merangkai bagian-bagian yang bekerja bersama. Rangkaian itu disebut **circuit**. Contoh terkenalnya ada di GPT-2 small: Wang dan rekan menemukan 26 attention head dalam 7 kelompok yang bekerja sama menyelesaikan kalimat seperti "Ketika Mary dan John pergi ke toko, John memberi minuman kepada ...".

## Superposition dan sparse autoencoder

Kamu mungkin berharap satu neuron berarti satu konsep. Sering kali tidak. Model menyimpan lebih banyak konsep daripada jumlah neuronnya, sehingga satu neuron menyala untuk hal-hal yang tidak berhubungan. Ini disebut **superposition**.

**Sparse autoencoder (SAE)** mencoba mengurainya. Ia menulis ulang isi papan memakai kamus yang jauh lebih besar, dengan syarat hanya sedikit kata yang boleh dipakai setiap kali.

[[rumus|\min \; \| x - \hat{x} \|^2 + \lambda \sum_i \vert f_i \vert|||Tulis ulang isi papan setepat mungkin, dengan kata sesedikit mungkin.|||x | isi residual stream yang asli ;; x̂ | hasil tulis ulang dari kamus ;; f | seberapa kuat setiap kata kamus menyala ;; λ | denda untuk setiap kata yang dipakai]]

## Jebakan menafsirkan

- **Cerita yang terlalu rapi.** Contoh yang kamu pilih mungkin hanya yang cocok. Uji pada ratusan contoh yang tidak kamu pilih.
- **Attention bukan penjelasan.** Weight attention menunjukkan dari mana informasi diambil, tidak membuktikan ia menentukan.
- **Tempelan yang tidak wajar.** Patching bisa menciptakan keadaan yang tidak pernah terjadi, sehingga menyalakan jalur yang biasanya diam.
- **Satu pasangan kalimat.** Peta di atas berasal dari satu pasang. Sebelum menyimpulkan, ulangi pada banyak pasang dan beberapa seed.

[[lab:lab18_interpretability|Ambil isi setiap layer, latih probe dengan pembanding acak, tulis logit lens, lalu lakukan activation patching di GPT buatanmu.]]

## Latihan

?? Probe mencapai accuracy 90%. Apa yang harus kamu tahu sebelum menyebutnya temuan?
=> Pembandingnya. Berapa accuracy dengan label acak, dan berapa kalau selalu menebak kelas terbanyak. Kalau label acak juga mencapai 88%, temuannya hanya 2 poin.
=! Pembandingnya: label acak atau kelas terbanyak | acak|random|control|kontrol|baseline|banding|terbanyak|mayoritas
=? berapa akurasinya kalau labelnya diacak

?? Probe berhasil menemukan informasi di layer 3. Apakah berarti model memakainya?
=> Belum. Probe hanya menunjukkan informasinya tersimpan. Untuk tahu apakah dipakai, ubah atau hapus informasi itu, misalnya dengan activation patching, lalu lihat apakah keluarannya berubah.
=! [tidak] Ubah informasinya, lalu lihat keluarannya | patch|ubah|hapus|ganti|tambal|sebab|intervensi|tempel
=? belum tentu, harus dicoba diganti pakai activation patching

?? Mengapa menambal dengan isi milik kalimat itu sendiri adalah test yang baik untuk kodemu?
=> Karena tidak ada yang benar-benar diganti, keluarannya harus persis sama. Kalau berubah, berarti ada bug di tempat atau cara menempelnya.
=! Keluarannya harus persis sama | sama|berubah|tetap|\bbug\b
=? hasilnya harus sama, kalau beda berarti ada bug
