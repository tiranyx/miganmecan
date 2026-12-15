"""Red/green tests for the core calculators. Expected values are hand calculations of
the closed-form relations, written out in the comments so a reviewer can redo them."""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from miganmecan import conveyor, las, listrik, mekanik  # noqa: E402
from miganmecan.nilai import Nilai, status_turunan, turunan  # noqa: E402

REL = 1e-4


class TestNilai(unittest.TestCase):
    def test_status_tidak_dikenal_ditolak(self):
        with self.assertRaises(ValueError):
            Nilai(1.0, "m", "kira-kira")

    def test_satuan_wajib(self):
        with self.assertRaises(ValueError):
            Nilai(1.0, "", "ukur")

    def test_asumsi_menurunkan_status(self):
        a = Nilai(2.5, "kg", "asumsi")
        u = Nilai(120, "rpm", "ukur", sumber="tachometer")
        self.assertEqual(status_turunan(a, u), "asumsi")

    def test_target_tidak_pernah_jadi_hasil(self):
        self.assertEqual(status_turunan(Nilai(1000, "kg/h", "target")), "asumsi")

    def test_hitungan_tidak_pernah_jadi_ukur(self):
        u1, u2 = Nilai(1, "m", "ukur", sumber="meteran"), Nilai(2, "m", "ukur", sumber="meteran")
        self.assertEqual(turunan(3, "m", u1, u2, sumber="jumlah").status, "hitung")

    def test_kalibrasi_dikenal_dan_menurun(self):
        # D-002: a model fitted to measured data gives 'kalibrasi'; it never becomes 'ukur'.
        k = Nilai(0.42, "1", "kalibrasi", sumber="fit uji bangku")
        u = Nilai(120, "rpm", "ukur", sumber="tachometer")
        self.assertEqual(status_turunan(k, u), "kalibrasi")
        self.assertEqual(status_turunan(u, u), "hitung")

    def test_asumsi_mengalahkan_kalibrasi(self):
        k = Nilai(0.42, "1", "kalibrasi", sumber="fit uji bangku")
        self.assertEqual(status_turunan(k, Nilai(2.5, "kg", "asumsi")), "asumsi")

    def test_ukur_dan_kalibrasi_wajib_sumber(self):
        for status in ("ukur", "kalibrasi"):
            with self.assertRaises(ValueError):
                Nilai(1.0, "m", status)


class TestDayaTorsi(unittest.TestCase):
    def test_daya(self):
        # 100 N·m × 2π × 1450/60 = 15 184 W
        self.assertAlmostEqual(mekanik.daya_kw(100, 1450), 15.1844, delta=1e-3)

    def test_torsi_bolak_balik(self):
        p = mekanik.daya_kw(250, 960)
        self.assertAlmostEqual(mekanik.torsi_nm(p, 960), 250, delta=1e-9)

    def test_torsi_rpm_nol_ditolak(self):
        with self.assertRaises(ValueError):
            mekanik.torsi_nm(1.5, 0)

    def test_daya_motor_efisiensi_dan_faktor(self):
        # 2 kW / (0.95 × 0.90) × 1.25 = 2.9240 kW
        self.assertAlmostEqual(mekanik.daya_motor_kw(2.0, 0.95, 0.90, faktor_layanan=1.25), 2.92398, delta=1e-4)

    def test_efisiensi_lebih_dari_satu_ditolak(self):
        with self.assertRaises(ValueError):
            mekanik.daya_motor_kw(1.0, 1.2)


class TestPoros(unittest.TestCase):
    def test_diameter_torsi(self):
        # d = (16·1000 / (π·40e6))^(1/3) = 0.050307 m
        self.assertAlmostEqual(mekanik.diameter_poros_torsi_m(1000, 40e6), 0.050307, delta=1e-5)

    def test_gabungan_tanpa_momen_sama_dengan_torsi(self):
        self.assertAlmostEqual(mekanik.diameter_poros_gabungan_m(0, 1000, 40e6, km=1.5, kt=1.0),
                               mekanik.diameter_poros_torsi_m(1000, 40e6), delta=1e-12)

    def test_momen_menambah_diameter(self):
        self.assertGreater(mekanik.diameter_poros_gabungan_m(500, 1000, 40e6),
                           mekanik.diameter_poros_torsi_m(1000, 40e6))


