"""Upper-bound throughput calculations for manual feeding onto moving holders.

All rate functions in this module compute deterministic upper bounds: they
assume zero hand-time variance and zero missed holders. A discrete-event
simulation with hand-time variance and holder-arrival jitter gives lower real
rates than these formulas.

The hand cycle time (`siklus_tangan_s`) remains an assumption until measured
on a physical mockup or line with a stopwatch. Treat every output here as a
screening bound, not a guaranteed production rate.
"""
from __future__ import annotations

import math


def _pos_float(value: object, name: str) -> float:
    """Validate that value is a finite positive real number (rejecting bool)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(value).__name__}")
    num = float(value)
    if not math.isfinite(num) or num <= 0.0:
        raise ValueError(f"{name} must be finite and > 0, got {value!r}")
    return num


def _nonneg_float(value: object, name: str) -> float:
    """Validate that value is a finite non-negative real number (rejecting bool)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(value).__name__}")
    num = float(value)
    if not math.isfinite(num) or num < 0.0:
        raise ValueError(f"{name} must be finite and >= 0, got {value!r}")
    return num


def _pos_int(value: object, name: str) -> int:
    """Validate that value is a plain int >= 1 (rejecting bool and float)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an int, got {type(value).__name__}")
    if value < 1:
        raise ValueError(f"{name} must be >= 1, got {value!r}")
    return value


def kapasitas_mesin_kg_per_jam(
    selang_dudukan_s: float,
    jalur: int,
    massa_butir_kg: float,
) -> float:
    """Upper-bound machine capacity in kg/h when every holder is filled.

    Formula: 3600 / selang_dudukan_s * jalur * massa_butir_kg.
    """
    selang = _pos_float(selang_dudukan_s, "selang_dudukan_s")
    n_jalur = _pos_int(jalur, "jalur")
    massa = _pos_float(massa_butir_kg, "massa_butir_kg")
    return 3600.0 / selang * n_jalur * massa


def laju_tangan_maks_kg_per_jam(
    siklus_tangan_s: float,
    tangan: int,
    massa_butir_kg: float,
    kelonggaran_lelah: float = 0.0,
    tambahan_jangkauan_s: float = 0.0,
) -> float:
    """Upper-bound manual feeding rate in kg/h for the active hands.

    Formula:
        tangan * 3600 / ((siklus_tangan_s + tambahan_jangkauan_s) * (1 + kelonggaran_lelah))
        * massa_butir_kg
    """
    siklus = _pos_float(siklus_tangan_s, "siklus_tangan_s")
    n_tangan = _pos_int(tangan, "tangan")
    massa = _pos_float(massa_butir_kg, "massa_butir_kg")
    lelah = _nonneg_float(kelonggaran_lelah, "kelonggaran_lelah")
    jangkauan = _nonneg_float(tambahan_jangkauan_s, "tambahan_jangkauan_s")
    waktu_efektif_s = (siklus + jangkauan) * (1.0 + lelah)
    return n_tangan * 3600.0 / waktu_efektif_s * massa


def laju_batas_kg_per_jam(
    selang_dudukan_s: float,
    jalur: int,
    massa_butir_kg: float,
    siklus_tangan_s: float,
    tangan: int,
    kelonggaran_lelah: float = 0.0,
    tambahan_jangkauan_s: float = 0.0,
) -> dict[str, float | str]:
    """Compare machine capacity and manual rate and return the limiting upper bound.

    When both limits are equal, reports ``dibatasi="mesin"``.
    """
    kapasitas_mesin = kapasitas_mesin_kg_per_jam(
        selang_dudukan_s=selang_dudukan_s,
        jalur=jalur,
        massa_butir_kg=massa_butir_kg,
    )
    laju_tangan = laju_tangan_maks_kg_per_jam(
        siklus_tangan_s=siklus_tangan_s,
        tangan=tangan,
        massa_butir_kg=massa_butir_kg,
        kelonggaran_lelah=kelonggaran_lelah,
        tambahan_jangkauan_s=tambahan_jangkauan_s,
    )
    if laju_tangan < kapasitas_mesin:
        dibatasi = "tangan"
        batas = laju_tangan
    else:
        dibatasi = "mesin"
        batas = kapasitas_mesin
    return {
        "kg_per_jam": batas,
        "dibatasi": dibatasi,
        "kapasitas_mesin_kg_per_jam": kapasitas_mesin,
        "laju_tangan_kg_per_jam": laju_tangan,
    }


def siklus_tangan_maks_s(
    target_kg_per_jam: float,
    tangan: int,
    massa_butir_kg: float,
    kelonggaran_lelah: float = 0.0,
    tambahan_jangkauan_s: float = 0.0,
) -> float:
    """Maximum base hand cycle (seconds) needed to reach a target kg/h.

    Formula:
        tangan * 3600 * massa_butir_kg / (target_kg_per_jam * (1 + kelonggaran_lelah))
        - tambahan_jangkauan_s

    Raises ValueError if the required base cycle is <= 0.
    """
    target = _pos_float(target_kg_per_jam, "target_kg_per_jam")
    n_tangan = _pos_int(tangan, "tangan")
    massa = _pos_float(massa_butir_kg, "massa_butir_kg")
    lelah = _nonneg_float(kelonggaran_lelah, "kelonggaran_lelah")
    jangkauan = _nonneg_float(tambahan_jangkauan_s, "tambahan_jangkauan_s")
    siklus = n_tangan * 3600.0 * massa / (target * (1.0 + lelah)) - jangkauan
    if not math.isfinite(siklus) or siklus <= 0.0:
        raise ValueError(
            f"target_kg_per_jam={target!r} is unreachable with tambahan_jangkauan_s={jangkauan!r}"
        )
    return siklus


def kerja_orang_jam_per_ton(orang: int, kg_per_jam: float) -> float:
    """Labour intensity in person-hours per tonne (1000 kg)."""
    n_orang = _pos_int(orang, "orang")
    laju = _pos_float(kg_per_jam, "kg_per_jam")
    return n_orang / (laju / 1000.0)


def jumlah_mesin(kebutuhan_kg_per_jam: float, kg_per_jam_per_mesin: float) -> int:
    """Minimum whole number of machines to meet demand, avoiding float creep."""
    kebutuhan = _pos_float(kebutuhan_kg_per_jam, "kebutuhan_kg_per_jam")
    per_mesin = _pos_float(kg_per_jam_per_mesin, "kg_per_jam_per_mesin")
    rasio = kebutuhan / per_mesin
    terdekat = round(rasio)
    if terdekat >= 1 and math.isclose(rasio, terdekat, rel_tol=1e-12, abs_tol=0.0):
        return int(terdekat)
    return int(math.ceil(rasio))


def butir_per_detik_per_orang(
    kg_per_jam: float,
    orang: int,
    massa_butir_kg: float,
) -> float:
    """Average items handled per second by each operator."""
    laju = _pos_float(kg_per_jam, "kg_per_jam")
    n_orang = _pos_int(orang, "orang")
    massa = _pos_float(massa_butir_kg, "massa_butir_kg")
    return laju / massa / 3600.0 / n_orang


def _main() -> None:
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Batas atas laju umpan manual (kg/jam).")
    parser.add_argument("--json", action="store_true", required=True, help="Cetak ringkasan JSON")
    parser.add_argument("--selang-dudukan-s", type=float, required=True)
    parser.add_argument("--jalur", type=int, required=True)
    parser.add_argument("--massa-butir-kg", type=float, required=True)
    parser.add_argument("--siklus-tangan-s", type=float, required=True)
    parser.add_argument("--tangan", type=int, required=True)
    parser.add_argument("--kelonggaran-lelah", type=float, default=0.0)
    parser.add_argument("--tambahan-jangkauan-s", type=float, default=0.0)
    args = vars(parser.parse_args())
    del args["json"]
    try:
        result = laju_batas_kg_per_jam(**args)
        print(json.dumps(result, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    _main()
