"""LAB 01. Linear algebra yang benar-benar dipakai di language model.

"""
import numpy as np
from bantu import Pengecek, tabel


def dot(a, b):
    """Dot product dua vector 1D TANPA np.dot atau @."""
    # Petunjuk: kalikan per elemen, lalu jumlahkan.
    #>
    return float(np.sum(a * b))
    #<


def kemiripan_kosinus(a, b):
    """cos(a, b) = a.b / (|a| |b|). Nilainya antara -1 dan 1."""
    # Petunjuk: panjang vector = akar dari dot(a, a).
    #>
    return dot(a, b) / (np.sqrt(dot(a, a)) * np.sqrt(dot(b, b)))
    #<


def kali_matriks(A, B):
    """Matrix multiplication (n,k) x (k,m) -> (n,m) memakai loop dan dot() milikmu."""
    # Petunjuk: elemen [i, j] = dot(baris i dari A, kolom j dari B).
    #>
    n, k = A.shape
    k2, m = B.shape
    assert k == k2, "dimensi dalam harus sama"
    return np.array([[dot(A[i], B[:, j]) for j in range(m)] for i in range(n)])
    #<


def paling_mirip(kueri, matriks, k=2):
    """Indeks k baris `matriks` yang paling mirip dengan `kueri` (kosinus), urut menurun.

    Kerjakan tanpa loop: normalisasi semua baris, lalu satu matrix multiplication-vector.
    """
    #>
    baris = matriks / np.linalg.norm(matriks, axis=1, keepdims=True)
    q = kueri / np.linalg.norm(kueri)
    return np.argsort(-(baris @ q))[:k]
    #<


def aproksimasi_rank(W, r):
    """Approximation rank-r terbaik dari W memakai SVD. Ini ide di balik LoRA."""
    # Petunjuk: U, S, Vt = np.linalg.svd(W, full_matrices=False), simpan r komponen pertama.
    #>
    U, S, Vt = np.linalg.svd(W, full_matrices=False)
    return (U[:, :r] * S[:r]) @ Vt[:r]
    #<


# ---------------------------------------------------------------- pengecekan
def uji_dot():
    assert abs(dot(np.array([1., 2, 3]), np.array([4., 5, 6])) - 32) < 1e-9, "1*4 + 2*5 + 3*6 harus 32"


def uji_kosinus():
    a = np.array([1., 0])
    assert abs(kemiripan_kosinus(a, np.array([5., 0])) - 1) < 1e-9, "searah harus 1, berapa pun panjangnya"
    assert abs(kemiripan_kosinus(a, np.array([0., 2]))) < 1e-9, "tegak lurus harus 0"


def uji_matriks():
    r = np.random.default_rng(0)
    A, B = r.normal(size=(3, 4)), r.normal(size=(4, 2))
    assert np.allclose(kali_matriks(A, B), A @ B), "tidak sama dengan A @ B"


def uji_mirip():
    r = np.random.default_rng(1)
    M = r.normal(size=(50, 8))
    assert paling_mirip(M[7] * 3 + 0.01, M, 1)[0] == 7, "vektor yang diperbesar harus tetap menemukan dirinya"
    semua = paling_mirip(M[0], M, 50)
    skor = [M[i] @ M[0] / np.linalg.norm(M[i]) for i in semua]
    assert all(x >= y - 1e-9 for x, y in zip(skor, skor[1:])), "urutan harus menurun"


def uji_rank():
    r = np.random.default_rng(2)
    W = r.normal(size=(20, 3)) @ r.normal(size=(3, 15))
    assert np.allclose(aproksimasi_rank(W, 3), W), "matriks rank 3 harus pulih sempurna dengan r=3"
    assert np.linalg.matrix_rank(aproksimasi_rank(W, 2)) == 2, "rank hasil harus 2"


def eksperimen():
    # Vector mainan. Kolom: [harga, jadwal, keluhan, sopan]
    kalimat = ["berapa harganya kak", "ada diskon nggak", "besok jam 3 bisa?", "slot sabtu masih ada?",
               "barang saya rusak", "kok lama banget balasnya"]
    E = np.array([[.9, 0, 0, .5], [.8, .1, 0, 0], [0, .9, 0, .1], [.1, .95, 0, 0], [0, 0, .9, 0], [0, .3, .8, 0]])
    print("  1) Pencarian makna: tiga kalimat terdekat dengan 'mahal nggak?'")
    q = np.array([1., 0, .1, 0])
    for i in paling_mirip(q, E, 3):
        print(f"     {kemiripan_kosinus(q, E[i]):.2f}  {kalimat[i]}")

    print("\n  2) Seberapa kecil matriks 256x256 bisa diringkas?")
    r = np.random.default_rng(0)
    W = r.normal(size=(256, 8)) @ r.normal(size=(8, 256)) + 0.3 * r.normal(size=(256, 256))
    baris = []
    for k in [1, 2, 4, 8, 16, 64]:
        galat = np.linalg.norm(W - aproksimasi_rank(W, k)) / np.linalg.norm(W)
        baris.append([k, f"{2 * 256 * k:,}", f"{2 * 256 * k / 256**2:.1%}", f"{galat:.3f}"])
    tabel(["rank", "jumlah angka", "ukuran", "galat relatif"], baris)
    print("\n  Pertanyaan: di rank berapa penurunan galat berhenti cepat, dan mengapa di situ?\n")


if __name__ == "__main__":
    p = Pengecek("LAB 01  Linear algebra")
    p.cek("dot product", uji_dot)
    p.cek("kemiripan kosinus", uji_kosinus)
    p.cek("perkalian matriks", uji_matriks)
    p.cek("pencarian vektor terdekat", uji_mirip)
    p.cek("aproksimasi rank rendah", uji_rank)
    if p.semua_lulus():
        eksperimen()
