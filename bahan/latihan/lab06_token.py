"""LAB 06. Tokenizer BPE dan language model bigram.

"""
import math
from collections import Counter
import numpy as np
from bantu import Pengecek, tabel
from data_chat import korpus


def hitung_pasangan(ids):
    """Counter berisi jumlah setiap pasangan token yang bersebelahan."""
    #>
    return Counter(zip(ids, ids[1:]))
    #<


def gabung(ids, pasangan, id_baru):
    """Ganti setiap kemunculan `pasangan` dengan `id_baru`, dari kiri ke kanan."""
    #>
    hasil, i = [], 0
    while i < len(ids):
        if i + 1 < len(ids) and (ids[i], ids[i + 1]) == pasangan:
            hasil.append(id_baru); i += 2
        else:
            hasil.append(ids[i]); i += 1
    return hasil
    #<


def latih_bpe(teks, n_gabung):
    """Mulai dari byte UTF-8 (id 0-255). Kembalikan dict {pasangan: id_baru} sesuai urutan dipelajari."""
    # Tiap putaran: hitung pasangan, ambil yang tersering, gabung, catat dengan id 256, 257, ...
    #>
    ids, aturan = list(teks.encode("utf-8")), {}
    for i in range(n_gabung):
        hitung = hitung_pasangan(ids)
        if not hitung:
            break
        pasangan = hitung.most_common(1)[0][0]
        aturan[pasangan] = 256 + i
        ids = gabung(ids, pasangan, 256 + i)
    return aturan
    #<


def encode(teks, aturan):
    """Terapkan aturan gabung sesuai urutan dipelajari."""
    #>
    ids = list(teks.encode("utf-8"))
    for pasangan, id_baru in aturan.items():
        ids = gabung(ids, pasangan, id_baru)
    return ids
    #<


def decode(ids, aturan):
    """Kembalikan token menjadi teks."""
    # Petunjuk: bangun dulu dict id -> bytes. Id baru = gabungan bytes dari pasangannya.
    #>
    isi = {i: bytes([i]) for i in range(256)}
    for (a, b), id_baru in aturan.items():
        isi[id_baru] = isi[a] + isi[b]
    return b"".join(isi[i] for i in ids).decode("utf-8", errors="replace")
    #<


def matriks_bigram(ids, vocab, alfa=1.0):
    """P[i, j] = probability token j muncul setelah i, dengan penghalusan: tambah `alfa` ke semua hitungan."""
    #>
    N = np.full((vocab, vocab), alfa, dtype=float)
    np.add.at(N, (ids[:-1], ids[1:]), 1)
    return N / N.sum(1, keepdims=True)
    #<


def loss_bigram(P, ids):
    """Rata-rata -log P(token berikutnya | token sekarang), dalam nat."""
    #>
    return float(-np.log(P[ids[:-1], ids[1:]]).mean())
    #<


# ---------------------------------------------------------------- pengecekan
def uji_pasangan():
    assert hitung_pasangan([1, 2, 1, 2, 3])[(1, 2)] == 2


def uji_gabung():
    assert gabung([1, 1, 1, 2], (1, 1), 9) == [9, 1, 2], "gabung dari kiri, tanpa tumpang tindih"


def uji_bpe():
    a = latih_bpe("aaabdaaabac", 2)
    assert list(a.values()) == [256, 257] and list(a)[0] == (97, 97), "gabungan pertama harus ('a','a')"


def uji_bolak_balik():
    a = latih_bpe(korpus(300), 60)
    for s in ["mau booking dong kak", "\u00e9 \U0001F600 teks yang belum pernah dilihat"]:
        assert decode(encode(s, a), a) == s, f"decode(encode(x)) harus sama dengan x: {s!r}"
    assert len(encode("mau booking dong", a)) < 16, "tidak ada penghematan token"


def uji_bigram():
    P = matriks_bigram(np.array([0, 1, 0, 1, 0]), 2, alfa=0.0)
    assert np.allclose(P, [[0, 1], [1, 0]])
    assert np.allclose(matriks_bigram(np.array([0, 1]), 3).sum(1), 1), "tiap baris harus berjumlah 1"


def uji_loss():
    assert abs(loss_bigram(np.full((4, 4), .25), np.array([0, 1, 2, 3])) - math.log(4)) < 1e-9


def eksperimen():
    aturan = latih_bpe(korpus(1500), 300)
    contoh = {"chat (mirip data latih)": "min mau booking facial besok jam 3 dong",
              "indonesia formal": "Pemerintah menetapkan kebijakan baru mengenai pendidikan nasional.",
              "inggris": "The committee approved the proposal after a long discussion.",
              "singkatan gaul": "ka brp hrgnya yg plg mrh gpp kok"}
    print("  1) Tokenizer yang dilatih dari chat, dipakai pada teks lain")
    tabel(["teks", "huruf", "token", "huruf per token"],
          [[k, len(s), n := len(encode(s, aturan)), f"{len(s) / n:.2f}"] for k, s in contoh.items()])
    pjg = sorted((decode([i], aturan) for i in aturan.values()), key=len, reverse=True)[:8]
    print("  Token terpanjang:", pjg)

    teks = korpus(6000)
    huruf = sorted(set(teks)); ke_id = {c: i for i, c in enumerate(huruf)}
    ids = np.array([ke_id[c] for c in teks]); potong = int(.9 * len(ids))
    P = matriks_bigram(ids[:potong], len(huruf))
    print(f"\n  2) Loss per huruf: tebakan acak {math.log(len(huruf)):.3f}, bigram {loss_bigram(P, ids[potong:]):.3f} nat")
    r, i, keluar = np.random.default_rng(0), ke_id["\n"], ""
    while len(keluar) < 160:
        i = r.choice(len(huruf), p=P[i]); keluar += huruf[i]
    print("  Contoh teks bigram:\n    " + keluar.strip().replace("\n", "\n    "))
    print("\n  Simpan angka loss bigram. Di lab 07 GPT-mu harus mengalahkannya.\n")


if __name__ == "__main__":
    p = Pengecek("LAB 06  Token dan model bigram")
    p.cek("hitung pasangan", uji_pasangan)
    p.cek("gabung pasangan", uji_gabung)
    p.cek("latih BPE", uji_bpe)
    p.cek("encode lalu decode", uji_bolak_balik)
    p.cek("matriks bigram", uji_bigram)
    p.cek("loss bigram", uji_loss)
    if p.semua_lulus():
        eksperimen()
