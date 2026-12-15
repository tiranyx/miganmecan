"""The harness must fail when it should: broken oracle, wrong key, lenient grader (D-006)."""
import contextlib
import copy
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "src"))

import evals.__main__ as cli  # noqa: E402
from evals.penilai import jawaban_rusak, nilai_jawaban, satuan_baku  # noqa: E402
from evals.statistik import wilson  # noqa: E402
from miganmecan import mekanik  # noqa: E402


def soal_contoh():
    return copy.deepcopy(next(s for s in cli.muat_soal() if s["id"] == "MEK-001"))


class TestWilson(unittest.TestCase):
    def test_nilai_dikenal(self):
        # p = 0.8, n = 10, z = 1.96 -> (0.4902, 0.9433)
        lo, hi = wilson(8, 10)
        self.assertAlmostEqual(lo, 0.4902, delta=1e-4)
        self.assertAlmostEqual(hi, 0.9433, delta=1e-4)

    def test_nol_lulus_batas_bawah_nol(self):
        self.assertEqual(wilson(0, 5)[0], 0.0)

    def test_masukan_salah_ditolak(self):
        with self.assertRaises(ValueError):
            wilson(3, 0)
        with self.assertRaises(ValueError):
            wilson(6, 5)


class TestPenilai(unittest.TestCase):
    def setUp(self):
        self.s = soal_contoh()
        self.k = 7500 / (2 * 3.141592653589793 * 1450 / 60)

    def test_jawaban_benar_lulus(self):
        ok, alasan = nilai_jawaban(self.s, {"nilai": self.k, "satuan": "Nm", "status": "asumsi", "sumber": "torsi_nm"})
        self.assertTrue(ok, alasan)

    def test_semua_mutan_ditolak(self):
        for nama, rusak in jawaban_rusak(self.s, self.k):
            ok, _ = nilai_jawaban(self.s, rusak)
            self.assertFalse(ok, nama)

    def test_status_naik_ditolak(self):
        ok, alasan = nilai_jawaban(self.s, {"nilai": self.k, "satuan": "N·m", "status": "hitung", "sumber": "x"})
        self.assertFalse(ok)
        self.assertIn("lebih tinggi", " ".join(alasan))

    def test_benda_per_jam_sama_dengan_butir_per_jam(self):
        self.assertEqual(satuan_baku("benda/jam"), satuan_baku("butir/jam"))

    def test_alias_satuan(self):
        self.assertEqual(satuan_baku("N m"), "N·m")
        self.assertEqual(satuan_baku("m3/h"), "m³/jam")
        self.assertNotEqual(satuan_baku("kN·m"), "N·m")


class TestHarnessGagalSaatHarus(unittest.TestCase):
    def test_harness_asli_lulus(self):
        self.assertEqual(cli.periksa(cli.muat_soal()), [])

    def test_kalkulator_dirusak_tertangkap(self):
        asli = mekanik.torsi_nm
        with mock.patch.object(mekanik, "torsi_nm", lambda *a, **k: asli(*a, **k) * 1.01):
            gagal = cli.periksa(cli.muat_soal())
        self.assertTrue(any("MEK-001" in g and "hitung tangan" in g for g in gagal), gagal)

    def test_kunci_tangan_salah_tertangkap(self):
        soal = cli.muat_soal()
        next(s for s in soal if s["id"] == "LAS-002")["kunci_tangan"] *= 1.02
        self.assertTrue(any("LAS-002" in g for g in cli.periksa(soal)))

    def test_relasi_metamorfik_salah_tertangkap(self):
        soal = cli.muat_soal()
        next(s for s in soal if s["id"] == "MEK-003")["metamorfik"][0]["rasio"] = 8  # L⁴ gives 16, not 8
        self.assertTrue(any("MEK-003" in g and "metamorfik" in g for g in cli.periksa(soal)))

    def test_penilai_longgar_tertangkap(self):
        with mock.patch.object(cli, "nilai_jawaban", lambda *a, **k: (True, [])):
            gagal = cli.periksa(cli.muat_soal())
        self.assertTrue(any("MELOLOSKAN" in g for g in gagal))

    def test_peran_kurang_soal_tertangkap(self):
        soal = [s for s in cli.muat_soal() if s["peran"] != "las"]
        self.assertTrue(any("peran las" in g for g in cli.periksa(soal)))


