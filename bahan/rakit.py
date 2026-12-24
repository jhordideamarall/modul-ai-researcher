"""Merakit index.html dari isi folder bahan/.

Jalankan: uv run --no-project --with markdown --with latex2mathml --with pygments bahan/rakit.py
"""
import base64
import html
import json
import re
from pathlib import Path
import praktik

D = Path(__file__).resolve().parent
T = D / "tampilan"
IKON = base64.b64encode((T / "ikon.svg").read_bytes()).decode()
PRAKTIK = [("00a", "mulai", "jalan"), ("00c", "python", "salju"), ("00b", "berpikir", "giliran"), ("01", "vektor", "peta"), ("02", "turunan", "gunung"), ("03", "peluang", "tebak"),
           ("04", "jaringan", "salju"), ("05", "melatih", "contoh"), ("06", "potongan", "tebak"), ("07", "transformer", "perhatian"), ("08", "asisten", "aturan"),
           ("09", "statistik", "hoki"), ("10", "menguji", "bohong"), ("11", "menguji-ulang", "giliran"), ("12", "proyek", "sortir"),
           ("L1", "arsitektur", "perhatian"), ("L2", "skala", "gunung"), ("L3", "selera", "giliran"), ("L4", "rag", "peta"), ("L5", "agent", "jalan"), ("L6", "bongkar", "salju"), ("L7", "gambar", "cincin"), ("L8", "aman", "bohong"), ("13", "mandiri", "jalan"), ("14", "kamus", "peta")]
SEHARI = [("Kotak spam di email", "Classification"), ("Deteksi transaksi mencurigakan", "Machine learning"), ("Buka HP dengan wajah", "Neural network"), ("Produk serupa di toko online", "Embedding"),
          ("ChatGPT, Claude, Gemini", "Language model"), ("Google Translate", "Attention"), ("Iklan \"AI kami akurat 99%\"", "Data leakage dan sample size")]
BISA = [("Menilai klaim AI", "Tahu apa yang harus ditanyakan saat ada yang menjual AI \"akurat 99%\""), ("Memilih pekerjaan untuk AI", "Tahu mana yang layak diserahkan, dan mana yang harus dipegang orang"),
        ("Memakai ChatGPT dengan benar", "Paham kenapa ia bisa sangat pintar, lalu salah dengan sangat yakin"), ("Mulai meneliti", "Tahu kerja AI researcher dan langkah pertamanya")]
PERLU_ALAT = {"lr": "Tekan ketiga tombolnya.", "jejak": "Jalankan sampai kodenya selesai.", "bit": "Coba beberapa jumlah bit.", "skala": "Geser ukuran modelnya.", "selera": "Selesaikan empat ronde.", "cari": "Coba satu pertanyaan.",
              "agen": "Jalankan dengan kedua pengaturan.", "tambal": "Ketuk satu kotak.", "noise": "Geser tahapnya.", "ambang": "Geser batasnya."}
NAMA = {"R": "Bu Ratna", "D": "Dimas"}
fmt = lambda s: re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s))
aman = lambda o: json.dumps(o, ensure_ascii=False).replace("<", "\\u003c")


def dialog(siapa, teks):
    return f'<div class="kata"><b>{NAMA[siapa]}</b><p>{fmt(teks)}</p></div>'


def guna(isi):
    """Daftar pemakaian nyata: 'Nama | penjelasan ;; Nama | penjelasan'."""
    return '<div class="guna">' + "".join(f"<div><b>{a}</b><span>{fmt(b)}</span></div>" for a, b in (x.split(" | ") for x in isi.split(" ;; "))) + "</div>"


PERLU = {"sortir": "Pilah 8 chat dulu.", "aturan": "Kalahkan baseline: lebih dari 36 benar.", "garis": "Geser garisnya sampai 0 error.", "perceptron": "Jalankan training sampai selesai.",
         "gunung": "Sampai di desa dulu.", "donat": "Geser minimal tiga kali.", "jaringan": "Cari jumlah neuron yang mencapai 60 dari 60.", "peta": "Jawab pertanyaan tentang \"pastel\".",
         "gpt": "Lanjutkan kalimat minimal dua kali.", "tumbuh": "Geser sampai step 2.400.", "itu": "Temukan arti kata \"itu\".", "senter": "Coba tiga huruf atau head berbeda.",
         "detektif": "Temukan 4 pasangan.", "hoki": "Uji dengan soal sedikit, lalu soal banyak.", "ablasi": "Tulis hypothesis-mu dulu.", "yakin": "Coba tiga posisi threshold.",
         "kasus": "Pilih satu bidang.", "saring": "Jawab keempat pertanyaan.", "kuis": "Jawab keempat pertanyaan.", "cek": "Jawab dengan benar untuk lanjut."}


