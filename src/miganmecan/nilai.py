"""Status-tagged engineering values.

Every number in a machine design carries a status. Status only rises through evidence:
a computation can never produce a measured value, and any assumed input makes the
output an assumption too.
"""
from __future__ import annotations

from dataclasses import dataclass, field

# Ordered from weakest to strongest evidence (D-002: five levels).
# kalibrasi = a model fitted to measured data; ukur = measured on the real object.
STATUS = ("target", "asumsi", "hitung", "kalibrasi", "ukur")
_RANK = {"target": 0, "asumsi": 0, "hitung": 1, "kalibrasi": 2, "ukur": 3}
_BUTUH_SUMBER = ("kalibrasi", "ukur")


@dataclass(frozen=True)
class Nilai:
    """A number with unit, evidence status and source."""

    nilai: float
    satuan: str
    status: str
    sumber: str = ""
    catatan: str = field(default="", compare=False)

    def __post_init__(self) -> None:
        if self.status not in STATUS:
            raise ValueError(f"status harus salah satu {STATUS}, bukan {self.status!r}")
        if not self.satuan:
            raise ValueError("satuan wajib diisi; pakai '1' untuk besaran tanpa satuan")
        if self.status in _BUTUH_SUMBER and not self.sumber.strip():
            raise ValueError(f"status {self.status!r} wajib menyebut sumber (data uji, alat ukur, laporan)")


def status_turunan(*masukan: Nilai) -> str:
    """Status of a value computed from inputs: never stronger than its WEAKEST input (D-002, amended 14 Dec 2026).

    - any target/assumption input -> 'asumsi'
    - otherwise 'kalibrasi' only when every input is 'kalibrasi' or 'ukur' and at least one is 'kalibrasi'
    - otherwise -> 'hitung' (a calculation is never a measurement; measured inputs alone give 'hitung')
    """
    if not masukan:
        raise ValueError("butuh minimal satu masukan")
    statuses = {m.status for m in masukan}
    if statuses & {"target", "asumsi"}:
        return "asumsi"
    if "kalibrasi" in statuses and all(_RANK[s] >= _RANK["kalibrasi"] for s in statuses):
        return "kalibrasi"
    return "hitung"


def turunan(nilai: float, satuan: str, *masukan: Nilai, sumber: str) -> Nilai:
    """Build a computed value whose status follows its weakest input."""
    return Nilai(nilai, satuan, status_turunan(*masukan), sumber)
