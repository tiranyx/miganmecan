"""Round 9: fixes from the independent review of round 8 (B1, F1-F10, notes).

B1 starts from a red test: two helical rolls, a = 0.05 m, tip radius R = 0.03 m (envelope 0.06 m, in the 0.05–0.07 m
range of round 8), lead 0.08 m, one start, built phase π. (The reviewer's original numbers are kept in test_putaran10.) The oracle below builds the two helices as explicit 3D point sets and compares
points that lie in the same cross-section; it does not use the module's phase formula."""
import math
import os
import sys
import unittest
from datetime import date

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, ROOT)

from miganmecan import geometri_rol as g  # noqa: E402
from miganmecan import kriteria_sim as ks  # noqa: E402
from miganmecan import mekanik, pengadaan, transmisi  # noqa: E402
from miganmecan.nilai import STATUS, Nilai, status_turunan  # noqa: E402

A, R, LEAD = 0.05, 0.03, 0.08      # envelope diameter 0.06 m, overlapping by 10 mm (a < 2R)


def jarak_heliks_3d(a, r, kisar, jumlah_gigi, fase_dibangun, searah, langkah_z=240, langkah_t=180):
    """Independent oracle. Roll A at (0, 0) turns +τ, roll B at (a, 0) turns −τ (counter-rotating, equal speed).
    Tip k of A in the section at height z: angle τ + s_A·2πz/lead + 2πk/n (right hand s = +1).
    Tip m of B: angle (π − φ0) − τ + s_B·2πz/lead + 2πm/n; s_B = −s_A is the mirror image of A (opposite hand),
    s_B = s_A the same hand. φ0 = fase_dibangun is the phase in the section z = 0 at τ = 0.
    Returns the smallest distance between tips that lie in the same section, over one lead and one turn."""
    s_a, s_b = 1, (1 if searah else -1)
    terkecil = math.inf
    for iz in range(langkah_z):
        z = kisar * iz / langkah_z
        for it in range(langkah_t):
            tau = 2 * math.pi * it / langkah_t
            for k in range(jumlah_gigi):
                sa = tau + s_a * 2 * math.pi * z / kisar + 2 * math.pi * k / jumlah_gigi
                pa = (r * math.cos(sa), r * math.sin(sa), z)
                for m in range(jumlah_gigi):
                    sb = (math.pi - fase_dibangun) - tau + s_b * 2 * math.pi * z / kisar + 2 * math.pi * m / jumlah_gigi
                    pb = (a + r * math.cos(sb), r * math.sin(sb), z)
                    terkecil = min(terkecil, math.dist(pa, pb))
    return terkecil


