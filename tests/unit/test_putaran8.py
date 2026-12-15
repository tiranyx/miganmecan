"""Check rig and simulation calculators described in RISET-008.

SINTETIS: worked examples use invented data. Tests check hand calculations and
properties such as scaling, mirror symmetry, and sweeps.
"""
import math
import os
import sys
import tempfile
import unittest
from datetime import date

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

from miganmecan import geometri_rol as g  # noqa: E402
from miganmecan import kriteria_sim as ks  # noqa: E402
from miganmecan import listrik, mekanik, pengadaan, transmisi  # noqa: E402


class TestSelubungRol(unittest.TestCase):
    """F3: neighbouring toothed rolls on separate motors."""

    def test_celah_selubung_tangan(self):
        # equal rolls: 0.20 - 0.21 = -0.01 (overlap); 0.23 - 0.21 = +0.02
        self.assertAlmostEqual(g.celah_selubung_m(0.20, 0.21), -0.01, places=12)
        self.assertAlmostEqual(g.celah_selubung_m(0.23, 0.21), 0.02, places=12)
        # unequal rolls: 0.20 - (0.16 + 0.24)/2 = 0
        self.assertAlmostEqual(g.celah_selubung_m(0.20, 0.16, 0.24), 0.0, places=12)

    def test_masukan_tidak_sah(self):
        for buruk in (0, -0.1, float("nan"), float("inf"), True):
            with self.assertRaises(ValueError):
                g.celah_selubung_m(buruk, 0.2)

    def test_terpisah_wajib_celah_selubung(self):
        # envelope overlaps by 10 mm: separate motors fail, one chosen phase is not a proof
        r = g.cek_rol_terpisah(0.20, 0.21, 0.003, digerakkan_terpisah=True)
        self.assertFalse(r["lolos"])
        self.assertAlmostEqual(r["celah_m"], -0.01, places=12)
        self.assertFalse(r["perlu_sapu_fase"])
        # same geometry but mechanically coupled with straight teeth: not judged until the phase is checked
        # (round 9, B1: the old bare `lolos=True` is gone; same-hand helices fail like separate motors)
        c = g.cek_rol_terpisah(0.20, 0.21, 0.003, digerakkan_terpisah=False, ulir="lurus")
        self.assertIsNone(c["lolos"])
        self.assertTrue(c["perlu_sapu_fase"])
        # enough room: 0.23 - 0.21 = 0.02 >= 0.01
        self.assertTrue(g.cek_rol_terpisah(0.23, 0.21, 0.01, True)["lolos"])

    def test_batas_tepat_dan_monoton(self):
        # property: for separate motors `lolos` <=> a >= D + clearance, monotone in a
        d, c = 0.21, 0.004
        hasil = [g.cek_rol_terpisah(0.19 + 0.001 * i, d, c, True)["lolos"] for i in range(60)]
        self.assertEqual(hasil, sorted(hasil))                 # False... then True...
        self.assertFalse(g.cek_rol_terpisah(d + c - 0.0005, d, c, True)["lolos"])
        self.assertTrue(g.cek_rol_terpisah(d + c + 0.0005, d, c, True)["lolos"])

    def test_jarak_ujung_fase_nol_dan_pi(self):
        # one tooth each, R = 0.09, a = 0.20: phase 0 -> min |a - 2R cosθ| = a - 2R = 0.02; phase π -> min = a = 0.20
        self.assertAlmostEqual(g.jarak_ujung_min_m(0.20, 0.09, 0.09, 1, 0.0), 0.02, places=9)
        self.assertAlmostEqual(g.jarak_ujung_min_m(0.20, 0.09, 0.09, 1, math.pi), 0.20, places=9)

    def test_fase_nol_bertabrakan_bila_selubung_tumpang(self):
        # a = 0.17 < 2R = 0.18: tips meet near cosθ = 0.944; the 0.5° grid gets within 1 mm. Phase π stays at a.
        self.assertLess(g.jarak_ujung_min_m(0.17, 0.09, 0.09, 1, 0.0), 0.001)
        self.assertAlmostEqual(g.jarak_ujung_min_m(0.17, 0.09, 0.09, 1, math.pi), 0.17, places=9)

    def test_sapu_fase_terburuk_sama_dengan_celah_selubung(self):
        # metamorphic: no phase can beat the envelope gap (triangle inequality) and phase 0 reaches it
        a, ra, rb = 0.25, 0.08, 0.10
        for n in (1, 2, 3):
            hasil = g.sapu_fase(a, ra, rb, n, langkah_fase=24, langkah_theta=180)
            terkecil = min(d for _, d in hasil)
            self.assertGreaterEqual(terkecil, a - ra - rb - 1e-9)
            self.assertAlmostEqual(terkecil, a - ra - rb, places=9)
            self.assertAlmostEqual(hasil[0][1], a - ra - rb, places=9)

    def test_sapu_fase_ada_fase_aman_saat_tumpang(self):
        # overlapping envelopes: the worst phase collides, a staggered phase (π/n) clears with n = 2
        hasil = g.sapu_fase(0.17, 0.09, 0.09, 2, langkah_fase=36, langkah_theta=360)
        self.assertLess(min(d for _, d in hasil), 0.002)
        self.assertGreater(max(d for _, d in hasil), 0.05)

    def test_jarak_ujung_masukan_tidak_sah(self):
        with self.assertRaises(ValueError):
            g.jarak_ujung_min_m(0.2, 0.09, 0.09, 0, 0.0)
        with self.assertRaises(ValueError):
            g.jarak_ujung_min_m(0.2, 0.09, 0.09, True, 0.0)
        with self.assertRaises(ValueError):
            g.jarak_ujung_min_m(0.2, 0.09, 0.09, 1, float("nan"))
        with self.assertRaises(ValueError):
            g.sapu_fase(0.2, 0.09, 0.09, 1, langkah_fase=0)


