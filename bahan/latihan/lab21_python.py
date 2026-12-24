"""LAB PYTHON. Variabel, daftar, dictionary, perulangan, fungsi, class, dan NumPy.

"""
import numpy as np
from bantu import Pengecek, tabel


def total_belanja(harga, jumlah):
    """Fungsi menerima masukan dan mengembalikan hasil. Contoh: 25000 dan 3 menjadi 75000."""
    # Petunjuk: pakai return, dan * untuk mengalikan.
    #>
    return harga * jumlah
    #<


def chat_berisi(daftar, kata):
    """Kembalikan daftar chat yang mengandung `kata`. Urutannya tetap."""
    # Petunjuk: buat daftar kosong, ulangi setiap chat dengan for, dan periksa dengan `if kata in chat`.
    #>
    hasil = []
    for chat in daftar:
        if kata in chat:
            hasil.append(chat)
    return hasil
    #<


def hitung_kata(kalimat):
    """Hitung kemunculan setiap kata. Contoh: 'mau kue mau' menjadi {'mau': 2, 'kue': 1}."""
    # Petunjuk: kalimat.split() memecah kalimat. d.get(kata, 0) memberi 0 kalau kata belum ada.
    #>
    d = {}
    for kata in kalimat.split():
        d[kata] = d.get(kata, 0) + 1
    return d
    #<


class Keranjang:
    """Class menyimpan data dan fungsi yang mengolahnya di satu tempat."""

    def __init__(self):
        self.isi = {}

    def tambah(self, nama, jumlah):
        """Tambahkan jumlah ke barang yang sudah ada, atau buat baru."""
        #>
        self.isi[nama] = self.isi.get(nama, 0) + jumlah
        #<

    def total_barang(self):
        #>
        return sum(self.isi.values())
        #<


def rata_per_hari(penjualan):
    """penjualan: array NumPy (hari, produk). Kembalikan rata-rata tiap hari, tanpa for."""
    # Petunjuk: .mean(axis=1) merata-ratakan ke samping.
    #>
    return penjualan.mean(axis=1)
    #<


# ---------------------------------------------------------------- pengecekan
def uji_total():
    assert total_belanja(25000, 3) == 75000


def uji_berisi():
    assert chat_berisi(["mau pesan", "jam buka?", "pesan 2"], "pesan") == ["mau pesan", "pesan 2"]


def uji_hitung():
    assert hitung_kata("mau kue mau") == {"mau": 2, "kue": 1}


def uji_keranjang():
    k = Keranjang(); k.tambah("bolu", 2); k.tambah("bolu", 1); k.tambah("nastar", 4)
    assert k.isi == {"bolu": 3, "nastar": 4} and k.total_barang() == 7


def uji_rata():
    h = rata_per_hari(np.array([[1., 3.], [10., 20.]])); assert h.tolist() == [2, 15]


def eksperimen():
    chat = ["mau pesan bolu 2", "jam buka?", "pesan nastar 1 toples", "udah transfer ya bu", "mau pesan bolu 1 lagi"]
    print(f"  Dari {len(chat)} chat, {len(chat_berisi(chat, 'pesan'))} berisi kata 'pesan'.")
    d = hitung_kata(" ".join(chat)); tabel(["kata", "muncul"], sorted(d.items(), key=lambda x: -x[1])[:4])
    print("\n  Kamu baru saja membuat rule-based system pertamamu. Chat mana yang terlewat?\n")


if __name__ == "__main__":
    p = Pengecek("LAB PYTHON  Dasar yang dipakai di semua bab")
    p.cek("fungsi", uji_total)
    p.cek("daftar dan perulangan", uji_berisi)
    p.cek("dictionary", uji_hitung)
    p.cek("class", uji_keranjang)
    p.cek("NumPy", uji_rata)
    if p.semua_lulus():
        eksperimen()
