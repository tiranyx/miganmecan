"""Reproducible mutation check: every named mutant must make the unit tests fail.

Run from the repo root:  python -B tests/mutasi_kalkulator.py
Each mutant is applied to a temporary copy of the repo (the working tree is never touched),
then `python -B -m unittest discover -s tests/unit` runs there. A mutant that leaves the
suite green "survives" and the script exits 1. A mutant that stops the suite from running at all
(import/syntax error, timeout) is reported as invalid, not as caught. Each caught mutant prints the tests that failed.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (group, name, file, original text, mutated text). Original text must occur exactly once.
MUTAN = [
    # Round 9 (F10): "kalibrasi wins over asumsi" became equivalent once kalibrasi needs every input >= kalibrasi
    # (then no input can be an assumption); replaced by a mutant that weakens the assumption rule itself.
    ("kalkulator", "status: asumsi hanya menurunkan bila semua masukan asumsi", "src/miganmecan/nilai.py",
     '    if statuses & {"target", "asumsi"}:\n        return "asumsi"\n',
     '    if statuses <= {"target", "asumsi"}:\n        return "asumsi"\n'),
    ("kalkulator", "inersia RHS: sumbu tertukar", "src/miganmecan/mekanik.py",
     "return (lebar_m * tinggi_m ** 3 - bi * hi ** 3) / 12", "return (tinggi_m * lebar_m ** 3 - hi * bi ** 3) / 12"),
    ("kalkulator", "diameter poros torsi: 16 jadi 32", "src/miganmecan/mekanik.py",
     "(16 * abs(torsi_nm_) / (math.pi", "(32 * abs(torsi_nm_) / (math.pi"),
    ("kalkulator", "arus 3 fasa: tanpa akar 3", "src/miganmecan/listrik.py",
     "/ (math.sqrt(3) * tegangan_v * faktor_daya * efisiensi)", "/ (tegangan_v * faktor_daya * efisiensi)"),
    ("kalkulator", "throat fillet: tanpa cos 45", "src/miganmecan/las.py",
     "return kaki_m * math.cos(math.radians(45))", "return kaki_m"),
    ("domain", "conveyor: poros > ulir diterima", "src/miganmecan/conveyor.py",
     "    if not diameter_luar_m > diameter_poros_m >= 0:", "    if False:"),
    ("penilai", "NaN/inf diterima", "evals/penilai.py",
     "return x if math.isfinite(x) else None", "return x"),
    ("penilai", "sumber null diterima", "evals/penilai.py",
     "    if not teks_terisi(sumber):", "    if not teks_terisi(str(sumber)):"),
    ("penilai", "simbol satuan tidak peka huruf", "evals/penilai.py",
     "    if rapat in _SIMBOL:\n        return _SIMBOL[rapat]\n",
     "    kecil = {k.lower(): v for k, v in _SIMBOL.items()}\n    if rapat.lower() in kecil:\n        return kecil[rapat.lower()]\n"),
    ("penilai", "status target diterima sebagai hasil", "evals/penilai.py",
     'STATUS_JAWABAN = ("asumsi", "hitung", "kalibrasi", "ukur")', "STATUS_JAWABAN = STATUS"),
    # Equivalent in safety (a missing folder still fails closed as "empty"); kept because the message names the real cause.
    ("pesan", "folder hilang dilaporkan sebagai folder kosong", "evals/__main__.py",
     "        if not os.path.isdir(rahasia):\n            raise SetSoalError", "        if False:\n            raise SetSoalError"),
    ("cli", "soal_id ganda diterima", "evals/__main__.py",
     "    if ganda:\n        raise ValueError", "    if False:\n        raise ValueError"),
    ("penilai", "sumber karakter tak terlihat diterima", "evals/penilai.py",
     "    if not isinstance(v, str):\n        return False\n    return any(", "    if not isinstance(v, str):\n        return False\n    return bool(v.strip()) or any("),
    # Round 7: was a crash mutant (tol None -> TypeError, caught only through ERROR); now the range alone is dropped.
    ("penilai", "rentang toleransi soal tidak dicek saat menilai", "evals/penilai.py",
     "    if tol is None or not 0 < tol <= 0.1:\n        return False", "    if tol is None:\n        return False"),
    ("cli", "nilai tanpa validasi set soal", "evals/__main__.py",
     "    if cacat:\n        raise ValueError", "    if False:\n        raise ValueError"),
    ("cli", "kunci JSON ganda diterima", "evals/__main__.py",
     "        return json.load(f, object_pairs_hook=_tolak_kunci_ganda)", "        return json.load(f)"),
    ("penilai", "huruf pengisi dihitung sebagai teks", "evals/penilai.py",
     'ch.isalnum() and "FILLER" not in unicodedata.name(ch, "")', "ch.isalnum()"),
    ("penilai", "angka raksasa membuat crash", "evals/penilai.py",
     "    try:\n        x = float(v)\n    except OverflowError:", "    try:\n        x = float(v)\n    except ZeroDivisionError:"),
    ("cli", "satuan soal tidak dicocokkan ke oracle", "evals/__main__.py",
     'if not isinstance(s["satuan"], str) or satuan_baku(s["satuan"]) != satuan_oracle(s):', "if False:"),
    # "status_maks ukur diterima" was removed: it became equivalent once status_maks must equal the status derived
    # from status_masukan (that derivation never yields "ukur"); the derivation has its own mutant below.
    ("cli", "nilai masukan tidak dicocokkan ke teks", "evals/__main__.py",
     "        if not ok:\n            gagal.append(f\"{sid}: masukan {nama}", "        if False:\n            gagal.append(f\"{sid}: masukan {nama}"),
    ("cli", "satuan dasar masukan tidak dicek", "evals/__main__.py",
     "ok = b == dasar and math.isclose(", "ok = b is not None and math.isclose("),
    ("cli", "masukan oracle yang hilang dibiarkan", "evals/__main__.py",
     "    if hilang:\n", "    if False:\n"),
    ("cli", "status_maks tidak diturunkan dari status masukan", "evals/__main__.py",
     '    if s.get("status_maks") != turunkan_status(status.values()):', "    if False:"),
    ("cli", "masukan teks cocok sebagian kata", "evals/__main__.py",
     'r"(?<!\\w)" + re.escape(v) + r"(?!\\w)"', "re.escape(v)"),
    ("cli", "satuan yang diminta teks tidak dicek", "evals/__main__.py",
     '        if satuan_baku(x) != satuan_baku(s.get("satuan")):', "        if False:"),
    ("cli", "teks 'asumsi' tanpa masukan asumsi diterima", "evals/__main__.py",
     "        if re.search(_KATA_STATUS[st_], bersih) and st_ not in status.values():", "        if False:"),
    ("cli", "potongan boleh menempel ke angka/satuan lain", "evals/__main__.py",
     'if not (sebelum.isalnum() or sebelum in ".,−-") and not (sesudah.isalnum() or sesudah in "/·^_²³⁴") \\',
     "if True \\"),
    ("cli", "satu potongan dipakai dua masukan", "evals/__main__.py",
     "if all(r[1] <= a or r[0] >= b for a, b in terpakai)]", "if True]"),
    ("cli", "nilai kecil dibandingkan dengan toleransi absolut", "evals/__main__.py",
     "math.isclose(angka * faktor, nilai, rel_tol=1e-9, abs_tol=0.0)", "math.isclose(angka * faktor, nilai, rel_tol=1e-9, abs_tol=1e-9)"),
    ("cli", "parameter tanpa satuan menerima persen", "evals/__main__.py",
     "ok = tok in _SATUAN_TANPA_DIMENSI and", "ok = tok not in _SATUAN_TEKS and"),
    ("cli", "potongan dengan titik ribuan atau dua angka diterima", "evals/__main__.py",
     'if re.search(r"\\d\\.\\d|[×^]|\\d\\s*[xX]\\s*10\\b", potongan) or len(_ANGKA_ASCII.findall(potongan)) != 1:', "if False:"),
    ("cli", "'dalam <kata biasa>' dianggap satuan", "evals/__main__.py",
     "    return x in _SATUAN_DIKENAL or satuan_baku(x) in _SATUAN_DIKENAL", "    return True"),
    ("cli", "negasi status tidak dibuang", "evals/__main__.py",
     "    bersih = bersihkan_status(teks)", "    bersih = teks.lower()"),
    ("cli", "teks 'kalibrasi' tanpa masukan kalibrasi diterima", "evals/__main__.py",
     'for st_ in ("asumsi", "target", "kalibrasi"):', 'for st_ in ("asumsi", "target"):'),
    ("cli", "medan tak dikenal diterima", "evals/__main__.py",
     "    if asing:\n        gagal.append(f\"{sid}: medan tak dikenal", "    if False:\n        gagal.append(f\"{sid}: medan tak dikenal"),
    ("cli", "hash sumber_data tidak dibandingkan", "evals/__main__.py",
     '    if h != sd["sha256"]:', "    if False:"),
    ("penilai", "benda/jam tidak dikenali", "evals/penilai.py",
     '    "benda/jam": "butir/jam", "benda/h": "butir/jam",\n', ""),
    ("cli", "alasan set tersembunyi membocorkan angka", "evals/__main__.py",
     'rinci=s["set"] != "tersembunyi"', "rinci=True"),
    ("lembar", "tampak tanpa skala diterima", "src/miganmecan/lembar.py",
     '        if not skala_sah(p.get("skala")):\n', '        if "skala" in p and not skala_sah(p.get("skala")):\n'),
    ("lembar", "nomor balon ganda diterima", "src/miganmecan/lembar.py",
     "        if ganda:\n", "        if False:\n"),
    ("lembar", "garis segaris bertumpuk tidak terdeteksi", "src/miganmecan/lembar.py",
     "        return min(a1, b1) - max(a0, b0) > _TOL_REL * panjang", "        return False"),
    ("lembar", "garis penunjuk silang tidak terdeteksi", "src/miganmecan/lembar.py",
     "    if d1 * d2 < 0 and d3 * d4 < 0:\n        return True", "    if False:\n        return True"),
    ("lembar", "batas balon dilonggarkan", "src/miganmecan/lembar.py",
     "MAKS_BALON = 12", "MAKS_BALON = 99"),
    ("lembar", "gambar tidak berskala diterima", "src/miganmecan/lembar.py",
     "    return bool(m) and all(float(g.replace(\",\", \".\")) > 0 for g in m.groups())", "    return True"),
    ("pengadaan", "sumber ganda dihitung berkali-kali", "src/miganmecan/pengadaan.py",
     'kunci = {re.sub(r"[\\W_]+", " ", str(s).lower()).strip() for s in sumber if _teks(s)}',
     'kunci = {str(s) for s in sumber if _teks(s)}'),
    ("pengadaan", "sumber berupa teks dihitung per huruf", "src/miganmecan/pengadaan.py",
     "    if not isinstance(sumber, list):\n        return 0\n", "    if not sumber:\n        return 0\n"),
    ("pengadaan", "lead time negatif diterima", "src/miganmecan/pengadaan.py",
     "    return v if v is not None and v >= 0 else None", "    return v"),
    ("pengadaan", "beli-pesan tidak diperiksa sebagai barang beli", "src/miganmecan/pengadaan.py",
     'DIBELI = ("beli", "beli-pesan")', 'DIBELI = ("beli",)'),
    ("pengadaan", "ukuran stok tidak dibandingkan dengan toleransi", "src/miganmecan/pengadaan.py",
     "    if abs(s - r) > t:", "    if False:"),
    ("pengadaan", "kelas C beralasan tetap wajib dua sumber", "src/miganmecan/pengadaan.py",
     'if sumber_unik(item) < 2 and not (kelas == "C" and alasan_c):', "if sumber_unik(item) < 2:"),
    ("pengadaan", "angka CSV ambigu ditebak", "src/miganmecan/pengadaan.py",
     " or _AMBIGU_CSV.fullmatch(s):", ":"),
    # Round 7: was a crash mutant (f = 0 -> ZeroDivisionError); now only the upper bound f ≤ 1 is dropped.
    ("kalkulator", "rpm untuk laju: fraksi maju > 1 diterima", "src/miganmecan/conveyor.py",
     "    if not 0 < fraksi_maju <= 1:\n        raise ValueError(\"fraksi maju harus 0 < f ≤ 1\")\n    if target_butir_per_jam",
     "    if not 0 < fraksi_maju:\n        raise ValueError(\"fraksi maju harus 0 < f ≤ 1\")\n    if target_butir_per_jam"),
    ("kalkulator", "torsi screw: torsi kosong hilang", "src/miganmecan/conveyor.py",
     "    return butir_terbebani * gaya_per_butir_n * jari_jari_m + torsi_kosong_nm", "    return butir_terbebani * gaya_per_butir_n * jari_jari_m"),
    ("kalkulator", "daya kontak: fraksi kontak hilang", "src/miganmecan/mekanik.py",
     "    return gaya_n * kecepatan_m_per_s * fraksi_kontak / 1000", "    return gaya_n * kecepatan_m_per_s / 1000"),
    ("sampel", "rank batas atas meleset satu", "src/miganmecan/sampel.py",
     "        if binom_cdf(u - 1, n, p) >= kepercayaan:\n            return u", "        if binom_cdf(u, n, p) >= kepercayaan:\n            return u"),
    ("sampel", "n minimum dari ln(c), bukan ln(1-c)", "src/miganmecan/sampel.py",
     "math.ceil(math.log1p(-kepercayaan) / math.log(p))", "math.ceil(math.log(kepercayaan) / math.log(p))"),
    ("io", "aturan per-unit mengabaikan pengali", "src/miganmecan/daftar_io.py",
     'hasil[jenis] += _bulat_nonneg(jml["kali"], f"{tag} kali") * _bulat_nonneg(varian[jml["per"]], jml["per"])',
     'hasil[jenis] += _bulat_nonneg(varian[jml["per"]], jml["per"])'),
    ("io", "baris terbuka dihitung nol diam-diam", "src/miganmecan/daftar_io.py",
     "            terbuka.append(tag)\n", ""),
    ("pengadaan", "barang bekas tidak jadi kelas C", "src/miganmecan/pengadaan.py",
     'if item.get("bekas") is True or item.get("impor") is True or n <= 1', 'if item.get("impor") is True or n <= 1'),
    ("pengadaan", "umur harga tidak dicek", "src/miganmecan/pengadaan.py",
     "    elif umur > MAKS_UMUR_HARGA_HARI:", "    elif False:"),
    # Round 7 (one or more per fix).
    ("r7-1", "potongan tanpa satuan boleh tanpa kata", "evals/__main__.py",
     '            if not re.search(r"[^\\W\\d_]{2,}", potongan):', "            if False:"),
    ("r7-1", "ekor %/pengali sesudah potongan tanpa satuan tidak dicek", "evals/__main__.py",
     "            if ekor is not None:", "            if False:"),
    ("r7-2", "angka + spasi sebelum potongan diterima", "evals/__main__.py",
     '    if re.search(r"\\d\\s+$", depan):\n        return False', "    if False:\n        return False"),
    ("r7-2", "tanda bagi/kali sebelum potongan diterima", "evals/__main__.py",
     '    return not (rapat.endswith(("/", "×", "·", "*", "÷")) or re.search(r"\\d\\s*[xX]$", rapat))', "    return True"),
    ("r7-3", "'dalam satuan X' tidak dibaca", "evals/__main__.py",
     'r"\\bdalam\\s+(?:satuan\\s+)?(\\S.*)"', 'r"\\bdalam\\s+(\\S.*)"'),
    ("r7-3", "'(X)' dan '[X]' tidak dibaca", "evals/__main__.py",
     '    for m in re.finditer(r"[(\\[]\\s*([^\\s()\\[\\]]+)\\s*[)\\]]", teks):', "    for m in []:"),
    ("r7-3", "nama satuan tertulis (milimeter) tidak dikenali", "evals/__main__.py",
     "        nama = _NAMA_SATUAN_RE.match(m.group(1))", "        nama = None"),
    ("r7-4", "sinonim asumsi tidak dikenali", "evals/__main__.py",
     '    "asumsi": ("asumsi", "anggap", "perkira", "estimasi", "taksir", "kira-kira"),', '    "asumsi": ("asumsi",),'),
    ("r7-4", "kata status tanpa batas kata ('tanggapan' = anggap)", "evals/__main__.py",
     '_KATA_STATUS = {st: r"\\b" + (', '_KATA_STATUS = {st: r"" + ('),
    ("r7-4", "'ukuran' dihitung sebagai ukur", "evals/__main__.py",
     '(r"(?!ukuran\\b)" if st == "ukur" else "")', '""'),
    ("r7-5", "'alat yang dikalibrasi' dihitung sebagai status", "evals/__main__.py",
     'r"\\b(?:alat|instrumen|sensor|timbangan)\\w*', 'r"\\b(?:tidak_ada_alat)\\w*'),
    ("r7-5", "negasi sesudah kata ('kalibrasi belum ada') tidak dibuang", "evals/__main__.py",
     'r"\\s+(?:belum|tidak)\\s+(?:ada|tersedia|dilakukan)\\b"', 'r"\\s+(?:tidak_ada_negasi)\\b"'),
    ("r7-6", "alias Nm/kNm/detik/menit/jam hilang", "evals/__main__.py",
     '    "Nm": ("N·m", 1.0), "kNm": ("N·m", 1e3), "detik": ("s", 1.0), "menit": ("s", 60.0), "jam": ("s", 3600.0),\n', ""),
    ("r7-6", "menit dibaca sebagai detik", "evals/__main__.py",
     '"menit": ("s", 60.0)', '"menit": ("s", 1.0)'),
    ("r7-6", "'per jam' tidak dibaca sebagai /jam", "evals/__main__.py",
     '    potongan = re.sub(r"\\s+per\\s+", "/", potongan)\n', ""),
    ("r7-7", "periksa tanpa pembungkus galat", "evals/__main__.py",
     "        try:\n            gagal += _periksa_satu(s)\n        except Exception as e:", "        try:\n            gagal += _periksa_satu(s)\n        except ZeroDivisionError as e:"),
    ("r7-7", "kunci 0 dengan relasi metamorfik tidak dicek", "evals/__main__.py",
     "    if daftar and k == 0:", "    if False:"),
    ("r7-7", "kunci metamorfik asing tidak dicek", "evals/__main__.py",
     "        if asing:\n            gagal.append(f\"{sid}: relasi metamorfik mengubah", "        if False:\n            gagal.append(f\"{sid}: relasi metamorfik mengubah"),
    ("r7-7", "fungsi_oracle bukan teks tidak dicek", "evals/__main__.py",
     '    if not isinstance(s["fungsi_oracle"], str):', "    if False:"),
    ("r7-8", "toleransi relatif segaris dihapus", "src/miganmecan/lembar.py",
     "_TOL_REL = 1e-9", "_TOL_REL = 0.0"),
    ("r7-8", "nomor balon/BOM tidak dinormalkan", "src/miganmecan/lembar.py",
     "    return str(n).strip()", "    return n"),
    ("r7-8", "nomor BOM ganda tidak dicek", "src/miganmecan/lembar.py",
     "    if ganda_bom:\n", "    if False:\n"),
    ("r7-8", "bilangan raksasa di titik membuat crash", "src/miganmecan/lembar.py",
     "    except OverflowError:  # integer too large for a float", "    except ZeroDivisionError:"),
    ("r7-9", "kolom CSV ganda diterima", "src/miganmecan/pengadaan.py",
     "        if ganda:\n            raise ValueError(f\"kolom CSV ganda", "        if False:\n            raise ValueError(f\"kolom CSV ganda"),
    ("r7-9", "'0.125' dianggap ambigu", "src/miganmecan/pengadaan.py",
     '_AMBIGU_CSV = re.compile(r"-?[1-9]\\d{0,2}[.,]\\d{3}")', '_AMBIGU_CSV = re.compile(r"-?\\d+[.,]\\d{3}")'),
    ("r7-9", "kelas_ketersediaan di part buatan tidak dicek", "src/miganmecan/pengadaan.py",
     '        if "kelas_ketersediaan" in item and item["kelas_ketersediaan"] != kelas:',
     '        if "kelas_ketersediaan" in item and jenis in DIBELI and item["kelas_ketersediaan"] != kelas:'),
    ("r7-9", "huruf pengisi dihitung sebagai teks (pengadaan)", "src/miganmecan/pengadaan.py",
     'ch.isalnum() and "FILLER" not in unicodedata.name(ch, "") for ch in v)', "ch.isalnum() for ch in v)"),
    ("r7-10", "rank_selang tanpa penjaga rank 1", "src/miganmecan/sampel.py",
     "    if binom_cdf(0, n, p) > alfa2:", "    if False:"),
    ("r7-11", "tag I/O ganda diterima", "src/miganmecan/daftar_io.py",
     "    if ganda:\n        raise ValueError(f\"tag I/O ganda", "    if False:\n        raise ValueError(f\"tag I/O ganda"),
    ("r7-11", "cadangan bool diterima", "src/miganmecan/daftar_io.py",
     "    if isinstance(cadangan, bool) or not isinstance(cadangan, (int, float)) or not 0 <= cadangan <= 1:",
     "    if not 0 <= cadangan <= 1:"),
    # Round 8 (RISET-008): geometri_rol, transmisi, reduktor, anggaran start, jasa/qty/harga di pengadaan.
    ('geometri', 'celah selubung: tanpa pembagi 2', 'src/miganmecan/geometri_rol.py',
     'return jarak_sumbu_m - (diameter_selubung_a_m + b) / 2', 'return jarak_sumbu_m - (diameter_selubung_a_m + b)'),
    ('geometri', 'rol terpisah lolos tanpa cek selubung', 'src/miganmecan/geometri_rol.py',
     '        return {**hasil, "lolos": False, "perlu_sapu_fase": False,\n                "alasan": f"{sebab}',
     '        return {**hasil, "lolos": True, "perlu_sapu_fase": False,\n                "alasan": f"{sebab}'),
    ('geometri', 'celah minimum rol diabaikan', 'src/miganmecan/geometri_rol.py',
     'ok_selubung = celah >= celah_min_m', 'ok_selubung = celah >= 0'),
    ('geometri', 'fase: ujung roda B di sisi salah', 'src/miganmecan/geometri_rol.py',
     'bx = jarak_sumbu_m + radius_b_m * math.cos(sudut_b)', 'bx = jarak_sumbu_m - radius_b_m * math.cos(sudut_b)'),
    ('geometri', 'heliks: titik simpangan terbesar salah', 'src/miganmecan/geometri_rol.py',
     't_maks = math.acos(min(1.0, math.sin(h) / h))', 't_maks = math.acos(min(1.0, math.sin(h) / h)) * 0.5'),
    ('geometri', 'heliks: busur > π diterima', 'src/miganmecan/geometri_rol.py',
     '    if sudut_busur_rad > math.pi:\n        raise ValueError("sudut busur harus <= π (satu segmen', '    if False:\n        raise ValueError("sudut busur harus <= π (satu segmen'),
    ('geometri', 'cincin tegak sumbu: tanpa 2π', 'src/miganmecan/geometri_rol.py',
     'return kisar_m * sudut_busur_rad / (2 * math.pi)', 'return kisar_m * sudut_busur_rad / math.pi'),
    ('geometri', 'sagitta: sudut penuh bukan setengah', 'src/miganmecan/geometri_rol.py',
     'return jari_m * (1 - math.cos(sudut_busur_rad / 2))', 'return jari_m * (1 - math.cos(sudut_busur_rad))'),
    ('geometri', 'tinggi puncak tanpa jari-jari produk', 'src/miganmecan/geometri_rol.py',
     '** 2) + r\n', '** 2)\n'),
    ('geometri', 'jalan setel sikat = seluruh sebaran', 'src/miganmecan/geometri_rol.py',
     'max(0.0, sebaran - lentur_izin_m)', 'max(0.0, sebaran)'),
    ('geometri', 'sikat perlu setel bila sebaran > 0', 'src/miganmecan/geometri_rol.py',
     '"perlu_setel": sebaran > lentur_izin_m,', '"perlu_setel": sebaran > 0,'),
    ('geometri', 'lebar jalur: batas pasangan tepat dianggap aman', 'src/miganmecan/geometri_rol.py',
     'pasangan = lebar_m >= 2 * d_min_m', 'pasangan = lebar_m > 2 * d_min_m'),
    ('geometri', 'lebar jalur: produk terbesar tidak dicek', 'src/miganmecan/geometri_rol.py',
     '"lolos": muat and not pasangan}', '"lolos": not pasangan}'),
    ('transmisi', 'jarak sumbu pasangan sama memakai diameter luar', 'src/miganmecan/transmisi.py',
     '    return modul_mm * jumlah_gigi\n', '    return modul_mm * (jumlah_gigi + 2)\n'),
    ('transmisi', 'longgar negatif lolos', 'src/miganmecan/transmisi.py',
     '"lolos": longgar >= 0,', '"lolos": True,'),
    ('transmisi', 'kelonggaran tangensial tanpa faktor 2', 'src/miganmecan/transmisi.py',
     '2 * max(longgar, 0.0) * math.tan(', '1 * max(longgar, 0.0) * math.tan('),
    ('transmisi', 'pilih pasangan membulatkan ke atas (longgar negatif)', 'src/miganmecan/transmisi.py',
     'z = math.floor((jarak_sumbu_mm + 1e-9) / m)', 'z = math.ceil(jarak_sumbu_mm / m)'),
    ('transmisi', 'pilih pasangan tanpa batas longgar', 'src/miganmecan/transmisi.py',
     '            if longgar <= longgar_maks_mm + 1e-9:', '            if True:'),
    ('transmisi', 'tumpang selubung tanpa +2', 'src/miganmecan/transmisi.py',
     'return modul_mm * (jumlah_gigi + 2) - jarak_antar_pusat_mm', 'return modul_mm * jumlah_gigi - jarak_antar_pusat_mm'),
    ('transmisi', 'ulir mur: kanan dan kiri tertukar', 'src/miganmecan/transmisi.py',
     'ulir = "kanan" if arah_putar_poros == "berlawanan-jarum-jam" else "kiri"', 'ulir = "kiri" if arah_putar_poros == "berlawanan-jarum-jam" else "kanan"'),
    ('transmisi', 'rem tidak mewajibkan kunci mur', 'src/miganmecan/transmisi.py',
     '    if ada_rem_motor or ada_perlambatan_paksa:', '    if False:'),
    ('kalkulator', 'torsi reduktor tanpa efisiensi', 'src/miganmecan/mekanik.py',
     'return torsi_nm(daya_motor_kw, n_motor_rpm) * rasio * efisiensi', 'return torsi_nm(daya_motor_kw, n_motor_rpm) * rasio'),
    ('kalkulator', 'jumlah reduktor dibulatkan ke bawah', 'src/miganmecan/mekanik.py',
     'math.ceil(torsi_beban_total_nm /', 'math.floor(torsi_beban_total_nm /'),
    ('kalkulator', 'puncak start bergiliran menghitung motor ganda', 'src/miganmecan/listrik.py',
     'max(total - j + s for j, s in zip(arus_jalan_a, arus_start_a))', 'max(total + s for j, s in zip(arus_jalan_a, arus_start_a))'),
    ('domain', 'arus start lebih kecil dari arus jalan diterima', 'src/miganmecan/listrik.py',
     '    if any(s < j for j, s in zip(arus_jalan_a, arus_start_a)):', '    if False:'),
    ('pengadaan', 'qty pecahan diterima untuk satuan buah', 'src/miganmecan/pengadaan.py',
     '    if isinstance(qty, float) and not (isinstance(satuan, str) and satuan.strip().lower() in SATUAN_UKUR):', '    if False:'),
    ('pengadaan', 'qty tak hingga diterima', 'src/miganmecan/pengadaan.py',
     'or not math.isfinite(qty) or qty <= 0:', 'or qty <= 0:'),
    ('pengadaan', 'jasa diperlakukan sebagai part buatan (wajib material)', 'src/miganmecan/pengadaan.py',
     '            pesan += _cek_harga(kode, item.get("harga"), tanggal_cek)\n            continue\n        if jenis not in DIBELI:', '            pesan += _cek_harga(kode, item.get("harga"), tanggal_cek)\n        if jenis not in DIBELI:'),
    ('pengadaan', 'jenis jasa tidak dikenal', 'src/miganmecan/pengadaan.py',
     '"las", "rakit", "jasa")', '"las", "rakit")'),
    ('pengadaan', 'sumber harga tidak dicocokkan ke status', 'src/miganmecan/pengadaan.py',
     '        elif harga.get("status") != wajar:', '        elif False:'),
    ('pengadaan', 'listing dianggap penawaran', 'src/miganmecan/pengadaan.py',
     'SUMBER_HARGA = {"listing": "asumsi",', 'SUMBER_HARGA = {"listing": "penawaran",'),
    ('pengadaan', 'CSV: qty desimal tidak dibaca', 'src/miganmecan/pengadaan.py',
     'else _angka_csv(r["qty"])', 'else r["qty"]'),
    ('kriteria', 'durasi: jendela nilai kosong diterima', 'src/miganmecan/kriteria_sim.py',
     'and pemanasan_s >= pemanasan_min_s and durasi_s > pemanasan_s', 'and pemanasan_s >= pemanasan_min_s'),
    ('kriteria', 'umpan campur tanpa ukuran terbesar', 'src/miganmecan/kriteria_sim.py',
     'min(ukuran_terumpan) <= d_min and max(ukuran_terumpan) >= d_maks and laju >= laju_target', 'min(ukuran_terumpan) <= d_min and laju >= laju_target'),
    ('kriteria', 'macet: gerak tepat X mm dianggap macet', 'src/miganmecan/kriteria_sim.py',
     '                    if max(posisi) - min(posisi) < gerak_min_mm:\n                        macet += 1', '                    if max(posisi) - min(posisi) <= gerak_min_mm:\n                        macet += 1'),
    ('kriteria', 'macet: satu benda dihitung per jendela', 'src/miganmecan/kriteria_sim.py',
     '            if max(posisi) - min(posisi) < gerak_min_mm:\n                break  ', '            if False:\n                break  '),
    ('kriteria', 'antrean dibandingkan dengan awal run, bukan akhir pemanasan', 'src/miganmecan/kriteria_sim.py',
     'awal = antrean[indeks_akhir_pemanasan + 1 - jendela:indeks_akhir_pemanasan + 1]', 'awal = antrean[:jendela]'),
    ('kriteria', 'laju keluar dibanding umpan tanpa rasio', 'src/miganmecan/kriteria_sim.py',
     'return laju_keluar >= rasio * laju_umpan', 'return laju_keluar >= laju_umpan'),
    ('kriteria', 'selisih ulang dibagi jumlah, bukan yang terbesar', 'src/miganmecan/kriteria_sim.py',
     'abs(a - b) / besar * 100', 'abs(a - b) / (a + b) * 100'),
    ('kriteria', 'ulang: batas tepat 5 % ditolak', 'src/miganmecan/kriteria_sim.py',
     'return selisih_ulang_persen(a, b) <= maks_persen', 'return selisih_ulang_persen(a, b) < maks_persen'),
    ('kriteria', 'skor: hasil hilang dianggap lulus', 'src/miganmecan/kriteria_sim.py',
     '"lulus_semua": not gagal and not tidak_sah,', '"lulus_semua": not gagal,'),
    # Round 9: review of round 8 (B1 same-hand helices, F1 stall torque, F2 forced deceleration, F4 boundaries,
    # F7 exit position, F10 weakest-input status, notes N3/N6/N7).
    ('r9-B1', 'kopel: ulir searah dianggap fase tetap', 'src/miganmecan/geometri_rol.py',
     '_FASE_TETAP = ("lurus", "berlawanan")', '_FASE_TETAP = ("lurus", "berlawanan", "searah")'),
    ('r9-B1', 'kopel: bentuk gigi tak disebut dianggap fase tetap', 'src/miganmecan/geometri_rol.py',
     'fase_tetap = digerakkan_terpisah is False and ulir in _FASE_TETAP', 'fase_tetap = digerakkan_terpisah is False and ulir in _FASE_TETAP + (None,)'),
    ('r9-B1', 'motor terpisah dianggap fase tetap', 'src/miganmecan/geometri_rol.py',
     'fase_tetap = digerakkan_terpisah is False and', 'fase_tetap = True and'),
    ('r9-B1', 'kopel tanpa sapuan dianggap lolos', 'src/miganmecan/geometri_rol.py',
     '"lolos": None, "perlu_sapu_fase": True,', '"lolos": True, "perlu_sapu_fase": True,'),
    ('r9-B1', 'kopel: jarak ujung tanpa celah minimum', 'src/miganmecan/geometri_rol.py',
     '    if jarak < celah_min_m:\n', '    if jarak < 0:\n'),
    ('r9-B1', 'heliks searah: fase tidak bergeser sepanjang sumbu', 'src/miganmecan/geometri_rol.py',
     'return fase_rad - 2 * 2 * math.pi / kisar_m * z_m', 'return fase_rad'),
    ('r9-B1', 'heliks searah: geser fase satu kali, bukan dua', 'src/miganmecan/geometri_rol.py',
     'return fase_rad - 2 * 2 * math.pi / kisar_m * z_m', 'return fase_rad - 2 * math.pi / kisar_m * z_m'),
    ('r9-B1', 'sapuan sumbu hanya satu penampang', 'src/miganmecan/geometri_rol.py',
     '    if ulir != "searah":\n        jarak = jarak_ujung_min_m', '    if True:\n        jarak = jarak_ujung_min_m'),
    ('r9-B1', 'ulir tidak dikenal diterima', 'src/miganmecan/geometri_rol.py',
     '    if ulir not in ULIR:\n        raise', '    if False:\n        raise'),
    ('r9-F4', 'celah tepat celah minimum ditolak', 'src/miganmecan/geometri_rol.py',
     'ok_selubung = celah >= celah_min_m', 'ok_selubung = celah > celah_min_m'),
    ('r9-F4', 'umpan campur: laju tepat target ditolak', 'src/miganmecan/kriteria_sim.py',
     'and laju >= laju_target', 'and laju > laju_target'),
    ('r9-F4', 'durasi tepat minimum ditolak', 'src/miganmecan/kriteria_sim.py',
     'return durasi_s >= durasi_min_s and', 'return durasi_s > durasi_min_s and'),
    ('r9-F4', 'pemanasan tepat minimum ditolak', 'src/miganmecan/kriteria_sim.py',
     'and pemanasan_s >= pemanasan_min_s and durasi_s > pemanasan_s', 'and pemanasan_s > pemanasan_min_s and durasi_s > pemanasan_s'),
    ('r9-F4', 'antrean: naik tepat sebesar toleransi dianggap tumbuh', 'src/miganmecan/kriteria_sim.py',
     'sum(akhir) / jendela > sum(awal) / jendela + toleransi', 'sum(akhir) / jendela >= sum(awal) / jendela + toleransi'),
    ('r9-F4', 'z tepat z_min ditolak', 'src/miganmecan/transmisi.py',
     '        if z >= z_min:', '        if z > z_min:'),
    ('r9-F4', 'produk tepat di tepi celah tidak jatuh', 'src/miganmecan/geometri_rol.py',
     '    if sisi <= jarak_sumbu_m / 2:', '    if sisi < jarak_sumbu_m / 2:'),
    ('r9-F4', 'harga berumur 91 hari diterima', 'src/miganmecan/pengadaan.py',
     'MAKS_UMUR_HARGA_HARI = 90', 'MAKS_UMUR_HARGA_HARI = 91'),
    ('r9-F4', 'harga tepat 90 hari ditolak', 'src/miganmecan/pengadaan.py',
     '    elif umur > MAKS_UMUR_HARGA_HARI:', '    elif umur >= MAKS_UMUR_HARGA_HARI:'),
    ('r9-F4', 'sapuan θ satu putaran penuh, bukan satu pitch', 'src/miganmecan/geometri_rol.py',
     'theta = 2 * math.pi * i / (langkah_theta * n)      # one tooth pitch', 'theta = 2 * math.pi * i / langkah_theta      # one tooth pitch'),
    ('r9-F4', 'sapuan fase 0..2π, bukan satu pitch', 'src/miganmecan/geometri_rol.py',
     'langkah = 2 * math.pi / jumlah_gigi / langkah_fase', 'langkah = 2 * math.pi / langkah_fase'),
    ('r9-N3', 'sapu_fase membagi sebelum validasi jumlah gigi', 'src/miganmecan/geometri_rol.py',
     '    _gigi_sah(jumlah_gigi)\n    if isinstance(langkah_fase', '    if isinstance(langkah_fase'),
    ('r9-F1', 'torsi macet tanpa faktor torsi maksimum', 'src/miganmecan/mekanik.py',
     'return torsi_keluar_reduktor_nm(daya_motor_kw, n_motor_rpm, rasio, efisiensi) * faktor_torsi_maks',
     'return torsi_keluar_reduktor_nm(daya_motor_kw, n_motor_rpm, rasio, efisiensi)'),
    ('r9-F1', 'faktor torsi maksimum < 1 diterima', 'src/miganmecan/mekanik.py',
     'or faktor_torsi_maks < 1:', 'or faktor_torsi_maks <= 0:'),
    ('r9-F2', 'perlambatan paksa (VFD, injeksi DC) diabaikan', 'src/miganmecan/transmisi.py',
     '    if ada_rem_motor or ada_perlambatan_paksa:', '    if ada_rem_motor:'),
    ('r9-F2', 'nama lama ada_rem_motor diabaikan', 'src/miganmecan/transmisi.py',
     '    if ada_rem_motor or ada_perlambatan_paksa:', '    if ada_perlambatan_paksa:'),
    ('r9-F7', 'macet: posisi keluar diabaikan', 'src/miganmecan/kriteria_sim.py',
     '            titik = titik if keluar is None else titik[:keluar + 1]', '            pass'),
    ('r9-F10', 'kalibrasi bercampur hitung jadi kalibrasi', 'src/miganmecan/nilai.py',
     '    if "kalibrasi" in statuses and all(_RANK[s] >= _RANK["kalibrasi"] for s in statuses):',
     '    if "kalibrasi" in statuses:'),
    ('r9-F10', 'evals: kalibrasi bercampur hitung jadi kalibrasi', 'evals/__main__.py',
     'return "kalibrasi" if "kalibrasi" in s and s <= {"kalibrasi", "ukur"} else "hitung"',
     'return "kalibrasi" if "kalibrasi" in s else "hitung"'),
    ('r9-N6', 'antrean: jendela diabaikan (titik akhir saja)', 'src/miganmecan/kriteria_sim.py',
     'akhir = antrean[-jendela:]', 'akhir = antrean[-1:] * jendela'),
    ('r9-N7', 'kata kabur dicocokkan sebagian kata', 'src/miganmecan/pengadaan.py',
     '_KABUR_RE.search(spes.lower())', 'any(k in spes.lower() for k in _KABUR)'),
    # Round 10: review of round 9 (X1 same-hand sweep, X2 core check, X3 survivors M1-M4 and M6 of the reviewer).
    ('r10-X1', 'searah: sapuan sumbu kasar (96 penampang z, fase terburuk meleset)', 'src/miganmecan/geometri_rol.py',
     '    jarak = max(jarak_sumbu_m - radius_a_m - radius_b_m, abs(radius_a_m - radius_b_m) - jarak_sumbu_m, 0.0)',
     '    jarak = min(jarak_ujung_min_m(jarak_sumbu_m, radius_a_m, radius_b_m, jumlah_gigi,\n'
     '                                 fase_relatif_di_z(fase_rad, kisar_m, kisar_m * j / 96, ulir), langkah_theta)\n'
     '               for j in range(96))'),
    ('r10-X1', 'searah: tepi selubung bersarang diabaikan', 'src/miganmecan/geometri_rol.py',
     'abs(radius_a_m - radius_b_m) - jarak_sumbu_m, 0.0)', '0.0, 0.0)'),
    ('r10-X1', 'searah: jari-jari B diganti jari-jari A', 'src/miganmecan/geometri_rol.py',
     'jarak = max(jarak_sumbu_m - radius_a_m - radius_b_m,', 'jarak = max(jarak_sumbu_m - radius_a_m - radius_a_m,'),
    ('r10-X2', 'kopel: inti tidak dicek (lolos hanya dari jarak ujung)', 'src/miganmecan/geometri_rol.py',
     '        return {**hasil, "lolos": None, "perlu_sapu_fase": False,\n                "alasan": "jarak ujung lolos,',
     '        return {**hasil, "lolos": True, "perlu_sapu_fase": False,\n                "alasan": "jarak ujung lolos,'),
    ('r10-X2', 'kopel: batas inti tepat ditolak', 'src/miganmecan/geometri_rol.py',
     '    if jarak_sumbu_m < diameter_selubung_m / 2 + diameter_akar_m / 2', '    if jarak_sumbu_m <= diameter_selubung_m / 2 + diameter_akar_m / 2'),
    ('r10-X2', 'kopel: jari akar = diameter akar', 'src/miganmecan/geometri_rol.py',
     '+ diameter_akar_m / 2 + celah_min_m', '+ diameter_akar_m + celah_min_m'),
    ('r10-X2', 'kopel: celah minimum tidak ikut di cek inti', 'src/miganmecan/geometri_rol.py',
     '+ diameter_akar_m / 2 + celah_min_m', '+ diameter_akar_m / 2'),
    ('r10-X2', 'akar sama besar dengan selubung diterima', 'src/miganmecan/geometri_rol.py',
     '        if diameter_akar_m >= diameter_selubung_m:', '        if diameter_akar_m > diameter_selubung_m:'),
    ('r10-M1', 'kopel: jari ujung = diameter selubung (bukan setengah)', 'src/miganmecan/geometri_rol.py',
     'jarak = jarak_ujung_min_m(jarak_sumbu_m, diameter_selubung_m / 2, diameter_selubung_m / 2,',
     'jarak = jarak_ujung_min_m(jarak_sumbu_m, diameter_selubung_m, diameter_selubung_m,'),
    ('r10-M2', 'antrean: jendela boleh tumpang dengan pemanasan di akhir', 'src/miganmecan/kriteria_sim.py',
     ' or jendela > len(antrean) - indeks_akhir_pemanasan - 1:', ':'),
    ('r10-M3', 'macet: posisi tepat di titik keluar belum dianggap keluar', 'src/miganmecan/kriteria_sim.py',
     'if p >= posisi_keluar_mm), None)', 'if p > posisi_keluar_mm), None)'),
    ('r10-M4', 'kopel: jarak ujung tepat celah minimum ditolak', 'src/miganmecan/geometri_rol.py',
     '    if jarak < celah_min_m:\n', '    if jarak <= celah_min_m:\n'),
    ('r10-M6', 'macet: jejak dipotong sebelum titik keluar', 'src/miganmecan/kriteria_sim.py',
     'titik[:keluar + 1]', 'titik[:max(keluar, 1)]'),
    # Round 10, second review: Y1 tooth bodies, Y3 unknown drive, panjang rol, Y4 input checks that survived.
    ('r10-Y1', 'badan gigi tidak dicek (lolos dari ujung dan inti saja)', 'src/miganmecan/geometri_rol.py',
     '    if gigi - galat < celah_min_m:', '    if False:'),
    ('r10-Y1', 'badan gigi: galat grid tidak dikurangi', 'src/miganmecan/geometri_rol.py',
     '    if gigi - galat < celah_min_m:', '    if gigi < celah_min_m:'),
    ('r10-Y1', 'badan gigi: galat grid tanpa pembagi jumlah gigi', 'src/miganmecan/geometri_rol.py',
     'galat = diameter_selubung_m * math.pi / (jumlah_gigi * langkah)', 'galat = diameter_selubung_m * math.pi / langkah'),
    ('r10-Y1', 'segmen yang bersilang dianggap berjarak ujung ke ujung', 'src/miganmecan/geometri_rol.py',
     '    if sil(d1, pr) * sil(d1, ps) < 0 and', '    if False and'),
    ('r10-Y1', 'badan gigi: pemangkasan terlalu agresif (titik tengah tanpa panjang)', 'src/miganmecan/geometri_rol.py',
     'if math.dist(am, bm) - panjang >= terkecil:', 'if math.dist(am, bm) >= terkecil:'),
    ('r10-Y1', 'badan gigi: sapuan θ satu putaran penuh', 'src/miganmecan/geometri_rol.py',
     '        theta = 2 * math.pi * i / (langkah_theta * n)\n        gigi_b = []', '        theta = 2 * math.pi * i / langkah_theta\n        gigi_b = []'),
    ('r10-Y1', 'ulir heliks lolos dari jarak sepenampang', 'src/miganmecan/geometri_rol.py',
     '    if ulir == "berlawanan":\n        return {**hasil, "lolos": None', '    if False:\n        return {**hasil, "lolos": None'),
    ('r10-Y1', 'badan gigi: akar tidak lebih kecil dari ujung diterima', 'src/miganmecan/geometri_rol.py',
     '    if radius_akar_m >= radius_ujung_m:', '    if radius_akar_m > radius_ujung_m:'),
    ('r10-Y3', 'penggerak tidak diketahui dianggap dikopel', 'src/miganmecan/geometri_rol.py',
     '    if digerakkan_terpisah is None:\n        return {**hasil, "lolos": None', '    if False:\n        return {**hasil, "lolos": None'),
    ('r10-Y3', 'penggerak bukan bool diterima', 'src/miganmecan/geometri_rol.py',
     '    if digerakkan_terpisah is not None and not isinstance(digerakkan_terpisah, bool):', '    if False:'),
    ('r10-L', 'rol tepat sepanjang L/(2n) dianggap pendek', 'src/miganmecan/geometri_rol.py',
     'panjang_rol_m < kisar_m / (2 * jumlah_gigi)', 'panjang_rol_m <= kisar_m / (2 * jumlah_gigi)'),
    ('r10-L', 'panjang minimum tanpa pembagi jumlah gigi', 'src/miganmecan/geometri_rol.py',
     'panjang_rol_m < kisar_m / (2 * jumlah_gigi)', 'panjang_rol_m < kisar_m / 2'),
    ('r10-L', 'panjang rol tidak divalidasi', 'src/miganmecan/geometri_rol.py',
     '        _positif(panjang_rol_m=panjang_rol_m)\n', '        pass\n'),
    ('r10-Y4', 'searah: validasi jumlah gigi dibuang', 'src/miganmecan/geometri_rol.py',
     'radius_b_m=radius_b_m, kisar_m=kisar_m)\n    _gigi_sah(jumlah_gigi)\n', 'radius_b_m=radius_b_m, kisar_m=kisar_m)\n'),
    ('r10-Y4', 'searah: validasi fase dibuang', 'src/miganmecan/geometri_rol.py',
     '    if isinstance(fase_rad, bool) or not isinstance(fase_rad, (int, float)) or not math.isfinite(fase_rad):\n        raise ValueError("fase harus angka hingga")',
     '    if False:\n        raise ValueError("fase harus angka hingga")'),
    ('r10-Y4', 'searah: validasi jari dan jarak sumbu dibuang', 'src/miganmecan/geometri_rol.py',
     '    _positif(jarak_sumbu_m=jarak_sumbu_m, radius_a_m=radius_a_m, radius_b_m=radius_b_m, kisar_m=kisar_m)\n',
     '    _positif(kisar_m=kisar_m)\n'),
    ('r10-Y7', 'sapuan sumbu fase tetap: nilai cuplikan mengaku tepat', 'src/miganmecan/geometri_rol.py',
     '"batas_bawah": False, "tepat": False, "galat_grid_m": galat,', '"batas_bawah": False, "tepat": True, "galat_grid_m": galat,'),
    ('r10-Y7', 'sapuan sumbu fase tetap: jarak aman tanpa galat grid', 'src/miganmecan/geometri_rol.py',
     '"jarak_aman_m": max(0.0, jarak - galat)}', '"jarak_aman_m": jarak}'),
]


BATAS_DETIK = 300
# A mutant that only makes the code crash (undefined name, bad syntax, failed import) does not test behaviour.
_GALAT_KODE = re.compile(r"^(?:NameError|SyntaxError|IndentationError|ImportError|ModuleNotFoundError|UnboundLocalError)\b", re.M)


def jalankan_suite(akar: Path) -> tuple[str, list[str], bool]:
    """Return ('hijau'|'merah'|'rusak', failing test names, caught only through ERROR). 'rusak' = the suite did not
    run its tests (import or syntax error, timeout): that is not a caught mutant, the mutant itself is invalid.
    A mutant caught only through ERROR (an exception in a test, no failed assertion) may be a crash mutant:
    it is listed at the end so it can be checked and, if so, replaced by a behavioural one."""
    try:
        r = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests/unit", "-p", "test_*.py"],
                           cwd=akar, capture_output=True, text=True, timeout=BATAS_DETIK)
    except subprocess.TimeoutExpired:
        return "rusak", [f"batas waktu {BATAS_DETIK} s"], False
    if r.returncode == 0:
        return "hijau", [], False
    nama = re.findall(r"^(FAIL|ERROR): (\S+) \(([^)]*)\)", r.stderr, re.M)
    if not nama or any("_FailedTest" in kelas for _, _, kelas in nama) or _GALAT_KODE.search(r.stderr):
        return "rusak", [r.stderr.strip().splitlines()[-1] if r.stderr.strip() else f"exit {r.returncode}"], False
    hanya_error = all(jenis == "ERROR" for jenis, _, _ in nama)
    return "merah", [f"{kelas.rsplit('.', 2)[-2]}.{tes}" for _, tes, kelas in nama], hanya_error


def salin(tujuan: Path) -> None:
    for bagian in ("src", "tests", "evals", "docs"):
        shutil.copytree(ROOT / bagian, tujuan / bagian, ignore=shutil.ignore_patterns("__pycache__"))


def main() -> int:
    with tempfile.TemporaryDirectory() as d:
        dasar = Path(d) / "dasar"
        salin(dasar)
        keadaan, nama, _ = jalankan_suite(dasar)
        if keadaan != "hijau":
            print(f"GAGAL: tes tidak hijau tanpa mutan ({keadaan}): {nama[:3]}")
            return 1
    hidup, lewat_error = 0, []
    for grup, nama, berkas, asli, mutasi in MUTAN:
        with tempfile.TemporaryDirectory() as d:
            akar = Path(d) / "m"
            salin(akar)
            f = akar / berkas
            teks = f.read_text(encoding="utf-8")
            if teks.count(asli) != 1:
                print(f"GAGAL: teks asli mutan '{nama}' muncul {teks.count(asli)}× di {berkas}")
                return 1
            f.write_text(teks.replace(asli, mutasi), encoding="utf-8", newline="\n")
            keadaan, gagal, hanya_error = jalankan_suite(akar)
        if keadaan == "rusak":
            print(f"GAGAL: mutan '{nama}' membuat suite tidak jalan ({gagal[0]}); mutan tidak sah")
            return 1
        tertangkap = keadaan == "merah"
        hidup += not tertangkap
        if tertangkap and hanya_error:
            lewat_error.append(f"[{grup}] {nama}")
        bukti = f"  <- {', '.join(gagal[:2])}{' …' if len(gagal) > 2 else ''}" if tertangkap else ""
        print(f"{'TERTANGKAP' if tertangkap else 'HIDUP     '}  [{grup}] {nama}{bukti}")
    total = len(MUTAN)
    print(f"{total - hidup}/{total} mutan tertangkap; {len(lewat_error)} hanya lewat ERROR (tanpa FAIL)"
          + "".join(f"\n  ERROR saja: {m}" for m in lewat_error))
    return 1 if hidup else 0


if __name__ == "__main__":
    sys.exit(main())