class TestSegmenHeliks(unittest.TestCase):
    """F5: a flat segment cannot follow a helix. R = 0.05 m, lead 0.24 m (synthetic)."""
    R, L = 0.05, 0.24

    def asimtot(self, phi):
        # small-angle closed form (hand derivation): R·c·h³ / (9√3 · √(R²+c²)), c = L/2π, h = φ/2
        c, h = self.L / (2 * math.pi), phi / 2
        return self.R * c * h ** 3 / (9 * math.sqrt(3) * math.hypot(self.R, c))

    def brute(self, phi, n=20001):
        # independent oracle: 3D points of the helix; the plane normal comes from a cross product of the three points
        # (two ends and middle), not from the module's normal formula (round 9, F5)
        c, h = self.L / (2 * math.pi), phi / 2

        def punkt(t):
            return (self.R * math.cos(t), self.R * math.sin(t), c * t)

        p0, p1, p2 = punkt(0.0), punkt(h), punkt(-h)
        u = [a - b for a, b in zip(p1, p0)]
        v = [a - b for a, b in zip(p2, p0)]
        nrm = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        nn = math.sqrt(sum(x * x for x in nrm))
        return max(abs(sum(nx * (q - o) for nx, q, o in zip(nrm, punkt(t), p0))) / nn
                   for t in (-h + 2 * h * i / (n - 1) for i in range(n)))

    def test_cocok_asimtot_sudut_kecil(self):
        phi = math.radians(6)
        self.assertAlmostEqual(g.simpangan_bidang_heliks_m(self.R, self.L, phi) / self.asimtot(phi), 1.0, delta=0.005)

    def test_cocok_penghitungan_brute_force(self):
        for deg in (6, 30, 60, 120, 170):
            phi = math.radians(deg)
            self.assertAlmostEqual(g.simpangan_bidang_heliks_m(self.R, self.L, phi) / self.brute(phi), 1.0, delta=1e-5)

    def test_tumbuh_dengan_pangkat_tiga_bukan_dua(self):
        # metamorphic: halving the arc angle divides the gap by ~8 (φ³), not ~4 (φ²)
        for deg in (12, 6):
            phi = math.radians(deg)
            rasio = g.simpangan_bidang_heliks_m(self.R, self.L, phi / 2) / g.simpangan_bidang_heliks_m(self.R, self.L, phi)
            self.assertAlmostEqual(rasio, 1 / 8, delta=0.005)

    def test_kisar_nol_tanpa_simpangan(self):
        # a flat ring (lead -> 0) has no out-of-plane gap: the gap is linear in the lead and vanishes with it
        phi = math.radians(60)
        kecil = g.simpangan_bidang_heliks_m(self.R, 1e-9, phi)
        self.assertLess(kecil, 1e-11)
        self.assertAlmostEqual(g.simpangan_bidang_heliks_m(self.R, 0.5e-9, phi) / kecil, 0.5, places=6)

    def test_skala_linear_dengan_ukuran(self):
        # metamorphic: scaling radius and lead by k scales the gap by k
        phi = math.radians(40)
        self.assertAlmostEqual(g.simpangan_bidang_heliks_m(3 * self.R, 3 * self.L, phi),
                               3 * g.simpangan_bidang_heliks_m(self.R, self.L, phi), places=12)

    def test_cincin_tegak_sumbu_linear(self):
        # lead 0.24 m over a quarter turn rises 0.06 m; doubling the angle doubles the rise
        self.assertAlmostEqual(g.simpangan_tegak_sumbu_m(0.24, math.pi / 2), 0.06, places=12)
        self.assertAlmostEqual(g.simpangan_tegak_sumbu_m(0.24, math.pi), 2 * g.simpangan_tegak_sumbu_m(0.24, math.pi / 2),
                               places=12)

    def test_sagitta_tangan_dan_kuadrat(self):
        # R(1 - cos(φ/2)): φ = π -> R; φ = 60° -> 0.05·(1 - cos30°) = 0.05·0.1339746 = 0.00669873
        self.assertAlmostEqual(g.sagitta_busur_m(0.05, math.pi), 0.05, places=12)
        self.assertAlmostEqual(g.sagitta_busur_m(0.05, math.radians(60)), 0.00669873, places=8)
        phi = math.radians(10)
        self.assertAlmostEqual(g.sagitta_busur_m(0.05, phi / 2) / g.sagitta_busur_m(0.05, phi), 0.25, delta=0.002)

    def test_urutan_bidang_tiga_titik_lebih_kecil(self):
        phi = math.radians(20)
        self.assertLess(g.simpangan_bidang_heliks_m(self.R, self.L, phi), g.sagitta_busur_m(self.R, phi))
        self.assertLess(g.sagitta_busur_m(self.R, phi), g.simpangan_tegak_sumbu_m(self.L, phi))

    def test_domain(self):
        for phi in (0, -0.1, math.pi + 0.01, float("nan")):
            with self.assertRaises(ValueError):
                g.simpangan_bidang_heliks_m(self.R, self.L, phi)
        with self.assertRaises(ValueError):
            g.sagitta_busur_m(self.R, 4.0)


