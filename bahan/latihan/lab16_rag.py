"""LAB 16. RAG: memotong dokumen, mencari, menggabungkan, dan mengukur pencariannya.

"""
import math
from collections import Counter
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from bantu import Pengecek, tabel


def potong(teks, ukuran, tumpang):
    """Potong teks per kata. Potongan bersebelahan berbagi `tumpang` kata supaya kalimat di batasnya tidak hilang."""
    #>
    k, hasil, i = teks.split(), [], 0
    while True:
        hasil.append(" ".join(k[i:i + ukuran]))
        if i + ukuran >= len(k):
            return hasil
        i += ukuran - tumpang
    #<


def bm25(tanya, dokumen, k1=1.5, b=0.75):
    """Skor BM25 setiap dokumen untuk satu pertanyaan. Kembalikan array sepanjang jumlah dokumen."""
    # Petunjuk: idf = ln(1 + (N - df + 0,5) / (df + 0,5)); tf dihaluskan dengan k1 dan panjang dokumen.
    #>
    D = [d.lower().split() for d in dokumen]
    N, rata = len(D), sum(map(len, D)) / len(D)
    skor = np.zeros(N)
    for kata in tanya.lower().split():
        df = sum(kata in d for d in D)
        idf = math.log(1 + (N - df + .5) / (df + .5))
        for i, d in enumerate(D):
            tf = d.count(kata)
            skor[i] += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(d) / rata))
    return skor
    #<


def recall_at_k(peringkat, benar, k):
    """Bagian pertanyaan yang dokumen benarnya muncul di k teratas. peringkat: daftar indeks per pertanyaan."""
    #>
    return sum(b in list(p[:k]) for p, b in zip(peringkat, benar)) / len(benar)
    #<


def mrr(peringkat, benar):
    """Mean reciprocal rank: rata-rata dari 1 / posisi dokumen yang benar."""
    #>
    return sum(1 / (list(p).index(b) + 1) for p, b in zip(peringkat, benar)) / len(benar)
    #<


def gabung_rrf(daftar, k=60):
    """Reciprocal rank fusion: jumlahkan 1 / (k + posisi) dari beberapa peringkat, lalu urutkan lagi."""
    #>
    skor = Counter()
    for p in daftar:
        for posisi, d in enumerate(p, 1):
            skor[int(d)] += 1 / (k + posisi)
    return [d for d, _ in skor.most_common()]
    #<


# ---------------------------------------------------------------- pengecekan
def uji_potong():
    assert potong("a b c d e f g", 4, 1) == ["a b c d", "d e f g"]
    assert potong("a b", 4, 1) == ["a b"], "teks pendek tetap satu potong"


def uji_bm25():
    s = bm25("kue keju", ["kue cokelat enak", "keju kue keju", "jam buka toko"])
    assert s.argmax() == 1 and s[2] == 0
    s = bm25("kue", ["kue", "kue " + "kata " * 30]); assert s[0] > s[1], "dokumen panjang harus mendapat skor lebih kecil"


def uji_ukuran():
    p = [[0, 1, 2], [2, 1, 0]]; assert recall_at_k(p, [0, 1], 1) == .5 and recall_at_k(p, [0, 1], 2) == 1
    assert abs(mrr(p, [0, 1]) - .75) < 1e-9


def uji_rrf():
    assert gabung_rrf([[0, 1, 2], [1, 2, 0]])[0] == 1, "dokumen yang konsisten di atas harus menang"


DOKUMEN = ["Toko buka setiap hari pukul 08.00 sampai 21.00. Hari besar tutup.", "Pesanan kue ulang tahun paling lambat dua hari sebelum tanggal pengambilan.",
           "Ongkos kirim dihitung dari jarak. Gratis untuk radius tiga kilometer.", "Pembayaran bisa lewat transfer bank, QRIS, atau tunai di toko.",
           "Pembatalan sehari sebelum pengambilan dikenakan potongan setengah dari uang muka.", "Brownies tahan tiga hari di suhu ruang dan tujuh hari di kulkas.",
           "Semua kue mengandung telur dan susu. Beberapa menu mengandung kacang.", "Tersedia gula rendah kalori untuk pesanan khusus.",
           "Kue yang rusak saat diterima diganti baru bila dilaporkan dengan foto di hari yang sama.", "Tulisan di atas kue gratis, maksimal dua puluh huruf.",
           "Alamat toko di Jalan Melati nomor 12, sebelah apotek.", "Pesanan di atas seratus kotak mendapat harga khusus."]
TANYA = [("jam berapa toko buka", 0), ("minggu malam masih buka?", 0), ("pesan kue ulang tahun berapa hari sebelumnya", 1), ("kalau mendadak buat besok bisa", 1),
         ("ongkos kirim berapa", 2), ("diantar ke rumah bayar lagi nggak", 2), ("bisa bayar pakai qris", 3), ("cara pembayarannya gimana", 3),
         ("kalau batal uangnya balik?", 4), ("pembatalan kena potongan berapa", 4), ("brownies tahan berapa lama", 5), ("bisa disimpan di kulkas sampai kapan", 5),
         ("ada kacang nggak", 6), ("anakku alergi susu", 6), ("ada yang rendah gula", 7), ("ibu saya diabetes, aman?", 7),
         ("kuenya penyok pas diterima", 8), ("kue rusak bisa diganti", 8), ("bisa ditulisin nama?", 9), ("tulisan di kue bayar lagi", 9),
         ("alamat tokonya dimana", 10), ("patokannya apa", 10), ("pesan 150 kotak ada diskon", 11), ("beli banyak lebih murah?", 11)]


def eksperimen():
    benar = [b for _, b in TANYA]
    urut = lambda S: [list(np.argsort(-s, kind="stable")) for s in S]
    A = urut([bm25(q, DOKUMEN) for q, _ in TANYA])
    v = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)).fit(DOKUMEN)
    B = urut((v.transform([q for q, _ in TANYA]) @ v.transform(DOKUMEN).T).toarray())
    C = [gabung_rrf([a, b]) for a, b in zip(A, B)]
    print("  24 pertanyaan, 12 dokumen"); tabel(["pencarian", "recall@1", "recall@3", "MRR"], [[n, f"{recall_at_k(P, benar, 1):.0%}", f"{recall_at_k(P, benar, 3):.0%}", f"{mrr(P, benar):.2f}"]
          for n, P in (("BM25 (kata persis)", A), ("vector potongan huruf", B), ("gabungan RRF", C))])
    print("\n  Yang tidak ditemukan di 3 teratas oleh gabungan:")
    for (q, b), p in zip(TANYA, C):
        if b not in p[:3]: print(f"   - {q!r} seharusnya: {DOKUMEN[b][:48]}...")
    print("\n  Pertanyaan: kata apa yang harus dipahami mesin supaya pertanyaan ini ketemu? Itulah tugas embedding model.\n")


if __name__ == "__main__":
    p = Pengecek("LAB 16  RAG dan pencarian")
    p.cek("memotong dokumen", uji_potong)
    p.cek("BM25", uji_bm25)
    p.cek("recall@k dan MRR", uji_ukuran)
    p.cek("reciprocal rank fusion", uji_rrf)
    if p.semua_lulus():
        eksperimen()
