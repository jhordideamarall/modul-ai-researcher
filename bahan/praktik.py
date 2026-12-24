"""Menerjemahkan bahan/praktik/*.md menjadi HTML, dan menyiapkan kode latihan untuk Colab."""
import ast
import hashlib
import html
import json
import re
from pathlib import Path
import latex2mathml.converter as lm
import markdown
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

S = Path(__file__).resolve().parent
bar = lambda n, v, k="", t=None: (f'<div class="batang"><span>{n}</span><span><i class="{k}" style="transform:scaleX({v / 100})"></i></span>'
                                  f'<b>{t or str(v).replace(".", ",") + "%"}</b></div>')
kotak = lambda i, n, k, isi, ketat=False: f'<div class="alat" id="w-{i}"{" data-ketat=1" if ketat else ""}><div class="nama">{n}</div><p class="ket">{k}</p>{isi}</div>'
geser = lambda n, a, b, s, v: f'<label><span>{n}</span><input type="range" min="{a}" max="{b}" step="{s}" value="{v}" aria-label="{n}"><output></output></label>'
hasil = '<p class="hasil" aria-live="polite"></p>'
tombol = lambda *b: '<div class="pilih">' + "".join(f'<button data-v="{v}">{n}</button>' for v, n in b) + "</div>"
maju = lambda n: f'<div class="baris"><button class="t maju">{n}</button><button class="t p ulang" hidden>Ulangi</button></div>'
DOKUMEN = ast.literal_eval(re.search(r"^DOKUMEN = (\[.*?\])$", (S / "latihan/lab16_rag.py").read_text(), re.M | re.S)[1])
WIDGET = {
    "lr": kotak("lr", "Coba sendiri: learning rate", "Setiap angka adalah satu langkah. Mesin punya 14 langkah untuk mencapai dasar.",
                '<svg viewBox="0 0 640 300" role="img" aria-label="Bola melangkah menuruni lembah loss"></svg><div class="pilih"><button data-v=".004">Terlalu kecil</button><button data-v=".02">Pas</button><button data-v=".084">Terlalu besar</button></div>' + geser("Learning rate", .002, .09, .002, .004) + hasil, True),
    "suhu": kotak("suhu", "Coba sendiri: temperature", "Ada empat kemungkinan kata berikutnya, dengan logit (skor mentah) 2,0, 1,2, 0,3, dan −1,0. Skornya tetap. Geser temperature dan lihat persennya.",
                  "".join(bar(n, 25) for n in ("booking", "tanya", "nanti", "batal")) + geser("Temperature", .1, 5, .1, 1) + hasil),
    "atensi": kotak("atensi", "Attention weight dari GPT kecil", "Pilih satu huruf. Makin pekat warnanya, makin besar informasi yang diambil dari sana. Huruf pudar adalah masa depan yang tertutup mask.",
                    '<div class="pilih"></div><div class="huruf"></div>' + hasil + f'<script type="application/json" id="data-atensi">{(S / "data/atensi.json").read_text()}</script>'),
    "interval": kotak("interval", "Coba sendiri: seberapa yakin?", "Titik adalah nilai yang kamu lihat di hasil test. Pita adalah rentang tempat nilai aslinya kemungkinan besar berada. Ubah jumlah soalnya.",
                      '<svg viewBox="0 0 640 76" role="img" aria-label="Confidence interval"></svg>' + geser("Jumlah soal", 0, 13, 1, 5) + geser("Accuracy", 0, 100, 1, 80) + hasil),
    "bocor": kotak("bocor", "Accuracy model yang sama", "Biru adalah model TF-IDF yang sama. Abu-abu adalah baseline pada 72 chat tulisan tangan.",
                   bar("Bagi acak", 100.0) + bar("Bagi per pola kalimat, 8 seed", 51.5) + bar("Chat tulisan tangan", 65.3)
                   + bar("Aturan kata kunci", 62.5, "p") + bar("Kelas terbanyak", 33.3, "p")),
    "jejak": kotak("jejak", "Jalankan kodenya", "Baris berwarna adalah baris yang sedang dijalankan.", '<div class="baris-kode"></div><div class="nilai-kini"></div>' + maju("Jalankan baris berikutnya") + hasil, True),
    "bit": kotak("bit", "Coba sendiri: quantization", "Baris atas adalah weight asli. Baris bawah adalah weight setelah dibulatkan.",
                 '<svg viewBox="0 0 640 170" role="img" aria-label="Weight sebelum dan sesudah quantization"></svg>' + tombol((8, "8 bit"), (6, "6 bit"), (4, "4 bit"), (3, "3 bit"), (2, "2 bit")) + hasil),
    "skala": kotak("skala", "Kalkulator training", "Aturan 20 token per parameter. Kecepatan yang dipakai: 1.000 GPU, masing-masing 3 × 10¹⁴ operasi per detik.",
                   '<div class="angka-besar"></div>' + geser("Parameter", 8, 12, .05, 9) + hasil),
    "selera": kotak("selera", "Kamu jurinya", "Pilih balasan yang menurutmu lebih baik. Ada empat ronde.", '<div class="ronde"></div>' + hasil, True),
    "cari": kotak("cari", "Dua mesin pencari", "Keduanya berjalan sungguhan di browser-mu, pada 12 catatan toko yang sama.",
                  tombol(("jam berapa toko buka", "Jam berapa toko buka"), ("bisa ditulisin nama?", "Bisa ditulisin nama?"), ("kuenya penyok pas diterima", "Kuenya penyok"), ("ibu saya diabetes, aman?", "Ibu saya diabetes"))
                  + '<input class="tulis" type="text" maxlength="80" aria-label="Pertanyaan sendiri" placeholder="Atau tulis pertanyaanmu"><div class="dua"></div>' + hasil + f'<script type="application/json" id="data-cari">{json.dumps(DOKUMEN, ensure_ascii=False)}</script>'),
    "agen": kotak("agen", "Agent toko sedang bekerja", "Tugasnya: rangkum chat hari ini. Jalankan dengan kedua pengaturan.",
                  tombol((0, "Semua alat langsung jalan"), (1, "Aksi berisiko butuh izin")) + '<ol class="catatan-agen"></ol>' + maju("Langkah berikutnya") + hasil, True),
    "tambal": kotak("tambal", "Seberapa besar pengaruh satu tempelan?", "Baris adalah posisi huruf di \"sewa \". Kolom adalah tempat menempelnya.", '<div class="kisi"></div>' + hasil),
    "noise": kotak("noise", "Coba sendiri: merusak data", "Ada 320 titik. Geser dari data asli menuju noise murni.", '<svg viewBox="-4 -3.2 8 6.4" role="img" aria-label="Titik data dan noise"></svg>' + geser("Tahap", 0, 100, 1, 0) + hasil),
    "ambang": kotak("ambang", "Coba sendiri: di mana batasnya?", "Biru adalah permintaan wajar, oranye permintaan berbahaya. Semua di kanan garis ditolak.",
                    '<svg viewBox="0 0 640 230" role="img" aria-label="Sebaran skor bahaya"></svg>' + geser("Batas", .1, .95, .01, .5) + hasil),
}


