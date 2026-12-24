# Cara berpikir peneliti
> Kebiasaan yang membedakan riset dari sekadar mencoba-coba.

Engineer bertanya "bagaimana membuatnya jalan?". Peneliti bertanya "apa yang benar, dan bagaimana aku tahu kalau aku salah?". Kode yang kamu tulis bisa sama persis. Yang berbeda adalah pertanyaan yang dijawab oleh kode itu.

## Dari topik menjadi pertanyaan

Topik belum bisa diteliti. Pertanyaan yang baik menyebut apa yang dibandingkan, diukur dengan apa, dan pada kondisi apa.

| Tingkat | Contoh |
|---|---|
| Topik | LLM untuk bahasa Indonesia |
| Pertanyaan kabur | Apakah LLM bagus untuk chat bahasa Indonesia? |
| Pertanyaan riset | Seberapa besar accuracy klasifikasi niat turun ketika chat formal diubah menjadi chat bersingkatan, dengan makna yang sama? |
| Hypothesis | Accuracy turun lebih dari 5 poin, dan penurunannya lebih besar pada model kecil |

Hypothesis di baris terakhir bisa salah. Itu justru syaratnya. Kalau tidak ada hasil yang bisa membantahnya, kamu sedang menulis opini.

## Empat unsur eksperimen

**Variabel bebas** adalah satu hal yang sengaja kamu ubah. Pada contoh di atas: gaya tulisan.

**Variabel terikat** adalah hal yang kamu ukur: accuracy.

**Kontrol** adalah semua hal lain yang harus tetap sama: soal, prompt, model, dan temperature.

**Baseline** adalah pembanding. Accuracy 80% tidak berarti apa-apa sampai kamu tahu bahwa selalu menebak kelas terbanyak sudah memberi 75%.

:::penting Ubah satu hal pada satu waktu
Kalau kamu mengganti prompt dan model sekaligus lalu hasilnya naik, kamu tidak tahu penyebabnya. Ini kesalahan paling umum, dan biasanya terjadi karena terburu-buru.
:::

## Confounder

Confounder adalah penyebab lain yang ikut berubah bersama variabelmu. Misalkan chat bersingkatan kebetulan juga lebih pendek. Kalau accuracy turun, penyebabnya singkatan atau panjang teks? Cara mengatasinya: buat pasangan dengan panjang serupa, atau ukur panjang dan masukkan ke analisis.

Sebelum menjalankan eksperimen, tulis tiga penjelasan lain yang bisa menghasilkan angka yang sama. Rancang eksperimen supaya ketiganya bisa disingkirkan.

## Menulis prediksi lebih dulu

Setelah melihat hasil, otak kita cepat merasa "sudah kuduga". Karena itu tulis prediksi, metric utama, dan aturan keputusan **sebelum** eksperimen berjalan. Namanya preregistration. Formulirnya ada di bawah.

Isinya cukup lima baris: pertanyaan, prediksi dengan angka, metric utama, jumlah data, dan hasil seperti apa yang akan membuatmu berubah pikiran.

[[template:prapendaftaran|Formulir tebakan]]

## Catatan eksperimen

Setiap run dicatat, termasuk yang gagal: tanggal, versi kode, konfigurasi, seed, hasil, dan satu kalimat pelajaran. Tanpa catatan ini kamu akan mengulang eksperimen gagal yang sama. Pakai tabel ini.

[[template:log-eksperimen|Tabel catatan percobaan]]

## Latihan

?? Ubah menjadi pertanyaan riset: "Apakah prompt panjang lebih baik?"
=> Salah satu versi: "Pada klasifikasi niat 300 chat, apakah menambah lima contoh ke dalam prompt menaikkan macro-F1 dibanding prompt tanpa contoh, pada model dan temperature yang sama?" Versi ini menyebut perubahan, metric, data, dan kontrol.
=! Yang diubah dan pembandingnya | banding|versus|\bvs\b|daripada|tanpa contoh|pendek ;; Ukuran yang dipakai | accuracy|akurasi|f1|metric|metrik|skor|loss|persen|jumlah benar ;; Data yang diuji | chat|soal|data|tugas|classification|klasifikasi
=? apakah prompt 500 kata memberi akurasi lebih tinggi dibanding 50 kata pada 200 soal yang sama

?? Sebuah tim melaporkan bahwa chatbot barunya menaikkan penjualan 20% di bulan Desember dibanding November. Sebutkan dua confounder.
=> Musim belanja akhir tahun dan promo Desember. Contoh lain: anggaran iklan yang berubah atau stok baru. Rancangan yang lebih kuat adalah membagi pelanggan secara acak pada periode yang sama, sebagian ke chatbot lama dan sebagian ke chatbot baru.
=! Musim akhir tahun | musim|akhir tahun|libur|natal|tahun baru|harbolnas|12\.12 ;; Promo, iklan, atau stok | promo|diskon|iklan|\bads\b|anggaran|stok|barang baru|produk baru|harga|cashback
=? desember musim liburan, terus banyak diskon

?? Mengapa hasil negatif tetap berguna?
=> Karena ia mempersempit kemungkinan, asalkan eksperimennya cukup kuat untuk mendeteksi efek yang dicari. Tidak menemukan efek pada 30 contoh hampir tidak memberi tahu apa pun. Pada 3.000 contoh, itu informasi penting. Hitungannya ada di bab 9.
=! Mempersempit kemungkinan | persempit|berhasil|bekerja|coret|hemat|ngulang|mengulang|kemungkinan|pelajaran|belajar ;; Syaratnya, eksperimennya cukup kuat | cukup|kuat|power|jumlah|banyak|sample|sampel|besar
=? biar orang lain ga ngulang kesalahan yang sama, asal datanya cukup banyak
