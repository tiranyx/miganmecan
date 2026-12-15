"""Order-statistic bounds for a percentile. Expected values are hand calculations (see comments)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from miganmecan import sampel  # noqa: E402


class TestNMin(unittest.TestCase):
    def test_nilai_klasik(self):
        # 1 - 0,9^29 = 0,9529 >= 0,95 ; 1 - 0,9^28 = 0,9477 < 0,95  -> 29
        self.assertEqual(sampel.n_min_batas_atas(0.90, 0.95), 29)
        # Wilks 95/95: 1 - 0,95^59 = 0,9515 ; 1 - 0,95^58 = 0,9490 -> 59
        self.assertEqual(sampel.n_min_batas_atas(0.95, 0.95), 59)
        # ln 0,05 / ln 0,99 = 298,07 -> 299
        self.assertEqual(sampel.n_min_batas_atas(0.99, 0.95), 299)

    def test_tepat_di_batas_bilangan_bulat(self):
        # p = 0,5; c = 0,75: 1 - 0,5^2 = 0,75 >= 0,75 tepat, 1 - 0,5^1 = 0,5 < 0,75 -> 2
        self.assertEqual(sampel.n_min_batas_atas(0.5, 0.75), 2)
        # p = 0,5; c = 0,5: n = 1 (1 - 0,5 = 0,5)
        self.assertEqual(sampel.n_min_batas_atas(0.5, 0.5), 1)

    def test_masukan_salah(self):
        for p, c in ((0, 0.95), (1, 0.95), (0.9, 1), (0.9, 0)):
            with self.assertRaises(ValueError):
                sampel.n_min_batas_atas(p, c)


class TestRank(unittest.TestCase):
    def test_batas_atas_pada_n_min_adalah_maksimum(self):
        self.assertEqual(sampel.rank_batas_atas(29, 0.9, 0.95), 29)
        self.assertIsNone(sampel.rank_batas_atas(28, 0.9, 0.95))

    def test_batas_atas_n100_hitung_tangan(self):
        # Pieces below P90 ~ Bin(100; 0,9); pieces above ~ Bin(100; 0,1) = F.
        # P(F<=4) = 0,9^100 + 100·0,1·0,9^99 + 4950·0,01·0,9^98 + 161700·0,001·0,9^97 + 3921225·1e-4·0,9^96 = 0,02371
        # P(F<=5) = 0,02371 + 75287520·1e-5·0,9^95 = 0,05757
        # cdf(95) = 1 - 0,02371 = 0,9763 >= 0,95 ; cdf(94) = 1 - 0,05757 = 0,9424 < 0,95  -> u = 96
        self.assertEqual(sampel.rank_batas_atas(100, 0.9, 0.95), 96)
        self.assertAlmostEqual(sampel.binom_cdf(95, 100, 0.9), 1 - 0.02371, delta=5e-5)

    def test_batas_atas_n_besar_lebih_rendah_dari_maksimum(self):
        u = sampel.rank_batas_atas(100, 0.9, 0.95)
        self.assertLess(u, 100)
        self.assertGreaterEqual(sampel.binom_cdf(u - 1, 100, 0.9), 0.95)
        self.assertLess(sampel.binom_cdf(u - 2, 100, 0.9), 0.95)  # smallest such rank

    def test_selang_median_n10(self):
        # Bin(10; 0,5): P(B<=1) = 11/1024, P(B<=2) = 56/1024.
        # (2, 9): 1 - 2*11/1024 = 0,9785 >= 0,95 ; (3, 8): 1 - 2*56/1024 = 0,8906 < 0,95
        self.assertEqual(sampel.rank_selang(10, 0.5, 0.95), (2, 9))

    def test_selang_tidak_mungkin_untuk_n_kecil(self):
        # n = 5, median, 95 %: even (1, 5) covers 1 - 2/32 = 0,9375 < 0,95
        self.assertIsNone(sampel.rank_selang(5, 0.5, 0.95))
        self.assertEqual(sampel.rank_selang(6, 0.5, 0.95), (1, 6))  # 1 - 2/64 = 0,96875

    def test_cdf(self):
        self.assertAlmostEqual(sampel.binom_cdf(1, 10, 0.5), 11 / 1024, places=12)
        self.assertEqual(sampel.binom_cdf(-1, 10, 0.5), 0.0)
        self.assertEqual(sampel.binom_cdf(10, 10, 0.5), 1.0)
        self.assertAlmostEqual(sampel.binom_cdf(2000, 5000, 0.4), 0.5, delta=0.01)  # no underflow at large n

    def test_n_bukan_bilangan_bulat(self):
        for n in (0, 2.5, True, "10"):
            with self.assertRaises(ValueError):
                sampel.rank_batas_atas(n, 0.9)


if __name__ == "__main__":
    unittest.main()
