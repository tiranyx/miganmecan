"""Closed-form mechanical design formulas (SI units, plain floats).

Function names carry the unit of the result. Inputs are SI unless the parameter
name says otherwise (rpm, kW). These are textbook relations (machine design texts
such as Shigley / Mott / Budynas); they are screening tools, not a substitute for
a reviewed design or FEA.
"""
from __future__ import annotations

import math

# --- power and torque -------------------------------------------------------

def daya_kw(torsi_nm: float, n_rpm: float) -> float:
    """Shaft power [kW] from torque [N·m] and speed [rpm]: P = T·ω."""
    return torsi_nm * 2 * math.pi * n_rpm / 60 / 1000


def torsi_nm(daya_kw_: float, n_rpm: float) -> float:
    """Torque [N·m] from power [kW] and speed [rpm]: T = P/ω = P·60000/(2π·n), exact.
    The handbook constant 9550 is 60000/(2π) = 9549.30 rounded up, so 9550·P/n reads 0.0074 % high;
    regressions against old documents that used 9550 differ by that much, not by a bug."""
    if n_rpm <= 0:
        raise ValueError("n_rpm harus > 0")
    return daya_kw_ * 1000 * 60 / (2 * math.pi * n_rpm)


def daya_motor_kw(daya_beban_kw: float, *efisiensi: float, faktor_layanan: float = 1.0) -> float:
    """Required motor power: load power / product of efficiencies × service factor."""
    eta = 1.0
    for e in efisiensi:
        if not 0 < e <= 1:
            raise ValueError("efisiensi harus 0 < e ≤ 1")
        eta *= e
    return daya_beban_kw / eta * faktor_layanan


def tegangan_izin_pa(tegangan_luluh_pa: float, faktor_keamanan: float) -> float:
    """Allowable stress = yield / safety factor."""
    if faktor_keamanan < 1:
        raise ValueError("faktor keamanan < 1 tidak masuk akal")
    return tegangan_luluh_pa / faktor_keamanan


# --- shafts -----------------------------------------------------------------

def diameter_poros_torsi_m(torsi_nm_: float, tegangan_geser_izin_pa: float) -> float:
    """Minimum solid shaft diameter [m] for pure torsion: d = (16|T| / πτ)^(1/3).
    The sign of T is only its direction; sizing uses the magnitude."""
    if tegangan_geser_izin_pa <= 0:
        raise ValueError("tegangan geser izin harus > 0")
    return (16 * abs(torsi_nm_) / (math.pi * tegangan_geser_izin_pa)) ** (1 / 3)


def diameter_poros_gabungan_m(momen_nm: float, torsi_nm_: float, tegangan_geser_izin_pa: float,
                              km: float = 1.5, kt: float = 1.0) -> float:
    """Solid shaft diameter [m] under bending + torsion (max-shear-stress method with
    shock factors Km, Kt): d = [16/(πτ) · √((Km·M)² + (Kt·T)²)]^(1/3). Signs are directions only."""
    if tegangan_geser_izin_pa <= 0 or km <= 0 or kt <= 0:
        raise ValueError("tegangan geser izin, Km, dan Kt harus > 0")
    ekuivalen = math.hypot(km * momen_nm, kt * torsi_nm_)
    return (16 * ekuivalen / (math.pi * tegangan_geser_izin_pa)) ** (1 / 3)


# --- rolling bearings -------------------------------------------------------

def umur_bantalan_jam(beban_dinamis_c_n: float, beban_ekuivalen_p_n: float, n_rpm: float,
                      jenis: str = "bola") -> float:
    """Basic rating life L10h [h] = (10^6 / 60n) · (C/P)^p, p = 3 (ball) or 10/3 (roller)."""
    p = {"bola": 3.0, "rol": 10 / 3}[jenis]
    return 1e6 / (60 * n_rpm) * (beban_dinamis_c_n / beban_ekuivalen_p_n) ** p


# --- beams and columns ------------------------------------------------------

def balok_sederhana_merata(w_n_per_m: float, panjang_m: float, e_pa: float, i_m4: float) -> dict:
    """Simply supported beam, uniform load: max moment wL²/8, max deflection 5wL⁴/(384EI)."""
    return {
        "momen_maks_nm": w_n_per_m * panjang_m ** 2 / 8,
        "defleksi_maks_m": 5 * w_n_per_m * panjang_m ** 4 / (384 * e_pa * i_m4),
    }


def balok_sederhana_titik_tengah(p_n: float, panjang_m: float, e_pa: float, i_m4: float) -> dict:
    """Simply supported beam, central point load: max moment PL/4, deflection PL³/(48EI)."""
    return {
        "momen_maks_nm": p_n * panjang_m / 4,
        "defleksi_maks_m": p_n * panjang_m ** 3 / (48 * e_pa * i_m4),
    }