class TestHeliksSearahB1(unittest.TestCase):
    """B1: a coupled pair keeps ONE phase along the axis only with straight teeth or mirror-hand helices."""

    def test_oracle_3d_dua_heliks(self):
        # a for opposite hand, ~0 (collision) for same hand
        self.assertAlmostEqual(jarak_heliks_3d(A, R, LEAD, 1, math.pi, searah=False), A, places=9)
        self.assertLess(jarak_heliks_3d(A, R, LEAD, 1, math.pi, searah=True), 0.001)

    def test_modul_cocok_dengan_oracle_3d(self):
        berlawanan = g.jarak_ujung_min_sepanjang_sumbu_m(A, R, R, 1, math.pi, LEAD, "berlawanan")
        searah = g.jarak_ujung_min_sepanjang_sumbu_m(A, R, R, 1, math.pi, LEAD, "searah")
        lurus = g.jarak_ujung_min_sepanjang_sumbu_m(A, R, R, 1, math.pi, None, "lurus")
        self.assertAlmostEqual(berlawanan, A, places=9)
        self.assertAlmostEqual(lurus, A, places=9)
        self.assertLess(searah, 0.001)
        # same two-tooth case against the oracle (coarse oracle grid)
        for searah_ in (False, True):
            ulir = "searah" if searah_ else "berlawanan"
            modul = g.jarak_ujung_min_sepanjang_sumbu_m(0.2, 0.09, 0.09, 2, 0.4, 0.3, ulir, langkah_theta=90)
            oracle = jarak_heliks_3d(0.2, 0.09, 0.3, 2, 0.4, searah_, langkah_z=48, langkah_t=180)
            if searah_:
                # exact value is the lower bound of the sampled oracle (its grid can only miss the worst pose)
                self.assertLessEqual(modul, oracle + 1e-12)
                self.assertAlmostEqual(modul, 0.02, places=12)
                self.assertAlmostEqual(modul, oracle, delta=0.005)
            else:
                self.assertAlmostEqual(modul, oracle, delta=0.002)

    def test_fase_relatif_tangan(self):
        # same hand: φ(z) = φ0 − 2·(2π/lead)·z; a quarter lead turns the phase by π
        self.assertAlmostEqual(g.fase_relatif_di_z(math.pi, LEAD, LEAD / 4, "searah"), 0.0, places=12)
        self.assertAlmostEqual(g.fase_relatif_di_z(0.5, LEAD, LEAD / 8, "searah"), 0.5 - math.pi / 2, places=12)
        for ulir in ("berlawanan", "lurus"):
            self.assertEqual(g.fase_relatif_di_z(math.pi, LEAD, 0.1, ulir), math.pi)
        with self.assertRaises(ValueError):
            g.fase_relatif_di_z(0.0, LEAD, 0.1, "kanan")
        with self.assertRaises(ValueError):
            g.fase_relatif_di_z(0.0, None, 0.1, "searah")

    def test_searah_mencapai_semua_fase_dalam_setengah_kisar(self):
        # metamorphic: over half a lead a same-hand pair visits every phase, so its worst section equals the worst
        # entry of a full phase sweep, whatever phase was built
        terburuk = min(d for _, d in g.sapu_fase(0.2, 0.09, 0.09, 1, langkah_fase=72, langkah_theta=180))
        for fase in (0.0, 1.0, math.pi):
            d = g.jarak_ujung_min_sepanjang_sumbu_m(0.2, 0.09, 0.09, 1, fase, LEAD, "searah")
            self.assertAlmostEqual(d, terburuk, delta=1e-3)
        # opposite hand keeps the built phase: same value as one cross-section
        for fase in (0.0, 1.0, math.pi):
            self.assertAlmostEqual(g.jarak_ujung_min_sepanjang_sumbu_m(0.2, 0.09, 0.09, 1, fase, LEAD, "berlawanan"),
                                   g.jarak_ujung_min_m(0.2, 0.09, 0.09, 1, fase, langkah_theta=180), places=12)

    def test_kopel_searah_diperlakukan_seperti_terpisah(self):
        # envelopes overlap (a = 0.05 < D = 0.06): a coupled same-hand pair fails like separate motors
        for ulir in ("searah", None):
            r = g.cek_rol_terpisah(A, 2 * R, 0.003, digerakkan_terpisah=False, ulir=ulir, jumlah_gigi=1,
                                   fase_dibangun_rad=math.pi)
            self.assertIs(r["lolos"], False, ulir)
            self.assertFalse(r["fase_tetap"])
            self.assertFalse(r["perlu_sapu_fase"])
        self.assertIs(g.cek_rol_terpisah(A, 2 * R, 0.003, False)["lolos"], False)      # old call: hand unknown, fails closed
        # separate motors reach every phase whatever the tooth form
        for ulir in ("lurus", "berlawanan"):
            r = g.cek_rol_terpisah(A, 2 * R, 0.003, True, ulir=ulir, jumlah_gigi=1, fase_dibangun_rad=math.pi)
            self.assertIs(r["lolos"], False, ulir)
            self.assertFalse(r["fase_tetap"])

    def test_kopel_fase_tetap_tanpa_sapuan_belum_lolos(self):
        for ulir in ("berlawanan", "lurus"):
            r = g.cek_rol_terpisah(A, 2 * R, 0.003, digerakkan_terpisah=False, ulir=ulir)
            self.assertIsNone(r["lolos"])
            self.assertTrue(r["perlu_sapu_fase"])
            self.assertTrue(r["fase_tetap"])

    def test_kopel_fase_tetap_dengan_fase_dibangun(self):
        # phase π: smallest tip distance = a >= 0.003; phase 0: tips meet (a < 2R). Root diameter 0.02 m (X2).
        baik = g.cek_rol_terpisah(A, 2 * R, 0.003, False, ulir="lurus", jumlah_gigi=1, fase_dibangun_rad=math.pi,
                                  diameter_akar_m=0.02)
        self.assertIs(baik["lolos"], True)
        # opposite-hand helices: the same numbers cannot be certified from one cross-section (round 10, Y1)
        self.assertIsNone(g.cek_rol_terpisah(A, 2 * R, 0.003, False, ulir="berlawanan", jumlah_gigi=1,
                                             fase_dibangun_rad=math.pi, diameter_akar_m=0.02)["lolos"])
        self.assertAlmostEqual(baik["jarak_ujung_m"], A, places=9)
        self.assertFalse(baik["perlu_sapu_fase"])
        buruk = g.cek_rol_terpisah(A, 2 * R, 0.003, False, ulir="berlawanan", jumlah_gigi=1, fase_dibangun_rad=0.0)
        self.assertIs(buruk["lolos"], False)
        # the clearance applies to the tip distance too: a = 0.05 passes 0.008 (core: 0.03 + 0.01 + 0.008 <= 0.05), fails 0.06
        kw = dict(ulir="lurus", jumlah_gigi=1, fase_dibangun_rad=math.pi, diameter_akar_m=0.02)
        self.assertTrue(g.cek_rol_terpisah(A, 2 * R, 0.008, False, **kw)["lolos"])
        self.assertFalse(g.cek_rol_terpisah(A, 2 * R, 0.06, False, **kw)["lolos"])

    def test_selubung_cukup_lolos_untuk_semua_ulir(self):
        for terpisah in (True, False):
            for ulir in (None, "lurus", "berlawanan", "searah"):
                r = g.cek_rol_terpisah(0.23, 0.21, 0.01, terpisah, ulir=ulir)
                self.assertIs(r["lolos"], True)
                self.assertFalse(r["perlu_sapu_fase"])

    def test_ulir_tidak_dikenal(self):
        with self.assertRaises(ValueError):
            g.cek_rol_terpisah(0.2, 0.21, 0.003, False, ulir="kanan")
        with self.assertRaises(ValueError):
            g.jarak_ujung_min_sepanjang_sumbu_m(0.2, 0.09, 0.09, 1, 0.0, LEAD, "kiri")
        with self.assertRaises(ValueError):
            g.jarak_ujung_min_sepanjang_sumbu_m(0.2, 0.09, 0.09, 1, 0.0, 0.0, "searah")


