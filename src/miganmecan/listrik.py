"""Machine electrical relations (SI). Screening only: final cable sizing and protection
follow the applicable wiring rules (e.g. PUIL / IEC 60364 / IEC 60204-1) and the
manufacturer's data."""
from __future__ import annotations

import math


def arus_3fasa_a(daya_keluar_kw: float, tegangan_v: float, faktor_daya: float, efisiensi: float) -> float:
    """Line current of a 3-phase motor: I = P_out / (√3 · V · pf · η)."""
    return daya_keluar_kw * 1000 / (math.sqrt(3) * tegangan_v * faktor_daya * efisiensi)


def arus_1fasa_a(daya_keluar_kw: float, tegangan_v: float, faktor_daya: float, efisiensi: float) -> float:
    """Current of a single-phase motor: I = P_out / (V · pf · η)."""
    return daya_keluar_kw * 1000 / (tegangan_v * faktor_daya * efisiensi)


def rpm_sinkron(frekuensi_hz: float, jumlah_kutub: int) -> float:
    """Synchronous speed n_s = 120 f / p."""
    if jumlah_kutub <= 0 or jumlah_kutub % 2:
        raise ValueError("jumlah kutub harus genap positif")
    return 120 * frekuensi_hz / jumlah_kutub


def susut_tegangan_3fasa_persen(arus_a: float, panjang_m: float, luas_mm2: float, tegangan_v: float,
                                resistivitas_ohm_mm2_per_m: float = 0.0175, faktor_daya: float = 0.85) -> float:
    """Approximate 3-phase voltage drop % (resistive part only, copper default):
    ΔV = √3 · I · (ρ·L/A) · cosφ."""
    r = resistivitas_ohm_mm2_per_m * panjang_m / luas_mm2
    return math.sqrt(3) * arus_a * r * faktor_daya / tegangan_v * 100


def anggaran_arus_start_bergiliran_a(arus_jalan_a: list[float], arus_start_a: list[float]) -> dict:
    """Supply current budget [A] for motors on one (e.g. single-phase) supply, started ONE AT A TIME.
    Running current of every motor i and its starting current (same order). Starting motor k while the others
    already run draws  Σrun − run_k + start_k; the worst case over k is `puncak_bergiliran_a`.
    `batas_konservatif_a` = Σrun + max(start) double counts the motor that is starting (safe side).
    Starting all at once would draw Σstart: `puncak_serentak_a` (what staggering avoids). A stagger delay
    long enough for the previous motor to reach speed is a control requirement (contactor timers), not a result here.
    Currents are added arithmetically: an upper bound, since starting current (power factor about 0.3-0.5) and running
    current (about 0.8) are not in phase. Voltage dip at start and the breaker trip curve are separate checks."""
    if (not arus_jalan_a or len(arus_jalan_a) != len(arus_start_a)
            or any(not math.isfinite(x) or x < 0 for x in list(arus_jalan_a) + list(arus_start_a))):
        raise ValueError("arus jalan dan arus start harus daftar sama panjang, angka hingga >= 0, tidak kosong")
    if any(s < j for j, s in zip(arus_jalan_a, arus_start_a)):
        raise ValueError("arus start tidak boleh lebih kecil dari arus jalan")
    total = sum(arus_jalan_a)
    return {"jalan_total_a": total,
            "puncak_bergiliran_a": max(total - j + s for j, s in zip(arus_jalan_a, arus_start_a)),
            "batas_konservatif_a": total + max(arus_start_a),
            "puncak_serentak_a": sum(arus_start_a)}
