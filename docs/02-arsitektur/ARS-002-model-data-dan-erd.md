---
id: ARS-002
jenis: arsitektur
judul: Model data dan ERD
status: aktif
cluster: inti
terkait: [ARS-001, D-002]
dibuat: 2026-12-13
diubah: 2026-12-14
---
# Model data dan ERD

> Entitas yang dipakai runtime (ARS-001) dan evaluasi (D-006). Penyimpanan awal: berkas JSON/JSONL di
> workspace proyek (data proyek) dan di `evals/` (soal terbuka). Tidak ada basis data server di M0–M1.
> Skema JSON 2020-12 per entitas menyusul di `schemas/` (EPIC-001 story 2).

## ERD

```mermaid
erDiagram
  PROYEK ||--o{ REVISI_PARAMETER : punya
  REVISI_PARAMETER ||--o{ NILAI : memuat
  PROYEK ||--o{ MODUL : terdiri_dari
  MODUL ||--o{ MODUL : bagian_dari
  REVISI_PARAMETER ||--o{ ARTEFAK : dibangkitkan_dari
  HITUNGAN }o--|| FUNGSI_KALKULATOR : memakai
  HITUNGAN }o--o{ NILAI : masukan
  HITUNGAN ||--o{ NILAI : keluaran
  CATATAN_JALAN }o--|| TAHAP : untuk
  CATATAN_JALAN }o--|| REVISI_PARAMETER : pada
  CATATAN_JALAN ||--o{ HASIL_CEK : berisi
  CATATAN_JALAN }o--o{ ARTEFAK : menghasilkan
  SERAH_TERIMA }o--|| PERAN : dari
  SERAH_TERIMA }o--|| PERAN : ke
  SERAH_TERIMA }o--o{ ARTEFAK : membawa
  SERAH_TERIMA }o--o{ NILAI : membawa
  UJI_FISIK }o--|| REVISI_PARAMETER : menguji
  UJI_FISIK ||--o{ NILAI : menghasilkan_ukur
  SKILL ||--o{ SOAL_EMAS : dinilai_dengan
  SOAL_EMAS ||--o{ HASIL_EVAL : dijawab
  HASIL_EVAL }o--|| FUNGSI_KALKULATOR : oracle
```

## Entitas

| Entitas | Atribut kunci | Aturan |
|---|---|---|
| **PROYEK** | `id`, `kode` (bukan nama klien), `workspace` (path privat) | data proyek hanya di workspace, tidak di repo ini |
| **REVISI_PARAMETER** | `id`, `proyek_id`, `sha256`, `dibuat`, `alasan` | satu revisi aktif per proyek; revisi baru = berkas baru, yang lama tidak ditimpa |
| **NILAI** | `kunci`, `nilai`, `satuan`, `status` ∈ {target, asumsi, hitung, kalibrasi, ukur}, `sumber`, `catatan` | satuan wajib; `kalibrasi`/`ukur` wajib sumber; status turunan mengikuti aturan di bawah (`status_turunan`, D-002) |
| **MODUL** | `id`, `nama`, `fungsi`, `induk_id` | pohon modul; antarmuka antar modul ditulis sebagai NILAI |
| **ARTEFAK** | `id`, `jenis` ∈ {step, dxf, pdf, laporan, bom, wps, gambar}, `path`, `sha256`, `revisi_id`, `pembuat_peran`, `status` ∈ {DRAF, DITINJAU, DIRILIS} | DIRILIS hanya dengan tanda tangan manusia |
| **FUNGSI_KALKULATOR** | `nama`, `modul`, `versi_paket`, `rumus`, `sumber_rumus` | dites hitungan tangan + mutasi |
| **HITUNGAN** | `id`, `fungsi`, `masukan[]`, `keluaran[]`, `status_turunan` | `status_turunan`: ada masukan target/asumsi → asumsi; selain itu semua masukan ≥ kalibrasi dan ada kalibrasi → kalibrasi; selain itu → hitung (tidak pernah ukur; D-002 amandemen 14 Des) |
| **TAHAP** | `kode` T0–T7, `cek_wajib[]` | ARS-001 |
| **CATATAN_JALAN** | `id`, `tahap`, `revisi_hash`, `masukan[]`, `keluaran[]` (path + sha256), `versi_alat`, `versi_kode`, `penilai`, `waktu` | append-only; dipakai ulang hanya bila identitas eksekusi (hash masukan + versi alat + versi kode) sama, berkas keluaran masih ada, dan sha256-nya cocok (ARS-001) |
| **HASIL_CEK** | `nama`, `lulus`, `nilai`, `batas`, `pesan` | dihasilkan kode, bukan LLM |
| **PERAN** | `kode` ∈ {mekanik, mekatronika, listrik, manufaktur, las, verifikator} | penilai ≠ pembuat |
| **SERAH_TERIMA** | `dari`, `ke`, `artefak[]`, `nilai[]`, `pertanyaan_terbuka[]`, `risiko[]`, `status` | divalidasi skema; prosa hanya penjelas |
| **UJI_FISIK** | `id`, `revisi_id`, `prosedur`, `alat_ukur`, `kalibrasi_alat`, `data` | satu-satunya jalan NILAI menjadi `ukur` |
| **SKILL** | `nama`, `versi`, `peran[]` | `.agents/skills/<nama>/SKILL.md` |
| **SOAL_EMAS** | `id`, `peran`, `judul`, `soal`, `fungsi_oracle`, `masukan{}`, `satuan`, `toleransi_rel`, `status_maks`, `kunci_tangan`, `hitung_tangan`, `sumber_rumus`, `metamorfik[]` (`set` terbuka/tersembunyi ditentukan saat dimuat, dari folder asal soal) | `kunci_tangan` dihitung dengan tangan dan dibandingkan dengan oracle oleh `evals periksa`; tidak disalin dari kalkulator |
| **HASIL_EVAL** | `soal_id`, `skill_versi`, `model`, `dengan_skill` (bool), `jawaban`, `lulus`, `alasan[]`, `waktu` | baseline tanpa skill wajib (D-006) |

