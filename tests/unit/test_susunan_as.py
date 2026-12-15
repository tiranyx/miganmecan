"""Oracle for miganmecan.susunan_as (parts stacked on a shaft: bore clearance and swap-ability).

Written BEFORE the module exists (red first). Source: RISET-009 finding 6 -- a shaft passing
through several blades: every bore (blade, flange neck, spacer) must be larger than the shaft,
and a blade between two bearings seated in the frame cannot be swapped without taking the
shaft out (use a shaft cartridge + a spare shaft instead).

Model: the shaft runs from end "A" to end "B"; elements are listed in order A -> B.
  "lepas"  a part that slides on the shaft (blade, spacer, flange, sprocket); has lubang_min_mm
           (minimum bore = nominal + lower deviation)
  "tetap"  blocks passage (bearing seated in the frame, press-fit hub, collar welded on)
  "bahu"   a shaft shoulder of diameter_mm; a part passes it only if lubang_min_mm > diameter_mm
Ends listed in `ujung_terbuka` are the ones a part can slide out through with the shaft
still in the machine (an end behind a coupling or gearbox is not open).

Removal of part i toward an end: every element between i and that end must be passable:
  "tetap" -> blocked; "bahu" -> i's bore must exceed it; "lepas" -> that part must itself be
  removable toward the same end, and it comes off first.
`lepas_dulu[end]` lists the parts to take off first, outermost (nearest the end) first.

Hand checks (shaft max diameter 30.0 mm):
- bore 30.1 -> clearance 0.1 (pass at minimum clearance 0; fail at 0.15)
- bore 30.0 -> clearance 0 -> fail (a bore must be LARGER than the shaft)
"""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from miganmecan.susunan_as import Elemen, cek_susunan

D = 30.0


def lepas(nama, lubang):
    return Elemen(nama=nama, jenis="lepas", lubang_min_mm=lubang)


def tetap(nama):
    return Elemen(nama=nama, jenis="tetap")


def bahu(nama, diameter):
    return Elemen(nama=nama, jenis="bahu", diameter_mm=diameter)


def per_nama(hasil, kunci):
    return {r["nama"]: r for r in hasil[kunci]}


ANTARA_DUA_BANTALAN = [
    tetap("bantalan_A"), lepas("spacer_1", 30.2), lepas("pisau_1", 30.1),
    lepas("pisau_2", 30.0), lepas("flens", 30.5), tetap("bantalan_B"),
]


class TestPas(unittest.TestCase):
    def test_celah_dan_vonis(self):
        h = cek_susunan(D, ANTARA_DUA_BANTALAN)
        pas = per_nama(h, "pas")
        self.assertEqual([r["nama"] for r in h["pas"]], ["spacer_1", "pisau_1", "pisau_2", "flens"])
        self.assertAlmostEqual(pas["pisau_1"]["celah_mm"], 0.1)
        self.assertTrue(pas["pisau_1"]["lulus"])
        self.assertAlmostEqual(pas["pisau_2"]["celah_mm"], 0.0)
        self.assertFalse(pas["pisau_2"]["lulus"])
        self.assertTrue(pas["flens"]["lulus"])
        self.assertFalse(h["semua_pas_lulus"])

    def test_celah_minimum(self):
        pas = per_nama(cek_susunan(D, ANTARA_DUA_BANTALAN, celah_min_mm=0.15), "pas")
        self.assertFalse(pas["pisau_1"]["lulus"])
        self.assertTrue(pas["spacer_1"]["lulus"])
        self.assertAlmostEqual(pas["spacer_1"]["lubang_min_mm"], 30.2)

    def test_semua_lulus(self):
        h = cek_susunan(D, [lepas("p", 30.3), lepas("q", 30.4)])
        self.assertTrue(h["semua_pas_lulus"])

    def test_lubang_lebih_kecil_dari_as(self):
        pas = per_nama(cek_susunan(D, [lepas("sesak", 29.9)]), "pas")
        self.assertFalse(pas["sesak"]["lulus"])
        self.assertAlmostEqual(pas["sesak"]["celah_mm"], -0.1)


