# Labeling guideline: niat chat (versi 1)

Pertanyaan untuk annotator: apa niat UTAMA pengirim saat mengirim chat ini?

| Label | Definisi | Contoh |
|---|---|---|
| beli | Sudah memutuskan: memesan, menjadwalkan, membayar, meminta cara bayar | "kirim norek nya kak" |
| tanya | Calon pembeli yang mencari informasi atau menimbang | "bisa cicil ga?" |
| lain | Keluhan, pembatalan, urusan setelah beli, lowongan, penawaran, spam, salam | "resi nya mana kak" |

## Kasus batas
- Ada niat beli dan pertanyaan sekaligus: pilih `beli` bila keputusan membeli sudah jelas ("aku mau yang tadi, bayarnya bisa qris?").
- Mengubah jadwal yang sudah ada: `lain`.
- Menanyakan ketersediaan tanpa komitmen: `tanya`.
- Tidak bisa diputuskan: beri tanda `ragu`, jangan menebak.

## Prosedur
1. Dua annotator bekerja terpisah pada 50 contoh yang sama.
2. Hitung kappa. Di bawah 0,7: bahas perbedaan, perbarui bagian kasus batas, ulangi dengan 50 contoh baru.
3. Catat setiap perubahan pedoman beserta tanggalnya.