class TestSikatDanJalur(unittest.TestCase):
    """F7 brush height over a size range, F9 inlet width. Synthetic (round 9: generic sizes): roll radius 0.025,
    centre distance 0.06, product diameter 0.05..0.07."""
    RP, A = 0.025, 0.06

    def test_tinggi_puncak_tangan(self):
        # D = 0.05: r = 0.025, R = 0.05, h = √(0.0025 - 0.0009) = 0.04, top = 0.065
        self.assertAlmostEqual(g.tinggi_puncak_di_jepit_m(0.05, self.RP, self.A), 0.065, places=12)
        # D = 0.07: r = 0.035, R = 0.06, h = √(0.0036 - 0.0009) = √0.0027 = 0.0519615, top = 0.0869615
        self.assertAlmostEqual(g.tinggi_puncak_di_jepit_m(0.07, self.RP, self.A), 0.0869615, places=7)

    def test_produk_jatuh_di_celah(self):
        with self.assertRaises(ValueError):
            g.tinggi_puncak_di_jepit_m(0.005, self.RP, self.A)     # R = 0.0275 < a/2 = 0.03

    def test_puncak_naik_dengan_diameter(self):
        tinggi = [g.tinggi_puncak_di_jepit_m(0.05 + 0.005 * i, self.RP, self.A) for i in range(20)]
        self.assertEqual(tinggi, sorted(tinggi))

    def test_jalan_setel(self):
        # spread = 0.0869615 - 0.065 = 0.0219615
        butuh = g.cek_tinggi_sikat(0.05, 0.07, self.RP, self.A, 0.02)
        self.assertAlmostEqual(butuh["sebaran_m"], 0.0219615, places=7)
        self.assertTrue(butuh["perlu_setel"])
        self.assertAlmostEqual(butuh["jalan_setel_m"], 0.0019615, places=7)
        cukup = g.cek_tinggi_sikat(0.05, 0.07, self.RP, self.A, 0.03)   # bristles flex 30 mm: fixed height is enough
        self.assertFalse(cukup["perlu_setel"])
        self.assertEqual(cukup["jalan_setel_m"], 0.0)

    def test_satu_ukuran_tidak_perlu_setel(self):
        # metamorphic: a range of one size has zero spread, and travel falls one-for-one as the allowance grows
        self.assertEqual(g.cek_tinggi_sikat(0.06, 0.06, self.RP, self.A, 0.01)["sebaran_m"], 0.0)
        a = g.cek_tinggi_sikat(0.05, 0.07, self.RP, self.A, 0.005)["jalan_setel_m"]
        b = g.cek_tinggi_sikat(0.05, 0.07, self.RP, self.A, 0.015)["jalan_setel_m"]
        self.assertAlmostEqual(a - b, 0.01, places=12)

    def test_sikat_domain(self):
        with self.assertRaises(ValueError):
            g.cek_tinggi_sikat(0.07, 0.05, self.RP, self.A, 0.02)
        with self.assertRaises(ValueError):
            g.cek_tinggi_sikat(0.05, 0.07, self.RP, self.A, 0)

    def test_lebar_jalur_tangan(self):
        # D 0.05..0.07: a pair needs 0.10; the biggest needs 0.07
        self.assertEqual(g.cek_lebar_jalur(0.09, 0.05, 0.07), {"pasangan_sisi_ke_sisi": False, "muat_terbesar": True, "lolos": True})
        self.assertFalse(g.cek_lebar_jalur(0.11, 0.05, 0.07)["lolos"])        # a pair fits
        self.assertFalse(g.cek_lebar_jalur(0.06, 0.05, 0.07)["lolos"])        # biggest does not fit
        self.assertTrue(g.cek_lebar_jalur(0.10, 0.05, 0.07)["pasangan_sisi_ke_sisi"])   # boundary counts as a pair

    def test_lebar_jalur_selang_lolos(self):
        # property: the passing widths form the interval [D_max, 2·D_min)
        lolos = [i for i in range(30, 150) if g.cek_lebar_jalur(i / 1000, 0.05, 0.07)["lolos"]]
        self.assertEqual((min(lolos), max(lolos)), (70, 99))
        self.assertEqual(lolos, list(range(70, 100)))
        # a range with D_max >= 2·D_min never passes (needs grading or a single-file guide)
        self.assertFalse(any(g.cek_lebar_jalur(i / 1000, 0.05, 0.10)["lolos"] for i in range(30, 200)))

    def test_lebar_jalur_domain(self):
        with self.assertRaises(ValueError):
            g.cek_lebar_jalur(0.09, 0.07, 0.05)
        with self.assertRaises(ValueError):
            g.cek_lebar_jalur(0, 0.05, 0.07)