def beban_kritis_euler_n(e_pa: float, i_m4: float, panjang_m: float, k: float = 1.0) -> float:
    """Euler buckling load P_cr = π²EI / (K·L)². K = 1 pinned-pinned, 0.5 fixed-fixed, 2 cantilever."""
    return math.pi ** 2 * e_pa * i_m4 / (k * panjang_m) ** 2


def momen_inersia_pipa_kotak_m4(lebar_m: float, tinggi_m: float, tebal_m: float) -> float:
    """Second moment of area of a rectangular hollow section about the axis parallel to its
    width, i.e. for bending in the height direction: I = (b·h³ − b_i·h_i³)/12.
    This is the strong axis only when tinggi_m >= lebar_m; call with the sides swapped for the
    other axis. Sharp corners: real RHS tables are slightly lower because of corner radii."""
    bi, hi = lebar_m - 2 * tebal_m, tinggi_m - 2 * tebal_m
    if bi <= 0 or hi <= 0:
        raise ValueError("tebal terlalu besar untuk ukuran penampang")
    return (lebar_m * tinggi_m ** 3 - bi * hi ** 3) / 12


def daya_kontak_kw(gaya_n: float, kecepatan_m_per_s: float, fraksi_kontak: float = 1.0) -> float:
    """Average power [kW] lost in a sliding contact (brush, scraper, friction belt):
    P = F · v · contact fraction / 1000, with F the friction force and v the relative sliding speed."""
    if gaya_n < 0 or kecepatan_m_per_s < 0:
        raise ValueError("gaya dan kecepatan relatif tidak boleh negatif")
    if not 0 < fraksi_kontak <= 1:
        raise ValueError("fraksi kontak harus 0 < f ≤ 1")
    return gaya_n * kecepatan_m_per_s * fraksi_kontak / 1000


# --- gearbox loading (RISET-008, F13) -----------------------------------------------------------------------------

def torsi_keluar_reduktor_nm(daya_motor_kw: float, n_motor_rpm: float, rasio: float, efisiensi: float) -> float:
    """NOMINAL output torque [N·m] of a motor through a speed reducer: T_out = T_motor · i · η, with
    T_motor = P·60000/(2π·n) the rated motor torque. Use it for "can the motor turn the load": compare with the
    torque the LOAD needs, using the LOWER efficiency (a worm gear's starting efficiency is well below its running
    value and falls with the ratio). It is not what the gearbox feels at a jam: see `torsi_macet_reduktor_nm`."""
    for nama, v in (("daya", daya_motor_kw), ("rpm", n_motor_rpm), ("rasio", rasio)):
        if not v > 0:
            raise ValueError(f"{nama} harus > 0")
    if not 0 < efisiensi <= 1:
        raise ValueError("efisiensi harus 0 < η ≤ 1")
    return torsi_nm(daya_motor_kw, n_motor_rpm) * rasio * efisiensi


def torsi_macet_reduktor_nm(daya_motor_kw: float, n_motor_rpm: float, rasio: float, efisiensi: float,
                            faktor_torsi_maks: float) -> float:
    """Output torque [N·m] the gearbox feels when the load jams: the motor pushes up to its maximum torque, not its
    nominal one. T_jam = T_motor · faktor · i · η. faktor = T_max / T_nominal of the motor: about 2 to 3 for an
    induction motor started direct on line (read breakdown and locked-rotor torque from the motor datasheet), or the
    VFD current limit as a fraction of rated current (e.g. 1.5 for 150 %). Use the UPPER efficiency here (running
    value): more torque reaches the output. Compare with the catalogue's maximum/peak output torque after the
    catalogue service factor. A SUDDEN stall adds the inertia torque of the rotor and of the rotating load on top of the
    motor's maximum torque, so this value is a floor: use a shock service factor or a slip coupling / torque limiter.
    faktor is `asumsi` until read from the motor datasheet or VFD setting."""
    if isinstance(faktor_torsi_maks, bool) or not isinstance(faktor_torsi_maks, (int, float)) \
            or not math.isfinite(faktor_torsi_maks) or faktor_torsi_maks < 1:
        raise ValueError("faktor torsi maksimum harus angka hingga >= 1 (torsi macet tidak lebih kecil dari nominal)")
    return torsi_keluar_reduktor_nm(daya_motor_kw, n_motor_rpm, rasio, efisiensi) * faktor_torsi_maks


def jumlah_reduktor_min(torsi_beban_total_nm: float, torsi_rating_per_reduktor_nm: float,
                        pakai_maks: float = 1.0) -> int:
    """Smallest number of equal gearboxes so that none runs above `pakai_maks` × its rated output torque
    (load shared equally; one drive module per lane/roll group is the usual consequence). pakai_maks <= 1."""
    if torsi_beban_total_nm < 0 or torsi_rating_per_reduktor_nm <= 0:
        raise ValueError("beban tidak boleh negatif dan rating harus > 0")
    if not 0 < pakai_maks <= 1:
        raise ValueError("pakai_maks harus 0 < f ≤ 1")
    return max(1, math.ceil(torsi_beban_total_nm / (torsi_rating_per_reduktor_nm * pakai_maks) - 1e-12))
