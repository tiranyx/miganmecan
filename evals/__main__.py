"""CLI: `python -B -m evals [periksa]` checks the harness itself;
`python -B -m evals nilai <jawaban.json> [--model M] [--tanpa-skill]` grades agent answers."""
import argparse
import glob
import hashlib
import inspect
import json
import math
import os
import sys
from datetime import datetime, timezone

import re

from .oracle import SATUAN_KELUARAN, fungsi, hitung, satuan_oracle
from .penilai import STATUS, STATUS_JAWABAN, angka_hingga, jawaban_rusak, nilai_jawaban, satuan_baku, teks_terisi
from .statistik import wilson

PERAN = ("mekanik", "mekatronika", "listrik", "manufaktur", "las")
WAJIB = ("id", "peran", "soal", "fungsi_oracle", "masukan", "tertulis", "status_masukan", "satuan", "toleransi_rel", "status_maks",
         "kunci_tangan", "hitung_tangan", "sumber_rumus")
OPSIONAL = frozenset({"judul", "kunci_keluaran", "metamorfik", "sumber_data", "set"})
MIN_PER_PERAN = 3          # PRD-001 M0 threshold
TOL_KUNCI = 1e-4           # oracle vs independent hand value
TOL_METAMORFIK = 1e-6


# Unit written in a problem text → (base unit of the input parameter, factor to that base).
_SATUAN_TEKS = {
    "kW": ("kW", 1.0), "W": ("kW", 1e-3), "rpm": ("rpm", 1.0),
    "mm": ("m", 1e-3), "cm": ("m", 1e-2), "m": ("m", 1.0),
    "Pa": ("Pa", 1.0), "kPa": ("Pa", 1e3), "MPa": ("Pa", 1e6), "GPa": ("Pa", 1e9),
    "N": ("N", 1.0), "kN": ("N", 1e3), "N·m": ("N·m", 1.0), "kN·m": ("N·m", 1e3),
    "s": ("s", 1.0), "Hz": ("Hz", 1.0), "A": ("A", 1.0), "V": ("V", 1.0),
    "mm²": ("mm²", 1.0), "N/m": ("N/m", 1.0), "kN/m": ("N/m", 1e3), "m⁴": ("m⁴", 1.0), "m/s": ("m/s", 1.0),
    "benda/jam": ("/jam", 1.0), "butir/jam": ("/jam", 1.0), "Ω·mm²/m": ("Ω·mm²/m", 1.0),
    "Nm": ("N·m", 1.0), "kNm": ("N·m", 1e3), "detik": ("s", 1.0), "menit": ("s", 60.0), "jam": ("s", 3600.0),
}
# Unit names written out in words → symbol (multi-word names first). Used for the requested-unit check.
_NAMA_SATUAN = {
    "kilonewton meter": "kN·m", "kilonewton-meter": "kN·m", "newton meter": "N·m", "newton-meter": "N·m",
    "milimeter": "mm", "millimeter": "mm", "sentimeter": "cm", "meter": "m", "kilonewton": "kN", "newton": "N",
    "kilowatt": "kW", "watt": "W", "megapascal": "MPa", "pascal": "Pa", "detik": "s", "sekon": "s",
    "ampere": "A", "volt": "V", "hertz": "Hz", "persen": "%",
}
_NAMA_SATUAN_RE = re.compile(r"(" + "|".join(sorted(map(re.escape, _NAMA_SATUAN), key=len, reverse=True)) + r")(?![\w-])", re.I)
# Parameter-name suffix → base unit (longest first); no suffix = dimensionless (fraksi, faktor, efisiensi, jumlah, butir).
_SUFIKS = (("_ohm_mm2_per_m", "Ω·mm²/m"), ("_n_per_m", "N/m"), ("_m_per_s", "m/s"), ("_per_jam", "/jam"),
           ("_mm2", "mm²"), ("_m4", "m⁴"), ("_kw", "kW"), ("_rpm", "rpm"), ("_nm", "N·m"), ("_pa", "Pa"),
           ("_hz", "Hz"), ("_m", "m"), ("_n", "N"), ("_s", "s"), ("_a", "A"), ("_v", "V"))
