---
name: lisensi-sebelum-bundel
description: Use before adding any third-party library, dataset, table or code snippet to MiganMecan (MIT): read the actual license file, check redistribution and network-use limits, and decide bundle, call as separate process, or write our own.
id: SKILL-lisensi-sebelum-bundel
jenis: skill
judul: Cek lisensi sebelum membundel
status: draft
cluster: inti
terkait: [RISET-004, RISET-005]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# Cek lisensi sebelum membundel

## Kapan dipakai
Sebelum menambah dependensi, menyalin data (tabel profil, material), atau memakai alat pihak ketiga di repo MIT.

## Langkah
1. Baca **berkas LICENSE** di repo dan metadata PyPI. GitHub `NOASSERTION` bukan berarti bebas.
2. Bila GitHub dan PyPI berbeda (contoh anaStruct: LGPL-3 vs GPL-3+), anggap yang paling ketat.
3. Kelompokkan:
   - **Permisif** (MIT, BSD, Apache-2.0, ISC): boleh jadi dependensi.
   - **LGPL**: boleh dipanggil/ditautkan dinamis; jangan salin kode.
   - **GPL/AGPL**: jangan salin kode atau grammar ke repo MIT; bila perlu alatnya, panggil sebagai proses terpisah (CLI/MCP). Proses terpisah adalah pilihan arsitektur yang menurunkan risiko, bukan jaminan lisensi: syarat tepat artefak ditinjau saat integrasi atau distribusi (mis. GPLv3 §5 bila menyerahkan karya yang dimodifikasi; AGPL membatasi layanan jaringan). Pertanyaan hukum butuh nasihat hukum.
   - **Non-komersial / izin khusus** (OpenSees UC Regents, CC BY-NC-SA): jangan bundel; rujukan saja.
4. Data dan tabel standar: sebut nama + cakupan; nilai dihitung ulang atau diambil dari sumber yang sah dipakai; tandai statusnya.
5. Catat keputusan di dokumen riset atau keputusan, dengan tanggal cek.

## Verifikasi
- Tidak ada berkas pihak ketiga ber-GPL/NC di repo (`git ls-files` + baca header).
- Setiap dependensi baru tercatat dengan lisensi dan tanggal cek.

## Jebakan yang sudah diketahui
- Keterangan kreator "gratis" tanpa lisensi; bintang tinggi pada repo muda (RISET-005).
- PyPI `PyNite` basi sejak 2018; yang dirawat `PyNiteFEA` (RISET-004).
- Menyalin tabel standar berhak cipta: butuh nasihat hukum; hindari.
