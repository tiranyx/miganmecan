"""Availability of parts in a bill of materials (RISET-006, RISET-007).

Design rule: a machine that cannot be bought and repaired locally is not finished. Every purchased item
(jenis `beli`, or `beli-pesan` for made-to-order purchases) gets an availability class computed from its
sources and lead time; it is never typed in by hand:

- A: >= 3 independent sources and lead time <= 7 days (common stock size);
- B: 2 sources, or lead time 8-21 days -> needs a named substitute (`pengganti`);
- C: 0-1 source, unknown lead time or > 21 days, second-hand (`bekas`) or imported -> needs a written
  reason (`alasan_c`). A class C item with a reason is exempt from the two-source rule: the reason is the record.

Other line rules:
- jasa (labour or outside service: laser cutting, turning, welder's wage) is a line type of its own: it is not
  bought from stock, so it has no source/availability rules, but it still needs a specification, a quantity with
  a unit and a dated price;
- quantities of bulk material may be fractional when the unit measures (m, kg, l, hours): 0.66 m of shaft stays
  0.66 m instead of being rounded up to 1; piece units (pcs, set) must stay whole numbers, and a float such as
  2.0 is rejected too: in a piece column it usually means a fraction was typed or computed, so write 2;
- a price's status follows how it was obtained (RISET-008): a marketplace/shop listing is `asumsi` however many
  shops show it; `penawaran` only comes from a seller's written reply; `faktur` from an invoice. The optional
  `harga.sumber_harga` (`listing`, `jawaban-tertulis`, `faktur`) is checked against the status when given;
- vague words in a specification (`_KABUR`) are matched as whole words, so a part code that contains "dll" passes.

The output field is `kelas_ketersediaan` (not `kelas`, a word other documents use for other things).
Rows can come from Python dicts or from a CSV with the columns in KOLOM_CSV (`baca_csv`).
"""
from __future__ import annotations

import csv
import math
import re
import unicodedata
from datetime import date

JENIS = ("beli", "beli-pesan", "potong", "tekuk", "bubut", "las", "rakit", "jasa")
DIBELI = ("beli", "beli-pesan")
STATUS_HARGA = ("asumsi", "penawaran", "faktur")   # listing price is an assumption until a quote or invoice exists
SUMBER_HARGA = {"listing": "asumsi", "jawaban-tertulis": "penawaran", "faktur": "faktur"}   # how the price was obtained -> status
# Units that measure (a fractional quantity is meaningful). Piece units are deliberately absent.
SATUAN_UKUR = ("mm", "cm", "m", "km", "g", "kg", "ton", "ml", "l", "liter", "m2", "m²", "m3", "m³", "menit", "jam", "hari")
MAKS_UMUR_HARGA_HARI = 90
_KABUR = ("sejenis", "seadanya", "menyesuaikan", "kira-kira", "bekas", "dll", "sesuai stok")
_KABUR_RE = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(k) for k in _KABUR) + r")(?!\w)")

KOLOM_WAJIB = ("kode", "nama", "spesifikasi", "qty", "satuan", "jenis")
KOLOM_CSV = KOLOM_WAJIB + (
    "modul", "material", "sumber", "harga_nilai", "harga_tanggal", "harga_status", "harga_sumber", "lead_time_hari",
    "bekas", "impor", "pengganti", "alasan_c",
    "ukuran_rancang", "ukuran_stok_terdekat", "ukuran_toleransi", "ukuran_satuan",
)


def _teks(v) -> bool:
    """Text with at least one visible letter or digit; invisible 'filler' letters (U+3164, U+FFA0) do not count."""
    return isinstance(v, str) and any(ch.isalnum() and "FILLER" not in unicodedata.name(ch, "") for ch in v)


def _angka(v) -> float | None:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return None
    return float(v)


def sumber_unik(item: dict) -> int:
    """Distinct sources, ignoring case, spacing and punctuation ('Toko A', 'toko-a', 'Toko A.' are one)."""
    sumber = item.get("sumber")
    if not isinstance(sumber, list):
        return 0
    kunci = {re.sub(r"[\W_]+", " ", str(s).lower()).strip() for s in sumber if _teks(s)}
    return len(kunci - {""})


