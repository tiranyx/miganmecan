"""Readability of a drawing sheet and availability of purchased parts (RISET-006). Written red first."""
import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from miganmecan import lembar, pengadaan  # noqa: E402

JUDUL = {"nama_part": "Rangka konveyor", "nomor": "KV-100", "revisi": "A", "skala": "1:20", "proyeksi": "ISO-E",
         "satuan": "mm", "material": "S275 / SS400", "toleransi_umum": "ISO 2768-m", "penggambar": "agen-mekanik",
         "pemeriksa": "insinyur", "status": "DRAF"}


def lembar_baik():
    return {"judul": dict(JUDUL),
            "pandangan": [{"nama": "Tampak depan", "skala": "1:20", "dimensi": 12,
                           "balon": [{"no": 1, "titik": (100, 100), "label": (100, 300)},
                                     {"no": 2, "titik": (200, 100), "label": (200, 300)},
                                     {"no": 3, "titik": (300, 100), "label": (300, 300)}]}],
            "bom": [{"no": 1}, {"no": 2}, {"no": 3}]}


class TestSilang(unittest.TestCase):
    def test_garis_bersilangan(self):
        self.assertTrue(lembar.bersilangan(((0, 0), (10, 10)), ((0, 10), (10, 0))))

    def test_garis_sejajar_dan_bersentuhan_ujung(self):
        self.assertFalse(lembar.bersilangan(((0, 0), (10, 0)), ((0, 5), (10, 5))))
        self.assertFalse(lembar.bersilangan(((0, 0), (10, 10)), ((10, 10), (20, 0))))


class TestCekLembar(unittest.TestCase):
    def test_lembar_baik_lolos(self):
        self.assertEqual(lembar.cek_lembar(lembar_baik()), [])

    def test_tidak_berskala_ditolak(self):
        for skala in ("tidak berskala", "NTS", "", None, "1:0"):
            l = lembar_baik()
            l["judul"]["skala"] = skala
            self.assertTrue(any("skala" in m for m in lembar.cek_lembar(l)), skala)

    def test_kepala_gambar_kurang(self):
        l = lembar_baik()
        del l["judul"]["toleransi_umum"]
        self.assertTrue(any("toleransi_umum" in m for m in lembar.cek_lembar(l)))

    def test_balon_terlalu_banyak_dan_bersilangan(self):
        l = lembar_baik()
        # 14 balloons lined up at the top, leaders fanning to points in mixed order: the old failure.
        titik_x = [60, 600, 120, 540, 180, 480, 240, 420, 300, 360, 30, 650, 90, 570]
        l["pandangan"][0]["balon"] = [{"no": i + 1, "titik": (x, 500), "label": (40 * i + 40, 0)} for i, x in enumerate(titik_x)]
        l["bom"] = [{"no": i + 1} for i in range(14)]
        pesan = lembar.cek_lembar(l)
        self.assertTrue(any("balon" in m and "14" in m for m in pesan))
        self.assertTrue(any("bersilangan" in m for m in pesan))

    def test_balon_dan_bom_harus_cocok(self):
        l = lembar_baik()
        l["bom"].append({"no": 4})
        l["pandangan"][0]["balon"].append({"no": 9, "titik": (400, 100), "label": (400, 300)})
        pesan = lembar.cek_lembar(l)
        self.assertTrue(any("9" in m and "BOM" in m for m in pesan))
        self.assertTrue(any("4" in m and "balon" in m for m in pesan))

    def test_tiap_tampak_wajib_berskala(self):
        l = lembar_baik()
        del l["pandangan"][0]["skala"]
        self.assertTrue(any("tiap tampak wajib berskala" in m for m in lembar.cek_lembar(l)))

    def test_nomor_balon_ganda_dalam_satu_tampak(self):
        l = lembar_baik()
        l["pandangan"][0]["balon"][1]["no"] = 1
        self.assertTrue(any("ganda" in m for m in lembar.cek_lembar(l)))

    def test_garis_segaris_bertumpuk(self):
        self.assertTrue(lembar.bersilangan(((0, 0), (10, 0)), ((5, 0), (15, 0))))
        self.assertTrue(lembar.bersilangan(((0, 0), (0, 10)), ((0, 2), (0, 4))))
        self.assertFalse(lembar.bersilangan(((0, 0), (10, 0)), ((10, 0), (20, 0))))   # end to end
        self.assertFalse(lembar.bersilangan(((0, 0), (10, 0)), ((11, 0), (20, 0))))

    def test_lembar_tanpa_tampak_dan_koordinat_tak_hingga(self):
        l = lembar_baik()
        l["pandangan"] = []
        self.assertTrue(any("tanpa tampak" in m for m in lembar.cek_lembar(l)))
        l = lembar_baik()
        l["pandangan"][0]["balon"][0]["titik"] = (float("nan"), 100)
        self.assertTrue(any("angka hingga" in m for m in lembar.cek_lembar(l)))

    def test_data_rusak_jadi_pesan_bukan_crash(self):
        for ubah in (lambda l: l["pandangan"][0]["balon"][0].update(titik=None),
                     lambda l: l["pandangan"][0]["balon"][0].pop("titik"),
                     lambda l: l["pandangan"][0]["balon"][0].update(no=[1]),
                     lambda l: l["pandangan"][0]["balon"].append(None),
                     lambda l: l.update(bom={"no": 1}),
                     lambda l: l["bom"].append({"no": [2]}),
                     lambda l: l.update(judul=None),
                     lambda l: l["pandangan"].append("teks")):
            l = lembar_baik()
            ubah(l)
            self.assertTrue(lembar.cek_lembar(l))
        self.assertEqual(lembar.cek_lembar(None), ["lembar harus objek"])

    def test_pandangan_tanpa_dimensi(self):
        l = lembar_baik()
        l["pandangan"][0]["dimensi"] = 0
        self.assertTrue(any("dimensi" in m for m in lembar.cek_lembar(l)))


