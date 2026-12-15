"""Geometry checks for rolling lanes of round bulk products (RISET-008). SI units, plain floats.

Screening relations for machines that move round items (diameter D_min..D_max) along helical rolls, between
brush rolls, or through an inlet tunnel. They answer "can this layout jam or collide?" before a CAD model or a
simulation is built. A passing check is not proof: tooth width, shaft deflection, welding error and real product
shape are not in these formulas (status of every result: `hitung`, inputs keep their own status).

- F3 envelope vs centre distance of neighbouring toothed rolls (`celah_selubung_m`, `cek_rol_terpisah`), the
  relative-phase sweep in one cross-section (`jarak_ujung_min_m`, `sapu_fase`) and along the axis for helical
  teeth (`fase_relatif_di_z`, `jarak_ujung_min_sepanjang_sumbu_m`).
- F5 flat segment on a helix (`simpangan_bidang_heliks_m`, `simpangan_tegak_sumbu_m`, `sagitta_busur_m`).
- F7 brush height over a product size range (`tinggi_puncak_di_jepit_m`, `cek_tinggi_sikat`).
- F9 inlet width against the smallest product (`cek_lebar_jalur`).
"""
from __future__ import annotations

import math


def _positif(**nilai: float) -> None:
    for nama, v in nilai.items():
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            raise ValueError(f"{nama} harus angka hingga > 0")


# --- F3: toothed rolls side by side ------------------------------------------------------------------------------
#
# Model of every F3 function: two parallel rolls that turn in OPPOSITE directions at the same speed (mirror motion),
# roll A at (0, 0), roll B at (a, 0). The tooth form decides whether one phase holds along the whole axis:
#   "lurus"      straight teeth (parallel to the axis): the same phase in every cross-section;
#   "berlawanan" helices of opposite hand (B is the mirror image of A): the same phase in every cross-section;
#   "searah"     helices of the same hand: the relative phase turns along the axis, φ(z) = φ0 − 2·(2π/lead)·z, so
#                every phase occurs within half a lead, even when gears lock the rolls together.
# Rolls turning the SAME way are not covered here.

ULIR = ("lurus", "berlawanan", "searah")
_FASE_TETAP = ("lurus", "berlawanan")


def _ulir_sah(ulir) -> None:
    if ulir not in ULIR:
        raise ValueError(f"ulir harus salah satu {ULIR}")


def _gigi_sah(jumlah_gigi) -> None:
    if isinstance(jumlah_gigi, bool) or not isinstance(jumlah_gigi, int) or jumlah_gigi < 1:
        raise ValueError("jumlah gigi harus bilangan bulat >= 1")


def celah_selubung_m(jarak_sumbu_m: float, diameter_selubung_a_m: float,
                     diameter_selubung_b_m: float | None = None) -> float:
    """Radial gap between the tooth envelopes of two parallel rolls: g = a − (D_a + D_b)/2, with D the diameter
    of the circle swept by the tooth tips (not the tube). g < 0 means the envelopes overlap: the teeth can meet
    at some relative phase. D_b defaults to D_a (equal rolls)."""
    b = diameter_selubung_a_m if diameter_selubung_b_m is None else diameter_selubung_b_m
    _positif(jarak_sumbu_m=jarak_sumbu_m, diameter_selubung_a_m=diameter_selubung_a_m, diameter_selubung_b_m=b)
    return jarak_sumbu_m - (diameter_selubung_a_m + b) / 2