def _lead_time(item: dict) -> float | None:
    """Lead time in days if it is a finite number >= 0, else None (unknown)."""
    v = _angka(item.get("lead_time_hari"))
    return v if v is not None and v >= 0 else None


def kelas_ketersediaan(item: dict) -> str | None:
    """'A', 'B' or 'C' for purchased items; None for parts made in the workshop."""
    if item.get("jenis") not in DIBELI:
        return None
    n = sumber_unik(item)
    lead = _lead_time(item)
    if item.get("bekas") is True or item.get("impor") is True or n <= 1 or lead is None or lead > 21:
        return "C"
    if n >= 3 and lead <= 7:
        return "A"
    return "B"


def _cek_harga(kode: str, harga, tanggal_cek: date) -> list[str]:
    if not isinstance(harga, dict):
        return [f"{kode}: harga belum ada"]
    pesan = []
    nilai = _angka(harga.get("nilai"))
    if nilai is None or nilai <= 0:
        pesan.append(f"{kode}: harga.nilai harus angka hingga > 0 (tanpa pemisah ribuan)")
    if harga.get("status") not in STATUS_HARGA:
        pesan.append(f"{kode}: harga.status harus salah satu {STATUS_HARGA}")
    if "sumber_harga" in harga:
        wajar = SUMBER_HARGA.get(harga["sumber_harga"])
        if wajar is None:
            pesan.append(f"{kode}: harga.sumber_harga harus salah satu {tuple(SUMBER_HARGA)}")
        elif harga.get("status") != wajar:
            pesan.append(f"{kode}: harga dari {harga['sumber_harga']!r} berstatus {wajar!r}, bukan {harga.get('status')!r} "
                         "(listing toko/marketplace = asumsi; penawaran hanya dari jawaban tertulis penjual)")
    try:
        tgl = date.fromisoformat(str(harga.get("tanggal")))
    except ValueError:
        return pesan + [f"{kode}: harga tanpa tanggal ISO (YYYY-MM-DD)"]
    umur = (tanggal_cek - tgl).days
    if umur < 0:
        pesan.append(f"{kode}: tanggal harga di masa depan")
    elif umur > MAKS_UMUR_HARGA_HARI:
        pesan.append(f"{kode}: harga berumur {umur} hari (maks {MAKS_UMUR_HARGA_HARI}); cek ulang")
    return pesan


def _cek_qty(kode: str, qty, satuan) -> list[str]:
    """Whole number > 0 for piece units; a finite number > 0 (fractions allowed) only when the unit measures."""
    if isinstance(qty, bool) or not isinstance(qty, (int, float)) or not math.isfinite(qty) or qty <= 0:
        return [f"{kode}: qty harus angka hingga > 0 (bilangan bulat untuk pcs/set)"]
    if isinstance(qty, float) and not (isinstance(satuan, str) and satuan.strip().lower() in SATUAN_UKUR):
        return [f"{kode}: qty bukan bilangan bulat hanya untuk satuan ukur {SATUAN_UKUR}; satuan {satuan!r} harus bilangan bulat"]
    return []


def _cek_ukuran(kode: str, ukuran) -> list[str]:
    """Optional {rancang, stok_terdekat, toleransi, satuan}: the stock size actually bought must stay within the
    functional tolerance of the design size (e.g. a pipe diameter against a running clearance)."""
    if not isinstance(ukuran, dict):
        return [f"{kode}: ukuran harus objek {{rancang, stok_terdekat, toleransi, satuan}}"]
    r, s, t = (_angka(ukuran.get(k)) for k in ("rancang", "stok_terdekat", "toleransi"))
    if r is None or s is None or t is None or t <= 0 or not _teks(ukuran.get("satuan")):
        return [f"{kode}: ukuran butuh rancang, stok_terdekat, toleransi > 0 (angka hingga) dan satuan"]
    if abs(s - r) > t:
        return [f"{kode}: ukuran stok terdekat {s:g} {ukuran['satuan']} selisih {abs(s - r):g} dari rancang "
                f"{r:g}, melebihi toleransi fungsional {t:g}; ubah rancangan ke ukuran stok atau pilih stok lain"]
    return []