def layar(teks, panggung="", perlu="", nanti=False):
    """Satu langkah satu layar. Tanpa panggung, sisi kanan memakai visual bab."""
    kunci = f' data-perlu="{html.escape(perlu, True)}"' if perlu else ""
    return f'<section class="layar"{kunci}{" data-nanti=1" if nanti else ""} hidden><div class="teks">{teks}</div>' + (f'<div class="panggung">{panggung}</div>' if panggung else "") + "</section>"


def layar_cerita(isi):
    """Menerjemahkan satu adegan di cerita.txt."""
    kiri, kanan, perlu = "", "", ""
    for b in isi.strip().splitlines():
        if m := re.match(r"([RD]): (.+)", b): kiri += dialog(m[1], m[2])
        elif m := re.match(r"\[main:(\w+)\]", b): kanan, perlu = f'<div class="main" data-main="{m[1]}"></div>', PERLU.get(m[1], "")
        elif b.startswith("U: "): kanan = guna(b[3:])
        elif m := re.match(r"Q: (.+)", b):
            soal, *pilihan = m[1].split(" ;; ")
            data = [[a.lstrip("*"), k, a.startswith("*")] for a, k in (p.split(" | ") for p in pilihan)]
            kiri += f'<div class="kepala-bab"><span>Cek pemahaman</span></div><h3>{fmt(soal)}</h3>'
            kanan, perlu = f'<div class="main" data-main="cek" data-isi="{html.escape(json.dumps(data, ensure_ascii=False), True)}"></div>', PERLU["cek"]
        elif m := re.match(r"!! (.+?) \| (.+)", b): kiri += f'<div class="istilah"><small>Istilah resminya</small><b>{m[1]}</b><p>{fmt(m[2])}</p></div>'
        elif m := re.match(r"S: (\d+) \| (.+?) \| (.+)", b): kiri += f'<div class="nyata"><b class="th">{m[1]}</b><h3>{m[2]}</h3><p>{fmt(m[3])}</p></div>'
        elif b.strip(): kiri += f"<p>{fmt(b)}</p>"
    return kiri, kanan, perlu


def bab(kunci, judul, label, bagian, seni, langkah):
    kepala = f'<div class="kepala-bab"><span>{label}</span><h2>{judul}</h2></div>'
    langkah = [(kepala + langkah[0][0], *langkah[0][1:]), *langkah[1:]]
    return (f'<article class="bab {bagian}" id="bab-{kunci}" data-judul="{judul}" data-label="{label}" data-bagian="{bagian}"><canvas class="seni" data-seni="{seni}" aria-hidden="true"></canvas>'
            + "".join(layar(*x) for x in langkah) + "</article>")


def bagian_cerita():
    kiri = "<p>Ini cerita tentang toko kue yang kewalahan membalas chat. Kamu akan membantu membuat mesin pemilah pesanan, dan di jalan memahami cara kerja AI yang kamu pakai setiap hari.</p>"
    bisa = "<h3>Setelah selesai, kamu bisa:</h3><ul>" + "".join(f"<li><b>{a}.</b> {b}</li>" for a, b in BISA) + "</ul>"
    yield "kenalan", "Sebelum mulai", "", bab("kenalan", "Sebelum mulai", "Pembuka", "cerita", "pakai", [
        (kiri + "<p>Untuk siapa saja. Tidak perlu bisa coding atau matematika.</p>", ""),
        (bisa, '<div><h3 class="judul-tabel">Kamu sudah memakainya</h3>' + guna(" ;; ".join(f"{a} | {b}" for a, b in SEHARI)) + "</div>")])
    for n, blok in enumerate((D / "cerita.txt").read_text().split("@@ ")[1:], 1):
        kepala, isi = blok.split("\n", 1)
        k, j = kepala.split(" | ")
        yield k, j, n, bab(k, j, f"Bab {n}", "cerita", k, [layar_cerita(a) for a in isi.split("\n---\n")])