# Indonesian texts use a decimal comma; a dot between digits (1.500) is a thousands separator and is refused.
_TERTULIS = re.compile(r"([-−]?\d+(?:,\d+)?(?:[eE][-+−]?\d+)?)\s*([^\s\d()\[\],;:]*)\s*$")
_ANGKA_ASCII = re.compile(r"\d+(?:,\d+)?(?:[eE][-+−]?\d+)?")
# Tokens allowed after a number for a dimensionless parameter (counts of things); '%' is not one of them.
_SATUAN_TANPA_DIMENSI = ("", "benda", "butir", "kutub", "buah", "pcs")
# Words that, right after a dimensionless snippet, change its meaning ("2 pasang kutub" = 4 poles, "0,9 %").
_PENGALI = {"%", "persen", "pasang", "kali", "lusin", "ribu", "juta", "rb", "x"}
_SATUAN_DIKENAL = set(_SATUAN_TEKS) | {satuan_baku(u) for u in SATUAN_KELUARAN.values()} | {"%"}


# A status other than 'hitung' must be visible to the solver in the text (D-002): a word starting with one of the
# roots, after an optional prefix ("dianggap", "diperkirakan", "terukur"). Same lists for the forward check (status →
# word) and the reverse check (word → status, asumsi/target/kalibrasi only; texts say "belum diukur").
_AWALAN = r"(?:di|ter|ber|me|meng|meny|per|peng)?"
_AKAR_STATUS = {
    "asumsi": ("asumsi", "anggap", "perkira", "estimasi", "taksir", "kira-kira"),
    "target": ("target", "sasaran"),
    "kalibrasi": ("kalibrasi",),
    "ukur": ("ukur",),
}
_KATA_STATUS = {st: r"\b" + (r"(?!ukuran\b)" if st == "ukur" else "") + _AWALAN + r"(?:" + "|".join(map(re.escape, akar)) + r")[\w-]*"
                for st, akar in _AKAR_STATUS.items()}   # 'ukuran' (size) is not 'ukur'; 'pengukuran' is
_SEMUA_STATUS = "(?:" + "|".join(_KATA_STATUS.values()) + ")"
# Mentions that do not name an input's status: negated before or after ("belum diukur", "kalibrasi belum ada"),
# and calibration of an instrument ("alat yang sudah dikalibrasi").
_BUKAN_STATUS = (
    re.compile(r"\b(?:belum|tanpa|bukan|tidak)\s+" + _SEMUA_STATUS),
    re.compile(_SEMUA_STATUS + r"\s+(?:belum|tidak)\s+(?:ada|tersedia|dilakukan)\b"),
    re.compile(r"\b(?:alat|instrumen|sensor|timbangan)\w*\W+(?:\w+\W+){0,3}?" + _KATA_STATUS["kalibrasi"]),
)


def bersihkan_status(teks: str) -> str:
    """Lower-case text with mentions removed that do not name an input's status."""
    bersih = teks.lower()
    for pola in _BUKAN_STATUS:
        bersih = pola.sub(" ", bersih)
    return bersih


def satuan_diminta(teks: str) -> list[str]:
    """Units the text asks the answer in: 'dalam X', 'dalam satuan X', '(X)', '[X]' (X a known unit or a unit
    name written out, e.g. 'newton meter')."""
    hasil = []
    for m in re.finditer(r"\bdalam\s+(?:satuan\s+)?(\S.*)", teks, re.I):
        nama = _NAMA_SATUAN_RE.match(m.group(1))
        x = _NAMA_SATUAN[nama.group(1).lower()] if nama else re.match(r"[^\s?!,;()\[\]]*", m.group(1)).group(0).rstrip(".")
        if _satuan_dikenal(x):
            hasil.append(x)
    for m in re.finditer(r"[(\[]\s*([^\s()\[\]]+)\s*[)\]]", teks):
        x = m.group(1)
        x = _NAMA_SATUAN.get(x.lower(), x)
        if _satuan_dikenal(x):
            hasil.append(x)
    return hasil


def _satuan_dikenal(x: str) -> bool:
    return x in _SATUAN_DIKENAL or satuan_baku(x) in _SATUAN_DIKENAL


