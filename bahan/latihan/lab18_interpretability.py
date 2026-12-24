"""LAB 18. Membongkar GPT kecil: probing, logit lens, dan activation patching.

"""
import torch
import torch.nn.functional as F
from sklearn.linear_model import LogisticRegression
from bantu import Pengecek, tabel
from data_chat import korpus
from model_gpt import GPT, ambil_batch, latih


def aktivasi_per_layer(model, idx):
    """Kembalikan daftar isi residual stream: setelah embedding, lalu setelah setiap blok. Tiap isi (B, T, D)."""
    #>
    x = model.token(idx) + model.posisi(torch.arange(idx.shape[1]))
    hasil = [x]
    for b in model.blok:
        x = b(x)
        hasil.append(x)
    return hasil
    #<


def accuracy_probe(X, y, X_uji, y_uji):
    """Latih logistic regression sebagai probe, lalu kembalikan accuracy-nya di test data."""
    #>
    return LogisticRegression(max_iter=1000).fit(X, y).score(X_uji, y_uji)
    #<


def logit_lens(model, idx):
    """Paksa setiap layer langsung menebak: lewatkan isinya ke norm dan head terakhir. Kembalikan daftar logit."""
    #>
    return [model.kepala(model.norm(x)) for x in aktivasi_per_layer(model, idx)]
    #<


def jalankan_dengan_tambalan(model, idx, layer, posisi, isi):
    """Jalankan model, tapi ganti residual stream setelah `layer` di satu `posisi` dengan `isi` (D,). Kembalikan logit."""
    # Petunjuk: layer 0 berarti setelah embedding. Salin dulu sebelum mengganti.
    #>
    x = model.token(idx) + model.posisi(torch.arange(idx.shape[1]))
    for n in range(len(model.blok) + 1):
        if n:
            x = model.blok[n - 1](x)
        if n == layer:
            x = x.clone()
            x[:, posisi] = isi
    return model.kepala(model.norm(x))
    #<


# ---------------------------------------------------------------- pengecekan
def uji_aktivasi():
    torch.manual_seed(0); m = GPT(12); i = torch.randint(12, (2, 9)); a = aktivasi_per_layer(m, i)
    assert len(a) == 3 and a[0].shape == (2, 9, 64)
    assert torch.allclose(m.kepala(m.norm(a[-1])), m(i), atol=1e-5), "isi layer terakhir belum sama dengan model aslinya"


def uji_probe():
    torch.manual_seed(0); X = torch.randn(400, 5); y = X[:, 2] > 0
    assert accuracy_probe(X[:300], y[:300], X[300:], y[300:]) > .9


def uji_lens():
    torch.manual_seed(0); m = GPT(12); i = torch.randint(12, (1, 9)); l = logit_lens(m, i)
    assert len(l) == 3 and torch.allclose(l[-1], m(i), atol=1e-5)


def uji_tambal():
    torch.manual_seed(0); m = GPT(12); a, b = torch.randint(12, (2, 1, 9)); A = aktivasi_per_layer(m, a)
    assert torch.allclose(jalankan_dengan_tambalan(m, a, 1, 4, A[1][0, 4]), m(a), atol=1e-5), "menambal dengan isi sendiri tidak boleh mengubah apa pun"
    assert torch.allclose(jalankan_dengan_tambalan(m, b, 2, 8, A[2][0, 8])[0, 8], m(a)[0, 8], atol=1e-4)


def eksperimen():
    teks = korpus(12000); huruf = sorted(set(teks)); ke = {c: i for i, c in enumerate(huruf)}; kode = lambda s: torch.tensor([[ke[c] for c in s]])
    A = kode(teks)[0]; B = kode(korpus(1500, 99))[0]
    torch.manual_seed(0); m = latih(GPT(len(huruf)), A, 1500).eval()
    with torch.no_grad():
        x, y = ambil_batch(B, 48, 64, torch.Generator().manual_seed(0)); H = aktivasi_per_layer(m, x)
        L = [F.cross_entropy(l.flatten(0, 1), y.flatten()).item() for l in logit_lens(m, x)]
        vokal = torch.tensor([c in "aiueo" for c in huruf]); label = vokal[x[:, :-2]].flatten(); acak = label[torch.randperm(len(label))]
        baris = []
        for n, h in enumerate(H):
            X = h[:, 2:].flatten(0, 1); s = len(X) * 3 // 4
            baris.append([("embedding", "layer 1", "layer 2")[n], f"{L[n]:.2f}", f"{accuracy_probe(X[:s], label[:s], X[s:], label[s:]):.0%}", f"{accuracy_probe(X[:s], acak[:s], X[s:], acak[s:]):.0%}"])
        print("  Apa yang tersimpan di setiap layer?"); tabel(["layer", "loss logit lens", "probe: 2 huruf lalu vokal?", "probe: label acak"], baris)
        bersih, rusak = "sewa ", "cuci "; a, b = kode(bersih), kode(rusak); k, s = ke["k"], ke["s"]
        beda = lambda l: (l[0, -1, k] - l[0, -1, s]).item(); atas, bawah = beda(m(a)), beda(m(b)); HA = aktivasi_per_layer(m, a)
        print(f"\n  Activation patching. '{bersih}' dilanjutkan 'k' (kamera), '{rusak}' dilanjutkan 's' (sepatu).")
        print("  Isi 'sewa ' ditempel ke 'cuci ' di satu tempat. 100% berarti tebakannya berpindah penuh.")
        tabel(["posisi", *("embedding", "layer 1", "layer 2")], [[f"{i + 1} ({bersih[i].replace(' ', 'spasi')})", *(f"{(beda(jalankan_dengan_tambalan(m, b, n, i, HA[n][0, i])) - bawah) / (atas - bawah):.0%}" for n in range(3))] for i in range(5)])
    print("\n  Pertanyaan: di layer mana informasi pindah dari huruf-huruf awal ke spasi terakhir?\n")


if __name__ == "__main__":
    p = Pengecek("LAB 18  Interpretability")
    p.cek("mengambil activation per layer", uji_aktivasi)
    p.cek("probe", uji_probe)
    p.cek("logit lens", uji_lens)
    p.cek("activation patching", uji_tambal)
    if p.semua_lulus():
        eksperimen()
