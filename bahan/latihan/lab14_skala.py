"""LAB 14. Menghitung biaya training sebelum mengeluarkan uang.

"""
import math
import numpy as np
import torch
import torch.nn.functional as F
from bantu import Pengecek, tabel
from data_chat import korpus
from model_gpt import GPT, latih, nilai


def jumlah_parameter(vocab, konteks, dim, lapis):
    """Jumlah parameter GPT mini tanpa membuat modelnya."""
    # Petunjuk: embedding token + posisi, lalu per layer: qkv, keluar, 2 LayerNorm, MLP, lalu LayerNorm dan head. Jangan lupa bias.
    #>
    attention = (dim * 3 * dim + 3 * dim) + (dim * dim + dim)
    mlp = (dim * 4 * dim + 4 * dim) + (4 * dim * dim + dim)
    return vocab * dim + konteks * dim + lapis * (attention + mlp + 4 * dim) + 2 * dim + dim * vocab + vocab
    #<


def memori_training_gb(parameter, byte=4):
    """Memori minimal untuk weight, gradient, dan dua catatan milik Adam. Dalam GB (1e9 byte)."""
    #>
    return parameter * byte * 4 / 1e9
    #<


def rencana_chinchilla(flop, token_per_parameter=20):
    """Dengan biaya = 6 x parameter x token, kembalikan (parameter, token) yang seimbang."""
    #>
    parameter = math.sqrt(flop / (6 * token_per_parameter))
    return parameter, token_per_parameter * parameter
    #<


def gradient_accumulation(model, x, y, potong):
    """Isi .grad seolah-olah batch diproses utuh, padahal dipotong menjadi beberapa bagian kecil."""
    # Petunjuk: loss tiap bagian adalah rata-rata, jadi timbang dengan (isi bagian / isi batch) sebelum backward.
    #>
    model.zero_grad()
    for a, b in zip(x.chunk(potong), y.chunk(potong)):
        (F.cross_entropy(model(a), b) * len(a) / len(x)).backward()
    #<


def cocokkan_hukum_pangkat(N, L):
    """Cari a dan b supaya L = a * N**(-b), dengan garis lurus di skala log."""
    #>
    m, c = np.polyfit(np.log(N), np.log(L), 1)
    return math.exp(c), -m
    #<


# ---------------------------------------------------------------- pengecekan
def uji_parameter():
    for v, k, d, l in [(30, 48, 64, 2), (50, 16, 32, 3)]:
        assert jumlah_parameter(v, k, d, l) == sum(p.numel() for p in GPT(v, k, d, 4, l).parameters()), "belum sama dengan model aslinya"


def uji_memori():
    assert abs(memori_training_gb(7e9) - 112) < 1e-9, "7 miliar parameter, 4 byte, 4 salinan = 112 GB"


def uji_chinchilla():
    n, t = rencana_chinchilla(6 * 70e9 * 1.4e12)
    assert abs(n / 70e9 - 1) < 1e-6 and abs(t / 1.4e12 - 1) < 1e-6


def uji_akumulasi():
    torch.manual_seed(0); m = torch.nn.Linear(5, 3); x, y = torch.randn(10, 5), torch.randint(3, (10,))
    F.cross_entropy(m(x), y).backward(); acuan = m.weight.grad.clone()
    gradient_accumulation(m, x, y, 4)
    assert torch.allclose(m.weight.grad, acuan, atol=1e-6), "gradient berbeda dari batch utuh"


def uji_pangkat():
    N = np.array([1e3, 1e4, 1e5]); a, b = cocokkan_hukum_pangkat(N, 5 * N ** -.2)
    assert abs(a - 5) < 1e-6 and abs(b - .2) < 1e-9


def eksperimen():
    teks = korpus(12000); huruf = sorted(set(teks)); ke = {c: i for i, c in enumerate(huruf)}
    A, B = (torch.tensor([ke[c] for c in s]) for s in (teks, korpus(1500, 99)))
    N, L = [], []
    for dim in (8, 16, 32, 64, 128):
        torch.manual_seed(0)
        N.append(jumlah_parameter(len(huruf), 48, dim, 2)); L.append(nilai(latih(GPT(len(huruf), dim=dim), A, 350), B))
    a, b = cocokkan_hukum_pangkat(N[:3], L[:3])
    print("  Hukum pangkat dicocokkan dari tiga model terkecil, lalu dipakai menebak dua berikutnya")
    tabel(["dim", "parameter", "loss sungguhan", "tebakan"], [[d, f"{n:,}", f"{l:.3f}", f"{a * n ** -b:.3f}" + (" (dicocokkan)" if i < 3 else "")] for i, (d, n, l) in enumerate(zip((8, 16, 32, 64, 128), N, L))])
    print("\n  Biaya melatih model yang seimbang")
    tabel(["biaya (FLOP)", "parameter", "token", "memori training"], [[f"1e{e}", f"{n / 1e9:.2f} miliar", f"{t / 1e9:,.0f} miliar", f"{memori_training_gb(n):,.0f} GB"] for e in (20, 21, 22, 23) for n, t in [rencana_chinchilla(10 ** e)]])
    print("\n  Pertanyaan: di mana tebakan meleset? Batas bawah loss (entropy data) tidak ada di rumus ini.\n")


if __name__ == "__main__":
    p = Pengecek("LAB 14  Scaling dan biaya training")
    p.cek("menghitung parameter", uji_parameter)
    p.cek("memori training", uji_memori)
    p.cek("rencana Chinchilla", uji_chinchilla)
    p.cek("gradient accumulation", uji_akumulasi)
    p.cek("mencocokkan scaling law", uji_pangkat)
    if p.semua_lulus():
        eksperimen()