def cek_bom(baris: list[dict], tanggal_cek: date) -> list[str]:
    """Return problems in a BOM; an empty list means every item is specified and obtainable as declared."""
    if not isinstance(baris, list):
        return ["BOM harus daftar baris"]
    pesan = []
    for item in baris:
        if not isinstance(item, dict):
            pesan.append("ada baris BOM yang bukan objek")
            continue
        kode = item.get("kode") if _teks(item.get("kode")) else "?"
        if kode == "?":
            pesan.append("ada baris tanpa kode")
        if not _teks(item.get("nama")):
            pesan.append(f"{kode}: nama kosong")
        spes = item.get("spesifikasi")
        if not _teks(spes) or _KABUR_RE.search(spes.lower()):
            pesan.append(f"{kode}: spesifikasi kabur {spes!r}; tulis ukuran/standar yang bisa dibeli (mis. UCP205, V-belt A-45)")
        pesan += _cek_qty(kode, item.get("qty"), item.get("satuan"))
        if not _teks(item.get("satuan")):
            pesan.append(f"{kode}: satuan kosong")
        if "modul" in item and not _teks(item.get("modul")):
            pesan.append(f"{kode}: modul harus teks (nama modul di pohon modul)")
        if "kelas" in item:
            pesan.append(f"{kode}: medan 'kelas' ambigu; kelas ketersediaan dihitung (kelas_ketersediaan), jangan diisi tangan")
        for medan in ("bekas", "impor"):
            if medan in item and not isinstance(item[medan], bool):
                pesan.append(f"{kode}: {medan} harus ya/tidak (bool), bukan {item[medan]!r}")
        if "ukuran" in item:
            pesan += _cek_ukuran(kode, item["ukuran"])
        jenis = item.get("jenis")
        if jenis not in JENIS:
            pesan.append(f"{kode}: jenis {jenis!r} tidak dikenal ({', '.join(JENIS)})")
            continue
        kelas = kelas_ketersediaan(item)   # None for a workshop-made part
        if "kelas_ketersediaan" in item and item["kelas_ketersediaan"] != kelas:
            pesan.append(f"{kode}: kelas_ketersediaan tertulis {item['kelas_ketersediaan']!r}, hasil hitung {kelas!r}")
        if jenis == "jasa":
            pesan += _cek_harga(kode, item.get("harga"), tanggal_cek)
            continue
        if jenis not in DIBELI:
            if not _teks(item.get("material")):
                pesan.append(f"{kode}: part buatan wajib menyebut material")
            continue
        if not isinstance(item.get("sumber"), list):
            pesan.append(f"{kode}: sumber harus daftar toko/distributor, bukan {type(item.get('sumber')).__name__}")
        lead = item.get("lead_time_hari")
        if lead is not None and (_angka(lead) is None or _angka(lead) < 0):
            pesan.append(f"{kode}: lead_time_hari harus angka hingga ≥ 0, bukan {lead!r}")
        alasan_c = _teks(item.get("alasan_c"))
        if sumber_unik(item) < 2 and not (kelas == "C" and alasan_c):
            pesan.append(f"{kode}: sumber beli kurang dari 2 (toko/marketplace/distributor berbeda)")
        pesan += _cek_harga(kode, item.get("harga"), tanggal_cek)
        if kelas == "B" and not _teks(item.get("pengganti")):
            pesan.append(f"{kode}: kelas B wajib menyebut pengganti (ukuran/merek lain yang setara)")
        if kelas == "C" and not alasan_c:
            pesan.append(f"{kode}: kelas C (sumber tunggal/bekas/impor/lead time panjang) wajib alasan_c tertulis")
    return pesan


def tandai(baris: list[dict]) -> list[dict]:
    """Copies of the rows with the computed `kelas_ketersediaan` (None for workshop-made parts)."""
    return [{**item, "kelas_ketersediaan": kelas_ketersediaan(item)} for item in baris]


def ringkas(baris: list[dict], per_modul: bool = False) -> dict:
    """Count purchased items per availability class, overall or per `modul`."""
    def kosong():
        return {"A": 0, "B": 0, "C": 0}
    hasil: dict = {} if per_modul else kosong()
    for item in baris:
        k = kelas_ketersediaan(item)
        if not k:
            continue
        if per_modul:
            hasil.setdefault(item.get("modul") or "-", kosong())[k] += 1
        else:
            hasil[k] += 1
    return hasil


