# Python dari nol
> Bahasa untuk memberi perintah ke komputer. Setelah bab ini kamu bisa membaca semua kode di modul ini.

## Variabel: memberi nama

Program adalah daftar perintah yang dijalankan dari atas ke bawah. **Variabel** adalah nama untuk sebuah nilai, supaya bisa dipakai lagi.

```python
harga = 25000            # int, bilangan bulat
diskon = 0.1             # float, bilangan pecahan. Python memakai titik
nama = "bolu pandan"     # str, teks
lunas = True             # bool, benar atau salah

bayar = harga * (1 - diskon)
print(nama, bayar)       # bolu pandan 22500.0
```

Tanda `=` berarti "simpan ke nama ini". Untuk bertanya "apakah sama?", dipakai `==`. Tulisan setelah `#` adalah catatan untuk manusia, komputer melewatinya.

## List dan perulangan

**List** menyimpan banyak nilai berurutan. Nomor urutnya mulai dari **0**, dan `-1` berarti yang terakhir. `for` mengulang perintah untuk setiap isi list.

```python
pesanan = [3, 1, 4]
print(pesanan[0], pesanan[-1], len(pesanan))   # 3 4 3

total = 0
for jumlah in pesanan:
    total = total + jumlah
print(total)   # 8
```

Baris yang menjorok ke dalam adalah isi perulangan. Di Python, jarak menjorok ini bagian dari aturan, bukan hiasan.

Jalankan perulangan itu satu langkah demi satu langkah. Perhatikan nilai `jumlah` dan `total` berubah di setiap putaran.

[[widget:jejak]]

## Mengambil keputusan

`if` menjalankan perintah hanya kalau syaratnya benar. `elif` memeriksa syarat berikutnya, dan `else` menampung sisanya.

```python
chat = "mau pesan bolu 2"

if "pesan" in chat:
    print("pesanan")       # baris ini yang jalan
elif "?" in chat:
    print("pertanyaan")
else:
    print("lainnya")
```

Kamu sudah melihat kelemahan aturan seperti ini di bagian cerita. "Pesananku belum datang" juga mengandung kata "pesan".

## Dictionary: mencari lewat nama

**Dictionary** menyimpan pasangan kunci dan nilai. Mesin memakainya untuk menghitung kata, menyimpan pengaturan, dan menukar huruf menjadi angka.

```python
stok = {"brownies": 12, "nastar": 0}
print(stok["brownies"])        # 12
stok["donat"] = 6              # menambah isi baru
print(stok.get("lemper", 0))   # 0, karena lemper tidak ada

for nama, jumlah in stok.items():
    print(nama, jumlah)
```

`stok["lemper"]` akan berhenti dengan `KeyError`. `.get()` lebih aman karena kamu menentukan nilai cadangannya.

## Fungsi: mesin kecil yang bisa dipakai ulang

**Fungsi** menerima masukan, mengerjakan sesuatu, lalu mengembalikan hasil lewat `return`. Hampir semua latihan di modul ini memintamu mengisi sebuah fungsi.

```python
def ongkir(jarak_km, gratis_sampai=3):
    if jarak_km <= gratis_sampai:
        return 0
    return (jarak_km - gratis_sampai) * 5000

print(ongkir(2))      # 0
print(ongkir(7))      # 20000
print(ongkir(7, 5))   # 10000
```

`gratis_sampai=3` adalah nilai bawaan. Ia dipakai kalau pemanggil tidak mengisinya. Setelah `return`, fungsi langsung selesai.

### Fungsi pendek

`lambda` adalah fungsi satu baris tanpa nama. **List comprehension** membuat list baru dari list lama.

```python
kuadrat = lambda x: x * x
print([kuadrat(n) for n in [1, 2, 3]])          # [1, 4, 9]
print([n for n in [1, 2, 3, 4] if n % 2 == 0])  # [2, 4]
```

## Class: data dan fungsinya jadi satu

**Class** adalah cetakan. Setiap benda yang dibuat dari cetakan itu punya datanya sendiri. Di bab 4 kamu akan membuat class `Nilai` yang bisa menghitung derivative-nya sendiri, dan setiap model di PyTorch adalah class.

```python
class Kasir:
    def __init__(self):        # dijalankan saat Kasir() dibuat
        self.uang = 0

    def terima(self, jumlah):
        self.uang = self.uang + jumlah

pagi = Kasir()
pagi.terima(50000)
pagi.terima(20000)
print(pagi.uang)   # 70000
```

