"""LAB 02. Derivative, gradient descent, dan momentum.

"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from bantu import HASIL, Pengecek, tabel, tunjukkan


def gradien_numerik(f, w, h=1e-5):
    """Taksir gradient f di titik w dengan beda tengah: (f(w+h) - f(w-h)) / 2h per elemen."""
    # Petunjuk: ubah satu elemen saja pada satu waktu. Buat salinan w, jangan mengubah w asli.
    #>
    g = np.zeros_like(w, dtype=float)
    for i in range(w.size):
        geser = np.zeros_like(w, dtype=float)
        geser.flat[i] = h
        g.flat[i] = (f(w + geser) - f(w - geser)) / (2 * h)
    return g
    #<


def mse(w, X, y):
    """Rata-rata kuadrat selisih antara X @ w dan y."""
    #>
    return float(np.mean((X @ w - y) ** 2))
    #<


def gradien_mse(w, X, y):
    """Gradient analitik mse terhadap w. Turunkan dulu di kertas."""
    # Petunjuk: hasilnya (2/n) * X^T (Xw - y).
    #>
    return 2 / len(y) * X.T @ (X @ w - y)
    #<


def gradient_descent(grad, w0, lr, langkah):
    """Kembalikan array semua posisi w, bentuk (langkah+1, dimension), dimulai dari w0."""
    #>
    jejak = [np.array(w0, dtype=float)]
    for _ in range(langkah):
        jejak.append(jejak[-1] - lr * grad(jejak[-1]))
    return np.array(jejak)
    #<


def momentum(grad, w0, lr, langkah, beta=0.9):
    """v = beta*v + grad(w);  w = w - lr*v. Kembalikan jejak seperti fungsi di atas."""
    #>
    jejak = [np.array(w0, dtype=float)]
    v = np.zeros_like(jejak[0])
    for _ in range(langkah):
        v = beta * v + grad(jejak[-1])
        jejak.append(jejak[-1] - lr * v)
    return np.array(jejak)
    #<


# ---------------------------------------------------------------- pengecekan
def data(n=200, seed=0):
    r = np.random.default_rng(seed)
    X = np.c_[r.normal(size=n), r.normal(size=n), np.ones(n)]
    return X, X @ np.array([2., -1, .5]) + .1 * r.normal(size=n)


def uji_numerik():
    w = np.array([1., -2])
    g = gradien_numerik(lambda v: v[0] ** 2 + 3 * v[0] * v[1], w)
    assert np.allclose(g, [-4, 3], atol=1e-4), f"harus [-4, 3], dapat {g}"
    assert np.allclose(w, [1, -2]), "w asli ikut berubah"


def uji_mse():
    assert abs(mse(np.array([1.]), np.array([[1.], [2.]]), np.array([0., 0])) - 2.5) < 1e-9, "harus 2.5"


def uji_gradien():
    X, y = data()
    w = np.array([.3, .7, -.2])
    assert np.allclose(gradien_mse(w, X, y), gradien_numerik(lambda v: mse(v, X, y), w), atol=1e-5), \
        "berbeda dari gradien numerik"


def uji_gd():
    X, y = data()
    j = gradient_descent(lambda w: gradien_mse(w, X, y), np.zeros(3), .1, 200)
    assert j.shape == (201, 3), f"bentuk jejak harus (201, 3), dapat {j.shape}"
    assert np.allclose(j[-1], [2, -1, .5], atol=.05), f"harus mendekati [2, -1, 0.5], dapat {j[-1]}"


def uji_momentum():
    j = momentum(lambda w: 2 * w, np.array([1.]), .1, 2, beta=.5)
    assert np.allclose(j.ravel(), [1, .8, .54]), f"harus [1, 0.8, 0.54], dapat {j.ravel()}"


def eksperimen():
    # Lembah sempit: satu arah 25 kali lebih curam dari arah lain.
    H = np.array([1., 25.])
    f = lambda w: .5 * np.sum(H * w ** 2, axis=-1)
    grad = lambda w: H * w
    w0 = np.array([4., 1.])
    print("  1) Efek learning rate. Loss awal =", f(w0))
    baris = []
    for lr in [.001, .01, .04, .076, .081]:
        akhir = f(gradient_descent(grad, w0, lr, 100))[-1]
        baris.append([lr, f"{akhir:.3g}", "meledak" if akhir > f(w0) else "lambat" if akhir > .1 else "baik"])
    tabel(["lr", "loss setelah 100 langkah", "status"], baris)
    print("  Batas stabil teoretis: 2 / kelengkungan terbesar = 2/25 = 0.08")

    a, b = gradient_descent(grad, w0, .03, 40), momentum(grad, w0, .03, 40, .8)
    print(f"\n  2) 40 langkah, lr 0.03: tanpa momentum {f(a)[-1]:.4f}, dengan momentum {f(b)[-1]:.6f}")
    xx, yy = np.meshgrid(np.linspace(-4.5, 4.5, 200), np.linspace(-1.5, 1.5, 200))
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.contour(xx, yy, .5 * (H[0] * xx ** 2 + H[1] * yy ** 2), levels=20, cmap="Greys", alpha=.5)
    ax.plot(*a.T, "o-", ms=3, label="gradient descent")
    ax.plot(*b.T, "o-", ms=3, label="momentum")
    ax.legend(); ax.set_title("Jalur menuju minimum di lembah sempit")
    fig.tight_layout(); fig.savefig(HASIL / "lab02_jalur.png", dpi=150); tunjukkan(HASIL / "lab02_jalur.png")
    print("  Grafik: hasil/lab02_jalur.png\n")


if __name__ == "__main__":
    p = Pengecek("LAB 02  Gradient dan optimization")
    p.cek("gradien numerik", uji_numerik)
    p.cek("mean squared error", uji_mse)
    p.cek("gradien analitik", uji_gradien)
    p.cek("gradient descent", uji_gd)
    p.cek("momentum", uji_momentum)
    if p.semua_lulus():
        eksperimen()
