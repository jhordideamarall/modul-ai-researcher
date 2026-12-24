"""LAB 09. Kapan selisih itu nyata? Statistik untuk membandingkan model.

"""
import math
import numpy as np
from bantu import Pengecek, tabel


def interval_wilson(benar, n, z=1.96):
    """95% confidence Wilson interval untuk accuracy benar/n. Kembalikan (bawah, atas)."""
    # tengah = (p + z^2/2n) / (1 + z^2/n);  setengah = z/(1+z^2/n) * sqrt(p(1-p)/n + z^2/4n^2)
    #>
    p, d = benar / n, 1 + z ** 2 / n
    tengah = (p + z ** 2 / (2 * n)) / d
    setengah = z / d * math.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2))
    return tengah - setengah, tengah + setengah
    #<


def bootstrap_ci(nilai, ulang=5000, seed=0):
    """95% confidence interval bootstrap untuk rata-rata `nilai`. Kembalikan (bawah, atas)."""
    # Petunjuk: ambil n contoh DENGAN pengembalian, hitung rata-rata, ulangi, ambil persentil 2.5 dan 97.5.
    #>
    nilai = np.asarray(nilai, dtype=float)
    rng = np.random.default_rng(seed)
    i = rng.integers(len(nilai), size=(ulang, len(nilai)))
    return tuple(np.percentile(nilai[i].mean(1), [2.5, 97.5]))
    #<


def selisih_berpasangan(a, b, ulang=5000, seed=0):
    """a, b: benar/salah (1/0) dua model pada SOAL YANG SAMA. Kembalikan (selisih, bawah, atas) untuk a - b."""
    # Petunjuk: satu baris saja setelah kamu punya bootstrap_ci. Soal yang sama harus terambil bersama.
    #>
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    return (float(d.mean()), *bootstrap_ci(d, ulang, seed))
    #<


def mcnemar(a, b):
    """P-value dua sisi McNemar eksak. Hanya soal yang dijawab BERBEDA oleh kedua model yang dihitung."""
    # n1 = a benar b salah, n2 = sebaliknya. Bila setara, min(n1, n2) mengikuti Binomial(n1+n2, 0.5).
    #>
    a, b = np.asarray(a, dtype=bool), np.asarray(b, dtype=bool)
    n1, n2 = int((a & ~b).sum()), int((~a & b).sum())
    n = n1 + n2
    if n == 0:
        return 1.0
    ekor = sum(math.comb(n, k) for k in range(min(n1, n2) + 1)) / 2 ** n
    return min(1.0, 2 * ekor)
    #<


def bonferroni(nilai_p, alfa=0.05):
    """Daftar bool: temuan mana yang tetap signifikan setelah koreksi untuk banyaknya perbandingan."""
    #>
    return [p < alfa / len(nilai_p) for p in nilai_p]
    #<


# ---------------------------------------------------------------- pengecekan
def uji_wilson():
    b, a = interval_wilson(80, 100)
    assert abs(b - .7112) < 1e-3 and abs(a - .8666) < 1e-3, f"harus (0.711, 0.867), dapat ({b:.3f}, {a:.3f})"
    assert interval_wilson(10, 10)[0] < .75, "10/10 benar bukan bukti akurasi 100%"


def uji_bootstrap():
    x = np.r_[np.ones(80), np.zeros(20)]
    b, a = bootstrap_ci(x)
    assert abs(b - .72) < .015 and abs(a - .88) < .015, f"harus sekitar (0.72, 0.88), dapat ({b:.3f}, {a:.3f})"


def pasangan(n, pa, naik, turun, seed):
    """Model A benar dengan probability pa. B memperbaiki sebagian yang salah dan merusak sebagian yang benar."""
    r = np.random.default_rng(seed)
    a = r.random(n) < pa
    b = np.where(a, r.random(n) >= turun, r.random(n) < naik)
    return a.astype(int), b.astype(int)


def uji_pasangan():
    a, b = pasangan(500, .8, .3, .02, 0)
    d, lo, hi = selisih_berpasangan(b, a)
    assert abs(d - (b.mean() - a.mean())) < 1e-9 and lo < d < hi
    lebar_takberpasangan = sum(np.diff(bootstrap_ci(v))[0] ** 2 for v in (a, b)) ** .5
    assert hi - lo < .8 * lebar_takberpasangan, "interval berpasangan harus lebih sempit"


def uji_mcnemar():
    a, b = [1] * 10 + [0] * 2 + [1] * 50, [0] * 10 + [1] * 2 + [1] * 50
    assert abs(mcnemar(a, b) - .03857) < 1e-4, f"harus 0.0386, dapat {mcnemar(a, b):.4f}"
    assert mcnemar([1, 0], [1, 0]) == 1


def uji_bonferroni():
    assert bonferroni([.001, .02, .04, .5]) == [True, False, False, False]


def eksperimen():
    print("  1) Seberapa lebar ketidakpastian untuk akurasi 80%?")
    baris = []
    for n in [20, 50, 100, 300, 1000, 5000]:
        b, a = interval_wilson(round(.8 * n), n)
        baris.append([n, f"{b:.1%} - {a:.1%}", f"+/- {(a - b) / 2:.1%}"])
    tabel(["jumlah soal", "interval 95%", "lebar"], baris)

    print("\n  2) Peluang mendeteksi peningkatan nyata 80% -> 85% dengan McNemar (500 simulasi)")
    baris = []
    for n in [50, 100, 300, 600, 1000]:
        deteksi = np.mean([mcnemar(*pasangan(n, .8, .45, .05, s)) < .05 for s in range(500)])
        baris.append([n, f"{deteksi:.0%}"])
    tabel(["jumlah soal", "terdeteksi"], baris)

    print("\n  3) Menguji 20 prompt yang sebenarnya SAMA bagusnya (300 simulasi)")
    ada, ada_kor = 0, 0
    for s in range(300):
        ps = [mcnemar(*pasangan(300, .8, .4, .1, 1000 * s + k)) for k in range(20)]
        ada += min(ps) < .05; ada_kor += any(bonferroni(ps))
    print(f"     Minimal satu prompt tampak 'signifikan': {ada / 300:.0%}. Setelah Bonferroni: {ada_kor / 300:.0%}")
    print("\n  Pertanyaan: kalau kamu hanya melaporkan prompt terbaik dari 20, apa yang pembaca tidak tahu?\n")


if __name__ == "__main__":
    p = Pengecek("LAB 09  Statistik eksperimen")
    p.cek("interval Wilson", uji_wilson)
    p.cek("bootstrap", uji_bootstrap)
    p.cek("selisih berpasangan", uji_pasangan)
    p.cek("uji McNemar", uji_mcnemar)
    p.cek("koreksi Bonferroni", uji_bonferroni)
    if p.semua_lulus():
        eksperimen()
