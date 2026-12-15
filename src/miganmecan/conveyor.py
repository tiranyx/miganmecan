"""Screw conveyor relations (SI). Two regimes:

- bulk material: volumetric capacity from swept annulus, pitch, speed and fill fraction;
- discrete items riding on screws (rolling products): advance speed, residence time and
  item throughput. The advance fraction (< 1) captures slip and must be measured on the
  real product before it may leave 'asumsi' status.
"""
from __future__ import annotations

import math


def kapasitas_curah_m3_per_jam(diameter_luar_m: float, diameter_poros_m: float, pitch_m: float,
                               n_rpm: float, fraksi_isi: float) -> float:
    """Q = 60 · (π/4)(D² − d²) · S · n · φ  [m³/h]. Requires D > d ≥ 0, S > 0, n ≥ 0."""
    if not diameter_luar_m > diameter_poros_m >= 0:
        raise ValueError("butuh diameter luar > diameter poros ≥ 0")
    if pitch_m <= 0 or n_rpm < 0:
        raise ValueError("pitch harus > 0 dan putaran ≥ 0")
    if not 0 < fraksi_isi <= 1:
        raise ValueError("fraksi isi harus 0 < φ ≤ 1")
    luas = math.pi / 4 * (diameter_luar_m ** 2 - diameter_poros_m ** 2)
    return 60 * luas * pitch_m * n_rpm * fraksi_isi


def kecepatan_maju_m_per_s(pitch_m: float, n_rpm: float, fraksi_maju: float = 1.0) -> float:
    """Axial advance speed of an item: v = S · n / 60 · advance fraction."""
    if not 0 < fraksi_maju <= 1:
        raise ValueError("fraksi maju harus 0 < f ≤ 1")
    return pitch_m * n_rpm / 60 * fraksi_maju


def waktu_tinggal_s(panjang_efektif_m: float, kecepatan_m_per_s: float, waktu_transfer_s: float = 0.0) -> float:
    """Residence time along a screw path plus any explicit transfer time."""
    return panjang_efektif_m / kecepatan_m_per_s + waktu_transfer_s


def laju_butir_per_jam(butir_dalam_jalur: float, waktu_tinggal_s_: float) -> float:
    """Steady-state item throughput of one lane: N items resident / residence time (Little's law)."""
    return butir_dalam_jalur / waktu_tinggal_s_ * 3600


def rpm_untuk_laju(target_butir_per_jam: float, butir_dalam_jalur: float, panjang_efektif_m: float,
                   pitch_m: float, fraksi_maju: float, waktu_transfer_s: float = 0.0) -> float:
    """Screw speed [rpm] needed so one lane reaches a target item rate."""
    if not 0 < fraksi_maju <= 1:
        raise ValueError("fraksi maju harus 0 < f ≤ 1")
    if target_butir_per_jam <= 0 or butir_dalam_jalur <= 0 or panjang_efektif_m <= 0 or pitch_m <= 0:
        raise ValueError("target laju, butir dalam jalur, panjang efektif dan pitch harus > 0")
    t = butir_dalam_jalur / target_butir_per_jam * 3600  # required residence time
    t_jalan = t - waktu_transfer_s
    if t_jalan <= 0:
        raise ValueError("waktu transfer sudah melebihi waktu tinggal yang dibutuhkan")
    v = panjang_efektif_m / t_jalan
    return v * 60 / (pitch_m * fraksi_maju)


def torsi_screw_butir_nm(butir_terbebani: float, gaya_per_butir_n: float, jari_jari_m: float,
                         torsi_kosong_nm: float = 0.0) -> float:
    """Screening torque [N·m] of a screw pushing discrete items:
    T = (items engaged at the same time) × (equivalent tangential force per item) × (effective flight radius)
        + idle torque.
    The force per item comes from a friction estimate or a push test, and the idle torque from a run without
    items; neither is derived here. Status follows the weakest input (skill status-angka-bertanda, D-002 amendment):
    any target/asumsi input gives asumsi; kalibrasi only when every input is kalibrasi or ukur; otherwise hitung."""
    if butir_terbebani < 0 or gaya_per_butir_n < 0 or torsi_kosong_nm < 0:
        raise ValueError("jumlah butir, gaya per butir dan torsi kosong tidak boleh negatif")
    if jari_jari_m <= 0:
        raise ValueError("jari-jari efektif harus > 0")
    return butir_terbebani * gaya_per_butir_n * jari_jari_m + torsi_kosong_nm
