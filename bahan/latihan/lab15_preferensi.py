"""LAB 15. Preference tuning: reward model, best-of-n, dan DPO.

"""
import copy
import torch
import torch.nn.functional as F
from bantu import Pengecek, tabel
from data_chat import buat_chat, korpus
from model_gpt import GPT, latih, nilai


def loss_reward(menang, kalah):
    """Bradley-Terry: probability jawaban yang disukai menang adalah sigmoid(selisih skor). Kembalikan rata-rata loss."""
    #>
    return -F.logsigmoid(menang - kalah).mean()
    #<


def logprob_jawaban(model, idx, mulai):
    """Jumlah log probability token idx[mulai:] kalau token sebelumnya sudah diketahui. idx: (T,)."""
    # Petunjuk: keluaran di posisi t menebak token t + 1.
    #>
    lp = F.log_softmax(model(idx[None, :-1])[0], dim=-1)
    return lp.gather(1, idx[1:, None])[mulai - 1:, 0].sum()
    #<


def loss_dpo(pi_menang, pi_kalah, ref_menang, ref_kalah, beta):
    """Naikkan jawaban yang disukai dibanding yang tidak, relatif terhadap model acuan yang dibekukan."""
    #>
    return -F.logsigmoid(beta * ((pi_menang - ref_menang) - (pi_kalah - ref_kalah))).mean()
    #<


def terbaik_dari_n(calon, skor):
    """Best-of-n: kembalikan calon dengan reward tertinggi."""
    #>
    return max(calon, key=skor)
    #<


# ---------------------------------------------------------------- pengecekan
def uji_reward():
    a = torch.tensor([0.0]); assert abs(loss_reward(a, a) - 0.6931) < 1e-3, "skor sama berarti 50:50"
    assert loss_reward(a + 3, a) < loss_reward(a + 1, a)


def uji_logprob():
    torch.manual_seed(0); m = GPT(10); idx = torch.randint(10, (12,))
    penuh = F.log_softmax(m(idx[None])[0], -1); acuan = sum(penuh[t - 1, idx[t]] for t in range(7, 12))
    assert torch.allclose(logprob_jawaban(m, idx, 7), acuan, atol=1e-4)


def uji_dpo():
    n = torch.zeros(1)
    assert abs(loss_dpo(n, n, n, n, .1) - 0.6931) < 1e-3, "di awal, model sama dengan acuan, jadi loss = ln 2"
    assert loss_dpo(n + 2, n, n, n, .5) < loss_dpo(n, n + 2, n, n, .5)


def uji_terbaik():
    assert terbaik_dari_n(["ya", "baik kak", "ok"], len) == "baik kak"


def eksperimen():
    """Preferensi: chat yang ditutup dengan ' makasih' lebih disukai daripada yang langsung selesai."""
    teks = korpus(12000); huruf = sorted(set(teks)); ke = {c: i for i, c in enumerate(huruf)}
    kode = lambda s: torch.tensor([ke[c] for c in s]); B = kode(korpus(1500, 99))
    torch.manual_seed(0); acuan = latih(GPT(len(huruf)), kode(teks), 1200).eval()
    AKHIR = (" ya", " dong", " kak", " min", " makasih")
    pokok = lambda d: next((d[:-len(a)] for a in AKHIR if d.endswith(a)), d)[:36]
    P = [pokok(d["teks"]) for d in buat_chat(400, 5)]; uji = [pokok(d["teks"]) for d in buat_chat(150, 77)]
    pasangan = [(kode(p + " makasih\n"), kode(p + "\n"), len(p)) for p in P]
    lp = lambda m, S, j: torch.stack([logprob_jawaban(m, s[j], s[2]) for s in S])
    with torch.no_grad():
        ref = lp(acuan, pasangan, 0), lp(acuan, pasangan, 1)

    @torch.no_grad()
    def sopan(m):
        g, n = torch.Generator().manual_seed(1), 0
        for p in uji:
            idx = kode(p)
            for _ in range(11):
                idx = torch.cat([idx, torch.multinomial(torch.softmax(m(idx[None, -48:])[0, -1], -1), 1, generator=g)])
                if idx[-1] == ke["\n"]: break
            n += "makasih" in "".join(huruf[i] for i in idx[len(p):])
        return n / len(uji)

    baris = [["sebelum DPO", f"{sopan(acuan):.0%}", f"{nilai(acuan, B):.3f}"]]
    for beta in (.05, .2, 1.0):
        m = copy.deepcopy(acuan); opt = torch.optim.AdamW(m.parameters(), lr=1e-4); g = torch.Generator().manual_seed(0)
        for _ in range(120):
            i = torch.randint(len(P), (16,), generator=g); S = [pasangan[j] for j in i]
            loss = loss_dpo(lp(m, S, 0), lp(m, S, 1), ref[0][i], ref[1][i], beta)
            opt.zero_grad(); loss.backward(); opt.step()
        baris.append([f"DPO, beta {beta}", f"{sopan(m):.0%}", f"{nilai(m, B):.3f}"])
    print("  Model diminta menyukai penutup 'makasih'"); tabel(["model", "chat berisi 'makasih'", "loss chat biasa"], baris)
    print("\n  Pertanyaan: berapa persen yang sebenarnya kamu inginkan? Preferensi yang terlalu sederhana mudah kebablasan.\n")


if __name__ == "__main__":
    p = Pengecek("LAB 15  Preference tuning")
    p.cek("loss reward model", uji_reward)
    p.cek("log probability jawaban", uji_logprob)
    p.cek("loss DPO", uji_dpo)
    p.cek("best-of-n", uji_terbaik)
    if p.semua_lulus():
        eksperimen()
