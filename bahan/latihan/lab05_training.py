"""LAB 05. Training loop yang benar, dan berburu tiga bug yang tidak memunculkan error.

"""
import copy
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.datasets import load_digits
from bantu import HASIL, Pengecek, tabel, tunjukkan

torch.set_num_threads(4)


def langkah_latih(model, opt, x, y):
    """Satu langkah latih klasifikasi. Kembalikan loss sebagai float."""
    # Urutan: mode train, maju, loss, zero_grad, backward, step.
    #>
    model.train()
    loss = F.cross_entropy(model(x), y)
    opt.zero_grad()
    loss.backward()
    opt.step()
    return loss.item()
    #<


def evaluasi(model, x, y):
    """Kembalikan (loss, accuracy) sebagai float. Dropout harus mati dan gradient tidak dihitung."""
    #>
    model.eval()
    with torch.no_grad():
        logit = model(x)
        return F.cross_entropy(logit, y).item(), (logit.argmax(-1) == y).float().mean().item()
    #<


# --- BERBURU BUG: tiga fungsi di bawah berjalan tanpa error, tetapi salah. Perbaiki. ---
def loss_klasifikasi(logit, y):
    """BUG 1. Gejala: loss turun sangat lambat dan tidak pernah mendekati 0."""
    #>
    #~ return F.cross_entropy(torch.softmax(logit, dim=-1), y)
    return F.cross_entropy(logit, y)
    #<


def normalisasi(x_latih, x_uji):
    """BUG 2. Gejala: skor uji sedikit terlalu bagus dan tidak terulang di data baru."""
    #>
    #~ semua = torch.cat([x_latih, x_uji])
    #~ m, s = semua.mean(), semua.std()
    #~ return (x_latih - m) / s, (x_uji - m) / s
    m, s = x_latih.mean(), x_latih.std()
    return (x_latih - m) / s, (x_uji - m) / s
    #<


def pasangan_lm(token):
    """BUG 3. Gejala: loss language model turun ke hampir 0, tetapi teksnya hanya mengulang.

    Kembalikan (masukan, target) untuk memprediksi token BERIKUTNYA.
    """
    #>
    #~ return token[:-1], token[:-1]
    return token[:-1], token[1:]
    #<


def latih_dengan_henti_dini(model, opt, latih, val, epoch_maks, sabar):
    """Latih satu batch penuh per epoch. Berhenti bila loss val tidak membaik selama `sabar` epoch.

    Kembalikan (weight terbaik, daftar (loss latih, loss val)). Pakai copy.deepcopy(model.state_dict()).
    """
    #>
    terbaik, bobot, tunggu, riwayat = math.inf, None, 0, []
    for _ in range(epoch_maks):
        l = langkah_latih(model, opt, *latih)
        v, _akurasi = evaluasi(model, *val)
        riwayat.append((l, v))
        if v < terbaik:
            terbaik, bobot, tunggu = v, copy.deepcopy(model.state_dict()), 0
        else:
            tunggu += 1
            if tunggu >= sabar:
                break
    return bobot, riwayat
    #<


# ---------------------------------------------------------------- pengecekan
def buat_mlp(dropout=0.0, lebar=128, seed=0):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(64, lebar), nn.ReLU(), nn.Dropout(dropout), nn.Linear(lebar, 10))


def data():
    d = load_digits()
    x, y = torch.tensor(d.data, dtype=torch.float32), torch.tensor(d.target)
    urut = torch.randperm(len(x), generator=torch.Generator().manual_seed(0))
    x, y = x[urut], y[urut]
    m, s = x[:1000].mean(), x[:1000].std()
    x = (x - m) / s
    return (x[:1000], y[:1000]), (x[1000:1400], y[1000:1400]), (x[1400:], y[1400:])


def uji_langkah():
    (x, y), *_ = data()
    m = buat_mlp(); opt = torch.optim.SGD(m.parameters(), lr=.1)
    r = buat_mlp(); ropt = torch.optim.SGD(r.parameters(), lr=.1)
    for _ in range(3):
        langkah_latih(m, opt, x[:32], y[:32])
        ropt.zero_grad(); F.cross_entropy(r(x[:32]), y[:32]).backward(); ropt.step()
    assert all(torch.allclose(a, b) for a, b in zip(m.parameters(), r.parameters())), \
        "bobot berbeda dari acuan. Apakah grad lama ikut terbawa?"


