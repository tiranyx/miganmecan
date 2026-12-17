"""Incremental gate runner using SHA-256 input fingerprints and a JSON cache.

Each gate in a registry declares its command, input file globs, and upstream
gate dependencies. A gate runs again only when it is new, failed previously,
its input fingerprint changed, its command changed, an upstream gate ran in
the current round, or forced execution is requested.
"""
from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import os
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Sequence

_ALASAN_BARU = "baru"
_ALASAN_GAGAL_SEBELUMNYA = "gagal_sebelumnya"
_ALASAN_MASUKAN_BERUBAH = "masukan_berubah"
_ALASAN_PERINTAH_BERUBAH = "perintah_berubah"
_ALASAN_HULU_DIJALANKAN = "hulu_dijalankan"
_ALASAN_HULU_GAGAL = "hulu_gagal"
_ALASAN_PAKSA = "paksa"
_ALASAN_SAMA = "sama"


def _sha256_berkas(path: Path) -> str:
    """Return the hex SHA-256 digest of a file's raw bytes."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sidik_masukan(akar: str | os.PathLike[str], pola: Sequence[str]) -> str:
    """Compute a SHA-256 hex digest over all files matched by input globs.

    Matches are resolved under ``akar`` with ``Path.glob`` (supporting ``**``);
    directories are ignored. Each matched file contributes its POSIX relative
    path and byte SHA-256. Any glob that matches no files contributes a marker
    line ``KOSONG:<glob>`` so missing patterns still affect the digest.
    """
    return _sidik_dan_berkas(akar, pola)[0]


def _sidik_dan_berkas(
    akar: str | os.PathLike[str], pola: Sequence[str]
) -> tuple[str, dict[str, str]]:
    """Collect the aggregate digest and individual file hashes in one scan."""
    root = Path(akar)
    baris: set[str] = set()
    sidik_berkas: dict[str, str] = {}
    for glob_pola in pola:
        cocok = [p for p in root.glob(glob_pola) if p.is_file()]
        if not cocok:
            baris.add(f"KOSONG:{glob_pola}")
            continue
        for berkas in cocok:
            rel = berkas.relative_to(root).as_posix()
            if rel not in sidik_berkas:
                sidik_berkas[rel] = _sha256_berkas(berkas)
            baris.add(f"{rel}:{sidik_berkas[rel]}")
    gabungan = "\n".join(sorted(baris)).encode("utf-8")
    return hashlib.sha256(gabungan).hexdigest(), sidik_berkas


def urutan(daftar: dict[str, Any]) -> list[str]:
    """Return gate IDs in topological order (upstream first), stable by registry order.

    Raises ValueError on malformed registry, duplicate IDs, empty commands,
    unknown upstream gates, or dependency cycles.
    """
    if not isinstance(daftar, dict) or not isinstance(daftar.get("gerbang"), list):
        raise ValueError("Registry must be a dict containing a 'gerbang' list")

    gerbang_list = daftar["gerbang"]
    peta: dict[str, dict[str, Any]] = {}
    indeks: dict[str, int] = {}

    for pos, item in enumerate(gerbang_list):
        if not isinstance(item, dict):
            raise ValueError(f"Gate entry at index {pos} must be a dict")
        gid = item.get("id")
        if not isinstance(gid, str) or not gid:
            raise ValueError(f"Gate at index {pos} must have a non-empty string 'id'")
        if gid in peta:
            raise ValueError(f"Duplicate gate id: {gid!r}")
        perintah = item.get("perintah")
        if not isinstance(perintah, list) or len(perintah) == 0:
            raise ValueError(f"Gate {gid!r} must have a non-empty 'perintah' list")
        peta[gid] = item
        indeks[gid] = pos

    in_deg: dict[str, int] = {gid: 0 for gid in peta}
    hilir: dict[str, list[str]] = {gid: [] for gid in peta}

    for gid, item in peta.items():
        deps = item.get("bergantung", [])
        if not isinstance(deps, list):
            raise ValueError(f"Gate {gid!r} 'bergantung' must be a list")
        seen_deps: set[str] = set()
        for hulu in deps:
            if hulu not in peta:
                raise ValueError(f"Gate {gid!r} depends on unknown gate {hulu!r}")
            if hulu not in seen_deps:
                seen_deps.add(hulu)
                in_deg[gid] += 1
                hilir[hulu].append(gid)

    siap = [indeks[gid] for gid, deg in in_deg.items() if deg == 0]
    heapq.heapify(siap)

    hasil: list[str] = []
    while siap:
        pos = heapq.heappop(siap)
        gid = gerbang_list[pos]["id"]
        hasil.append(gid)
        for nxt in hilir[gid]:
            in_deg[nxt] -= 1
            if in_deg[nxt] == 0:
                heapq.heappush(siap, indeks[nxt])

    if len(hasil) != len(gerbang_list):
        raise ValueError("Cycle detected in gate dependencies")

    return hasil


def muat_cache(path: str | os.PathLike[str]) -> dict[str, Any]:
    """Load the JSON cache file, returning an empty dict if it does not exist."""
    cache_file = Path(path)
    if not cache_file.exists():
        return {}
    data = json.loads(cache_file.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return {}
    return data


def _simpan_cache(path: Path, data: dict[str, Any]) -> None:
    """Atomically write the cache dict to disk as UTF-8 JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=".cache-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, sort_keys=True)
            handle.write("\n")
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _tentukan_alasan(
    entri: dict[str, Any] | None,
    sidik: str,
    perintah: list[str],
    hulu_jalan: bool,
) -> tuple[bool, str]:
    """Evaluate run decision and reason according to priority rules."""
    if entri is None:
        return True, _ALASAN_BARU
    if entri.get("rc") != 0:
        return True, _ALASAN_GAGAL_SEBELUMNYA
    if entri.get("sidik") != sidik:
        return True, _ALASAN_MASUKAN_BERUBAH
    if list(entri.get("perintah", [])) != perintah:
        return True, _ALASAN_PERINTAH_BERUBAH
    if hulu_jalan:
        return True, _ALASAN_HULU_DIJALANKAN
    return False, _ALASAN_SAMA


