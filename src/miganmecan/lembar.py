"""Readability checks for a working-drawing sheet (RISET-006).

A sheet is described as data, so drawing generators (ezdxf, build123d exports) can emit it next to the
PDF and this module can reject a sheet a fabricator would struggle to read:

    {"judul": {title-block fields}, "pandangan": [{"nama", "skala"?, "dimensi", "balon": [{"no", "titik", "label"}]}],
     "bom": [{"no", "lembar_sendiri"?}]}

`titik` is where a balloon's leader touches the part, `label` is where the balloon circle sits (sheet units).
"""
from __future__ import annotations

import math
import re

WAJIB_JUDUL = ("nama_part", "nomor", "revisi", "skala", "proyeksi", "satuan", "material", "toleransi_umum",
               "penggambar", "pemeriksa", "status")
MAKS_BALON = 12  # per view; more than this belongs on a separate assembly step or sheet
_TOL_REL = 1e-9  # relative tolerance for collinearity and overlap of leader lines

_SKALA = re.compile(r"^\s*(\d+(?:[.,]\d+)?)\s*:\s*(\d+(?:[.,]\d+)?)\s*$")


def skala_sah(teks) -> bool:
    """'1:10', '2:1', '1:2,5' are valid; 'NTS', 'tidak berskala', '' and '1:0' are not."""
    if not isinstance(teks, str):
        return False
    m = _SKALA.match(teks)
    return bool(m) and all(float(g.replace(",", ".")) > 0 for g in m.groups())


def _titik(v):
    """(x, y) of two finite numbers, else None."""
    if not isinstance(v, (list, tuple)) or len(v) != 2:
        return None
    if any(isinstance(c, bool) or not isinstance(c, (int, float)) for c in v):
        return None
    try:
        x, y = float(v[0]), float(v[1])
    except OverflowError:  # integer too large for a float
        return None
    return (x, y) if math.isfinite(x) and math.isfinite(y) else None


def _nomor(n) -> str:
    """Balloon/BOM number as compared: 1, "1" and " 1 " are the same item."""
    return str(n).strip()


def _nomor_sah(n) -> bool:
    return (isinstance(n, int) and not isinstance(n, bool)) or (isinstance(n, str) and bool(n.strip()))


def _orientasi(a, b, c) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def bersilangan(s1, s2) -> bool:
    """True if two leader segments cross properly, or lie on one line and overlap over a positive length.
    Touching at an end point does not count. Orientation and overlap use a tolerance relative to the segment
    lengths, so decimal coordinates that are collinear on paper (0.1, 0.1)-(0.7, 0.3) count as collinear."""
    (p1, p2), (q1, q2) = s1, s2
    panjang = max(math.dist(p1, p2), math.dist(q1, q2))
    tol = _TOL_REL * panjang * panjang     # orientation = length × distance to the other line
    d1, d2 = _orientasi(q1, q2, p1), _orientasi(q1, q2, p2)
    d3, d4 = _orientasi(p1, p2, q1), _orientasi(p1, p2, q2)
    d1, d2, d3, d4 = (0.0 if abs(d) <= tol else d for d in (d1, d2, d3, d4))
    if d1 * d2 < 0 and d3 * d4 < 0:
        return True
    if d1 == d2 == d3 == d4 == 0:
        sumbu = 0 if abs(p2[0] - p1[0]) + abs(q2[0] - q1[0]) >= abs(p2[1] - p1[1]) + abs(q2[1] - q1[1]) else 1
        a0, a1 = sorted((p1[sumbu], p2[sumbu]))
        b0, b1 = sorted((q1[sumbu], q2[sumbu]))
        return min(a1, b1) - max(a0, b0) > _TOL_REL * panjang
    return False