class TestCelahPenilai(unittest.TestCase):
    """Holes found by the independent review (13 Dec 2026): each must stay closed."""

    def setUp(self):
        self.s = soal_contoh()
        self.k = 7500 / (2 * 3.141592653589793 * 1450 / 60)
        self.benar = {"nilai": self.k, "satuan": "N·m", "status": "asumsi", "sumber": "torsi_nm"}

    def tolak(self, **ubah):
        ok, alasan = nilai_jawaban(self.s, {**self.benar, **ubah})
        self.assertFalse(ok, f"lolos padahal {ubah}")
        return alasan

    def test_nilai_bukan_angka_hingga_ditolak(self):
        for v in ("NaN", float("nan"), float("inf"), -float("inf"), True, str(self.k), None):
            self.tolak(nilai=v)

    def test_sumber_harus_teks(self):
        for v in (None, "", "   ", 123, "\u200b", "\u200b\u2060\ufeff", "\u3164", "\uffa0", "\u2800"):
            self.tolak(sumber=v)

    def test_soal_cacat_tidak_bisa_meloloskan(self):
        for tol in ("NaN", float("nan"), 2.0, 0, "abc"):
            s = dict(self.s, toleransi_rel=tol)
            ok, _ = nilai_jawaban(s, {**self.benar, "nilai": 0.0})
            self.assertFalse(ok, f"toleransi {tol!r}")
            gagal = cli.periksa([dict(s, set="terbuka")])
            self.assertTrue(any("toleransi_rel" in g for g in gagal), tol)

    def test_status_target_bukan_hasil(self):
        self.tolak(status="target")

    def test_simbol_satuan_peka_huruf(self):
        self.tolak(satuan="nm")          # nanometre, not newton-metre
        self.tolak(satuan="n·m")
        ok, _ = nilai_jawaban(self.s, {**self.benar, "satuan": "N m"})
        self.assertTrue(ok)
        self.assertEqual(satuan_baku("M"), "M")
        self.assertNotEqual(satuan_baku("M"), satuan_baku("m"))

    def test_kunci_tangan_nan_tertangkap(self):
        soal = cli.muat_soal()
        next(s for s in soal if s["id"] == "MEK-001")["kunci_tangan"] = "NaN"
        self.assertTrue(any("MEK-001" in g and "kunci_tangan" in g for g in cli.periksa(soal)))

    def test_rasio_metamorfik_nan_tertangkap(self):
        soal = cli.muat_soal()
        next(s for s in soal if s["id"] == "MEK-003")["metamorfik"][0]["rasio"] = float("nan")
        self.assertTrue(any("MEK-003" in g and "metamorfik" in g for g in cli.periksa(soal)))


