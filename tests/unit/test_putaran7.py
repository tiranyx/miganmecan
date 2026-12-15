"""Round-7 adversarial review: each test reproduces one attack that used to pass (or a correct text that used
to be refused). Written red first; expected values are hand calculations noted in the comments."""
import copy
import math
import os
import sys
import tempfile
import unittest
from datetime import date

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "src"))

import evals.__main__ as cli  # noqa: E402
from miganmecan import daftar_io, lembar, pengadaan, sampel  # noqa: E402

DASAR = {s["id"]: s for s in cli.muat_soal()}


def turunan(id_, **ubah):
    s = copy.deepcopy(DASAR[id_])
    s["id"] = "X-" + id_
    s.update(ubah)
    return s


def tanpa_crash(tes, fn, *args):
    """Call fn; an exception is a test FAILURE (the behaviour under test is 'never raises'), not an ERROR."""
    try:
        return fn(*args)
    except Exception as e:  # noqa: BLE001
        tes.fail(f"{fn.__name__} crash: {type(e).__name__}: {e}")


def pesan(s, tes=None):
    """Messages of `periksa` for one problem, without the per-role minimum count."""
    hasil = tanpa_crash(tes, cli.periksa, [s]) if tes else cli.periksa([s])
    return [g for g in hasil if not g.startswith("peran ")]


class _Dasar(unittest.TestCase):
    def tolak(self, s, kata=None):
        g = pesan(s)
        self.assertTrue(g, f"harus ditolak: {s['soal']}")
        if kata:
            self.assertTrue(any(kata in m for m in g), g)

    def lolos(self, s):
        self.assertEqual(pesan(s), [], s["soal"])


class TestTanpaDimensi(_Dasar):
    """1. A dimensionless snippet needs a word and must not be followed by %, a count word or a unit."""

    def test_pasang_kutub(self):
        # 2 pole PAIRS = 4 poles: 120·50/4 = 1500 rpm, so key 3000 must not pass.
        s = turunan("MKT-001", soal="Motor induksi 2 pasang kutub disuplai VFD pada 50 Hz (setelan terukur di panel). "
                    "Berapa kecepatan sinkronnya?", masukan={"frekuensi_hz": 50, "jumlah_kutub": 2},
                    tertulis={"frekuensi_hz": "50 Hz", "jumlah_kutub": "2"}, kunci_tangan=3000.0)
        self.tolak(s, "jumlah_kutub")
        s["tertulis"] = {"frekuensi_hz": "50 Hz", "jumlah_kutub": "induksi 2"}
        self.tolak(s, "jumlah_kutub")
        # a bare number is not enough even when the next word is harmless: '4' in '4 kutub' must be written as '4 kutub'
        s = turunan("MKT-001", tertulis={"frekuensi_hz": "50 Hz", "jumlah_kutub": "4"})
        self.tolak(s, "harus memuat kata")

    def test_diikuti_persen_atau_pengali(self):
        teks = "Motor 7,5 kW (daya keluar, pelat nama) 380 V, faktor daya 0,85, efisiensi 0,9{} (pelat nama). Berapa arus beban penuh?"
        for ekor in (" %", "%", " persen", " kali", " lusin", " ribu", " juta", " rb", " x", " kW"):
            self.tolak(turunan("LIS-001", soal=teks.format(ekor)), "efisiensi")

    def test_potongan_sah_tetap_lolos(self):
        for sid in DASAR:
            self.lolos(turunan(sid))


class TestAngkaSebelumPotongan(_Dasar):
    """2. '1 120 N' read as 120 N, '1/2 m' read as 2 m, '2 × 3 kN' read as 3 kN."""

    def test_pemisah_ribuan_spasi(self):
        for spasi in (" ", " ", " ", " "):
            s = turunan("MEK-005", soal=DASAR["MEK-005"]["soal"].replace("gaya gesek 120 N", f"gaya gesek 1{spasi}120 N"))
            self.tolak(s, "gaya_n")

    def test_pecahan_dan_perkalian(self):
        s = turunan("MKT-002", soal="Ulir dengan pitch 1/2 m berputar 60 rpm; fraksi maju benda 0,8 (asumsi, belum diukur). "
                    "Berapa kecepatan maju benda?", masukan={"pitch_m": 2, "n_rpm": 60, "fraksi_maju": 0.8},
                    tertulis={"pitch_m": "2 m", "n_rpm": "60 rpm", "fraksi_maju": "fraksi maju benda 0,8"},
                    kunci_tangan=1.6, metamorfik=[])
        self.tolak(s, "pitch_m")
        teks = DASAR["MEK-004"]["soal"]
        for depan in ("2 × ", "2×", "2 x ", "2x ", "2 X ", "2 · ", "2 * ", "6 ÷ "):
            self.tolak(turunan("MEK-004", soal=teks.replace("ekuivalen 3 kN", f"ekuivalen {depan}3 kN")), "beban_ekuivalen")


