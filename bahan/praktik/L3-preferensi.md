# Mengajari selera: RLHF dan DPO
> Bagaimana model belajar jawaban mana yang lebih disukai orang, dan bagaimana pelajaran itu bisa salah arah.

## Mengapa contoh saja belum cukup

Supervised fine-tuning memberi model contoh jawaban yang baik. Masalahnya, menulis jawaban sempurna itu sulit dan mahal. **Memilih** yang lebih baik dari dua jawaban jauh lebih mudah.

Preference tuning memakai pilihan seperti itu. Hasilnya bisa besar. Dalam paper InstructGPT (2022), penilai lebih menyukai jawaban model 1,3 miliar parameter yang dilatih dengan umpan balik manusia dibanding GPT-3 yang berukuran 175 miliar.

## Reward model: mengubah pilihan menjadi skor

**Reward model** memberi satu angka untuk setiap jawaban. Ia dilatih supaya jawaban yang dipilih orang mendapat angka lebih tinggi.

[[rumus|P(A \succ B) = \sigma(r_A - r_B)|||Makin jauh selisih skornya, makin yakin model bahwa A akan dipilih.|||r_A, r_B | skor jawaban A dan B ;; σ | sigmoid, mengubah selisih menjadi 0 sampai 1 ;; A ≻ B | A lebih disukai daripada B]]

### Contoh kecil

Skor A adalah 2 dan skor B adalah 1. Selisihnya 1, jadi probability A dipilih 0,73. Kalau orang memang memilih A, loss-nya −ln 0,73 = 0,31. Kalau orang justru memilih B, loss-nya 1,31, dan skor keduanya didorong bertukar.

Pilih jawaban yang menurutmu lebih baik. Mesin kecil ini belajar dari pilihanmu dan menunjukkan selera apa yang ia tangkap.

[[widget:selera]]

Perhatikan apa yang terjadi. Mesin tidak tahu **alasanmu**. Ia hanya melihat ciri yang kebetulan ikut di jawaban yang kamu pilih.

## RLHF: mengejar skor, dengan tali pengaman

**Reinforcement learning from human feedback (RLHF)** melatih model supaya jawabannya mendapat reward tinggi, tanpa menjauh dari model awalnya.

[[rumus|\max_\pi \; \mathbb{E}[r(x, y)] - \beta \, \text{KL}(\pi \| \pi_{\text{ref}})|||Kejar skor setinggi mungkin, tapi bayar denda kalau cara bicaranya terlalu jauh dari model asli.|||π | model yang sedang dilatih ;; π ref | model acuan yang dibekukan ;; r(x, y) | skor jawaban y untuk pertanyaan x ;; KL | ukuran seberapa jauh kedua model berbeda ;; β | besar dendanya]]

Tanpa denda itu, model menemukan celah. Reward model hanyalah tiruan dari selera manusia, dan tiruan selalu punya lubang.

### Reward hacking

Kalau penilai cenderung memilih jawaban panjang, model belajar bertele-tele. Kalau penilai senang disetujui, model belajar menjilat, yang dalam riset disebut **sycophancy**. Angkanya naik, mutunya turun. Pola ini dikenal sebagai hukum Goodhart: ukuran yang dijadikan target berhenti menjadi ukuran yang baik.

## DPO: tanpa reward model

RLHF butuh beberapa model berjalan bersamaan dan sering tidak stabil. **Direct preference optimization (DPO)** dari Rafailov dan rekan (2023) menunjukkan bahwa tujuan yang sama bisa dicapai langsung dari pasangan jawaban, dengan loss yang mirip classification biasa.

[[rumus|\mathcal{L} = -\log \sigma\!\left(\beta\left[\log\frac{\pi(y_w)}{\pi_{\text{ref}}(y_w)} - \log\frac{\pi(y_l)}{\pi_{\text{ref}}(y_l)}\right]\right)|||Naikkan kemungkinan jawaban yang menang dibanding yang kalah, dihitung relatif terhadap model acuan.|||y w | jawaban yang dipilih orang ;; y l | jawaban yang tidak dipilih ;; π / π ref | seberapa banyak model berubah dari acuannya ;; β | makin besar, makin dekat ke acuan]]