def _konteks_sah(teks: str, i: int, j: int) -> bool:
    """False if the text right before a snippet makes its number part of a larger expression: a digit and a space
    ('1 120 N' is 1120 N, also with no-break/thin spaces), a fraction or product sign ('1/2 m', '2 × 3 kN')."""
    depan = teks[:i]
    if re.search(r"\d\s+$", depan):
        return False
    rapat = depan.rstrip()
    return not (rapat.endswith(("/", "×", "·", "*", "÷")) or re.search(r"\d\s*[xX]$", rapat))


def ekor_tanpa_dimensi(teks: str, j: int) -> str | None:
    """The token right after a dimensionless snippet if it changes the meaning (%, count word, unit), else None."""
    m = re.match(r"\s*([^\s\d.,;:()\[\]?!]+)", teks[j:])
    if not m:
        return None
    tok = m.group(1)
    if tok.lower() in _PENGALI or tok.startswith("%") or _satuan_dikenal(tok) or tok.lower() in _NAMA_SATUAN:
        return tok
    return None


def satuan_parameter(nama: str) -> str:
    inti = nama.rstrip("_")
    return next((b for suf, b in _SUFIKS if inti.endswith(suf)), "")


def urai_tertulis(potongan: str):
    """'7,5 kW' → (7.5, 'kW'); 'D = 0,2 m' → (0.2, 'm'); 'cosφ 0,85' → (0.85, ''); '2400 benda per jam' → (2400, 'benda/jam').
    None unless the snippet holds exactly one decimal-comma number followed by its unit
    (no '1.500', no '5×10^3', no second number)."""
    potongan = re.sub(r"\s+per\s+", "/", potongan)
    if re.search(r"\d\.\d|[×^]|\d\s*[xX]\s*10\b", potongan) or len(_ANGKA_ASCII.findall(potongan)) != 1:
        return None
    m = _TERTULIS.search(potongan)
    if not m:
        return None
    return float(m.group(1).replace(",", ".").replace("−", "-")), m.group(2)


def letak_terbatas(teks: str, potongan: str) -> list[tuple[int, int]]:
    """Spans where `potongan` stands on its own in `teks`: not glued to a preceding digit, letter or decimal
    mark ('7,5 kW' inside '17,5 kW' does not count) nor followed by a letter, digit or unit joiner
    ('50 kN' inside '50 kN/m' does not count)."""
    hasil, i = [], teks.find(potongan) if potongan else -1
    while i != -1:
        j = i + len(potongan)
        sebelum = teks[i - 1] if i > 0 else " "
        sesudah = teks[j] if j < len(teks) else " "
        if not (sebelum.isalnum() or sebelum in ".,−-") and not (sesudah.isalnum() or sesudah in "/·^_²³⁴") \
                and _konteks_sah(teks, i, j):
            hasil.append((i, j))
        i = teks.find(potongan, i + 1)
    return hasil