def cek_rol_terpisah(jarak_sumbu_m: float, diameter_selubung_m: float, celah_min_m: float,
                     digerakkan_terpisah: bool | None, ulir: str | None = None, jumlah_gigi: int | None = None,
                     fase_dibangun_rad: float | None = None, diameter_akar_m: float | None = None) -> dict:
    """Rule for two neighbouring, equal, counter-rotating toothed rolls.

    Every relative phase occurs sooner or later when the rolls have separate motors, OR when they are coupled but
    their helices have the same hand (the phase turns along the axis), OR when the tooth form is not given
    (`ulir=None`, fail-closed). Then one chosen pose proves nothing: the envelope gap must be >= celah_min
    (centre distance >= envelope + clearance). `digerakkan_terpisah=None` means the drive is UNKNOWN: with
    overlapping envelopes the result is `lolos=None`, never "coupled" (anything but True/False/None raises).
    Only coupled rolls (gears, chain, one shaft) with straight teeth (`lurus`) or opposite-hand helices
    (`berlawanan`) keep one phase along the whole axis. If their envelopes overlap, the pair passes only at the
    phase actually built, and only after three checks, all of which need `jumlah_gigi`, `fase_dibangun_rad` and
    `diameter_akar_m` (root diameter of the rolls, < envelope diameter); without them `lolos` is None (not yet judged,
    `perlu_sapu_fase` True when the phase is missing, `inti_dicek=False` when only the root is missing):
    1. tip points: smallest tip distance at that phase (`jarak_ujung_min_m`) >= celah_min;
    2. core: a >= R_tip + R_root + celah_min (a tip at its farthest from its own axis, the other root at its nearest);
    3. tooth bodies: each tooth is a radial segment from R_root to R_tip (zero width, the thinnest real tooth); the
       smallest segment-to-segment distance over one tooth pitch (`jarak_gigi_min_m`), minus the sampling error bound
       (`galat_grid_m`), must be >= celah_min. A real tooth is wider, so this is a necessary condition, not proof.
    With opposite-hand helices the distance in one cross-section is >= the distance normal to the flank, so a
    pass cannot be certified: `lolos=None` (measure in CAD); a failure is still a definite False.
    Keep the coupling mechanically locked; a slipping chain is a separate drive.
    Tooth width, tooth profile, shaft deflection and welding error are not in this check.
    Returns {celah_m, fase_tetap, lolos (True/False/None), perlu_sapu_fase, jarak_ujung_m, jarak_gigi_m, galat_grid_m,
    inti_dicek, alasan}."""
    if digerakkan_terpisah is not None and not isinstance(digerakkan_terpisah, bool):
        raise ValueError("digerakkan_terpisah harus True, False, atau None (tidak diketahui)")
    if isinstance(celah_min_m, bool) or not isinstance(celah_min_m, (int, float)) or not math.isfinite(celah_min_m) \
            or celah_min_m < 0:
        raise ValueError("celah minimum harus angka hingga >= 0")
    if ulir is not None:
        _ulir_sah(ulir)
    if diameter_akar_m is not None:
        _positif(diameter_akar_m=diameter_akar_m)
        if diameter_akar_m >= diameter_selubung_m:
            raise ValueError("diameter akar harus lebih kecil dari diameter selubung")
    celah = celah_selubung_m(jarak_sumbu_m, diameter_selubung_m)
    ok_selubung = celah >= celah_min_m
    fase_tetap = digerakkan_terpisah is False and ulir in _FASE_TETAP
    hasil = {"celah_m": celah, "fase_tetap": fase_tetap, "jarak_ujung_m": None, "jarak_gigi_m": None,
             "galat_grid_m": None, "inti_dicek": False}
    if ok_selubung:
        return {**hasil, "lolos": True, "perlu_sapu_fase": False,
                "alasan": "celah selubung >= celah minimum: aman pada semua fase"}
    if digerakkan_terpisah is None:
        return {**hasil, "lolos": None, "perlu_sapu_fase": False,
                "alasan": "selubung tumpang dan penggerak tidak diketahui: belum dinilai, beri digerakkan_terpisah True/False"}
    if not fase_tetap:
        sebab = ("motor terpisah" if digerakkan_terpisah else
                 "ulir searah: fase berputar sepanjang sumbu" if ulir == "searah" else "bentuk gigi tidak disebut")
        return {**hasil, "lolos": False, "perlu_sapu_fase": False,
                "alasan": f"{sebab}; semua fase tercapai, jadi selubung tumpang = tabrakan"}
    if jumlah_gigi is None or fase_dibangun_rad is None:
        return {**hasil, "lolos": None, "perlu_sapu_fase": True,
                "alasan": "selubung tumpang, fase tetap: belum dinilai sampai jarak ujung pada fase yang dibangun dihitung"}
    jarak = jarak_ujung_min_m(jarak_sumbu_m, diameter_selubung_m / 2, diameter_selubung_m / 2, jumlah_gigi,
                              fase_dibangun_rad)
    hasil["jarak_ujung_m"] = jarak
    if jarak < celah_min_m:
        return {**hasil, "lolos": False, "perlu_sapu_fase": False,
                "alasan": "jarak ujung pada fase yang dibangun < celah minimum"}
    if diameter_akar_m is None:
        return {**hasil, "lolos": None, "perlu_sapu_fase": False,
                "alasan": "jarak ujung lolos, tetapi inti (akar) dan badan gigi belum dicek: beri diameter_akar_m"}
    hasil["inti_dicek"] = True
    if jarak_sumbu_m < diameter_selubung_m / 2 + diameter_akar_m / 2 + celah_min_m:
        return {**hasil, "lolos": False, "perlu_sapu_fase": False,
                "alasan": "ujung gigi masuk ke inti rol lawan: a < R_ujung + R_akar + celah minimum"}
    langkah = 720
    gigi = jarak_gigi_min_m(jarak_sumbu_m, diameter_selubung_m / 2, diameter_akar_m / 2, jumlah_gigi,
                            fase_dibangun_rad, langkah)
    galat = diameter_selubung_m * math.pi / (jumlah_gigi * langkah)
    hasil["jarak_gigi_m"], hasil["galat_grid_m"] = gigi, galat
    if gigi - galat < celah_min_m:
        return {**hasil, "lolos": False, "perlu_sapu_fase": False,
                "alasan": "badan gigi (segmen radial akar-ujung) berpotongan atau terlalu dekat pada fase yang dibangun"}
    if ulir == "berlawanan":
        return {**hasil, "lolos": None, "perlu_sapu_fase": False,
                "alasan": "ulir heliks: jarak sepenampang >= jarak normal ke sisi gigi, lolos belum bisa dipastikan; ukur di CAD"}
    return {**hasil, "lolos": True, "perlu_sapu_fase": False,
            "alasan": "jarak ujung, inti, dan badan gigi lolos; kopling harus tetap terkunci"}


