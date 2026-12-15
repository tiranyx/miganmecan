"""Round 10: fixes from the independent review of round 9 (X1 same-hand sweep, X2 core check, X3 boundary tests).

Every test is written red first; the numbers come from the reviewer's check (a = 0.17 m, tip radius R = 0.09 m,
lead 0.24 m, envelopes overlapping by 10 mm)."""
import math
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, ROOT)

from miganmecan import geometri_rol as g  # noqa: E402
from miganmecan import kriteria_sim as ks  # noqa: E402

A, R, LEAD = 0.17, 0.09, 0.24


class TestSearahTidakBergantungFase(unittest.TestCase):
    """X1: for same-hand helices every relative phase occurs along the axis, so the result cannot depend on φ0."""

    FASE = (0.0, math.pi / 48, 0.1, 1.0, math.pi / 2, math.pi, 5.0)

    def test_selubung_tumpang_tabrak_untuk_fase_apa_pun(self):
        # envelopes overlap by 10 mm: some section has tips that meet. Old grid (96 sections) gave 5.6 mm at π/48.
        for n in (1, 2, 4):
            for fase in self.FASE:
                d = g.jarak_ujung_min_sepanjang_sumbu_m(A, R, R, n, fase, LEAD, "searah")
                self.assertLessEqual(d, 0.001, (n, fase, d))

    def test_selubung_terpisah_cocok_bentuk_tertutup(self):
        # circles of the tip envelopes do not touch: nearest points are a − R_a − R_b apart, for any phase and tooth count
        for n in (1, 3, 4):
            for fase in self.FASE:
                d = g.jarak_ujung_min_sepanjang_sumbu_m(0.2, R, R, n, fase, LEAD, "searah")
                self.assertAlmostEqual(d, 0.02, places=12, msg=(n, fase))
        self.assertAlmostEqual(g.jarak_ujung_min_sepanjang_sumbu_m(0.2, 0.09, 0.06, 2, 0.7, LEAD, "searah"), 0.05, places=12)

    def test_selubung_bersarang(self):
        # roll B's envelope lies inside A's: nearest tips are |R_a − R_b| − a apart
        d = g.jarak_ujung_min_sepanjang_sumbu_m(0.02, 0.09, 0.03, 1, 1.0, LEAD, "searah")
        self.assertAlmostEqual(d, 0.04, places=12)

    def test_tidak_lebih_besar_dari_sapuan_fase_halus(self):
        # the along-axis value is a lower bound of a fine phase sweep (grid error only goes one way)
        for a, ra, rb in ((0.2, 0.09, 0.09), (0.17, 0.09, 0.09), (0.19, 0.09, 0.08)):
            halus = min(d for _, d in g.sapu_fase(a, ra, rb, 1, langkah_fase=360, langkah_theta=720))
            self.assertLessEqual(g.jarak_ujung_min_sepanjang_sumbu_m(a, ra, rb, 1, 0.3, LEAD, "searah"), halus + 1e-12)

    def test_ulir_lain_tetap_satu_penampang(self):
        for ulir, kisar in (("berlawanan", LEAD), ("lurus", None)):
            self.assertAlmostEqual(g.jarak_ujung_min_sepanjang_sumbu_m(A, R, R, 1, math.pi, kisar, ulir), 0.17, places=12)
            self.assertAlmostEqual(g.jarak_ujung_min_sepanjang_sumbu_m(0.2, R, R, 2, 0.4, kisar, ulir),
                                   g.jarak_ujung_min_m(0.2, R, R, 2, 0.4, langkah_theta=180), places=12)


def jarak_replika(a, r, n, fase, langkah):
    """Independent replica of the tip-distance sampling used by `jarak_ujung_min_m` (same θ grid over one tooth pitch),
    written out here so a wrong radius changes the result even where the closed form does not depend on R."""
    terkecil = math.inf
    for i in range(langkah):
        th = 2 * math.pi * i / (langkah * n)
        for k in range(n):
            pa = (r * math.cos(th + 2 * math.pi * k / n), r * math.sin(th + 2 * math.pi * k / n))
            for m in range(n):
                sb = math.pi - (th + fase + 2 * math.pi * m / n)
                terkecil = min(terkecil, math.dist(pa, (a + r * math.cos(sb), r * math.sin(sb))))
    return terkecil