def rubrik(teks):
    """'[tidak] label | pola ;; label | pola' menjadi data untuk tampilan/nilai.js."""
    sikap = re.match(r"\[(\w+)\] ", teks)
    return {"sikap": sikap[1] if sikap else "", "poin": [p.split(" | ", 1) for p in teks[sikap.end() if sikap else 0:].split(" ;; ")]}


def rumus(tex, display="inline"):
    """LaTeX ke MathML, dengan spasi yang benar untuk koma desimal, nilai mutlak, dan minus di depan."""
    h = lm.convert(tex, display=display)
    h = re.sub(r"<mn>(\d+)</mn><mrow><mo>(?:,|&#x0002C;)</mo></mrow><mn>(\d+)</mn>", r"<mn>\1,\2</mn>", h)
    h = re.sub(r'<mo(?: stretchy="false")?>(?:\||&#x0007C;)</mo>', '<mo stretchy="false" lspace="0" rspace="0">|</mo>', h)
    return re.sub(r"(<math[^>]*><mrow>)<mo>(−|&#x02212;)</mo>", r'\1<mo form="prefix" lspace="0" rspace="0">−</mo>', h)


def kode(teks, bahasa):
    isi = highlight(teks.strip(), get_lexer_by_name(bahasa), HtmlFormatter(nowrap=True)).rstrip()
    return f'<div class="kode"><button class="salin">Salin</button><pre class="hl"><code>{isi}</code></pre></div>'