def jarak_gigi_min_m(jarak_sumbu_m: float, radius_ujung_m: float, radius_akar_m: float, jumlah_gigi: int,
                     fase_rad: float, langkah_theta: int = 720) -> float:
    """Smallest distance between TOOTH BODIES of two coupled, counter-rotating, equal rolls in one cross-section.
    A tooth is a radial segment from the root radius to the tip radius (zero width: the thinnest real tooth, so a real
    one is no farther). Same pose model as `jarak_ujung_min_m` (A tips at θ + 2πk/n, B tips at π − (θ + φ + 2πm/n)),
    sampled over one tooth pitch; 0 when two teeth cross. The sampled value can be too LARGE (unsafe side) by up to
    (2·R_tip)·π/(n·langkah_theta): subtract it before a pass/fail decision (`cek_rol_terpisah` does).
    Hand check: n = 1, φ = π, R_tip = 0.09, R_root = 0.06, a = 0.17 gives a − (R_tip − R_root) = 0.14 (tip of A
    against the root end of B on the line of centres)."""
    _positif(jarak_sumbu_m=jarak_sumbu_m, radius_ujung_m=radius_ujung_m, radius_akar_m=radius_akar_m)
    if radius_akar_m >= radius_ujung_m:
        raise ValueError("radius akar harus lebih kecil dari radius ujung")
    _gigi_sah(jumlah_gigi)
    if isinstance(fase_rad, bool) or not isinstance(fase_rad, (int, float)) or not math.isfinite(fase_rad) \
            or isinstance(langkah_theta, bool) or not isinstance(langkah_theta, int) or langkah_theta < 2:
        raise ValueError("fase harus angka hingga dan langkah_theta bilangan bulat >= 2")
    n, a, rt, rr = jumlah_gigi, jarak_sumbu_m, radius_ujung_m, radius_akar_m
    panjang = rt - rr
    terkecil = math.inf
    for i in range(langkah_theta):
        theta = 2 * math.pi * i / (langkah_theta * n)
        gigi_b = []
        for m in range(n):
            sb = math.pi - (theta + fase_rad + 2 * math.pi * m / n)
            cb, sn = math.cos(sb), math.sin(sb)
            gigi_b.append(((a + rr * cb, rr * sn), (a + rt * cb, rt * sn), (a + (rt + rr) / 2 * cb, (rt + rr) / 2 * sn)))
        for k in range(n):
            sa = theta + 2 * math.pi * k / n
            ca, sn = math.cos(sa), math.sin(sa)
            a1, a2, am = (rr * ca, rr * sn), (rt * ca, rt * sn), ((rt + rr) / 2 * ca, (rt + rr) / 2 * sn)
            for b1, b2, bm in gigi_b:
                if math.dist(am, bm) - panjang >= terkecil:      # segments cannot be closer than midpoints − lengths
                    continue
                terkecil = min(terkecil, _jarak_segmen(a1, a2, b1, b2))
                if terkecil == 0.0:
                    return 0.0
    return terkecil


