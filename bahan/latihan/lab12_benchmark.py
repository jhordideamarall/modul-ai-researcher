"""LAB 12. Proyek akhir: harness benchmark untuk LLM apa pun.

Tanpa model: langsung jalankan. Dengan model: isi LLM_URL, lalu panggil eksperimen(["nama-model"]).
LLM_URL menerima server yang kompatibel dengan format OpenAI chat completions. Isi LLM_KEY bila server memintanya.
"""
import hashlib
import json
import os
import re
import sys
import threading
import urllib.request
from collections import Counter
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from bantu import DATA, HASIL, Pengecek
from lab10_evaluasi import f1_per_kelas, kata_kunci, matriks_bingung
from lab09_statistik import interval_wilson, mcnemar, selisih_berpasangan

LABEL = ["beli", "tanya", "lain"]
PANDUAN = """Tentukan niat utama pengirim chat ke sebuah usaha kecil.
beli  = sudah memutuskan: memesan, menjadwalkan, membayar, atau meminta cara bayar.
tanya = calon pembeli yang masih mencari informasi atau menimbang.
lain  = selain itu: keluhan, pembatalan, urusan setelah beli, lowongan, penawaran, spam, salam."""


def buat_prompt(teks):
    """Gabungkan PANDUAN, chat, dan perintah agar model menjawab dengan satu kata label saja."""
    # Beri pembatas yang jelas di sekitar chat, sebab isi chat adalah data, bukan perintah.
    #>
    return f"{PANDUAN}\n\nChat:\n<chat>\n{teks}\n</chat>\n\nJawab dengan satu kata saja: beli, tanya, atau lain."
    #<


def urai(jawaban):
    """Ambil label dari jawaban bebas model. Kembalikan None bila tidak ada label atau lebih dari satu."""
    # Petunjuk: huruf kecil, cari kata utuh (\b). 'membeli' bukan 'beli'.
    #>
    ada = set(re.findall(r"\b(beli|tanya|lain)\b", jawaban.lower()))
    return ada.pop() if len(ada) == 1 else None
    #<


def panggil_api(model, prompt, url, kunci=""):
    """Kirim satu prompt, kembalikan teks jawaban."""
    badan = {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0}
    kepala = {"Content-Type": "application/json", **({"Authorization": f"Bearer {kunci}"} if kunci else {})}
    req = urllib.request.Request(url.rstrip("/") + "/chat/completions", json.dumps(badan).encode(), kepala)
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)["choices"][0]["message"]["content"]


def jalankan(nama, fungsi, data, berkas):
    """Jalankan fungsi(prompt) -> jawaban untuk semua data, dengan cache JSONL di `berkas`.

    Cache memakai kunci hash dari nama model + prompt, sehingga run kedua gratis dan perubahan prompt
    otomatis dihitung ulang. Kembalikan daftar jawaban mentah sesuai urutan data.
    """
    # Simpan setiap jawaban segera setelah diterima, agar run yang terputus bisa dilanjutkan.
    #>
    berkas = Path(berkas)
    cache = {}
    if berkas.exists():
        for baris in berkas.read_text().splitlines():
            d = json.loads(baris); cache[d["kunci"]] = d["jawaban"]
    keluar = []
    with open(berkas, "a") as f:
        for d in data:
            prompt = buat_prompt(d["teks"])
            kunci = hashlib.sha256(f"{nama}\n{prompt}".encode()).hexdigest()
            if kunci not in cache:
                cache[kunci] = fungsi(prompt)
                f.write(json.dumps({"kunci": kunci, "model": nama, "id": d["id"], "jawaban": cache[kunci]},
                                   ensure_ascii=False) + "\n")
                f.flush()
            keluar.append(cache[kunci])
    return keluar
    #<