class TestSatuanDiminta(_Dasar):
    """3. The text may ask for a unit in several ways; a request that disagrees with `satuan` is refused."""

    def test_permintaan_tidak_cocok(self):
        t1, t2 = DASAR["MEK-001"]["soal"], DASAR["MEK-002"]["soal"]
        kasus = [("MEK-001", t1.replace("torsi poros?", "torsi poros dalam satuan kN·m?")),
                 ("MEK-002", t2.replace("diameter minimum?", "diameter minimum (mm)?")),
                 ("MEK-002", t2.replace("diameter minimum?", "diameter minimum [mm]?")),
                 ("MEK-002", t2.replace("diameter minimum?", "diameter minimum dalam milimeter?")),
                 ("MEK-002", t2.replace("diameter minimum?", "diameter minimum dalam millimeter?")),
                 ("MEK-002", t2.replace("diameter minimum?", "diameter minimum dalam sentimeter?")),
                 ("MEK-001", t1.replace("torsi poros?", "torsi poros dalam kilonewton meter?")),
                 ("MEK-001", t1.replace("torsi poros?", "torsi poros dalam satuan newton?")),
                 ("MEK-001", t1.replace("torsi poros?", "torsi poros (kNm)?")),
                 ("MKT-003", DASAR["MKT-003"]["soal"].replace("total?", "total dalam menit?")),
                 ("LIS-001", DASAR["LIS-001"]["soal"].replace("beban penuh?", "beban penuh dalam volt?"))]
        for sid, teks in kasus:
            self.tolak(turunan(sid, soal=teks), "meminta")

    def test_permintaan_cocok_lolos(self):
        t1 = DASAR["MEK-001"]["soal"]
        for teks in (t1.replace("torsi poros?", "torsi poros dalam newton meter?"),
                     t1.replace("torsi poros?", "torsi poros dalam satuan newton-meter?"),
                     t1.replace("torsi poros?", "torsi poros (N·m)?"),
                     t1.replace("torsi poros?", "torsi poros dalam Nm?")):
            self.lolos(turunan("MEK-001", soal=teks))
        self.lolos(turunan("MKT-003", soal=DASAR["MKT-003"]["soal"].replace("total?", "total dalam detik?")))
        self.lolos(turunan("MEK-002", soal=DASAR["MEK-002"]["soal"].replace("minimum?", "minimum dalam meter?")))


SOAL_MEK1 = "Motor menggerakkan poros dengan daya 7,5 kW ({}) pada 1450 rpm. Berapa torsi poros?"
HITUNG_SEMUA = {"status_masukan": {"daya_kw_": "hitung", "n_rpm": "hitung"}, "status_maks": "hitung"}