class TestLepas(unittest.TestCase):
    def test_antara_dua_bantalan_perlu_bongkar_as(self):
        h = cek_susunan(D, ANTARA_DUA_BANTALAN)
        self.assertEqual(sorted(h["perlu_bongkar_as"]), ["flens", "pisau_1", "pisau_2", "spacer_1"])
        for r in h["lepas"]:
            with self.subTest(nama=r["nama"]):
                self.assertEqual(r["ujung"], [])
                self.assertTrue(r["perlu_bongkar_as"])
                self.assertEqual(r["lepas_dulu"], {})

    def test_ujung_B_terbuka(self):
        el = [tetap("bantalan_A"), lepas("spacer_1", 30.2), lepas("pisau_1", 30.1),
              lepas("pisau_2", 30.3), lepas("flens", 30.5)]
        h = cek_susunan(D, el)
        lp = per_nama(h, "lepas")
        self.assertEqual(lp["pisau_1"]["ujung"], ["B"])
        self.assertEqual(lp["pisau_1"]["lepas_dulu"], {"B": ["flens", "pisau_2"]})
        self.assertFalse(lp["pisau_1"]["perlu_bongkar_as"])
        self.assertEqual(lp["flens"]["lepas_dulu"], {"B": []})
        self.assertEqual(h["perlu_bongkar_as"], [])

    def test_dua_ujung_terbuka(self):
        h = cek_susunan(D, [lepas("p", 30.2), lepas("q", 30.2), lepas("r", 30.2)])
        q = per_nama(h, "lepas")["q"]
        self.assertEqual(q["ujung"], ["A", "B"])
        self.assertEqual(q["lepas_dulu"], {"A": ["p"], "B": ["r"]})

    def test_ujung_tertutup_kopling(self):
        h = cek_susunan(D, [lepas("p", 30.2), lepas("q", 30.2)], ujung_terbuka=("A",))
        lp = per_nama(h, "lepas")
        self.assertEqual(lp["q"]["ujung"], ["A"])
        self.assertEqual(lp["q"]["lepas_dulu"], {"A": ["p"]})
        h = cek_susunan(D, [lepas("p", 30.2)], ujung_terbuka=())
        self.assertEqual(h["perlu_bongkar_as"], ["p"])

    def test_bahu_harus_dilewati(self):
        el = [lepas("pisau_kecil", 30.1), bahu("bahu_35", 35.0), lepas("pisau_besar", 40.0),
              lepas("pisau_sedang", 34.0), lepas("pisau_pas", 35.0), tetap("bantalan_B")]
        lp = per_nama(cek_susunan(D, el), "lepas")
        self.assertEqual(lp["pisau_besar"]["ujung"], ["A"])
        self.assertEqual(lp["pisau_besar"]["lepas_dulu"], {"A": ["pisau_kecil"]})
        self.assertTrue(lp["pisau_sedang"]["perlu_bongkar_as"])   # 34 <= 35
        self.assertTrue(lp["pisau_pas"]["perlu_bongkar_as"])      # 35 is not > 35
        self.assertEqual(lp["pisau_kecil"]["ujung"], ["A"])

    def test_batas_lubang_sama_dengan_bahu(self):
        el = [bahu("bahu_35", 35.0), lepas("pas", 35.0), tetap("bantalan_B")]
        self.assertEqual(cek_susunan(D, el)["perlu_bongkar_as"], ["pas"])
        el = [bahu("bahu_35", 35.0), lepas("lewat", 35.01), tetap("bantalan_B")]
        self.assertEqual(per_nama(cek_susunan(D, el), "lepas")["lewat"]["ujung"], ["A"])

    # Added after the mutation run (16 Dec): three mutants survived because the toward-B
    # direction and multi-part removal order had no test of their own.
    def test_arah_B_bahu_dan_bagian_depan(self):
        el = [tetap("bantalan_A"), lepas("pas", 35.0), bahu("bahu_35", 35.0)]
        self.assertEqual(cek_susunan(D, el)["perlu_bongkar_as"], ["pas"])
        el = [tetap("bantalan_A"), lepas("lewat", 35.01), bahu("bahu_35", 35.0)]
        self.assertEqual(per_nama(cek_susunan(D, el), "lepas")["lewat"]["ujung"], ["B"])
        el = [tetap("bantalan_A"), lepas("pisau_y", 40.0), lepas("pisau_x", 34.0), bahu("bahu_35", 35.0)]
        self.assertEqual(cek_susunan(D, el)["perlu_bongkar_as"], ["pisau_y", "pisau_x"])

    def test_urutan_lepas_dulu_arah_A(self):
        el = [lepas("p", 30.2), lepas("q", 30.2), lepas("r", 30.2), tetap("bantalan_B")]
        r = per_nama(cek_susunan(D, el), "lepas")["r"]
        self.assertEqual(r["lepas_dulu"], {"A": ["p", "q"]})

    def test_bagian_depan_yang_tertahan_menahan_yang_belakang(self):
        # pisau_y could pass the shoulder (40 > 35) but pisau_x in front of it cannot (34)
        el = [bahu("bahu_35", 35.0), lepas("pisau_x", 34.0), lepas("pisau_y", 40.0), tetap("bantalan_B")]
        lp = per_nama(cek_susunan(D, el), "lepas")
        self.assertTrue(lp["pisau_x"]["perlu_bongkar_as"])
        self.assertTrue(lp["pisau_y"]["perlu_bongkar_as"])


class TestMasukan(unittest.TestCase):
    def test_ditolak(self):
        kasus = {
            "as_nol": (0, [lepas("p", 30.2)], {}),
            "as_nan": (math.nan, [lepas("p", 30.2)], {}),
            "as_bool": (True, [lepas("p", 30.2)], {}),
            "kosong": (D, [], {}),
            "jenis_asing": (D, [Elemen(nama="p", jenis="las")], {}),
            "nama_ganda": (D, [lepas("p", 30.2), lepas("p", 30.3)], {}),
            "nama_kosong": (D, [lepas(" ", 30.2)], {}),
            "lepas_tanpa_lubang": (D, [Elemen(nama="p", jenis="lepas")], {}),
            "lubang_nol": (D, [lepas("p", 0)], {}),
            "bahu_tanpa_diameter": (D, [Elemen(nama="b", jenis="bahu")], {}),
            "celah_min_negatif": (D, [lepas("p", 30.2)], {"celah_min_mm": -0.1}),
            "ujung_asing": (D, [lepas("p", 30.2)], {"ujung_terbuka": ("C",)}),
        }
        for nama, (d, el, kw) in kasus.items():
            with self.subTest(nama=nama):
                with self.assertRaises(ValueError):
                    cek_susunan(d, el, **kw)


if __name__ == "__main__":
    unittest.main()
