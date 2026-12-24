"""Chat fiktif toko kue. Dua kelas: pesanan (1) dan bukan pesanan (0)."""
import random
KUE = ["bolu pandan", "lapis legit", "brownies", "kue sus", "risoles", "lemper", "nastar", "donat", "kue ulang tahun", "klepon", "pastel", "bolu gulung"]
KAPAN = ["besok", "lusa", "sabtu", "minggu", "nanti sore", "hari ini", "senin pagi", "tanggal 12"]
JML = ["satu kotak", "dua kotak", "tiga kotak", "20 biji", "50 biji", "satu loyang", "dua loyang"]
PESAN = ["mau pesen {k} {j} buat {w}", "aku ambil {k} {j}", "pesen {k} buat {w} ya", "jadi ya {k} {j}", "transfer kemana buat {k}",
         "tolong siapin {k} {j} buat {w}", "udah aku transfer buat {k}", "order {k} {j}", "tambah {k} {j} lagi", "kirim {k} {j} ke rumah {w}",
         "aku mau {k} {j} diambil {w}", "bungkusin {k} {j}", "mau dp {k} buat {w}", "pesen lagi {k} kayak kemarin", "catet ya {k} {j} buat {w}"]
BUKAN = ["berapa harga {k}", "{k} masih ada nggak", "{k} tahan berapa hari", "{k} ada rasa apa aja", "{w} buka nggak", "{k} bisa dikirim nggak",
         "{k} kemarin kok keras", "pesanan {k} aku belum sampai", "maaf {k} buat {w} nggak jadi", "{k} pakai telur nggak", "ada lowongan nggak di toko",
         "makasih {k} kemarin enak banget", "{k} minimal pesen berapa", "toko di sebelah mana ya", "boleh lihat foto {k}"]
SAPA = ["kak ", "bu ", "halo ", "permisi ", "min ", "", "", "", ""]
AKHIR = ["", "", "", " ya", " dong", " kak", " bu", " makasih"]
SINGKAT = {"nggak": "gak", "berapa": "brp", "udah": "udh", "buat": "bwt", "belum": "blm", "banget": "bgt", "kemarin": "kmrn", "pesen": "psn"}
def buat(n, seed=0):
    r = random.Random(seed); out = []
    for _ in range(n):
        y = r.random() < .5; P = PESAN if y else BUKAN; i = r.randrange(len(P))
        isi = P[i].format(k=r.choice(KUE), w=r.choice(KAPAN), j=r.choice(JML))
        kata = [SINGKAT[k] if k in SINGKAT and r.random() < .3 else k for k in isi.split()]
        out.append(((r.choice(SAPA) + " ".join(kata) + r.choice(AKHIR)).strip(), int(y), f"{int(y)}-{i}"))
    return out
