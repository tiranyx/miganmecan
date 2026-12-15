---
id: PRD-001
jenis: prd
judul: MiganMecan pustaka skill harness dan runtime
status: aktif
cluster: inti
terkait: [ARS-001, ARS-002, D-005, D-006]
dibuat: 2026-12-13
diubah: 2026-12-13
---
# PRD-001 MiganMecan: pustaka skill, harness evaluasi, dan runtime

## Masalah
Merancang mesin pabrik dengan bantuan agen AI gagal dengan cara yang sunyi: angka tanpa status dan sumber,
kode CAD yang jalan tetapi geometrinya salah, gambar yang tampak rapi tetapi tidak bisa dikerjakan bengkel,
dan agen yang "lulus" daftar cek yang ia baca sendiri. Belum ditemukan pustaka terbuka yang menggabungkan metode
desain mesin, skill agen per disiplin, kalkulator teruji, dan cara mengukur apakah skill itu benar-benar membantu
(dalam pencarian RISET-004; cakupannya terbatas dan bukan tinjauan sistematis).

## Pengguna
| Pengguna | Kebutuhan |
|---|---|
| Pemilik/insinyur (Fahmi) | merancang dua mesin produksi sampai paket fabrikasi yang bisa dibangun; keputusan tetap di tangannya |
| Agen peran (5 + verifikator) | prosedur, daftar cek, kalkulator, dan format serah terima yang jelas |
| Bengkel/fabrikator | gambar kerja, BOM, WPS, dan cut list yang bisa dikerjakan tanpa menebak |
| Peninjau independen (Codex, insinyur lain) | jejak bukti: tiap angka punya status, sumber, dan tes |
| Komunitas (repo publik, MIT) | metode dan skill yang bisa dipakai ulang tanpa data proyek siapa pun |

## Tujuan
1. Metode + skill + kartu peran untuk lima disiplin (+ klaster struktur & fisika rekayasa).
2. Kalkulator oracle teruji untuk semua rumus screening yang dipakai skill.
3. Harness evaluasi (D-006) yang mengukur skill terhadap baseline, dengan set tersembunyi.
4. Runtime gerbang (ARS-001) yang mencatat setiap tahap desain secara append-only dan bisa diulang.
5. Rantai CAD → STEP → DXF yang terbukti lewat soal banding (EPIC-002).

## Bukan tujuan
- Data, angka, atau gambar proyek mesin nyata di repo ini.
- FEA/DEM (ditunda, D-004).
- Kernel CAD sendiri; layanan CAD awan.
- Gambar kerja "final" tanpa tanda tangan manusia.

## Kebutuhan fungsional
| ID | Kebutuhan | Diterima bila |
|---|---|---|
| FR-1 | Setiap angka desain berupa NILAI bersatuan dan berstatus | validator menolak angka tanpa satuan/status; tes ada |
| FR-2 | Kalkulator stdlib untuk mekanik, conveyor, listrik, las, status | tiap fungsi publik dipanggil tes hitungan tangan; mutasi tertangkap |
| FR-3 | Soal emas terbuka per peran (≥ 3 per peran di M0) | `evals/soal/*.json` lulus validasi skema; oracle menghitung kunci |
| FR-4 | Penilai deterministik untuk jawaban agen | nilai dalam toleransi, satuan cocok, status ≤ `status_maks`, sumber ada |
| FR-5 | Cek metamorfik dan mutasi masukan | relasi tertulis per soal; mutan masukan ditolak |
| FR-6 | Mutasi oracle | harness gagal bila kalkulator dirusak |
| FR-7 | Set tersembunyi lewat `MECAN_SET_TERSEMBUNYI` | penilai memuatnya bila ada; tidak pernah di repo |
| FR-8 | Laporan skor dengan n dan selang Wilson 95 % | keluaran JSON + ringkasan teks |
| FR-9 | Baseline dengan/tanpa skill | HASIL_EVAL menyimpan `dengan_skill` |
| FR-10 | Serah terima antarperan divalidasi skema | skema JSON 2020-12 + contoh lulus/gagal |
| FR-11 | Adaptor CAD dengan ukuran terukur (volume, massa, bbox) | EPIC-002 |
| FR-12 | Hook mencegah nama rahasia dan token masuk commit (isi yang di-stage) | uji: index kotor/salinan bersih tetap ditolak |

## Kebutuhan non-fungsional
| ID | Kebutuhan | Ukuran |
|---|---|---|
| NFR-1 | Ringan | inti tanpa dependensi luar; harness M0 jalan < 5 detik di laptop |
| NFR-2 | Lokal dan privat | tidak ada layanan awan di inti; data proyek di workspace privat |
| NFR-3 | Terbuka | MIT; tidak membundel kode GPL/non-komersial; alat GPL lewat proses terpisah |
| NFR-4 | Bisa diulang | semua angka bukti di repo bisa diulang dengan satu perintah |
| NFR-5 | Bahasa | dokumen Indonesia lugas (bahasa-lazim); kode dan komentar Inggris |

## Metrik keberhasilan (ambang dikunci sebelum diukur)
| Metrik | Ambang M0 | Ambang M2 |
|---|---|---|
| Uji kalkulator | 100 % lulus | 100 % lulus |
| Mutan kalkulator tertangkap | ≥ 90 % | ≥ 95 % |
| Soal emas terbuka per peran | ≥ 3 | ≥ 10 |
| Soal tersembunyi per peran | 0 (struktur siap) | ≥ 5 |
| Penilai menolak jawaban rusak (mutasi keluaran) | 100 % dari mutan contoh | 100 % |
| Selisih lulus dengan-skill vs tanpa-skill | diukur, belum ada ambang | ≥ 15 poin dan selang Wilson tidak tumpang tindih, atau klaim "skill membantu" tidak ditulis |
| Kebocoran nama rahasia di riwayat publik | 0 | 0 |

## Tonggak
| Tonggak | Isi | Bukti selesai |
|---|---|---|
| M0 | harness evaluasi + soal terbuka 5 peran + mutasi oracle + repo publik bersih | perintah `python -m evals` lulus; repo publik; Codex tidak menemukan BLOCKER |
| M1 | skema JSON (NILAI, SERAH_TERIMA, SOAL_EMAS) + runtime CLI tahap T3–T4 + 4 skill baru | tes skema; catatan jalan contoh |
| M2 | set tersembunyi + baseline dengan/tanpa skill + spike banding CAD (EPIC-002) | laporan skor ber-n dan Wilson; vonis spike |
| M3 | proyek mesin pertama melewati T0–T6 memakai runtime | paket fabrikasi DRAF + tanda tangan manusia |

## Risiko
| Risiko | Dampak | Mitigasi |
|---|---|---|
| Soal emas salah kunci | harness menilai salah | kunci dihitung oracle; oracle dijaga mutasi; hitungan tangan di komentar soal |
| Set tersembunyi bocor | skor palsu tinggi | path di variabel lingkungan; rotasi; penilai di sesi terpisah |
| Klaim alat pihak ketiga | rantai CAD rapuh | soal banding sebelum dipakai |
| Repo publik membawa data proyek | kebocoran | hook isi yang di-stage + tinjauan Codex sebelum terbit + riwayat bersih |
| Lima peran tidak lebih baik dari satu agen | biaya tanpa manfaat | baseline wajib; terima hasil negatif |