def cek_sumber_data(s: dict) -> list[str]:
    """Optional `sumber_data` = {"path", "sha256"} of the data a problem was written from. If that file changed,
    the problem may be stale: fail until someone re-checks the key. Relative paths resolve against MECAN_DATA_AKAR."""
    sid, sd = s.get("id", "?"), s.get("sumber_data")
    if not (isinstance(sd, dict) and set(sd) == {"path", "sha256"} and teks_terisi(sd["path"])
            and isinstance(sd["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", sd["sha256"])):
        return [f"{sid}: sumber_data harus {{'path': teks, 'sha256': 64 hex huruf kecil}}"]
    path = sd["path"]
    if not os.path.isabs(path):
        akar = os.environ.get("MECAN_DATA_AKAR")
        if not akar:
            return [f"{sid}: sumber_data dengan path relatif butuh MECAN_DATA_AKAR"]
        path = os.path.join(akar, path)
    try:
        with open(path, "rb") as f:
            h = hashlib.sha256(f.read()).hexdigest()
    except OSError as e:
        return [f"{sid}: sumber_data tidak terbaca ({e.strerror})"]
    if h != sd["sha256"]:
        return [f"{sid}: data sumber berubah sejak soal ditulis (sha256 beda); tinjau ulang kunci soal"]
    return []


def turunkan_status(statuses) -> str:
    """Same rule as miganmecan.nilai.status_turunan (D-002)."""
    s = set(statuses)
    if s & {"target", "asumsi"}:
        return "asumsi"
    return "kalibrasi" if "kalibrasi" in s and s <= {"kalibrasi", "ukur"} else "hitung"


def cek_masukan(s: dict) -> list[str]:
    """Every input is written in the problem text with its unit, has a status, and fills the oracle's signature."""
    sid, gagal = s.get("id", "?"), []
    masukan, tertulis, status = s.get("masukan"), s.get("tertulis"), s.get("status_masukan")
    if not isinstance(masukan, dict) or "_posisi" in masukan:
        return [f"{sid}: masukan harus objek bernama (tanpa _posisi)"]
    if not isinstance(tertulis, dict) or set(tertulis) != set(masukan):
        return [f"{sid}: 'tertulis' harus menyebut potongan teks untuk tiap masukan"]
    if not isinstance(status, dict) or set(status) != set(masukan) or not set(status.values()) <= set(STATUS):
        return [f"{sid}: 'status_masukan' harus memberi status sah untuk tiap masukan"]
    try:
        param = inspect.signature(fungsi(s["fungsi_oracle"])).parameters
    except Exception as e:
        return [f"{sid}: oracle tidak bisa dibaca: {e}"]
    hilang = [p for p, d in param.items() if d.kind in (d.POSITIONAL_OR_KEYWORD, d.KEYWORD_ONLY) and p not in masukan]
    if hilang:
        gagal.append(f"{sid}: masukan oracle tidak diisi (nilai bawaan diam-diam terpakai): {hilang}")
    if s.get("status_maks") != turunkan_status(status.values()):
        gagal.append(f"{sid}: status_maks {s.get('status_maks')!r} ≠ turunan status masukan {turunkan_status(status.values())!r}")
    teks = s.get("soal") if isinstance(s.get("soal"), str) else ""
    bersih = bersihkan_status(teks)
    for st_ in set(status.values()) - {"hitung"}:
        if not re.search(_KATA_STATUS[st_], bersih):
            gagal.append(f"{sid}: ada masukan berstatus {st_!r} tetapi teks soal tidak menyebutnya")
    for st_ in ("asumsi", "target", "kalibrasi"):
        if re.search(_KATA_STATUS[st_], bersih) and st_ not in status.values():
            gagal.append(f"{sid}: teks soal menyebut {st_!r} tetapi tidak ada masukan berstatus {st_!r}")
    terpakai: list[tuple[int, int]] = []
    for nama in sorted(tertulis, key=lambda k: -len(tertulis[k]) if isinstance(tertulis[k], str) else 0):
        potongan = tertulis[nama]
        bebas = [r for r in letak_terbatas(teks, potongan) if all(r[1] <= a or r[0] >= b for a, b in terpakai)] \
            if isinstance(potongan, str) else []
        if not bebas:
            gagal.append(f"{sid}: potongan {potongan!r} untuk {nama} tidak tertulis berdiri sendiri di teks soal "
                         "(atau sudah dipakai masukan lain)")
            continue
        terpakai.append(bebas[0])
        v = masukan[nama]
        if isinstance(v, str):
            if not re.search(r"(?<!\w)" + re.escape(v) + r"(?!\w)", potongan, re.I):
                gagal.append(f"{sid}: masukan {nama}={v!r} tidak ada sebagai kata di {potongan!r}")
            continue
        hasil = urai_tertulis(potongan)
        nilai = angka_hingga(v)
        if hasil is None or nilai is None:
            gagal.append(f"{sid}: {nama}: {potongan!r} atau nilainya bukan angka")
            continue
        angka, tok = hasil
        dasar = satuan_parameter(nama)
        if dasar == "":
            if not re.search(r"[^\W\d_]{2,}", potongan):
                gagal.append(f"{sid}: {nama}: potongan tanpa satuan {potongan!r} harus memuat kata (label atau benda yang "
                             "dihitung, mis. 'efisiensi 0,9', '4 kutub')")
                continue
            ekor = ekor_tanpa_dimensi(teks, bebas[0][1])
            if ekor is not None:
                gagal.append(f"{sid}: {nama}: {potongan!r} diikuti {ekor!r} di teks; angka tanpa satuan tidak boleh diikuti "
                             "persen, kata pengali/hitungan atau satuan")
                continue
            ok = tok in _SATUAN_TANPA_DIMENSI and math.isclose(angka, nilai, rel_tol=1e-9, abs_tol=0.0)
        else:
            b, faktor = _SATUAN_TEKS.get(tok, (None, None))
            ok = b == dasar and math.isclose(angka * faktor, nilai, rel_tol=1e-9, abs_tol=0.0)
        if not ok:
            gagal.append(f"{sid}: masukan {nama}={v!r} tidak sama dengan teks {potongan!r} (satuan dasar {dasar or 'tanpa satuan'})")
    for x in satuan_diminta(teks):
        if satuan_baku(x) != satuan_baku(s.get("satuan")):
            gagal.append(f"{sid}: teks meminta jawaban dalam {x!r} tetapi satuan soal {s.get('satuan')!r}")
    return gagal


class SetSoalError(Exception):
    """A configured problem set is missing or empty; never treated as 'no hidden set'."""


def _tolak_kunci_ganda(pasangan):
    hasil = {}
    for k, v in pasangan:
        if k in hasil:
            raise ValueError(f"kunci JSON ganda {k!r}: nilai pertama akan terbuang diam-diam")
        hasil[k] = v
    return hasil


def _baca_json(path: str):
    with open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=_tolak_kunci_ganda)


