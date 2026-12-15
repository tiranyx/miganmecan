---
id: ARS-001
jenis: arsitektur
judul: Kerangka kerja dan runtime MiganMecan
status: aktif
cluster: inti
terkait: [ARS-000, D-005, D-006]
dibuat: 2026-12-13
diubah: 2026-12-13
---
# Kerangka kerja dan runtime MiganMecan

> Melengkapi ARS-000 (gambaran besar). Dokumen ini menjawab: bagaimana metode, skill, kalkulator, alat CAD,
> agen, dan evaluasi dijalankan sebagai satu sistem yang terukur dan bisa tumbuh. Tumpukan: D-005. Evaluasi: D-006.
> Model data: ARS-002. Status: rancangan; bagian yang sudah jalan ditandai **NYATA**, sisanya **RENCANA**.

## Prinsip
1. **Agen merencanakan, kode menghitung, penilai lain memeriksa.** LLM tidak pernah menjadi oracle angka.
2. **Satu sumber parameter per proyek.** Semua artefak membaca `parameters.json` dan menyimpan hash revisinya.
3. **Status angka hanya naik lewat bukti** (D-002). Render, animasi, dan ringkasan prosa tidak menaikkan status.
4. **Serah terima = objek terstruktur**, divalidasi skema; prosa hanya penjelas.
5. **Data proyek tidak pernah di repo ini.** Runtime menunjuk workspace proyek lewat path; repo hanya membawa cara kerja.
6. **Setiap lapis bisa diganti sendiri** tanpa mengubah lapis lain (fungsi murni + skema JSON di antara lapis).

## Tujuh lapis

```mermaid
flowchart TB
  subgraph L6[6. Evaluasi]
    E1[soal emas terbuka] --- E2[soal tersembunyi] --- E3[metamorfik + mutasi] --- E4[papan skor per skill/model]
  end
  subgraph L5[5. Agen]
    A1[5 kartu peran] --- A2[verifikator independen] --- A3[skill]
  end
  subgraph L4[4. Runtime gerbang]
    R1[DAG tahap desain] --- R2[catatan jalan JSONL ber-hash] --- R3[CLI / MCP]
  end
  subgraph L3[3. Adaptor alat]
    T1[build123d / ezdxf] --- T2[jembatan STEP Migan3D] --- T3[Sculta / CADCraft proses] --- T4[SketchUp Ruby / Blender]
  end
  subgraph L2[2. Kalkulator oracle]
    K1[src/miganmecan → miganpy.machine]
  end
  subgraph L1[1. Data proyek]
    D1[parameters.json + skema] --- D2[artefak + hash] --- D3[data uji fisik]
  end
  L6 --> L5 --> L4 --> L3 --> L1
  L4 --> L2
  L6 --> L2
```

| Lapis | Isi | Status |
|---|---|---|
| 1. Data proyek | `parameters.json` bertanda status/satuan/sumber, artefak ber-hash, data uji fisik; di workspace proyek (privat) | pola dipelajari dari paket konsep (RISET-003); skema umum **RENCANA** (ARS-002); belum ada implementasi di repo ini |
| 2. Kalkulator oracle | fungsi stdlib bertes hitungan tangan + uji mutasi | **NYATA**: tes di `tests/unit/`; uji mutasi bisa diulang dengan `python -B tests/mutasi_kalkulator.py` |
| 3. Adaptor alat | satu antarmuka: `buat(parameter) → artefak + ukuran terukur (volume, massa, bbox, jumlah solid)` | **RENCANA** (EPIC-002) |
| 4. Runtime gerbang | tahap desain sebagai DAG; tiap tahap punya cek deterministik; hasil dicatat append-only | **RENCANA**; M0 = CLI evaluasi (EPIC-001) |
| 5. Agen | kartu peran + skill + verifikator yang bukan pembuat | kartu + skill **NYATA** (draf); verifikator **RENCANA** |
| 6. Evaluasi | harness D-006 | CLI penilaian soal terbuka **NYATA** (lihat "Evaluasi"); tahap desain, skema JSON, dan baseline **RENCANA** (EPIC-001) |
| 7. Antarmuka | CLI dulu, server MCP spec 2026-07-28 kemudian, tampilan 3D lewat MiganPlay/Migan3D | **RENCANA** |