def rencana(
    daftar: dict[str, Any],
    akar: str | os.PathLike[str],
    cache: dict[str, Any] | None,
    *,
    rinci: bool = False,
) -> list[dict[str, Any]]:
    """Build an execution plan without running any gate."""
    susunan = urutan(daftar)
    peta = {g["id"]: g for g in daftar["gerbang"]}
    cache_aktif = cache or {}

    akan_jalan: set[str] = set()
    hasil: list[dict[str, Any]] = []

    for gid in susunan:
        item = peta[gid]
        sidik, sidik_berkas = _sidik_dan_berkas(akar, item.get("masukan", []))
        perintah = list(item["perintah"])
        deps = item.get("bergantung", [])
        hulu_jalan = any(h in akan_jalan for h in deps)
        perlu, alasan = _tentukan_alasan(cache_aktif.get(gid), sidik, perintah, hulu_jalan)
        if perlu:
            akan_jalan.add(gid)
        baris = {
            "id": gid,
            "jalankan": perlu,
            "alasan": alasan,
            "sidik": sidik,
        }
        if rinci and alasan == _ALASAN_MASUKAN_BERUBAH:
            lama = cache_aktif[gid].get("sidik_berkas")
            if isinstance(lama, dict):
                baris["berkas_berubah"] = sorted(
                    path for path in lama.keys() | sidik_berkas.keys()
                    if lama.get(path) != sidik_berkas.get(path)
                )
            else:
                baris["berkas_berubah"] = None
        hasil.append(baris)

    return hasil


def _pelaksana_bawaan(perintah: Sequence[str], cwd: str | os.PathLike[str]) -> int:
    """Default command runner using subprocess.run."""
    return int(subprocess.run(list(perintah), cwd=cwd).returncode)