def render(teks):
    simpan = []

    def titip(h, blok=False):
        simpan.append(h)
        k = f"TITIP{len(simpan) - 1}X"
        return f"\n\n{k}\n\n" if blok else k

    def inline(t):
        return re.sub(r"</?p>", "", markdown.markdown(t))

    teks = re.sub(r"^```(\w+)\n(.*?)^```$", lambda m: titip(kode(m[2], m[1]), True), teks, flags=re.M | re.S)
    def berlegenda(m):
        tex, baca, simbol = m[1].split("|||")
        baris = "".join(f"<div><b>{re.sub(r"(?<=\w)_(\w+)|(?<=[πηsynxεᾱ]) (max|ref|ij|ii|[twlkθ∅c])(?=$| )", lambda s: f"<sub>{s[1] or s[2]}</sub>", html.escape(a))}</b><span>{html.escape(b)}</span></div>" for a, b in (x.rsplit(" | ", 1) for x in simbol.split(" ;; ")))
        return titip(f'<div class="berlegenda"><div class="rumus">{rumus(tex, "block")}</div><p class="baca">{baca}</p><div class="guna">{baris}</div></div>', True)

    teks = re.sub(r"^\[\[rumus\|(.+)\]\]$", berlegenda, teks, flags=re.M)
    teks = re.sub(r"\$\$(.+?)\$\$", lambda m: titip(f'<div class="rumus">{rumus(m[1], "block")}</div>', True), teks, flags=re.S)
    teks = re.sub(r"(`[^`\n]+`)|\$([^$\n]+)\$", lambda m: m[1] or titip(rumus(m[2])), teks)
    teks = re.sub(r"^\[\[widget:(\w+)\]\]$", lambda m: titip(WIDGET[m[1]], True), teks, flags=re.M)

    teks = re.sub(r"^\[\[lab:lab(\d+)_\w+\|(.+)\]\]$", lambda m: titip(
        f'<div class="latihan" data-lab="{int(m[1])}"><h3>Buat sendiri</h3><p>{inline(m[2])}</p></div>', True), teks, flags=re.M)
    teks = re.sub(r"^\[\[persiapan\]\]$", lambda m: titip('<div class="latihan" data-lab="0"></div>', True), teks, flags=re.M)
    teks = re.sub(r"^\[\[template:([\w-]+)\|(.+)\]\]$", lambda m: titip(
        f'<div class="lembar"><b>{m[2]}</b>{kode((S / "template" / (m[1] + ".md")).read_text(), "text")}</div>', True), teks, flags=re.M)
    teks = re.sub(r"^:::penting ([^\n]+)\n(.*?)^:::$",
                  lambda m: titip(f'<div class="penting"><b class="kepala">{m[1]}</b>{markdown.markdown(m[2])}</div>', True), teks, flags=re.M | re.S)
    teks = re.sub(r"^\?\? (.+)\n=> (.+)\n=! (.+)\n=\? .+$", lambda m: titip(
        f'<div class="soal"><h3>{inline(m[1])}</h3><template data-nilai="{html.escape(json.dumps(rubrik(m[3]), ensure_ascii=False), True)}">{inline(m[2])}</template></div>', True), teks, flags=re.M)
    assert not re.search(r"^(\?\?|=>)", teks, re.M), "ada pertanyaan tanpa kunci penilaian"
    teks = re.sub(r"(?:^- \[ \] .+\n?)+", lambda m: titip('<ul class="tugas">' + "".join(
        f'<li><input type="checkbox" aria-label="{html.escape(b[6:], True)}"><span>{b[6:]}</span></li>' for b in m[0].strip().split("\n")) + "</ul>", True), teks, flags=re.M)
    h = markdown.markdown(teks, extensions=["tables", "sane_lists"])
    h = h.replace("<table>", '<div class="gulir"><table>').replace("</table>", "</table></div>")
    h = re.sub(r'<a href="http', '<a target="_blank" rel="noopener" href="http', h)
    for _ in range(3):
        h = re.sub(r"<p>TITIP(\d+)X</p>|TITIP(\d+)X", lambda m: simpan[int(m[1] or m[2])], h)
    sisa = re.sub(r'<script.*?</script>|data-nilai="[^"]*"', "", h, flags=re.S)
    assert "TITIP" not in sisa and "$" not in re.sub(r"<pre.*?</pre>", "", sisa, flags=re.S), "belum dirender: " + sisa[max(0, sisa.find("$") - 80):][:160]
    return h


def kode_selesai(judul):
    """Sama dengan Pengecek.semua_lulus di latihan/bantu.py. Dipakai halaman untuk memastikan latihan benar-benar dijalankan."""
    return hashlib.sha256(judul.encode()).hexdigest()[:4].upper()


