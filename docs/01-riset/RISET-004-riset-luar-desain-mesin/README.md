---
id: RISET-004
jenis: riset
judul: Riset luar desain mesin agentik dan evaluasi
status: aktif
cluster: inti
terkait: [RISET-001, RISET-002, D-001, D-004]
dibuat: 2026-12-13
diubah: 2026-12-14
---

# Riset luar desain mesin agentik dan evaluasi

> Status bukti: dikumpulkan agen peneliti 13 Des 2026 (sekitar 60 panggilan alat), disintesis di sini.
> Penanda: **[B]** halaman/repo dibuka sendiri (`gh api`, PyPI JSON, halaman arXiv); **[C]** hanya hasil cari;
> **[S]** sumber sekunder atau klaim pembuat alat. Makalah 2026 baru dibaca halaman abstraknya, belum PDF penuh.
> Cek silang oleh peninjau independen hanya-baca: lihat bagian "Verifikasi silang".

## Pertanyaan
1. Bagaimana LLM/agen membuat dan dievaluasi untuk CAD (2024–2026), dan metrik apa yang dipakai?
2. Apa yang diketahui tentang desain rekayasa multi-agen berbasis peran, dan bagaimana ia gagal?
3. Benchmark rekayasa apa yang ada, dan bagaimana membangun harness evaluasi skill sendiri?
4. Satuan, persyaratan, dan model sebagai kode: apa yang ringan dan cukup?
5. Pustaka dan data teknik terbuka: mana yang aman dipakai di repo MIT?
6. Runtime, alur kerja, dan bahasa untuk "OS rekayasa agen" yang ringan tapi bisa tumbuh.
7. Sumber manusia mana yang layak dipanen terus?

## Cakupan pencarian
Pernyataan "belum ditemukan" di dokumen ini berarti: tidak muncul dalam pencarian 13 Des 2026 lewat pencarian web, arXiv,
GitHub (`gh api`), dan PyPI, sekitar 60 panggilan alat. Ini bukan tinjauan sistematis, jadi bukan bukti bahwa sesuatu tidak ada.
Pencarian pustaka sabuk/rantai dan bend allowance sengaja dangkal; sumber berbahasa Indonesia belum diriset.

## Sumber (sitasi + tanggal akses 13 Des 2026)
Benchmark dan makalah utama:
- Parametric CAD Bench v3, arXiv 2611.02659 [B] · RealCADBench, arXiv 2609.03773 [B] · CADBench, arXiv 2605.10873 [B]
- CADTestBench/CADTests, arXiv 2605.07807 [B] · CADAgentBench, arXiv 2612.06015 [B] · EngDesign, arXiv 2509.16204 [B]
- SoM-1K (kekuatan bahan), arXiv 2509.21079 [B] · multi-agen mekanika komputasi, arXiv 2604.06788 [B]
- MechAgents, arXiv 2311.08166 [C] · MAST (taksonomi kegagalan multi-agen), arXiv 2503.13657 [C]
- Text2CAD 2409.17106, CAD-Recode 2412.14042, CAD-Coder 2505.19713, Text-to-CadQuery 2505.06507,
  CAD-Assistant 2412.13810, BlenderLLM 2412.14203 [C] · DesignQA 2404.07917, FEABench 2504.06260 [C]
- Jebakan LLM-as-judge: arXiv 2306.05685, 2410.21819, 2410.02736, 2411.15594, 2604.23178 [C]

Alat dan spesifikasi:
- MCP spec 2026-07-28, https://modelcontextprotocol.io/specification/2026-07-28/changelog [B]
- https://github.com/wrong-nebula/sculta · https://github.com/storytold/cadcraft · https://github.com/Pan-Chera/Multi-Agent-CAD [B]
- https://github.com/systems-modeling/sysml-v2-release [B] · DBOS https://docs.dbos.dev/python/programming-guide [B]
- Versi/lisensi paket dari `https://pypi.org/pypi/<nama>/json` dan `gh api repos/<o>/<r>` [B]

## Temuan

### 1. Delapan temuan yang paling mengubah rencana

