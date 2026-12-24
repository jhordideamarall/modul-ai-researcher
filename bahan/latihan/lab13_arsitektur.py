"""LAB 13. Bagian dalam LLM modern: RoPE, KV cache, quantization, dan mixture of experts.

"""
import copy
import math
import time
import torch
import torch.nn as nn
from bantu import Pengecek, tabel
from data_chat import korpus
from model_gpt import GPT, latih, nilai


def rope(x, posisi, dasar=10000.0):
    """Putar setiap pasangan angka di x sesuai posisinya. x: (T, D) dengan D genap, posisi: (T,)."""
    # Petunjuk: pasangan ke-i adalah kolom i dan i + D/2. Sudutnya posisi / dasar**(2i/D).
    #>
    D = x.shape[-1]
    laju = dasar ** (-torch.arange(0, D, 2).float() / D)
    sudut = posisi[:, None].float() * laju
    a, b = x[..., :D // 2], x[..., D // 2:]
    return torch.cat([a * sudut.cos() - b * sudut.sin(), a * sudut.sin() + b * sudut.cos()], dim=-1)
    #<


def attention_satu_token(q, k, v, cache):
    """Attention untuk satu token baru. q, k, v: (D,). cache: None atau (K, V) dari token sebelumnya.

    Kembalikan (keluaran, cache_baru).
    """
    # Petunjuk: tempel k dan v ke cache, lalu hitung softmax(K q / akar D) hanya untuk token baru.
    #>
    K = k[None] if cache is None else torch.cat([cache[0], k[None]])
    V = v[None] if cache is None else torch.cat([cache[1], v[None]])
    w = torch.softmax(K @ q / math.sqrt(len(q)), dim=0)
    return w @ V, (K, V)
    #<


def kuantisasi(W, bit=8):
    """Simpan matrix sebagai bilangan bulat, satu skala per baris. Kembalikan (bulat, skala)."""
    # Petunjuk: batas = 2**(bit-1) - 1. skala = nilai mutlak terbesar di baris / batas.
    #>
    batas = 2 ** (bit - 1) - 1
    skala = W.abs().amax(dim=1, keepdim=True).clamp_min(1e-12) / batas
    return torch.round(W / skala).clamp(-batas, batas).to(torch.int8), skala
    #<


def pilih_expert(logit, k=2):
    """Router MoE: simpan k expert dengan skor tertinggi, weight-nya berjumlah 1, sisanya 0. logit: (E,)."""
    #>
    nilai_k, indeks = torch.topk(logit, k)
    return torch.zeros_like(logit).scatter(0, indeks, torch.softmax(nilai_k, dim=0))
    #<


# ---------------------------------------------------------------- pengecekan
def uji_rope():
    torch.manual_seed(0); a, b = torch.randn(1, 8), torch.randn(1, 8)
    p = lambda x, i: rope(x, torch.tensor([i]))[0]
    assert torch.allclose(p(a, 0), a[0]), "posisi 0 tidak boleh berubah"
    assert torch.allclose(p(a, 7).norm(), a.norm(), atol=1e-5), "putaran tidak boleh mengubah panjang vector"
    assert torch.allclose(p(a, 3) @ p(b, 5), p(a, 13) @ p(b, 15), atol=1e-4), "dot product harus hanya bergantung pada jarak"


def uji_cache():
    torch.manual_seed(1); Q, K, V = (torch.randn(6, 8) for _ in range(3))
    skor = (Q @ K.T / math.sqrt(8)).masked_fill(torch.triu(torch.ones(6, 6), 1).bool(), float("-inf"))
    penuh, cache = torch.softmax(skor, -1) @ V, None
    for t in range(6):
        y, cache = attention_satu_token(Q[t], K[t], V[t], cache)
        assert torch.allclose(y, penuh[t], atol=1e-5), f"token {t} berbeda dari hitungan penuh"


def uji_kuantisasi():
    torch.manual_seed(2); W = torch.randn(5, 40)
    q, s = kuantisasi(W)
    assert q.dtype == torch.int8 and s.shape == (5, 1), "bentuk atau tipe belum sesuai"
    assert ((q * s - W).abs() <= s / 2 + 1e-6).all(), "error pembulatan melebihi setengah skala"


def uji_expert():
    w = pilih_expert(torch.tensor([1.0, 3.0, 2.0, -1.0]))
    assert (w > 0).tolist() == [False, True, True, False] and abs(w.sum() - 1) < 1e-6


def eksperimen():
    teks = korpus(8000); huruf = sorted(set(teks)); ke = {c: i for i, c in enumerate(huruf)}
    A, B = (torch.tensor([ke[c] for c in s]) for s in (teks, korpus(1500, 99)))
    torch.manual_seed(0); m = latih(GPT(len(huruf)), A, 700)
    baris = [["32 bit (asli)", "100%", f"{nilai(m, B):.3f}"]]
    for bit in (8, 6, 4, 3, 2):
        q = copy.deepcopy(m)
        for l in q.modules():
            if isinstance(l, nn.Linear):
                b, s = kuantisasi(l.weight.data, bit); l.weight.data = b * s
        baris.append([f"{bit} bit", f"{bit / 32:.0%}", f"{nilai(q, B):.3f}"])
    print("  Quantization pada GPT mini"); tabel(["weight", "ukuran", "loss"], baris)
    print("\n  KV cache: attention satu layer, menghasilkan token satu per satu")
    D, baris = 256, []
    for T in (128, 512, 1024):
        X = torch.randn(T, D)
        t = time.perf_counter()
        for i in range(1, T + 1):
            torch.softmax(X[:i] @ X[:i].T / 16, -1) @ X[:i]
        lama = time.perf_counter() - t; t = time.perf_counter(); K = torch.empty(T, D)
        for i in range(T):
            K[i] = X[i]; torch.softmax(K[:i + 1] @ X[i] / 16, 0) @ K[:i + 1]
        baris.append([T, f"{lama:.3f} dtk", f"{time.perf_counter() - t:.3f} dtk"])
    tabel(["token", "tanpa cache", "dengan cache"], baris)
    print("\n  Pertanyaan: di berapa bit loss mulai rusak, dan mengapa tidak rusak perlahan-lahan?\n")


if __name__ == "__main__":
    p = Pengecek("LAB 13  Arsitektur modern")
    p.cek("RoPE", uji_rope)
    p.cek("KV cache sama dengan hitungan penuh", uji_cache)
    p.cek("quantization", uji_kuantisasi)
    p.cek("router mixture of experts", uji_expert)
    if p.semua_lulus():
        eksperimen()