## Runtime gerbang (lapis 4)

### Tahap dan gerbang
| Tahap | Masukan | Keluaran | Cek deterministik minimum | Penilai |
|---|---|---|---|---|
| T0 Kebutuhan | permintaan pemilik | URS: kapasitas, produk, ruang, daya, higienis | tiap butir bersatuan + berstatus `target` | pemilik |
| T1 Spesifikasi | URS | spesifikasi + asumsi | tidak ada angka tanpa status/sumber | verifikator |
| T2 Konsep | spesifikasi | ≥ 2 alternatif + matriks pilih | bobot dan skor tertulis | verifikator |
| T3 Screening | konsep terpilih | hitungan kalkulator | semua hitungan lewat oracle; status turunan benar | harness |
| T4 Arsitektur | hitungan | modul, antarmuka, `parameters.json` revisi | skema valid; satu sumber | harness |
| T5 CAD | parameter | model 3D + STEP | volume/massa/bbox cocok hitungan dalam toleransi; dimensi tertelusur ke parameter | harness + manusia |
| T6 Paket fabrikasi | CAD | gambar kerja DXF/PDF, BOM, WPS, panel | daftar cek per fungsi lengkap atau beralasan; lembar berstatus DRAF | 5 peran + manusia |
| T7 Prototipe | paket | data uji fisik | data ukur + alat ukur + kalibrasi alat | manusia |

Gerbang naik skala G0–G6 (skill `gerbang-naik-skala`) berlaku di T7 ke atas.

### Catatan jalan
Setiap eksekusi tahap menulis satu baris JSON ke `runs.jsonl` di workspace proyek:
`{tahap, revisi_parameter_hash, masukan[], keluaran[] (path + sha256), versi_alat, versi_kode, cek[] (nama, lulus, nilai, batas), penilai, waktu}`.

**Identitas eksekusi** = hash(masukan) + versi alat + versi kode/skill. Hash masukan saja tidak cukup: versi alat atau
kode yang berubah menghasilkan keluaran lain dari masukan yang sama. Jalan ulang dengan identitas yang sama boleh dilewati
(idempoten) hanya bila **sebelum dipakai ulang**: (1) berkas keluaran masih ada di path yang tercatat, dan (2) sha256 berkas
itu sama dengan yang tertulis di catatan jalan. Bila salah satu gagal, tahap dijalankan ulang dan ditulis sebagai baris baru
(catatan lama tidak diubah). Belum ada implementasi; ini aturan yang harus dipenuhi runtime M0-M1.

**Migrasi ke DBOS (M2)** bukan sekadar mengganti penulis `runs.jsonl`. Syaratnya: tiap tahap T0-T7 menjadi **satu langkah
yang idempoten** (batas titik simpan = batas tahap); efek samping (menulis berkas, memanggil alat CAD, menulis catatan)
hanya terjadi di dalam langkah, tidak di antara langkah; masukan langkah diambil dari titik simpan sebelumnya, bukan dari
keadaan memori. Panduan: https://docs.dbos.dev/python/programming-guide .

### Alur satu jalan

```mermaid
sequenceDiagram
  participant P as Agen peran
  participant R as Runtime
  participant K as Kalkulator
  participant A as Adaptor CAD
  participant V as Verifikator
  P->>R: serah terima (JSON, skema valid)
  R->>K: hitung (masukan Nilai)
  K-->>R: keluaran Nilai + status turunan
  R->>A: buat(parameter revisi X)
  A-->>R: artefak + ukuran terukur
  R->>R: cek: ukuran vs hitungan, status, sumber
  R->>V: paket + hasil cek
  V-->>R: lulus / gagal + alasan (bukan pembuat)
  R-->>P: catatan jalan (append-only)
```