class TestBatasF4(unittest.TestCase):
    """F4: values exactly at each boundary, and locks on the sweep ranges (binary-exact numbers where it matters)."""

    def test_kriteria_tepat_di_batas(self):
        self.assertTrue(ks.lulus_umpan_campur([0.05, 0.07], 0.05, 0.07, 77, 77))       # rate = target passes
        self.assertTrue(ks.lulus_durasi(90, 20, 90, 20))                               # duration and warm-up = minimum
        self.assertFalse(ks.antrean_tumbuh([0, 2, 4, 4.5], 2, 0.5))                    # growth = tolerance is not growth
        self.assertTrue(ks.antrean_tumbuh([0, 2, 4, 4.75], 2, 0.5))

    def test_celah_tepat_celah_min(self):
        # 0.5 − (0.25 + 0.25)/2 = 0.25 exactly in binary
        self.assertTrue(g.cek_rol_terpisah(0.5, 0.25, 0.25, True)["lolos"])
        self.assertFalse(g.cek_rol_terpisah(0.5, 0.25, 0.25 + 2 ** -20, True)["lolos"])

    def test_z_tepat_z_min(self):
        # SINTETIS: a = 74.375 mm, m = 4.375 mm, z = 17 exactly, slack 0.
        modul_mm = (4.375,)
        self.assertEqual(transmisi.pilih_pasangan_sama(74.375, 0.0, modul_mm=modul_mm), [(4.375, 17, 0.0)])
        self.assertEqual(transmisi.pilih_pasangan_sama(74.375, 0.0, z_min=18, modul_mm=modul_mm), [])

    def test_produk_tepat_di_celah(self):
        # R + r = 0.375 + 0.125 = 0.5 = a/2 exactly: the product sits on the gap edge and falls through
        with self.assertRaises(ValueError):
            g.tinggi_puncak_di_jepit_m(0.25, 0.375, 1.0)
        self.assertGreater(g.tinggi_puncak_di_jepit_m(0.25 + 2 ** -10, 0.375, 1.0), 0.125)

    def test_umur_harga_90_dan_91_hari(self):
        tgl = date(2026, 12, 10)
        jasa = {"kode": "JS-01", "nama": "Potong laser plat", "spesifikasi": "plat 3 mm sesuai lembar potong", "qty": 6,
                "satuan": "lembar", "jenis": "jasa", "harga": {"nilai": 85000, "status": "asumsi"}}
        sembilan_puluh = {**jasa, "harga": {**jasa["harga"], "tanggal": "2026-09-11"}}
        sembilan_satu = {**jasa, "harga": {**jasa["harga"], "tanggal": "2026-09-10"}}
        self.assertEqual(pengadaan.cek_bom([sembilan_puluh], tgl), [])
        self.assertTrue(any("berumur 91" in m for m in pengadaan.cek_bom([sembilan_satu], tgl)))

    def test_grid_theta_satu_pitch(self):
        # lock: θ samples 2π·i/(langkah_theta·n) over ONE tooth pitch; here the minimum lies off the coarser full-turn grid
        a, r, n, fase, langkah = 0.2, 0.09, 2, 1.0, 6
        terkecil = math.inf
        for i in range(langkah):
            th = 2 * math.pi * i / (langkah * n)
            for k in range(n):
                pa = (r * math.cos(th + math.pi * k), r * math.sin(th + math.pi * k))
                for m in range(n):
                    sb = math.pi - (th + fase + math.pi * m)
                    terkecil = min(terkecil, math.dist(pa, (a + r * math.cos(sb), r * math.sin(sb))))
        self.assertAlmostEqual(g.jarak_ujung_min_m(a, r, r, n, fase, langkah_theta=langkah), terkecil, places=12)
        self.assertAlmostEqual(terkecil, 0.0959875, places=6)

    def test_rentang_sapu_fase_satu_pitch(self):
        # n = 2: phases 0, π/4, π/2, 3π/4 (one tooth pitch = π); the worst-or-best phase π/2 must be visited
        fase = [p for p, _ in g.sapu_fase(0.2, 0.09, 0.09, 2, langkah_fase=4, langkah_theta=36)]
        for p, harap in zip(fase, (0.0, math.pi / 4, math.pi / 2, 3 * math.pi / 4)):
            self.assertAlmostEqual(p, harap, places=12)
        self.assertEqual(len(fase), 4)

    def test_sapu_fase_gigi_nol_valueerror(self):
        # N3: validated before any division (a ZeroDivisionError is a failure here, not an error)
        for buruk in (0, -1, True, 1.5):
            try:
                g.sapu_fase(0.2, 0.09, 0.09, buruk)
            except ValueError:
                continue
            except Exception as e:  # noqa: BLE001
                self.fail(f"{buruk!r}: {type(e).__name__}, bukan ValueError")
            self.fail(f"{buruk!r} diterima")