class TestKopelFaseTetapX2(unittest.TestCase):
    """X2: a passing tip distance says nothing about a tip entering the other roll's core (root cylinder)."""

    KW = dict(ulir="lurus", jumlah_gigi=1, fase_dibangun_rad=math.pi)

    def test_kasus_peninjau_tidak_boleh_lolos(self):
        # a = 0.17, D = 0.18 (R = 0.09), phase π: tip distance 0.17 passes, but a root of 0.17 m (R 0.085) leaves
        # 0.17 − 0.09 − 0.085 = −0.005 m: the tip is inside the core
        tanpa = g.cek_rol_terpisah(0.17, 0.18, 0.003, False, **self.KW)
        self.assertIsNone(tanpa["lolos"])
        self.assertFalse(tanpa["inti_dicek"])
        self.assertIn("inti", tanpa["alasan"])
        self.assertAlmostEqual(tanpa["jarak_ujung_m"], 0.17, places=9)
        self.assertFalse(tanpa["perlu_sapu_fase"])
        dalam_inti = g.cek_rol_terpisah(0.17, 0.18, 0.003, False, diameter_akar_m=0.17, **self.KW)
        self.assertIs(dalam_inti["lolos"], False)
        self.assertTrue(dalam_inti["inti_dicek"])
        self.assertIn("inti", dalam_inti["alasan"])

    def test_akar_cukup_kecil_lolos(self):
        # 0.09 + 0.075 + 0.003 = 0.168 <= 0.17
        r = g.cek_rol_terpisah(0.17, 0.18, 0.003, False, diameter_akar_m=0.15, **self.KW)
        self.assertIs(r["lolos"], True)
        self.assertTrue(r["inti_dicek"])

    def test_batas_inti_tepat(self):
        # binary-exact numbers: R = 0.125, R_root = 0.0625, celah = 0.0625 → a = 0.25 is exactly the limit
        kw = dict(ulir="lurus", jumlah_gigi=1, fase_dibangun_rad=math.pi, diameter_akar_m=0.125)
        self.assertIs(g.cek_rol_terpisah(0.25, 0.25, 0.0625, False, **kw)["lolos"], True)
        self.assertIs(g.cek_rol_terpisah(0.25 - 2 ** -20, 0.25, 0.0625, False, **kw)["lolos"], False)

    def test_gagal_ujung_tetap_false_tanpa_akar(self):
        # phase 0: tips meet; a definite failure must not turn into None just because the root is unknown
        r = g.cek_rol_terpisah(A, 2 * R, 0.003, False, ulir="lurus", jumlah_gigi=1, fase_dibangun_rad=0.0)
        self.assertIs(r["lolos"], False)

    def test_akar_tidak_sah(self):
        for buruk in (0, -0.01, 0.18, 0.2, float("nan"), True):
            with self.assertRaises(ValueError, msg=buruk):
                g.cek_rol_terpisah(0.17, 0.18, 0.003, False, diameter_akar_m=buruk, **self.KW)

    def test_jalur_lain_tidak_berubah_oleh_akar(self):
        # roots do not matter when the envelopes clear, with separate motors, or with same-hand helices
        self.assertIs(g.cek_rol_terpisah(0.23, 0.21, 0.01, False, diameter_akar_m=0.1, **self.KW)["lolos"], True)
        self.assertIs(g.cek_rol_terpisah(A, 2 * R, 0.003, True, diameter_akar_m=0.05, **self.KW)["lolos"], False)
        self.assertIs(g.cek_rol_terpisah(A, 2 * R, 0.003, False, ulir="searah", jumlah_gigi=1, fase_dibangun_rad=math.pi,
                                         diameter_akar_m=0.05)["lolos"], False)


