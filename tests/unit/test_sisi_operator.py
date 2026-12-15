"""Oracle for miganmecan.sisi_operator (left/right named from the operator's viewpoint).

Written BEFORE the module exists (red first). Plan view, millimetres, z up.
An operator stands at P and faces direction d. For a point Q, let v = Q - P.
The signed side is cross_z(d, v) = d.x * v.y - d.y * v.x:
  > 0  -> left of the operator ("kiri"), < 0 -> right ("kanan").
The distance from the operator's centre line is cross_z / |d|; within the tolerance -> "tengah".

Hand calculations used below:
- P=(0,0), d=(1,0):  Q=(0,100)  -> 1*100 - 0*0 = 100  -> kiri
                      Q=(0,-100) -> -100                -> kanan
                      Q=(500,0)  -> 0                   -> tengah
- P=(1000,0), d=(-1,0) (the same machine seen from the other end):
                      Q=(0,100)  -> v=(-1000,100): (-1)*100 - 0*(-1000) = -100 -> kanan
- P=(0,0), d=(0,1):  Q=(-100,0) -> 0*0 - 1*(-100) = 100 -> kiri
- P=(0,0), d=(2,0), Q=(0,3), tolerance 5 mm: distance = 2*3/2 = 3 mm <= 5 -> tengah
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from miganmecan.sisi_operator import cek_label, label_sisi, sisi, tukar_label

ASAL = (0.0, 0.0)
MAJU_X = (1.0, 0.0)


class TestSisi(unittest.TestCase):
    def test_kiri_kanan_tengah_menghadap_x(self):
        self.assertEqual(sisi((0, 100), ASAL, MAJU_X), "kiri")
        self.assertEqual(sisi((0, -100), ASAL, MAJU_X), "kanan")
        self.assertEqual(sisi((500, 0), ASAL, MAJU_X), "tengah")

    def test_dilihat_dari_ujung_lain_terbalik(self):
        self.assertEqual(sisi((0, 100), (1000, 0), (-1, 0)), "kanan")

    def test_menghadap_y(self):
        self.assertEqual(sisi((-100, 0), ASAL, (0, 1)), "kiri")
        self.assertEqual(sisi((100, 0), ASAL, (0, 1)), "kanan")

    def test_toleransi_memakai_jarak_bukan_panjang_arah(self):
        self.assertEqual(sisi((0, 3), ASAL, (2, 0), toleransi_mm=5), "tengah")
        self.assertEqual(sisi((0, 6), ASAL, (2, 0), toleransi_mm=5), "kiri")

    def test_masukan_salah_ditolak(self):
        with self.assertRaises(ValueError):
            sisi((0, 1), ASAL, (0, 0))
        with self.assertRaises(ValueError):
            sisi((0, float("nan")), ASAL, MAJU_X)
        with self.assertRaises(ValueError):
            sisi((0, 1), ASAL, MAJU_X, toleransi_mm=-1)
        with self.assertRaises(ValueError):
            sisi((True, 1), ASAL, MAJU_X)
        with self.assertRaises(ValueError):
            sisi((0, 1, 2), ASAL, MAJU_X)


class TestLabel(unittest.TestCase):
    def test_label_dari_nama(self):
        self.assertEqual(label_sisi("Rol_kiri_atas"), "kiri")
        self.assertEqual(label_sisi("RIGHT guard"), "kanan")
        self.assertEqual(label_sisi("left-brush 2"), "kiri")
        self.assertIsNone(label_sisi("panel"))

    def test_label_ganda_atau_bukan_kata_utuh(self):
        self.assertIsNone(label_sisi("kiri_kanan"))
        self.assertIsNone(label_sisi("kiriman"))
        self.assertIsNone(label_sisi("brightness"))

    def test_tukar_label_jaga_huruf(self):
        self.assertEqual(tukar_label("Sikat_Kiri_1"), "Sikat_Kanan_1")
        self.assertEqual(tukar_label("KANAN"), "KIRI")
        self.assertEqual(tukar_label("left rail"), "right rail")
        self.assertEqual(tukar_label("kiriman"), "kiriman")


class TestCekLabel(unittest.TestCase):
    def test_hanya_label_yang_bertentangan(self):
        bagian = [
            ("sikat_kiri", (0, 100)),
            ("sikat_kanan", (0, 100)),
            ("panel", (0, 0)),
            ("rol_kanan", (0, -50)),
        ]
        salah = cek_label(bagian, ASAL, MAJU_X)
        self.assertEqual(len(salah), 1)
        self.assertEqual(salah[0], {"nama": "sikat_kanan", "label": "kanan", "geometri": "kiri"})

    def test_label_di_garis_tengah_dianggap_salah(self):
        salah = cek_label([("tiang_kiri", (800, 0))], ASAL, MAJU_X, toleransi_mm=2)
        self.assertEqual(salah, [{"nama": "tiang_kiri", "label": "kiri", "geometri": "tengah"}])

    def test_terjemahan_nama_beku_lolos(self):
        # model beku memakai aturan lama (kebalikan); setelah ditukar, semua label cocok
        lama = [("rol_kanan", (0, 100)), ("rol_kiri", (0, -100))]
        self.assertEqual(len(cek_label(lama, ASAL, MAJU_X)), 2)
        baru = [(tukar_label(n), p) for n, p in lama]
        self.assertEqual(cek_label(baru, ASAL, MAJU_X), [])


if __name__ == "__main__":
    unittest.main()
