# Sumber dan glosarium
> Bacaan pendamping yang dipilih, dan arti istilah dalam satu kalimat.

## Bacaan pendamping per bab

Cukup satu sumber per bab. Untuk bab Lanjut, baca abstrak dan gambar utamanya dulu.

| Bab | Sumber | Mengapa |
|---|---|---|
| 1 | [3Blue1Brown: Linear Algebra](https://www.3blue1brown.com/topics/linear-algebra) | Intuisi visual vector dan matrix |
| 1 sampai 3 | [Mathematics for Machine Learning](https://mml-book.github.io/) | Buku gratis untuk rujukan rumus |
| 4 | [3Blue1Brown: Neural Networks](https://www.3blue1brown.com/topics/neural-networks) | Backpropagation dalam gambar |
| 4 sampai 7 | [Karpathy: Zero to Hero](https://karpathy.ai/zero-to-hero.html) | Membangun GPT dari nol lewat video |
| 5 | [A Recipe for Training Neural Networks](https://karpathy.github.io/2019/04/25/recipe/) | Kebiasaan training yang benar |
| 5 | [PyTorch: Learn the Basics](https://docs.pytorch.org/tutorials/beginner/basics/intro.html) | Tutorial resmi |
| 7 | [Attention Is All You Need](https://arxiv.org/abs/1706.03762) | Paper asli transformer |
| 7 | [nanoGPT](https://github.com/karpathy/nanoGPT) | Kode GPT yang ringkas dan bisa dibaca |
| 8 | [Hugging Face LLM Course](https://huggingface.co/learn/llm-course) | Ekosistem model terbuka |
| 9 | [Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640) | Statistik khusus evaluation LLM |
| 10 | [Leakage and the Reproducibility Crisis](https://reproducible.cs.princeton.edu/) | Data leakage di riset nyata |
| 11 | [How to Read a Paper](https://web.stanford.edu/class/ee384m/Handouts/HowtoReadPaper.pdf) | Metode tiga tahap dari Keshav |
| 11 | [TinyStories](https://arxiv.org/abs/2305.07759) | Riset model kecil yang bisa ditiru |
| 12 | [IndoNLU](https://arxiv.org/abs/2009.05387), [NusaX](https://arxiv.org/abs/2205.15960), [IndoMMLU](https://arxiv.org/abs/2310.04928) | Benchmark bahasa Indonesia yang sudah ada |
| Lanjut 1 | [RoFormer](https://arxiv.org/abs/2104.09864), [GQA](https://arxiv.org/abs/2305.13245), [LLM.int8()](https://arxiv.org/abs/2208.07339), [Mixtral](https://arxiv.org/abs/2401.04088) | Posisi, key dan value bersama, quantization, mixture of experts |
| Lanjut 2 | [Scaling Laws](https://arxiv.org/abs/2001.08361), [Chinchilla](https://arxiv.org/abs/2203.15556) | Hubungan ukuran, data, dan loss |
| Lanjut 3 | [InstructGPT](https://arxiv.org/abs/2203.02155), [DPO](https://arxiv.org/abs/2305.18290) | Belajar dari pilihan manusia |
| Lanjut 4 | [RAG](https://arxiv.org/abs/2005.11401), [Lost in the Middle](https://arxiv.org/abs/2307.03172) | Paper asli RAG, dan pengaruh letak informasi |
| Lanjut 5 | [ReAct](https://arxiv.org/abs/2210.03629), [Prompt injection](https://arxiv.org/abs/2302.12173), [OWASP LLM01](https://genai.owasp.org/llmrisk2023-24/llm01-24-prompt-injection/) | Loop agent dan pengamannya |
| Lanjut 6 | [Control Tasks](https://arxiv.org/abs/1909.03368), [IOI circuit](https://arxiv.org/abs/2211.00593), [Batas patching](https://arxiv.org/abs/2311.17030) | Probing dan circuit yang teruji |
| Lanjut 7 | [ViT](https://arxiv.org/abs/2010.11929), [CLIP](https://arxiv.org/abs/2103.00020), [DDPM](https://arxiv.org/abs/2006.11239) | Gambar sebagai token, pasangan teks, dan diffusion |
| Lanjut 8 | [Calibration](https://arxiv.org/abs/1706.04599), [Extracting Training Data](https://arxiv.org/abs/2012.07805) | Keyakinan model dan data yang terhafal |
| Lanjutan | [Dive into Deep Learning](https://d2l.ai/) | Buku interaktif lengkap |
| Lanjutan | [ARENA](https://www.arena.education/) | Latihan interpretability dan keamanan AI |
| Independent | [EleutherAI](https://www.eleuther.ai/), [MATS](https://www.matsprogram.org/), [Endorsement arXiv](https://info.arxiv.org/help/endorsement.html) | Komunitas, fellowship, publikasi |

## Glosarium

| Istilah | Arti |
|---|---|
| Ablation | Melepas satu komponen untuk mengukur sumbangannya |
| Activation patching | Menempel isi satu bagian model ke jalannya kalimat lain untuk menguji sebab-akibat |
| Agent | Model yang memilih aksi, melihat hasilnya, lalu melanjutkan |
| Baseline | Pembanding sederhana yang harus dikalahkan |
| Batch | Sekumpulan contoh yang diproses bersama |
| BM25 | Rumus standar pencarian kata |
| Calibration | Seberapa cocok keyakinan model dengan kenyataannya |
| Canary | Rahasia palsu di training data untuk menguji hafalan |
| Causal mask | Penghalang agar token tidak melihat masa depan |
| Chunk | Potongan dokumen untuk pencarian |
| Cross-entropy | Rata-rata minus log probability untuk jawaban benar |
| Data leakage | Informasi uji yang ikut masuk ke proses latih |
| Diffusion | Membuat data dengan membersihkan noise sedikit demi sedikit |
| DPO | Belajar langsung dari pasangan jawaban yang disukai dan tidak |
| Embedding | Vector yang mewakili token atau teks |
| Epoch | Satu putaran penuh melalui training data |
| Fine-tuning | Melatih lanjut model yang sudah jadi pada data baru |
| FLOP | Satu operasi hitung. Dipakai untuk mengukur biaya training |
| Gradient accumulation | Menjumlahkan gradient beberapa batch kecil sebelum memperbarui weight |
| Gradient | Vector derivative loss terhadap semua parameter |
| Kappa | Kesepakatan annotator setelah dikurangi kebetulan |
| Kontaminasi | Soal benchmark yang sudah ada di data pretraining |
| KV cache | Simpanan key dan value supaya tidak dihitung ulang |
| Logit | Skor mentah sebelum softmax |
| LoRA | Fine-tuning hemat dengan koreksi berank rendah |
| Mixture of experts | Beberapa MLP, dan hanya sebagian yang dipakai untuk tiap token |
| Overfitting | Bagus di training data, buruk di data baru |
| Patch | Kotak kecil gambar yang diperlakukan sebagai token |
| Perplexity | Eksponen dari cross-entropy |
| Power | Probability mendeteksi efek yang memang ada |
| Preregistration | Menulis prediksi dan rencana sebelum melihat hasil |
| Probe | Classifier sederhana untuk memeriksa isi sebuah layer |
| Prompt injection | Perintah palsu yang diselipkan di dalam data |
| Quantization | Menyimpan weight dengan bit yang lebih sedikit |
| RAG | Mencari dokumen dulu, lalu menjawab berdasarkan isinya |
| Recall@k | Persentase dokumen benar yang masuk k teratas |
| Red teaming | Sengaja mencari cara membuat model gagal |
| Residual | Jalur pintas yang menambahkan masukan ke keluaran |
| Reward hacking | Mengejar skor tanpa memenuhi maksudnya |
| Reward model | Model yang memberi nilai pada jawaban |
| RoPE | Posisi token sebagai putaran query dan key |
| Scaling law | Pola turunnya loss saat model, data, atau komputasi bertambah |
| Seed | Angka awal yang menentukan keacakan |
| Token | Potongan teks terkecil yang diproses model |
