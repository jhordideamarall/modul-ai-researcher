"""Alat kecil untuk semua lab: pengecek jawaban dan lokasi folder."""
import hashlib
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
HASIL = AKAR / "hasil"
DATA = AKAR / "data"
HASIL.mkdir(exist_ok=True)


class Pengecek:
    def __init__(self, judul):
        self.judul, self.lulus, self.total = judul, 0, 0
        print(f"\n{judul}\n" + "=" * len(judul))

    def cek(self, nama, uji):
        self.total += 1
        try:
            uji()
        except NotImplementedError:
            print(f"  [BELUM]  {nama}")
        except AssertionError as e:
            print(f"  [SALAH]  {nama}: {e or 'hasil belum sesuai'}")
        except Exception as e:  # kesalahan kode ditampilkan, tidak disembunyikan
            print(f"  [ERROR]  {nama}: {type(e).__name__}: {e}")
        else:
            self.lulus += 1
            print(f"  [LULUS]  {nama}")

    def semua_lulus(self):
        print(f"\n  {self.lulus}/{self.total} lulus")
        if self.lulus < self.total:
            print("  Selesaikan semua bagian dulu. Eksperimen terbuka setelah semuanya lulus.\n")
            return False
        print(f"  Kode selesai: {hashlib.sha256(self.judul.encode()).hexdigest()[:4].upper()}")
        print("\nEKSPERIMEN\n----------")
        return True


def tabel(kepala, baris):
    lebar = [max(len(str(r[i])) for r in [kepala, *baris]) for i in range(len(kepala))]
    for r in [kepala, ["-" * w for w in lebar], *baris]:
        print("  " + "  ".join(str(v).ljust(w) for v, w in zip(r, lebar)))


def tunjukkan(berkas):
    """Tampilkan gambar langsung di Colab. Di luar Colab, cukup beri tahu lokasinya."""
    try:
        from IPython import get_ipython
        from IPython.display import Image, display
        if get_ipython():
            return display(Image(str(berkas), width=640))
    except ImportError:
        pass
    print(f"  Gambar tersimpan: {berkas}")