def _jarak_segmen(p, q, r, s) -> float:
    """Distance between segments pq and rs in the plane (0 when they cross or touch)."""
    def sil(u, v):
        return u[0] * v[1] - u[1] * v[0]

    d1, d2 = (q[0] - p[0], q[1] - p[1]), (s[0] - r[0], s[1] - r[1])
    pr, ps, rp, rq = (r[0] - p[0], r[1] - p[1]), (s[0] - p[0], s[1] - p[1]), (p[0] - r[0], p[1] - r[1]), (q[0] - r[0], q[1] - r[1])
    if sil(d1, pr) * sil(d1, ps) < 0 and sil(d2, rp) * sil(d2, rq) < 0:
        return 0.0

    def titik(t, u, v):
        w = (v[0] - u[0], v[1] - u[1])
        kuadrat = w[0] ** 2 + w[1] ** 2
        f = 0.0 if kuadrat == 0 else max(0.0, min(1.0, ((t[0] - u[0]) * w[0] + (t[1] - u[1]) * w[1]) / kuadrat))
        return math.hypot(t[0] - u[0] - f * w[0], t[1] - u[1] - f * w[1])

    return min(titik(p, r, s), titik(q, r, s), titik(r, p, q), titik(s, p, q))


def jarak_ujung_min_m(jarak_sumbu_m: float, radius_a_m: float, radius_b_m: float, jumlah_gigi: int,
                      fase_rad: float, langkah_theta: int = 720) -> float:
    """Smallest distance between tooth-tip POINTS of two coupled, counter-rotating, equal-speed rolls (mirror
    motion) in ONE cross-section, over a full turn of roll A. Roll A at (0,0) has tips at angles θ + 2πk/n;
    roll B at (a,0) has tips at π − (θ + φ + 2πm/n); φ = fase_rad is their relative phase in that section.
    The phase is the same in every section only for straight teeth or opposite-hand helices; for same-hand
    helices use `jarak_ujung_min_sepanjang_sumbu_m`. Points are compared in the SAME section, so for helices the
    result is >= the clearance normal to the tooth flank (multiply by cos of the helix angle, or measure in CAD).
    Hand checks: n = 1, φ = 0 gives |a − 2R·cosθ| whose minimum is a − 2R (R_a = R_b = R, a > 2R);
    φ = π gives √(a² + 4R²sin²θ) whose minimum is a. Tip points only: add the real tooth width to the clearance.
    Grid error: θ is sampled over one tooth pitch; the true minimum can lie between two samples, so the result
    can be too LARGE (unsafe side) by up to about (R_a + R_b)·π/(n·langkah_theta)."""
    _positif(jarak_sumbu_m=jarak_sumbu_m, radius_a_m=radius_a_m, radius_b_m=radius_b_m)
    _gigi_sah(jumlah_gigi)
    if isinstance(fase_rad, bool) or not isinstance(fase_rad, (int, float)) or not math.isfinite(fase_rad) \
            or langkah_theta < 2:
        raise ValueError("fase harus angka hingga dan langkah_theta >= 2")
    n = jumlah_gigi
    terkecil = math.inf
    for i in range(langkah_theta):
        theta = 2 * math.pi * i / (langkah_theta * n)      # one tooth pitch covers every pose (period 2π/n)
        for k in range(n):
            ax = radius_a_m * math.cos(theta + 2 * math.pi * k / n)
            ay = radius_a_m * math.sin(theta + 2 * math.pi * k / n)
            for m in range(n):
                sudut_b = math.pi - (theta + fase_rad + 2 * math.pi * m / n)
                bx = jarak_sumbu_m + radius_b_m * math.cos(sudut_b)
                by = radius_b_m * math.sin(sudut_b)
                terkecil = min(terkecil, math.hypot(ax - bx, ay - by))
    return terkecil


