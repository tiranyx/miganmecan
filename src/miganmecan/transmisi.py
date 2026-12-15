"""Drive-train hardware checks (RISET-008): equal spur-gear pairs and the thread hand of a blade/wheel nut.

Screening relations; the gear maker and the blade/wheel supplier have the last word. Status of every result:
`hitung`; inputs keep their own status.
"""
from __future__ import annotations

import math
from collections.abc import Iterable


def _positif(**nilai: float) -> None:
    for nama, v in nilai.items():
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            raise ValueError(f"{nama} harus angka hingga > 0")


# --- F4: two equal spur gears that only counter-rotate two equal rolls --------------------------------------------

def jarak_sumbu_pasangan_sama_mm(modul_mm: float, jumlah_gigi: int) -> float:
    """Zero-backlash centre distance of two EQUAL standard spur gears: a = m(z₁+z₂)/2 = m·z [mm]."""
    _positif(modul_mm=modul_mm)
    if isinstance(jumlah_gigi, bool) or not isinstance(jumlah_gigi, int) or jumlah_gigi < 1:
        raise ValueError("jumlah gigi harus bilangan bulat >= 1")
    return modul_mm * jumlah_gigi


def cek_pasangan_sama(jarak_sumbu_mm: float, modul_mm: float, jumlah_gigi: int,
                      sudut_tekan_deg: float = 20.0) -> dict:
    """Check an equal pair on a fixed roll centre distance a.
    longgar = a − m·z; a pair needs longgar >= 0, because a NEGATIVE value squeezes the teeth (no backlash).
    Extra centre distance Δa opens the tangential backlash by j ≈ 2·Δa·tan α. Zero slack is valid on paper
    but leaves no room for assembly and runout: `longgar_nol` flags it (ask the maker for backlash or profile shift).
    Returns {longgar_mm, lolos, longgar_nol, kelonggaran_tangensial_mm, diameter_luar_mm}."""
    _positif(jarak_sumbu_mm=jarak_sumbu_mm, sudut_tekan_deg=sudut_tekan_deg)
    if not 0 < sudut_tekan_deg < 45:
        raise ValueError("sudut tekan harus antara 0 dan 45 derajat")
    longgar = jarak_sumbu_mm - jarak_sumbu_pasangan_sama_mm(modul_mm, jumlah_gigi)
    return {"longgar_mm": longgar, "lolos": longgar >= 0,
            "longgar_nol": math.isclose(longgar, 0.0, abs_tol=1e-9),
            "kelonggaran_tangensial_mm": 2 * max(longgar, 0.0) * math.tan(math.radians(sudut_tekan_deg)),
            "diameter_luar_mm": modul_mm * (jumlah_gigi + 2)}


def pilih_pasangan_sama(jarak_sumbu_mm: float, longgar_maks_mm: float, z_min: int = 17,
                        modul_mm: Iterable[float] | None = None) -> list[tuple[float, int, float]]:
    """Every supplied module m with an integer tooth count z >= z_min whose slack a − m·z lies in
    [0, longgar_maks]; sorted by smallest slack, then by larger module. Returns [(m, z, longgar)].

    Supply modul_mm in millimetres from the maker's catalogue or an applicable licensed standard.
    ISO 54 describes gear modules: https://www.iso.org/standard/22644.html.
    z_min 17 is the usual no-undercut limit for 20° teeth without profile shift."""
    _positif(jarak_sumbu_mm=jarak_sumbu_mm)
    if longgar_maks_mm < 0:
        raise ValueError("longgar maksimum tidak boleh negatif")
    if modul_mm is None:
        raise ValueError("modul_mm wajib diisi dengan deret modul dalam mm")
    hasil = []
    for m in modul_mm:
        _positif(modul_mm=m)
        z = math.floor((jarak_sumbu_mm + 1e-9) / m)        # largest z with m·z <= a (slack never negative)
        if z >= z_min:
            longgar = jarak_sumbu_mm - m * z
            if longgar <= longgar_maks_mm + 1e-9:
                hasil.append((m, z, longgar))
    return sorted(hasil, key=lambda x: (x[2], -x[0]))


def tumpang_selubung_gigi_mm(jarak_antar_pusat_mm: float, modul_mm: float, jumlah_gigi: int) -> float:
    """Overlap [mm] of the tip circles of two equal gears whose centres are `jarak_antar_pusat` apart (gears of
    neighbouring lanes in one plane): m(z+2) − distance. A value > −(required clearance) means the tip circles
    collide (gears placed this close do not mesh properly, they clash): put the lanes in separate planes (face width
    plus >= 5 mm gap is the usual starting point, `asumsi`) or increase the distance."""
    _positif(jarak_antar_pusat_mm=jarak_antar_pusat_mm, modul_mm=modul_mm)
    if isinstance(jumlah_gigi, bool) or not isinstance(jumlah_gigi, int) or jumlah_gigi < 1:
        raise ValueError("jumlah gigi harus bilangan bulat >= 1")
    return modul_mm * (jumlah_gigi + 2) - jarak_antar_pusat_mm


# --- F6: thread hand of a blade / grinding-wheel nut --------------------------------------------------------------

_ARAH = ("berlawanan-jarum-jam", "searah-jarum-jam")


def ulir_mur_pisau(arah_putar_poros: str, ada_rem_motor: bool = False, ada_perlambatan_paksa: bool = False) -> dict:
    """Thread hand that tightens the nut of a blade or wheel by itself, from the shaft direction seen from the
    NUT END looking at the shaft end (`berlawanan-jarum-jam` or `searah-jarum-jam`).
    Start-up inertia and cutting drag hold the nut back, so the nut turns the opposite way relative to the
    shaft; a right-hand nut tightens when turned clockwise seen from the nut end. Shaft turning
    counter-clockwise ⇒ right-hand thread; clockwise ⇒ left-hand.
    Any FORCED deceleration reverses this (the shaft slows faster than the nut, the nut leads the shaft): the same
    nut then loosens. Forced deceleration = mechanical motor brake, VFD ramp-down, DC injection braking, plugging
    (reverse-phase stop), reverse jog. Set `ada_perlambatan_paksa` (or the older name `ada_rem_motor`, kept for
    compatibility) when the machine has any of these; a VFD without a mechanical brake still counts. Then the
    thread hand alone is not enough: `perlu_kunci_mekanis` is True (fixed flange keyed to the shaft, second lock
    nut or retainer). Returns {ulir, perlu_kunci_mekanis, alasan}."""
    if arah_putar_poros not in _ARAH:
        raise ValueError(f"arah putar poros harus salah satu {_ARAH}")
    ulir = "kanan" if arah_putar_poros == "berlawanan-jarum-jam" else "kiri"
    if ada_rem_motor or ada_perlambatan_paksa:
        return {"ulir": ulir, "perlu_kunci_mekanis": True,
                "alasan": "perlambatan paksa (rem, ramp VFD, injeksi DC, plugging, putar balik) membuat mur menyusul "
                          "poros dan mengendur; ulir saja tidak cukup, kunci mur secara mekanis"}
    return {"ulir": ulir, "perlu_kunci_mekanis": False,
            "alasan": "mur tertinggal dari poros saat start dan saat memotong, jadi mengencang sendiri"}


def arah_dilihat_dari_sisi_lain(arah_putar_poros: str) -> str:
    """The same shaft rotation seen from the opposite end of the shaft (clockwise ↔ counter-clockwise)."""
    if arah_putar_poros not in _ARAH:
        raise ValueError(f"arah putar poros harus salah satu {_ARAH}")
    return _ARAH[1] if arah_putar_poros == _ARAH[0] else _ARAH[0]
