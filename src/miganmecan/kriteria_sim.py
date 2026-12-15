"""Pre-registered simulation pass criteria, scored by code (RISET-008, F2).

Write the criteria BEFORE the first run, lock them, and score the result file with these functions instead of
reading it by eye. Thresholds are parameters the project fills in; nothing here is a measured value. All results of a
rigid-body simulation stay labelled "simulasi, belum dikalibrasi" (level L2, skill `tingkat-simulasi-mesin`).
Pure functions on plain numbers and lists; no file reading.
"""
from __future__ import annotations

import math


def _hingga(x) -> bool:
    return not isinstance(x, bool) and isinstance(x, (int, float)) and math.isfinite(x)


def lulus_durasi(durasi_s: float, pemanasan_s: float, durasi_min_s: float, pemanasan_min_s: float) -> bool:
    """Run is long enough (>= durasi_min) and the warm-up that is excluded from scoring is >= pemanasan_min,
    and the scored window (durasi − pemanasan) is not empty."""
    if not all(_hingga(x) and x >= 0 for x in (durasi_s, pemanasan_s, durasi_min_s, pemanasan_min_s)):
        raise ValueError("durasi dan pemanasan harus angka hingga >= 0")
    return durasi_s >= durasi_min_s and pemanasan_s >= pemanasan_min_s and durasi_s > pemanasan_s


def lulus_umpan_campur(ukuran_terumpan: list[float], d_min: float, d_maks: float, laju: float, laju_target: float) -> bool:
    """Mixed feed covers BOTH ends of the size range (something <= D_min and something >= D_max was fed) at a rate
    >= target. Feeding only the easy middle sizes proves nothing."""
    if not ukuran_terumpan or not all(_hingga(x) and x > 0 for x in ukuran_terumpan):
        raise ValueError("ukuran terumpan harus daftar angka hingga > 0, tidak kosong")
    if not (_hingga(d_min) and _hingga(d_maks) and 0 < d_min <= d_maks) or not (_hingga(laju) and _hingga(laju_target)):
        raise ValueError("d_min <= d_maks harus > 0 dan laju harus angka hingga")
    return min(ukuran_terumpan) <= d_min and max(ukuran_terumpan) >= d_maks and laju >= laju_target


def hitung_macet(jejak: list[list[tuple[float, float]]], gerak_min_mm: float, selang_s: float,
                 posisi_keluar_mm: float | None = None) -> int:
    """Number of items that were stuck: some window of at least `selang_s` seconds in which the item moved less than
    `gerak_min_mm` (jam = moved < X mm in Y s). `jejak` has one list per item of (time_s, position_mm), time ascending.
    Movement is the largest minus smallest position in the window (a bounce back and forth is still 'stuck' when small).
    An item that has LEFT the machine and rests in a chute or on the floor is not a jam: give `posisi_keluar_mm` and
    each trace is cut after its first point at or beyond that position. Without it, every trace must already end
    when its item leaves, or the resting item is counted as stuck."""
    if not (_hingga(gerak_min_mm) and gerak_min_mm > 0 and _hingga(selang_s) and selang_s > 0):
        raise ValueError("gerak_min dan selang harus angka hingga > 0")
    if posisi_keluar_mm is not None and not _hingga(posisi_keluar_mm):
        raise ValueError("posisi keluar harus angka hingga")
    macet = 0
    for titik in jejak:
        if posisi_keluar_mm is not None:
            keluar = next((i for i, (_, p) in enumerate(titik) if p >= posisi_keluar_mm), None)
            titik = titik if keluar is None else titik[:keluar + 1]
        for i, (t0, _) in enumerate(titik):
            posisi = []
            for t, p in titik[i:]:
                posisi.append(p)
                if t - t0 >= selang_s:                       # the window [t0, t] is at least Y seconds long
                    if max(posisi) - min(posisi) < gerak_min_mm:
                        macet += 1
                    break
            else:
                break                                        # the item was not observed long enough from here on
            if max(posisi) - min(posisi) < gerak_min_mm:
                break                                        # count each item once
    return macet


def antrean_tumbuh(antrean: list[float], indeks_akhir_pemanasan: int, toleransi: float = 0.0, jendela: int = 1) -> bool:
    """True when the queue at the inlet is still growing: the mean of the last `jendela` values exceeds the mean of
    the `jendela` values ending at the warm-up index by more than `toleransi`. A queue that grows without bound means
    the machine cannot keep up with the feed. With jendela = 1 one end point is compared with one warm-up point, which
    an oscillating queue can fool; use a window of about one oscillation period."""
    if not antrean or not 0 <= indeks_akhir_pemanasan < len(antrean) or not _hingga(toleransi) or toleransi < 0:
        raise ValueError("antrean tidak boleh kosong, indeks pemanasan di dalam daftar, toleransi >= 0")
    if isinstance(jendela, bool) or not isinstance(jendela, int) or jendela < 1 \
            or jendela > indeks_akhir_pemanasan + 1 or jendela > len(antrean) - indeks_akhir_pemanasan - 1:
        raise ValueError("jendela harus bilangan bulat >= 1 yang muat sebelum dan sesudah akhir pemanasan")
    awal = antrean[indeks_akhir_pemanasan + 1 - jendela:indeks_akhir_pemanasan + 1]
    akhir = antrean[-jendela:]
    return sum(akhir) / jendela > sum(awal) / jendela + toleransi


def lulus_laju_keluar(laju_keluar: float, laju_umpan: float, rasio: float = 0.95) -> bool:
    """Steady output rate (after warm-up) is >= `rasio` of the feed rate (default 95 %)."""
    if not (_hingga(laju_keluar) and _hingga(laju_umpan) and laju_umpan > 0 and laju_keluar >= 0 and 0 < rasio <= 1):
        raise ValueError("laju umpan > 0, laju keluar >= 0, 0 < rasio <= 1")
    return laju_keluar >= rasio * laju_umpan


def selisih_ulang_persen(a: float, b: float) -> float:
    """Relative difference [%] of two repeat runs: |a − b| / max(a, b) · 100 (symmetric; 0 when both are 0)."""
    if not (_hingga(a) and _hingga(b) and a >= 0 and b >= 0):
        raise ValueError("laju harus angka hingga >= 0")
    besar = max(a, b)
    return 0.0 if besar == 0 else abs(a - b) / besar * 100


def lulus_ulang(a: float, b: float, maks_persen: float = 5.0) -> bool:
    """Repeat run with the same input agrees within `maks_persen` (default 5 %): a result that does not repeat is noise."""
    return selisih_ulang_persen(a, b) <= maks_persen


def skor(syarat: list[dict]) -> dict:
    """Combine criteria rows {kode, lulus, nilai, ambang}. The run passes only if every row passes AND no row is
    missing a boolean verdict (a missing result file must count as a failure, never as a skip)."""
    if not syarat:
        raise ValueError("daftar kriteria kosong: simulasi tanpa kriteria tidak bisa lulus")
    tidak_sah = [s.get("kode", "?") for s in syarat if not isinstance(s.get("lulus"), bool)]
    gagal = [s.get("kode", "?") for s in syarat if s.get("lulus") is False]
    return {"lulus_semua": not gagal and not tidak_sah, "gagal": gagal, "tidak_sah": tidak_sah,
            "label": "simulasi, belum dikalibrasi"}