class TestJalurJarakGerbangX3(unittest.TestCase):
    """X3: the only new calculation path of the B1 gate (tip distance at the built phase) tested away from φ = 0 and φ = π."""

    def test_fase_antara_bentuk_tertutup(self):
        # equal radii, overlapping envelopes: the nearest tips are a·|sin(φ'/2)| apart, φ' the smallest effective phase
        # over tooth pairs (φ + 2π(m − k)/n). n = 2, φ = π/2: φ' = π/2 or 3π/2, so d = a·sin(π/4)
        r = g.cek_rol_terpisah(0.17, 0.18, 0.003, False, ulir="lurus", jumlah_gigi=2, fase_dibangun_rad=math.pi / 2,
                               diameter_akar_m=0.05)
        self.assertAlmostEqual(r["jarak_ujung_m"], 0.17 * math.sin(math.pi / 4), places=5)
        # n = 1, φ = 0.5: d = a·sin(φ/2)
        r = g.cek_rol_terpisah(0.17, 0.18, 0.003, False, ulir="lurus", jumlah_gigi=1, fase_dibangun_rad=0.5,
                               diameter_akar_m=0.05)
        self.assertAlmostEqual(r["jarak_ujung_m"], 0.17 * math.sin(0.25), places=5)

    def test_jari_selubung_setengah_diameter(self):
        # the closed form does not depend on R here, so compare with an independent replica of the θ sampling:
        # the tip radius must be D/2
        for n, fase in ((1, 0.5), (2, math.pi / 2), (3, 1.0)):
            r = g.cek_rol_terpisah(0.17, 0.18, 0.003, False, ulir="lurus", jumlah_gigi=n, fase_dibangun_rad=fase,
                                   diameter_akar_m=0.05)
            self.assertAlmostEqual(r["jarak_ujung_m"], jarak_replika(0.17, 0.09, n, fase, 720), places=11, msg=(n, fase))

    def test_jarak_tepat_celah_min(self):
        d = g.cek_rol_terpisah(0.17, 0.18, 0.003, False, ulir="lurus", jumlah_gigi=1, fase_dibangun_rad=0.5,
                               diameter_akar_m=0.05)["jarak_ujung_m"]
        kw = dict(ulir="lurus", jumlah_gigi=1, fase_dibangun_rad=0.5, diameter_akar_m=0.05)
        # tip distance = clearance still passes the TIP check (the failure, if any, comes from a later check);
        # a hair above it fails the tip check itself
        self.assertNotIn("jarak ujung pada fase", g.cek_rol_terpisah(0.17, 0.18, d, False, **kw)["alasan"])
        self.assertIn("jarak ujung pada fase", g.cek_rol_terpisah(0.17, 0.18, d + 1e-9, False, **kw)["alasan"])


class TestMacetKeluarBatasX3(unittest.TestCase):
    def test_posisi_tepat_di_batas_keluar(self):
        # the item sits exactly at the exit position: it has left (>=), so the resting points after it are not a jam
        jejak = [(0, 0), (1, 500), (2, 500), (3, 500), (4, 500)]
        self.assertEqual(ks.hitung_macet([jejak], 20, 3, posisi_keluar_mm=500), 0)
        self.assertEqual(ks.hitung_macet([jejak], 20, 3, posisi_keluar_mm=500.5), 1)     # not yet out: it rests inside

    def test_titik_keluar_ikut_jejak(self):
        # a crawling item completes its 3 s window only with the exit point itself: the trace is cut AFTER that point
        merayap = [(0, 499.0), (1, 499.5), (2, 499.9), (3, 500.0), (4, 900.0)]
        self.assertEqual(ks.hitung_macet([merayap], 20, 3, posisi_keluar_mm=500), 1)


class TestAntreanUjungJendelaX3(unittest.TestCase):
    def test_jendela_tidak_boleh_tumpang_di_akhir(self):
        # 6 points, warm-up index 3: only 2 points follow it, so a window of 3 would reuse warm-up points at the end
        antrean = [1, 2, 3, 4, 5, 6]
        for jendela in (3, 4):
            with self.assertRaises(ValueError):
                ks.antrean_tumbuh(antrean, 3, jendela=jendela)
        self.assertTrue(ks.antrean_tumbuh(antrean, 3, jendela=2))
        self.assertTrue(ks.antrean_tumbuh(antrean, 2, jendela=3))                # 3 points before, 3 after: fits


def segmen_jarak(p, q, r, s):
    """Independent segment-to-segment distance in 2D (0 when they cross), for the tooth oracle below."""
    def sil(a, b):
        return a[0] * b[1] - a[1] * b[0]

    def kurang(a, b):
        return (a[0] - b[0], a[1] - b[1])

    d1, d2 = kurang(q, p), kurang(s, r)
    if sil(d1, kurang(r, p)) * sil(d1, kurang(s, p)) < 0 and sil(d2, kurang(p, r)) * sil(d2, kurang(q, r)) < 0:
        return 0.0

    def titik_ke_segmen(t, a, b):
        ab = kurang(b, a)
        u = max(0.0, min(1.0, ((t[0] - a[0]) * ab[0] + (t[1] - a[1]) * ab[1]) / (ab[0] ** 2 + ab[1] ** 2)))
        return math.dist(t, (a[0] + u * ab[0], a[1] + u * ab[1]))

    return min(titik_ke_segmen(p, r, s), titik_ke_segmen(q, r, s), titik_ke_segmen(r, p, q), titik_ke_segmen(s, p, q))


