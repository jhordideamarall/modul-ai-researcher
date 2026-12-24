"""GPT mini siap pakai untuk lab 08 dan 11. Versi buatanmu sendiri ada di lab 07."""
import torch
import torch.nn as nn
import torch.nn.functional as F


class Blok(nn.Module):
    def __init__(self, dim, kepala, residual=True):
        super().__init__()
        self.kepala, self.residual = kepala, residual
        self.qkv, self.keluar = nn.Linear(dim, 3 * dim), nn.Linear(dim, dim)
        self.n1, self.n2 = nn.LayerNorm(dim), nn.LayerNorm(dim)
        self.mlp = nn.Sequential(nn.Linear(dim, 4 * dim), nn.GELU(), nn.Linear(4 * dim, dim))

    def atensi(self, x):
        B, T, D = x.shape
        q, k, v = (t.view(B, T, self.kepala, -1).transpose(1, 2) for t in self.qkv(x).chunk(3, dim=-1))
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        return self.keluar(y.transpose(1, 2).reshape(B, T, D))

    def forward(self, x):
        if self.residual:
            x = x + self.atensi(self.n1(x))
            return x + self.mlp(self.n2(x))
        return self.mlp(self.n2(self.atensi(self.n1(x))))


class GPT(nn.Module):
    def __init__(self, vocab, konteks=48, dim=64, kepala=4, lapis=2, posisi=True, residual=True):
        super().__init__()
        self.konteks = konteks
        self.token = nn.Embedding(vocab, dim)
        self.posisi = nn.Embedding(konteks, dim) if posisi else None
        self.blok = nn.ModuleList(Blok(dim, kepala, residual) for _ in range(lapis))
        self.norm, self.kepala = nn.LayerNorm(dim), nn.Linear(dim, vocab)

    def forward(self, idx):
        x = self.token(idx)
        if self.posisi is not None:
            x = x + self.posisi(torch.arange(idx.shape[1], device=idx.device))
        for b in self.blok:
            x = b(x)
        return self.kepala(self.norm(x))


def loss_lm(model, x, y):
    logit = model(x)
    return F.cross_entropy(logit.flatten(0, 1), y.flatten())


def ambil_batch(data, konteks, ukuran, gen):
    i = torch.randint(len(data) - konteks - 1, (ukuran,), generator=gen)
    x = torch.stack([data[j:j + konteks] for j in i])
    y = torch.stack([data[j + 1:j + konteks + 1] for j in i])
    return x, y


def latih(model, data, langkah, lr=3e-3, ukuran=32, seed=0, parameter=None):
    gen = torch.Generator().manual_seed(seed)
    opt = torch.optim.AdamW(parameter or model.parameters(), lr=lr)
    model.train()
    for _ in range(langkah):
        loss = loss_lm(model, *ambil_batch(data, model.konteks, ukuran, gen))
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
    return model


@torch.no_grad()
def nilai(model, data, batch=20, ukuran=64, seed=123):
    gen = torch.Generator().manual_seed(seed)  # batch evaluation selalu sama agar adil
    model.eval()
    return sum(loss_lm(model, *ambil_batch(data, model.konteks, ukuran, gen)).item() for _ in range(batch)) / batch
