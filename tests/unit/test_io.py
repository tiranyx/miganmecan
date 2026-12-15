"""I/O totals: per-unit rules, open rows, spare capacity. Expected values counted by hand."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from miganmecan import daftar_io as io  # noqa: E402

BARIS = [
    {"tag": "M-JALAN", "jenis": "DO", "jumlah": {"per": "motor", "kali": 1}},
    {"tag": "M-TRIP", "jenis": "DI", "jumlah": {"per": "motor", "kali": 2}},
    {"tag": "ESTOP", "jenis": "DI", "jumlah": 2},
    {"tag": "LINE-MACET", "jenis": "DI", "jumlah": {"per": "line", "kali": 1}},
    {"tag": "ARUS", "jenis": "AI", "jumlah": {"per": "motor", "kali": 1}},
    {"tag": "PINTU", "jenis": "DI", "jumlah": "terbuka"},
]


class TestJumlahIO(unittest.TestCase):
    def test_hitung_tangan(self):
        # motor = 6, line = 2: DO = 6; DI = 2·6 + 2 + 1·2 = 16; AI = 6; AO = 0; PINTU terbuka
        h = io.jumlah_io(BARIS, {"motor": 6, "line": 2})
        self.assertEqual((h["DI"], h["DO"], h["AI"], h["AO"]), (16, 6, 6, 0))
        self.assertEqual(h["terbuka"], ["PINTU"])

    def test_varian_lain_ikut_berubah(self):
        h = io.jumlah_io(BARIS, {"motor": 3, "line": 1})   # DI = 6 + 2 + 1 = 9
        self.assertEqual((h["DI"], h["DO"]), (9, 3))

    def test_masukan_salah(self):
        for r, var in (({"tag": "x", "jenis": "DX", "jumlah": 1}, {}),
                       ({"tag": "x", "jenis": "DI", "jumlah": {"per": "pompa", "kali": 1}}, {"motor": 1}),
                       ({"tag": "x", "jenis": "DI", "jumlah": {"per": "motor", "kali": 1.5}}, {"motor": 1}),
                       ({"tag": "x", "jenis": "DI", "jumlah": -1}, {}),
                       ({"tag": "x", "jenis": "DI", "jumlah": True}, {}),
                       ({"tag": "x", "jenis": "DI", "jumlah": {"per": "motor"}}, {"motor": 1})):
            with self.assertRaises(ValueError):
                io.jumlah_io([r], var)

    def test_cadangan(self):
        self.assertEqual(io.kapasitas_dengan_cadangan(16, 0.2), 20)   # 16 × 1,2 = 19,2 → 20
        self.assertEqual(io.kapasitas_dengan_cadangan(10, 0.2), 12)   # 12,0 tepat, tidak naik ke 13
        with self.assertRaises(ValueError):
            io.kapasitas_dengan_cadangan(10, 1.5)


if __name__ == "__main__":
    unittest.main()
