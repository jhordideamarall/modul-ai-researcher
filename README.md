# Modul AI Researcher

Kelas interaktif berbahasa Indonesia tentang cara kerja AI dan pekerjaan AI researcher.

**[Buka kelasnya](https://jhordideamarall.github.io/modul-ai-researcher/)**

Bu Ratna punya toko kue dan 187 chat yang belum dibalas. Kamu membantunya membuat AI, dari tebakan pertama sampai GPT kecil yang bekerja di browser.

| Bagian | Isi | Untuk siapa |
|---|---|---|
| Cerita | 12 bab dengan permainan | Siapa pun, tanpa coding |
| Praktik | Python dari nol, matematika, neural network, transformer, evaluation | Yang ingin membuatnya sendiri |
| Tingkat lanjut | LLM modern, training skala besar, RLHF dan DPO, RAG, agent, interpretability, diffusion, safety | Yang ingin memahami riset sekarang |

Ada 21 latihan coding dengan penguji otomatis. Bisa dikerjakan di Google Colab, Terminal Mac, atau PowerShell Windows.

## Mengubah isinya

Naskahnya ada di folder `bahan/`. Setiap perubahan di branch `main` otomatis dirakit dan diterbitkan oleh GitHub Actions. Untuk melihat hasilnya di komputer sendiri:

```bash
uv run --no-project --with markdown --with latex2mathml --with pygments bahan/rakit.py
```

Lalu buka `index.html`.

Tokoh, toko, dan semua chat adalah rekaan. Huruf Manrope memakai lisensi SIL Open Font License.

Dibuat oleh **Jhordi Deamarall**, 2026.
