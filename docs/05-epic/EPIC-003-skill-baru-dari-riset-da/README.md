---
id: EPIC-003
jenis: epic
judul: Skill baru dari riset dan panen
status: aktif
cluster: inti
terkait: [PRD-001, RISET-004, RISET-005]
dibuat: 2026-12-13
diubah: 2026-12-13
---
# EPIC-003 Skill baru dari riset dan panen

Sumber: RISET-004 (riset luar) dan RISET-005 (panen akun rekayasa publik). Tiap skill baru wajib punya soal emas (D-006).
Kolom status: **draf** = `SKILL.md` sudah ada (berstatus draf, belum teruji); **rencana** = belum ditulis.

| Skill | Isi | Sumber | Status |
|---|---|---|---|
| `cek-geometri-vs-hitung` | bandingkan volume/massa/bbox CAD dengan hitungan; tolak kegagalan senyap | RISET-004 temuan 1, 3 | draf |
| `serah-terima-terstruktur` | format SERAH_TERIMA (ARS-002) dan cara mengisinya | RISET-004 §3 | draf |
| `soal-emas-dan-metamorfik` | menulis soal emas, toleransi, relasi metamorfik, mutan | D-006 | draf |
| `lisensi-sebelum-bundel` | cek lisensi pustaka/data sebelum dipakai di repo MIT | RISET-004 temuan 7, RISET-005 | draf |
| `pilih-roda-gigi-dan-rasio` | jumlah gigi (hunting tooth), modul, rasio | RISET-005 kandidat 1 | rencana |
| `toleransi-umum-dan-gdt` | toleransi umum (ISO 2768) dan dasar GD&T di gambar | RISET-005 kandidat 2 | rencana |
| `konsentrasi-tegangan-dan-penghenti-retak` | faktor konsentrasi tegangan, lubang penghenti retak, tanda retak lelah | RISET-005 kandidat 6 | rencana |
| `kartu-kenapa-gagal` | studi kasus kegagalan sebagai format belajar dan soal | RISET-005 kandidat 17 | rencana |
| `troubleshooting-plc` | dari laporan operator ke penyebab (E-stop, sekring, sensor, PID) | RISET-005 kandidat 11 | rencana |

Kandidat RISET-005 yang tidak menjadi skill baru:
- **Kandidat 4** (simbol las dan pilihan proses): sudah menjadi langkah di skill draf `desain-sambungan-las` dan `gambar-kerja-terukur`; tidak dibuat ganda.
- **Kandidat 5, 15, 16**: ditunda sampai ada sumber primer atau sumber publik (alasan di RISET-005).
- **Kandidat 3, 7, 8, 10, 12, 13, 14**: belum diantrekan; ditinjau lagi bila ada soal emas yang memerlukannya.