def sapu_fase(jarak_sumbu_m: float, radius_a_m: float, radius_b_m: float, jumlah_gigi: int,
              langkah_fase: int = 72, langkah_theta: int = 360) -> list[tuple[float, float]]:
    """[(φ in rad, smallest tip distance)] for `langkah_fase` relative phases over one tooth pitch (0 ≤ φ < 2π/n).
    A coupled pair that keeps one phase (straight teeth or opposite-hand helices) is safe only if the phase you
    actually build keeps the smallest distance above the needed clearance; a pair that reaches every phase
    (separate motors, loose chain, same-hand helices) must pass at the WORST entry of this list, which equals the
    envelope gap. The phase grid has the same kind of sampling error as θ (see `jarak_ujung_min_m`)."""
    _gigi_sah(jumlah_gigi)
    if isinstance(langkah_fase, bool) or not isinstance(langkah_fase, int) or langkah_fase < 1:
        raise ValueError("langkah_fase harus bilangan bulat >= 1")
    langkah = 2 * math.pi / jumlah_gigi / langkah_fase
    return [(langkah * j, jarak_ujung_min_m(jarak_sumbu_m, radius_a_m, radius_b_m, jumlah_gigi, langkah * j,
                                            langkah_theta))
            for j in range(langkah_fase)]


def fase_relatif_di_z(fase_rad: float, kisar_m: float | None, z_m: float, ulir: str) -> float:
    """Relative phase [rad] of two counter-rotating rolls in the cross-section at axial position z, when the phase
    is φ0 = fase_rad at z = 0. Same-hand helices: φ(z) = φ0 − 2·(2π/lead)·z (each roll's helix turns the tip by
    2πz/lead, and with counter-rotation the two turns add). Opposite hand or straight teeth: φ(z) = φ0."""
    _ulir_sah(ulir)
    if ulir != "searah":
        return fase_rad
    _positif(kisar_m=kisar_m)
    return fase_rad - 2 * 2 * math.pi / kisar_m * z_m


def jarak_ujung_sumbu_status(jarak_sumbu_m: float, radius_a_m: float, radius_b_m: float, jumlah_gigi: int,
                             fase_rad: float, kisar_m: float | None, ulir: str, langkah_theta: int = 180,
                             panjang_rol_m: float | None = None) -> dict:
    """Smallest tip distance over the whole roll length, with its status:
    {jarak_m, batas_bawah, tepat, galat_grid_m, jarak_aman_m}. `tepat` True only when `jarak_m` is the exact minimum;
    `jarak_aman_m` = max(0, jarak_m − galat_grid_m) is always a safe lower bound; use it, not `jarak_m`, for a decision.
    Straight teeth and opposite-hand helices keep one relative phase in every section, so the value is that of one
    section (`jarak_ujung_min_m` at `fase_rad`). It is SAMPLED over θ: it can over-read by `galat_grid_m` =
    (R_a + R_b)·π/(n·langkah_theta) (a pair whose tips meet can show a few tenths of a mm), so `tepat` is False and
    `batas_bawah` (a flag about roll length only) is False.
    Same-hand helices (`searah`) turn the relative phase along the axis, φ(z) = φ0 − 2·(2π/lead)·z
    (`fase_relatif_di_z`). Over a length of lead/(2n) the pair visits EVERY phase, whatever `fase_rad` was built, and
    meets every combination of tip angles. The value is then the distance between the two tip circles, exact and
    independent of `fase_rad` and `jumlah_gigi`: max(a − R_a − R_b, |R_a − R_b| − a, 0). It is 0 when the tip circles
    cross (envelopes overlap) and is never above the true minimum.
    `panjang_rol_m` (roll length) says whether that holds: >= lead/(2n) → exact (`batas_bawah` False); shorter →
    the value is a LOWER BOUND (safe side, the true minimum is larger; `batas_bawah` True); not given → `batas_bawah`
    None and the value assumes a roll of at least lead/(2n).
    Tip points in one cross-section only: for helices the clearance measured normal to the tooth flank is smaller by
    about cos(helix angle), so multiply by it or measure in CAD (a same-section clearance is >= the normal
    clearance). Add the tooth width. `kisar_m` may be None only for straight teeth; `langkah_theta` is used only for
    the fixed-phase forms."""
    _ulir_sah(ulir)
    if panjang_rol_m is not None:
        _positif(panjang_rol_m=panjang_rol_m)
    if ulir != "searah":
        jarak = jarak_ujung_min_m(jarak_sumbu_m, radius_a_m, radius_b_m, jumlah_gigi, fase_rad, langkah_theta)
        galat = (radius_a_m + radius_b_m) * math.pi / (jumlah_gigi * langkah_theta)
        return {"jarak_m": jarak, "batas_bawah": False, "tepat": False, "galat_grid_m": galat,
                "jarak_aman_m": max(0.0, jarak - galat)}
    _positif(jarak_sumbu_m=jarak_sumbu_m, radius_a_m=radius_a_m, radius_b_m=radius_b_m, kisar_m=kisar_m)
    _gigi_sah(jumlah_gigi)
    if isinstance(fase_rad, bool) or not isinstance(fase_rad, (int, float)) or not math.isfinite(fase_rad):
        raise ValueError("fase harus angka hingga")
    jarak = max(jarak_sumbu_m - radius_a_m - radius_b_m, abs(radius_a_m - radius_b_m) - jarak_sumbu_m, 0.0)
    batas_bawah = None if panjang_rol_m is None else panjang_rol_m < kisar_m / (2 * jumlah_gigi)
    return {"jarak_m": jarak, "batas_bawah": batas_bawah, "tepat": None if batas_bawah is None else not batas_bawah,
            "galat_grid_m": 0.0, "jarak_aman_m": jarak}


