---
id: D-004
jenis: keputusan
judul: FEA dan DEM dilewati dulu
status: aktif
cluster: cad-dan-simulasi
terkait: [RISET-002, D-001]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# FEA dan DEM dilewati dulu

**Status: DIKUNCI** oleh pemilik repo (Fahmi Ghani), 13 Des 2026, sesuai usulan untuk menunda FEA dan DEM.

## Konteks
RISET-002: tidak ada FEA atau DEM di ekosistem. Keduanya butuh solver luar (CalculiX, MercuryDPM/LIGGGHTS),
CPU/GPU berat, dan kalibrasi terhadap data uji supaya hasilnya lebih dari ilustrasi.

## Keputusan
FEA dan DEM tidak dibangun sekarang. Kekuatan memakai hitungan tertutup di kalkulator (salinan publik `src/miganmecan`; rumah tujuan `miganpy.machine`, D-003) dengan status `asumsi` atau `hitung`; aliran butir memakai korelasi screening yang dihitung manual (belum di kalkulator).
Keduanya ditambah faktor keamanan bersumber dan uji fisik (skill `gerbang-naik-skala`).
Kandidat FEA yang ditunda (dibuka kembali bila syarat "Cara membatalkan" terpenuhi): `PyNiteFEA` (MIT; bukan paket `PyNite` yang basi) dan
`sectionproperties` (MIT) lebih dulu; CalculiX (GPL) hanya sebagai proses terpisah. Belum ada yang dipasang atau diuji di repo ini.
Aliran butir/chute memakai korelasi screening (mis. Beverloo, Janssen, sudut curah) berlabel `asumsi`.
Korelasi itu belum ada di kalkulator repo ini (`src/miganmecan`): hitung manual.

## Alasan (angka/bukti)
- Tanpa kalibrasi, keluaran FEA/DEM tetap `asumsi` (D-002, skill `tingkat-simulasi-mesin` L3), jadi biaya besar tidak menaikkan status bukti.
- Keterbatasan sumber daya komputasi lokal: solver berat bersaing dengan kerja lain.

## Konsekuensi / batas
- Komponen kritis (poros panjang, rangka tinggi, sambungan las beban dinamis) diberi margin lebih besar dan diuji di gerbang G1.
- Laporan hitung wajib menulis "tanpa FEA" pada komponen yang biasanya dianalisis FEA.

## Cara membatalkan
Buka kembali bila (a) komponen gagal di uji bangku dan penyebabnya butuh distribusi tegangan, atau (b) ada data uji
untuk kalibrasi. Tulis keputusan baru yang menggantikan ini (`supersedes`).