class TestPasanganRodaGigi(unittest.TestCase):
    """F4: two equal gears that only counter-rotate two equal rolls."""

    # SINTETIS: invented catalogue in millimetres for this test.
    MODUL_MM = (2.1875, 6.25, 3.5, 4.375, 2.75)

    def test_pilih_pasangan_wajib_deret_modul(self):
        with self.assertRaisesRegex(ValueError, "modul_mm"):
            transmisi.pilih_pasangan_sama(87.5, 0.5)

    def test_pilih_pasangan_menolak_modul_tidak_valid(self):
        for modul in (0.0, -2.75, math.inf, math.nan, True, "2.75"):
            with self.subTest(modul=modul), self.assertRaisesRegex(ValueError, "modul_mm"):
                transmisi.pilih_pasangan_sama(87.5, 0.5, modul_mm=[modul])

    def test_jarak_sumbu_dan_longgar_tangan(self):
        self.assertEqual(transmisi.jarak_sumbu_pasangan_sama_mm(2.75, 40), 110.0)
        r = transmisi.cek_pasangan_sama(110.5, 2.75, 40)
        self.assertAlmostEqual(r["longgar_mm"], 0.5, places=9)
        self.assertTrue(r["lolos"])
        self.assertFalse(r["longgar_nol"])
        self.assertAlmostEqual(r["kelonggaran_tangensial_mm"], 2 * 0.5 * math.tan(math.radians(20)), places=9)
        self.assertEqual(r["diameter_luar_mm"], 115.5)  # 2.75·(40+2)

    def test_longgar_negatif_ditolak_dan_nol_ditandai(self):
        r = transmisi.cek_pasangan_sama(109.0, 2.75, 40)
        self.assertFalse(r["lolos"])
        self.assertAlmostEqual(r["longgar_mm"], -1.0, places=9)
        self.assertEqual(r["kelonggaran_tangensial_mm"], 0.0)
        nol = transmisi.cek_pasangan_sama(110.0, 2.75, 40)
        self.assertTrue(nol["lolos"])
        self.assertTrue(nol["longgar_nol"])

    def test_pilih_pasangan_urutan_tangan(self):
        # Three exact fits. m=6.25 would require z=14, and m=2.75 leaves 2.25 mm slack.
        hasil = transmisi.pilih_pasangan_sama(87.5, 0.5, modul_mm=list(self.MODUL_MM))
        self.assertEqual(hasil, [(4.375, 20, 0.0), (3.5, 25, 0.0), (2.1875, 40, 0.0)])

    def test_pilih_pasangan_longgar_tidak_pernah_negatif(self):
        # property: over a sweep of centre distances every candidate has 0 <= slack <= max, m·z <= a, z >= 17
        a = 50.0
        while a < 400:
            for m, z, longgar in transmisi.pilih_pasangan_sama(a, 1.5, modul_mm=self.MODUL_MM):
                self.assertGreaterEqual(longgar, 0.0)
                self.assertLessEqual(longgar, 1.5 + 1e-9)
                self.assertLessEqual(m * z, a + 1e-9)
                self.assertGreaterEqual(z, 17)
            a += 0.37

    def test_pilih_pasangan_cocok_dengan_cek(self):
        for m, z, longgar in transmisi.pilih_pasangan_sama(173.5, 2.0, modul_mm=self.MODUL_MM):
            self.assertAlmostEqual(transmisi.cek_pasangan_sama(173.5, m, z)["longgar_mm"], longgar, places=9)

    def test_tumpang_selubung(self):
        # The tip circle is 115.5 mm. Neighbours 110 mm apart overlap, and 117 mm apart clear it.
        self.assertAlmostEqual(transmisi.tumpang_selubung_gigi_mm(110.0, 2.75, 40), 5.5, places=9)
        self.assertAlmostEqual(transmisi.tumpang_selubung_gigi_mm(117.0, 2.75, 40), -1.5, places=9)

    def test_domain(self):
        for pemanggil in (lambda: transmisi.jarak_sumbu_pasangan_sama_mm(0, 40),
                          lambda: transmisi.jarak_sumbu_pasangan_sama_mm(2.75, 0),
                          lambda: transmisi.jarak_sumbu_pasangan_sama_mm(2.75, True),
                          lambda: transmisi.cek_pasangan_sama(110, 2.75, 40, sudut_tekan_deg=60),
                          lambda: transmisi.pilih_pasangan_sama(87.5, -1, modul_mm=self.MODUL_MM),
                          lambda: transmisi.tumpang_selubung_gigi_mm(0, 2.75, 40)):
            with self.assertRaises(ValueError):
                pemanggil()


