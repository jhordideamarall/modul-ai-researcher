"""LAB 03. Softmax, cross-entropy, KL, dan perplexity.

"""
import numpy as np
from bantu import Pengecek, tabel


def softmax(z, suhu=1.0):
    """Ubah logit (sumbu terakhir) menjadi probability. Harus stabil untuk logit besar."""
    # Petunjuk: bagi dengan temperature, kurangi nilai maksimum, baru np.exp.
    #>
    z = np.asarray(z, dtype=float) / suhu
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)
    #<


def log_softmax(z):
    """log(softmax(z)) tanpa menghitung log dari angka yang sudah menjadi 0."""
    # Petunjuk: geser dengan maksimum, lalu z - log(sum(exp(z))).
    #>
    z = np.asarray(z, dtype=float)
    z = z - z.max(axis=-1, keepdims=True)
    return z - np.log(np.exp(z).sum(axis=-1, keepdims=True))
    #<


def cross_entropy(logit, target):
    """Rata-rata -log p(kelas benar). logit: (n, kelas), target: (n,) berisi indeks."""
    #>
    return float(-log_softmax(logit)[np.arange(len(target)), target].mean())
    #<


def gradien_cross_entropy(logit, target):
    """Gradient cross_entropy terhadap logit. Hasil akhirnya sangat sederhana."""
    # Petunjuk: (softmax(logit) - one_hot(target)) / n.
    #>
    p = softmax(logit)
    one_hot = np.eye(logit.shape[-1])[target]
    return (p - one_hot) / len(target)
    #<


def kl(p, q):
    """KL(p || q) dalam nat. Suku dengan p = 0 bernilai 0."""
    #>
    p, q = np.asarray(p, dtype=float), np.asarray(q, dtype=float)
    ada = p > 0
    return float(np.sum(p[ada] * np.log(p[ada] / q[ada])))
    #<


def perplexity(ce):
    """Ubah cross-entropy (nat) menjadi perplexity."""
    #>
    return float(np.exp(ce))
    #<


# ---------------------------------------------------------------- pengecekan
def uji_softmax():
    assert np.allclose(softmax(np.array([1., 2, 3])), [.09003, .24473, .66524], atol=1e-4)
    p = softmax(np.array([1000., 0]))
    assert np.isfinite(p).all(), "logit 1000 menghasilkan nan. Kurangi maksimum lebih dulu"
    assert np.allclose(softmax(np.zeros((2, 4))).sum(-1), 1), "tiap baris harus berjumlah 1"


def uji_log_softmax():
    r = log_softmax(np.array([0., -1000]))
    assert np.isfinite(r).all() and abs(r[1] + 1000) < 1e-6, "log probabilitas harus -1000, bukan -inf"


def uji_ce():
    assert abs(cross_entropy(np.zeros((5, 10)), np.arange(5)) - np.log(10)) < 1e-9, "tebakan rata 10 kelas = ln 10"


def uji_gradien():
    r = np.random.default_rng(0)
    z, t, h = r.normal(size=(3, 4)), np.array([0, 3, 1]), 1e-5
    g = gradien_cross_entropy(z, t)
    for i in range(3):
        for j in range(4):
            d = np.zeros_like(z); d[i, j] = h
            n = (cross_entropy(z + d, t) - cross_entropy(z - d, t)) / (2 * h)
            assert abs(g[i, j] - n) < 1e-6, f"elemen [{i},{j}] berbeda dari gradien numerik"


def uji_kl():
    p, q = [.5, .5], [.9, .1]
    assert abs(kl(p, p)) < 1e-12, "KL terhadap diri sendiri harus 0"
    assert abs(kl(p, q) - .5108) < 1e-3
    assert abs(kl(q, p) - kl(p, q)) > .1, "KL tidak simetris"
    assert abs(kl([1, 0], [.5, .5]) - np.log(2)) < 1e-9, "tangani p = 0"


def uji_ppl():
    assert abs(perplexity(np.log(50)) - 50) < 1e-6


def eksperimen():
    kata = ["booking", "tanya", "nanti", "batal"]
    z = np.array([2.0, 1.2, .3, -1.0])
    print("  1) Suhu mengubah ketajaman, bukan urutan. Logit:", dict(zip(kata, z.tolist())))
    baris = []
    for s in [.2, .7, 1.0, 1.5, 5.0]:
        p = softmax(z, s)
        baris.append([s, *[f"{x:.3f}" for x in p], f"{-np.sum(p * np.log(p)):.3f}"])
    tabel(["suhu", *kata, "entropi"], baris)

    print("\n  2) Harga dari terlalu yakin. Loss bila peluang untuk jawaban benar adalah:")
    tabel(["p benar", "loss"], [[p, f"{-np.log(p):.2f}"] for p in [.99, .9, .5, .1, .01, .0001]])
    print("\n  Pertanyaan: mengapa satu jawaban salah yang sangat yakin bisa merusak rata-rata loss?\n")


if __name__ == "__main__":
    p = Pengecek("LAB 03  Probability dan informasi")
    p.cek("softmax stabil", uji_softmax)
    p.cek("log-softmax", uji_log_softmax)
    p.cek("cross-entropy", uji_ce)
    p.cek("gradien cross-entropy", uji_gradien)
    p.cek("KL divergence", uji_kl)
    p.cek("perplexity", uji_ppl)
    if p.semua_lulus():
        eksperimen()