class TestBantalan(unittest.TestCase):
    def test_umur_bola(self):
        # 1e6/(60·1000) × (30000/3000)^3 = 16 666.7 h
        self.assertAlmostEqual(mekanik.umur_bantalan_jam(30000, 3000, 1000), 16666.67, delta=0.01)

    def test_umur_rol_lebih_panjang_pada_rasio_sama(self):
        self.assertGreater(mekanik.umur_bantalan_jam(30000, 3000, 1000, "rol"),
                           mekanik.umur_bantalan_jam(30000, 3000, 1000, "bola"))


class TestBalokKolom(unittest.TestCase):
    E, I = 200e9, 1e-6

    def test_merata(self):
        r = mekanik.balok_sederhana_merata(1000, 2, self.E, self.I)
        self.assertAlmostEqual(r["momen_maks_nm"], 500, delta=1e-9)      # 1000·4/8
        self.assertAlmostEqual(r["defleksi_maks_m"], 1.041667e-3, delta=1e-8)  # 5·1000·16/(384·2e5)

    def test_titik_tengah(self):
        r = mekanik.balok_sederhana_titik_tengah(1000, 2, self.E, self.I)
        self.assertAlmostEqual(r["momen_maks_nm"], 500, delta=1e-9)
        self.assertAlmostEqual(r["defleksi_maks_m"], 8.33333e-4, delta=1e-9)   # 1000·8/(48·2e5)

    def test_euler(self):
        # π²·2e5 / 4 = 493 480 N
        self.assertAlmostEqual(mekanik.beban_kritis_euler_n(self.E, self.I, 2), 493480.2, delta=0.5)

    def test_euler_jepit_jepit_empat_kali(self):
        self.assertAlmostEqual(mekanik.beban_kritis_euler_n(self.E, self.I, 2, k=0.5),
                               4 * mekanik.beban_kritis_euler_n(self.E, self.I, 2), delta=1e-6)

    def test_inersia_pipa_kotak(self):
        # (0.05·0.05³ − 0.044·0.044³)/12 = 2.08492e-7 m⁴
        self.assertAlmostEqual(mekanik.momen_inersia_pipa_kotak_m4(0.05, 0.05, 0.003), 2.08492e-7, delta=1e-11)

    def test_inersia_pipa_kotak_orientasi(self):
        # Axis parallel to the width, bending in the height direction: I = (b·h³ − bi·hi³)/12.
        # 100 wide × 50 high × 3: (0.1·0.05³ − 0.094·0.044³)/12 = 3.7439e-7 m⁴ (weak axis)
        # 50 wide × 100 high × 3: (0.05·0.1³ − 0.044·0.094³)/12 = 1.12118e-6 m⁴ (strong axis)
        self.assertAlmostEqual(mekanik.momen_inersia_pipa_kotak_m4(0.1, 0.05, 0.003), 3.7439e-7, delta=1e-11)
        self.assertAlmostEqual(mekanik.momen_inersia_pipa_kotak_m4(0.05, 0.1, 0.003), 1.12118e-6, delta=1e-10)

    def test_tegangan_izin(self):
        # 250 MPa yield / FS 2 = 125 MPa; FS < 1 rejected
        self.assertAlmostEqual(mekanik.tegangan_izin_pa(250e6, 2), 125e6, delta=1)
        with self.assertRaises(ValueError):
            mekanik.tegangan_izin_pa(250e6, 0.8)

    def test_pipa_terlalu_tebal_ditolak(self):
        with self.assertRaises(ValueError):
            mekanik.momen_inersia_pipa_kotak_m4(0.05, 0.05, 0.03)