TGL = date(2026, 12, 13)


def item_beli(**ubah):
    i = {"kode": "BRG-01", "nama": "Bantalan duduk", "spesifikasi": "UCP205 (poros 25 mm)", "qty": 4, "satuan": "pcs",
         "jenis": "beli", "sumber": ["toko teknik A", "marketplace B", "distributor C"],
         "harga": {"nilai": 120000, "tanggal": "2026-12-01", "status": "asumsi"}, "lead_time_hari": 3}
    i.update(ubah)
    return i


class TestKelasKetersediaan(unittest.TestCase):
    def test_kelas(self):
        self.assertEqual(pengadaan.kelas_ketersediaan(item_beli()), "A")
        self.assertEqual(pengadaan.kelas_ketersediaan(item_beli(sumber=["toko A", "toko B"])), "B")
        self.assertEqual(pengadaan.kelas_ketersediaan(item_beli(lead_time_hari=30)), "C")
        self.assertEqual(pengadaan.kelas_ketersediaan(item_beli(bekas=True)), "C")
        self.assertEqual(pengadaan.kelas_ketersediaan(item_beli(impor=True)), "C")
        self.assertEqual(pengadaan.kelas_ketersediaan(item_beli(sumber=["satu toko"])), "C")


class TestCekBom(unittest.TestCase):
    def test_bom_baik_lolos(self):
        self.assertEqual(pengadaan.cek_bom([item_beli()], TGL), [])

    def test_sumber_kurang_dari_dua(self):
        pesan = pengadaan.cek_bom([item_beli(sumber=["satu toko"], alasan_c="")], TGL)
        self.assertTrue(any("sumber" in m for m in pesan))

    def test_sumber_ganda_dihitung_sekali(self):
        self.assertEqual(pengadaan.kelas_ketersediaan(item_beli(sumber=["Toko A", "toko a ", "TOKO A"])), "C")

    def test_harga_kedaluwarsa_atau_tanpa_tanggal(self):
        self.assertTrue(any("harga" in m for m in pengadaan.cek_bom([item_beli(harga={"nilai": 1, "tanggal": "2026-01-01", "status": "asumsi"})], TGL)))
        self.assertTrue(any("harga" in m for m in pengadaan.cek_bom([item_beli(harga={"nilai": 1})], TGL)))

    def test_kelas_b_wajib_pengganti_kelas_c_wajib_alasan(self):
        b = pengadaan.cek_bom([item_beli(sumber=["toko A", "toko B"])], TGL)
        self.assertTrue(any("pengganti" in m for m in b))
        self.assertEqual(pengadaan.cek_bom([item_beli(sumber=["toko A", "toko B"], pengganti="UCF205")], TGL), [])
        c = pengadaan.cek_bom([item_beli(bekas=True)], TGL)
        self.assertTrue(any("kelas C" in m for m in c))
        self.assertEqual(pengadaan.cek_bom([item_beli(bekas=True, alasan_c="sementara untuk uji bangku")], TGL), [])

    def test_spesifikasi_kabur(self):
        for s in ("", "sejenis", "bekas seadanya", "menyesuaikan"):
            self.assertTrue(any("spesifikasi" in m for m in pengadaan.cek_bom([item_beli(spesifikasi=s)], TGL)), s)

    def test_part_buatan_wajib_material_dan_bahan_stok(self):
        buat = {"kode": "RG-01", "nama": "Kaki rangka", "spesifikasi": "hollow 50x50x2,3 L=720", "qty": 4, "satuan": "pcs",
                "jenis": "potong"}
        pesan = pengadaan.cek_bom([buat], TGL)
        self.assertTrue(any("material" in m for m in pesan))
        buat["material"] = "SS400"
        self.assertEqual(pengadaan.cek_bom([buat], TGL), [])

    def test_qty_dan_jenis_sah(self):
        self.assertTrue(any("qty" in m for m in pengadaan.cek_bom([item_beli(qty=0)], TGL)))
        self.assertTrue(any("jenis" in m for m in pengadaan.cek_bom([item_beli(jenis="ambil")], TGL)))

    def test_sumber_harus_daftar(self):
        item = item_beli(sumber="Toko Sinar")
        self.assertEqual(pengadaan.kelas_ketersediaan(item), "C")
        self.assertTrue(any("sumber harus daftar" in m for m in pengadaan.cek_bom([item], TGL)))

    def test_lead_time_negatif_tak_hingga_nan(self):
        for lead in (-5, float("-inf"), float("inf")):
            item = item_beli(lead_time_hari=lead)
            self.assertEqual(pengadaan.kelas_ketersediaan(item), "C", lead)
            self.assertTrue(any("lead_time_hari" in m for m in pengadaan.cek_bom([item], TGL)), lead)
        self.assertEqual(pengadaan.kelas_ketersediaan(item_beli(lead_time_hari=float("nan"))), "C")
        self.assertEqual(pengadaan.kelas_ketersediaan(item_beli(lead_time_hari=None)), "C")

    def test_harga_tak_hingga(self):
        for v in (float("nan"), float("inf")):
            pesan = pengadaan.cek_bom([item_beli(harga={"nilai": v, "tanggal": "2026-12-01", "status": "asumsi"})], TGL)
            self.assertTrue(any("harga.nilai" in m for m in pesan), v)

    def test_tanda_baca_tidak_menambah_sumber(self):
        self.assertEqual(pengadaan.sumber_unik(item_beli(sumber=["Toko A", "Toko A.", "toko-a"])), 1)

    def test_kelas_c_dengan_alasan_boleh_satu_sumber(self):
        item = item_beli(sumber=["satu toko"], alasan_c="satu-satunya pemasok; pengganti dicari sebelum produksi")
        self.assertEqual(pengadaan.kelas_ketersediaan(item), "C")
        self.assertEqual(pengadaan.cek_bom([item], TGL), [])

    def test_kelas_tidak_diisi_tangan(self):
        self.assertTrue(any("ambigu" in m for m in pengadaan.cek_bom([item_beli(kelas="A")], TGL)))
        self.assertTrue(any("hasil hitung" in m for m in pengadaan.cek_bom([item_beli(kelas_ketersediaan="B")], TGL)))
        self.assertEqual(pengadaan.cek_bom([item_beli(kelas_ketersediaan="A")], TGL), [])

    def test_beli_pesan_diperlakukan_sebagai_barang_beli(self):
        item = item_beli(jenis="beli-pesan", sumber=["distributor B"], lead_time_hari=30)
        self.assertEqual(pengadaan.kelas_ketersediaan(item), "C")
        self.assertTrue(any("kelas C" in m for m in pengadaan.cek_bom([item], TGL)))

    def test_ukuran_stok_terdekat(self):
        ok = item_beli(ukuran={"rancang": 60.0, "stok_terdekat": 60.3, "toleransi": 0.5, "satuan": "mm"})
        self.assertEqual(pengadaan.cek_bom([ok], TGL), [])
        jauh = item_beli(ukuran={"rancang": 60.0, "stok_terdekat": 63.5, "toleransi": 0.5, "satuan": "mm"})
        self.assertTrue(any("melebihi toleransi" in m for m in pengadaan.cek_bom([jauh], TGL)))
        rusak = item_beli(ukuran={"rancang": 60.0, "stok_terdekat": 60.3, "toleransi": 0, "satuan": "mm"})
        self.assertTrue(any("toleransi > 0" in m for m in pengadaan.cek_bom([rusak], TGL)))

    def test_bekas_harus_bool_dan_modul_teks(self):
        self.assertTrue(any("bekas harus" in m for m in pengadaan.cek_bom([item_beli(bekas="mungkin")], TGL)))
        self.assertTrue(any("modul harus" in m for m in pengadaan.cek_bom([item_beli(modul="")], TGL)))
        self.assertEqual(pengadaan.cek_bom([None], TGL), ["ada baris BOM yang bukan objek"])
        self.assertEqual(pengadaan.cek_bom({"kode": "x"}, TGL), ["BOM harus daftar baris"])

    def test_tandai_dan_ringkas_per_modul(self):
        baris = [item_beli(modul="penggerak"), item_beli(kode="B2", modul="penggerak", sumber=["a", "b"]),
                 item_beli(kode="B3", modul="rangka", bekas=True)]
        self.assertEqual([b["kelas_ketersediaan"] for b in pengadaan.tandai(baris)], ["A", "B", "C"])
        self.assertEqual(pengadaan.ringkas(baris, per_modul=True),
                         {"penggerak": {"A": 1, "B": 1, "C": 0}, "rangka": {"A": 0, "B": 0, "C": 1}})

    def test_contoh_csv_resmi(self):
        path = os.path.join(os.path.dirname(__file__), "data", "bom-contoh.csv")
        baris = pengadaan.baca_csv(path)
        self.assertEqual([b["kode"] for b in baris],
                         ["SINTETIS-01", "SINTETIS-02", "SINTETIS-03", "SINTETIS-04", "SINTETIS-05"])
        self.assertEqual(pengadaan.cek_bom(baris, TGL), [])
        self.assertEqual([b["kelas_ketersediaan"] for b in pengadaan.tandai(baris)], ["A", "B", "C", None, "A"])
        self.assertEqual(baris[4]["ukuran"], {"rancang": 38.5, "stok_terdekat": 38.6, "toleransi": 0.25, "satuan": "mm"})

    def test_csv_kolom_asing_dan_angka_ambigu(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "a.csv")
            with open(f, "w", encoding="utf-8") as h:
                h.write("kode,nama,spesifikasi,qty,satuan,jenis,kelas\nX,a,b,1,pcs,beli,A\n")
            with self.assertRaisesRegex(ValueError, "ambigu"):
                pengadaan.baca_csv(f)
            with open(f, "w", encoding="utf-8") as h:
                h.write("kode,nama,spesifikasi,qty,satuan,jenis,warna\nX,a,b,1,pcs,beli,merah\n")
            with self.assertRaisesRegex(ValueError, "asing"):
                pengadaan.baca_csv(f)
            with open(f, "w", encoding="utf-8") as h:
                h.write("kode,nama,spesifikasi,qty,satuan,jenis\nX,a,hollow 50x50x2,3,1,pcs,potong\n")
            with self.assertRaisesRegex(ValueError, "tanda kutip"):
                pengadaan.baca_csv(f)
            with open(f, "w", encoding="utf-8") as h:
                h.write("kode,nama,spesifikasi,qty,satuan,jenis,sumber,harga_nilai,harga_tanggal,harga_status,lead_time_hari\n"
                        "X,a,UCP205,1,pcs,beli,a;b;c,1.500,2026-12-01,asumsi,3\n")
            baris = pengadaan.baca_csv(f)
            self.assertEqual(baris[0]["harga"]["nilai"], "1.500")
            self.assertTrue(any("harga.nilai" in m for m in pengadaan.cek_bom(baris, TGL)))

    def test_ringkas(self):
        r = pengadaan.ringkas([item_beli(), item_beli(kode="B2", sumber=["a", "b"]), item_beli(kode="B3", bekas=True)])
        self.assertEqual(r, {"A": 1, "B": 1, "C": 1})


if __name__ == "__main__":
    unittest.main()