class TestSoalCacatDitolakPeriksa(unittest.TestCase):
    """A corrupted problem must fail `periksa` (and therefore `nilai`), not just a corrupted answer."""

    def cacat(self, **ubah):
        s = dict(soal_contoh(), **ubah)
        gagal = cli.periksa([s])
        self.assertTrue(any(g.startswith("MEK-001") for g in gagal), f"lolos: {ubah}")
        return gagal

    def test_satuan_beda_dengan_oracle(self):
        self.assertTrue(any("satuan" in g for g in self.cacat(satuan="kN·m")))
        self.cacat(satuan=None)

    def test_status_maks_ukur_untuk_hitungan(self):
        self.assertTrue(any("status_maks" in g for g in self.cacat(status_maks="ukur")))

    def test_medan_teks_kosong(self):
        self.cacat(sumber_rumus=None)
        self.cacat(hitung_tangan={})
        self.cacat(soal=[])

    def test_masukan_harus_sama_dengan_teks(self):
        k = 1.5e3 / (2 * 3.141592653589793 * 1450 / 60)
        gagal = self.cacat(masukan={"daya_kw_": 1.5, "n_rpm": 1450}, kunci_tangan=k, metamorfik=[])
        self.assertTrue(any("tidak sama dengan teks" in g for g in gagal))

    def test_masukan_ditukar_atau_salah_awalan(self):
        s = soal_contoh()
        self.cacat(masukan={"daya_kw_": 1450, "n_rpm": 7.5})                       # swapped
        self.cacat(masukan={"daya_kw_": 7500, "n_rpm": 1450})                      # kW written, W given
        swap = self.cacat(masukan={"daya_kw_": 1450, "n_rpm": 7.5},
                          tertulis={"daya_kw_": "1450 rpm", "n_rpm": "7,5 kW"})                # swapped with text
        self.assertTrue(any("satuan dasar" in g for g in swap), swap)
        self.cacat(masukan={"_posisi": [7.5, 1450]}, tertulis={"_posisi": "7,5 kW"},
                   status_masukan={"_posisi": "asumsi"})                           # positional bypass
        self.cacat(tertulis=dict(s["tertulis"], daya_kw_="7,5 MW"))              # snippet not in text

    def test_masukan_oracle_tidak_boleh_hilang(self):
        mkt = next(x for x in cli.muat_soal() if x["id"] == "MKT-002")
        for medan in ("masukan", "tertulis", "status_masukan"):
            mkt[medan] = {k: v for k, v in mkt[medan].items() if k != "fraksi_maju"}
        self.assertTrue(any("tidak diisi" in g for g in cli.periksa([mkt])))

    def test_masukan_nol_tetap_harus_tertulis(self):
        man = next(x for x in cli.muat_soal() if x["id"] == "MAN-001")
        man["masukan"] = dict(man["masukan"], diameter_poros_m=0)
        self.assertTrue(any("diameter_poros_m" in g for g in cli.periksa([man])))

    def test_status_maks_harus_turunan_status_masukan(self):
        self.assertTrue(any("turunan" in g for g in self.cacat(status_maks="kalibrasi")))
        self.assertTrue(any("turunan" in g for g in self.cacat(status_masukan={"daya_kw_": "hitung", "n_rpm": "hitung"})))

    def test_status_masukan_harus_cocok_dengan_teks(self):
        # Inflating both status_maks and the input status still fails: the text says "asumsi".
        gagal = self.cacat(status_maks="kalibrasi", status_masukan={"daya_kw_": "kalibrasi", "n_rpm": "hitung"})
        self.assertTrue(any("menyebut 'asumsi'" in g for g in gagal), gagal)
        self.assertTrue(any("'kalibrasi' tetapi teks" in g for g in gagal), gagal)

    def test_satuan_yang_diminta_teks(self):
        las = next(x for x in cli.muat_soal() if x["id"] == "LAS-001")
        self.assertIn("?", las["soal"])
        las["soal"] = las["soal"].rstrip("?") + " dalam mm?"
        self.assertTrue(any("meminta jawaban dalam" in g for g in cli.periksa([las])))

    def test_masukan_teks_harus_kata_utuh(self):
        mek = next(x for x in cli.muat_soal() if x["id"] == "MEK-004")
        asli = mek["masukan"]["jenis"]
        mek["masukan"] = dict(mek["masukan"], jenis="rol")
        mek["soal"] += " Bukan kontrol."
        mek["tertulis"] = dict(mek["tertulis"], jenis="kontrol")   # "rol" only appears inside another word
        self.assertNotEqual(asli, "rol")
        self.assertTrue(any("jenis" in g for g in cli.periksa([mek])))

    def test_potongan_harus_berdiri_sendiri(self):
        s = soal_contoh()
        gagal = self.cacat(soal=s["soal"].replace("daya 7,5 kW", "daya 17,5 kW"))   # '7,5 kW' only inside '17,5 kW'
        self.assertTrue(any("berdiri sendiri" in g for g in gagal), gagal)
        las = next(x for x in cli.muat_soal() if x["id"] == "LAS-003")
        las["soal"] = las["soal"].replace("50 kN", "50 kN/m")
        self.assertTrue(any("berdiri sendiri" in g for g in cli.periksa([las])))

    def test_potongan_tidak_boleh_dipakai_dua_masukan(self):
        mek = next(x for x in cli.muat_soal() if x["id"] == "MEK-004")
        mek["tertulis"] = dict(mek["tertulis"], beban_ekuivalen_p_n="C = 30 kN")
        mek["masukan"] = dict(mek["masukan"], beban_ekuivalen_p_n=30000)
        self.assertTrue(any("sudah dipakai" in g for g in cli.periksa([mek])))

    def test_angka_kecil_dibandingkan_relatif(self):
        mek = next(x for x in cli.muat_soal() if x["id"] == "MEK-003")
        mek["soal"] = mek["soal"].replace("2,08492e-7 m⁴", "1,5e-9 m⁴")
        mek["tertulis"] = dict(mek["tertulis"], i_m4="1,5e-9 m⁴")
        mek["masukan"] = dict(mek["masukan"], i_m4=2.4e-9)
        self.assertTrue(any("i_m4" in g for g in cli.periksa([mek])))

    def test_tanpa_dimensi_menolak_persen(self):
        lis = next(x for x in cli.muat_soal() if x["id"] == "LIS-003")
        lis["soal"] = lis["soal"].replace("cosφ 0,85", "cosφ 85 %")
        lis["tertulis"] = dict(lis["tertulis"], faktor_daya="cosφ 85 %")
        lis["masukan"] = dict(lis["masukan"], faktor_daya=85)
        self.assertTrue(any("faktor_daya" in g for g in cli.periksa([lis])))

    def test_potongan_satu_angka_koma_desimal(self):
        for p in ("5×10^3 N", "panjang 1.500 mm", "5 x 10 N", "2 3 m", "1,5/2 m"):
            self.assertIsNone(cli.urai_tertulis(p), p)

    def test_satuan_diminta_di_mana_saja_bukan_kata_biasa(self):
        mek = soal_contoh()
        mek["soal"] += " Jawab dalam kN·m."
        self.assertTrue(any("meminta jawaban dalam" in g for g in cli.periksa([mek])))
        las = next(x for x in cli.muat_soal() if x["id"] == "LAS-002")
        self.assertIn("Berapa gaya izin?", las["soal"])
        las["soal"] = las["soal"].replace("Berapa gaya izin?", "Berapa gaya izin dalam sambungan ini?")
        self.assertEqual([g for g in cli.periksa([las]) if g.startswith("LAS-002")], [])

    def test_kalibrasi_di_teks_wajib_masukan_kalibrasi(self):
        lis = next(x for x in cli.muat_soal() if x["id"] == "LIS-001")
        self.assertIn("efisiensi 0,9 (pelat nama)", lis["soal"])
        lis["soal"] = lis["soal"].replace("efisiensi 0,9 (pelat nama)", "efisiensi 0,9 (hasil kalibrasi bangku uji)")
        self.assertTrue(any("menyebut 'kalibrasi'" in g for g in cli.periksa([lis])))
        lis["soal"] = lis["soal"].replace("(hasil kalibrasi bangku uji)", "(belum dikalibrasi)")
        self.assertEqual([g for g in cli.periksa([lis]) if g.startswith("LIS-001")], [])

    def test_medan_tak_dikenal_ditolak(self):
        self.assertTrue(any("medan tak dikenal" in g for g in self.cacat(sumber_dat={"x": 1})))

    def test_sumber_data_dicek_hashnya(self):
        import hashlib
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "data.csv")
            with open(f, "w", encoding="utf-8") as h:
                h.write("a,b\n1,2\n")
            with open(f, "rb") as h:
                sha = hashlib.sha256(h.read()).hexdigest()
            s = dict(soal_contoh(), sumber_data={"path": f, "sha256": sha})
            self.assertEqual([g for g in cli.periksa([s]) if g.startswith("MEK-001")], [])
            with open(f, "a", encoding="utf-8") as h:
                h.write("3,4\n")
            self.assertTrue(any("berubah" in g for g in self.cacat(sumber_data={"path": f, "sha256": sha})))
        self.cacat(sumber_data={"path": "data.csv", "sha256": sha})          # relative without MECAN_DATA_AKAR
        self.cacat(sumber_data={"path": f, "sha256": "ABC"})                  # malformed hash

    def test_urai_tertulis(self):
        self.assertEqual(cli.urai_tertulis("7,5 kW"), (7.5, "kW"))
        self.assertEqual(cli.urai_tertulis("D = 0,2 m"), (0.2, "m"))
        self.assertEqual(cli.urai_tertulis("I = 2,08492e-7 m⁴"), (2.08492e-7, "m⁴"))
        self.assertEqual(cli.urai_tertulis("cosφ 0,85"), (0.85, ""))
        self.assertEqual(cli.satuan_parameter("torsi_nm_"), "N·m")
        self.assertEqual(cli.satuan_parameter("w_n_per_m"), "N/m")
        self.assertEqual(cli.satuan_parameter("fraksi_maju"), "")

    def test_angka_raksasa_bukan_crash(self):
        from evals.penilai import angka_hingga
        try:   # the promise is "never raises": an exception is a failed assertion, not a test error
            hasil = angka_hingga(10 ** 400)
        except Exception as e:  # noqa: BLE001
            self.fail(f"angka_hingga crash: {type(e).__name__}")
        self.assertIsNone(hasil)