class TestConveyor(unittest.TestCase):
    def test_kapasitas_curah(self):
        # 60 · π/4·(0.09 − 0.0036) · 0.3 · 60 · 0.3 = 21.99 m³/h
        self.assertAlmostEqual(conveyor.kapasitas_curah_m3_per_jam(0.3, 0.06, 0.3, 60, 0.3), 21.9861, delta=1e-3)

    def test_kecepatan_dan_tinggal(self):
        v = conveyor.kecepatan_maju_m_per_s(0.3, 60, 0.5)
        self.assertAlmostEqual(v, 0.15, delta=1e-12)
        self.assertAlmostEqual(conveyor.waktu_tinggal_s(3, v, 1.0), 21.0, delta=1e-9)

    def test_laju_butir_little(self):
        self.assertAlmostEqual(conveyor.laju_butir_per_jam(20, 20), 3600, delta=1e-9)

    def test_rpm_untuk_laju_adalah_kebalikan(self):
        rpm = conveyor.rpm_untuk_laju(3600, 20, 3, 0.3, 0.5)
        self.assertAlmostEqual(rpm, 60, delta=1e-9)

    def test_transfer_terlalu_lama_ditolak(self):
        with self.assertRaises(ValueError):
            conveyor.rpm_untuk_laju(3600, 20, 3, 0.3, 0.5, waktu_transfer_s=25)

    def test_fraksi_isi_di_luar_rentang_ditolak(self):
        with self.assertRaises(ValueError):
            conveyor.kapasitas_curah_m3_per_jam(0.3, 0.06, 0.3, 60, 1.2)


class TestListrik(unittest.TestCase):
    def test_arus_3fasa(self):
        # 7500 / (√3·380·0.85·0.9) = 14.895 A
        self.assertAlmostEqual(listrik.arus_3fasa_a(7.5, 380, 0.85, 0.9), 14.895, delta=1e-3)

    def test_arus_1fasa(self):
        # 1500 / (230·0.8·0.8) = 10.1902 A
        self.assertAlmostEqual(listrik.arus_1fasa_a(1.5, 230, 0.8, 0.8), 10.1902, delta=1e-3)

    def test_rpm_sinkron(self):
        self.assertEqual(listrik.rpm_sinkron(50, 4), 1500)

    def test_kutub_ganjil_ditolak(self):
        with self.assertRaises(ValueError):
            listrik.rpm_sinkron(50, 3)

    def test_susut_tegangan(self):
        # r = 0.0175·50/2.5 = 0.35 Ω; ΔV = √3·15·0.35·0.85 = 7.729 V → 2.034 %
        self.assertAlmostEqual(listrik.susut_tegangan_3fasa_persen(15, 50, 2.5, 380), 2.0339, delta=1e-3)


class TestLas(unittest.TestCase):
    def test_throat(self):
        self.assertAlmostEqual(las.throat_fillet_m(0.006), 0.0042426, delta=1e-7)

    def test_kapasitas(self):
        # 100e6 · 0.0042426 · 0.1 = 42 426 N
        self.assertAlmostEqual(las.kapasitas_fillet_n(0.006, 0.1, 100e6), 42426.4, delta=0.1)

    def test_kaki_min_kebalikan_kapasitas(self):
        f = las.kapasitas_fillet_n(0.006, 0.1, 100e6)
        self.assertAlmostEqual(las.kaki_fillet_min_m(f, 0.1, 100e6), 0.006, delta=1e-12)

    def test_tegangan_geser(self):
        self.assertAlmostEqual(las.tegangan_geser_fillet_pa(42426.4, 0.006, 0.1), 100e6, delta=1e3)