def baca_gampang():
    hasil = {}
    for blok in (D / "gampang.txt").read_text().split("@@ ")[1:]:
        kepala, *isi = blok.strip().splitlines()
        hasil[kepala.split()[0]] = ("".join("%GUNA%" + "".join(f"<p><b>{a}:</b> {b}</p>" for a, b in [b[3:].split(" | ")]) if b[0] == "U" else dialog(b[0], b[3:]) if b[1] == ":" else f"<p>{fmt(b[2:])}</p>" for b in isi if b[0] != "-"),
                                    [b[2:] for b in isi if b[0] == "-"])
    return hasil


def blok_atas(h):
    """Memotong HTML menjadi elemen paling luar, supaya tabel, kode, dan alat bisa dipindah ke panggung."""
    hasil, mulai, dalam = [], None, 0
    for m in re.finditer(r"<script.*?</script>|<(/?)([a-zA-Z][\w-]*)[^>]*?(/?)>", h, re.S):
        if m[2] is None or m[2] in ("br", "hr", "img", "input", "col") or m[3]: continue
        if not m[1]:
            if dalam == 0: mulai = m.start()
            dalam += 1
        else:
            dalam -= 1
            if dalam == 0: hasil.append(h[mulai:m.end()])
    assert dalam == 0
    return hasil


def pecah_daftar(h):
    """Daftar panjang dibagi supaya muat di satu layar."""
    m = re.match(r"<(ul|ol)( class=\"tugas\")?>(.*)</\1>$", h, re.S)
    if not m or re.search(r"<(ul|ol)", m[3]): return [h]
    li = re.findall(r"<li>.*?</li>", m[3], re.S)
    return [f'<{m[1]}{m[2] or ""}{f" start={i + 1}" if m[1] == "ol" and i else ""}>' + "".join(li[i:i + 3]) + f"</{m[1]}>" for i in range(0, len(li), 3)]