class TestUlirMur(unittest.TestCase):
    """F6: nut thread hand from the shaft direction seen from the nut end."""
    CCW, CW = "berlawanan-jarum-jam", "searah-jarum-jam"

    def test_aturan_dasar(self):
        self.assertEqual(transmisi.ulir_mur_pisau(self.CCW)["ulir"], "kanan")
        self.assertEqual(transmisi.ulir_mur_pisau(self.CW)["ulir"], "kiri")
        self.assertFalse(transmisi.ulir_mur_pisau(self.CCW)["perlu_kunci_mekanis"])

    def test_rem_wajib_kunci_mekanis(self):
        for arah in (self.CCW, self.CW):
            self.assertTrue(transmisi.ulir_mur_pisau(arah, ada_rem_motor=True)["perlu_kunci_mekanis"])

    def test_simetri_cermin(self):
        # metamorphic: the opposite direction gives the opposite hand; seen from the other end it flips too
        for arah in (self.CCW, self.CW):
            lawan = transmisi.arah_dilihat_dari_sisi_lain(arah)
            self.assertNotEqual(transmisi.ulir_mur_pisau(arah)["ulir"], transmisi.ulir_mur_pisau(lawan)["ulir"])
            self.assertEqual(transmisi.arah_dilihat_dari_sisi_lain(lawan), arah)

    def test_oracle_luar_gerinda_duduk(self):
        # Bench-grinder convention: right wheel right-hand thread, left wheel left-hand, wheel tops moving toward
        # the operator. Derived here from vectors (v = ω × r), independent of the rule in the module.
        # x = operator's right, y = away from the operator, z = up; top of a wheel at r = (0, 0, 1) must move to -y.
        r = (0.0, 0.0, 1.0)
        omega = (1.0, 0.0, 0.0)                      # solves ω × r = (0, -1, 0): (ωy·1, -ωx·1, 0)
        v = (omega[1] * r[2] - omega[2] * r[1], omega[2] * r[0] - omega[0] * r[2], omega[0] * r[1] - omega[1] * r[0])
        self.assertEqual(v, (0.0, -1.0, 0.0))

        def dilihat(arah_ke_pengamat):
            dot = sum(o * p for o, p in zip(omega, arah_ke_pengamat))
            return self.CCW if dot > 0 else self.CW   # positive rotation about an axis pointing at the viewer looks counter-clockwise

        self.assertEqual(transmisi.ulir_mur_pisau(dilihat((1.0, 0.0, 0.0)))["ulir"], "kanan")    # right wheel, nut end at +x
        self.assertEqual(transmisi.ulir_mur_pisau(dilihat((-1.0, 0.0, 0.0)))["ulir"], "kiri")    # left wheel, nut end at -x

    def test_arah_tidak_dikenal(self):
        with self.assertRaises(ValueError):
            transmisi.ulir_mur_pisau("kanan")
        with self.assertRaises(ValueError):
            transmisi.arah_dilihat_dari_sisi_lain("cw")