_ANGKA_CSV = re.compile(r"-?\d+(?:[.,]\d+)?")
# '1.500' / '60.325': a nonzero 1-3 digit integer part, a separator and exactly three digits reads as thousands or decimal.
_AMBIGU_CSV = re.compile(r"-?[1-9]\d{0,2}[.,]\d{3}")
_YA = {"ya", "y", "true", "1"}
_TIDAK = {"tidak", "t", "n", "false", "0", ""}


def _angka_csv(s: str):
    """'12,5' or '12.5' → 12.5; '1500' → 1500; '0.125' → 0.125. A nonzero 1-3 digit integer part followed by a
    separator and exactly three digits ('1.500', '1,500', '60.325') is ambiguous (thousands or decimal) and is kept
    as text, so cek_bom reports it instead of guessing."""
    s = s.strip()
    if not _ANGKA_CSV.fullmatch(s) or _AMBIGU_CSV.fullmatch(s):
        return s
    x = float(s.replace(",", "."))
    return int(x) if x.is_integer() and not re.search(r"[.,]", s) else x


def _bool_csv(s: str):
    k = s.strip().lower()
    return True if k in _YA else False if k in _TIDAK else s


def baca_csv(path: str) -> list[dict]:
    """Read a BOM CSV with the columns of KOLOM_CSV (header row required; `sumber` separated by ';').
    Unknown or missing required columns raise ValueError; doubtful cell values are kept as text for cek_bom."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        pembaca = csv.DictReader(f)
        kolom = list(pembaca.fieldnames or [])
        ganda = sorted({k for k in kolom if kolom.count(k) > 1})
        if ganda:
            raise ValueError(f"kolom CSV ganda {ganda}: nilai kolom pertama akan tertimpa diam-diam")
        if "kelas" in kolom:
            raise ValueError("kolom 'kelas' ambigu: kelas ketersediaan dihitung, hapus kolom itu")
        asing = [k for k in kolom if k not in KOLOM_CSV]
        kurang = [k for k in KOLOM_WAJIB if k not in kolom]
        if asing or kurang:
            raise ValueError(f"kolom CSV tidak sesuai skema: asing {asing}, kurang {kurang}")
        baris = []
        for r in pembaca:
            if None in r or any(v is None for v in r.values()):
                raise ValueError(f"baris {pembaca.line_num}: jumlah kolom tidak sama dengan header "
                                 "(koma di dalam teks? beri tanda kutip)")
            r = {k: v.strip() for k, v in r.items()}
            item = {k: r[k] for k in ("kode", "nama", "spesifikasi", "satuan", "jenis")}
            item["qty"] = int(r["qty"]) if r["qty"].isdigit() else _angka_csv(r["qty"])
            for k in ("modul", "material", "pengganti", "alasan_c"):
                if r.get(k):
                    item[k] = r[k]
            if "sumber" in r:
                item["sumber"] = [s.strip() for s in r["sumber"].split(";") if s.strip()]
            if any(r.get(k) for k in ("harga_nilai", "harga_tanggal", "harga_status", "harga_sumber")):
                item["harga"] = {"nilai": _angka_csv(r.get("harga_nilai", "")), "tanggal": r.get("harga_tanggal", ""),
                                 "status": r.get("harga_status", "")}
                if r.get("harga_sumber"):
                    item["harga"]["sumber_harga"] = r["harga_sumber"]
            if r.get("lead_time_hari"):
                item["lead_time_hari"] = _angka_csv(r["lead_time_hari"])
            for k in ("bekas", "impor"):
                if k in r:
                    item[k] = _bool_csv(r[k])
            if any(r.get(k) for k in ("ukuran_rancang", "ukuran_stok_terdekat", "ukuran_toleransi", "ukuran_satuan")):
                item["ukuran"] = {"rancang": _angka_csv(r.get("ukuran_rancang", "")),
                                  "stok_terdekat": _angka_csv(r.get("ukuran_stok_terdekat", "")),
                                  "toleransi": _angka_csv(r.get("ukuran_toleransi", "")),
                                  "satuan": r.get("ukuran_satuan", "")}
            baris.append(item)
    return baris
