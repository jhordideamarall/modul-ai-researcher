"""LAB 19. Gambar: patch, contrastive learning, dan diffusion dari nol.

"""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import torch
import torch.nn as nn
import torch.nn.functional as F
from bantu import HASIL, Pengecek, tabel, tunjukkan


def jadi_patch(gambar, p):
    """Potong gambar (C, H, W) menjadi kotak p x p. Kembalikan (jumlah kotak, C * p * p), urut dari kiri atas."""
    #>
    C, H, W = gambar.shape
    return gambar.reshape(C, H // p, p, W // p, p).permute(1, 3, 0, 2, 4).reshape(-1, C * p * p)
    #<


def loss_contrastive(gambar, teks, tau=0.07):
    """Loss ala CLIP. Baris ke-i di gambar berpasangan dengan baris ke-i di teks. Keduanya (N, D)."""
    # Petunjuk: normalisasi, hitung semua cosine / tau, lalu rata-ratakan cross-entropy arah gambar->teks dan teks->gambar.
    #>
    s = F.normalize(gambar, dim=1) @ F.normalize(teks, dim=1).T / tau
    y = torch.arange(len(s))
    return (F.cross_entropy(s, y) + F.cross_entropy(s.T, y)) / 2
    #<


def tambah_noise(x0, eps, alfa_bar):
    """Maju langsung ke tahap mana pun: campur data dengan noise. alfa_bar 1 = data bersih, 0 = noise murni."""
    #>
    return alfa_bar.sqrt() * x0 + (1 - alfa_bar).sqrt() * eps
    #<


def tebak_bersih(xt, eps, alfa_bar):
    """Kebalikannya: dari xt dan tebakan noise, hitung kembali x0."""
    #>
    return (xt - (1 - alfa_bar).sqrt() * eps) / alfa_bar.sqrt()
    #<


# ---------------------------------------------------------------- pengecekan
def uji_patch():
    g = torch.arange(16.).reshape(1, 4, 4); p = jadi_patch(g, 2)
    assert p.shape == (4, 4) and p[0].tolist() == [0, 1, 4, 5] and p[1].tolist() == [2, 3, 6, 7]


def uji_contrastive():
    I = torch.eye(4); assert loss_contrastive(I, I) < .01 and loss_contrastive(I, I.roll(1, 0)) > 5
    n = torch.ones(4, 3); assert abs(loss_contrastive(n, n) - math.log(4)) < 1e-4, "kalau semua sama, menebak 1 dari 4"


def uji_noise():
    torch.manual_seed(0); x, e = torch.randn(2, 6, 2); a = torch.tensor(.3)
    assert torch.allclose(tambah_noise(x, e, torch.tensor(1.)), x) and torch.allclose(tambah_noise(x, e, torch.tensor(0.)), e)
    assert torch.allclose(tebak_bersih(tambah_noise(x, e, a), e, a), x, atol=1e-5)


def cincin(n, g):
    s = torch.rand(n, generator=g) * 2 * math.pi
    return torch.stack([s.cos(), s.sin()], 1) * 1.5 + torch.randn(n, 2, generator=g) * .05


def eksperimen():
    T = 100; beta = torch.linspace(1e-4, .08, T); alfa = 1 - beta; ab = torch.cumprod(alfa, 0)
    g = torch.Generator().manual_seed(0); torch.manual_seed(0)
    waktu = lambda t: torch.cat([torch.sin(t[:, None] / T * f) for f in (1, 3, 9, 27)] + [torch.cos(t[:, None] / T * f) for f in (1, 3, 9, 27)], 1)
    m = nn.Sequential(nn.Linear(10, 128), nn.SiLU(), nn.Linear(128, 128), nn.SiLU(), nn.Linear(128, 2)); opt = torch.optim.AdamW(m.parameters(), lr=2e-3)
    for _ in range(4000):
        x0 = cincin(256, g); t = torch.randint(T, (256,), generator=g); e = torch.randn(256, 2, generator=g)
        loss = F.mse_loss(m(torch.cat([tambah_noise(x0, e, ab[t][:, None]), waktu(t.float())], 1)), e)
        opt.zero_grad(); loss.backward(); opt.step()
    jarak = lambda x: (x.norm(dim=1) - 1.5).abs().mean().item()
    x = torch.randn(1000, 2, generator=g); simpan = [("noise murni", x)]
    with torch.no_grad():
        for t in reversed(range(T)):
            e = m(torch.cat([x, waktu(torch.full((1000,), float(t)))], 1))
            x = (x - beta[t] / (1 - ab[t]).sqrt() * e) / alfa[t].sqrt() + (beta[t].sqrt() * torch.randn(1000, 2, generator=g) if t else 0)
            if t in (50, 20, 0): simpan.append((f"sisa {t} langkah" if t else "selesai", x))
    print("  Diffusion belajar menggambar cincin dari noise"); tabel(["tahap", "rata-rata jarak ke cincin"], [[n, f"{jarak(v):.3f}"] for n, v in simpan] + [["data asli", f"{jarak(cincin(1000, g)):.3f}"]])
    fig, ax = plt.subplots(1, 4, figsize=(12, 3))
    for s, (n, v) in zip(ax, simpan):
        s.scatter(v[:, 0], v[:, 1], s=3); s.set_title(n); s.set_xlim(-3, 3); s.set_ylim(-3, 3); s.set_aspect("equal")
    fig.savefig(HASIL / "diffusion.png", dpi=110, bbox_inches="tight"); tunjukkan(HASIL / "diffusion.png")
    print("\n  Pertanyaan: model hanya dilatih menebak noise. Dari mana bentuk cincinnya muncul?\n")


if __name__ == "__main__":
    p = Pengecek("LAB 19  Gambar dan diffusion")
    p.cek("gambar menjadi patch", uji_patch)
    p.cek("contrastive loss", uji_contrastive)
    p.cek("menambah dan membuang noise", uji_noise)
    if p.semua_lulus():
        eksperimen()
