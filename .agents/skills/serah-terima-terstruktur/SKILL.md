---
name: serah-terima-terstruktur
description: Use when one MiganMecan role hands work to another (mechanical → electrical, design → welding, etc.): fill a structured SERAH_TERIMA object with tagged values, artefacts, open questions and risks instead of a prose summary.
id: SKILL-serah-terima-terstruktur
jenis: skill
judul: Serah terima terstruktur antarperan
status: draft
cluster: inti
terkait: [ARS-002, RISET-004]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# Serah terima terstruktur antarperan

## Kapan dipakai
Setiap kali keluaran satu peran menjadi masukan peran lain, atau sebelum gerbang tinjauan.

## Langkah
1. Isi objek SERAH_TERIMA (ARS-002): `dari`, `ke`, `nilai[]`, `artefak[]`, `pertanyaan_terbuka[]`, `risiko[]`, `status` (DRAF dulu).
2. Tiap angka berupa NILAI: `kunci`, `nilai`, `satuan`, `status`, `sumber`. Tidak ada angka di dalam kalimat prosa.
3. Tiap artefak memuat `path`, `sha256`, dan revisi parameter yang dipakai.
4. Tulis yang belum diketahui sebagai pertanyaan terbuka, bukan tebakan.
5. Peran penerima memeriksa skema dan status, lalu membalas "diterima" atau daftar kekurangan.

## Verifikasi
- Validasi skema (EPIC-001 story 2) lulus.
- Penerima bisa mengulang satu hitungan dari NILAI yang diserahkan tanpa bertanya.

## Jebakan yang sudah diketahui
- Ringkasan prosa antaragen merusak akurasi; kegagalan multi-agen menumpuk di serah terima (RISET-004 §3).
- Status ditulis di prosa lalu berbeda dengan nilai: status hanya boleh di NILAI.