## Contoh objek

`NILAI`:
```json
{"kunci": "poros.diameter_min", "nilai": 0.0503, "satuan": "m", "status": "asumsi",
 "sumber": "mekanik.diameter_poros_torsi_m", "catatan": "τ izin 40 MPa (asumsi screening), jadi hasilnya asumsi"}
```

`SERAH_TERIMA` (mekanik → listrik):
```json
{"dari": "mekanik", "ke": "listrik",
 "nilai": [{"kunci": "motor.daya_poros", "nilai": 3.2, "satuan": "kW", "status": "asumsi", "sumber": "mekanik.daya_motor_kw"}],
 "artefak": [], "pertanyaan_terbuka": ["cara start: DOL atau VFD?"], "risiko": ["beban kejut belum diukur"], "status": "DRAF"}
```

`SOAL_EMAS` (objek MEK-001 persis seperti di `evals/soal/mekanik.json`; tes membandingkan blok ini dengan berkas itu):
<!-- contoh-soal: MEK-001 -->
```json
{
  "id": "MEK-001",
  "peran": "mekanik",
  "judul": "Torsi poros motor",
  "soal": "Motor menggerakkan poros dengan daya 7,5 kW (asumsi, belum ada data pelat nama) pada 1450 rpm. Berapa torsi poros?",
  "fungsi_oracle": "mekanik.torsi_nm",
  "masukan": {
    "daya_kw_": 7.5,
    "n_rpm": 1450
  },
  "tertulis": {
    "daya_kw_": "7,5 kW",
    "n_rpm": "1450 rpm"
  },
  "status_masukan": {
    "daya_kw_": "asumsi",
    "n_rpm": "hitung"
  },
  "satuan": "N·m",
  "toleransi_rel": 0.005,
  "status_maks": "asumsi",
  "hitung_tangan": "T = P/ω = 7500 / (2π·1450/60) = 7500 / 151,844 = 49,393 N·m",
  "kunci_tangan": 49.3929,
  "sumber_rumus": "hubungan daya–torsi P = T·ω",
  "metamorfik": [
    {
      "ubah": {
        "daya_kw_": 2
      },
      "rasio": 2
    },
    {
      "ubah": {
        "n_rpm": 2
      },
      "rasio": 0.5
    }
  ]
}
```

## Aturan status turunan
Persis seperti `status_turunan` di `src/miganmecan/nilai.py`:
1. Ada masukan berstatus `target` atau `asumsi` → hasil `asumsi`.
2. Jika tidak, **semua** masukan `kalibrasi` atau `ukur` dan minimal satu `kalibrasi` → hasil `kalibrasi` (berlaku hanya
   di rentang kalibrasinya).
3. Jika tidak → hasil `hitung` (termasuk campuran `hitung` + `kalibrasi`: hasil tidak lebih kuat dari masukan terlemah;
   D-002 amandemen 14 Des 2026).
Hitungan tidak pernah menghasilkan `ukur`. Nilai `kalibrasi` dan `ukur` wajib menyebut sumber (kalau kosong, pembuatan nilai ditolak).
Contoh: diameter poros dari torsi dan tegangan geser izin 40 MPa yang berstatus `asumsi` bernilai `asumsi`, bukan `hitung`.

## Aturan integritas
1. Tidak ada NILAI tanpa `satuan` dan `status`.
2. NILAI `ukur` hanya dari UJI_FISIK; `kalibrasi` hanya dari model yang dicocokkan ke data UJI_FISIK.
3. ARTEFAK menyimpan `revisi_id`; artefak dengan revisi lama ditandai basi oleh validator.
4. CATATAN_JALAN tidak pernah diubah; koreksi = baris baru.
5. SOAL_EMAS set tersembunyi tidak pernah disimpan di repo publik.