| # | Temuan | Bukti | Dampak ke MiganMecan |
|---|---|---|---|
| 1 | **"Bisa dijalankan" bukan "benar".** Kode CAD yang jalan sering salah geometri: executability 0,57–0,81 tetapi Solid IoU 0,28–0,54. | RealCADBench [B] | Gerbang tidak boleh berhenti di "skrip sukses". |
| 2 | **Agen menyetel diri ke cek yang terlihat**, lalu gagal di verifier tersembunyi. | CADAgentBench [B] | Evaluasi butuh set **tersembunyi** di luar jangkauan baca agen (D-006). |
| 3 | **Kegagalan senyap (pola yang dilaporkan, belum ada fixture publik)**: boolean `union` dilaporkan menghilangkan massa padahal B-rep `valid=True`. Sumber satu-satunya yang ditemukan adalah ringkasan lanskap alat AI-CAD di [issue publik](https://github.com/luisg0nc/torno/issues/42); klaimnya tidak terlacak ke sumber asal dan belum direproduksi di repo ini. | laporan praktisi [S], tidak terlacak | Cek volume/massa/bounding box terhadap hitungan tangan tetap kontrol yang murah; fixture reproduksi boolean dibuat di EPIC-002 story 6 sebelum klaim ini dipakai sebagai bukti. |
| 4 | **Skor Judge dan Solid IoU mengukur hal berbeda dan bisa berlawanan arah**: dalam satu perbandingan RealCADBench, IoU naik sementara skor Judge turun 6,98 poin. Ini hasil terukur satu perbandingan; tidak membuktikan hakim LLM lemah secara umum. Satu laporan sekunder (CADTests) menyebut kesepakatan dengan manusia 0,938 untuk cek B-rep dan 0,474 untuk metrik model visi [S, belum diverifikasi]. | RealCADBench [B], CADTests [S] | Pilihan desain D-006: hakim utama = tes deterministik (mudah diulang); LLM-judge hanya untuk butir naratif dan bukan bukti geometri. |
| 5 | **Belum ditemukan bukti ablasi** (dalam pencarian ini) bahwa pembagian peran agen memperbaiki desain mesin. | MechAgents [C], 2604.06788 [B], MAST [C] | Lima peran MiganMecan = **hipotesis**; harus diukur dengan baseline tanpa peran. |
| 6 | **Sculta masih muda**: repo dibuat 2 Des 2026, kernel polyhedral, STEP analitik terbatas, semua benchmark dari pembuatnya. | README + `gh api` [B] | Sculta = pratinjau/lint, bukan sumber geometri fabrikasi (D-001 diperbarui). |
| 7 | **Jebakan lisensi** di rantai data teknik: Text2CAD CC BY-NC-SA + gated; OpenSees tidak bebas untuk redistribusi komersial; gearpy GPL-3; steelsnakes GPL-2; anaStruct berselisih (GitHub LGPL-3 vs PyPI GPL-3+). | [B]/[C] | Jangan bundel; panggil sebagai proses terpisah atau tulis sendiri. Skill `lisensi-sebelum-bundel`. |
| 8 | **Koreksi RISET-001**: paket PyPI `PyNite` basi sejak 2018; yang dirawat `PyNiteFEA` 3.3.0 (MIT, 12 Des 2026). | PyPI JSON [B] | RISET-001 diperbaiki. |

### 2. Metrik evaluasi CAD oleh LLM (disatukan)

| Keluarga | Contoh | Pakai di MiganMecan |
|---|---|---|
| Validitas | invalid rate, executability, B-rep valid | wajib, tidak cukup |
| Kemiripan referensi | Chamfer, IoU voksel/solid/permukaan | hanya untuk part berstandar yang punya model acuan |
| Spesifikasi sebagai tes | CADTests: lulus/gagal per spesifikasi | **inti**: satu tes per dimensi/aturan |
| Fungsi lewat simulasi | EngDesign, CADAgentBench (beban tak terlihat) | sementara pakai kalkulator sebagai oracle (FEA ditunda, D-004) |
| Rubrik/LLM-judge | RealCADBench Judge | pelengkap saja |
| Galat dimensi | belum ditemukan metrik baku dalam pencarian ini | **kita definisikan**: \|hasil − target\| / target per parameter, dibanding toleransi |

### 3. Multi-agen rekayasa: pola yang konsisten
1. LLM merencanakan; **alat deterministik menghitung dan memverifikasi** (DUCTILE [C], MechAgents [C], CAD-Coder [C]).
2. Verifikasi oleh pihak yang **bukan pembuat** (Judge terpisah di Multi-Agent-CAD [B]; verifier tersembunyi CADAgentBench [B]).
3. Tanda tangan insinyur manusia di akhir (2604.06788 [B]).
4. Serah terima lewat **objek terstruktur**, bukan ringkasan prosa (praktisi [S], MAST [C]).
5. Belum ditemukan studi yang menguji "dengan vs tanpa pembagian peran" pada desain mesin dalam pencarian ini: **UNKNOWN**.

### 4. Benchmark rekayasa yang ada dan celahnya
QA/gambar/CAD sudah banyak (SoM-1K kekuatan bahan, MechVQA gambar teknik, DesignQA kepatuhan aturan, FEABench, FDM-Bench).
**Belum ditemukan benchmark terbuka yang memeriksa hasil hitung desain (poros, las, transmisi, rangka) terhadap rumus dalam pencarian ini.**
Bila memang kosong, itu celah yang bisa diisi harness MiganMecan.

### 5. Satuan, persyaratan, model sebagai kode
- **Satuan**: pint 0.26.2 (BSD-3, Python ≥ 3.12), unyt 3.2.0, handcalcs 2.2.0 (laporan hitung LaTeX). Kalkulator tetap stdlib (D-003); pint cukup di lapisan uji.
- **SysML v2**: diadopsi OMG Jun 2025, rilis referensi 2026-10 (EPL-2.0) [B]. Terlalu berat untuk skala sekarang; simpan sebagai format ekspor bila diminta.
- **Modelica/FMI**: FMI 3.0.2, OpenModelica aktif [B]. Relevan nanti untuk co-simulasi penggerak/termal, bukan sekarang.
- **Requirements-as-code**: StrictDoc, Doorstop, sphinx-needs [B]. Dokumen berfrontmatter + pemeriksa frontmatter sudah menutup sebagian besar fungsinya; tambahan murah: `parameters.json` divalidasi JSON Schema 2020-12.

### 6. Pustaka dan data teknik (lisensi + perawatan)

| Pustaka | Lisensi | Status | Untuk repo MIT |
|---|---|---|---|
| sectionproperties 3.10.2 | MIT | aktif melambat (push Apr 2026) | ya |
| PyNiteFEA 3.3.0 | MIT | aktif | ya (opsional; FEA ditunda) |
| fluids 1.3.1, ht 1.2.0 | MIT | aktif / melambat | ya |
| handcalcs 2.2.0 | Apache-2.0 | aktif | ya (dokumen) |
| structuralcodes 0.7.3 | Apache-2.0 | aktif | ya (beton) |
| anaStruct 1.7.1 | GPL-3+ (PyPI) vs LGPL-3 (GitHub) | berselisih | hindari bundel |
| OpenSeesPy 3.8 | UC Regents, non-komersial | — | **jangan bundel** |
| gearpy 1.3.1 | GPL-3.0-only | — | jangan bundel |

Kekosongan (belum ditemukan pustaka permisif yang terverifikasi dalam pencarian ini): kapasitas las (AISC 360 Bab J / EN 1993-1-8 / AWS D1.1),
roda gigi ISO 6336 / AGMA 2101, sabuk/rantai, bend allowance pelat, data penampang baja, properti material.
Jalur aman: tulis sendiri, uji terhadap contoh soal bersumber, simpan data kecil bersumber.

### 7. Runtime dan bahasa

| Opsi | Vonis |
|---|---|
| Python 3.13 (batas bawah 3.11 mengikuti build123d/cadquery) + uv + stdlib + pytest/hypothesis | **inti** |
| Python 3.14 free-threaded | jangan dulu: JIT tidak jalan di mode itu, wheel OCP belum terverifikasi |
| Rust + WASM | tidak menulis kernel sendiri; pakai Sculta/CADCraft sebagai **alat eksternal** lewat CLI/MCP |
| DAG gerbang polos (fungsi Python + JSON hasil) | **M0–M1** |
| DBOS (SQLite bawaan, MIT) | M2 bila alur panjang perlu pulih dari crash |
| Temporal / LangGraph | tidak: server eksternal / kerangka kedua |
| MCP | bila menerbitkan server sendiri, target spec 2026-07-28 (stateless, JSON Schema 2020-12); Roots/Sampling/Logging dideprekasi |

**Versi yang dirujuk keputusan (dicek 13 Des 2026):**

| Item | Versi | Lisensi | Tanggal | Sumber dan tingkat bukti |
|---|---|---|---|---|
| build123d | 0.14.0, Python `>=3.11,<3.15` | Apache-2.0 | rilis 4 Des 2026 | PyPI JSON [B] |
| CadQuery | 2.8.0, Python `>=3.11` | Apache-2.0 | belum dicatat | PyPI JSON [B] |
| uv | 0.13.15 | MIT OR Apache-2.0 | 12 Des 2026 | dicek lewat `gh`/PyPI [B]; tautan rilis spesifik tidak dicatat, ulangi cek sebelum dipakai sebagai kunci versi |
| hypothesis | 6.173.2 | MPL-2.0 | 11 Des 2026 | PyPI JSON [B] |
| DBOS (`dbos`) | 3.7.0, SQLite bawaan | MIT | belum dicatat | halaman dokumentasi DBOS [B]; perbandingan dengan Temporal/LangGraph bersumber dari situs DBOS sendiri, jadi berpihak |

### 8. Sumber manusia untuk dipanen terus
Forum Eng-Tips (otomatis diblokir 403: baca manual), FreeCAD forum, issue build123d/CadQuery, MIT OCW (desain mesin presisi,
kekuatan bahan), LibreTexts (CC BY-NC-SA: rujukan soal, jangan salin ke repo MIT), kanal YouTube las dan mekanik.
Aturan: sumber manusia = **petunjuk masalah dan kasus**, bukan sumber angka. Sumber Indonesia (SNI selain PUIL, komunitas lokal) belum diriset.

## Verifikasi silang
Tanggal 13 Des 2026, oleh peninjau independen hanya-baca (bukan penulis dokumen ini), terhadap tautan primer.
Lima fakta, semuanya **TERKONFIRMASI**:

| # | Fakta | Tautan primer |
|---|---|---|
| 1 | Spec MCP 2026-07-28: stateless, JSON Schema 2020-12 di skema alat, Roots/Sampling/Logging dideprekasi | https://modelcontextprotocol.io/specification/2026-07-28/changelog |
| 2 | PyNiteFEA 3.3.0, lisensi MIT, diunggah 12 Des 2026 | https://pypi.org/pypi/PyNiteFEA/3.3.0/json |
| 3 | `wrong-nebula/sculta` dibuat 2 Des 2026, lisensi GPL-3.0 | https://api.github.com/repos/wrong-nebula/sculta |
| 4 | RealCADBench: executability 0,565-0,812 dan Solid IoU 0,2841-0,5379 | https://arxiv.org/abs/2609.03773 |
| 5 | CADAgentBench: verifier terisolasi dengan beban yang tidak terlihat; overfit ke cek dalam loop | https://arxiv.org/abs/2612.06015 |

Batas: lima fakta ini bukan seluruh dokumen. Temuan 3 (boolean menghilangkan massa) tidak termasuk dan tetap berlabel
"pola yang dilaporkan"; klaim sekunder lain (mis. CADTests) belum diverifikasi.

## Vonis terhadap keputusan yang sudah dikunci

| Keputusan | Vonis | Alasan |
|---|---|---|
| D-001 build123d + ezdxf | CONFIRMS aktif; **UNKNOWN** keunggulan | belum ditemukan benchmark independen build123d vs CadQuery vs FreeCAD API dalam pencarian ini → spike banding (EPIC-002) |
| D-001 Sculta + CADCraft | CONFIRMS **dengan syarat** | Sculta pratinjau/lint; CADCraft DXF tahap awal, entitas yang belum dimodelkan bisa hilang saat simpan |
| D-002 tangga status | TIDAK DIUJI riset ini (pilihan desain) | riset ini tidak menguji kelima status; temuan 1 hanya mendukung bahwa "skrip jalan" tidak cukup sebagai bukti benar |
| D-003 kalkulator stdlib | CONFIRMS | kekosongan pustaka permisif + jebakan lisensi |
| D-004 FEA/DEM ditunda | CONFIRMS | bila dibuka: PyNiteFEA + sectionproperties sebelum OpenSees |
| Gerbang = daftar cek yang dibaca agen | **CONTRADICTS** | perlu set tersembunyi + verifier terpisah (D-006) |
| Lima peran | **UNKNOWN** | perlu baseline tanpa peran |

## ADA / TIDAK ADA · NYATA / STUB
| Hal | Status |
|---|---|
| Benchmark terbuka hitung-desain mesin | belum ditemukan dalam pencarian ini (kemungkinan celah) |
| Pustaka permisif las/roda gigi/bend allowance | belum ditemukan yang terverifikasi dalam pencarian ini |
| Kerangka eval siap pakai (Inspect AI MIT, Harbor Apache-2.0, promptfoo MIT) | ADA, aktif; belum dipakai |
| Bukti ablasi peran agen untuk desain mesin | belum ditemukan dalam pencarian ini |

## Belum diuji
- Semua usulan di bawah belum dijalankan sebagai satu rangkaian.
- PDF penuh makalah 2026; lisensi dataset DeepCAD/Fusion360/ABC; kecocokan SysML v2 skala kecil.
- Pertanyaan hukum (menyalin tabel standar; memanggil Sculta GPL-3 sebagai proses) butuh nasihat hukum, bukan riset web.

## Implikasi untuk proyek (adopsi pola, bukan dependency mentah; cek lisensi)
1. **D-005** tumpukan runtime: Python 3.13 + uv + stdlib + pytest/hypothesis + JSON Schema; DAG gerbang; DBOS ditunda ke M2; alat Rust lewat CLI/MCP.
2. **D-006** evaluasi: hakim deterministik, set terbuka + set tersembunyi, cek metamorfik, mutasi masukan, baseline tanpa skill.
3. **ARS-001** kerangka kerja MiganMecan, **ARS-002** model data, **PRD-001** produk.
4. Skill baru: `cek-geometri-vs-hitung`, `serah-terima-terstruktur`, `soal-emas-dan-metamorfik`, `lisensi-sebelum-bundel`.
5. Antrean kalkulator: las (kapasitas), transmisi (sabuk/rantai/roda gigi), bend allowance, suaian ISO 286 — semua ditulis sendiri dengan contoh soal bersumber.