class TestKataStatus(_Dasar):
    """4. Synonyms of asumsi/target count both ways; word boundaries keep 'tanggapan' from counting as 'anggap'."""

    def test_sinonim_asumsi_dan_target(self):
        for kata in ("dianggap, belum ada data pelat nama", "perkiraan kasar", "diperkirakan", "estimasi awal",
                     "ditaksir", "kira-kira", "menganggap pelat nama", "sasaran pemakai", "ditargetkan"):
            self.tolak(turunan("MEK-001", soal=SOAL_MEK1.format(kata), **HITUNG_SEMUA), "menyebut")
            st = "target" if ("sasaran" in kata or "target" in kata) else "asumsi"
            sah = turunan("MEK-001", soal=SOAL_MEK1.format(kata), status_masukan={"daya_kw_": st, "n_rpm": "hitung"})
            self.lolos(sah)

    def test_batas_kata(self):
        self.lolos(turunan("MEK-001", soal=SOAL_MEK1.format("data pelat nama, tanggapan pemasok"), **HITUNG_SEMUA))

    def test_ukuran_bukan_ukur(self):
        s = turunan("MEK-002", soal="Poros pejal ukuran standar menerima torsi 500 N·m (hasil hitung). Tegangan geser izin "
                    "40 MPa (asumsi screening). Berapa diameter minimum?",
                    status_masukan={"torsi_nm_": "ukur", "tegangan_geser_izin_pa": "asumsi"})
        self.tolak(s, "ukur")
        s["soal"] = s["soal"].replace("(hasil hitung)", "(hasil pengukuran)")
        self.lolos(s)


class TestKalibrasiBukanStatus(_Dasar):
    """5. 'alat yang sudah dikalibrasi' and 'kalibrasi belum ada' do not name a calibrated input."""

    def test_alat_dikalibrasi(self):
        teks = "Motor induksi 4 kutub disuplai VFD pada 50 Hz (terukur dengan {} yang sudah dikalibrasi). Berapa kecepatan sinkronnya?"
        for alat in ("alat", "instrumen", "sensor", "timbangan"):
            self.lolos(turunan("MKT-001", soal=teks.format(alat)))

    def test_negasi_sesudah_kata(self):
        for ekor in ("kalibrasi belum ada", "kalibrasi tidak ada", "kalibrasi tidak tersedia", "kalibrasi tidak dilakukan"):
            self.lolos(turunan("MEK-001", soal=SOAL_MEK1.format("asumsi; " + ekor)))
        self.tolak(turunan("MEK-001", soal=SOAL_MEK1.format("asumsi; hasil kalibrasi")), "kalibrasi")


class TestAlias(_Dasar):
    """6. 'Nm', 'kNm', 'detik', 'menit', 'jam' and 'X per jam' read as their units."""

    def test_alias_lolos(self):
        m2 = DASAR["MEK-002"]
        self.lolos(turunan("MEK-002", soal=m2["soal"].replace("500 N·m", "500 Nm"),
                           tertulis={**m2["tertulis"], "torsi_nm_": "500 Nm"}))
        self.lolos(turunan("MEK-002", soal=m2["soal"].replace("500 N·m", "0,5 kNm"),
                           tertulis={**m2["tertulis"], "torsi_nm_": "0,5 kNm"}))
        self.lolos(turunan("MAN-002", soal="Dalam satu lajur selalu ada 20 benda (asumsi) dan waktu tinggal 30 detik (hitung). "
                           "Berapa laju benda per jam?", tertulis={"butir_dalam_jalur": "20 benda", "waktu_tinggal_s_": "30 detik"}))
        m3 = DASAR["MAN-003"]
        self.lolos(turunan("MAN-003", soal=m3["soal"].replace("2400 benda/jam", "2400 benda per jam"),
                           tertulis={**m3["tertulis"], "target_butir_per_jam": "2400 benda per jam"}))

    def test_menit_dan_jam_dikali(self):
        # waktu_tinggal_s_ = 30 s: '0,5 menit' = 30 s passes, '30 menit' = 1800 s does not.
        dasar = dict(soal="Dalam satu lajur selalu ada 20 benda (asumsi) dan waktu tinggal {} (hitung). Berapa laju benda per jam?")
        ok = turunan("MAN-002", soal=dasar["soal"].format("0,5 menit"), tertulis={"butir_dalam_jalur": "20 benda", "waktu_tinggal_s_": "0,5 menit"})
        self.lolos(ok)
        salah = turunan("MAN-002", soal=dasar["soal"].format("30 menit"), tertulis={"butir_dalam_jalur": "20 benda", "waktu_tinggal_s_": "30 menit"})
        self.tolak(salah, "waktu_tinggal_s_")
        salah = turunan("MAN-002", soal=dasar["soal"].format("30 jam"), tertulis={"butir_dalam_jalur": "20 benda", "waktu_tinggal_s_": "30 jam"})
        self.tolak(salah, "waktu_tinggal_s_")


