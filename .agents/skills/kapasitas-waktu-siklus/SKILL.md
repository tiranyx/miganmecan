---
name: kapasitas-waktu-siklus
description: Pakai untuk menghitung kapasitas mesin dan lini (waktu siklus per tahap, hambatan, hukum Little, OEE, jam kerja, kebutuhan mesin dan operator) dengan asumsi bertanda.
id: SKILL-kapasitas-waktu-siklus
jenis: skill
judul: Kapasitas dan waktu siklus
status: draft
cluster: manufaktur-dan-industri
terkait: [RISET-003]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# Kapasitas dan waktu siklus

## Langkah
1. Satuan laju disepakati (kg/jam, butir/jam) dan dipakai konsisten.
2. Waktu siklus tiap tahap; kapasitas lini = tahap paling lambat.
3. Hukum Little: isi = laju × waktu tinggal (`conveyor.laju_butir_per_jam`).
4. OEE = ketersediaan × performa × mutu; tiap komponen berstatus.
5. Jumlah mesin = kebutuhan ÷ (kapasitas × OEE × jam efektif); bulatkan ke atas dan tulis margin.
6. Skenario yang melebihi jam kerja efektif ditandai, bukan disembunyikan.
7. Total dihitung ulang dari komponen, tidak disalin dari dokumen lain.

## Tes merah (wajib hijau)
- [ ] Tahap hambatan disebut.
- [ ] Komponen OEE tertulis dengan status.
- [ ] Skenario melebihi shift ditandai.
- [ ] Satuan konsisten di seluruh tabel.

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
