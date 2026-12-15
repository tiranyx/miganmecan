---
name: paket-gambar-dua-lapis
description: Susun lembar teknik dan panduan rakit bagi pembaca berbeda dari satu revisi sumber yang dibekukan. Uji keterlacakan angka, keterbacaan, dan potongan gambar.
id: SKILL-paket-gambar-dua-lapis
jenis: skill
judul: Paket gambar dua lapis
status: draft
cluster: manufaktur-dan-industri
terkait: [RISET-008, RISET-006, SKILL-gambar-kerja-terukur, SKILL-gerbang-model-beku]
dibuat: 2026-12-14
diubah: 2026-12-16
---

# Paket gambar dua lapis

## Dua lapis dari satu sumber

| Lapis | Pembaca | Isi |
|---|---|---|
| Lembar teknik | drafter, pemeriksa, operator bubut | tampak dan skala, dimensi, toleransi, detail, peta las, daftar potong, jadwal baut, kelistrikan, rencana pemeriksaan |
| Panduan rakit | tukang las dan pembantu | satu langkah per halaman, bagian yang disorot, cara ukur dan las, larangan, kotak centang, titik tahan sebelum lanjut |

1. Bekukan spesifikasi dan model sesuai gerbang model beku. Catat revisi dan sidik berkas sumber.
2. Bangkitkan kedua lapis dari sumber itu. Beri rujukan ke lembar teknik untuk tiap ukuran dalam panduan.
3. Tentukan ukuran huruf dan batas kepadatan angka dari uji baca pada ukuran cetak yang dipakai. Gunakan kalimat
   pendek dan istilah bengkel.
4. Gunakan konvensi kiri dan kanan dari posisi operator yang tercatat. Pisahkan label bagian untuk pencarian
   di BOM dari data harga dan pemasok.
5. Periksa ulang sidik sumber setelah membangkitkan paket agar perubahan di tengah proses terdeteksi.

## Potongan gambar dan uji baca

Beri ruang kosong di sekitar setiap gambar tampak. Untuk gambar dengan latar seragam, hitung piksel tinta pada
baris dan kolom tepi potongan. Pemotongan yang menyentuh tinta harus diperbaiki.

Peninjau lain menulis pertanyaan praktis dari sumber teknik. Minta pembaca sasaran menemukan jawaban hanya
dari panduan, dengan kriteria lulus yang sudah ditetapkan. Catat halaman yang membingungkan, perbaiki, lalu
uji ulang dengan pertanyaan baru. Tukang dan peninjau teknis menandatangani kelayakan paket.

## Tes merah

- [ ] Setiap angka panduan cocok dengan sumber beku dan punya rujukan lembar.
- [ ] Hasil cetak terbaca dan setiap halaman punya satu langkah rakit.
- [ ] Gambar utuh di dalam bingkai potong.
- [ ] Uji baca mencapai ambang yang ditetapkan sebelum pengujian.
- [ ] Salinan untuk pihak luar sudah disaring dari harga, pemasok, dan data pelanggan.

## Bukti dan status

DRAF. `lembar.cek_lembar` dan `pengadaan.cek_bom` mencakup pemeriksaan lapis teknik.
Pembangkitan panduan, cek tepi otomatis, dan efektivitas uji baca menunggu bukti yang bisa diulang.
