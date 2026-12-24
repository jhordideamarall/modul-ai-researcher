"""LAB 04. Membuat mesin autograd sendiri, lalu melatih neural net di atasnya.

"""
import math
import random
import torch
from sklearn.datasets import make_circles
from bantu import Pengecek


class Nilai:
    """Satu angka yang mengingat dari mana ia berasal."""

    def __init__(self, data, induk=()):
        self.data = float(data)
        self.grad = 0.0
        self.induk = induk
        self._mundur = lambda: None  # menyebarkan self.grad ke induk

    def __add__(self, lain):
        lain = lain if isinstance(lain, Nilai) else Nilai(lain)
        hasil = Nilai(self.data + lain.data, (self, lain))

        def mundur():
            self.grad += hasil.grad
            lain.grad += hasil.grad
        hasil._mundur = mundur
        return hasil

    def __mul__(self, lain):
        """Contoh penjumlahan ada di atas. Untuk c = a*b: dc/da = b dan dc/db = a."""
        lain = lain if isinstance(lain, Nilai) else Nilai(lain)
        # Petunjuk: pakai += pada grad, sebab satu nilai bisa dipakai lebih dari sekali.
        #>
        hasil = Nilai(self.data * lain.data, (self, lain))

        def mundur():
            self.grad += lain.data * hasil.grad
            lain.grad += self.data * hasil.grad
        hasil._mundur = mundur
        return hasil
        #<

    def tanh(self):
        """Derivative tanh(x) adalah 1 - tanh(x)^2."""
        #>
        t = math.tanh(self.data)
        hasil = Nilai(t, (self,))

        def mundur():
            self.grad += (1 - t ** 2) * hasil.grad
        hasil._mundur = mundur
        return hasil
        #<

    def backward(self):
        """Urutkan graph secara topologis, set grad diri sendiri = 1, lalu mundur dari belakang."""
        # Petunjuk: kunjungi semua induk lebih dulu, baru masukkan node ke daftar. Balik daftarnya.
        #>
        urutan, sudah = [], set()

        def kunjungi(v):
            if v not in sudah:
                sudah.add(v)
                for i in v.induk:
                    kunjungi(i)
                urutan.append(v)
        kunjungi(self)
        self.grad = 1.0
        for v in reversed(urutan):
            v._mundur()
        #<

    __radd__ = __add__
    __rmul__ = __mul__
    def __neg__(self): return self * -1
    def __sub__(self, lain): return self + (-lain)
    def __rsub__(self, lain): return (-self) + lain


class Neuron:
    def __init__(self, n_masuk, rng, aktif=True):
        self.w = [Nilai(rng.gauss(0, 1 / math.sqrt(n_masuk))) for _ in range(n_masuk)]
        self.b = Nilai(0)
        self.aktif = aktif

    def __call__(self, x):
        """w.x + b, lalu tanh bila self.aktif."""
        #>
        z = self.b
        for wi, xi in zip(self.w, x):
            z = z + wi * xi
        return z.tanh() if self.aktif else z
        #<


class MLP:
    def __init__(self, ukuran, seed=0):
        rng = random.Random(seed)
        self.lapis = [[Neuron(a, rng, i < len(ukuran) - 2) for _ in range(b)]
                      for i, (a, b) in enumerate(zip(ukuran, ukuran[1:]))]

    def __call__(self, x):
        for lapis in self.lapis:
            x = [n(x) for n in lapis]
        return x[0]

    def parameter(self):
        return [p for l in self.lapis for n in l for p in [*n.w, n.b]]


def langkah_latih(model, X, y, lr):
    """Satu langkah gradient descent dengan loss rata-rata (prediksi - target)^2. Kembalikan loss (float)."""
    # Urutan wajib: maju, nolkan grad, mundur, perbarui p.data.
    #>
    loss = Nilai(0)
    for xi, yi in zip(X, y):
        selisih = model(xi) - yi
        loss = loss + selisih * selisih
    loss = loss * (1 / len(X))
    for p in model.parameter():
        p.grad = 0.0
    loss.backward()
    for p in model.parameter():
        p.data -= lr * p.grad
    return loss.data
    #<


# ---------------------------------------------------------------- pengecekan
def uji_kali():
    a, b = Nilai(3), Nilai(-2)
    c = a * b
    assert c.data == -6
    c.grad = 1; c._mundur()
    assert a.grad == -2 and b.grad == 3, f"harus -2 dan 3, dapat {a.grad} dan {b.grad}"
    x = Nilai(3); y = x * x; y.grad = 1; y._mundur()
    assert x.grad == 6, "x*x harus memberi 6. Apakah kamu memakai += ?"


def uji_tanh():
    a = Nilai(.5); t = a.tanh(); t.grad = 1; t._mundur()
    assert abs(a.grad - (1 - math.tanh(.5) ** 2)) < 1e-9


def uji_backward():
    a, b = Nilai(.7), Nilai(-1.3)
    f = lambda a, b, tanh: tanh(a * b + a) * a + b * b * a
    y = f(a, b, lambda v: v.tanh()); y.backward()
    ta, tb = (torch.tensor(v, dtype=torch.float64, requires_grad=True) for v in (.7, -1.3))
    f(ta, tb, torch.tanh).backward()
    assert abs(a.grad - ta.grad.item()) < 1e-9 and abs(b.grad - tb.grad.item()) < 1e-9, "berbeda dari PyTorch"


def uji_neuron():
    n = Neuron(2, random.Random(0)); n.w = [Nilai(1), Nilai(2)]; n.b = Nilai(.5)
    assert abs(n([1, -1]).data - math.tanh(-.5)) < 1e-9


def uji_latih():
    X, y = [[0., 0], [0, 1], [1, 0], [1, 1]], [-1, 1, 1, -1]
    m = MLP([2, 6, 1])
    riwayat = [langkah_latih(m, X, y, .15) for _ in range(400)]
    assert riwayat[-1] < .05, f"XOR harus bisa dipelajari, loss akhir {riwayat[-1]:.3f}"


def eksperimen():
    # Kelas dalam berada di tengah kelas luar, jadi tidak ada garis lurus yang bisa memisahkannya.
    X, y = make_circles(160, noise=.08, factor=.4, random_state=0)
    X, y = X.tolist(), (2 * y - 1).tolist()
    latih, uji = slice(0, 60), slice(60, 160)
    for ukuran in ([2, 1], [2, 8, 1]):
        m = MLP(ukuran)
        for _ in range(200):
            loss = langkah_latih(m, X[latih], y[latih], .2)
        akurasi = sum((m(a).data > 0) == (b > 0) for a, b in zip(X[uji], y[uji])) / 100
        print(f"  MLP {str(ukuran):10} parameter {len(m.parameter()):3}  loss latih {loss:.3f}  akurasi uji {akurasi:.0%}")
    print("\n  Pertanyaan: mengapa model tanpa lapis tersembunyi mentok, berapa lama pun dilatih?\n")


if __name__ == "__main__":
    p = Pengecek("LAB 04  Autograd dan neural net dari nol")
    p.cek("perkalian + turunannya", uji_kali)
    p.cek("tanh + turunannya", uji_tanh)
    p.cek("backward (dibandingkan PyTorch)", uji_backward)
    p.cek("neuron", uji_neuron)
    p.cek("training: belajar XOR", uji_latih)
    if p.semua_lulus():
        eksperimen()
