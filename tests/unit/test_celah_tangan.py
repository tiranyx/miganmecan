"""Oracle for miganmecan.celah_tangan (guard opening vs safety distance to a hazard).

Written BEFORE the module exists (red first).

Design rule (RISET-008 F10, skill `fungsi-keselamatan-mesin`): the module does NOT ship a
standard's table. Safety-distance tables are copyrighted and must be checked against the
purchased edition, so the caller supplies the table (`TabelJarakAman`) with its source and
status. The module only does the lookup and the checks.

SINTETIS: the table below uses invented values to test the lookup.

Rows cover e in (previous e_maks, e_maks], all bounds inclusive at the top:
  row 0: e <= 5     celah 10   persegi 5    bulat 5
  row 1: e <= 20    celah 100  persegi 80   bulat 60   short slot: length <= 50 -> 40
  row 2: e <= 50    celah 500  persegi 300  bulat 200
  row 3: e <= 100   celah 900  persegi 900  bulat 900
Whole-body access when e > 150 (celah) or e > 200 (persegi, bulat).

Hand checks:
- celah e=15, distance 120 -> row 1, sr 100, pass, margin +20
- celah e=15, distance 99  -> fail, margin -1
- celah e=20 (top bound)   -> row 1; e=20.001 -> row 2
- persegi e=30, distance 300 -> row 2, sr 300, pass (equality passes)
- celah e=120 -> above the last row but not above 150 -> outside the table
- celah e=151 -> whole-body access; e=150 -> outside the table (150 is not > 150)
- widest slot for distance 120 -> rows 0 and 1 qualify (sr 10, 100), row 2 needs 500 -> 20 mm
"""
import inspect
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from miganmecan import celah_tangan as modul
from miganmecan.celah_tangan import (
    BarisTabel,
    TabelJarakAman,
    celah_maks_untuk_jarak,
    cek_bukaan,
    validasi_tabel,
)


def baris(e, celah, persegi, bulat, celah_pendek=None):
    return BarisTabel(e_maks_mm=e, sr_mm={"celah": celah, "persegi": persegi, "bulat": bulat},
                      celah_pendek=celah_pendek)


def tabel(rows=None, akses=None, sumber="SINTETIS: tabel untuk uji", status="asumsi"):
    if rows is None:
        rows = (
            baris(5, 10, 5, 5),
            baris(20, 100, 80, 60, celah_pendek=(50, 40)),
            baris(50, 500, 300, 200),
            baris(100, 900, 900, 900),
        )
    if akses is None:
        akses = {"celah": 150, "persegi": 200, "bulat": 200}
    return TabelJarakAman(baris=tuple(rows), akses_badan_mm=dict(akses), sumber=sumber, status=status)


T = tabel()


class TestCekBukaan(unittest.TestCase):
    def test_lulus_dengan_selisih(self):
        h = cek_bukaan("celah", 15, 120, T)
        self.assertEqual(h["vonis"], "lulus")
        self.assertEqual(h["baris"], 1)
        self.assertAlmostEqual(h["sr_mm"], 100)
        self.assertAlmostEqual(h["selisih_mm"], 20)

    def test_gagal_bila_jarak_kurang(self):
        h = cek_bukaan("celah", 15, 99, T)
        self.assertEqual(h["vonis"], "gagal")
        self.assertAlmostEqual(h["selisih_mm"], -1)

    def test_jarak_sama_dengan_sr_lulus(self):
        self.assertEqual(cek_bukaan("celah", 15, 100, T)["vonis"], "lulus")
        h = cek_bukaan("persegi", 30, 300, T)
        self.assertEqual((h["vonis"], h["baris"], h["sr_mm"]), ("lulus", 2, 300))

    def test_batas_atas_baris_inklusif(self):
        self.assertEqual(cek_bukaan("celah", 20, 1000, T)["baris"], 1)
        self.assertEqual(cek_bukaan("celah", 20.001, 1000, T)["baris"], 2)
        self.assertEqual(cek_bukaan("celah", 5, 1000, T)["baris"], 0)
        self.assertEqual(cek_bukaan("celah", 0.5, 1000, T)["baris"], 0)

    def test_bentuk_memilih_kolom(self):
        self.assertAlmostEqual(cek_bukaan("bulat", 30, 1000, T)["sr_mm"], 200)
        self.assertEqual(cek_bukaan("bulat", 30, 199, T)["vonis"], "gagal")
        self.assertAlmostEqual(cek_bukaan("persegi", 10, 1000, T)["sr_mm"], 80)

    def test_di_luar_tabel(self):
        h = cek_bukaan("celah", 120, 5000, T)
        self.assertEqual(h["vonis"], "di_luar_tabel")
        self.assertIsNone(h["sr_mm"])
        self.assertIsNone(h["selisih_mm"])
        self.assertIsNone(h["baris"])
        self.assertEqual(cek_bukaan("celah", 150, 5000, T)["vonis"], "di_luar_tabel")
        self.assertEqual(cek_bukaan("persegi", 200, 5000, T)["vonis"], "di_luar_tabel")

    def test_akses_badan_tanpa_peduli_jarak(self):
        h = cek_bukaan("celah", 151, 100000, T)
        self.assertEqual(h["vonis"], "akses_badan")
        self.assertIsNone(h["sr_mm"])
        self.assertEqual(cek_bukaan("persegi", 201, 100000, T)["vonis"], "akses_badan")
        self.assertEqual(cek_bukaan("bulat", 200.5, 100000, T)["vonis"], "akses_badan")

    def test_akses_badan_didahulukan_walau_baris_mencakup(self):
        # a table whose last row reaches past the whole-body limit: the limit still wins
        t = tabel(akses={"celah": 40, "persegi": 200, "bulat": 200})
        self.assertEqual(cek_bukaan("celah", 45, 100000, t)["vonis"], "akses_badan")
        self.assertEqual(cek_bukaan("celah", 40, 100000, t)["vonis"], "lulus")

    def test_celah_pendek_mengurangi_jarak(self):
        h = cek_bukaan("celah", 15, 45, T, panjang_celah_mm=50)
        self.assertEqual(h["vonis"], "lulus")
        self.assertAlmostEqual(h["sr_mm"], 40)
        h = cek_bukaan("celah", 15, 45, T, panjang_celah_mm=51)
        self.assertEqual(h["vonis"], "gagal")
        self.assertAlmostEqual(h["sr_mm"], 100)
        # a row without a short-slot rule ignores the length
        self.assertAlmostEqual(cek_bukaan("celah", 30, 1000, T, panjang_celah_mm=31)["sr_mm"], 500)

    def test_panjang_celah_hanya_untuk_celah(self):
        with self.assertRaises(ValueError):
            cek_bukaan("persegi", 15, 100, T, panjang_celah_mm=50)
        with self.assertRaises(ValueError):
            cek_bukaan("celah", 15, 100, T, panjang_celah_mm=10)  # length shorter than width

    def test_status_dan_sumber_ikut(self):
        h = cek_bukaan("celah", 15, 120, T)
        self.assertEqual(h["status"], "asumsi")
        self.assertEqual(h["sumber"], "SINTETIS: tabel untuk uji")
        self.assertIsInstance(h["pesan"], str)
        self.assertTrue(h["pesan"].strip())

    def test_masukan_salah_ditolak(self):
        for args in (("segitiga", 15, 100), ("celah", 0, 100), ("celah", -1, 100),
                     ("celah", math.nan, 100), ("celah", True, 100), ("celah", 15, -1),
                     ("celah", 15, math.inf), ("celah", "15", 100)):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    cek_bukaan(*args, T)