class TestPenggerakDanListrik(unittest.TestCase):
    """F13: gearbox loading and single-phase staggered starts."""

    def test_torsi_keluar_reduktor_tangan(self):
        # T_motor = 0.75·60000/(2π·1400) = 45000/8796.46 = 5.11569 N·m; ×10×0.9 = 46.0412 N·m
        self.assertAlmostEqual(mekanik.torsi_keluar_reduktor_nm(0.75, 1400, 10, 0.9), 46.0412, places=3)

    def test_torsi_keluar_skala(self):
        # metamorphic: linear in power, ratio and efficiency; inverse in motor speed
        dasar = mekanik.torsi_keluar_reduktor_nm(0.75, 1400, 10, 0.9)
        self.assertAlmostEqual(mekanik.torsi_keluar_reduktor_nm(1.5, 1400, 10, 0.9), 2 * dasar, places=9)
        self.assertAlmostEqual(mekanik.torsi_keluar_reduktor_nm(0.75, 2800, 10, 0.9), dasar / 2, places=9)
        self.assertAlmostEqual(mekanik.torsi_keluar_reduktor_nm(0.75, 1400, 20, 0.9), 2 * dasar, places=9)
        for buruk in ((0, 1400, 10, 0.9), (0.75, 0, 10, 0.9), (0.75, 1400, 0, 0.9), (0.75, 1400, 10, 0), (0.75, 1400, 10, 1.1)):
            with self.assertRaises(ValueError):
                mekanik.torsi_keluar_reduktor_nm(*buruk)

    def test_jumlah_reduktor(self):
        self.assertEqual(mekanik.jumlah_reduktor_min(100, 40), 3)            # 2.5 -> 3
        self.assertEqual(mekanik.jumlah_reduktor_min(80, 40), 2)             # exactly 2, not 3
        self.assertEqual(mekanik.jumlah_reduktor_min(100, 40, 0.8), 4)       # 100/32 = 3.125 -> 4
        self.assertEqual(mekanik.jumlah_reduktor_min(0, 40), 1)

    def test_jumlah_reduktor_properti(self):
        for beban in (1, 39, 40, 41, 79.9, 80, 200):
            for f in (1.0, 0.8, 0.5):
                n = mekanik.jumlah_reduktor_min(beban, 40, f)
                self.assertGreaterEqual(n * 40 * f, beban - 1e-9)
                if n > 1:
                    self.assertLess((n - 1) * 40 * f, beban)

    def test_jumlah_reduktor_domain(self):
        for pemanggil in (lambda: mekanik.jumlah_reduktor_min(-1, 40), lambda: mekanik.jumlah_reduktor_min(1, 0),
                          lambda: mekanik.jumlah_reduktor_min(1, 40, 0), lambda: mekanik.jumlah_reduktor_min(1, 40, 1.2)):
            with self.assertRaises(ValueError):
                pemanggil()

    def test_anggaran_bergiliran_tangan(self):
        # run 10,10,5 start 30,30,15: Σrun 25; worst = 25-10+30 = 45; conservative 25+30 = 55; all at once 75
        r = listrik.anggaran_arus_start_bergiliran_a([10, 10, 5], [30, 30, 15])
        self.assertEqual((r["jalan_total_a"], r["puncak_bergiliran_a"], r["batas_konservatif_a"], r["puncak_serentak_a"]),
                         (25, 45, 55, 75))

    def test_anggaran_properti(self):
        # single motor: peak = its start; staggered peak lies between running total and the conservative budget,
        # and never above the all-at-once peak
        self.assertEqual(listrik.anggaran_arus_start_bergiliran_a([7], [21])["puncak_bergiliran_a"], 21)
        for jalan, start in (([5, 8, 3], [15, 40, 9]), ([4, 4], [4, 4]), ([6, 2, 2, 9], [20, 8, 6, 18])):
            r = listrik.anggaran_arus_start_bergiliran_a(jalan, start)
            self.assertGreaterEqual(r["puncak_bergiliran_a"], r["jalan_total_a"])
            self.assertLessEqual(r["puncak_bergiliran_a"], r["batas_konservatif_a"])
            self.assertLessEqual(r["puncak_bergiliran_a"], r["puncak_serentak_a"])

    def test_anggaran_domain(self):
        for jalan, start in (([], []), ([1, 2], [3]), ([5], [3]), ([-1], [2]), ([1], [float("nan")])):
            with self.assertRaises(ValueError):
                listrik.anggaran_arus_start_bergiliran_a(jalan, start)


TGL = date(2026, 12, 10)
POTONG = {"kode": "AS-01", "nama": "As penggerak", "spesifikasi": "baja S45C bulat, potong sesuai lembar bubut", "qty": 0.66,
          "satuan": "m", "jenis": "potong", "material": "S45C"}
JASA = {"kode": "JS-01", "nama": "Potong laser plat", "spesifikasi": "plat 3 mm sesuai lembar potong", "qty": 6,
        "satuan": "lembar", "jenis": "jasa", "harga": {"nilai": 85000, "tanggal": "2026-12-05", "status": "asumsi"}}


