---
name: alur-desain-mesin
description: Pakai di awal proyek mesin pabrik baru atau saat memimpin tim lima peran; urutan fase dari kebutuhan sampai paket fabrikasi, siapa mengerjakan apa, dan gerbang antar fase.
id: SKILL-alur-desain-mesin
jenis: skill
judul: Alur desain mesin pabrik
status: draft
cluster: inti
terkait: [ARS-000, RISET-001]
dibuat: 2026-12-13
diubah: 2026-12-14
---

# Alur desain mesin pabrik

## Kapan dipakai
Saat menerima permintaan "rancang mesin X", atau saat proyek berjalan tanpa urutan yang jelas.

## Fase (Pahl & Beitz + model-V VDI 2206)
| Fase | Keluaran | Peran utama | Gerbang keluar |
|---|---|---|---|
| F0 Kebutuhan | URS: produk, kapasitas, ruang, daya, higiene, anggaran | pemilik + lead | pemilik mengonfirmasi tertulis |
| F1 Spesifikasi | daftar syarat (wajib/keinginan), angka bertanda, `unknowns` | lead + mekanik | spesifikasi dikunci di register keputusan |
| F2 Konsep | struktur fungsi, ≥ 2 alternatif, matriks pilih berbobot | mekanik + mekatronika | alasan pilih tertulis |
| F3 Rancangan bentuk | modul, antarmuka, hitungan screening, CAD kasar, risiko awal | semua peran | tidak ada NO-GO terbuka |
| F4 Rancangan detail | hitungan lengkap, gambar draf, BOM, I/O, single-line, sambungan las | semua peran | daftar cek tiap peran hijau |
| F5 Review | temuan per peran + higiene + keselamatan | penilai terpisah + manusia | tanda tangan manusia |
| F6 Prototipe & uji | hasil ukur per gerbang | manufaktur + las + pemilik | skill `gerbang-naik-skala` |
| F7 Standardisasi | revisi gambar, SOP, temuan balik ke skill | lead | dokumen + skill (+ catatan pengetahuan pemilik, opsional) |

## Langkah
1. Buka workspace proyek terpisah (data rahasia tidak masuk MiganMecan). Pasang `parameter-satu-sumber`.
2. Jalankan fase berurutan; fase boleh paralel per modul selama status angka jelas.
3. Panggil peran sebagai subagen (`.claude/agents/mecan-*.md`); model `sonnet` untuk kerja peran,
   `opus` untuk keputusan arsitektur, keselamatan, dan vonis gerbang.
4. Tiap fase menulis keluarannya ke workspace proyek dan satu baris di log kontinuitas.

## Tes merah (wajib hijau)
- [ ] Tidak masuk F4 sebelum spesifikasi dikunci.
- [ ] F2 punya ≥ 2 alternatif dengan alasan pilih.
- [ ] Keputusan pemilik dikutip dari kata-katanya, bukan disimpulkan dari usulan agen.
- [ ] Tiap fase punya berkas keluaran di workspace proyek.

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
