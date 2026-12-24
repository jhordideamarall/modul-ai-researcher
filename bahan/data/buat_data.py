"""Ubah uji_manual.txt menjadi uji_manual.jsonl."""
import json
from pathlib import Path
akar = Path(__file__).resolve().parent
baris = [b.split("|", 1) for b in (akar / "uji_manual.txt").read_text().splitlines() if b]
with open(akar / "uji_manual.jsonl", "w") as f:
    for i, (label, teks) in enumerate(baris):
        f.write(json.dumps({"id": i, "teks": teks, "label": label}, ensure_ascii=False) + "\n")
print(len(baris), "contoh")
