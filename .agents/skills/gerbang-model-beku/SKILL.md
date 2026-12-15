---
name: gerbang-model-beku
description: Bekukan spesifikasi dan model melalui pemeriksaan sebelum agen membangun gambar, render, simulator, atau panduan. Tandai turunan dari revisi lama sebagai basi.
id: SKILL-gerbang-model-beku
jenis: skill
judul: Gerbang model beku
status: draft
cluster: cad-dan-simulasi
terkait: [RISET-008, RISET-006, SKILL-tingkat-simulasi-mesin]
dibuat: 2026-12-14
diubah: 2026-12-16
---

# Gerbang model beku

Terapkan sebelum beberapa orang atau agen membangun turunan dari model yang sama. Rekam revisi dan sidik model
supaya gambar, simulator, dan panduan dapat diperiksa terhadap sumbernya.

| # | Syarat | Bukti |
|---|---|---|
| G1 | Penanggung jawab menyetujui bentuk | keputusan tertulis, waktu, dan revisi |
| G2 | Spesifikasi dibekukan | penanda revisi dan sidik berkas |
| G3 | Model cocok dengan spesifikasi dan daftar bagian dalam toleransi yang ditetapkan | laporan per objek sesuai `cek-geometri-vs-hitung` |
| G4 | Sapuan gerak memenuhi celah minimum sepanjang rentang gerak | laporan tabrakan dan celah terkecil |
| G5 | Kriteria simulasi yang ditetapkan sebelum pengujian terpenuhi | hasil penilai `kriteria_sim.skor` |
| G6 | Butir terbuka punya keputusan atau rencana pengukuran pilot | catatan keputusan dan pemilik tindakan |
| G7 | Gambar dan BOM berasal dari revisi beku dan lolos pemeriksaan | pemeriksaan `lembar.cek_lembar` dan `pengadaan.cek_bom` |

Untuk G4, sapu fase relatif dan posisi memanjang pada rol berulir. Bila semua fase dapat terjadi, periksa
apakah selubung ujung menyisakan celah. Di jalur kopel fase tetap, sertakan diameter akar pada pemeriksaan
ujung, inti, dan segmen gigi. Lanjutkan ke pengukuran CAD bila `geometri_rol.cek_rol_terpisah` memberi
`lolos=None` atau lebar nyata gigi memengaruhi hasil. Periksa celah normal heliks di CAD atau dengan
pendekatan proyeksi yang dicatat. `geometri_rol.jarak_ujung_min_sepanjang_sumbu_m` membantu menyaring model.

Untuk G5, pakai templat dalam [Tingkat simulasi mesin](../tingkat-simulasi-mesin/SKILL.md) dan kunci ambang sebelum
run. Jika spesifikasi berubah, terbitkan revisi baru dengan alasan tertulis dan tandai turunan yang harus dibangun ulang.

## Tes merah

- [ ] G1 sampai G7 menunjuk bukti yang dapat diperiksa.
- [ ] Waktu registrasi kriteria mendahului hasil pertama.
- [ ] Masukan model, hasil simulasi, laporan tabrakan, gambar, dan BOM memiliki revisi sumber yang sama.
- [ ] Persetujuan dan pemeriksaan simulasi selesai sebelum turunan dikerjakan paralel.

## Bukti dan status

DRAF. Tes `TestKriteriaSim` di `tests/unit/test_putaran8.py` memeriksa penilai.
Untuk menilai manfaat gerbang, bandingkan regenerasi turunan dengan dan tanpa pembekuan revisi.