def versi_latihan(teks):
    """Isi di antara '#>' dan '#<' diganti tugas. Baris '#~ ' adalah kode khusus versi latihan."""
    def ganti(m):
        isi = re.findall(r"^[ \t]*#~ ?(.*)$", m[2], re.M) or ["raise NotImplementedError  # tulis kodemu di sini, hapus baris ini"]
        return "\n".join(m[1] + b for b in isi) + "\n"
    return re.sub(r"^([ \t]*)#>\n(.*?)^[ \t]*#<\n", ganti, teks, flags=re.M | re.S)


def versi_kunci(teks):
    return re.sub(r"^[ \t]*#(?:>|<|~.*)\n", "", teks, flags=re.M)


ALAT = ("bantu", "data_chat", "model_gpt", "lab09_statistik", "lab10_evaluasi")


def mandiri(teks, berkas):
    """Satu latihan = satu tempel. Alat yang dibutuhkan ikut di dalam kode, di bawah bagian yang dikerjakan pembaca."""
    impor = re.findall(rf"^from (?:{'|'.join(ALAT)}) import .+\n", teks, re.M)
    perlu, antre = [], [i.split()[1] for i in impor]
    while antre:
        n = antre.pop(0)
        if n not in perlu:
            perlu.append(n)
            antre += re.findall(rf"^from ({'|'.join(ALAT)}) import", berkas[n + ".py"], re.M)
    isi = {f"kelas_ai/alat/{n}.py": versi_kunci(berkas[n + ".py"]) for n in perlu}
    if "uji_manual.jsonl" in teks: isi["kelas_ai/data/uji_manual.jsonl"] = (S / "data/uji_manual.jsonl").read_text()
    assert not any("\'\'\'" in x for x in isi.values())
    alat = ("# ==== ALAT BANTU. Tidak perlu dibaca atau diubah. ====\nimport sys\nfrom pathlib import Path\n\nberkas = {}\n" +
            "".join(f"berkas[{n!r}] = r\'\'\'{x}\'\'\'\n\n" for n, x in isi.items()) +
            "for nama, teks in berkas.items():\n    Path(nama).parent.mkdir(parents=True, exist_ok=True)\n    Path(nama).write_text(teks, encoding=\"utf-8\")\n    sys.modules.pop(Path(nama).stem, None)\n"
            "if str(Path(\"kelas_ai/alat\").resolve()) not in sys.path: sys.path.insert(0, str(Path(\"kelas_ai/alat\").resolve()))\nsys.argv = [\"latihan\"]\n" + "".join(impor) + "\n\n")
    for i in impor: teks = teks.replace(i, "", 1)
    awal = teks.index('if __name__ == "__main__":')
    return teks[:awal] + alat + teks[awal:]


PAKET = {"numpy": "numpy", "torch": "torch", "sklearn": "scikit-learn", "matplotlib": "matplotlib"}


def paket(teks):
    """Paket yang dibutuhkan satu latihan, untuk dijalankan di komputer sendiri dengan uv."""
    return sorted({PAKET[n] for n in re.findall(r"^(?:from|import) (\w+)", teks, re.M) if n in PAKET})


def semua_latihan():
    """Kode pertama, lalu pasangan latihan dan kunci. Setiap kode berdiri sendiri."""
    berkas = {f.name: f.read_text() for f in sorted((S / "latihan").glob("*.py"))}
    lab = [n for n in berkas if n.startswith("lab")]
    siap = ("# Kode pertamamu. Ganti namanya, lalu tekan tombol putar.\nnama = \"Dimas\"\n\nchat = 187\npesanan = 74\nprint(f\"Halo, {nama}!\")\n"
            "print(f\"{pesanan / chat:.0%} dari chat malam ini adalah pesanan.\")\nprint(\"Kode selesai: " + kode_selesai("persiapan") + "\")\n")
    judul = [re.search(r'Pengecek\("(.+?)"\)', berkas[n])[1] for n in lab]
    kunci = [mandiri(versi_kunci(berkas[n]), berkas) for n in lab]
    return {"paket": [[]] + [paket(k) for k in kunci], "kodeselesai": [kode_selesai("persiapan")] + [kode_selesai(j) for j in judul], "siap": siap,
            "lab": [mandiri(versi_latihan(berkas[n]), berkas) for n in lab], "kunci": kunci}
