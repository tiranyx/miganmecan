---
name: fungsi-keselamatan-mesin
description: Pakai untuk penilaian risiko mesin (ISO 12100), fungsi keselamatan dengan PLr (ISO 13849-1), pelindung dan jarak aman (ISO 13857), henti darurat, dan isolasi energi.
id: SKILL-fungsi-keselamatan-mesin
jenis: skill
judul: Fungsi keselamatan mesin
status: draft
cluster: mekatronika-dan-otomasi
terkait: [RISET-001, RISET-008]
dibuat: 2026-12-13
diubah: 2026-12-16
---

# Fungsi keselamatan mesin

## Langkah

1. Tetapkan batas pemakaian, ruang, waktu, dan siapa yang berinteraksi dengan mesin.
2. Identifikasi bahaya saat pemasangan, operasi, pembersihan, perawatan, dan pembongkaran.
3. Catat keparahan, frekuensi paparan, dan kemungkinan menghindar untuk menurunkan PLr menurut ISO 13849-1.
4. Dahulukan desain aman bawaan, lalu pelindung dan alat pengaman, kemudian informasi tentang risiko sisa.
5. Catat tiap fungsi dengan pemicu, reaksi, keadaan aman, PLr, dan waktu reaksi.
6. Pilih pelindung tetap atau pelindung dengan interlock menurut risiko dan kebutuhan akses. Periksa semua varian mesin.
7. Tentukan kategori henti darurat yang sesuai menurut IEC 60204-1 dan prosedur isolasi serta penguncian energi.

## Jarak jangkau dan celah jepit

- Catat arah jangkau, bentuk, ukuran bersih bukaan, dan jarak ke zona bahaya. Pilih tabel dan batas akses badan
  dari edisi berlisensi yang berlaku untuk geometri dan kelompok pengguna. Untuk bukaan di luar cakupan tabel,
  evaluasi cara jangkau lain dan kebutuhan pelindung tambahan. Periksa juga sisi bawah serta ujung masuk dan keluar.
  [ISO 13857:2019](https://www.iso.org/standard/69569.html)
- Untuk bahaya jepit, tentukan bagian tubuh yang terpapar dan bandingkan celah terkecil sepanjang gerak dengan
  celah minimum dari sumber berlisensi yang berlaku. Evaluasi risiko tarik-masuk, geser, dan benturan secara terpisah.
  [ISO 13854:2017](https://www.iso.org/standard/66459.html)
- Isi `TabelJarakAman` dari sumber yang dipilih, beserta edisi dan status bukti. Panggil
  `miganmecan.celah_tangan.cek_bukaan` atau `celah_maks_untuk_jarak`. Tinjau cakupan tabel dan desain
  pelindung bersama orang kompeten. [Kontrak fungsi](../../../docs/06-fungsi/FUNGSI-celah-tangan-pelindung-v.md)

## Tes merah

- [ ] Tiap bahaya punya pengurangan risiko atau justifikasi risiko sisa.
- [ ] Parameter penentuan PLr dan sumber ambang tercatat.
- [ ] Vonis cek bukaan menyebut masukan yang diperiksa dan lingkupnya.
- [ ] Peninjau yang kompeten memeriksa fungsi pada konfigurasi mesin yang akan digunakan.

## Model dan status

DRAF. Gunakan `sonnet` untuk draf peran dan `opus` untuk ringkasan keputusan keselamatan sebelum tinjauan manusia.
Tes sintetis memeriksa logika pencarian di dalam tabel yang diberikan.