def jarak_ujung_min_sepanjang_sumbu_m(jarak_sumbu_m: float, radius_a_m: float, radius_b_m: float, jumlah_gigi: int,
                                      fase_rad: float, kisar_m: float | None, ulir: str, langkah_theta: int = 180,
                                      panjang_rol_m: float | None = None) -> float:
    """The `jarak_m` of `jarak_ujung_sumbu_status` (see there for the model, the closed form, and the length
    assumption: exact for a roll of at least lead/(2n); for a shorter roll, or when `panjang_rol_m` is not given,
    read it as a lower bound that assumes such a length)."""
    return jarak_ujung_sumbu_status(jarak_sumbu_m, radius_a_m, radius_b_m, jumlah_gigi, fase_rad, kisar_m, ulir,
                                    langkah_theta, panjang_rol_m)["jarak_m"]


# --- F5: flat segment on a helix ---------------------------------------------------------------------------------

def simpangan_bidang_heliks_m(jari_heliks_m: float, kisar_m: float, sudut_busur_rad: float) -> float:
    """Largest distance [m] between a helix arc and the flat plane through its two ends and the middle of the arc.
    This is an UPPER BOUND for a flat segment: a plane fitted to share the gap evenly (minimax) gives a smaller
    value, about 0.65× of this for small arcs (Chebyshev fit of a cubic: 1/4 against 2/(3√3)); the φ³ law holds for both.
    Helix x = R cos t, y = R sin t, z = c t with c = lead/(2π); arc t ∈ [−h, h], h = φ/2.
    Plane normal ∝ (0, c·h, −R·sin h); distance d(t) = R·c·(h·sin t − t·sin h) / √(c²h² + R²sin²h),
    largest at cos t* = sin h / h. For small φ: d ≈ R·c·h³ / (9√3 · √(R² + c²)), so the gap grows with φ³
    (not φ²): halving the arc angle cuts it about 8 times. 0 < φ ≤ π."""
    _positif(jari_heliks_m=jari_heliks_m, kisar_m=kisar_m, sudut_busur_rad=sudut_busur_rad)
    if sudut_busur_rad > math.pi:
        raise ValueError("sudut busur harus <= π (satu segmen datar tidak mewakili busur lebih panjang)")
    r, c, h = jari_heliks_m, kisar_m / (2 * math.pi), sudut_busur_rad / 2
    t_maks = math.acos(min(1.0, math.sin(h) / h))
    return r * c * (h * math.sin(t_maks) - t_maks * math.sin(h)) / math.hypot(c * h, r * math.sin(h)) \
        if t_maks > 0 else 0.0


def simpangan_tegak_sumbu_m(kisar_m: float, sudut_busur_rad: float) -> float:
    """Axial rise [m] of a helix across an arc φ: lead·φ/2π. A flat ring segment lying in a plane normal to the
    shaft (a chainring cut into pieces) drifts this far from the helix when it touches at ONE END of the arc;
    placed to touch at the middle of the arc it drifts half this at each end. Linear in φ either way, the worst
    way to fit a helix. The full value is the safe-side bound."""
    _positif(kisar_m=kisar_m, sudut_busur_rad=sudut_busur_rad)
    return kisar_m * sudut_busur_rad / (2 * math.pi)