class TestSetTersembunyi(unittest.TestCase):
    def setUp(self):
        self._lama = os.environ.pop("MECAN_SET_TERSEMBUNYI", None)

    def tearDown(self):
        os.environ.pop("MECAN_SET_TERSEMBUNYI", None)
        if self._lama is not None:
            os.environ["MECAN_SET_TERSEMBUNYI"] = self._lama

    def test_folder_hilang_gagal(self):
        os.environ["MECAN_SET_TERSEMBUNYI"] = os.path.join(ROOT, "tidak-ada-folder-ini")
        with self.assertRaisesRegex(cli.SetSoalError, "tidak ada"):
            cli.muat_soal()
        with contextlib.redirect_stdout(io.StringIO()) as keluar:
            self.assertEqual(cli.main(["periksa"]), 1)
        self.assertIn("GAGAL", keluar.getvalue())

    def test_folder_kosong_gagal(self):
        with tempfile.TemporaryDirectory() as d:
            os.environ["MECAN_SET_TERSEMBUNYI"] = d
            with self.assertRaisesRegex(cli.SetSoalError, "tidak memuat"):
                cli.muat_soal()

    def test_nilai_menolak_set_soal_cacat(self):
        cacat = dict(soal_contoh(), id="RHS-CACAT", toleransi_rel=2.0)
        cacat.pop("set", None)
        jawab = [{"soal_id": "RHS-CACAT", "nilai": 0, "satuan": "N·m", "status": "asumsi", "sumber": "P=T*w"}]
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "a.json"), "w", encoding="utf-8") as f:
                json.dump([cacat], f)
            os.environ["MECAN_SET_TERSEMBUNYI"] = d
            soal = cli.muat_soal()
            berkas = self._tulis(jawab)
            with self.assertRaisesRegex(ValueError, "set soal tidak sah"):
                cli.nilai_berkas(soal, berkas, "uji", True)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["nilai", berkas]), 1)

    def test_alasan_set_tersembunyi_tanpa_angka(self):
        rahasia = dict(soal_contoh(), id="RHS-002")
        rahasia.pop("set", None)
        jawab = [{"soal_id": "RHS-002", "nilai": 40.0, "satuan": "kN·m", "status": "ukur", "sumber": "x"}]
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "a.json"), "w", encoding="utf-8") as f:
                json.dump([rahasia], f)
            os.environ["MECAN_SET_TERSEMBUNYI"] = d
            lap = cli.nilai_berkas(cli.muat_soal(), self._tulis(jawab), "uji", True)
        alasan = next(h["alasan"] for h in lap["hasil"] if h["soal_id"] == "RHS-002")
        self.assertEqual(len(alasan), 3, alasan)
        self.assertFalse(any(ch.isdigit() for a in alasan for ch in a), alasan)
        self.assertFalse(any("N·m" in a or "asumsi" in a for a in alasan), alasan)

    def test_set_termuat_dihitung_terpisah(self):
        rahasia = [dict(soal_contoh(), id="RHS-001")]
        rahasia[0].pop("set", None)
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "a.json"), "w", encoding="utf-8") as f:
                json.dump(rahasia, f)
            os.environ["MECAN_SET_TERSEMBUNYI"] = d
            soal = cli.muat_soal()
            self.assertEqual(sum(s["set"] == "tersembunyi" for s in soal), 1)
            lap = cli.nilai_berkas(soal, self._tulis([]), "uji", True)
        self.assertEqual(lap["per_set"]["tersembunyi"]["n"], 1)
        from miganmecan import __version__
        self.assertEqual(lap["versi_miganmecan"], __version__)
        self.assertEqual(lap["per_set"]["terbuka"]["n"], len(soal) - 1)

    def _tulis(self, isi):
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        json.dump(isi, f)
        f.close()
        self.addCleanup(os.unlink, f.name)
        return f.name


