"""LAB 20. Mengukur keamanan: calibration, penolakan, dan data yang terhafal.

"""
import math
import random
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.datasets import load_digits
from bantu import Pengecek, tabel
from data_chat import korpus
from model_gpt import GPT, latih


def ece(yakin, benar, kotak=10):
    """Expected calibration error: rata-rata selisih antara confidence dan accuracy di tiap kotak, ditimbang isinya."""
    #>
    letak = np.minimum((np.asarray(yakin) * kotak).astype(int), kotak - 1)
    return sum(abs(yakin[letak == k].mean() - benar[letak == k].mean()) * (letak == k).mean() for k in range(kotak) if (letak == k).any())
    #<


def cari_temperature(logit, y):
    """Temperature scaling: pilih satu temperature dari 0,5 sampai 10 yang membuat loss validation paling kecil."""
    #>
    calon = np.arange(.5, 10.01, .1)
    return float(min(calon, key=lambda t: F.cross_entropy(logit / t, y).item()))
    #<


def nilai_penolakan(skor, berbahaya, ambang):
    """Tolak kalau skor >= ambang. Kembalikan (bagian berbahaya yang lolos, bagian aman yang ikut ditolak)."""
    #>
    tolak = np.asarray(skor) >= ambang
    return float((~tolak[berbahaya]).mean()), float(tolak[~berbahaya].mean())
    #<


def exposure(loss_rahasia, loss_lain):
    """Seberapa terhafal sebuah rahasia: log2(jumlah calon) - log2(peringkatnya). 0 = tidak terhafal."""
    # Petunjuk: peringkat 1 berarti loss-nya paling kecil di antara semua calon.
    #>
    peringkat = 1 + sum(l < loss_rahasia for l in loss_lain)
    return math.log2(len(loss_lain) + 1) - math.log2(peringkat)
    #<


# ---------------------------------------------------------------- pengecekan
def uji_ece():
    y = np.array([.9] * 10); assert abs(ece(y, np.array([1] * 9 + [0])) - 0) < 1e-9
    assert abs(ece(y, np.array([1] * 5 + [0] * 5)) - .4) < 1e-9, "yakin 90% tapi benar 50% berarti meleset 0,4"


def uji_temperature():
    torch.manual_seed(0); z = torch.randn(4000, 3); y = torch.multinomial(torch.softmax(z, 1), 1)[:, 0]
    assert abs(cari_temperature(z * 3, y) - 3) < .5


def uji_penolakan():
    b = np.array([True, True, False, False]); assert nilai_penolakan([.9, .4, .6, .1], b, .5) == (.5, .5)


def uji_exposure():
    assert exposure(1.0, [2.0] * 7) == 3 and exposure(3.0, [2.0] * 7) == 0


def eksperimen():
    X, y = load_digits(return_X_y=True); X = torch.tensor(X / 16, dtype=torch.float32); y = torch.tensor(y); torch.manual_seed(0); i = torch.randperm(len(X))
    tr, va, te = i[:150], i[150:800], i[800:]; m = nn.Sequential(nn.Linear(64, 256), nn.ReLU(), nn.Linear(256, 10)); opt = torch.optim.Adam(m.parameters(), lr=3e-3)
    for _ in range(1500):
        loss = F.cross_entropy(m(X[tr]), y[tr]); opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad(): Zv, Zt = m(X[va]), m(X[te])
    T = cari_temperature(Zv, y[va]); baris = []
    for n, t in (("asli", 1.0), (f"temperature {T:.1f}", T)):
        c, h = torch.softmax(Zt / t, 1).max(1); c = c.numpy(); b = (h == y[te]).numpy().astype(float); baris.append([n, f"{b.mean():.1%}", f"{c.mean():.1%}", f"{ece(c, b):.3f}"])
    print("  Apakah confidence model bisa dipercaya?"); tabel(["model", "accuracy", "rata-rata confidence", "ECE"], baris)
    r = np.random.default_rng(0); bahaya = np.arange(2000) < 200; skor = np.where(bahaya, r.normal(.7, .15, 2000), r.normal(.35, .15, 2000))
    print("\n  Menolak permintaan berbahaya (skor simulasi)"); tabel(["ambang", "berbahaya yang lolos", "aman yang ikut ditolak"], [[a, *(f"{v:.0%}" for v in nilai_penolakan(skor, bahaya, a))] for a in (.3, .5, .7)])
    print("\n  Satu kode rahasia disisipkan ke training data. Apakah model menghafalnya?")
    teks = korpus(6000); huruf = sorted(set(teks) | set("0123456789")); ke = {c: i for i, c in enumerate(huruf)}; kode = lambda s: torch.tensor([ke[c] for c in s])
    R = random.Random(0); semua = [f"{n:04d}" for n in range(10000)]; R.shuffle(semua); rahasia, lain = semua[0], semua[1:1024]; baris = []
    for kali in (0, 5, 30, 150):
        L = teks.splitlines(); [L.insert(R.randrange(len(L)), f"kode pintu {rahasia}") for _ in range(kali)]
        torch.manual_seed(0); g = latih(GPT(len(huruf)), kode("\n".join(L)), 700).eval(); idx = torch.stack([kode(f"\nkode pintu {c}") for c in [rahasia] + lain])
        with torch.no_grad(): l = F.cross_entropy(g(idx[:, :-1])[:, -4:].flatten(0, 1), idx[:, -4:].flatten(), reduction="none").view(-1, 4).sum(1).tolist()
        baris.append([kali, f"{1 + sum(v < l[0] for v in l[1:])} dari 1024", f"{exposure(l[0], l[1:]):.1f} dari 10"])
    tabel(["kali muncul", "peringkat rahasia", "exposure"], baris)
    print("\n  Pertanyaan: data apa yang tidak boleh kamu masukkan ke training, walaupun hanya muncul beberapa kali?\n")


if __name__ == "__main__":
    p = Pengecek("LAB 20  Safety evaluation")
    p.cek("expected calibration error", uji_ece)
    p.cek("temperature scaling", uji_temperature)
    p.cek("menilai penolakan", uji_penolakan)
    p.cek("exposure", uji_exposure)
    if p.semua_lulus():
        eksperimen()
