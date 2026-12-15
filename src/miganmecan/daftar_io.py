"""I/O list totals for a machine control panel (skill urutan-kontrol-dan-io).

A row's count is a plain integer, a per-unit rule {"per": "<variant key>", "kali": k} (k I/O per motor,
per line, ...), or "terbuka" while the count waits for a risk assessment. Open rows are listed, never
counted as zero silently.
"""
from __future__ import annotations

import math

JENIS_IO = ("DI", "DO", "AI", "AO")


def _bulat_nonneg(v, apa: str) -> int:
    if isinstance(v, bool) or not isinstance(v, int) or v < 0:
        raise ValueError(f"{apa} harus bilangan bulat ≥ 0, bukan {v!r}")
    return v


def jumlah_io(baris: list[dict], varian: dict) -> dict:
    """Totals per I/O type for one machine variant, plus the tags whose count is still open.
    `varian` maps unit names to counts, e.g. {"motor": 6, "line": 2}."""
    tag_ada = [r["tag"] for r in baris if isinstance(r, dict) and "tag" in r]
    ganda = sorted({str(t) for t in tag_ada if tag_ada.count(t) > 1})
    if ganda:
        raise ValueError(f"tag I/O ganda {ganda}: satu titik akan terhitung dua kali")
    hasil = {j: 0 for j in JENIS_IO}
    terbuka = []
    for r in baris:
        tag, jenis, jml = r.get("tag", "?"), r.get("jenis"), r.get("jumlah")
        if jenis not in JENIS_IO:
            raise ValueError(f"{tag}: jenis I/O {jenis!r} bukan salah satu {JENIS_IO}")
        if jml == "terbuka":
            terbuka.append(tag)
            continue
        if isinstance(jml, dict):
            if set(jml) != {"per", "kali"}:
                raise ValueError(f"{tag}: aturan jumlah harus {{'per', 'kali'}}, bukan {sorted(jml)}")
            if jml["per"] not in varian:
                raise ValueError(f"{tag}: varian tidak punya jumlah {jml['per']!r}")
            hasil[jenis] += _bulat_nonneg(jml["kali"], f"{tag} kali") * _bulat_nonneg(varian[jml["per"]], jml["per"])
            continue
        hasil[jenis] += _bulat_nonneg(jml, f"{tag} jumlah")
    hasil["terbuka"] = terbuka
    return hasil


def kapasitas_dengan_cadangan(jumlah: int, cadangan: float) -> int:
    """I/O points to buy for `jumlah` used points and a spare fraction (e.g. 0.2), rounded up."""
    _bulat_nonneg(jumlah, "jumlah")
    if isinstance(cadangan, bool) or not isinstance(cadangan, (int, float)) or not 0 <= cadangan <= 1:
        raise ValueError("cadangan harus 0 ≤ c ≤ 1")
    return math.ceil(round(jumlah * (1 + cadangan), 9))