class TestValidasiTabel(unittest.TestCase):
    def test_tabel_sah(self):
        validasi_tabel(T)  # no exception

    def test_tabel_ditolak(self):
        salah = {
            "kosong": tabel(rows=()),
            "e_tidak_naik": tabel(rows=(baris(20, 10, 5, 5), baris(20, 100, 80, 60))),
            "e_turun": tabel(rows=(baris(20, 10, 5, 5), baris(10, 100, 80, 60))),
            "sr_turun": tabel(rows=(baris(5, 100, 5, 5), baris(20, 90, 80, 60))),
            "sr_negatif": tabel(rows=(baris(5, -1, 5, 5),)),
            "e_nol": tabel(rows=(baris(0, 10, 5, 5),)),
            "kolom_hilang": tabel(rows=(BarisTabel(e_maks_mm=5, sr_mm={"celah": 10, "persegi": 5}),)),
            "pendek_lebih_besar": tabel(rows=(baris(20, 100, 80, 60, celah_pendek=(50, 120)),)),
            "pendek_panjang_nol": tabel(rows=(baris(20, 100, 80, 60, celah_pendek=(0, 40)),)),
            "akses_hilang": tabel(akses={"celah": 150, "persegi": 200}),
            "akses_nol": tabel(akses={"celah": 0, "persegi": 200, "bulat": 200}),
            "sumber_kosong": tabel(sumber="  "),
            "status_asing": tabel(status="kira-kira"),
        }
        for nama, t in salah.items():
            with self.subTest(nama=nama):
                with self.assertRaises(ValueError):
                    validasi_tabel(t)

    def test_cek_bukaan_memvalidasi_tabel(self):
        with self.assertRaises(ValueError):
            cek_bukaan("celah", 15, 100, tabel(sumber=""))


class TestCelahMaks(unittest.TestCase):
    def test_lebar_terbesar_untuk_jarak(self):
        h = celah_maks_untuk_jarak("celah", 120, T)
        self.assertAlmostEqual(h["e_maks_mm"], 20)
        self.assertEqual(h["baris"], 1)
        self.assertEqual(h["status"], "asumsi")

    def test_tidak_ada_baris_yang_cukup(self):
        self.assertIsNone(celah_maks_untuk_jarak("celah", 5, T)["e_maks_mm"])

    def test_dibatasi_akses_badan(self):
        self.assertAlmostEqual(celah_maks_untuk_jarak("persegi", 1000, T)["e_maks_mm"], 100)
        t = tabel(akses={"celah": 80, "persegi": 200, "bulat": 200})
        self.assertAlmostEqual(celah_maks_untuk_jarak("celah", 1000, t)["e_maks_mm"], 80)

    def test_batas_sama_dengan_sr(self):
        self.assertAlmostEqual(celah_maks_untuk_jarak("celah", 100, T)["e_maks_mm"], 20)
        self.assertAlmostEqual(celah_maks_untuk_jarak("celah", 99.9, T)["e_maks_mm"], 5)


class TestTanpaTabelBawaan(unittest.TestCase):
    """The module must not carry a standard's table: the caller always supplies one."""

    def test_tabel_wajib_diberikan(self):
        for fn in (cek_bukaan, celah_maks_untuk_jarak):
            with self.subTest(fn=fn.__name__):
                self.assertIs(inspect.signature(fn).parameters["tabel"].default, inspect.Parameter.empty)

    def test_tidak_ada_tabel_di_modul(self):
        for nama, nilai in vars(modul).items():
            with self.subTest(nama=nama):
                self.assertNotIsInstance(nilai, (TabelJarakAman, BarisTabel))


if __name__ == "__main__":
    unittest.main()