class TestPengadaanJasaDanQty(unittest.TestCase):
    """F14: service line type, fractional quantities with a measuring unit, price status by source."""

    def tulis(self, isi):
        f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        f.write(isi)
        f.close()
        self.addCleanup(os.remove, f.name)
        return f.name

    def test_jasa_sah_tanpa_sumber_dan_material(self):
        self.assertEqual(pengadaan.cek_bom([JASA], TGL), [])
        self.assertIsNone(pengadaan.kelas_ketersediaan(JASA))
        self.assertEqual(pengadaan.ringkas([JASA]), {"A": 0, "B": 0, "C": 0})

    def test_jasa_tetap_butuh_harga_dan_spesifikasi(self):
        tanpa_harga = {k: v for k, v in JASA.items() if k != "harga"}
        self.assertTrue(any("harga" in m for m in pengadaan.cek_bom([tanpa_harga], TGL)))
        self.assertTrue(any("kabur" in m for m in pengadaan.cek_bom([{**JASA, "spesifikasi": "sejenis"}], TGL)))
        basi = {**JASA, "harga": {**JASA["harga"], "tanggal": "2026-06-01"}}
        self.assertTrue(any("berumur" in m for m in pengadaan.cek_bom([basi], TGL)))

    def test_qty_pecahan_untuk_satuan_ukur(self):
        self.assertEqual(pengadaan.cek_bom([POTONG], TGL), [])
        self.assertEqual(pengadaan.cek_bom([{**POTONG, "qty": 23.1, "satuan": "kg"}], TGL), [])

    def test_qty_pecahan_untuk_satuan_buah_ditolak(self):
        for satuan in ("pcs", "set", "buah"):
            self.assertTrue(any("qty" in m for m in pengadaan.cek_bom([{**POTONG, "qty": 0.66, "satuan": satuan}], TGL)))
        self.assertTrue(any("qty" in m for m in pengadaan.cek_bom([{**POTONG, "qty": 2.0, "satuan": "pcs"}], TGL)))

    def test_qty_tidak_sah_tetap_ditolak(self):
        for buruk in (0, -1, 0.0, -0.5, float("nan"), float("inf"), True, "2", None):
            self.assertTrue(any("qty" in m for m in pengadaan.cek_bom([{**POTONG, "qty": buruk}], TGL)), buruk)

    def test_qty_bulat_lama_tetap_sah(self):
        self.assertEqual(pengadaan.cek_bom([{**POTONG, "qty": 4, "satuan": "pcs"}], TGL), [])

    def test_kelas_tidak_bergantung_qty(self):
        # metamorphic: scaling the quantity never changes the availability class
        beli = {"kode": "B1", "nama": "Bantalan", "spesifikasi": "UCP205", "qty": 1, "satuan": "m", "jenis": "beli",
                "sumber": ["A", "B", "C"], "harga": {"nilai": 1000, "tanggal": "2026-12-01", "status": "asumsi"},
                "lead_time_hari": 3}
        for q in (1, 2.5, 100, 0.01):
            self.assertEqual(pengadaan.kelas_ketersediaan({**beli, "qty": q}), "A")

    def test_sumber_harga_menentukan_status(self):
        def item(status, sumber):
            return {**JASA, "harga": {**JASA["harga"], "status": status, "sumber_harga": sumber}}
        self.assertEqual(pengadaan.cek_bom([item("asumsi", "listing")], TGL), [])
        self.assertEqual(pengadaan.cek_bom([item("penawaran", "jawaban-tertulis")], TGL), [])
        self.assertEqual(pengadaan.cek_bom([item("faktur", "faktur")], TGL), [])
        self.assertTrue(any("asumsi" in m for m in pengadaan.cek_bom([item("penawaran", "listing")], TGL)))
        self.assertTrue(any("sumber_harga" in m for m in pengadaan.cek_bom([item("asumsi", "katalog")], TGL)))

    def test_listing_banyak_toko_tetap_asumsi(self):
        # metamorphic: no number of listing shops turns the price into a quote
        for n in (1, 3, 9):
            beli = {"kode": "B1", "nama": "Bantalan", "spesifikasi": "UCP205", "qty": 4, "satuan": "pcs", "jenis": "beli",
                    "sumber": [f"Toko {i}" for i in range(n)],
                    "harga": {"nilai": 1000, "tanggal": "2026-12-01", "status": "penawaran", "sumber_harga": "listing"},
                    "lead_time_hari": 3}
            self.assertTrue(any("asumsi" in m for m in pengadaan.cek_bom([beli], TGL)))

    def test_csv_qty_desimal_jasa_dan_sumber_harga(self):
        isi = ("kode,nama,spesifikasi,qty,satuan,jenis,material,harga_nilai,harga_tanggal,harga_status,harga_sumber\n"
               "AS-01,As penggerak,baja S45C bulat sesuai lembar bubut,\"0,66\",m,potong,S45C,,,,\n"
               "JS-01,Potong laser,plat 3 mm sesuai lembar potong,6,lembar,jasa,,85000,2026-12-05,asumsi,listing\n")
        baris = pengadaan.baca_csv(self.tulis(isi))
        self.assertEqual(baris[0]["qty"], 0.66)
        self.assertEqual(baris[1]["harga"]["sumber_harga"], "listing")
        self.assertEqual(pengadaan.cek_bom(baris, TGL), [])
        self.assertIn("harga_sumber", pengadaan.KOLOM_CSV)

    def test_csv_qty_pecahan_pcs_dilaporkan(self):
        isi = "kode,nama,spesifikasi,qty,satuan,jenis,material\nX1,Kaki,hollow 50x50x2 L=720,\"2,5\",pcs,potong,hollow\n"
        baris = pengadaan.baca_csv(self.tulis(isi))
        self.assertTrue(any("qty" in m for m in pengadaan.cek_bom(baris, TGL)))