def gigi_oracle(a, r_ujung, r_akar, n, fase, langkah=2000):
    """Tooth = radial segment [R_root, R_tip]; smallest distance over one tooth pitch of the coupled rotation, and the
    share of poses in which the teeth cross."""
    terkecil, kena = math.inf, 0
    for i in range(langkah):
        th = 2 * math.pi * i / (langkah * n)
        ada = False
        for k in range(n):
            al = th + 2 * math.pi * k / n
            a1 = (r_akar * math.cos(al), r_akar * math.sin(al))
            a2 = (r_ujung * math.cos(al), r_ujung * math.sin(al))
            for m in range(n):
                be = math.pi - (th + fase + 2 * math.pi * m / n)
                b1 = (a + r_akar * math.cos(be), r_akar * math.sin(be))
                b2 = (a + r_ujung * math.cos(be), r_ujung * math.sin(be))
                d = segmen_jarak(a1, a2, b1, b2)
                terkecil = min(terkecil, d)
                ada = ada or d == 0.0
        kena += ada
    return terkecil, kena / langkah


class TestBadanGigiY1(unittest.TestCase):
    """Y1: a tip distance plus a core check still lets the tooth FLANKS of the two rolls cross each other."""

    PEN = dict(ulir="lurus", jumlah_gigi=8, fase_dibangun_rad=0.0131, diameter_akar_m=0.12)

    def test_kasus_peninjau_gigi_berpotongan(self):
        # oracle: with 8 teeth a tooth of B crosses a tooth of A in about 31 % of the poses
        terkecil, bagian = gigi_oracle(0.17, 0.09, 0.06, 8, 0.0131, langkah=600)
        self.assertEqual(terkecil, 0.0)
        self.assertGreater(bagian, 0.2)
        r = g.cek_rol_terpisah(0.17, 0.18, 0.001, False, **self.PEN)         # was True, tip distance 1.1 mm
        self.assertIs(r["lolos"], False)
        self.assertEqual(r["jarak_gigi_m"], 0.0)
        self.assertIn("gigi", r["alasan"])

    def test_jarak_gigi_tangan(self):
        # n = 1, phase π, tip radius 0.09, root radius 0.06, a = 0.17: the nearest pair is the tip of A against the
        # root end of B on the axis line: a − (R_tip − R_root) = 0.14 m
        self.assertAlmostEqual(g.jarak_gigi_min_m(0.17, 0.09, 0.06, 1, math.pi), 0.14, places=12)
        self.assertAlmostEqual(gigi_oracle(0.17, 0.09, 0.06, 1, math.pi, langkah=1000)[0], 0.14, places=9)

    def test_jarak_gigi_cocok_oracle(self):
        for n, fase in ((2, 0.4), (3, 1.0), (4, 0.2)):
            modul = g.jarak_gigi_min_m(0.17, 0.09, 0.06, n, fase, langkah_theta=720)
            oracle = gigi_oracle(0.17, 0.09, 0.06, n, fase, langkah=720)[0]
            self.assertAlmostEqual(modul, oracle, places=9, msg=(n, fase))

    def test_gerbang_lolos_dengan_jarak_gigi_tangan(self):
        # the hand case passes a clearance below 0.14 − grid error, and fails above it
        kw = dict(ulir="lurus", jumlah_gigi=1, fase_dibangun_rad=math.pi, diameter_akar_m=0.12)
        ok = g.cek_rol_terpisah(0.17, 0.18, 0.01, False, **kw)
        self.assertIs(ok["lolos"], True)
        self.assertAlmostEqual(ok["jarak_gigi_m"], 0.14, places=12)
        self.assertLess(ok["galat_grid_m"], 0.001)
        self.assertIs(g.cek_rol_terpisah(0.17, 0.18, 0.15, False, **kw)["lolos"], False)

    def test_galat_grid_menjaga_sisi_aman(self):
        # n = 8, half-pitch phase: teeth interleave, tooth distance 0.0301 m, tip distance 0.0332 m, core allows 0.05 m.
        # The clearance may not exceed the sampled tooth distance MINUS the grid error bound
        kw = dict(ulir="lurus", jumlah_gigi=8, fase_dibangun_rad=math.pi / 8, diameter_akar_m=0.06)
        ref = g.cek_rol_terpisah(0.17, 0.18, 0.005, False, **kw)
        self.assertIs(ref["lolos"], True)
        self.assertAlmostEqual(ref["galat_grid_m"], 0.18 * math.pi / (8 * 720), places=12)   # (2·R_tip)·π/(n·steps)
        batas = ref["jarak_gigi_m"] - ref["galat_grid_m"]
        self.assertLess(batas, ref["jarak_ujung_m"])                      # the tooth body is the binding check here
        self.assertIs(g.cek_rol_terpisah(0.17, 0.18, batas - 1e-6, False, **kw)["lolos"], True)
        self.assertIs(g.cek_rol_terpisah(0.17, 0.18, batas + 1e-6, False, **kw)["lolos"], False)

    def test_ulir_heliks_tidak_pernah_true(self):
        # opposite-hand helices: the same-section distance is >= the distance normal to the flank, so a pass cannot be
        # certified here (None, check in CAD); a failure of the same-section distance is still a definite False
        kw = dict(jumlah_gigi=1, fase_dibangun_rad=math.pi, diameter_akar_m=0.12)
        r = g.cek_rol_terpisah(0.17, 0.18, 0.003, False, ulir="berlawanan", **kw)
        self.assertIsNone(r["lolos"])
        self.assertIn("CAD", r["alasan"])
        self.assertIs(g.cek_rol_terpisah(0.17, 0.18, 0.15, False, ulir="berlawanan", **kw)["lolos"], False)
        self.assertIs(g.cek_rol_terpisah(0.17, 0.18, 0.001, False, **{**self.PEN, "ulir": "berlawanan"})["lolos"], False)

    def test_jarak_gigi_validasi(self):
        for buruk in (dict(radius_akar_m=0.09), dict(radius_akar_m=0.1), dict(radius_akar_m=0.0),
                      dict(jumlah_gigi=0), dict(fase_rad=float("nan")), dict(langkah_theta=1)):
            kw = dict(jarak_sumbu_m=0.17, radius_ujung_m=0.09, radius_akar_m=0.06, jumlah_gigi=1, fase_rad=1.0)
            kw.update(buruk)
            with self.assertRaises(ValueError, msg=buruk):
                g.jarak_gigi_min_m(**kw)