class TestTorsiMacetF1(unittest.TestCase):
    """F1: what the gearbox feels at a stall is the motor's maximum torque, not its nominal torque."""

    def test_tangan(self):
        # nominal output 46.0412 N·m (test_putaran8); DOL stall at 2.5 × nominal: 115.103 N·m
        self.assertAlmostEqual(mekanik.torsi_macet_reduktor_nm(0.75, 1400, 10, 0.9, 2.5), 115.103, places=2)

    def test_skala_dan_batas(self):
        nominal = mekanik.torsi_keluar_reduktor_nm(0.75, 1400, 10, 0.9)
        for f in (1.0, 1.5, 2.0, 3.0):
            self.assertAlmostEqual(mekanik.torsi_macet_reduktor_nm(0.75, 1400, 10, 0.9, f), f * nominal, places=9)
        for buruk in (0.9, 0, -2, float("nan"), float("inf"), True):
            with self.assertRaises(ValueError):
                mekanik.torsi_macet_reduktor_nm(0.75, 1400, 10, 0.9, buruk)


class TestPerlambatanPaksaF2(unittest.TestCase):
    """F2: any forced deceleration (brake, VFD ramp, DC injection, plugging, reverse jog) loosens a self-tightening nut."""

    def test_perlambatan_paksa_wajib_kunci(self):
        for arah in ("berlawanan-jarum-jam", "searah-jarum-jam"):
            r = transmisi.ulir_mur_pisau(arah, ada_perlambatan_paksa=True)
            self.assertTrue(r["perlu_kunci_mekanis"])
            self.assertIn("VFD", r["alasan"])
            self.assertTrue(transmisi.ulir_mur_pisau(arah, ada_rem_motor=True)["perlu_kunci_mekanis"])   # old name kept
            self.assertFalse(transmisi.ulir_mur_pisau(arah)["perlu_kunci_mekanis"])

    def test_ulir_tidak_berubah_oleh_perlambatan(self):
        for arah in ("berlawanan-jarum-jam", "searah-jarum-jam"):
            self.assertEqual(transmisi.ulir_mur_pisau(arah, ada_perlambatan_paksa=True)["ulir"],
                             transmisi.ulir_mur_pisau(arah)["ulir"])