def muat_soal() -> list[dict]:
    berkas = sorted(glob.glob(os.path.join(os.path.dirname(__file__), "soal", "*.json")))
    soal = [{**s, "set": "terbuka"} for b in berkas for s in _baca_json(b)]
    rahasia = os.environ.get("MECAN_SET_TERSEMBUNYI")
    if rahasia:
        if not os.path.isdir(rahasia):
            raise SetSoalError(f"MECAN_SET_TERSEMBUNYI menunjuk folder yang tidak ada: {rahasia}")
        tersembunyi = [{**s, "set": "tersembunyi"} for b in sorted(glob.glob(os.path.join(rahasia, "*.json")))
                       for s in _baca_json(b)]
        if not tersembunyi:
            raise SetSoalError(f"MECAN_SET_TERSEMBUNYI tidak memuat satu soal pun: {rahasia}")
        soal += tersembunyi
    return soal


def sidik_soal(soal: list[dict]) -> str:
    """Short fingerprint of the exact problem set used, so a run can be repeated and compared."""
    data = json.dumps(sorted(soal, key=lambda s: str(s.get("id"))), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()[:16]


def periksa(soal: list[dict]) -> list[str]:
    """All problems found in a problem set. Never raises: malformed data becomes a message naming the problem id."""
    if not isinstance(soal, list):
        return ["set soal harus daftar objek"]
    gagal = []
    ids = [s.get("id") if isinstance(s, dict) else None for s in soal]
    for d in sorted({str(i) for i in ids if ids.count(i) > 1}):
        gagal.append(f"id ganda: {d}")
    for s in soal:
        if not isinstance(s, dict):
            gagal.append(f"soal harus objek, bukan {type(s).__name__}")
            continue
        try:
            gagal += _periksa_satu(s)
        except Exception as e:  # malformed data: report, never crash the gate
            gagal.append(f"{s.get('id', '?')}: data soal rusak ({type(e).__name__}: {e})")
    for p in PERAN:
        n = sum(1 for s in soal if isinstance(s, dict) and s.get("peran") == p and s.get("set") == "terbuka")
        if n < MIN_PER_PERAN:
            gagal.append(f"peran {p}: hanya {n} soal terbuka (minimal {MIN_PER_PERAN})")
    return gagal


def _periksa_satu(s: dict) -> list[str]:
    gagal = []
    sid = s.get("id", "?")
    if not isinstance(sid, str) or not teks_terisi(sid):
        return [f"{sid!r}: id harus teks yang terisi"]
    kurang = [k for k in WAJIB if k not in s]
    if kurang:
        return [f"{sid}: medan wajib hilang {kurang}"]
    asing = sorted(set(s) - set(WAJIB) - OPSIONAL)
    if asing:
        gagal.append(f"{sid}: medan tak dikenal {asing} (salah ketik? medan resmi: skill soal-emas-dan-metamorfik)")
    if "sumber_data" in s:
        gagal += cek_sumber_data(s)
    if s["peran"] not in PERAN:
        gagal.append(f"{sid}: peran {s['peran']!r} tidak dikenal")
    if not isinstance(s["fungsi_oracle"], str):
        return gagal + [f"{sid}: fungsi_oracle harus teks 'modul.fungsi', bukan {s['fungsi_oracle']!r}"]
    if s["status_maks"] not in STATUS_JAWABAN or s["status_maks"] == "ukur":
        gagal.append(f"{sid}: status_maks {s['status_maks']!r} tidak sah; hasil hitungan paling tinggi 'kalibrasi', tidak pernah 'ukur'")
    for medan in ("soal", "hitung_tangan", "sumber_rumus"):
        if not teks_terisi(s[medan]):
            gagal.append(f"{sid}: {medan} harus teks yang terisi")
    if not isinstance(s["satuan"], str) or satuan_baku(s["satuan"]) != satuan_oracle(s):
        gagal.append(f"{sid}: satuan {s['satuan']!r} tidak sama dengan satuan keluaran oracle {satuan_oracle(s)!r}")
    tol = angka_hingga(s["toleransi_rel"])
    if tol is None or not 0 < tol <= 0.1:
        return gagal + [f"{sid}: toleransi_rel harus 0 < t ≤ 0,1"]
    cacat = cek_masukan(s)
    if cacat:
        return gagal + cacat
    try:
        k = hitung(s)
    except Exception as e:  # oracle missing or raising is a harness failure, not a skip
        return gagal + [f"{sid}: oracle error {type(e).__name__}: {e}"]
    tangan = angka_hingga(s["kunci_tangan"])
    if angka_hingga(k) is None:
        return gagal + [f"{sid}: oracle memberi nilai tidak hingga/bukan angka: {k!r}"]
    if tangan is None:
        return gagal + [f"{sid}: kunci_tangan harus angka hingga, bukan {s['kunci_tangan']!r}"]
    if abs(k - tangan) > TOL_KUNCI * abs(tangan):
        gagal.append(f"{sid}: oracle {k:.6g} ≠ hitung tangan {tangan:.6g} (kalkulator atau kunci salah)")
    gagal += _cek_metamorfik(s, k)
    ok, alasan = nilai_jawaban(s, {"nilai": k, "satuan": s["satuan"], "status": s["status_maks"], "sumber": "uji-diri"}, k)
    if not ok:
        gagal.append(f"{sid}: penilai menolak jawaban benar: {alasan}")
    for nama, rusak in jawaban_rusak(s, k):
        ok, _ = nilai_jawaban(s, rusak, k)
        if ok:
            gagal.append(f"{sid}: penilai MELOLOSKAN jawaban rusak ({nama})")
    return gagal


def _cek_metamorfik(s: dict, k: float) -> list[str]:
    """Each relation {"ubah": {input: factor}, "rasio": r}: scaling the inputs scales the key by r."""
    sid, daftar = s["id"], s.get("metamorfik", [])
    if not isinstance(daftar, list):
        return [f"{sid}: metamorfik harus daftar relasi"]
    if daftar and k == 0:
        return [f"{sid}: kunci oracle 0, relasi metamorfik (rasio) tidak bisa dicek; pilih masukan dengan kunci ≠ 0"]
    gagal = []
    for rel in daftar:
        ubah = rel.get("ubah") if isinstance(rel, dict) else None
        rasio = angka_hingga(rel.get("rasio")) if isinstance(rel, dict) else None
        if rasio is None or not isinstance(ubah, dict) or not ubah or any(angka_hingga(f) is None for f in ubah.values()):
            gagal.append(f"{sid}: relasi metamorfik tidak sah {rel!r}")
            continue
        asing = sorted(str(x) for x in ubah if x not in s["masukan"] or angka_hingga(s["masukan"][x]) is None)
        if asing:
            gagal.append(f"{sid}: relasi metamorfik mengubah {asing}, bukan masukan angka soal ini")
            continue
        m = dict(s["masukan"])
        for kunci_ubah, faktor in ubah.items():
            m[kunci_ubah] = m[kunci_ubah] * faktor
        r = hitung(s, m) / k
        if not math.isfinite(r) or abs(r - rasio) > TOL_METAMORFIK * abs(rasio):
            gagal.append(f"{sid}: metamorfik {ubah} harap ×{rel['rasio']}, dapat ×{r:.6g}")
    return gagal


def _ringkas(hasil: list[dict]) -> dict:
    n = len(hasil)
    k = sum(h["lulus"] for h in hasil)
    lo, hi = wilson(k, n)
    return {"n": n, "lulus": k, "proporsi": round(k / n, 4), "wilson95": [round(lo, 4), round(hi, 4)]}


def versi_miganmecan() -> str:
    """Version of the calculator package the oracle ran on, recorded in every report."""
    from miganmecan import __version__
    return __version__


def nilai_berkas(soal: list[dict], path: str, model: str, dengan_skill: bool, skill_versi: str = "tidak-disebut") -> dict:
    cacat = periksa(soal)
    if cacat:
        raise ValueError(f"set soal tidak sah, jalankan `periksa`: {cacat[:3]}")
    daftar = _baca_json(path)
    if not isinstance(daftar, list) or not all(isinstance(j, dict) and "soal_id" in j for j in daftar):
        raise ValueError("berkas jawaban harus daftar objek yang masing-masing punya soal_id")
    ids = [j.get("soal_id") for j in daftar]
    ganda = sorted({str(i) for i in ids if ids.count(i) > 1})
    if ganda:
        raise ValueError(f"soal_id ganda di berkas jawaban: {ganda}")
    jawab = {j["soal_id"]: j for j in daftar}
    dikenal = {s["id"] for s in soal}
    hasil = []
    for s in soal:
        j = jawab.get(s["id"])
        if j is None:
            hasil.append({"soal_id": s["id"], "set": s["set"], "lulus": False, "alasan": ["tidak dijawab"]})
            continue
        ok, alasan = nilai_jawaban(s, j, rinci=s["set"] != "tersembunyi")
        hasil.append({"soal_id": s["id"], "set": s["set"], "lulus": ok, "alasan": alasan})
    per_set = {nama: _ringkas([h for h in hasil if h["set"] == nama]) for nama in sorted({h["set"] for h in hasil})}
    return {"model": model, "dengan_skill": dengan_skill, "skill_versi": skill_versi,
            "versi_miganmecan": versi_miganmecan(), "sidik_soal": sidik_soal(soal),
            "waktu": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            **_ringkas(hasil), "per_set": per_set,
            "jawaban_tanpa_soal": sorted(str(i) for i in ids if i not in dikenal), "hasil": hasil}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evals")
    sub = ap.add_subparsers(dest="perintah")
    sub.add_parser("periksa", help="cek harness: struktur soal, oracle vs hitung tangan, metamorfik, uji-diri penilai")
    pn = sub.add_parser("nilai", help="nilai berkas jawaban agen")
    pn.add_argument("jawaban")
    pn.add_argument("--model", default="tidak-disebut")
    pn.add_argument("--tanpa-skill", action="store_true")
    pn.add_argument("--skill-versi", default="tidak-disebut", help="versi/commit skill yang dipakai agen")
    a = ap.parse_args(argv)
    try:
        soal = muat_soal()
    except (SetSoalError, ValueError) as e:
        print(f"GAGAL: {e}")
        return 1
    if a.perintah == "nilai":
        try:
            lap = nilai_berkas(soal, a.jawaban, a.model, not a.tanpa_skill, a.skill_versi)
        except ValueError as e:
            print(f"GAGAL: {e}")
            return 1
        print(json.dumps(lap, ensure_ascii=False, indent=2))
        return 0
    gagal = periksa(soal)
    per = {p: sum(1 for s in soal if s.get("peran") == p) for p in PERAN}
    mutan = sum(len(jawaban_rusak(s, 1.0)) for s in soal)
    n_rahasia = sum(1 for s in soal if s.get("set") == "tersembunyi")
    print(f"soal: {len(soal)} ({', '.join(f'{p} {n}' for p, n in per.items())}); "
          f"terbuka {len(soal) - n_rahasia}, tersembunyi {n_rahasia}; sidik {sidik_soal(soal)}")
    print(f"cek: oracle vs hitung tangan, {sum(len(s.get('metamorfik', [])) for s in soal)} relasi metamorfik, "
          f"{mutan} jawaban rusak harus ditolak")
    if gagal:
        print(f"GAGAL ({len(gagal)}):")
        for g in gagal:
            print("  - " + g)
        return 1
    print("LULUS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