class TestPenggerakTidakDiketahuiY3(unittest.TestCase):
    KW = dict(ulir="lurus", jumlah_gigi=1, fase_dibangun_rad=math.pi, diameter_akar_m=0.12)

    def test_none_bukan_dikopel(self):
        # unknown drive with overlapping envelopes: not judged (was True, as if coupled)
        r = g.cek_rol_terpisah(0.17, 0.18, 0.003, None, **self.KW)
        self.assertIsNone(r["lolos"])
        self.assertFalse(r["fase_tetap"])
        self.assertIn("penggerak", r["alasan"])
        self.assertIsNone(g.cek_rol_terpisah(0.17, 0.18, 0.003, None)["lolos"])

    def test_selubung_cukup_tetap_lolos_bila_tak_diketahui(self):
        self.assertIs(g.cek_rol_terpisah(0.23, 0.21, 0.01, None)["lolos"], True)

    def test_bukan_bool_ditolak(self):
        for buruk in (1, 0, "ya", 1.0, [], float("nan")):
            with self.assertRaises(ValueError, msg=buruk):
                g.cek_rol_terpisah(0.17, 0.18, 0.003, buruk)


class TestPanjangRolSearah(unittest.TestCase):
    """Length assumption of the same-hand sweep: exact only for a roll of at least lead/(2n)."""

    def test_status_panjang(self):
        for n in (1, 4):
            batas = LEAD / (2 * n)
            tepat = g.jarak_ujung_sumbu_status(A, R, R, n, 1.0, LEAD, "searah", panjang_rol_m=batas)
            pendek = g.jarak_ujung_sumbu_status(A, R, R, n, 1.0, LEAD, "searah", panjang_rol_m=batas * 0.99)
            tak_ada = g.jarak_ujung_sumbu_status(A, R, R, n, 1.0, LEAD, "searah")
            self.assertIs(tepat["batas_bawah"], False)
            self.assertIs(pendek["batas_bawah"], True)
            self.assertIsNone(tak_ada["batas_bawah"])
            for h in (tepat, pendek, tak_ada):
                self.assertEqual(h["jarak_m"], 0.0)                       # overlapping: the closed-form value either way
        # the value is a lower bound: a short roll cannot reach the worst phase, so the true distance is larger
        self.assertEqual(g.jarak_ujung_min_sepanjang_sumbu_m(A, R, R, 1, 1.0, LEAD, "searah", panjang_rol_m=0.01), 0.0)

    def test_ulir_lain_selalu_tepat(self):
        for ulir, kisar in (("lurus", None), ("berlawanan", LEAD)):
            h = g.jarak_ujung_sumbu_status(A, R, R, 1, math.pi, kisar, ulir, panjang_rol_m=0.01)
            self.assertIs(h["batas_bawah"], False)
            self.assertAlmostEqual(h["jarak_m"], 0.17, places=12)

    def test_nilai_cuplikan_tidak_mengaku_tepat_y7(self):
        # straight teeth, tips meet at cos θ = a/(2R) (true minimum 0), but the 180-step θ grid reports 0.86 mm
        h = g.jarak_ujung_sumbu_status(0.17, 0.09, 0.09, 1, 0.0, None, "lurus")
        self.assertGreater(h["jarak_m"], 0.0)                              # the sampled value over-reads
        self.assertAlmostEqual(h["galat_grid_m"], 0.18 * math.pi / 180, places=12)
        self.assertLessEqual(h["jarak_m"] - h["galat_grid_m"], 0.0)       # the true minimum 0 lies within the error bound
        self.assertEqual(h["jarak_aman_m"], 0.0)
        self.assertIs(h["tepat"], False)
        for ulir in ("lurus", "berlawanan"):
            h = g.jarak_ujung_sumbu_status(0.17, 0.09, 0.09, 4, 0.7, LEAD, ulir, langkah_theta=360)
            self.assertAlmostEqual(h["galat_grid_m"], 0.18 * math.pi / (4 * 360), places=12)
            self.assertAlmostEqual(h["jarak_aman_m"], max(0.0, h["jarak_m"] - h["galat_grid_m"]), places=12)
            self.assertIs(h["tepat"], False)

    def test_searah_tepat_hanya_bila_panjang_cukup(self):
        batas = LEAD / 2
        cukup = g.jarak_ujung_sumbu_status(0.2, R, R, 1, 1.0, LEAD, "searah", panjang_rol_m=batas)
        pendek = g.jarak_ujung_sumbu_status(0.2, R, R, 1, 1.0, LEAD, "searah", panjang_rol_m=batas * 0.9)
        tanpa = g.jarak_ujung_sumbu_status(0.2, R, R, 1, 1.0, LEAD, "searah")
        self.assertIs(cukup["tepat"], True)
        self.assertIs(pendek["tepat"], False)
        self.assertIsNone(tanpa["tepat"])
        for h in (cukup, pendek, tanpa):
            self.assertEqual(h["galat_grid_m"], 0.0)
            self.assertEqual(h["jarak_aman_m"], h["jarak_m"])

    def test_panjang_tidak_sah(self):
        for buruk in (0, -0.1, float("nan"), float("inf"), True):
            with self.assertRaises(ValueError, msg=buruk):
                g.jarak_ujung_sumbu_status(A, R, R, 1, 1.0, LEAD, "searah", panjang_rol_m=buruk)


class TestValidasiSearahY4(unittest.TestCase):
    """Y4: input checks on the same-hand path (survivors K1, K2, K9, plus the lead)."""

    def panggil(self, **ubah):
        kw = dict(jarak_sumbu_m=0.2, radius_a_m=0.09, radius_b_m=0.09, jumlah_gigi=1, fase_rad=1.0, kisar_m=LEAD, ulir="searah")
        kw.update(ubah)
        return g.jarak_ujung_min_sepanjang_sumbu_m(**kw)

    def test_masukan_buruk(self):
        for buruk in (dict(jumlah_gigi=0), dict(jumlah_gigi=-1), dict(jumlah_gigi=1.5), dict(jumlah_gigi=True),
                      dict(fase_rad=float("nan")), dict(fase_rad=float("inf")), dict(fase_rad=True), dict(fase_rad="1"),
                      dict(radius_a_m=0), dict(radius_b_m=-0.09), dict(radius_b_m=float("nan")),
                      dict(jarak_sumbu_m=0), dict(jarak_sumbu_m=-0.2), dict(kisar_m=None), dict(kisar_m=0)):
            with self.assertRaises(ValueError, msg=buruk):
                self.panggil(**buruk)


if __name__ == "__main__":
    unittest.main()
