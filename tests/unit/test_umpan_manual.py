"""Oracle for miganmecan.umpan_manual (manual feeding of items onto moving holders).

SINTETIS: all inputs are invented for the tests. Expected values are hand calculations.

- machine capacity  = 3600 / holder_interval_s * lanes * item_mass_kg
    3600 / 0.75 * 3 * 0.4 = 5760 kg/h
- hand-limited rate = hands * 3600 / ((hand_cycle_s + reach_s) * (1 + fatigue)) * item_mass_kg
    2 * 3600 / ((1.25 + 0.25) * 1.2) * 0.4 = 1600 kg/h
- max hand cycle for a target = hands * 3600 * mass / (target * (1 + fatigue)) - reach
    2 * 3600 * 0.4 / (2400 * 1.2) = 1.0 s ; minus 0.25 reach = 0.75 s
- labour = people / (kg_per_h / 1000)  [person-hours per tonne]
    3 / 4.8 = 0.625 ; 1 / 2.5 = 0.4
- machines = ceil(demand / per_machine) without float creep: 27000/4500 = 6 ; 27000/2400 -> 12
- items per second per person = kg_per_h / mass / 3600 / people : 3240 / 0.4 / 3600 / 2 = 1.125

These are UPPER BOUNDS (no hand-time variance, no missed holders). A discrete-event
simulation with variance gives lower real rates; the module must say so in its docstring.
"""
import json
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from miganmecan import umpan_manual as um  # noqa: E402

REL = 1e-6


