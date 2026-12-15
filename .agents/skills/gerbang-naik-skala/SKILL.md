---
name: gerbang-naik-skala
description: Pakai saat menentukan apakah desain atau mesin boleh naik ke tahap berikut (review, uji bangku, satu lajur, FAT, uji tahan, uji hilir, rilis) dengan vonis LULUS, GAGAL, atau BELUM DIUJI dari bukti, bukan dari laporan.
id: SKILL-gerbang-naik-skala
jenis: skill
judul: Gerbang naik skala
status: draft
cluster: inti
terkait: [RISET-003]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# Gerbang naik skala

## Gerbang umum
| Gerbang | Isi | Bukti minimum |
|---|---|---|
| G0 Review desain | daftar cek 5 peran + higiene + keselamatan | daftar hijau + tanda tangan manusia |
| G1 Uji bangku | komponen/potongan kritis pada kondisi nyata | data ukur, video, n sampel |
| G2 Satu lajur/modul | sebagian kapasitas | laju, mutu, gangguan per jam |
| G3 FAT | kapasitas penuh, durasi tertulis | log produksi, mutu, energi |
| G4 Uji tahan | jam operasi tertulis | keausan, suhu, gangguan |
| G5 Uji hilir | dampak ke proses berikutnya (A/B) | perbandingan berpasangan |
| G6 Rilis | revisi final + SOP | semua gerbang LULUS |

## Langkah
1. Tulis kriteria lulus, metode ukur, n sampel, dan saksi **sebelum** uji (pra-daftar). Ukuran sampel untuk
   karakterisasi bahan/benda: `miganmecan.sampel.n_min_batas_atas(p, c)` (mis. 29 benda agar benda terbesar menjadi
   batas atas P90 dengan keyakinan 95 %), dan untuk n yang lebih besar `sampel.rank_batas_atas(n, p, c)` /
   `sampel.rank_selang(n, p, c)` memberi urutan sampel yang menjadi batas, tanpa asumsi distribusi.
2. Jalankan uji; simpan data mentah per gerbang, varian, revisi.
3. Vonis oleh penilai yang tidak mengerjakan desain: LULUS / GAGAL / BELUM DIUJI.
4. GAGAL → kembali ke fase rancangan dengan temuan tertulis.

## Tes merah (wajib hijau)
- [ ] Kriteria tertulis sebelum data ada.
- [ ] Tidak ada gerbang yang dilompati.
- [ ] "Selesai" tanpa data ukur atau keluaran perintah ditolak.
- [ ] Tanggal pilot tidak disebut tanggal rilis.

## Rujukan
Internal ekosistem, opsional (tidak ada di repo ini): skill `pra-daftar-eksperimen` dan `vonis-selesai-oleh-evaluator`. Tanpa keduanya, tulis kriteria sebelum data, dan minta penilai yang tidak mengerjakan desain.

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
