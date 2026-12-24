"""LAB 11. Studi ablation: bagian mana dari GPT yang benar-benar bekerja?

Sebelum menjalankan eksperimen, tulis prediksimu di PREDIKSI. Itu bentuk kecil dari preregistration.
"""
import statistics
import torch
from bantu import Pengecek, tabel
from data_chat import korpus
from model_gpt import GPT, latih, nilai

# Isi dengan keempat nama di KONFIG. Urutkan dari loss validasi terendah (terbaik) ke tertinggi menurut dugaanmu.
#>
#~ PREDIKSI = []
PREDIKSI = ["lengkap", "tanpa posisi", "tanpa residual", "satu lapis"]
#<

KONFIG = {
    "lengkap": {},
    "tanpa posisi": {"posisi": False},
    "tanpa residual": {"residual": False},
    "satu lapis": {"lapis": 1},
}


def siapkan_data():
    teks = korpus(6000)
    ke = {c: i for i, c in enumerate(sorted(set(teks)))}
    t = torch.tensor([ke[c] for c in teks]); n = int(.9 * len(t))
    return t[:n], t[n:], len(ke)


def satu_run(nama, seed, langkah=350):
    """Latih satu GPT dengan KONFIG[nama] dan seed tertentu. Kembalikan loss validasi (float)."""
    # Petunjuk: seed harus mengatur weight awal (torch.manual_seed) DAN urutan batch (argumen seed pada latih).
    #>
    torch.set_num_threads(2)
    data_latih, data_val, vocab = siapkan_data()
    torch.manual_seed(seed)
    model = GPT(vocab, **KONFIG[nama])
    latih(model, data_latih, langkah, seed=seed)
    return nilai(model, data_val)
    #<


def ringkas(nilai_seed):
    """Kembalikan (rata-rata, simpangan baku sampel)."""
    #>
    return statistics.mean(nilai_seed), statistics.stdev(nilai_seed)
    #<


def selisih_terhadap(acuan, lain):
    """Selisih per seed (lain - acuan) lalu (rata-rata, terkecil, terbesar). Seed ke-i dibandingkan dengan seed ke-i."""
    #>
    d = [b - a for a, b in zip(acuan, lain)]
    return statistics.mean(d), min(d), max(d)
    #<


# ---------------------------------------------------------------- pengecekan
def uji_prediksi():
    assert sorted(PREDIKSI) == sorted(KONFIG), "isi PREDIKSI dengan keempat nama konfigurasi"


def uji_run():
    a, b, c = satu_run("satu lapis", 0, 5), satu_run("satu lapis", 0, 5), satu_run("satu lapis", 1, 5)
    assert a == b, "seed yang sama harus memberi hasil yang sama"
    assert a != c, "seed berbeda harus memberi hasil berbeda"


def uji_ringkas():
    m, s = ringkas([1., 2, 3])
    assert m == 2 and s == 1, "pakai simpangan baku sampel (pembagi n-1)"


def uji_selisih():
    r = selisih_terhadap([1., 2], [1.5, 2.1])
    assert abs(r[0] - .3) < 1e-9 and abs(r[1] - .1) < 1e-9 and abs(r[2] - .5) < 1e-9


def eksperimen():
    seeds = [0, 1, 2]
    tugas = [(n, s) for n in KONFIG for s in seeds]
    hasil = [satu_run(n, s) for n, s in tugas]  # 12 kali latihan, tunggu beberapa menit
    per = {n: [h for (m, _), h in zip(tugas, hasil) if m == n] for n in KONFIG}
    baris = []
    for n, v in sorted(per.items(), key=lambda kv: ringkas(kv[1])[0]):
        m, s = ringkas(v); d, lo, hi = selisih_terhadap(per["lengkap"], v)
        baris.append([n, f"{m:.3f} +/- {s:.3f}", "acuan" if n == "lengkap" else f"{d:+.3f}  [{lo:+.3f}, {hi:+.3f}]"])
    tabel(["konfigurasi", "loss validasi (3 seed)", "selisih vs lengkap [min, maks]"], baris)
    print("\n  Prediksimu :", " < ".join(PREDIKSI))
    print("  Kenyataan  :", " < ".join(b[0] for b in baris))
    print("\n  Pertanyaan: apakah kesimpulan ini berlaku untuk model 100 kali lebih besar? Data apa yang kamu perlukan?\n")


if __name__ == "__main__":
    p = Pengecek("LAB 11  Studi ablation")
    p.cek("prediksi ditulis sebelum melihat hasil", uji_prediksi)
    p.cek("satu run dapat diulang", uji_run)
    p.cek("ringkasan seed", uji_ringkas)
    p.cek("selisih berpasangan per seed", uji_selisih)
    if p.semua_lulus():
        eksperimen()
