---
id: EPIC-001
jenis: epic
judul: Harness evaluasi skill
status: aktif
cluster: inti
terkait: [PRD-001, D-006]
dibuat: 2026-12-13
diubah: 2026-12-13
---
# EPIC-001 Harness evaluasi skill

Tujuan: mewujudkan D-006 sebagai kode yang jalan (PRD-001 FR-3..FR-9, tonggak M0–M2).

| Story | Isi | Selesai bila | Tonggak |
|---|---|---|---|
| 1 | Penilai deterministik + soal terbuka ≥ 3 per peran + mutasi oracle + laporan Wilson | `python -m evals` lulus; tes harness hijau; mutasi oracle membuat harness gagal | M0 |
| 2 | Skema JSON 2020-12: NILAI, SERAH_TERIMA, SOAL_EMAS, CATATAN_JALAN | contoh valid lulus, contoh rusak ditolak | M1 |
| 3 | Set tersembunyi lewat `MECAN_SET_TERSEMBUNYI` (repo privat terpisah) | penilai memuat; tidak ada soal tersembunyi di repo | M2 |
| 4 | Jalankan baseline: agen dengan vs tanpa skill, satu model, ≥ 30 soal | laporan dengan n + Wilson; hasil negatif ditulis apa adanya | M2 |
| 5 | Lima peran vs agen tunggal pada satu tugas desain kecil | vonis TERBUKTI/GUGUR dengan ambang pra-daftar | M2 |
