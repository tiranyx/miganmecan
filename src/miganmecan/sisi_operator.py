"""Left/right named from the operator's viewpoint, checked against geometry.

Machine drawings, part names and assembly steps say "left" and "right". Those words
only mean something once you fix WHERE the person stands and WHICH WAY they face.
This module makes that convention explicit and checkable:

- `sisi(point, operator_position, facing)` classifies a plan-view point as
  "kiri" (left), "kanan" (right) or "tengah" (on the centre line, within a tolerance).
- `label_sisi(name)` reads the side word in a part name (kiri/kanan/left/right as
  whole tokens; a name with both, or none, has no label).
- `cek_label(parts, ...)` lists every part whose name says one side while its
  geometry sits on the other side (or on the centre line).
- `tukar_label(name)` swaps the side word, keeping its case. Use it to translate the
  names of a frozen model built under the opposite rule, instead of re-exporting the
  model (a re-export changes file hashes that downstream copies are pinned to).

Geometry: plan view, millimetres, z up. With operator position P, facing d and
point Q, v = Q - P and cross_z(d, v) = d.x * v.y - d.y * v.x. Positive means left of
the operator. The distance from the operator's centre line is cross_z / |d|.
"""
from __future__ import annotations

import math
import re
from typing import Iterable, Optional

KIRI, KANAN, TENGAH = "kiri", "kanan", "tengah"
_KATA = {"kiri": KIRI, "left": KIRI, "kanan": KANAN, "right": KANAN}
_TUKAR = {"kiri": "kanan", "kanan": "kiri", "left": "right", "right": "left"}
_TOKEN = re.compile(r"[A-Za-z]+")


def _angka(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(value).__name__}")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{name} must be finite, got {value!r}")
    return num


def _titik(value: object, name: str) -> tuple:
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        raise ValueError(f"{name} must be a 2D point (x, y) in mm, got {value!r}")
    return _angka(value[0], f"{name}.x"), _angka(value[1], f"{name}.y")


def sisi(titik, posisi_operator, arah_hadap, toleransi_mm: float = 0.0) -> str:
    """Side of a plan-view point as seen by the operator: "kiri", "kanan" or "tengah"."""
    qx, qy = _titik(titik, "titik")
    px, py = _titik(posisi_operator, "posisi_operator")
    dx, dy = _titik(arah_hadap, "arah_hadap")
    tol = _angka(toleransi_mm, "toleransi_mm")
    if tol < 0:
        raise ValueError(f"toleransi_mm must be >= 0, got {toleransi_mm!r}")
    panjang = math.hypot(dx, dy)
    if panjang == 0.0:
        raise ValueError("arah_hadap must not be the zero vector")
    jarak = (dx * (qy - py) - dy * (qx - px)) / panjang
    if abs(jarak) <= tol:
        return TENGAH
    return KIRI if jarak > 0 else KANAN


def label_sisi(nama: str) -> Optional[str]:
    """Side word in a part name, as "kiri"/"kanan"; None when absent or when both sides appear."""
    if not isinstance(nama, str):
        raise ValueError(f"nama must be a string, got {type(nama).__name__}")
    found = {_KATA[t.lower()] for t in _TOKEN.findall(nama) if t.lower() in _KATA}
    return found.pop() if len(found) == 1 else None


def _ganti_huruf(asli: str, baru: str) -> str:
    if asli.isupper():
        return baru.upper()
    if asli[:1].isupper():
        return baru[:1].upper() + baru[1:]
    return baru


def tukar_label(nama: str) -> str:
    """Swap every whole side word (kiri<->kanan, left<->right), keeping its case."""
    if not isinstance(nama, str):
        raise ValueError(f"nama must be a string, got {type(nama).__name__}")

    def ganti(m):
        kata = m.group(0)
        baru = _TUKAR.get(kata.lower())
        return _ganti_huruf(kata, baru) if baru else kata

    return _TOKEN.sub(ganti, nama)


def cek_label(bagian: Iterable, posisi_operator, arah_hadap, toleransi_mm: float = 0.0) -> list:
    """Parts whose name label disagrees with their geometry.

    `bagian` holds (name, (x, y)) pairs, e.g. part centres in plan view. Parts without a
    side word are skipped. A labelled part on the centre line counts as a mismatch.
    Returns a list of {"nama", "label", "geometri"} dicts, in input order.
    """
    salah = []
    for nama, pusat in bagian:
        label = label_sisi(nama)
        if label is None:
            continue
        geo = sisi(pusat, posisi_operator, arah_hadap, toleransi_mm)
        if geo != label:
            salah.append({"nama": nama, "label": label, "geometri": geo})
    return salah