## Agen (lapis 5)
- Lima kartu peran di `.claude/agents/mecan-*.md` (model sonnet); verifikator dan vonis keselamatan memakai model kuat.
- **Serah terima** antarperan memakai objek `SerahTerima` (ARS-002): artefak, nilai bertanda, pertanyaan terbuka, risiko.
- **Larangan**: peran tidak menilai keluarannya sendiri; agen tidak membaca set tersembunyi; tidak ada gambar kerja final tanpa tanda tangan manusia.
- Lima peran = hipotesis (RISET-004): dibandingkan dengan agen tunggal di EPIC-001.

## Evaluasi (lapis 6)
Lihat D-006 dan EPIC-001. Ringkas: soal JSON → jawaban JSON → penilai kode → laporan skor + n + selang Wilson.

**Sudah ada (NYATA):** CLI penilaian soal terbuka di `evals/`.
- `python -B -m evals periksa`: memeriksa harness sendiri (oracle vs hitungan tangan, relasi metamorfik, penilai menolak jawaban rusak, minimal 3 soal terbuka per peran).
- `python -B -m evals nilai <jawaban.json> --model X [--tanpa-skill]`: menilai jawaban agen dan melaporkan n per set (terbuka/tersembunyi) dengan selang Wilson.
- Bila `MECAN_SET_TERSEMBUNYI` menunjuk folder yang tidak ada atau kosong, CLI gagal (bukan diam-diam hanya memakai set terbuka).
- Berkas jawaban dengan `soal_id` ganda ditolak; angka tidak hingga (NaN, inf) ditolak.

**Masih RENCANA:** tahap desain T0-T7 sebagai runtime, skema JSON 2020-12 di `schemas/`, dan baseline dengan vs tanpa skill (EPIC-001 story 2-5).

## Antarmuka (lapis 7)
1. **CLI**: yang ada hari ini `python -B -m evals periksa` / `python -B -m evals nilai <jawaban.json> --model X`; **rencana** `python -m miganmecan jalan <tahap> --proyek <path>`.
2. **MCP** (spec 2026-07-28, stateless): alat `hitung_*` dari kalkulator, `cek_gerbang`, `nilai_jawaban`. Tanpa Roots/Sampling/Logging.
3. **Tampilan**: model dan animasi lewat MiganPlay/Migan3D; selalu berlabel tingkat simulasi (skill `tingkat-simulasi-mesin`).

## Bagaimana sistem ini tumbuh
| Tambah | Caranya | Yang tidak berubah |
|---|---|---|
| Rumus baru | tes merah → fungsi stdlib → mutasi → soal emas | runtime, skill lain |
| Alat CAD baru | adaptor baru dengan antarmuka yang sama + soal banding | kalkulator, evaluasi |
| Peran baru (mis. struktur/sipil) | kartu peran + skill + soal per peran | runtime |
| Durabilitas | pindah ke DBOS dengan tiap tahap = satu langkah idempoten (lihat "Catatan jalan"), bukan hanya ganti penulis `runs.jsonl` | isi tahap, cek |
| Pintu baru (MCP, GUI) | bungkus fungsi yang sama | inti |

## Risiko
| Risiko | Mitigasi |
|---|---|
| Harness selalu lulus (cek salah) | mutasi oracle wajib gagal (D-006 butir 3) |
| Set tersembunyi bocor ke konteks agen | path hanya di variabel lingkungan penilai; rotasi; isolasi penuh butuh sesi terpisah |
| Klaim alat pihak ketiga (Sculta, AI-CAD) tidak terbukti | hanya dipakai setelah lulus soal banding EPIC-002 |
| Data proyek bocor ke repo publik | hook `cek-bocor` (isi yang di-stage) + daftar kata lokal + tinjauan sebelum terbit |