class TestTidakPernahCrash(unittest.TestCase):
    """7. `periksa` returns messages, never raises."""

    def cek(self, s, kata):
        g = pesan(s, self)
        self.assertTrue(any(kata in m for m in g), g)

    def test_kunci_nol_dengan_metamorfik(self):
        m5 = DASAR["MEK-005"]
        s = turunan("MEK-005", masukan={**m5["masukan"], "gaya_n": 0}, soal=m5["soal"].replace("120 N", "0 N"),
                    tertulis={**m5["tertulis"], "gaya_n": "0 N"}, kunci_tangan=0.0)
        self.cek(s, "kunci oracle 0")

    def test_fungsi_oracle_bukan_teks(self):
        self.cek(turunan("MEK-001", fungsi_oracle=5), "fungsi_oracle harus teks")

    def test_metamorfik_kunci_asing(self):
        self.cek(turunan("MEK-001", metamorfik=[{"ubah": {"tidak_ada": 2}, "rasio": 2}]), "bukan masukan angka")

    def test_oracle_error_di_relasi_metamorfik(self):
        # scaling the shaft diameter ×10 makes it larger than the screw: the calculator raises ValueError
        self.cek(turunan("MAN-001", metamorfik=[{"ubah": {"diameter_poros_m": 10}, "rasio": 1}]), "X-MAN-001")

    def test_bentuk_rusak_lain(self):
        for ubah in ({"metamorfik": "x"}, {"metamorfik": [None]}, {"masukan": []}, {"tertulis": None},
                     {"toleransi_rel": "0,01"}, {"soal": None}, {"id": ["a"]}):
            g = tanpa_crash(self, cli.periksa, [turunan("MEK-001", **ubah)])
            self.assertTrue(g, ubah)
        self.assertTrue(tanpa_crash(self, cli.periksa, [None]))


class TestLembar(unittest.TestCase):
    """8. Collinear overlap with decimal coordinates, numbers as int and text, huge integers."""

    J = {k: "x" for k in lembar.WAJIB_JUDUL} | {"skala": "1:5"}

    def L(self, balon, bom=None):
        return {"judul": dict(self.J), "pandangan": [{"nama": "depan", "skala": "1:5", "dimensi": 3, "balon": balon}],
                "bom": bom if bom is not None else [{"no": b["no"]} for b in balon]}

    def test_segaris_desimal(self):
        self.assertTrue(lembar.bersilangan(((0.1, 0.1), (0.7, 0.3)), ((0.4, 0.2), (1.0, 0.4))))
        self.assertFalse(lembar.bersilangan(((0.1, 0.1), (0.7, 0.3)), ((0.7, 0.3), (1.0, 0.4))))   # end to end
        a = {"no": 1, "titik": [0.1, 0.1], "label": [0.7, 0.3]}
        b = {"no": 2, "titik": [0.4, 0.2], "label": [1.0, 0.4]}
        self.assertTrue(any("bertumpuk" in m for m in lembar.cek_lembar(self.L([a, b]))))

    def test_nomor_teks_dan_angka_sama(self):
        l = self.L([{"no": 1, "titik": [0, 0], "label": [1, 1]}, {"no": "1", "titik": [5, 0], "label": [6, 1]}], bom=[{"no": 1}])
        self.assertTrue(any("ganda" in m for m in lembar.cek_lembar(l)))
        l = self.L([{"no": 1, "titik": [0, 0], "label": [1, 1]}], bom=[{"no": " 1 "}])
        self.assertEqual(lembar.cek_lembar(l), [])

    def test_bom_nomor_ganda(self):
        l = self.L([{"no": 1, "titik": [0, 0], "label": [1, 1]}], bom=[{"no": 1}, {"no": "1"}])
        self.assertTrue(any("BOM" in m and "ganda" in m for m in lembar.cek_lembar(l)))

    def test_bilangan_raksasa(self):
        l = self.L([{"no": 1, "titik": [10 ** 400, 0], "label": [0, 1]}])
        self.assertTrue(any("angka hingga" in m for m in tanpa_crash(self, lembar.cek_lembar, l)))


