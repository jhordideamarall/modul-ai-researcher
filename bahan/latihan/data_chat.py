"""Pembuat data chat sintetis untuk usaha kecil fiktif. Tidak ada data pelanggan asli.

Setiap baris punya `kelompok` (pola kalimat asalnya). Kelompok inilah kunci pelajaran data leakage di lab 10.
"""
import random

PRODUK = ["kue ulang tahun", "facial", "kursus inggris", "sewa kamera", "potong rambut", "hampers",
          "servis ac", "foto wisuda", "kelas yoga", "cuci sepatu", "makeup", "katering"]
HARI = ["besok", "lusa", "sabtu", "minggu", "senin", "nanti sore", "tanggal 12", "akhir pekan"]
JAM = ["jam 9", "jam 10", "jam 1", "jam 3", "jam 5 sore", "abis maghrib"]
SAPA = ["kak ", "min ", "halo ", "permisi ", "sis ", "", "", ""]
AKHIR = ["", "", " ya", " dong", " kak", " min", " makasih"]

POLA = {
    "beli": ["mau booking {p} {h} {j}", "aku ambil {p} yang tadi", "transfer kemana buat {p}",
             "jadi ya {p} {h}", "daftarin aku {p} {h}", "udah aku transfer buat {p}",
             "order {p} satu {h}", "fix {p} {h} {j}", "kirim nomor rekening mau dp {p}",
             "tolong slotin aku {p} {j}"],
    "tanya": ["berapa harga {p}", "{p} ada promo nggak", "{p} berapa lama prosesnya",
              "bedanya {p} biasa sama premium apa", "pricelist {p} boleh", "{p} aman nggak buat pemula",
              "lokasi {p} dimana", "{h} masih buka buat {p}", "{p} bisa dicicil", "minta contoh hasil {p}"],
    "lain": ["{p} kemarin hasilnya mengecewakan", "kok admin {p} belum balas", "aku mau batalin {p} {h}",
             "refund {p} gimana prosesnya", "ada lowongan di bagian {p}", "mau nawarin kerja sama soal {p}",
             "nota {p} belum aku terima", "salah kirim maaf bukan soal {p}", "jadwal {p} {h} aku undur",
             "barangku ketinggalan pas {p}"],
}
LABEL = list(POLA)
SINGKAT = {"nggak": "gak", "yang": "yg", "sudah": "udh", "udah": "udh", "berapa": "brp", "dimana": "dmn",
           "gimana": "gmn", "buat": "bwt", "belum": "blm", "banget": "bgt", "aku": "ak"}


def buat_chat(n, seed=0):
    r = random.Random(seed)
    data = []
    for _ in range(n):
        label = r.choice(LABEL)
        nomor = r.randrange(len(POLA[label]))
        isi = POLA[label][nomor].format(p=r.choice(PRODUK), h=r.choice(HARI), j=r.choice(JAM))
        kata = [SINGKAT[k] if k in SINGKAT and r.random() < .4 else k for k in isi.split()]
        teks = (r.choice(SAPA) + " ".join(kata) + r.choice(AKHIR)).strip()
        data.append({"teks": teks, "label": label, "kelompok": f"{label}-{nomor}"})
    return data


def korpus(n=12000, seed=0):
    """Teks panjang untuk melatih language model: satu chat per baris."""
    return "\n".join(d["teks"] for d in buat_chat(n, seed)) + "\n"
