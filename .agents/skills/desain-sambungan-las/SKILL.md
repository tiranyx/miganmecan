---
name: desain-sambungan-las
description: Pakai untuk merancang sambungan las rangka dan part mesin; jenis sambungan, ukuran las dari gaya, simbol ISO 2553 atau AWS A2.4, proses dan kawat pengisi, urutan las, kendali distorsi, dan tingkat mutu inspeksi ISO 5817.
id: SKILL-desain-sambungan-las
jenis: skill
judul: Desain sambungan las
status: draft
cluster: las-dan-fabrikasi
terkait: [RISET-001]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# Desain sambungan las

## Langkah
1. Daftar semua sambungan dari model: lokasi, part, tebal, material, gaya.
2. Jenis: fillet, butt (alur), plug; pilih yang bisa dikerjakan di posisi yang tersedia.
3. Ukuran: `kaki_fillet_min_m(F, L, τ_izin)`; τ_izin dari kode/material yang disebut sumbernya.
   Batas ukuran minimum/maksimum terhadap tebal part mengikuti kode yang dipakai.
4. Proses: rangka baja karbon GMAW/SMAW; pelat tipis tahan karat GTAW. Pengisi sejenis
   (mis. 308L untuk 304L, 316L untuk 316L); karbon ke tahan karat memakai pengisi untuk logam tak sejenis (mis. 309L).
5. Simbol di gambar dengan sistem yang disebut (ISO 2553 sistem A/B atau AWS A2.4).
6. Distorsi: tack berimbang, urutan simetris dari tengah, backstep, jig, pre-set; las putus-putus hanya di luar zona pangan.
7. Inspeksi: visual per tingkat mutu ISO 5817 (B/C/D) per zona; zona pangan las kontinu + gerinda + pasivasi.

## Tes merah (wajib hijau)
- [ ] Semua sambungan punya simbol dan ukuran.
- [ ] Ukuran las terhitung dari gaya dengan tegangan izin bersumber.
- [ ] Akses las dicek di model.
- [ ] Pengisi tertulis, termasuk logam tak sejenis.
- [ ] Urutan las untuk rangka tertulis bila melewati ambang panjang yang ditetapkan per desain (contoh: 2 m; ambang ini contoh tanpa dasar baku, tetapkan per desain dan tulis alasannya).
- [ ] WPS bertanda DRAF; WPS/PQR berkualifikasi oleh ahli bersertifikat.

## Alat & kalkulator
`miganpy.machine.welding` (MiganPy, monorepo Migan). Selama MiganPy belum terbit publik, salinan publik `src/miganmecan/las.py` di repo ini yang berlaku. Kalkulator hanya mencakup las sudut (fillet); las tumpul/alur butuh metode bersumber (sebut keluarga standarnya, mis. AWS D1.1 atau EN 1993-1-8; teks tidak disalin).

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