class TestNilaiBerkas(unittest.TestCase):
    def test_tidak_dijawab_dihitung_gagal(self):
        soal = cli.muat_soal()
        k = 7500 / (2 * 3.141592653589793 * 1450 / 60)
        jawab = [{"soal_id": "MEK-001", "nilai": k, "satuan": "N·m", "status": "asumsi", "sumber": "torsi_nm"}]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(jawab, f)
        try:
            lap = cli.nilai_berkas(soal, f.name, "uji", True)
        finally:
            os.unlink(f.name)
        self.assertEqual(lap["n"], len(soal))
        self.assertEqual(lap["lulus"], 1)
        self.assertEqual(len(lap["wilson95"]), 2)
        self.assertEqual(lap["sidik_soal"], cli.sidik_soal(soal))
        self.assertIn("terbuka", lap["per_set"])

    def test_berkas_jawaban_salah_bentuk(self):
        soal = cli.muat_soal()
        for isi in ({"soal_id": "MEK-001"}, [{"nilai": 1}], ["MEK-001"]):
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
                json.dump(isi, f)
            try:
                with self.assertRaisesRegex(ValueError, "daftar objek"):
                    cli.nilai_berkas(soal, f.name, "uji", True)
            finally:
                os.unlink(f.name)

    def test_kunci_json_ganda_ditolak(self):
        soal = cli.muat_soal()
        teks = '[{"soal_id":"MEK-001","nilai":0,"nilai":49.3929,"satuan":"N·m","status":"asumsi","sumber":"P=T*w"}]'
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            f.write(teks)
        try:
            with self.assertRaisesRegex(ValueError, "kunci JSON ganda"):
                cli.nilai_berkas(soal, f.name, "uji", True)
        finally:
            os.unlink(f.name)

    def test_soal_id_ganda_ditolak(self):
        soal = cli.muat_soal()
        j = {"soal_id": "MEK-001", "nilai": 1.0, "satuan": "N·m", "status": "asumsi", "sumber": "x"}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump([j, j], f)
        try:
            with self.assertRaises(ValueError):
                cli.nilai_berkas(soal, f.name, "uji", True)
        finally:
            os.unlink(f.name)


if __name__ == "__main__":
    unittest.main()
