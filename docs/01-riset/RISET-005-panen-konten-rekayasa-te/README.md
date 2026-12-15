---
id: RISET-005
jenis: riset
judul: Menilai sumber publik untuk topik desain mesin
status: aktif
cluster: inti
terkait: [RISET-004]
dibuat: 2026-12-13
diubah: 2026-12-16
---

# Menilai sumber publik untuk topik desain mesin

Gunakan halaman publik untuk menemukan kasus dan pertanyaan teknik. Catat tautan dan topiknya dengan kata sendiri.
Gunakan sumber primer yang relevan ketika menghitung, memilih standar, atau menilai kemampuan alat.

## Pertanyaan
Akun dan repositori publik mana yang memberi contoh masalah yang bisa diuji untuk desain mekanik, mekatronika,
listrik, manufaktur, las, dan struktur? Metode apa yang bisa diturunkan menjadi latihan atau skill?

## Sumber (tanggal akses 13 Des 2026)
- Profil publik kreator dan keterangan postingan. Tautan ada pada daftar sumber.
- Repositori yang dirujuk kreator. Gunakan dokumentasi, kode, dan berkas lisensi untuk menilai klaim.

## Kriteria memilih akun
Sebuah akun masuk daftar bila memenuhi semua butir 1-3 dan diberi nilai relevansi (butir 4):
1. Publik: profil dan keterangan bisa dibuka tanpa masuk akun.
2. Memuat soal, kasus kegagalan, percobaan, atau alur kerja yang bisa dicek ulang terhadap rumus, standar, atau kode.
3. Berkaitan langsung dengan salah satu lima peran atau klaster struktur dan fisika.
4. Rubrik relevansi (dibuat untuk dokumen ini, dinilai dari keterangan akun, bukan dari data pemakaian):
   **5** = soal/percobaan berhitung yang bisa dicek ulang dan langsung relevan ke peran;
   **4** = materi praktik relevan tetapi dangkal atau bercampur promosi jasa;
   **3** = alur atau praktik tanpa rujukan standar, atau klaim pembuat alat;
   **≤ 2** = agregat tanpa sumber atau promosi acara; tidak dipakai.

Penilaian ini subjektif satu pembaca dan belum diulang oleh pembaca kedua.

## Temuan

