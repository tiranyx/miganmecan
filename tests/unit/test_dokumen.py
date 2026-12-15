"""Examples in the docs must match the real fixtures, so readers can copy them and they run."""
import glob
import json
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")


def blok_contoh(teks: str, id_soal: str) -> dict:
    m = re.search(r"<!-- contoh-soal: " + re.escape(id_soal) + r" -->\s*```json\s*(.*?)```", teks, re.S)
    if not m:
        raise AssertionError(f"penanda contoh-soal {id_soal} + blok json tidak ditemukan")
    return json.loads(m.group(1))


class TestContohDokumen(unittest.TestCase):
    def test_contoh_ars002_sama_dengan_fixture(self):
        ars = glob.glob(os.path.join(ROOT, "docs", "02-arsitektur", "ARS-002-*.md"))
        self.assertEqual(len(ars), 1)
        with open(ars[0], encoding="utf-8") as f:
            contoh = blok_contoh(f.read(), "MEK-001")
        with open(os.path.join(ROOT, "evals", "soal", "mekanik.json"), encoding="utf-8") as f:
            fixture = next(s for s in json.load(f) if s["id"] == "MEK-001")
        self.assertEqual(contoh, fixture)


if __name__ == "__main__":
    unittest.main()