def bagian_praktik():
    gampang = baca_gampang()
    for no, k, seni in PRAKTIK:
        berkas = next((D / "praktik").glob(f"{no}*.md")).read_text()
        m = re.match(r"# (.+)\n> (.+)\n", berkas)
        antar, sisa = gampang.get(no, ("", []))
        sisa = list(sisa)
        blok = blok_atas(praktik.render(berkas[m.end():]))
        ringkas = f"<p>{m[2]}</p>"
        langkah, teks, baru = [], antar.replace("%GUNA%", ringkas) if "%GUNA%" in antar else antar + ringkas, True
        jumlah, ke = sum(b.startswith('<div class="soal"') for b in blok), 0

        def tutup():
            """Teks sisa ikut layar terakhir di bagian yang sama. Kalau tidak ada, ia menjadi layar sendiri."""
            nonlocal teks
            if not teks: return
            if not baru and langkah and langkah[-1][1] and not langkah[-1][2].startswith(("Tulis", "Isi")): langkah[-1] = (langkah[-1][0] + teks, *langkah[-1][1:])
            else: langkah.append((teks, "", "", False))
            teks = ""
        for b in blok:
            kelas = (re.match(r'<div class="(\w+)"', b) or [0, ""])[1]
            if b.startswith("<h2>"):
                tutup()
                baru = True
                teks = "" if b == "<h2>Latihan</h2>" else b + (f'<p class="gampang">{sisa.pop(0)}</p>' if sisa else "")
            elif kelas == "soal":
                ke += 1
                soal, kunci = re.match(r'<div class="soal">(<h3>.*?</h3>)(<template.*?</template>)', b, re.S).groups()
                langkah.append((f'<div class="kepala-bab"><span>Pertanyaan {ke} dari {jumlah}</span></div>{soal}', f'<div class="main jawaban" data-main="jawab" data-k="{k}-{ke}">{kunci}</div>', "Tulis jawabanmu, lalu periksa.", False))
            elif kelas in ("kode", "gulir", "alat", "lembar", "latihan", "berlegenda"):
                if kelas == "latihan":
                    lab = int(re.search(r'data-lab="(\d+)"', b)[1])
                    if teks and lab: tutup()
                    isi = re.search(r"<h3>.*?</h3><p>.*?</p>", b, re.S)
                    if lab: teks += '<div class="kepala-bab"><span>Latihan coding</span></div>' + isi[0] + "<p>Kerjakan di Google Colab atau di komputermu. Setelah semua tes lulus, muncul kode selesai. Isi kode itu di sini.</p>"
                    b = f'<div class="latihan" data-lab="{lab}"></div>'
                perlu = "Isi kode selesai." if kelas == "latihan" else PERLU_ALAT[a[1]] if (a := re.search(r'id="w-(\w+)"', b)) and a[1] in PERLU_ALAT else "Coba geser atau ketuk alatnya." if kelas == "alat" and ("<input" in b or 'class="pilih"' in b) else ""
                tabel = re.match(r"(.*?<tbody>)(.*)(</tbody>.*)", b, re.S) if kelas == "gulir" else None
                baris = re.findall(r"<tr>.*?</tr>", tabel[2], re.S) if tabel else []
                if len(baris) > 11:  # tabel panjang dibagi supaya terbaca tanpa scroll
                    n = -(-len(baris) // -(-len(baris) // 9))
                    kepala = re.search(r"<h2>.*?</h2>", teks)[0]
                    langkah += [(teks if not i else kepala + "<p>Lanjutan.</p>", tabel[1] + "".join(baris[i:i + n]) + tabel[3], "", False) for i in range(0, len(baris), n)]
                else: langkah.append((teks, b, perlu, kelas == "latihan"))
                teks, baru = "", False
            else:
                teks += "".join(pecah_daftar(b))
        tutup()
        assert not sisa, f"{no}: {len(sisa)} kalimat gampang tersisa"
        for i, x in enumerate(langkah):  # alat yang langsung berurutan tetap punya teks di kiri
            if not x[0]: langkah[i] = ("<p>Perhatikan yang di sebelah kanan.</p>", *x[1:])
        n = int(no) if no.isdigit() and int(no) <= 12 else int(no[1]) if no[0] == "L" else ""
        yield k, m[1], n, bab(k, m[1], f"{'Lanjut' if no[0] == 'L' else 'Praktik'} {n}".strip(), "praktik", seni, langkah)


cerita, latihan = list(bagian_cerita()), list(bagian_praktik())
batas = [no for no, *_ in PRAKTIK].index("L1")
dasar, lanjut, akhir = latihan[:batas], latihan[batas:batas + 8], latihan[batas + 8:]
menu = lambda isi: "<ol>" + "".join(f'<li><a href="#{k}" data-k="{k}" data-no="{n}">{j}<small></small></a></li>' for k, j, n, _ in isi) + "</ol>"
data = json.loads((D / "data/data.json").read_text()) | {"tumbuh": json.loads((D / "data/tumbuh.json").read_text())}
font = base64.b64encode((T / "manrope.woff2").read_bytes()).decode()
js = "\n".join((T / f).read_text() for f in ["nilai.js", "gpt.js", "inti.js", "seni.js", "main1.js", "main2.js"])
mulai = 'GPT.muat(JSON.parse($("#gpt-bobot").textContent));rute();'
assert mulai in js
js = js.replace(mulai, (T / "praktik.js").read_text() + (T / "lanjut.js").read_text() + mulai)
SUMBER = [("ELIZA dan sekretaris Weizenbaum (IEEE Spectrum)", "https://spectrum.ieee.org/why-people-demanded-privacy-to-confide-in-the-worlds-first-chatbot"),
          ("Perceptron Frank Rosenblatt (Cornell)", "https://news.cornell.edu/node/313946"), ("Attention Is All You Need", "https://arxiv.org/abs/1706.03762"),
          ("Tinjauan 62 penelitian AI COVID (Cambridge)", "https://www.cam.ac.uk/research/news/machine-learning-models-for-diagnosing-covid-19-are-not-yet-suitable-for-clinical-use")]
RINGKAS = "Pahami cara kerja AI lewat cerita toko kue, lalu buat AI kecilmu sendiri. Langsung dari browser."
(D.parent / "index.html").write_text(f'''<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8"><title>Modul AI Researcher</title>
<meta name="claude:search" content="Kelas interaktif berbahasa Indonesia tentang cara kerja AI dan pekerjaan peneliti AI. Bagian cerita untuk pembaca umum: membantu toko kue fiktif memilah chat, menggeser tali pemisah, turun gunung berkabut, dan memainkan GPT kecil di browser. Bagian praktik mulai dari Python dasar: 21 latihan coding, dari vector sampai RAG, agent, interpretability, dan diffusion. Bisa dikerjakan di Google Colab atau di Terminal. Sejenis explorable explanation atau kursus AI pemula.">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="author" content="Jhordi Deamarall"><meta name="description" content="{RINGKAS}"><meta property="og:title" content="Modul AI Researcher"><meta property="og:description" content="{RINGKAS}"><meta property="og:type" content="website"><meta property="og:url" content="https://jhordideamarall.github.io/modul-ai-researcher/"><meta property="og:image" content="https://jhordideamarall.github.io/modul-ai-researcher/pratinjau.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{IKON}"><link rel="apple-touch-icon" href="ikon.png">
<style>@font-face{{font-family:"Manrope";src:url(data:font/woff2;base64,{font}) format("woff2");font-weight:200 800;font-display:swap}}
{(T / "gaya.css").read_text()}
{(T / "praktik.css").read_text()}</style></head><body>
<section id="sampul"><div><h1>Modul AI Researcher</h1><p>Sebuah toko kue punya 187 chat yang belum dibalas. Bantu mereka membuat AI, dan pahami cara kerjanya sambil bermain.</p><div class="baris"><a class="t" href="#kenalan">Mulai ceritanya</a><a class="t p" href="#mulai">Aku mau praktik coding</a></div><small>Langsung dari browser. Tidak perlu install apa pun.</small><p class="kredit">Dibuat oleh <b>Jhordi Deamarall</b></p></div><canvas data-seni="sortir" aria-hidden="true"></canvas></section>
<div id="atas" hidden><button id="t-peta" aria-expanded="false" aria-controls="peta-bab">Daftar bab</button><span id="judul-bab"></span><div id="rel" aria-hidden="true"></div></div>
<nav id="peta-bab" aria-label="Daftar bab"><h2>Cerita</h2><p>Untuk semua orang. Tanpa coding.</p>{menu(cerita)}<h2>Praktik</h2><p>Untuk yang mau membuatnya sendiri. Mulai dari Python dasar.</p>{menu(dasar)}<h2>Tingkat lanjut</h2><p>Teknik di balik model dan produk AI sekarang.</p>{menu(lanjut)}<h2>Setelah selesai</h2><p>Berkarya sendiri, dan arti semua istilah.</p>{menu(akhir)}
<div class="sumber"><b>Catatan dan sumber</b><p>Bu Ratna, Dimas, tokonya, dan semua chat adalah rekaan. Angka percobaan berasal dari program yang benar-benar dijalankan. Kisah bertahun adalah peristiwa nyata.</p><ul>{"".join(f'<li><a href="{u}" target="_blank" rel="noopener">{t}</a></li>' for t, u in SUMBER)}</ul><p class="kredit">Dibuat oleh <b>Jhordi Deamarall</b>, 2026</p></div></nav>
<main>{"".join(h for *_, h in cerita + latihan)}</main>
<div id="kaki" hidden><button id="mundur" aria-label="Kembali"><svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12.5 4 6.5 10l6 6"/></svg></button><button class="t" id="lanjut">Lanjut</button><p id="perlu" aria-live="polite"></p><button id="lewati" hidden></button></div>
<script type="application/json" id="gpt-bobot">{(D / "data/gpt.json").read_text()}</script>
<script type="application/json" id="kode-latihan">{aman(praktik.semua_latihan())}</script>
<script>{{const DATA={aman(data)};
{js}}}</script></body></html>''')
print("index.html", (D.parent / "index.html").stat().st_size // 1024, "KB,", len(cerita) - 1, "bab cerita,", len(latihan), "bab praktik")