class TestJsonCli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", "-m", "miganmecan.umpan_manual", "--json", *args],
            cwd=os.path.dirname(os.path.dirname(um.__file__)), capture_output=True, text=True,
        )

    def test_hand_limit(self):
        # SINTETIS: the 5760 kg/h machine and 1600 kg/h hand calculation above.
        result = self.run_cli(
            "--selang-dudukan-s", "0.75", "--jalur", "3", "--massa-butir-kg", "0.4",
            "--siklus-tangan-s", "1.25", "--tangan", "2", "--kelonggaran-lelah", "0.2",
            "--tambahan-jangkauan-s", "0.25",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["dibatasi"], "tangan")
        self.assertAlmostEqual(data["kg_per_jam"], 1600)
        self.assertAlmostEqual(data["laju_tangan_kg_per_jam"], 1600)
        self.assertAlmostEqual(data["kapasitas_mesin_kg_per_jam"], 5760)

    def test_invalid_interval(self):
        # SINTETIS: zero seconds between holders is invalid.
        result = self.run_cli(
            "--selang-dudukan-s", "0", "--jalur", "3", "--massa-butir-kg", "0.4",
            "--siklus-tangan-s", "1.25", "--tangan", "2",
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("selang_dudukan_s", result.stderr)
        self.assertEqual(result.stdout, "")


class TestKapasitasMesin(unittest.TestCase):
    def test_contoh_tangan(self):
        self.assertAlmostEqual(um.kapasitas_mesin_kg_per_jam(0.75, 3, 0.4), 5760.0, delta=5760 * REL)

    def test_jalur_berbanding_lurus(self):
        a = um.kapasitas_mesin_kg_per_jam(1.0, 1, 1.0)
        b = um.kapasitas_mesin_kg_per_jam(1.0, 3, 1.0)
        self.assertAlmostEqual(b, 3 * a)

    def test_masukan_salah_ditolak(self):
        for args in [(0, 3, 0.4), (-1, 3, 0.4), (0.75, 0, 0.4), (0.75, 1.5, 0.4),
                     (0.75, True, 0.4), (0.75, 3, 0), (float("nan"), 3, 0.4), (0.75, 3, float("inf"))]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                um.kapasitas_mesin_kg_per_jam(*args)


class TestLajuTangan(unittest.TestCase):
    def test_contoh_tangan(self):
        v = um.laju_tangan_maks_kg_per_jam(1.25, 2, 0.4, kelonggaran_lelah=0.2, tambahan_jangkauan_s=0.25)
        self.assertAlmostEqual(v, 1600.0, delta=1600 * REL)

    def test_bawaan_tanpa_lelah_dan_jangkauan(self):
        self.assertAlmostEqual(um.laju_tangan_maks_kg_per_jam(2.0, 1, 1.0), 1800.0)

    def test_lelah_dan_jangkauan_menurunkan_laju(self):
        dasar = um.laju_tangan_maks_kg_per_jam(1.25, 2, 0.4)
        self.assertLess(um.laju_tangan_maks_kg_per_jam(1.25, 2, 0.4, kelonggaran_lelah=0.2), dasar)
        self.assertLess(um.laju_tangan_maks_kg_per_jam(1.25, 2, 0.4, tambahan_jangkauan_s=0.25), dasar)

    def test_masukan_salah_ditolak(self):
        bad = [dict(siklus_tangan_s=0), dict(tangan=0), dict(tangan=2.5), dict(tangan=False),
               dict(massa_butir_kg=-0.1), dict(kelonggaran_lelah=-0.01), dict(tambahan_jangkauan_s=-0.01),
               dict(siklus_tangan_s=float("nan"))]
        for b in bad:
            kw = dict(siklus_tangan_s=1.25, tangan=2, massa_butir_kg=0.4)
            kw.update(b)
            with self.subTest(b=b), self.assertRaises(ValueError):
                um.laju_tangan_maks_kg_per_jam(**kw)


class TestLajuBatas(unittest.TestCase):
    def test_dibatasi_tangan(self):
        r = um.laju_batas_kg_per_jam(selang_dudukan_s=0.75, jalur=3, massa_butir_kg=0.4, siklus_tangan_s=1.25,
                                    tangan=2, kelonggaran_lelah=0.2, tambahan_jangkauan_s=0.25)
        self.assertEqual(r["dibatasi"], "tangan")
        self.assertAlmostEqual(r["kg_per_jam"], 1600.0, delta=1600 * REL)
        self.assertAlmostEqual(r["kapasitas_mesin_kg_per_jam"], 5760.0, delta=5760 * REL)
        self.assertAlmostEqual(r["laju_tangan_kg_per_jam"], 1600.0, delta=1600 * REL)

    def test_dibatasi_mesin(self):
        r = um.laju_batas_kg_per_jam(selang_dudukan_s=0.75, jalur=3, massa_butir_kg=0.4, siklus_tangan_s=0.25,
                                    tangan=2, kelonggaran_lelah=0.2)
        self.assertEqual(r["dibatasi"], "mesin")
        self.assertAlmostEqual(r["kg_per_jam"], 5760.0, delta=5760 * REL)
        self.assertAlmostEqual(r["laju_tangan_kg_per_jam"], 9600.0, delta=9600 * REL)

    def test_sama_persis_disebut_mesin(self):
        # equal limits: report "mesin" (the machine is not the thing to improve first only if strictly lower)
        r = um.laju_batas_kg_per_jam(selang_dudukan_s=1.0, jalur=1, massa_butir_kg=1.0, siklus_tangan_s=1.0, tangan=1)
        self.assertEqual(r["kg_per_jam"], 3600.0)
        self.assertEqual(r["dibatasi"], "mesin")


class TestSiklusTanganMaks(unittest.TestCase):
    def test_contoh_tangan(self):
        self.assertAlmostEqual(um.siklus_tangan_maks_s(2400, 2, 0.4, kelonggaran_lelah=0.2),
                               1.0, delta=1e-9)
        self.assertAlmostEqual(um.siklus_tangan_maks_s(2400, 2, 0.4, kelonggaran_lelah=0.2,
                                                       tambahan_jangkauan_s=0.25), 0.75, delta=1e-9)

    def test_kebalikan_laju_tangan(self):
        s = um.siklus_tangan_maks_s(1800, 2, 0.4, kelonggaran_lelah=0.2, tambahan_jangkauan_s=0.25)
        v = um.laju_tangan_maks_kg_per_jam(s, 2, 0.4, kelonggaran_lelah=0.2, tambahan_jangkauan_s=0.25)
        self.assertAlmostEqual(v, 1800, delta=1800 * REL)

    def test_target_mustahil_ditolak(self):
        with self.assertRaises(ValueError):
            um.siklus_tangan_maks_s(1e9, 2, 0.4, tambahan_jangkauan_s=0.25)

    def test_target_nol_ditolak(self):
        with self.assertRaises(ValueError):
            um.siklus_tangan_maks_s(0, 2, 0.4)


class TestKerjaDanMesin(unittest.TestCase):
    def test_kerja_orang_jam_per_ton(self):
        self.assertAlmostEqual(um.kerja_orang_jam_per_ton(3, 4800), 0.625, delta=1e-9)
        self.assertAlmostEqual(um.kerja_orang_jam_per_ton(1, 2500), 0.4, delta=1e-9)

    def test_kerja_masukan_salah(self):
        for args in [(0, 4800), (2, 0), (1.5, 4800), (2, -1)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                um.kerja_orang_jam_per_ton(*args)

    def test_jumlah_mesin_tanpa_rayap_float(self):
        self.assertEqual(um.jumlah_mesin(27000, 4500), 6)
        self.assertEqual(um.jumlah_mesin(27000, 2400), 12)
        self.assertEqual(um.jumlah_mesin(0.3 * 3, 0.1 * 3), 3)  # 0.9 / 0.3 = 2.9999999999999996 in float
        self.assertIsInstance(um.jumlah_mesin(27000, 4500), int)
        self.assertEqual(um.jumlah_mesin(0.9, 0.03), 30)  # 0.9 / 0.03 = 30.000000000000004 in float

    def test_jumlah_mesin_masukan_salah(self):
        for args in [(0, 4500), (27000, 0), (-1, 4500), (float("nan"), 4500)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                um.jumlah_mesin(*args)

    def test_butir_per_detik_per_orang(self):
        self.assertAlmostEqual(um.butir_per_detik_per_orang(3240, 2, 0.4), 1.125, delta=1e-9)

    def test_butir_per_detik_masukan_salah(self):
        for args in [(3240, 0, 0.4), (3240, 2, 0), (-1, 2, 0.4)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                um.butir_per_detik_per_orang(*args)


class TestDokumentasiJujur(unittest.TestCase):
    def test_docstring_menyebut_batas_atas(self):
        doc = (um.__doc__ or "").lower()
        self.assertIn("upper bound", doc)
        self.assertIn("simulation", doc)


if __name__ == "__main__":
    unittest.main()