class TestMacetKeluarF7(unittest.TestCase):
    """F7: an item that has left the machine and rests in the chute is not a jam."""

    def test_jejak_dipotong_saat_keluar(self):
        keluar = [(0, 0), (1, 300), (2, 600), (3, 600), (4, 600), (5, 600)]
        self.assertEqual(ks.hitung_macet([keluar], 20, 3), 1)                          # without the exit: counted
        self.assertEqual(ks.hitung_macet([keluar], 20, 3, posisi_keluar_mm=500), 0)
        diam = [(t, 5.0) for t in range(10)]                                           # a real jam before the exit stays
        self.assertEqual(ks.hitung_macet([diam, keluar], 20, 3, posisi_keluar_mm=500), 1)
        with self.assertRaises(ValueError):
            ks.hitung_macet([keluar], 20, 3, posisi_keluar_mm=float("nan"))


class TestStatusTurunanF10(unittest.TestCase):
    """F10 (D-002 amendment 14 Dec 2026): a derived value is never stronger than its weakest input."""

    def n(self, st):
        return Nilai(1.0, "1", st, sumber="uji" if st in ("kalibrasi", "ukur") else "")

    def test_campuran_tangan(self):
        self.assertEqual(status_turunan(self.n("hitung"), self.n("kalibrasi")), "hitung")
        self.assertEqual(status_turunan(self.n("kalibrasi"), self.n("ukur")), "kalibrasi")
        self.assertEqual(status_turunan(self.n("kalibrasi"), self.n("kalibrasi")), "kalibrasi")
        self.assertEqual(status_turunan(self.n("ukur"), self.n("ukur")), "hitung")      # a calculation is not a measurement
        self.assertEqual(status_turunan(self.n("asumsi"), self.n("kalibrasi")), "asumsi")

    def test_tidak_pernah_lebih_kuat_dari_masukan_terlemah(self):
        from evals import __main__ as cli
        peringkat = {"target": 0, "asumsi": 0, "hitung": 1, "kalibrasi": 2, "ukur": 3}
        for a in STATUS:
            for b in STATUS:
                for c in STATUS:
                    hasil = status_turunan(self.n(a), self.n(b), self.n(c))
                    self.assertLessEqual(peringkat[hasil], min(peringkat[a], peringkat[b], peringkat[c]))
                    self.assertNotEqual(hasil, "ukur")
                    self.assertEqual(hasil, cli.turunkan_status([a, b, c]), (a, b, c))      # evals use the same rule


class TestCatatanN(unittest.TestCase):
    """Notes fixed in round 9 (N6 queue window, N7 whole-word vague terms)."""

    def test_antrean_jendela_rata_rata(self):
        # oscillating queue after warm-up: the last point says "grows", the mean of 4 points says "steady"
        antrean = [4, 4, 4, 4, 3, 5, 3, 5, 3, 5]
        self.assertTrue(ks.antrean_tumbuh(antrean, 3))
        self.assertFalse(ks.antrean_tumbuh(antrean, 3, jendela=4))
        self.assertTrue(ks.antrean_tumbuh([4, 4, 4, 4, 5, 6, 7, 8], 3, jendela=4))
        for jendela in (0, 5, True, 2.0):
            with self.assertRaises(ValueError):
                ks.antrean_tumbuh(antrean, 3, jendela=jendela)

    def test_kata_kabur_kata_utuh(self):
        tgl = date(2026, 12, 10)
        dasar = {"kode": "JS-01", "nama": "Bubut", "qty": 1, "satuan": "pcs", "jenis": "jasa",
                 "harga": {"nilai": 1000, "tanggal": "2026-12-01", "status": "asumsi"}}
        self.assertEqual(pengadaan.cek_bom([{**dasar, "spesifikasi": "seal karet kode KODLL-5"}], tgl), [])
        self.assertTrue(any("kabur" in m for m in pengadaan.cek_bom([{**dasar, "spesifikasi": "baut M8, mur, dll"}], tgl)))
        self.assertTrue(any("kabur" in m for m in pengadaan.cek_bom([{**dasar, "spesifikasi": "Bekas pakai"}], tgl)))


if __name__ == "__main__":
    unittest.main()
