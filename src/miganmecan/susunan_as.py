"""Parts stacked on a shaft: bore clearance and in-situ swap-ability.

Models a shaft running from end "A" to end "B" with elements listed in order
A -> B:
- "lepas": a sliding part on the shaft (blade, spacer, flange, sprocket) with
  `lubang_min_mm` (minimum bore = nominal + lower deviation).
- "tetap": a fixed obstruction (bearing seated in the frame, press-fit hub,
  welded collar) that blocks passage.
- "bahu": a shaft shoulder of `diameter_mm`; a sliding part passes it only when
  `lubang_min_mm > diameter_mm`.

Checks performed by `cek_susunan`:
1. Bore clearance (`pas`): for every "lepas" part, `celah_mm = lubang_min_mm -
   diameter_as_maks_mm`. It passes (`lulus`) only if `celah_mm > 0` AND
   `celah_mm >= celah_min_mm`.
2. In-situ removal (`lepas`): a "lepas" part can slide off toward an end in
   `ujung_terbuka` ("A" or "B") only when every element between it and that end
   is passable: "tetap" blocks passage, "bahu" requires the part's bore to be
   strictly larger than the shoulder diameter, and any intervening "lepas" part
   must itself be removable toward that same end (and appears in
   `lepas_dulu[end]`, outermost first). Parts with no open removable end are
   flagged `perlu_bongkar_as = True`.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable

JENIS = ("lepas", "tetap", "bahu")
_UJUNG_SAH = ("A", "B")


@dataclass(frozen=True)
class Elemen:
    """One element along a shaft, ordered from end A to end B."""

    nama: str
    jenis: str
    lubang_min_mm: float | None = None
    diameter_mm: float | None = None


def _angka(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(value).__name__}")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{name} must be finite, got {value!r}")
    return num


def _angka_positif(value: object, name: str) -> float:
    num = _angka(value, name)
    if num <= 0.0:
        raise ValueError(f"{name} must be > 0, got {value!r}")
    return num


def _angka_tak_negatif(value: object, name: str) -> float:
    num = _angka(value, name)
    if num < 0.0:
        raise ValueError(f"{name} must be >= 0, got {value!r}")
    return num


def cek_susunan(
    diameter_as_maks_mm: float,
    elemen: Iterable[Elemen],
    celah_min_mm: float = 0.0,
    ujung_terbuka: Iterable[str] = ("A", "B"),
) -> dict:
    """Check bore clearances and in-situ removability for elements on a shaft."""
    d_as = _angka_positif(diameter_as_maks_mm, "diameter_as_maks_mm")
    c_min = _angka_tak_negatif(celah_min_mm, "celah_min_mm")

    if isinstance(ujung_terbuka, (str, bytes)):
        raise ValueError("ujung_terbuka must be an iterable of 'A'/'B', not a string")
    try:
        ujung_list = list(ujung_terbuka)
    except TypeError as exc:
        raise ValueError("ujung_terbuka must be an iterable of 'A'/'B'") from exc
    terbuka: set[str] = set()
    for u in ujung_list:
        if not isinstance(u, str) or u not in _UJUNG_SAH:
            raise ValueError(f"ujung_terbuka entries must be in {_UJUNG_SAH}, got {u!r}")
        terbuka.add(u)

    if isinstance(elemen, (str, bytes)):
        raise ValueError("elemen must be an iterable of Elemen")
    try:
        daftar = list(elemen)
    except TypeError as exc:
        raise ValueError("elemen must be an iterable of Elemen") from exc
    if not daftar:
        raise ValueError("elemen must not be empty")

    nama_terpakai: set[str] = set()
    lubang_per_idx: dict[int, float] = {}
    bahu_per_idx: dict[int, float] = {}

    for i, el in enumerate(daftar):
        if not isinstance(el, Elemen):
            raise ValueError(f"elemen[{i}] must be an Elemen, got {type(el).__name__}")
        if not isinstance(el.nama, str) or not el.nama.strip():
            raise ValueError(f"elemen[{i}].nama must be a non-empty string")
        if el.nama in nama_terpakai:
            raise ValueError(f"duplicate element name: {el.nama!r}")
        nama_terpakai.add(el.nama)

        if not isinstance(el.jenis, str) or el.jenis not in JENIS:
            raise ValueError(f"elemen[{i}].jenis must be one of {JENIS}, got {el.jenis!r}")

        if el.jenis == "lepas":
            if el.lubang_min_mm is None:
                raise ValueError(f"elemen {el.nama!r} ('lepas') requires lubang_min_mm > 0")
            lubang_per_idx[i] = _angka_positif(el.lubang_min_mm, f"elemen[{i}].lubang_min_mm")
        elif el.jenis == "bahu":
            if el.diameter_mm is None:
                raise ValueError(f"elemen {el.nama!r} ('bahu') requires diameter_mm > 0")
            bahu_per_idx[i] = _angka_positif(el.diameter_mm, f"elemen[{i}].diameter_mm")

    # 1. Bore clearance check for every sliding ("lepas") part, A -> B.
    pas: list[dict] = []
    for i, el in enumerate(daftar):
        if el.jenis != "lepas":
            continue
        lubang = lubang_per_idx[i]
        celah = lubang - d_as
        lulus = celah > 0.0 and celah >= c_min
        pas.append(
            {
                "nama": el.nama,
                "lubang_min_mm": lubang,
                "celah_mm": celah,
                "lulus": lulus,
            }
        )

    # 2. Removal toward end "A" (outermost = index 0).
    urutan_a: dict[int, list[str]] = {}
    if "A" in terbuka:
        for i, el in enumerate(daftar):
            if el.jenis != "lepas":
                continue
            lubang = lubang_per_idx[i]
            bisa = True
            dulu: list[str] = []
            for j in range(0, i):
                lain = daftar[j]
                if lain.jenis == "tetap":
                    bisa = False
                    break
                if lain.jenis == "bahu":
                    if not (lubang > bahu_per_idx[j]):
                        bisa = False
                        break
                else:  # "lepas"
                    if j not in urutan_a:
                        bisa = False
                        break
                    dulu.append(lain.nama)
            if bisa:
                urutan_a[i] = dulu

    # 3. Removal toward end "B" (outermost = index n - 1).
    urutan_b: dict[int, list[str]] = {}
    if "B" in terbuka:
        n = len(daftar)
        for i in range(n - 1, -1, -1):
            el = daftar[i]
            if el.jenis != "lepas":
                continue
            lubang = lubang_per_idx[i]
            bisa = True
            dulu = []
            for j in range(n - 1, i, -1):
                lain = daftar[j]
                if lain.jenis == "tetap":
                    bisa = False
                    break
                if lain.jenis == "bahu":
                    if not (lubang > bahu_per_idx[j]):
                        bisa = False
                        break
                else:  # "lepas"
                    if j not in urutan_b:
                        bisa = False
                        break
                    dulu.append(lain.nama)
            if bisa:
                urutan_b[i] = dulu

    # 4. Assemble removal summary in order A -> B.
    lepas_hasil: list[dict] = []
    perlu_bongkar: list[str] = []
    for i, el in enumerate(daftar):
        if el.jenis != "lepas":
            continue
        ujung: list[str] = []
        lepas_dulu: dict[str, list[str]] = {}
        if i in urutan_a:
            ujung.append("A")
            lepas_dulu["A"] = urutan_a[i]
        if i in urutan_b:
            ujung.append("B")
            lepas_dulu["B"] = urutan_b[i]
        perlu = len(ujung) == 0
        if perlu:
            perlu_bongkar.append(el.nama)
        lepas_hasil.append(
            {
                "nama": el.nama,
                "ujung": ujung,
                "lepas_dulu": lepas_dulu,
                "perlu_bongkar_as": perlu,
            }
        )

    return {
        "pas": pas,
        "lepas": lepas_hasil,
        "semua_pas_lulus": all(r["lulus"] for r in pas),
        "perlu_bongkar_as": perlu_bongkar,
    }
