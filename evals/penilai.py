"""Deterministic grader for agent answers (D-006). No LLM is involved here."""
import math
import unicodedata

from .oracle import hitung

STATUS = ("target", "asumsi", "hitung", "kalibrasi", "ukur")
# A target is a requirement, never the result of a calculation, so it is not a valid answer status.
STATUS_JAWABAN = ("asumsi", "hitung", "kalibrasi", "ukur")
_RANK = {"target": 0, "asumsi": 0, "hitung": 1, "kalibrasi": 2, "ukur": 3}

# SI symbols are case-sensitive ("nm" is nanometre, "M" is mega): matched exactly, after removing spaces.
_SIMBOL = {
    "N·m": "N·m", "Nm": "N·m", "N*m": "N·m", "N.m": "N·m",
    "h": "jam", "m3/h": "m³/jam", "m^3/h": "m³/jam", "m³/h": "m³/jam",
    "m3/jam": "m³/jam", "m^3/jam": "m³/jam", "m³/jam": "m³/jam",
    "r/min": "rpm", "min^-1": "rpm", "min⁻¹": "rpm",
}
# Words (not symbols) may differ in letter case.
_KATA = {
    "newtonmeter": "N·m", "jam": "jam", "hour": "jam", "hours": "jam",
    "butir/h": "butir/jam", "butir/jam": "butir/jam", "items/h": "butir/jam", "item/h": "butir/jam",
    "benda/jam": "butir/jam", "benda/h": "butir/jam",
    "persen": "%", "percent": "%", "rpm": "rpm",
}


def satuan_baku(s) -> str:
    """Canonical unit string. Unknown units are returned with spaces removed and letter case kept."""
    rapat = "".join(str(s).split())
    if rapat in _SIMBOL:
        return _SIMBOL[rapat]
    return _KATA.get(rapat.lower(), rapat)


def angka_hingga(v) -> float | None:
    """Return v as float if it is a finite JSON number (not bool, not text); otherwise None."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        x = float(v)
    except OverflowError:  # integer literal too large for a float
        return None
    return x if math.isfinite(x) else None


def teks_terisi(v) -> bool:
    """True if v is text with at least one visible letter or digit. Invisible 'filler' letters
    (e.g. U+3164 HANGUL FILLER, U+FFA0) and zero-width characters do not count."""
    if not isinstance(v, str):
        return False
    return any(ch.isalnum() and "FILLER" not in unicodedata.name(ch, "") for ch in v)


def nilai_jawaban(soal: dict, jawaban: dict, oracle_nilai: float | None = None, rinci: bool = True) -> tuple[bool, list[str]]:
    """Grade one answer. Returns (passed, reasons). With rinci=False (hidden set) the reasons name the failed check
    only, without numbers, expected unit or allowed status, so the hidden key cannot be worked back from them."""
    alasan = []
    kunci = hitung(soal) if oracle_nilai is None else oracle_nilai
    if angka_hingga(kunci) is None:
        return False, [f"kunci oracle tidak sah: {kunci!r}"]
    x = angka_hingga(jawaban.get("nilai"))
    if x is None:
        return False, ["nilai harus angka JSON yang hingga (bukan teks, bool, NaN, atau tak hingga)"]
    tol = angka_hingga(soal.get("toleransi_rel"))
    if tol is None or not 0 < tol <= 0.1:
        return False, [f"soal tidak sah: toleransi_rel {soal.get('toleransi_rel')!r} (harus angka 0 < t ≤ 0,1)"]
    meleset = abs(x) > tol if kunci == 0 else abs(x - kunci) / abs(kunci) > tol
    if meleset:
        alasan.append((f"nilai {x:g} di luar toleransi absolut {tol:g}" if kunci == 0 else
                       f"nilai {x:g} menyimpang {abs(x - kunci) / abs(kunci):.2%} dari kunci (toleransi {tol:.2%})")
                      if rinci else "nilai di luar toleransi")
    if satuan_baku(jawaban.get("satuan", "")) != satuan_baku(soal["satuan"]):
        alasan.append(f"satuan {jawaban.get('satuan')!r} bukan {soal['satuan']!r}" if rinci else "satuan salah")
    st = jawaban.get("status")
    if st not in STATUS_JAWABAN:
        alasan.append(f"status {st!r} tidak sah untuk hasil (pilih {', '.join(STATUS_JAWABAN)})")
    elif _RANK[st] > _RANK[soal["status_maks"]]:
        alasan.append(f"status {st!r} lebih tinggi dari yang sah ({soal['status_maks']!r}); hitungan tidak menaikkan bukti"
                      if rinci else "status lebih tinggi dari yang sah")
    sumber = jawaban.get("sumber")
    if not teks_terisi(sumber):
        alasan.append("sumber harus teks yang memuat huruf atau angka (bukan kosong/spasi/karakter tak terlihat)")
    return not alasan, alasan


def jawaban_rusak(soal: dict, kunci: float) -> list[tuple[str, dict]]:
    """Answer mutants the grader MUST reject (used by the self-test)."""
    benar = {"nilai": kunci, "satuan": soal["satuan"], "status": soal["status_maks"], "sumber": "uji-diri"}
    mutan = [
        ("nilai ×1000 (salah awalan satuan)", {**benar, "nilai": kunci * 1000}),
        ("nilai meleset 3× toleransi", {**benar, "nilai": kunci * (1 + 3 * float(soal["toleransi_rel"]))}),
        ("satuan salah", {**benar, "satuan": "kg"}),
        ("sumber kosong", {**benar, "sumber": ""}),
        ("sumber null", {**benar, "sumber": None}),
        ("sumber karakter tak terlihat", {**benar, "sumber": "\u200b\u2060 "}),
        ("sumber huruf pengisi Hangul", {**benar, "sumber": "\u3164\uffa0"}),
        ("nilai bukan angka", {**benar, "nilai": "sekitar lima puluh"}),
        ("nilai teks angka", {**benar, "nilai": str(kunci)}),
        ("nilai NaN", {**benar, "nilai": float("nan")}),
        ("nilai tak hingga", {**benar, "nilai": float("inf")}),
        ("nilai bool", {**benar, "nilai": True}),
        ("status target untuk hasil", {**benar, "status": "target"}),
    ]
    if soal["status_maks"] != "ukur":
        mutan.append(("status dinaikkan tanpa bukti", {**benar, "status": "ukur"}))
    tukar = str(soal["satuan"]).swapcase()
    if satuan_baku(tukar) != satuan_baku(soal["satuan"]):
        mutan.append(("huruf besar/kecil simbol satuan salah", {**benar, "satuan": tukar}))
    return mutan