def jalankan(
    daftar: dict[str, Any],
    akar: str | os.PathLike[str],
    cache_path: str | os.PathLike[str],
    paksa: bool = False,
    pelaksana: Callable[[list[str], Any], int] | None = None,
) -> list[dict[str, Any]]:
    """Execute impacted gates in topological order and persist cache atomically.

    Each gate's input fingerprint is computed right before it is evaluated so
    files written by upstream gates in the same round are captured.
    """
    susunan = urutan(daftar)
    peta = {g["id"]: g for g in daftar["gerbang"]}
    cache_file = Path(cache_path)
    cache = dict(muat_cache(cache_file))
    runner = pelaksana if pelaksana is not None else _pelaksana_bawaan

    sudah_jalan: set[str] = set()
    gagal_ronde: set[str] = set()
    hasil: list[dict[str, Any]] = []

    for gid in susunan:
        item = peta[gid]
        perintah = list(item["perintah"])
        deps = item.get("bergantung", [])
        sidik, sidik_berkas = _sidik_dan_berkas(akar, item.get("masukan", []))

        if any(h in gagal_ronde for h in deps):
            gagal_ronde.add(gid)
            hasil.append({
                "id": gid,
                "dijalankan": False,
                "alasan": _ALASAN_HULU_GAGAL,
                "rc": None,
                "sidik": sidik,
            })
            continue

        entri = cache.get(gid)
        if paksa:
            perlu, alasan = True, _ALASAN_PAKSA
        else:
            hulu_jalan = any(h in sudah_jalan for h in deps)
            perlu, alasan = _tentukan_alasan(entri, sidik, perintah, hulu_jalan)

        if not perlu:
            hasil.append({
                "id": gid,
                "dijalankan": False,
                "alasan": _ALASAN_SAMA,
                "rc": entri.get("rc") if entri is not None else None,
                "sidik": sidik,
            })
            continue

        rc = int(runner(perintah, cwd=akar))
        sudah_jalan.add(gid)
        if rc != 0:
            gagal_ronde.add(gid)

        waktu = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        cache[gid] = {
            "sidik": sidik,
            "perintah": perintah,
            "rc": rc,
            "waktu": waktu,
            "sidik_berkas": sidik_berkas,
        }
        _simpan_cache(cache_file, cache)

        hasil.append({
            "id": gid,
            "dijalankan": True,
            "alasan": alasan,
            "rc": rc,
            "sidik": sidik,
        })

    return hasil


def _cetak_tabel(baris: list[dict[str, Any]], mode_rencana: bool = False) -> None:
    """Print a compact summary table to stdout."""
    kolom_jalan = "jalan?" if mode_rencana else "dijalankan"
    print(f"{'id':<20} {kolom_jalan:<10} {'alasan':<18} {'rc'}")
    for b in baris:
        flag = b["jalankan"] if mode_rencana else b["dijalankan"]
        status = "ya" if flag else "tidak"
        rc_val = "-" if mode_rencana or b.get("rc") is None else str(b["rc"])
        print(f"{b['id']:<20} {status:<10} {b['alasan']:<18} {rc_val}")


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for the incremental gate runner."""
    parser = argparse.ArgumentParser(
        prog="python -m miganmecan.uji_berdampak",
        description="Run only gates impacted by input, command, or upstream changes.",
    )
    parser.add_argument("registri", help="Path to gate registry JSON file")
    parser.add_argument("--akar", default=".", help="Workspace root directory (default: current directory)")
    parser.add_argument("--cache", default=None, help="Cache JSON path (default: <akar>/.uji_berdampak/cache.json)")
    parser.add_argument("--paksa", action="store_true", help="Force all gates to run")
    parser.add_argument("--rencana", action="store_true", help="Print plan without running gates")
    parser.add_argument("--rinci", action="store_true", help="Show changed input paths in plan mode")
    args = parser.parse_args(argv)
    if args.rinci and not args.rencana:
        parser.error("--rinci requires --rencana")

    akar = Path(args.akar)
    cache_path = Path(args.cache) if args.cache else akar / ".uji_berdampak" / "cache.json"
    daftar = json.loads(Path(args.registri).read_text(encoding="utf-8"))

    if args.rencana:
        baris = rencana(daftar, akar, muat_cache(cache_path), rinci=args.rinci)
        _cetak_tabel(baris, mode_rencana=True)
        if args.rinci:
            for row in baris:
                if "berkas_berubah" in row:
                    paths = row["berkas_berubah"]
                    detail = ", ".join(paths) if paths else (
                        "rincian cache lama tidak tersedia" if paths is None
                        else "pola masukan berubah"
                    )
                    print(f"{row['id']}: {detail}")
        return 0

    baris = jalankan(daftar, akar, cache_path, paksa=args.paksa)
    _cetak_tabel(baris, mode_rencana=False)
    ada_gagal = any(
        (b["dijalankan"] and b["rc"] != 0) or b["alasan"] == _ALASAN_HULU_GAGAL
        for b in baris
    )
    return 1 if ada_gagal else 0


if __name__ == "__main__":
    raise SystemExit(main())
