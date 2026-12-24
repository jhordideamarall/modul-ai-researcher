"""Peta kata (PPMI + SVD) dan keyakinan mesin pada 60 chat uji. Hasil: data.json"""
import json, re, sys
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from data_kue import KUE, KAPAN, JML, SINGKAT, buat
D = Path(__file__).parent
latih = buat(3000)
uji = [(b[2:], int(b[0])) for b in (D / "chat_uji.txt").read_text().splitlines()]
m = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)), LogisticRegression(max_iter=1000)).fit([d[0] for d in latih], [d[1] for d in latih])
p = m.predict_proba([u[0] for u in uji])[:, 1]
balik = {v: k for k, v in SINGKAT.items()}
def kata(t):
    for f in sorted(KUE + KAPAN + JML, key=len, reverse=True): t = re.sub(rf"\b{f}\b", f.replace(" ", "_"), t)
    return ["<"] + [balik.get(k, k) for k in t.split()] + [">"]
kal = [kata(d[0]) for d in latih]; V = sorted({k for s in kal for k in s}); ke = {k: i for i, k in enumerate(V)}
C = np.zeros((len(V), 2 * len(V)))
for s in kal:
    for i, k in enumerate(s):
        if i: C[ke[k], ke[s[i - 1]]] += 1
        if i + 1 < len(s): C[ke[k], len(V) + ke[s[i + 1]]] += 1
P = np.maximum(0, np.log((C * C.sum() + 1e-9) / (C.sum(1, keepdims=True) * C.sum(0, keepdims=True) + 1e-9)))
pilih = [("kue", k) for k in ["bolu pandan", "lapis legit", "brownies", "nastar", "donat", "lemper", "risoles", "klepon"]] + \
        [("waktu", k) for k in ["besok", "lusa", "sabtu", "minggu", "nanti sore", "hari ini"]] + [("jumlah", k) for k in ["satu kotak", "dua kotak", "20 biji", "50 biji", "satu loyang"]]
X = P[[ke[k.replace(" ", "_")] for _, k in pilih]]; X = X / np.linalg.norm(X, axis=1, keepdims=True); S = X @ X.T; X = X - X.mean(0)
U, s, _ = np.linalg.svd(X, full_matrices=False); XY = U[:, :2] * s[:2]; XY = (XY - XY.min(0)) / (XY.max(0) - XY.min(0))
g = np.array([a for a, _ in pilih]); sama = g[:, None] == g[None]; np.fill_diagonal(S, np.nan)
print("kemiripan sekelompok", round(np.nanmean(S[sama]), 2), "beda kelompok", round(np.nanmean(S[~sama]), 2))
tetangga = np.nanargmax(S, 1); print("tetangga terdekat sekelompok:", (g[tetangga] == g).sum(), "/", len(g))
json.dump({"uji": [[t, y, round(float(q), 3)] for (t, y), q in zip(uji, p)], "peta": [[k, a, round(float(x), 3), round(float(y), 3)] for (a, k), (x, y) in zip(pilih, XY)]},
          open(D / "data.json", "w"), ensure_ascii=False)
for k, (x, y) in zip(pilih, XY): print(k, round(x, 2), round(y, 2))
for a in (.5, .6, .7, .8, .9):
    y = np.array([u[1] for u in uji]); yakin = (p >= a) | (p <= 1 - a); print(a, "diputus mesin", yakin.sum(), "salah", ((p >= .5) != y)[yakin].sum())