### Sumber yang relevan (skala 1–5)
| Akun (tautan) | Isi akun (ringkasan sendiri) | Peran yang terbantu | Rel. |
|---|---|---|---|
| [@torque.tolerance](https://www.instagram.com/torque.tolerance/) | satu soal desain mesin per postingan dengan jawaban berhitung: pemilihan jumlah gigi (hunting tooth), ratchet, kopling Oldham, harmonic drive, toleransi umum, simbol las, lubang penghenti retak, studi kasus kegagalan struktur | desain mekanik, las | 5 |
| [@codeplc1](https://www.instagram.com/codeplc1/) | pelatihan PLC: simulator mesin rusak (konveyor, E-stop, sekring), ladder/structured text, PID singkat, antarmuka robot-PLC | mekatronika | 5 |
| [@schwan_von_dipterocarpus](https://www.instagram.com/schwan_von_dipterocarpus/) | percobaan model struktur: peredam massa/cairan (TMD/TLD), titik belok balok, struktur kabel-strut | struktur, fisika | 5 |
| [@gaugehow](https://www.instagram.com/gaugehow/) | kartu ringkas CAD/FEA/QA, perbandingan alat CAD (komersial, luas tapi dangkal) | desain, manufaktur | 4 |
| [@jitu_cad](https://www.instagram.com/jitu_cad/) | latihan model SolidWorks: mekanisme kaki berjalan, rantai, mesin silinder | mekanisme | 4 |
| [@ronald_cad](https://www.instagram.com/ronald_cad/) | contoh desain mesin industri, peninjauan desain, dan pemeriksaan sebelum fabrikasi | desain, las | 4 |
| [@aston_works_](https://www.instagram.com/aston_works_/) | alur lengan robot: CAD, analisis tegangan, simulasi robot | mekatronika | 3 |
| [@weldwisdom](https://www.instagram.com/weldwisdom/) | praktik las (bevel, SMAW, TIG vs MIG); jarang menyebut standar | las | 3 |
| [@cadabra_ai](https://www.instagram.com/cadabra_ai/), [@ayoub_mep](https://www.instagram.com/ayoub_mep/) | klaim AI-CAD dan jembatan AI ke CAD/BIM | CAD | 3 (klaim vendor) |

Akun lain yang profilnya dibuka tetapi bernilai ≤ 2 (agregat video tanpa kredit, promosi acara) tidak dicantumkan.

### Pemeriksaan klaim dan lisensi

- Periksa apakah penghubung ke CAD mendukung operasi dan format yang diperlukan. Buka lagi hasil ekspornya dan
  ukur satu contoh. Daftar integrasi pengembang membantu memilih alat yang layak diuji.
- Untuk klaim pembuatan model dari perintah teks, catat contoh keluaran dan langkah pengukuran yang bisa diulang.
  Tandai BELUM DIUJI bila bahan pengujian belum tersedia.
- Untuk alat simulasi dan sintesis mekanisme, baca lisensi pada versi yang akan dipakai. Catat izin penggunaan
  komersial dan distribusi sebelum bundling. Lihat [RISET-004](../RISET-004-riset-luar-desain-mesin/README.md).

### Kandidat skill/metode (17) dan bukti
Status skill di kolom terakhir: **draf** = `SKILL.md` sudah ada berstatus draf; **rencana** = belum ditulis (lihat EPIC-003); **ditunda** = belum ada sumber publik yang bisa ditautkan.
| # | Kandidat | Bukti | Peran | Status skill |
|---|---|---|---|---|
| 1 | Jumlah gigi dan rasio roda gigi (hunting tooth, modul × gigi = diameter pitch) | @torque.tolerance | mekanik | rencana (EPIC-003) |
| 2 | Toleransi umum (ISO 2768) dan dasar GD&T di gambar | @torque.tolerance, @gaugehow | mekanik, manufaktur | rencana (EPIC-003) |
| 3 | Pemilihan kopling/penggerak (Oldham, harmonic drive, ratchet) | @torque.tolerance | mekanik | tidak diantrekan |
| 4 | Membaca simbol las (AWS A2.4) dan memilih proses SMAW/TIG/MIG | @torque.tolerance, @weldwisdom | las | tercakup di skill draf `desain-sambungan-las` dan `gambar-kerja-terukur`; skill baru tidak dibuat |
| 5 | Kontrol distorsi dan penyiapan sambungan (bevel, celah, urutan) | @weldwisdom (praktik; sumber primer belum ada) | las | ditunda: butuh sumber primer |
| 6 | Konsentrasi tegangan dan penghenti retak | @torque.tolerance (studi kasus kegagalan) | mekanik, struktur | rencana (EPIC-003) |
| 7 | Analisis sebelum fabrikasi (bukan "tambah las") | @ronald_cad, @aston_works_ | mekanik | tidak diantrekan |
| 8 | Alur CAD → analisis → prototipe | @aston_works_, CalculiX | mekanik | tidak diantrekan (FEA ditunda, D-004) |
| 9 | CAD sebagai kode + validasi; jembatan agen ke CAD | CadQuery, build123d, CLI-Anything | CAD | draf (`cad-dari-parameter`) |
| 10 | Sintesis dan simulasi mekanisme (linkage, rantai, sabuk) | @jitu_cad, pylinkage | mekanik | tidak diantrekan |
| 11 | Troubleshooting PLC dari laporan operator (E-stop, sekring, PID) | @codeplc1, OpenPLC | mekatronika | rencana (EPIC-003) |
| 12 | Antarmuka robot-PLC (sinyal jabat tangan) | @codeplc1 | mekatronika | tidak diantrekan |
| 13 | Peredaman getaran (TMD/TLD, resonansi) | @schwan_von_dipterocarpus | fisika, struktur | tidak diantrekan |
| 14 | Perilaku rangka batang/pratekan, titik belok balok | @schwan_von_dipterocarpus | struktur | tidak diantrekan |
| 15 | Detail angkur dan pelat tanam | belum ada akun yang dibuka | struktur | ditunda: belum ada sumber publik |
| 16 | Konveyor ulir/sabuk dengan gearbox, ayakan | belum ada akun yang diverifikasi | mesin pabrik | ditunda: belum ada sumber publik; sebagian tercakup `rancang-conveyor-ulir` (draf) |
| 17 | Format "kartu kenapa gagal" (studi kasus kegagalan) untuk melatih dan menguji agen | @torque.tolerance | semua | rencana (EPIC-003); juga format soal emas (D-006) |

## ADA / TIDAK ADA · NYATA / STUB
| Hal | Status |
|---|---|
| Profil publik dan keterangan | dirangkum dan ditautkan di atas |
| Teks standar ISO/ASME/AWS | TIDAK dibuka (berbayar); hanya nomor dan topik |
| Isi karusel bergambar | TIDAK dibaca (hanya keterangan) |
| Skill dari kandidat di atas | hanya yang berstatus "draf"; yang "rencana" belum ditulis |

## Belum diuji
- Klaim vendor AI-CAD; makalah TMD/TLD dan studi kasus kegagalan belum dicari di jurnal.
- Tautan bio akun (situs pelatihan dan situs kursus) hanya dicatat, belum dibuka.
- Penilaian relevansi belum diulang pembaca kedua.

## Implikasi untuk proyek (adopsi pola, bukan dependency mentah; cek lisensi)
1. Kandidat 1, 2, 6, 11, 17 masuk antrean skill (EPIC-003, status rencana); kandidat 4 sudah tercakup skill yang ada; kandidat 17 juga jadi **format soal emas** di harness evaluasi (D-006).
2. Kandidat 13-15 membuka klaster baru **struktur & fisika rekayasa** (sipil ringan: angkur, rangka, getaran); 15 menunggu sumber publik.
3. Sumber kreator = petunjuk masalah, bukan sumber angka: angka tetap dari standar/buku bersumber dan kalkulator teruji.
4. Ulang penilaian dengan pembaca kedua dan tautkan sumber primer untuk tiap metode yang dikembangkan.
