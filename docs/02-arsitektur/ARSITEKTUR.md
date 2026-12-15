---
id: ARS-000
jenis: arsitektur
judul: Arsitektur MiganMecan (gambaran besar)
status: draft
cluster: inti
terkait: [NORTH-STAR]
dibuat: 2026-12-13
diubah: 2026-12-14
---

# Arsitektur MiganMecan — gambaran besar

## Tujuan komponen

MiganMecan mengubah kebutuhan pabrik menjadi paket fabrikasi yang bisa dikerjakan bengkel,
lewat lima peran agen yang saling memeriksa. Repo ini menyimpan **cara kerja** (metode, skill,
kartu peran, kalkulator teruji, gerbang), bukan data proyek rahasia.

## Lapisan

| Lapisan | Isi | Lokasi |
|---|---|---|
| 1. Pengetahuan | riset, standar (nama + cakupan), rumus bersumber | `docs/01-riset/` |
| 2. Metode | alur desain, rantai bukti, status angka, gerbang | `docs/06-fungsi/`, `docs/07-keputusan/` |
| 3. Kartu peran | tugas, masukan, keluaran, daftar cek, serah terima per peran | `.claude/agents/mecan-<peran>.md` |
| 4. Skill | prosedur yang bisa diulang agen mana pun | `.agents/skills/<nama>/SKILL.md` |
| 5. Kalkulator | fungsi teknik murni Python + tes dari contoh soal bersumber | `src/miganmecan/` (salinan publik, tes di `tests/unit/`); rumah tujuan: `miganpy.machine` di MiganPy (monorepo Migan, belum publik; D-003) |
| 6. Jembatan alat | CAD kode, SketchUp, Blender, DXF/STEP; memakai jembatan Migan3D | `docs/02-arsitektur/` + skill |
| 7. Gerbang | daftar cek di tiap skill (dibaca agen) + CLI penilaian soal terbuka yang sudah ada: `python -B -m evals periksa` dan `python -B -m evals nilai <jawaban.json> --model X [--tanpa-skill]`. Tahap desain sebagai runtime, skema JSON, dan baseline masih **rencana** (ARS-001, EPIC-001) | `evals/` (soal terbuka di `evals/soal/`) |

## Alur desain (satu mesin)

```mermaid
flowchart TD
  K[Kebutuhan pabrik<br/>URS: kapasitas, produk, ruang, daya, higienis] --> S[Spesifikasi teknis<br/>target + asumsi bertanda]
  S --> KO[Konsep & morfologi<br/>alternatif + matriks pilih]
  KO --> H[Hitungan screening<br/>kalkulator teruji]
  H --> A[Arsitektur mesin<br/>modul, antarmuka, parameter.json]
  A --> C[CAD parametrik<br/>3D + assembly]
  C --> AN[Analisis<br/>hitungan tertutup, kinematik; FEA/DEM ditunda, D-004]
  AN --> GK[Paket fabrikasi<br/>gambar kerja, BOM, WPS, cut list, panel]
  GK --> R{Review gerbang<br/>mekanik · listrik · otomasi · DFM · las · keselamatan}
  R -- gagal --> A
  R -- lulus + tanda tangan manusia --> P[Prototipe & uji fisik]
  P --> V{Hasil ukur sesuai target?}
  V -- tidak --> A
  V -- ya --> ST[Standardisasi + temuan balik ke skill]
```

Tiap panah membawa **status angka** (target · asumsi · hitung teruji · kalibrasi · ukur). Status hanya naik
lewat bukti; animasi dan render tidak pernah menaikkan status.

## Peran dan serah terima

| Peran | Menerima | Menyerahkan | Gerbang utama |
|---|---|---|---|
| Mechanical / Design | spesifikasi, parameter | model, hitungan rangka/poros/bantalan/transmisi, gambar kerja | faktor keamanan tertulis, dimensi tertelusur ke parameter |
| Mechatronics / Automation | urutan proses, mode operasi | daftar I/O, logika kontrol, sensor, interlock | tiap bahaya punya fungsi keselamatan atau alasan |
| Electrical | daftar beban, daftar I/O | single-line, daftar motor/VFD, ukuran kabel/proteksi, tata panel | arus, proteksi, dan grounding terhitung |
| Manufacturing / Industrial | model + gambar | rute proses, cut list, BOM, waktu siklus, biaya, tata letak | semua part bisa dibuat dengan alat yang tersedia |
| Welder / Fabricator | gambar rangka | detail sambungan, simbol las, WPS ringkas, urutan las, inspeksi | ukuran las terhitung, akses las ada, distorsi diantisipasi |

## Antarmuka

- **Masukan proyek**: `parameters.json` milik proyek (satu sumber angka) + register keputusan.
- **Keluaran**: berkas di workspace proyek (bukan di repo ini): model, DXF/PDF, BOM CSV, laporan hitung.
- **Alat**: MCP SketchUp / Blender (jembatan Migan3D), skrip CAD kode, kalkulator Python.

## Bagi pengetahuan (keluar)

| Tujuan | Apa yang dikirim | Cara |
|---|---|---|
| Catatan pengetahuan pemilik (opsional, hanya di lingkungan pemilik) | keputusan, temuan, kegagalan, koreksi | lihat `AGENTS.local.md` bila ada; di luar itu cukup dokumen repo + CHANGELOG |
| MiganPy / MiganLib (monorepo Migan, subpaket `miganpy.machine`; internal ekosistem, belum publik) | kalkulator yang sudah lulus tes | kontrak + PR, setelah spike terbukti (lihat `eksperimen/README.md`) |
| Migan3D | aset CAD/3D terukur, pola gambar kerja, jembatan SketchUp/STEP | brief ke sesi Migan3D + skill bersama |
| MiganPlay | model fisika/kinematik mesin untuk playground interaktif | spek adegan + parameter, bukan kode rahasia |
| Katalog skill dan artikel literasi pemilik (opsional, hanya di lingkungan pemilik) | skill yang sudah dipakai ≥ 1 proyek; artikel literasi publik | dari katalog/sesi pemilik, bukan dari repo ini |

Detail aturan dan sumbernya: lihat riset ekosistem (RISET-002).

## Data & penyimpanan

- Repo ini: publik (MIT) setelah diperiksa; tanpa data proyek rahasia.
- Data proyek: di workspace proyek masing-masing (folder privat di luar repo ini), ≥ 2 salinan di mesin berbeda.

## Kegagalan & pemulihan

| Gagal | Pencegahan |
|---|---|
| Angka asumsi naik jadi "hasil" | status wajib di tiap angka; gerbang menolak angka tanpa status |
| Dimensi ditebak dari render | gambar kerja hanya dari parameter + kalkulator; render = orientasi |
| Jembatan SketchUp/Blender rusak | ekspor ulang dari parameter; model CAD kode sebagai sumber |
| Data rahasia bocor ke repo publik | `.githooks` + daftar kata terlarang + review sebelum push |
