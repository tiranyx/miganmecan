"""Resolve a problem's oracle ("module.function") to a tested calculator and evaluate it."""
import importlib
import os
import sys

_SRC = os.path.join(os.path.dirname(__file__), "..", "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)


# Output unit of every oracle ("module.function" or "module.function#output_key"). A problem whose
# `satuan` disagrees with its oracle (e.g. "kN·m" for a function that returns N·m) is rejected by `periksa`.
SATUAN_KELUARAN = {
    "mekanik.torsi_nm": "N·m",
    "mekanik.diameter_poros_torsi_m": "m",
    "mekanik.diameter_poros_gabungan_m": "m",
    "mekanik.balok_sederhana_merata#defleksi_maks_m": "m",
    "mekanik.umur_bantalan_jam": "jam",
    "mekanik.daya_kontak_kw": "kW",
    "conveyor.torsi_screw_butir_nm": "N·m",
    "conveyor.kapasitas_curah_m3_per_jam": "m³/jam",
    "conveyor.kecepatan_maju_m_per_s": "m/s",
    "conveyor.waktu_tinggal_s": "s",
    "conveyor.laju_butir_per_jam": "butir/jam",
    "conveyor.rpm_untuk_laju": "rpm",
    "listrik.arus_3fasa_a": "A",
    "listrik.arus_1fasa_a": "A",
    "listrik.rpm_sinkron": "rpm",
    "listrik.susut_tegangan_3fasa_persen": "%",
    "las.throat_fillet_m": "m",
    "las.kapasitas_fillet_n": "N",
    "las.kaki_fillet_min_m": "m",
}


def satuan_oracle(soal: dict) -> str | None:
    kunci = soal.get("kunci_keluaran")
    nama = soal["fungsi_oracle"] + (f"#{kunci}" if kunci else "")
    return SATUAN_KELUARAN.get(nama)


def fungsi(nama: str):
    modul, _, attr = nama.partition(".")
    if not modul or not attr:
        raise ValueError(f"fungsi_oracle harus 'modul.fungsi', bukan {nama!r}")
    return getattr(importlib.import_module("miganmecan." + modul), attr)


def hitung(soal: dict, masukan: dict | None = None) -> float:
    """Oracle value for a problem; optional overridden inputs (for metamorphic checks)."""
    args = dict(soal["masukan"] if masukan is None else masukan)
    posisi = args.pop("_posisi", [])
    hasil = fungsi(soal["fungsi_oracle"])(*posisi, **args)
    kunci = soal.get("kunci_keluaran")
    if kunci:
        hasil = hasil[kunci]
    return float(hasil)