class TestDomainMasukan(unittest.TestCase):
    """Impossible inputs must raise instead of returning negative or complex numbers."""

    def test_poros_lebih_besar_dari_ulir_ditolak(self):
        from miganmecan.conveyor import kapasitas_curah_m3_per_jam
        with self.assertRaises(ValueError):
            kapasitas_curah_m3_per_jam(0.10, 0.12, 0.1, 60, 0.3)
        with self.assertRaises(ValueError):
            kapasitas_curah_m3_per_jam(0.10, 0.05, 0.0, 60, 0.3)

    def test_torsi_negatif_pakai_magnitudo(self):
        from miganmecan.mekanik import diameter_poros_gabungan_m, diameter_poros_torsi_m
        self.assertAlmostEqual(diameter_poros_torsi_m(-50, 40e6), diameter_poros_torsi_m(50, 40e6), places=12)
        self.assertIsInstance(diameter_poros_torsi_m(-50, 40e6), float)
        self.assertAlmostEqual(diameter_poros_gabungan_m(-30, -50, 40e6), diameter_poros_gabungan_m(30, 50, 40e6), places=12)
        with self.assertRaises(ValueError):
            diameter_poros_torsi_m(50, 0)



class TestUmpanBalikPemakaian(unittest.TestCase):
    """Calculators added from the first project that used MiganMecan (RISET-007)."""

    def test_rpm_untuk_laju_menolak_fraksi_dan_masukan_nol(self):
        for f in (0, 2, -0.5):
            with self.assertRaises(ValueError):
                conveyor.rpm_untuk_laju(3600, 20, 3, 0.3, f)
        # f = 1: t = 20/3600·3600 = 20 s; v = 3/20 = 0,15 m/s; n = 0,15·60/0,3 = 30 rpm
        self.assertAlmostEqual(conveyor.rpm_untuk_laju(3600, 20, 3, 0.3, 1), 30, delta=1e-9)
        for args in ((0, 20, 3, 0.3, 0.5), (3600, 20, 3, 0, 0.5), (3600, 20, 0, 0.3, 0.5), (3600, 0, 3, 0.3, 0.5)):
            with self.assertRaises(ValueError):
                conveyor.rpm_untuk_laju(*args)

    def test_torsi_screw_butir(self):
        # 8 butir × 15 N × 0,1 m + 5 N·m = 12 + 5 = 17 N·m
        self.assertAlmostEqual(conveyor.torsi_screw_butir_nm(8, 15, 0.1, 5), 17.0, places=12)
        self.assertAlmostEqual(conveyor.torsi_screw_butir_nm(8, 15, 0.1), 12.0, places=12)
        for args in ((-1, 15, 0.1), (8, -15, 0.1), (8, 15, 0), (8, 15, 0.1, -5)):
            with self.assertRaises(ValueError):
                conveyor.torsi_screw_butir_nm(*args)

    def test_daya_kontak(self):
        # 120 N × 2,5 m/s × 0,4 / 1000 = 0,12 kW
        self.assertAlmostEqual(mekanik.daya_kontak_kw(120, 2.5, 0.4), 0.12, places=12)
        self.assertAlmostEqual(mekanik.daya_kontak_kw(120, 2.5), 0.3, places=12)
        for args in ((120, 2.5, 0), (120, 2.5, 1.5), (-1, 2.5, 0.4), (120, -2.5, 0.4)):
            with self.assertRaises(ValueError):
                mekanik.daya_kontak_kw(*args)

    def test_torsi_rumus_eksak_bukan_9550(self):
        # 7,5 kW / 1450 rpm: eksak 7500·60/(2π·1450) = 49,392913 N·m; 9550·7,5/1450 = 49,396552 N·m (+0,0074 %)
        eksak = mekanik.torsi_nm(7.5, 1450)
        self.assertAlmostEqual(eksak, 49.392913, places=5)
        self.assertAlmostEqual(9550 * 7.5 / 1450 / eksak - 1, 7.366e-5, delta=2e-7)


if __name__ == "__main__":
    unittest.main()
