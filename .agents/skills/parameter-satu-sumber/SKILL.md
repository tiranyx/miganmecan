---
name: parameter-satu-sumber
description: Pakai saat proyek mesin punya lebih dari satu alat (hitung, CAD, simulasi, playground, dokumen) yang memakai angka sama; satu parameters.json aktif, artefak turunan membaca atau diekspor darinya, tidak ada angka desain ditulis langsung.
id: SKILL-parameter-satu-sumber
jenis: skill
judul: Parameter satu sumber
status: draft
cluster: inti
terkait: [RISET-003]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# Parameter satu sumber

## Kapan dipakai
Sejak hari pertama proyek, sebelum CAD atau simulasi pertama dibuat.

## Langkah
1. Satu `parameters.json` aktif di akar workspace proyek. Tiap nilai: `{nilai, satuan, status, sumber}`.
2. Arsip asli dan paket lama masuk `source/` dengan SHA-256 + inventaris; validator mengecualikan `source/`.
3. Perubahan angka = dokumen keputusan (sumber, satuan, dampak, bukti regresi), lalu jalankan validator + tes.
4. Artefak turunan (CAD, DXF, GLB, HTML, CSV) membaca parameter saat dibangun dan mencatat hash parameter.
5. Keluaran ke `generated/`; berkas sumber tidak pernah ditimpa skrip.

## Tes merah (wajib hijau)
- [ ] Validator gagal bila ada dua `parameters.json` aktif.
- [ ] Tiap artefak turunan mencatat hash parameter yang dipakai.
- [ ] Tidak ada angka desain ditulis langsung di skrip/HTML turunan (cari literal yang sama dengan nilai parameter).
- [ ] Perubahan nilai tanpa dokumen keputusan ditolak review.

## Rujukan
Internal ekosistem, opsional (tidak ada di repo ini): skill `alat-simulasi-dari-master`. Intinya: salin byte-identik + sidik sha256 bila alat tinggal di repo lain.

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