def sagitta_busur_m(jari_m: float, sudut_busur_rad: float) -> float:
    """Sagitta [m] of a STRAIGHT strip laid on a circular arc: R(1 − cos(φ/2)) ≈ R·φ²/8. This is the quadratic
    law; it applies to a straight (uncurved) strip, not to a curved ring segment on a helix."""
    _positif(jari_m=jari_m, sudut_busur_rad=sudut_busur_rad)
    if sudut_busur_rad > math.pi:
        raise ValueError("sudut busur harus <= π")
    return jari_m * (1 - math.cos(sudut_busur_rad / 2))


# --- F7: brush over a product size range ------------------------------------------------------------------------

def tinggi_puncak_di_jepit_m(diameter_produk_m: float, jari_rol_m: float, jarak_sumbu_m: float) -> float:
    """Height [m] of the top of a round product above the plane of the two roll axes when it rests in the nip:
    centre height h = √((R_roll + r)² − (a/2)²), top = h + r, with r = D/2. A product that is too small falls
    through the gap (R_roll + r ≤ a/2) and raises ValueError."""
    _positif(diameter_produk_m=diameter_produk_m, jari_rol_m=jari_rol_m, jarak_sumbu_m=jarak_sumbu_m)
    r = diameter_produk_m / 2
    sisi = jari_rol_m + r
    if sisi <= jarak_sumbu_m / 2:
        raise ValueError("produk jatuh di celah antar rol (R_rol + r ≤ a/2)")
    return math.sqrt(sisi ** 2 - (jarak_sumbu_m / 2) ** 2) + r


def cek_tinggi_sikat(d_min_m: float, d_maks_m: float, jari_rol_m: float, jarak_sumbu_m: float,
                     lentur_izin_m: float) -> dict:
    """One fixed brush height serves the whole size range only if the spread of the product tops,
    top(D_max) − top(D_min), is <= the bristle deflection allowed (touching to fully pressed).
    Returns {sebaran_m, perlu_setel, jalan_setel_m} where jalan_setel_m = max(0, spread − allowed deflection)
    is the adjustment travel a floating arm, per-lane setting or size grading must supply.
    Deflection allowed = `asumsi` until measured on the real brush."""
    _positif(lentur_izin_m=lentur_izin_m)
    if d_maks_m < d_min_m:
        raise ValueError("d_maks harus >= d_min")
    sebaran = (tinggi_puncak_di_jepit_m(d_maks_m, jari_rol_m, jarak_sumbu_m)
               - tinggi_puncak_di_jepit_m(d_min_m, jari_rol_m, jarak_sumbu_m))
    return {"sebaran_m": sebaran, "perlu_setel": sebaran > lentur_izin_m,
            "jalan_setel_m": max(0.0, sebaran - lentur_izin_m)}


# --- F9: inlet width ---------------------------------------------------------------------------------------------

def cek_lebar_jalur(lebar_m: float, d_min_m: float, d_maks_m: float) -> dict:
    """Inlet tunnel width against the product range. {pasangan_sisi_ke_sisi, muat_terbesar, lolos}:
    two smallest products fit side by side when width >= 2·D_min (then they can wedge each other); the biggest
    must fit, width >= D_max. `lolos` = fits the biggest AND no side-by-side pair, so it can never pass when
    D_max >= 2·D_min: a size range that wide needs size grading or a single-file guide. NECESSARY, NOT SUFFICIENT:
    below 2·D_min a diagonal pair can still wedge on both walls (BELUM DIUJI: real safe width needs a jam test
    or a V-bottom / single-file guide)."""
    _positif(lebar_m=lebar_m, d_min_m=d_min_m, d_maks_m=d_maks_m)
    if d_maks_m < d_min_m:
        raise ValueError("d_maks harus >= d_min")
    pasangan = lebar_m >= 2 * d_min_m
    muat = lebar_m >= d_maks_m
    return {"pasangan_sisi_ke_sisi": pasangan, "muat_terbesar": muat, "lolos": muat and not pasangan}