def cek_lembar(lembar: dict) -> list[str]:
    """Return readability problems; an empty list means the sheet passes the automatic gate.
    Passing this gate is necessary, not sufficient: the fabricator read test still applies (skill gambar-kerja-terukur).
    Malformed data gives messages, not exceptions."""
    if not isinstance(lembar, dict):
        return ["lembar harus objek"]
    pesan = []
    judul = lembar.get("judul")
    if not isinstance(judul, dict):
        pesan.append("kepala gambar tidak ada")
        judul = {}
    for medan in WAJIB_JUDUL:
        v = judul.get(medan)
        if not (isinstance(v, str) and v.strip()):
            pesan.append(f"kepala gambar: {medan} kosong")
    if "skala" in judul and not skala_sah(judul.get("skala")):
        pesan.append(f"kepala gambar: skala {judul.get('skala')!r} tidak sah; gambar kerja wajib berskala (mis. 1:10)")
    pandangan = lembar.get("pandangan")
    if not isinstance(pandangan, list) or not pandangan:
        pesan.append("lembar tanpa tampak")
        pandangan = []
    nomor_balon = set()
    for p in pandangan:
        if not isinstance(p, dict):
            pesan.append("tiap tampak harus objek")
            continue
        nama = p.get("nama", "?")
        if not skala_sah(p.get("skala")):
            pesan.append(f"pandangan {nama!r}: skala {p.get('skala')!r} tidak sah; tiap tampak wajib berskala")
        dimensi = p.get("dimensi")
        if isinstance(dimensi, bool) or not isinstance(dimensi, int) or dimensi < 1:
            pesan.append(f"pandangan {nama!r}: tidak ada dimensi")
        balon = p.get("balon", [])
        if not isinstance(balon, list):
            pesan.append(f"pandangan {nama!r}: balon harus daftar")
            balon = []
        if len(balon) > MAKS_BALON:
            pesan.append(f"pandangan {nama!r}: {len(balon)} balon (maks {MAKS_BALON}); pecah jadi beberapa tampak/langkah rakit")
        garis, nomor = [], []
        for b in balon:
            if not isinstance(b, dict) or not _nomor_sah(b.get("no")):
                pesan.append(f"pandangan {nama!r}: balon tanpa nomor sah ({b!r:.40})")
                continue
            nomor.append(_nomor(b["no"]))
            titik, label = _titik(b.get("titik")), _titik(b.get("label"))
            if titik is None or label is None:
                pesan.append(f"pandangan {nama!r}: balon {b['no']}: titik dan label harus pasangan angka hingga")
                continue
            garis.append((label, titik))
        ganda = sorted({n for n in nomor if nomor.count(n) > 1})
        if ganda:
            pesan.append(f"pandangan {nama!r}: nomor balon ganda {ganda}")
        silang = sum(bersilangan(garis[i], garis[j]) for i in range(len(garis)) for j in range(i + 1, len(garis)))
        if silang:
            pesan.append(f"pandangan {nama!r}: {silang} pasang garis penunjuk bersilangan/bertumpuk; "
                         "urutkan balon mengikuti posisi titiknya")
        nomor_balon |= set(nomor)
    bom = lembar.get("bom", [])
    if not isinstance(bom, list):
        pesan.append("bom harus daftar baris")
        bom = []
    baris_sah = [r for r in bom if isinstance(r, dict) and _nomor_sah(r.get("no"))]
    if len(baris_sah) != len(bom):
        pesan.append(f"{len(bom) - len(baris_sah)} baris BOM tanpa nomor sah")
    daftar_bom = [_nomor(r["no"]) for r in baris_sah]
    ganda_bom = sorted({n for n in daftar_bom if daftar_bom.count(n) > 1})
    if ganda_bom:
        pesan.append(f"nomor BOM ganda {ganda_bom}")
    nomor_bom = set(daftar_bom)
    for n in sorted(nomor_balon - nomor_bom):
        pesan.append(f"balon {n} tidak ada di BOM")
    for r in baris_sah:
        if _nomor(r["no"]) not in nomor_balon and not r.get("lembar_sendiri"):
            pesan.append(f"BOM no {r['no']} tidak punya balon di lembar ini (atau tandai lembar_sendiri)")
    return pesan
