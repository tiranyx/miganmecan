"""Guard opening vs safety distance to a hazard zone.

This module checks whether a guard opening of a given shape ("celah" / slot,
"persegi" / square, "bulat" / round) and size `e_mm` keeps a person from
reaching a hazard at `jarak_bahaya_mm`, and inversely finds the largest opening
size allowed for a given distance.

The caller selects the applicable safety-distance table from a licensed source
such as ISO 13857 (https://www.iso.org/standard/69569.html). The caller supplies
a `TabelJarakAman` carrying its own
`sumber` (source) and `status` (one of `miganmecan.nilai.STATUS`).

Lookup rules:
- `validasi_tabel(tabel)` enforces table integrity: at least one row, strictly
  increasing positive `e_maks_mm`, all three shapes present with finite
  non-negative `sr_mm` that never decrease across rows, valid optional
  `celah_pendek = (panjang_maks_mm, sr_mm)` with `panjang_maks_mm > 0` and
  `0 <= sr <= sr_mm["celah"]`, positive `akses_badan_mm` for all three shapes,
  non-empty `sumber`, and valid `status`.
- `cek_bukaan` checks `e_mm > akses_badan_mm[bentuk]` FIRST (whole-body access
  wins even if a table row reaches higher), then selects the first row with
  `e_mm <= e_maks_mm` (inclusive upper bound). For `"celah"`, if the row has a
  `celah_pendek` rule and `panjang_celah_mm <= panjang_maks_mm`, the shorter
  safety distance applies. A distance `>= sr` passes (`"lulus"`).
- `celah_maks_untuk_jarak` returns the `e_maks_mm` of the last row whose
  `sr_mm[bentuk] <= jarak_bahaya_mm`, capped at `akses_badan_mm[bentuk]` (no
  short-slot rule).
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any

from miganmecan.nilai import STATUS

BENTUK = ("celah", "persegi", "bulat")


@dataclass(frozen=True)
class BarisTabel:
    """One opening-size band in a safety-distance table."""

    e_maks_mm: float
    sr_mm: dict
    celah_pendek: tuple | None = None


@dataclass(frozen=True)
class TabelJarakAman:
    """Caller-supplied safety-distance table with source and evidence status."""

    baris: tuple
    akses_badan_mm: dict
    sumber: str
    status: str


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


def _cek_bentuk(bentuk: object) -> str:
    if not isinstance(bentuk, str) or bentuk not in BENTUK:
        raise ValueError(f"bentuk must be one of {BENTUK}, got {bentuk!r}")
    return bentuk


def validasi_tabel(tabel: Any) -> None:
    """Validate a `TabelJarakAman`, raising `ValueError` on any violation."""
    if not isinstance(tabel, TabelJarakAman):
        raise ValueError(f"tabel must be a TabelJarakAman, got {type(tabel).__name__}")
    if not isinstance(tabel.sumber, str) or not tabel.sumber.strip():
        raise ValueError("tabel.sumber must be a non-empty string")
    if not isinstance(tabel.status, str) or tabel.status not in STATUS:
        raise ValueError(f"tabel.status must be one of {STATUS}, got {tabel.status!r}")

    if not isinstance(tabel.akses_badan_mm, dict):
        raise ValueError("tabel.akses_badan_mm must be a dict")
    for b in BENTUK:
        if b not in tabel.akses_badan_mm:
            raise ValueError(f"tabel.akses_badan_mm is missing shape {b!r}")
        _angka_positif(tabel.akses_badan_mm[b], f"tabel.akses_badan_mm[{b!r}]")

    if not isinstance(tabel.baris, (tuple, list)) or len(tabel.baris) == 0:
        raise ValueError("tabel.baris must contain at least one row")

    prev_e: float | None = None
    prev_sr: dict[str, float] = {}

    for i, row in enumerate(tabel.baris):
        if not isinstance(row, BarisTabel):
            raise ValueError(f"tabel.baris[{i}] must be a BarisTabel, got {type(row).__name__}")
        e_maks = _angka_positif(row.e_maks_mm, f"baris[{i}].e_maks_mm")
        if prev_e is not None and e_maks <= prev_e:
            raise ValueError(
                f"baris[{i}].e_maks_mm ({e_maks}) must be strictly greater than previous ({prev_e})"
            )
        prev_e = e_maks

        if not isinstance(row.sr_mm, dict):
            raise ValueError(f"baris[{i}].sr_mm must be a dict")
        row_sr: dict[str, float] = {}
        for b in BENTUK:
            if b not in row.sr_mm:
                raise ValueError(f"baris[{i}].sr_mm is missing shape {b!r}")
            sr = _angka_tak_negatif(row.sr_mm[b], f"baris[{i}].sr_mm[{b!r}]")
            if b in prev_sr and sr < prev_sr[b]:
                raise ValueError(
                    f"baris[{i}].sr_mm[{b!r}] ({sr}) must not decrease below previous ({prev_sr[b]})"
                )
            row_sr[b] = sr
            prev_sr[b] = sr

        if row.celah_pendek is not None:
            if not isinstance(row.celah_pendek, (tuple, list)) or len(row.celah_pendek) != 2:
                raise ValueError(
                    f"baris[{i}].celah_pendek must be a (panjang_maks_mm, sr_mm) pair"
                )
            _angka_positif(row.celah_pendek[0], f"baris[{i}].celah_pendek[0]")
            sr_pendek = _angka_tak_negatif(row.celah_pendek[1], f"baris[{i}].celah_pendek[1]")
            if sr_pendek > row_sr["celah"]:
                raise ValueError(
                    f"baris[{i}].celah_pendek sr ({sr_pendek}) must be <= baris sr_mm['celah'] ({row_sr['celah']})"
                )


def cek_bukaan(
    bentuk: str,
    e_mm: float,
    jarak_bahaya_mm: float,
    tabel: TabelJarakAman,
    panjang_celah_mm: float | None = None,
) -> dict:
    """Check whether opening `e_mm` of shape `bentuk` is safe at `jarak_bahaya_mm`."""
    validasi_tabel(tabel)
    bentuk = _cek_bentuk(bentuk)
    e = _angka_positif(e_mm, "e_mm")
    jarak = _angka_tak_negatif(jarak_bahaya_mm, "jarak_bahaya_mm")

    panjang: float | None = None
    if panjang_celah_mm is not None:
        if bentuk != "celah":
            raise ValueError("panjang_celah_mm is only valid when bentuk is 'celah'")
        panjang = _angka_positif(panjang_celah_mm, "panjang_celah_mm")
        if panjang < e:
            raise ValueError(f"panjang_celah_mm ({panjang}) must be >= e_mm ({e})")

    batas_badan = float(tabel.akses_badan_mm[bentuk])
    if e > batas_badan:
        return {
            "vonis": "akses_badan",
            "sr_mm": None,
            "selisih_mm": None,
            "baris": None,
            "status": tabel.status,
            "sumber": tabel.sumber,
            "pesan": (
                f"Bukaan {bentuk} {e:g} mm melebihi batas akses badan ({batas_badan:g} mm); "
                "jarak aman saja tidak cukup."
            ),
        }

    idx: int | None = None
    for i, row in enumerate(tabel.baris):
        if e <= float(row.e_maks_mm):
            idx = i
            break

    if idx is None:
        akhir = float(tabel.baris[-1].e_maks_mm)
        return {
            "vonis": "di_luar_tabel",
            "sr_mm": None,
            "selisih_mm": None,
            "baris": None,
            "status": tabel.status,
            "sumber": tabel.sumber,
            "pesan": (
                f"Bukaan {bentuk} {e:g} mm berada di atas batas baris terakhir tabel "
                f"({akhir:g} mm)."
            ),
        }

    row = tabel.baris[idx]
    sr = float(row.sr_mm[bentuk])
    if bentuk == "celah" and row.celah_pendek is not None and panjang is not None:
        panjang_maks = float(row.celah_pendek[0])
        if panjang <= panjang_maks:
            sr = float(row.celah_pendek[1])

    selisih = jarak - sr
    if jarak >= sr:
        vonis = "lulus"
        pesan = (
            f"Lulus: jarak bahaya {jarak:g} mm memenuhi jarak aman minimum {sr:g} mm "
            f"(selisih +{selisih:g} mm)."
        )
    else:
        vonis = "gagal"
        pesan = (
            f"Gagal: jarak bahaya {jarak:g} mm kurang dari jarak aman minimum {sr:g} mm "
            f"(selisih {selisih:g} mm)."
        )

    return {
        "vonis": vonis,
        "sr_mm": sr,
        "selisih_mm": selisih,
        "baris": idx,
        "status": tabel.status,
        "sumber": tabel.sumber,
        "pesan": pesan,
    }


def celah_maks_untuk_jarak(
    bentuk: str,
    jarak_bahaya_mm: float,
    tabel: TabelJarakAman,
) -> dict:
    """Largest opening size `e_maks_mm` allowed for `bentuk` at `jarak_bahaya_mm`."""
    validasi_tabel(tabel)
    bentuk = _cek_bentuk(bentuk)
    jarak = _angka_tak_negatif(jarak_bahaya_mm, "jarak_bahaya_mm")

    idx: int | None = None
    for i, row in enumerate(tabel.baris):
        if float(row.sr_mm[bentuk]) <= jarak:
            idx = i

    if idx is None:
        return {
            "e_maks_mm": None,
            "baris": None,
            "status": tabel.status,
            "sumber": tabel.sumber,
        }

    e_maks = min(float(tabel.baris[idx].e_maks_mm), float(tabel.akses_badan_mm[bentuk]))
    return {
        "e_maks_mm": e_maks,
        "baris": idx,
        "status": tabel.status,
        "sumber": tabel.sumber,
    }
