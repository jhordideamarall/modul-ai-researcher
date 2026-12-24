"""LAB 08. Sampling (top-k, top-p) dan fine-tuning hemat dengan LoRA.

"""
import copy
import torch
import torch.nn as nn
from bantu import Pengecek, tabel
from data_chat import korpus
from model_gpt import GPT, latih, nilai

torch.set_num_threads(6)


def saring_top_k(logit, k):
    """Set semua logit di luar k terbesar menjadi -inf. logit: (vocab,)."""
    #>
    batas = torch.topk(logit, k).values[-1]
    return logit.masked_fill(logit < batas, float("-inf"))
    #<


def saring_top_p(logit, p):
    """Simpan himpunan token terkecil yang total probability-nya >= p. Sisanya -inf."""
    # Petunjuk: urutkan menurun, cumsum. Buang token bila total probability SEBELUM token itu sudah >= p.
    #>
    urut, indeks = torch.sort(logit, descending=True)
    prob = torch.softmax(urut, dim=-1)
    buang = (torch.cumsum(prob, dim=-1) - prob) >= p
    hasil = logit.clone()
    hasil[indeks[buang]] = float("-inf")
    return hasil
    #<


class LoRA(nn.Module):
    """Bungkus nn.Linear: keluaran = asli(x) + (x @ A @ B) * skala. Weight asli dibekukan."""

    def __init__(self, asli, r=4, alfa=8):
        super().__init__()
        # Petunjuk: requires_grad_(False) untuk asli; A (masuk, r) acak kecil; B (r, keluar) NOL; skala alfa/r.
        #>
        self.asli = asli.requires_grad_(False)
        self.A = nn.Parameter(torch.randn(asli.in_features, r) * .02)
        self.B = nn.Parameter(torch.zeros(r, asli.out_features))
        self.skala = alfa / r
        #<

    def forward(self, x):
        #>
        return self.asli(x) + x @ self.A @ self.B * self.skala
        #<

    def leburkan(self):
        """Kembalikan nn.Linear biasa yang setara, sehingga tidak ada biaya tambahan saat dipakai."""
        # Petunjuk: weight nn.Linear berbentuk (keluar, masuk), jadi A @ B perlu ditranspose.
        #>
        baru = nn.Linear(self.asli.in_features, self.asli.out_features)
        with torch.no_grad():
            baru.weight.copy_(self.asli.weight + (self.A @ self.B).T * self.skala)
            baru.bias.copy_(self.asli.bias)
        return baru
        #<


def pasang_lora(model, r=4):
    """Bekukan semua parameter GPT, lalu bungkus qkv dan keluar di setiap blok. Kembalikan parameter yang dilatih."""
    #>
    model.requires_grad_(False)
    for b in model.blok:
        b.qkv, b.keluar = LoRA(b.qkv, r), LoRA(b.keluar, r)
    return [p for p in model.parameters() if p.requires_grad]
    #<


# ---------------------------------------------------------------- pengecekan
def uji_top_k():
    h = saring_top_k(torch.tensor([1., 5, 3, 2]), 2)
    assert torch.isfinite(h).tolist() == [False, True, True, False]


def uji_top_p():
    z = torch.log(torch.tensor([.5, .3, .15, .05]))
    for p, n in [(.4, 1), (.7, 2), (.9, 3)]:
        assert torch.isfinite(saring_top_p(z, p)).sum() == n, f"p={p} harus menyisakan {n} token"


def uji_lora_awal():
    a = nn.Linear(6, 5); x = torch.randn(3, 6); acuan = a(x).detach()
    l = LoRA(a, 2)
    assert torch.allclose(l(x), acuan), "sebelum dilatih, LoRA tidak boleh mengubah keluaran (B harus nol)"
    assert not a.weight.requires_grad, "bobot asli belum dibekukan"


def uji_lebur():
    l = LoRA(nn.Linear(6, 5), 2); nn.init.normal_(l.B); x = torch.randn(3, 6)
    assert torch.allclose(l.leburkan()(x), l(x), atol=1e-5), "hasil lebur berbeda"


def uji_pasang():
    m = GPT(20); total = sum(p.numel() for p in m.parameters())
    n = sum(p.numel() for p in pasang_lora(m, 4))
    assert n == 2 * (4 * (64 + 192) + 4 * (64 + 64)), f"jumlah parameter LoRA tidak sesuai: {n}"
    assert n < .05 * total


def gaya_formal(n, seed):
    """Domain baru: pesan formal. Vocabulary hurufnya tetap berasal dari korpus chat."""
    import random
    r = random.Random(seed)
    buka = ["selamat pagi bapak", "selamat siang ibu", "dengan hormat", "mohon maaf mengganggu"]
    isi = ["kami menyampaikan bahwa pesanan sedang diproses", "jadwal kunjungan telah kami konfirmasi",
           "mohon melampirkan bukti pembayaran", "tagihan akan dikirimkan pada akhir bulan",
           "kami menunggu persetujuan dari pimpinan", "dokumen perjanjian sudah kami terima"]
    tutup = ["terima kasih", "hormat kami", "atas perhatiannya kami ucapkan terima kasih"]
    return "\n".join(f"{r.choice(buka)} {r.choice(isi)} {r.choice(tutup)}" for _ in range(n)) + "\n"


def eksperimen():
    a, b = korpus(8000), gaya_formal(1500, 0)
    huruf = sorted(set(a + b)); ke = {c: i for i, c in enumerate(huruf)}
    ke_tensor = lambda s: torch.tensor([ke[c] for c in s])
    A, A_val, B, B_val = map(ke_tensor, (a, korpus(1500, 99), b, gaya_formal(400, 7)))
    torch.manual_seed(0)
    dasar = latih(GPT(len(huruf)), A, 600)
    penuh = latih(copy.deepcopy(dasar), B, 150, lr=1e-3)
    baris = [["dasar (chat)", 0, dasar], ["fine-tuning penuh", sum(p.numel() for p in penuh.parameters()), penuh]]
    for r in (1, 4, 16):
        torch.manual_seed(1)
        m = copy.deepcopy(dasar); par = pasang_lora(m, r)
        latih(m, B, 150, lr=1e-2, parameter=par)
        baris.append([f"LoRA rank {r}", sum(p.numel() for p in par), m])
    print("  Adaptasi dari chat santai ke pesan formal, 150 langkah")
    tabel(["model", "parameter dilatih", "loss formal (baru)", "loss chat (lama)"],
          [[n, f"{k:,}", f"{nilai(m, B_val):.3f}", f"{nilai(m, A_val):.3f}"] for n, k, m in baris])
    print("\n  Pertanyaan: apa yang hilang ketika model menjadi bagus di domain baru? Cari istilah 'catastrophic forgetting'.\n")


if __name__ == "__main__":
    p = Pengecek("LAB 08  Sampling dan LoRA")
    p.cek("top-k", uji_top_k)
    p.cek("top-p", uji_top_p)
    p.cek("LoRA tidak mengubah model di awal", uji_lora_awal)
    p.cek("melebur LoRA", uji_lebur)
    p.cek("memasang LoRA ke GPT", uji_pasang)
    if p.semua_lulus():
        eksperimen()
