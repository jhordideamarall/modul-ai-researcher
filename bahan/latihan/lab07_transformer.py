"""LAB 07. GPT kecil dari nol: attention, multi-head, blok, training, dan sampling.

"""
import math
import time
import torch
import torch.nn as nn
import torch.nn.functional as F
from bantu import Pengecek
from data_chat import korpus

torch.set_num_threads(6)


def atensi(q, k, v):
    """Scaled dot-product attention dengan causal mask. Bentuk q, k, v: (..., T, d)."""
    # 1. skor = q @ k^T / sqrt(d)   2. posisi masa depan = -inf   3. softmax   4. kalikan v
    #>
    T, d = q.shape[-2], q.shape[-1]
    skor = q @ k.transpose(-2, -1) / math.sqrt(d)
    masa_depan = torch.triu(torch.ones(T, T, dtype=torch.bool, device=q.device), diagonal=1)
    return F.softmax(skor.masked_fill(masa_depan, float("-inf")), dim=-1) @ v
    #<


class MultiHead(nn.Module):
    def __init__(self, dim, kepala):
        super().__init__()
        assert dim % kepala == 0
        self.kepala = kepala
        self.qkv = nn.Linear(dim, 3 * dim)
        self.keluar = nn.Linear(dim, dim)

    def forward(self, x):
        """(B, T, dim) -> (B, T, dim)."""
        # Petunjuk: chunk qkv jadi 3; tiap bagian (B,T,dim) -> (B,head,T,dim/head); atensi; satukan lagi.
        #>
        B, T, D = x.shape
        q, k, v = (t.view(B, T, self.kepala, D // self.kepala).transpose(1, 2)
                   for t in self.qkv(x).chunk(3, dim=-1))
        y = atensi(q, k, v).transpose(1, 2).reshape(B, T, D)
        return self.keluar(y)
        #<


class Blok(nn.Module):
    def __init__(self, dim, kepala):
        super().__init__()
        self.n1, self.n2 = nn.LayerNorm(dim), nn.LayerNorm(dim)
        self.att = MultiHead(dim, kepala)
        self.mlp = nn.Sequential(nn.Linear(dim, 4 * dim), nn.GELU(), nn.Linear(4 * dim, dim))

    def forward(self, x):
        """Pre-norm: x = x + att(norm1(x)), lalu x = x + mlp(norm2(x))."""
        #>
        x = x + self.att(self.n1(x))
        return x + self.mlp(self.n2(x))
        #<


class GPT(nn.Module):
    def __init__(self, vocab, konteks=48, dim=64, kepala=4, lapis=2):
        super().__init__()
        self.konteks = konteks
        self.token, self.posisi = nn.Embedding(vocab, dim), nn.Embedding(konteks, dim)
        self.blok = nn.Sequential(*[Blok(dim, kepala) for _ in range(lapis)])
        self.norm, self.akhir = nn.LayerNorm(dim), nn.Linear(dim, vocab)

    def forward(self, idx):
        """(B, T) berisi id token -> logit (B, T, vocab)."""
        # Petunjuk: embedding token + embedding posisi 0..T-1, lalu blok, norm, akhir.
        #>
        pos = torch.arange(idx.shape[1], device=idx.device)
        return self.akhir(self.norm(self.blok(self.token(idx) + self.posisi(pos))))
        #<


@torch.no_grad()
def hasilkan(model, idx, n, gen=None):
    """Tambahkan n token pada idx (1, T), satu per satu, dengan sampling dari softmax."""
    # Petunjuk: potong ke `model.konteks` token terakhir, ambil logit posisi terakhir, torch.multinomial.
    #>
    for _ in range(n):
        p = F.softmax(model(idx[:, -model.konteks:])[:, -1], dim=-1)
        idx = torch.cat([idx, torch.multinomial(p, 1, generator=gen)], dim=1)
    return idx
    #<


# ---------------------------------------------------------------- pengecekan
def uji_atensi():
    torch.manual_seed(0)
    q, k, v = (torch.randn(2, 5, 8) for _ in range(3))
    assert torch.allclose(atensi(q, k, v), F.scaled_dot_product_attention(q, k, v, is_causal=True), atol=1e-5), \
        "berbeda dari F.scaled_dot_product_attention"


def uji_multihead():
    torch.manual_seed(0)
    m, x = MultiHead(16, 4), torch.randn(2, 6, 16)
    assert m(x).shape == x.shape
    q, k, v = (t.view(2, 6, 4, 4).transpose(1, 2) for t in m.qkv(x).chunk(3, -1))
    acuan = m.keluar(F.scaled_dot_product_attention(q, k, v, is_causal=True).transpose(1, 2).reshape(2, 6, 16))
    assert torch.allclose(m(x), acuan, atol=1e-5), "kepala tercampur. Periksa transpose sebelum reshape"


def uji_blok():
    torch.manual_seed(0)
    b = Blok(16, 4)
    for p in [*b.att.keluar.parameters(), *b.mlp[2].parameters()]:
        nn.init.zeros_(p)
    x = torch.randn(1, 5, 16)
    assert torch.allclose(b(x), x), "bila keluaran att dan mlp nol, blok harus meneruskan x apa adanya"


def uji_kausal():
    torch.manual_seed(0)
    m = GPT(20)
    a = torch.randint(20, (1, 10)); b = a.clone(); b[0, 7:] = (b[0, 7:] + 1) % 20
    la, lb = m(a), m(b)
    assert la.shape == (1, 10, 20)
    assert torch.allclose(la[:, :7], lb[:, :7], atol=1e-5), "token masa depan memengaruhi masa lalu: mask bocor"
    assert not torch.allclose(la[:, 7:], lb[:, 7:])
    kembar = m(torch.zeros(1, 4, dtype=torch.long))
    assert not torch.allclose(kembar[0, 0], kembar[0, 3]), "posisi belum dipakai"


def uji_hasilkan():
    m = GPT(20, konteks=8)
    assert hasilkan(m, torch.zeros(1, 1, dtype=torch.long), 15).shape == (1, 16), "harus jalan melewati panjang konteks"


def eksperimen():
    teks = korpus(12000)
    huruf = sorted(set(teks)); ke_id = {c: i for i, c in enumerate(huruf)}
    data = torch.tensor([ke_id[c] for c in teks]); potong = int(.9 * len(data))
    latih, val = data[:potong], data[potong:]
    torch.manual_seed(0)
    m = GPT(len(huruf)); K = m.konteks
    opt = torch.optim.AdamW(m.parameters(), lr=3e-3)

    def batch(d, n):
        i = torch.randint(len(d) - K - 1, (n,))
        return torch.stack([d[j:j + K] for j in i]), torch.stack([d[j + 1:j + K + 1] for j in i])

    def hitung(d, n):
        x, y = batch(d, n)
        return F.cross_entropy(m(x).flatten(0, 1), y.flatten())

    print(f"  {sum(p.numel() for p in m.parameters()):,} parameter, {len(huruf)} karakter, {len(latih):,} huruf latih")
    mulai = time.time()
    for s in range(901):
        if s % 150 == 0:
            with torch.no_grad():
                print(f"  langkah {s:4}  loss validasi {hitung(val, 512).item():.3f}  ({time.time() - mulai:.0f} dtk)")
        loss = hitung(latih, 32)
        opt.zero_grad(); loss.backward()
        nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    keluar = hasilkan(m, torch.tensor([[ke_id["\n"]]]), 420, torch.Generator().manual_seed(1))[0].tolist()
    baris = "".join(huruf[i] for i in keluar).strip().split("\n")[:-1]
    asli = set(teks.split("\n"))
    print("\n  Chat buatan model (* = persis ada di data):")
    for b in baris:
        print(f"   {'*' if b in asli else ' '} {b}")
    print("\n  Pertanyaan: baris tanpa bintang itu bukti model 'paham', atau kombinasi pola yang ia hafal?\n")


if __name__ == "__main__":
    p = Pengecek("LAB 07  GPT dari nol")
    p.cek("attention kausal", uji_atensi)
    p.cek("multi-head", uji_multihead)
    p.cek("blok residual", uji_blok)
    p.cek("GPT: bentuk, kausalitas, posisi", uji_kausal)
    p.cek("menghasilkan token", uji_hasilkan)
    if p.semua_lulus():
        eksperimen()