`self` berarti "benda ini sendiri". `pagi.uang` milik kasir pagi, dan tidak bercampur dengan kasir lain.

## NumPy: menghitung banyak angka sekaligus

AI menghitung jutaan angka. Mengulangnya dengan `for` terlalu lambat, jadi kita memakai **NumPy**. Satu perintah berlaku untuk seluruh tabel angka, yang disebut **array**.

```python
import numpy as np

jual = np.array([[3, 1, 4],      # hari pertama: tiga produk
                 [2, 5, 0]])     # hari kedua
print(jual.shape)          # (2, 3): 2 baris, 3 kolom
print(jual * 2)            # semua angka dikali 2
print(jual.sum(axis=0))    # [5 6 4], jumlah ke bawah, per produk
print(jual.sum(axis=1))    # [8 7], jumlah ke samping, per hari
print(jual[0, 2])          # 4, baris 0 kolom 2
print(jual[:, 1])          # [1 5], semua baris di kolom 1
```

`shape` adalah hal pertama yang diperiksa saat kodemu bermasalah. Sebagian besar kesalahan di bab berikutnya adalah salah bentuk, bukan salah rumus.

PyTorch, yang dipakai mulai bab 4, cara menulisnya hampir sama. Array-nya disebut **tensor**, dan ia bisa menghitung gradient otomatis.

## Membaca pesan error

Pesan error terlihat galak, tapi ia menunjukkan tempat yang salah. Baca **baris paling bawah** dulu, lalu cari nomor barisnya.

| Pesan | Artinya | Yang diperiksa |
|---|---|---|
| `SyntaxError` | Tulisannya tidak sah | Kurung, tanda kutip, atau titik dua yang kurang |
| `IndentationError` | Jarak menjorok tidak rapi | Pakai empat spasi, jangan dicampur tab |
| `NameError` | Nama belum dikenal | Salah ketik, atau belum dibuat |
| `TypeError` | Jenis nilainya tidak cocok | Misalnya menjumlahkan teks dengan angka |
| `IndexError` | Nomor urut di luar isi | Ingat, list berisi 3 punya nomor 0 sampai 2 |
| `ValueError: shapes` | Bentuk array tidak cocok | Cetak `.shape` keduanya |
| `ModuleNotFoundError` | Paketnya belum terpasang | Nama paket, atau tempat menjalankannya |

Kalau masih bingung, sisipkan `print()` sebelum baris yang rusak dan lihat isi variabelnya. Cara ini juga dipakai peneliti berpengalaman.

[[lab:lab21_python|Isi lima bagian: fungsi, list, dictionary, class, dan NumPy. Semuanya muncul lagi di bab berikutnya.]]

## Latihan

?? `a = [10, 20, 30]`. Berapa nilai `a[1]`, dan apa yang terjadi kalau kamu menulis `a[3]`?
=> `a[1]` adalah 20 karena nomor urut mulai dari 0. `a[3]` menghasilkan `IndexError`, karena nomor terakhirnya 2.
=! Nilai a[1] adalah 20 | #20 ;; a[3] menghasilkan error | error|eror|tidak ada|ga ada|nggak ada|di luar|gagal
=? 20, terus a[3] error

?? Sebuah array berukuran (7, 24) berisi jumlah chat selama 7 hari, per jam. Bagaimana cara mendapat total chat setiap hari, dan apa `shape` hasilnya?
=> Pakai `.sum(axis=1)`, yaitu menjumlahkan ke samping sepanjang jam. Hasilnya berukuran (7,), satu angka untuk setiap hari.
=! Jumlahkan dengan axis=1 | axis ?=? ?1|samping|per jam|sepanjang jam ;; Hasilnya 7 angka | \b7\b|tujuh
=? jual.sum(axis=1) hasilnya (7,)

?? Kapan kamu memakai `d.get("bolu", 0)` dan bukan `d["bolu"]`?
=> Saat kuncinya mungkin belum ada, misalnya ketika menghitung kata yang baru pertama muncul. `d["bolu"]` akan berhenti dengan `KeyError`, sedangkan `.get` memberi nilai cadangan 0.
=! Saat kuncinya mungkin belum ada | belum|tidak ada|ga ada|nggak ada|gak ada|error|eror|cadangan|default|pertama
=? kalau bolu nya belum tentu ada di dict
