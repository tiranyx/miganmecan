---
name: tingkat-simulasi-mesin
description: Pilih tingkat simulasi mesin sesuai klaim yang akan diuji, dari animasi dan screening hingga model terkalibrasi dan uji fisik.
id: SKILL-tingkat-simulasi-mesin
jenis: skill
judul: Tingkat simulasi mesin
status: draft
cluster: cad-dan-simulasi
terkait: [RISET-001, RISET-003, RISET-008]
dibuat: 2026-12-13
diubah: 2026-12-16
---

# Tingkat simulasi mesin

| Tingkat | Metode | Bukti yang dihasilkan |
|---|---|---|
| L0 | Animasi kinematik | komunikasi gerak |
| L1 | Screening analitis | hasil hitung beserta status dan asumsi masukan |
| L2 | Simulasi benda tegar | perilaku kualitatif pada parameter kontak yang dicatat |
| L3 | DEM atau FEA | tren serta titik kritis untuk asumsi model yang diuji |
| L4 | Model dicocokkan pada data ukur dan diuji pada data terpisah | prediksi dalam rentang validasi |
| L5 | Uji fisik di mesin atau bangku uji | perilaku teramati dalam kondisi pengujian |

## Rencana sebelum pengujian

Catat revisi, parameter, seed, rentang konfigurasi, dan kriteria lulus sebelum run pertama. Tetapkan ambang dari
kebutuhan mesin. Simpan alasan perubahan ambang dan bukti pembanding. Ekspor jejak per benda, termasuk keadaan
akhirnya, dan uji gangguan dengan masukan sintetis yang ditandai. Pertahankan benda yang macet di jejak simulasi.

| # | Pemeriksaan | Cara menetapkan ambang |
|---|---|---|
| S1 | Sapuan tabrakan dan celah | gunakan celah minimum per pasangan dan catat kontak yang disengaja |
| S2 | Kinematik | catat arah putar, kondisi fase, dan posisi masuk yang harus terpenuhi |
| S3 | Tata letak | periksa ruang gerak dan jalur masuk serta keluar |
| S4 | Durasi dan pemanasan | tentukan durasi minimum serta jendela pengukuran tunak |
| S5 | Umpan campur | cakup ukuran terkecil dan terbesar serta catat laju target |
| S6 | Macet | tentukan ambang perpindahan dalam jendela waktu, batasi jejak sampai posisi keluar |
| S7 | Antrean | bandingkan rata-rata jendela akhir dengan akhir pemanasan dalam toleransi terdaftar |
| S8 | Benda jatuh | tetapkan batas jumlah benda yang jatuh selama jendela uji |
| S9 | Laju keluar | bandingkan laju tunak dengan target umpan yang sama, termasuk masukan yang tertahan |
| S10 | Sumbatan | pantau benda atau serpihan tersangkut di rangka dan penggerak |
| S11 | Keterulangan | tetapkan toleransi selisih laju dan run ulang dengan masukan yang sama |

Pisahkan besaran yang dilaporkan, seperti waktu kontak dan waktu tinggal, dari syarat yang menentukan lulus.
Gunakan `miganmecan.kriteria_sim` untuk bagian yang didukung. Tandai hasil simulasi yang belum dikalibrasi.

## Faktor maju benda di rol atau ulir

Masukkan `fraksi_maju` secara eksplisit pada `conveyor.kecepatan_maju_m_per_s`. Simpulkan faktor dari jarak tempuh
dan waktu pada rpm yang tercatat, saat kondisi umpan sudah tunak. Cek aturan gabungan gesek dan restitusi pada mesin
fisika. Untuk mengukur di rig, ambil sampel per kelompok ukuran dan catat sebaran waktu tempuh. Status faktor ikut
membatasi klaim waktu tinggal dan kapasitas.

## Tes merah dan status

- [ ] Kriteria dikunci sebelum run dan hasil menyebut revisi masukan.
- [ ] Tiap hasil berlabel tingkat dan mencantumkan status bukti.
- [ ] Data validasi terpisah dari data kalibrasi.
- [ ] Klaim perilaku fisik menyebut kondisi dan bukti uji fisik.

DRAF. `TestKriteriaSim` memeriksa fungsi penilai. Validasi model membutuhkan data pengukuran sesuai cakupan klaim.
