"""LAB 10. Metric, kesepakatan annotator, dan data leakage. Riset kecil: niat pada chat.

"""
import json
import random
from collections import Counter
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from bantu import DATA, Pengecek, tabel
from data_chat import LABEL, buat_chat


def matriks_bingung(asli, tebak, label):
    """Array [i, j] = jumlah contoh berlabel asli label[i] yang ditebak label[j]."""
    #>
    ke = {l: i for i, l in enumerate(label)}
    M = np.zeros((len(label), len(label)), dtype=int)
    for a, t in zip(asli, tebak):
        M[ke[a], ke[t]] += 1
    return M
    #<


def f1_per_kelas(M):
    """F1 tiap kelas dari confusion matrix. Kelas tanpa prediksi dan tanpa contoh bernilai 0."""
    # precision = benar / semua yang DITEBAK kelas itu;  recall = benar / semua yang ASLINYA kelas itu
    #>
    benar = np.diag(M).astype(float)
    penyebut = M.sum(0) + M.sum(1)  # F1 = 2*benar / (ditebak + asli)
    return np.divide(2 * benar, penyebut, out=np.zeros_like(benar), where=penyebut > 0)
    #<


def kappa(a, b):
    """Cohen's kappa: (setuju - setuju_kebetulan) / (1 - setuju_kebetulan)."""
    # setuju_kebetulan = jumlah untuk tiap label: P(a = label) * P(b = label)
    #>
    n = len(a)
    setuju = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    kebetulan = sum(ca[l] * cb[l] for l in ca) / n ** 2
    return (setuju - kebetulan) / (1 - kebetulan)
    #<


def bagi_per_kelompok(data, porsi_uji=.3, seed=0):
    """Bagi data sehingga satu `kelompok` tidak pernah muncul di latih dan uji sekaligus.

    Ambil porsi_uji dari kelompok pada SETIAP label. Kembalikan (latih, uji).
    """
    #>
    r = random.Random(seed)
    uji = set()
    for l in sorted({d["label"] for d in data}):
        kelompok = sorted({d["kelompok"] for d in data if d["label"] == l})
        uji.update(r.sample(kelompok, round(porsi_uji * len(kelompok))))
    return [d for d in data if d["kelompok"] not in uji], [d for d in data if d["kelompok"] in uji]
    #<


# ---------------------------------------------------------------- pengecekan
def uji_bingung():
    assert matriks_bingung(list("aabb"), list("abbb"), ["a", "b"]).tolist() == [[1, 1], [0, 2]]


def uji_f1():
    f = f1_per_kelas(np.array([[1, 1, 0], [0, 2, 0], [0, 0, 0]]))
    assert np.allclose(f, [2 / 3, .8, 0]), f"harus [0.667, 0.8, 0], dapat {f}"


def uji_kappa():
    assert abs(kappa(list("aabb"), list("aabb")) - 1) < 1e-9
    a, b = ["x"] * 90 + ["y"] * 10, ["x"] * 100
    assert abs(kappa(a, b)) < 1e-9, "setuju 90% karena selalu menjawab x: kappa harus 0"


def uji_bagi():
    d = buat_chat(2000); l, u = bagi_per_kelompok(d)
    assert len(l) + len(u) == 2000
    assert not {x["kelompok"] for x in l} & {x["kelompok"] for x in u}, "ada kelompok yang bocor"
    assert {x["label"] for x in u} == set(LABEL), "semua label harus ada di data uji"


KATA = {"beli": ["booking", "transfer", "tf", "dp", "order", "ambil", "fix", "daftar", "jadi", "rekening", "bayar"],
        "tanya": ["berapa", "brp", "harga", "promo", "beda", "lokasi", "bisa", "boleh", "ada", "contoh"],
        "lain": ["batal", "refund", "kecewa", "belum", "blm", "lowongan", "salah", "ketinggalan", "undur"]}


def kata_kunci(teks):
    skor = {l: sum(k in teks.lower() for k in KATA[l]) for l in LABEL}
    return max(skor, key=skor.get) if any(skor.values()) else "lain"


def model_tfidf():
    return make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)), LogisticRegression(max_iter=1000))


def akurasi(model, latih, uji):
    model.fit([d["teks"] for d in latih], [d["label"] for d in latih])
    tebak = model.predict([d["teks"] for d in uji]).tolist()
    return np.mean([t == d["label"] for t, d in zip(tebak, uji)]), tebak


def eksperimen():
    data = buat_chat(3000)
    manual = [json.loads(b) for b in open(DATA / "uji_manual.jsonl")]
    potong = int(.7 * len(data))
    acak = akurasi(model_tfidf(), data[:potong], data[potong:])[0]
    kel = [akurasi(model_tfidf(), *bagi_per_kelompok(data, seed=s))[0] for s in range(8)]
    nyata, tebak = akurasi(model_tfidf(), data, manual)
    kk = np.mean([kata_kunci(d["teks"]) == d["label"] for d in manual])
    may = max(Counter(d["label"] for d in manual).values()) / len(manual)
    print("  Model yang sama persis, empat cara menguji:")
    tabel(["cara menguji", "akurasi"], [
        ["bagi acak (bocor: pola kalimat sama)", f"{acak:.1%}"],
        ["bagi per kelompok, rata-rata 8 seed", f"{np.mean(kel):.1%}  (rentang {min(kel):.0%} - {max(kel):.0%})"],
        [f"{len(manual)} chat tulisan tangan", f"{nyata:.1%}"],
        ["  pembanding: aturan kata kunci", f"{kk:.1%}"],
        ["  pembanding: selalu kelas terbanyak", f"{may:.1%}"]])
    M = matriks_bingung([d["label"] for d in manual], tebak, LABEL)
    print("\n  Matriks bingung pada chat tulisan tangan (baris = asli, kolom = tebakan)")
    tabel(["", *LABEL, "F1"], [[l, *M[i], f"{f:.2f}"] for i, (l, f) in enumerate(zip(LABEL, f1_per_kelas(M)))])
    print("\n  Contoh salah. Kelompokkan penyebabnya sebelum mengganti model:")
    for d, t in [(d, t) for d, t in zip(manual, tebak) if t != d["label"]][::5][:6]:
        print(f"    asli {d['label']:5}  tebak {t:5}  {d['teks']}")
    print("\n  Pertanyaan: angka mana yang akan kamu tulis di abstrak, dan mengapa?\n")


if __name__ == "__main__":
    p = Pengecek("LAB 10  Evaluation dan data leakage")
    p.cek("matriks bingung", uji_bingung)
    p.cek("F1 per kelas", uji_f1)
    p.cek("Cohen's kappa", uji_kappa)
    p.cek("pembagian per kelompok", uji_bagi)
    if p.semua_lulus():
        eksperimen()