class TestKriteriaSim(unittest.TestCase):
    """F2: pre-registered pass criteria scored by code."""

    def test_durasi(self):
        self.assertTrue(ks.lulus_durasi(100, 25, 90, 20))
        self.assertFalse(ks.lulus_durasi(80, 25, 90, 20))        # too short
        self.assertFalse(ks.lulus_durasi(100, 15, 90, 20))       # warm-up too short to count
        self.assertFalse(ks.lulus_durasi(20, 20, 10, 10))        # nothing left to score after the warm-up
        with self.assertRaises(ValueError):
            ks.lulus_durasi(float("nan"), 1, 1, 1)

    def test_umpan_campur_harus_menutup_dua_ujung(self):
        self.assertTrue(ks.lulus_umpan_campur([0.05, 0.06, 0.07], 0.05, 0.07, 80, 77))
        self.assertFalse(ks.lulus_umpan_campur([0.055, 0.06, 0.065], 0.05, 0.07, 80, 77))   # no smallest or biggest
        self.assertFalse(ks.lulus_umpan_campur([0.05, 0.06, 0.065], 0.05, 0.07, 80, 77))    # biggest size never fed
        self.assertFalse(ks.lulus_umpan_campur([0.055, 0.06, 0.07], 0.05, 0.07, 80, 77))    # smallest size never fed
        self.assertFalse(ks.lulus_umpan_campur([0.05, 0.07], 0.05, 0.07, 70, 77))            # rate below target
        for buruk in ([], [0.0], [-1.0]):
            with self.assertRaises(ValueError):
                ks.lulus_umpan_campur(buruk, 0.05, 0.07, 80, 77)

    def test_macet_tangan(self):
        # item 0 keeps moving, item 1 moves 4 mm in 3 s (< 20 mm: stuck), item 2 is only seen for 1 s (not enough to judge)
        jejak = [[(0, 0), (1, 50), (2, 100), (3, 150)], [(0, 0), (1, 2), (2, 3), (3, 4)], [(0, 0), (1, 300)]]
        self.assertEqual(ks.hitung_macet(jejak, 20, 3), 1)

    def test_macet_batas_dan_hitung_sekali(self):
        self.assertEqual(ks.hitung_macet([[(0, 0), (3, 20)]], 20, 3), 0)        # exactly X mm is not stuck
        self.assertEqual(ks.hitung_macet([[(0, 0), (3, 19.9)]], 20, 3), 1)
        diam = [(t, 5.0) for t in range(0, 20)]
        self.assertEqual(ks.hitung_macet([diam, diam], 20, 3), 2)               # an item is counted once, not per window

    def test_macet_invarian_skala_dan_geser_waktu(self):
        # metamorphic: scale every position and the threshold by k, shift all times: same count
        jejak = [[(0, 0), (1, 50), (2, 100), (3, 150)], [(0, 0), (1, 2), (2, 3), (3, 4)], [(0, 0), (1, 6), (2, 7), (4, 9)]]
        dasar = ks.hitung_macet(jejak, 20, 3)
        k, geser = 7.5, 100.0
        ubah = [[(t + geser, p * k) for t, p in butir] for butir in jejak]
        self.assertEqual(ks.hitung_macet(ubah, 20 * k, 3), dasar)

    def test_antrean(self):
        # warm-up ends at index 3 (value 6); last value 6.5: grows by 0.5
        antrean = [0, 3, 5, 6, 6, 6.5]
        self.assertTrue(ks.antrean_tumbuh(antrean, 3, 0.0))
        self.assertFalse(ks.antrean_tumbuh(antrean, 3, 1.0))
        self.assertTrue(ks.antrean_tumbuh([0, 1, 2, 3, 4, 5], 2, 1.0))
        for pemanggil in (lambda: ks.antrean_tumbuh([], 0), lambda: ks.antrean_tumbuh([1, 2], 2), lambda: ks.antrean_tumbuh([1, 2], 0, -1)):
            with self.assertRaises(ValueError):
                pemanggil()

    def test_laju_keluar(self):
        self.assertTrue(ks.lulus_laju_keluar(76.1, 80))        # 95 % of 80 = 76
        self.assertFalse(ks.lulus_laju_keluar(75.9, 80))
        self.assertTrue(ks.lulus_laju_keluar(40, 80, rasio=0.5))
        for buruk in ((1, 0), (-1, 80), (float("nan"), 80)):
            with self.assertRaises(ValueError):
                ks.lulus_laju_keluar(*buruk)

    def test_selisih_ulang(self):
        self.assertAlmostEqual(ks.selisih_ulang_persen(100, 95), 5.0, places=12)
        self.assertTrue(ks.lulus_ulang(100, 95))
        self.assertFalse(ks.lulus_ulang(100, 94))
        self.assertEqual(ks.selisih_ulang_persen(0, 0), 0.0)

    def test_selisih_ulang_simetri_dan_skala(self):
        # metamorphic: symmetric, and scaling both rates leaves the percentage unchanged
        for a, b in ((100, 95), (3.2, 4.1), (50, 50)):
            self.assertEqual(ks.selisih_ulang_persen(a, b), ks.selisih_ulang_persen(b, a))
            self.assertAlmostEqual(ks.selisih_ulang_persen(a * 13, b * 13), ks.selisih_ulang_persen(a, b), places=9)

    def test_skor(self):
        baik = [{"kode": "S1", "lulus": True}, {"kode": "S2", "lulus": True}]
        self.assertTrue(ks.skor(baik)["lulus_semua"])
        gagal = ks.skor(baik + [{"kode": "S3", "lulus": False}])
        self.assertFalse(gagal["lulus_semua"])
        self.assertEqual(gagal["gagal"], ["S3"])
        hilang = ks.skor(baik + [{"kode": "S4", "lulus": None}, {"kode": "S5"}])      # missing result = failure, not a skip
        self.assertFalse(hilang["lulus_semua"])
        self.assertEqual(hilang["tidak_sah"], ["S4", "S5"])
        self.assertEqual(gagal["label"], "simulasi, belum dikalibrasi")
        with self.assertRaises(ValueError):
            ks.skor([])


if __name__ == "__main__":
    unittest.main()
