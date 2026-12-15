---
name: cad-dari-parameter
description: Pakai untuk membuat model 3D dan assembly mesin dari parameters.json lewat kode (build123d atau CadQuery ke STEP, SketchUp Ruby ke SKP, ekspor GLB dan DXF) beserta cek interferensi dan celah servis, tanpa angka desain di skrip.
id: SKILL-cad-dari-parameter
jenis: skill
judul: CAD dari parameter
status: draft
cluster: cad-dan-simulasi
terkait: [RISET-001, RISET-002]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# CAD dari parameter

## Langkah
1. Skrip membaca `parameters.json` (path + hash) dan menulis hash itu ke metadata keluaran.
2. Model per modul dengan tag/layer konsisten (pakai konvensi proyek, mis. `00_FRAME` … `99_ASSUMPTIONS`).
3. Ekspor: STEP (sumber geometri), DXF (lembar), GLB (tampilan web/MiganPlay), SKP (pemilik).
4. Validasi otomatis: padat tertutup, volume > 0, kotak batas = envelope parameter (toleransi tertulis),
   interferensi antar part bergerak di beberapa posisi, laporan celah servis.
5. SketchUp: konektor tidak bisa menyunting .skp yang sudah ada; revisi parametrik lewat Ruby API di SketchUp Desktop.
   Server MCP komunitas menjalankan Ruby sembarang: hanya localhost.
6. Render hanya untuk orientasi; tidak pernah sumber angka.

## Tes merah (wajib hijau)
- [ ] Tidak ada literal angka dimensi di skrip (selain 0/1 dan konstanta matematika).
- [ ] Kotak batas cocok dengan envelope parameter.
- [ ] Interferensi = 0 atau terdaftar dengan alasan.
- [ ] Hash parameter dan hash ekspor tercatat.

## Rujukan
Jembatan dan metode Migan3D (RISET-002); `build123d-mcp` untuk loop tulis-ukur-validasi (RISET-001).

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