def uji_hafal_satu_batch():
    (x, y), *_ = data()
    m = buat_mlp(); opt = torch.optim.AdamW(m.parameters(), lr=1e-2)
    awal = F.cross_entropy(m(x[:16]), y[:16]).item()
    assert abs(awal - math.log(10)) < 1, f"loss awal harus dekat ln(10)=2.30, dapat {awal:.2f}"
    for _ in range(100):
        l = langkah_latih(m, opt, x[:16], y[:16])
    assert l < .01, f"model harus bisa menghafal 16 contoh, loss {l:.3f}"


def uji_evaluasi():
    (x, y), *_ = data()
    m = buat_mlp(dropout=.5)
    assert evaluasi(m, x, y) == evaluasi(m, x, y), "hasil berubah tiap dipanggil. Dropout masih aktif?"


def uji_bug1():
    assert loss_klasifikasi(torch.tensor([[50., 0, 0]]), torch.tensor([0])).item() < 1e-6, \
        "prediksi benar yang sangat yakin harus memberi loss mendekati 0"


def uji_bug2():
    a = torch.randn(100)
    p, _ = normalisasi(a, torch.randn(50))
    q, _ = normalisasi(a, torch.randn(50) + 100)
    assert torch.allclose(p, q), "data uji memengaruhi cara data latih dinormalisasi"


def uji_bug3():
    x, y = pasangan_lm(torch.tensor([5, 6, 7, 8]))
    assert x.tolist() == [5, 6, 7] and y.tolist() == [6, 7, 8], "target harus bergeser satu langkah ke depan"


def uji_henti():
    latih, val, _ = data()
    kecil = (latih[0][:60], latih[1][:60])
    m = buat_mlp(); opt = torch.optim.AdamW(m.parameters(), lr=1e-2)
    bobot, r = latih_dengan_henti_dini(m, opt, kecil, val, 500, 10)
    v = [b for _, b in r]
    assert len(r) < 500, "tidak pernah berhenti"
    assert len(r) - 1 - v.index(min(v)) == 10, "harus berhenti tepat 10 epoch setelah titik terbaik"
    m.load_state_dict(bobot)
    assert abs(evaluasi(m, *val)[0] - min(v)) < 1e-6, "bobot yang dikembalikan bukan yang terbaik (deepcopy?)"


def eksperimen():
    latih, val, uji = data()
    print("  1) Data lebih banyak vs model yang sama (3 seed, akurasi uji)")
    baris = []
    for n in [30, 100, 300, 1000]:
        a_latih, a_uji = [], []
        for seed in range(3):
            m = buat_mlp(seed=seed); opt = torch.optim.AdamW(m.parameters(), lr=3e-3)
            sub = (latih[0][:n], latih[1][:n])
            bobot, _ = latih_dengan_henti_dini(m, opt, sub, val, 300, 20)
            m.load_state_dict(bobot)
            a_latih.append(evaluasi(m, *sub)[1]); a_uji.append(evaluasi(m, *uji)[1])
        baris.append([n, f"{sum(a_latih) / 3:.1%}", f"{sum(a_uji) / 3:.1%}", f"{min(a_uji):.1%} - {max(a_uji):.1%}"])
    tabel(["contoh latih", "akurasi latih", "akurasi uji", "rentang seed"], baris)

    m = buat_mlp(lebar=512); opt = torch.optim.AdamW(m.parameters(), lr=3e-3)
    _, r = latih_dengan_henti_dini(m, opt, (latih[0][:100], latih[1][:100]), val, 250, 250)
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.plot([a for a, _ in r], label="latih"); ax.plot([b for _, b in r], label="validasi")
    ax.set(xlabel="epoch", ylabel="loss", title="Overfitting dengan 100 contoh"); ax.legend()
    fig.tight_layout(); fig.savefig(HASIL / "lab05_overfit.png", dpi=150); tunjukkan(HASIL / "lab05_overfit.png")
    v = [b for _, b in r]
    print(f"\n  2) Loss validasi terbaik {min(v):.3f} di epoch {v.index(min(v))}, akhir {v[-1]:.3f}. Loss latih akhir {r[-1][0]:.5f}")
    print("  Grafik: hasil/lab05_overfit.png\n")


if __name__ == "__main__":
    p = Pengecek("LAB 05  Training yang benar")
    p.cek("langkah latih", uji_langkah)
    p.cek("loss awal wajar dan bisa menghafal satu batch", uji_hafal_satu_batch)
    p.cek("evaluasi deterministik", uji_evaluasi)
    p.cek("bug 1: loss", uji_bug1)
    p.cek("bug 2: normalisasi", uji_bug2)
    p.cek("bug 3: target model bahasa", uji_bug3)
    p.cek("early stopping", uji_henti)
    if p.semua_lulus():
        eksperimen()