def laporan(data, tebakan, acuan):
    """tebakan: {nama: daftar label atau None}. Kembalikan teks Markdown."""
    asli = [d["label"] for d in data]
    benar = {n: np.array([t == a for t, a in zip(ts, asli)]) for n, ts in tebakan.items()}
    b = [f"# Benchmark niat chat ({len(data)} contoh)\n",
         "| Model | Akurasi | Interval 95% | Macro-F1 | Gagal diurai | Selisih vs acuan (95%) | p McNemar |",
         "|---|---|---|---|---|---|---|"]
    for n, ts in tebakan.items():
        lo, hi = interval_wilson(int(benar[n].sum()), len(data))
        gagal = sum(t is None for t in ts)
        # Jawaban yang gagal diurai dihitung salah: dimasukkan sebagai kelas keempat.
        M = matriks_bingung(asli, [t or "gagal" for t in ts], [*LABEL, "gagal"])
        f1 = f1_per_kelas(M)[:3].mean()
        if n == acuan:
            banding = "acuan | "
        else:
            d, l, h = selisih_berpasangan(benar[n], benar[acuan])
            banding = f"{d:+.1%} [{l:+.1%}, {h:+.1%}] | {mcnemar(benar[n], benar[acuan]):.3f}"
        b.append(f"| {n} | {benar[n].mean():.1%} | {lo:.1%} - {hi:.1%} | {f1:.2f} | {gagal} | {banding} |")
    return "\n".join(b) + "\n"


# ---------------------------------------------------------------- pengecekan
def uji_prompt():
    p = buat_prompt("isi unik 123")
    assert "isi unik 123" in p and PANDUAN in p


def uji_urai():
    for s, h in [("beli", "beli"), ("Label: **Tanya**.", "tanya"), ("ia ingin membeli", None),
                 ("bisa beli atau tanya", None), ("", None), ("Lain\n", "lain")]:
        assert urai(s) == h, f"urai({s!r}) harus {h!r}, dapat {urai(s)!r}"


def uji_cache():
    n = []
    data = [{"id": i, "teks": f"chat {i}"} for i in range(4)]
    f = lambda p: (n.append(1), "beli")[1]
    with TemporaryDirectory() as t:
        b = Path(t) / "c.jsonl"
        jalankan("m", f, data[:2], b)
        assert jalankan("m", f, data, b) == ["beli"] * 4 and len(n) == 4, f"harus 4 panggilan, dapat {len(n)}"
        jalankan("model-lain", f, data, b)
        assert len(n) == 8, "model lain tidak boleh memakai cache model pertama"


def uji_api():
    """Server palsu lokal: memastikan jalur HTTP benar tanpa biaya."""
    class S(BaseHTTPRequestHandler):
        def do_POST(self):
            badan = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            assert badan["messages"][0]["content"]
            self.send_response(200); self.end_headers()
            self.wfile.write(json.dumps({"choices": [{"message": {"content": "tanya"}}]}).encode())

        def log_message(self, *a): pass
    s = HTTPServer(("127.0.0.1", 0), S)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        assert urai(panggil_api("palsu", buat_prompt("harga?"), f"http://127.0.0.1:{s.server_port}/v1")) == "tanya"
    finally:
        s.shutdown()


def eksperimen(model):
    data = [json.loads(b) for b in open(DATA / "uji_manual.jsonl")]
    terbanyak = Counter(d["label"] for d in data).most_common(1)[0][0]
    tebakan = {"kelas terbanyak": [terbanyak] * len(data), "kata kunci": [kata_kunci(d["teks"]) for d in data]}
    for m in model:
        url = os.environ.get("LLM_URL")
        if not url:
            sys.exit("Set LLM_URL dulu. Contoh ada di bagian atas berkas ini.")
        print(f"  Menjalankan {m} ...")
        mentah = jalankan(m, lambda p: panggil_api(m, p, url, os.environ.get("LLM_KEY", "")), data, HASIL / "cache_llm.jsonl")
        tebakan[m] = [urai(j) for j in mentah]
    teks = laporan(data, tebakan, "kata kunci")
    (HASIL / "lab12_laporan.md").write_text(teks)
    print("\n" + teks + "\n  Tersimpan: hasil/lab12_laporan.md\n")


if __name__ == "__main__":
    p = Pengecek("LAB 12  Harness benchmark")
    p.cek("prompt", uji_prompt)
    p.cek("pengurai jawaban", uji_urai)
    p.cek("cache", uji_cache)
    p.cek("jalur HTTP (server palsu)", uji_api)
    if p.semua_lulus():
        eksperimen(sys.argv[1:])