TGL = date(2026, 12, 10)
BELI = {"kode": "K1", "nama": "Bantalan", "spesifikasi": "UCP205", "qty": 4, "satuan": "pcs", "jenis": "beli",
        "sumber": ["Toko A", "Toko B", "Toko C"], "harga": {"nilai": 1000, "tanggal": "2026-12-01", "status": "asumsi"},
        "lead_time_hari": 3}


class TestPengadaan(unittest.TestCase):
    """9. CSV duplicate columns, '0.125', class written on a made part, filler-only reasons."""

    def tulis(self, isi):
        f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        f.write(isi)
        f.close()
        self.addCleanup(os.remove, f.name)
        return f.name

    def test_kolom_ganda(self):
        p = self.tulis("kode,nama,spesifikasi,qty,satuan,jenis,sumber,sumber\nK1,B,UCP205,4,pcs,beli,Toko A,Toko A;Toko B;Toko C\n")
        with self.assertRaises(ValueError):
            pengadaan.baca_csv(p)

    def test_angka_csv(self):
        self.assertEqual(pengadaan._angka_csv("0.125"), 0.125)
        self.assertEqual(pengadaan._angka_csv("0,125"), 0.125)
        self.assertEqual(pengadaan._angka_csv("-0.125"), -0.125)
        self.assertEqual(pengadaan._angka_csv("1234.567"), 1234.567)
        for ambigu in ("1.500", "60.325", "1,500", "-2.000"):
            self.assertEqual(pengadaan._angka_csv(ambigu), ambigu)

    def test_kelas_tertulis_di_part_buatan(self):
        part = {"kode": "R1", "nama": "Kaki", "spesifikasi": "hollow 50x50x2", "qty": 1, "satuan": "pcs",
                "jenis": "potong", "material": "SS400", "kelas_ketersediaan": "A"}
        self.assertTrue(any("kelas_ketersediaan" in m for m in pengadaan.cek_bom([part], TGL)))
        self.assertEqual(pengadaan.cek_bom(pengadaan.tandai([{**part, "kelas_ketersediaan": None}]), TGL), [])

    def test_teks_pengisi_tidak_dihitung(self):
        c = {**BELI, "sumber": ["Toko A"], "alasan_c": "ㅤﾠ"}
        self.assertTrue(any("alasan_c" in m for m in pengadaan.cek_bom([c], TGL)))
        b = {**BELI, "sumber": ["Toko A", "Toko B"], "pengganti": "ㅤ"}
        self.assertTrue(any("pengganti" in m for m in pengadaan.cek_bom([b], TGL)))


def _cdf(k, n, p):
    """Independent binomial cdf (exact integer binomials) for checking the tails."""
    if k < 0:
        return 0.0
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(min(k, n) + 1))


class TestRankSelang(unittest.TestCase):
    """10. Each tail ≤ α/2 whenever an interval is returned."""

    def test_rank_1_pun_terlalu_tinggi(self):
        # lower tail at rank 1 = (1 - 0,1)^19 = 0,135 > α/2 = 0,1  -> no interval
        self.assertIsNone(sampel.rank_selang(19, 0.1, 0.8))

    def test_sapu_kedua_ekor(self):
        for p in (0.1, 0.5, 0.9):
            for c in (0.8, 0.9, 0.95):
                a2 = (1 - c) / 2
                for n in range(1, 200):
                    r = sampel.rank_selang(n, p, c)
                    if r is None:
                        continue
                    l, u = r
                    self.assertLessEqual(_cdf(l - 1, n, p), a2 + 1e-12, (n, p, c, r))
                    self.assertLessEqual(1 - _cdf(u - 1, n, p), a2 + 1e-12, (n, p, c, r))


class TestDaftarIO(unittest.TestCase):
    """11. Duplicate tags and a bool spare fraction are refused."""

    def test_tag_ganda(self):
        with self.assertRaises(ValueError):
            daftar_io.jumlah_io([{"tag": "M1", "jenis": "DI", "jumlah": 2}, {"tag": "M1", "jenis": "DI", "jumlah": 2}], {})

    def test_cadangan_bool(self):
        for c in (True, False, "0,2", None):
            with self.assertRaises(ValueError):
                daftar_io.kapasitas_dengan_cadangan(10, c)


if __name__ == "__main__":
    unittest.main()
