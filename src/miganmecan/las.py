"""Fillet weld screening (SI). Simplified throat-shear method; final weld design
follows the governing code (e.g. AWS D1.1 / EN 1993-1-8) and a qualified WPS."""
from __future__ import annotations

import math


def throat_fillet_m(kaki_m: float) -> float:
    """Effective throat of an equal-leg 45° fillet weld: a = s · cos 45° ≈ 0.707 s."""
    return kaki_m * math.cos(math.radians(45))


def tegangan_geser_fillet_pa(gaya_n: float, kaki_m: float, panjang_las_m: float) -> float:
    """Average shear on the throat: τ = F / (a · L)."""
    return gaya_n / (throat_fillet_m(kaki_m) * panjang_las_m)


def kapasitas_fillet_n(kaki_m: float, panjang_las_m: float, tegangan_geser_izin_pa: float) -> float:
    """Allowable force of a fillet weld: F = τ_allow · a · L."""
    return tegangan_geser_izin_pa * throat_fillet_m(kaki_m) * panjang_las_m


def kaki_fillet_min_m(gaya_n: float, panjang_las_m: float, tegangan_geser_izin_pa: float) -> float:
    """Minimum leg size for a given force: s = F / (0.707 · L · τ_allow)."""
    return gaya_n / (math.cos(math.radians(45)) * panjang_las_m * tegangan_geser_izin_pa)
