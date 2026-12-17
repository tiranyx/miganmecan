"""Oracle for miganmecan.uji_berdampak: an incremental gate runner.

Purpose (owner rule, 14 Dec 2026): a small revision must not re-run every check from scratch.
Each gate declares its input files (globs) and the gates it depends on. A gate runs again only when:
  - it is new (not in the cache),
  - it failed last time,
  - the sha of its inputs changed,
  - its command changed, or
  - a gate it depends on runs in this round.
Otherwise the cached result is reused. Written BEFORE the module exists (red first).
"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from miganmecan import uji_berdampak as ub  # noqa: E402


def daftar_contoh():
    # A reads a.txt and writes out.txt; B reads out.txt and depends on A; C reads c/**/*.txt (independent)
    return {"gerbang": [
        {"id": "A", "perintah": ["buat", "out"], "masukan": ["a.txt"], "bergantung": []},
        {"id": "B", "perintah": ["cek", "out"], "masukan": ["out.txt"], "bergantung": ["A"]},
        {"id": "C", "perintah": ["cek", "c"], "masukan": ["c/**/*.txt"], "bergantung": []},
    ]}


class Pelaksana:
    """Fake runner: records calls; gate A writes out.txt from a.txt; rc per gate is configurable."""

    def __init__(self, akar, rc=None):
        self.akar = Path(akar)
        self.rc = rc or {}
        self.panggilan = []

    def __call__(self, perintah, cwd):
        self.panggilan.append(list(perintah))
        if perintah == ["buat", "out"]:
            (self.akar / "out.txt").write_text("OUT:" + (self.akar / "a.txt").read_text(), encoding="utf-8")
        return self.rc.get(perintah[1], 0)


class Dasar(unittest.TestCase):
    def setUp(self):
        self.akar = Path(tempfile.mkdtemp())
        (self.akar / "a.txt").write_text("satu", encoding="utf-8")
        (self.akar / "c" / "d").mkdir(parents=True)
        (self.akar / "c" / "d" / "x.txt").write_text("x", encoding="utf-8")
        self.cache = self.akar / ".uji_berdampak" / "cache.json"
        self.daftar = daftar_contoh()

    def tearDown(self):
        shutil.rmtree(self.akar, ignore_errors=True)

    def jalan(self, rc=None, paksa=False):
        p = Pelaksana(self.akar, rc)
        baris = ub.jalankan(self.daftar, self.akar, self.cache, paksa=paksa, pelaksana=p)
        return p, {b["id"]: b for b in baris}


class TestSidik(Dasar):
    def test_isi_berubah_sidik_berubah(self):
        s1 = ub.sidik_masukan(self.akar, ["a.txt"])
        (self.akar / "a.txt").write_text("dua", encoding="utf-8")
        self.assertNotEqual(s1, ub.sidik_masukan(self.akar, ["a.txt"]))

    def test_tetap_bila_sama(self):
        self.assertEqual(ub.sidik_masukan(self.akar, ["a.txt", "c/**/*.txt"]),
                         ub.sidik_masukan(self.akar, ["a.txt", "c/**/*.txt"]))

    def test_glob_rekursif_dan_berkas_baru_terdeteksi(self):
        s1 = ub.sidik_masukan(self.akar, ["c/**/*.txt"])
        (self.akar / "c" / "y.txt").write_text("y", encoding="utf-8")
        self.assertNotEqual(s1, ub.sidik_masukan(self.akar, ["c/**/*.txt"]))

    def test_pola_kosong_tetap_terwakili(self):
        kosong = ub.sidik_masukan(self.akar, ["tidak-ada/*.json"])
        self.assertEqual(len(kosong), 64)
        (self.akar / "tidak-ada").mkdir()
        (self.akar / "tidak-ada" / "z.json").write_text("{}", encoding="utf-8")
        self.assertNotEqual(kosong, ub.sidik_masukan(self.akar, ["tidak-ada/*.json"]))

    def test_nama_berkas_ikut_sidik(self):
        s1 = ub.sidik_masukan(self.akar, ["c/**/*.txt"])
        (self.akar / "c" / "d" / "x.txt").rename(self.akar / "c" / "d" / "w.txt")
        self.assertNotEqual(s1, ub.sidik_masukan(self.akar, ["c/**/*.txt"]))


class TestValidasi(unittest.TestCase):
    def test_siklus_ditolak(self):
        d = {"gerbang": [{"id": "A", "perintah": ["x"], "masukan": [], "bergantung": ["B"]},
                         {"id": "B", "perintah": ["y"], "masukan": [], "bergantung": ["A"]}]}
        with self.assertRaises(ValueError):
            ub.urutan(d)

    def test_hulu_tidak_dikenal_ditolak(self):
        d = {"gerbang": [{"id": "A", "perintah": ["x"], "masukan": [], "bergantung": ["Z"]}]}
        with self.assertRaises(ValueError):
            ub.urutan(d)

    def test_id_ganda_ditolak(self):
        d = {"gerbang": [{"id": "A", "perintah": ["x"], "masukan": [], "bergantung": []},
                         {"id": "A", "perintah": ["y"], "masukan": [], "bergantung": []}]}
        with self.assertRaises(ValueError):
            ub.urutan(d)

    def test_perintah_kosong_ditolak(self):
        d = {"gerbang": [{"id": "A", "perintah": [], "masukan": [], "bergantung": []}]}
        with self.assertRaises(ValueError):
            ub.urutan(d)

    def test_urutan_hulu_dulu_dan_stabil(self):
        d = {"gerbang": [{"id": "B", "perintah": ["b"], "masukan": [], "bergantung": ["A"]},
                         {"id": "C", "perintah": ["c"], "masukan": [], "bergantung": []},
                         {"id": "A", "perintah": ["a"], "masukan": [], "bergantung": []}]}
        u = ub.urutan(d)
        self.assertLess(u.index("A"), u.index("B"))
        self.assertEqual(u, ub.urutan(d))


class TestJalankan(Dasar):
    def test_pertama_semua_jalan_lalu_tidak_ada(self):
        p, b = self.jalan()
        self.assertEqual(len(p.panggilan), 3)
        self.assertTrue(all(r["dijalankan"] for r in b.values()))
        self.assertEqual(b["A"]["alasan"], "baru")
        p2, b2 = self.jalan()
        self.assertEqual(p2.panggilan, [])
        self.assertTrue(all(r["alasan"] == "sama" for r in b2.values()))

    def test_hanya_yang_terdampak_jalan(self):
        self.jalan()
        (self.akar / "a.txt").write_text("dua", encoding="utf-8")
        p, b = self.jalan()
        self.assertEqual(b["A"]["alasan"], "masukan_berubah")
        self.assertTrue(b["B"]["dijalankan"])
        self.assertIn(b["B"]["alasan"], ("hulu_dijalankan", "masukan_berubah"))
        self.assertFalse(b["C"]["dijalankan"])
        self.assertEqual(b["C"]["alasan"], "sama")
        self.assertEqual(len(p.panggilan), 2)

    def test_sidik_hilir_dicatat_setelah_hulu_menulis(self):
        self.jalan()
        p, b = self.jalan()  # nothing changed: B must not re-run because A rewrote out.txt in round 1
        self.assertEqual(p.panggilan, [])

    def test_gagal_diulang_dan_hilir_dilewati(self):
        p, b = self.jalan(rc={"out": 1})  # both A ("buat out") and B ("cek out") use key "out"
        self.assertEqual(b["A"]["rc"], 1)
        self.assertFalse(b["B"]["dijalankan"])
        self.assertEqual(b["B"]["alasan"], "hulu_gagal")
        p2, b2 = self.jalan()
        self.assertEqual(b2["A"]["alasan"], "gagal_sebelumnya")
        self.assertTrue(b2["B"]["dijalankan"])
        self.assertFalse(b2["C"]["dijalankan"])

    def test_perintah_berubah_diulang(self):
        self.jalan()
        self.daftar["gerbang"][2]["perintah"] = ["cek", "c", "--ketat"]
        p, b = self.jalan()
        self.assertEqual(b["C"]["alasan"], "perintah_berubah")
        self.assertEqual(p.panggilan, [["cek", "c", "--ketat"]])

    def test_paksa_semua(self):
        self.jalan()
        p, b = self.jalan(paksa=True)
        self.assertEqual(len(p.panggilan), 3)

    def test_cache_berkas_json_terbaca(self):
        self.jalan()
        data = json.loads(self.cache.read_text(encoding="utf-8"))
        self.assertEqual(set(data), {"A", "B", "C"})
        for v in data.values():
            self.assertEqual(len(v["sidik"]), 64)
            self.assertEqual(v["rc"], 0)
            self.assertIn("perintah", v)
            self.assertIn("waktu", v)

    def test_rencana_tanpa_menjalankan(self):
        self.jalan()
        (self.akar / "c" / "d" / "x.txt").write_text("xx", encoding="utf-8")
        r = {x["id"]: x for x in ub.rencana(self.daftar, self.akar, ub.muat_cache(self.cache))}
        self.assertEqual([k for k, v in r.items() if v["jalankan"]], ["C"])


class TestRencanaHulu(Dasar):
    def test_rencana_meneruskan_hulu(self):
        self.jalan()
        (self.akar / "a.txt").write_text("dua", encoding="utf-8")
        r = {x["id"]: x for x in ub.rencana(self.daftar, self.akar, ub.muat_cache(self.cache))}
        self.assertTrue(r["A"]["jalankan"])
        self.assertTrue(r["B"]["jalankan"])  # out.txt not rewritten yet: only the upstream rule can mark B
        self.assertEqual(r["B"]["alasan"], "hulu_dijalankan")
        self.assertFalse(r["C"]["jalankan"])


class TestCli(Dasar):
    def test_main_kode_keluar(self):
        path = self.akar / "gerbang.json"
        d = {"gerbang": [{"id": "ok", "perintah": [sys.executable, "-c", "pass"], "masukan": ["a.txt"], "bergantung": []},
                         {"id": "jatuh", "perintah": [sys.executable, "-c", "raise SystemExit(3)"], "masukan": [], "bergantung": []}]}
        path.write_text(json.dumps(d), encoding="utf-8")
        rc = ub.main([str(path), "--akar", str(self.akar), "--cache", str(self.cache)])
        self.assertNotEqual(rc, 0)
        d["gerbang"] = d["gerbang"][:1]
        path.write_text(json.dumps(d), encoding="utf-8")
        self.assertEqual(ub.main([str(path), "--akar", str(self.akar), "--cache", str(self.cache)]), 0)


class TestRincianMasukan(Dasar):
    def test_rencana_rinci_menyebut_berkas_berubah_baru_dan_hilang(self):
        # SINTETIS: three independent file changes, no real project data.
        folder = self.akar / "c" / "d"
        (folder / "gone.txt").write_text("old", encoding="utf-8")
        self.jalan()
        (folder / "x.txt").write_text("changed", encoding="utf-8")
        (folder / "gone.txt").unlink()
        (folder / "new.txt").write_text("new", encoding="utf-8")
        saved = self.cache.read_bytes()
        rows = {row["id"]: row for row in ub.rencana(
            self.daftar, self.akar, ub.muat_cache(self.cache), rinci=True
        )}
        self.assertEqual(rows["C"]["alasan"], "masukan_berubah")
        self.assertEqual(rows["C"]["berkas_berubah"], ["c/d/gone.txt", "c/d/new.txt", "c/d/x.txt"])
        self.assertNotIn("berkas_berubah", rows["A"])
        self.assertEqual(self.cache.read_bytes(), saved)

    def test_cache_lama_tetap_mendukung_rencana(self):
        self.jalan()
        old = ub.muat_cache(self.cache)
        for entry in old.values():
            entry.pop("sidik_berkas", None)
        (self.akar / "a.txt").write_text("changed", encoding="utf-8")
        rows = {row["id"]: row for row in ub.rencana(self.daftar, self.akar, old, rinci=True)}
        self.assertEqual(rows["A"]["alasan"], "masukan_berubah")
        self.assertIsNone(rows["A"]["berkas_berubah"])

    def test_cli_rinci_mencetak_berkas_tanpa_menjalankan(self):
        self.jalan()
        registri = self.akar / "registry.json"
        registri.write_text(json.dumps(self.daftar), encoding="utf-8")
        (self.akar / "a.txt").write_text("changed", encoding="utf-8")
        saved = self.cache.read_bytes()
        output = io.StringIO()
        with redirect_stdout(output):
            rc = ub.main([str(registri), "--akar", str(self.akar), "--cache",
                          str(self.cache), "--rencana", "--rinci"])
        self.assertEqual(rc, 0)
        self.assertIn("a.txt", output.getvalue())
        self.assertEqual(self.cache.read_bytes(), saved)


if __name__ == "__main__":
    unittest.main()