Di awal, model sama dengan acuannya. Kedua log bernilai nol, jadi loss-nya ln 2 = 0,69. Angka ini berguna untuk memeriksa kodemu sebelum training dimulai.

## Hasil di GPT mini

Di lab, GPT mini diberi tahu bahwa chat yang ditutup dengan "makasih" lebih disukai. Setelah 120 step DPO:

| Model | Chat berisi "makasih" | Loss chat biasa |
|---|---|---|
| Sebelum DPO | 9% | 0,432 |
| DPO, β = 0,05 | 71% | 0,964 |
| DPO, β = 0,2 | 67% | 0,710 |
| DPO, β = 1,0 | 51% | 0,472 |

Selera berhasil diajarkan. Bayarannya terlihat di kolom kanan: makin longgar talinya, makin rusak kemampuan lamanya. β = 1,0 memberi pertukaran yang jauh lebih baik di sini. Hasil ini dari satu seed, jadi perlakukan sebagai petunjuk, bukan hukum.

## Pilihan lain yang perlu kamu tahu

| Cara | Kapan cocok |
|---|---|
| **Best-of-n** | Tanpa training. Buat beberapa jawaban, ambil yang skornya tertinggi. Lebih mahal saat dipakai |
| **Reinforcement learning dengan verifiable reward** | Jawabannya bisa diperiksa program: matematika dan kode. Reward sulit dicurangi |
| **AI feedback** | Model lain yang menilai, dengan aturan tertulis. Murah, tetapi bias penilainya ikut diwariskan |

[[lab:lab15_preferensi|Tulis loss reward model, log probability jawaban, dan loss DPO. Ajari GPT mini berterima kasih, lalu ukur apa yang hilang.]]

## Memeriksa data preferensi

Sebelum menyalahkan algoritmanya, periksa datanya:

- **Kesepakatan antarpenilai.** Hitung kappa seperti di bab 10. Kalau penilai saja tidak sepakat, model tidak punya pola untuk dipelajari.
- **Panjang jawaban.** Hitung seberapa sering yang lebih panjang menang. Kalau 80%, model akan belajar panjang.
- **Siapa penilainya.** Selera dua puluh orang dari satu kota bukan selera semua pengguna.

## Latihan

?? Loss DPO di step pertama adalah 0,69. Apakah ada yang salah?
=> Tidak. Di awal, model sama persis dengan acuannya, jadi kedua log ratio bernilai nol dan loss-nya ln 2 = 0,69. Justru nilai lain di step pertama yang perlu dicurigai.
=! [tidak] Di awal, model masih sama dengan acuannya | ln ?\(?2|sama|acuan|awal|berubah|nol
=? ga, di awal model masih sama kaya acuannya

?? Setelah RLHF, skor reward naik terus, tetapi pengguna mengeluh jawabannya makin bertele-tele. Apa yang terjadi?
=> Reward hacking. Reward model kemungkinan memberi skor lebih tinggi untuk jawaban panjang, dan model mengejar panjang, bukan mutu. Periksa hubungan skor dengan panjang, seimbangkan data preferensinya, dan perkuat denda KL.
=! Reward hacking, model mengejar panjang | hack|curang|celah|goodhart|kejar|ngejar|mengejar|panjang ;; Seimbangkan data atau perkuat denda KL | data|seimbang|\bkl\b|denda|beta|β|penilai
=? reward hacking, modelnya ngejar jawaban panjang. data preferensinya harus diseimbangin

?? Mengapa β yang terlalu kecil berbahaya?
=> Model terlalu bebas menjauh dari acuannya, sehingga kemampuan lamanya rusak. Di lab, β = 0,05 menaikkan loss chat biasa dari 0,432 menjadi 0,964.
=! Model menjauh dan kemampuan lamanya rusak | jauh|rusak|lupa|bebas|hilang|liar
=? modelnya jadi terlalu bebas, kemampuan lamanya rusak
