---
id: D-001
jenis: keputusan
judul: Tumpukan alat CAD dan hitung
status: aktif
cluster: cad-dan-simulasi
terkait: [RISET-001, RISET-002, ARS-000]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# Tumpukan alat CAD dan hitung

**Status: DIKUNCI** oleh pemilik repo (Fahmi Ghani), 13 Des 2026. Pemilik juga mengonfirmasi bahwa alat yang dimaksud adalah Sculta dan CADCraft.

## Konteks
Pemilik repo akan memakai SketchUp, Sculta, alat CAD, CADCraft, dan alat lain, dan membutuhkan gambar kerja yang andal.
Riset pembanding (RISET-001, cek `gh api` 13 Des 2026) menunjukkan: alat visual (SketchUp) tidak cukup untuk gambar kerja
terukur; perlu satu sumber geometri yang bisa diuji mesin, lalu lembar gambar yang dibangkitkan dari sumber itu.

## Keputusan
| Lapis | Pilihan inti | Lisensi | Peran |
|---|---|---|---|
| Geometri 3D | build123d (cadangan: CadQuery) | Apache-2.0 | sumber geometri, ekspor STEP |
| Lembar gambar kerja | ezdxf + pustaka blok sendiri (simbol las, GD&T, kolom judul, BOM) | MIT | DXF → PDF |
| Pembanding | FreeCAD TechDraw / FEM | LGPL | cek silang, bukan sumber |
| Visual pemilik | SketchUp lewat Ruby API (lokal) | komersial | tampilan, bukan sumber angka |
| Hitung | `src/miganmecan` (stdlib, salinan publik; rumah tujuan D-003); pint, sympy, scipy, fluids hanya bila terbukti perlu | MIT / BSD | kalkulator teruji |
| Dinamika | PyChrono; Rapier lewat MiganPlay untuk tampilan | BSD-3 / Apache-2.0 | simulasi L2 |
| DEM/FEA | **ditunda (D-004)**; kandidat bila dibuka: PyNiteFEA dan sectionproperties (MIT), CalculiX dan MercuryDPM sebagai proses terpisah | MIT / GPL / BSD | simulasi L3 |
| Pemodel 3D agen (mirip SketchUp) | [Sculta](https://github.com/wrong-nebula/sculta): mesin B-rep Rust 1,2 MB, CLI + server MCP | GPL-3.0 | dijalankan sebagai proses/MCP terpisah, tidak ditautkan ke kode inti |
| Drafting 2D/3D | [CADCraft](https://github.com/storytold/cadcraft): CAD Rust (layer, dimensi, hatch, blok, DXF), MCP, desktop + WebAssembly | MIT OR Apache-2.0 | penampil/penyunting DXF gambar kerja; status tahap awal |

Tidak ada layanan CAD awan (Zoo, Onshape) di inti: data mesin tetap lokal.

## Alasan (angka/bukti)
- build123d: 4092 bintang, Apache-2.0, aktif (cek 13 Des 2026); API Python murni, cocok untuk uji otomatis dan MCP.
- ezdxf: MIT, aktif; DXF dibaca semua CAD 2D dan bengkel laser/plasma.
- GPL dijauhkan dari kode inti supaya repo tetap MIT; alat GPL dijalankan sebagai proses/aplikasi terpisah.
- Sculta (22 454 bintang, GPL-3.0) dan CADCraft (8 990 bintang, MIT/Apache, "early development"): dikonfirmasi pemilik 13 Des 2026; data `gh api` 13 Des 2026. Keduanya bisa dikendalikan agen lewat MCP.

## Konsekuensi / batas
- Perlu pustaka blok simbol sendiri (las ISO 2553/AWS A2.4, GD&T, kekasaran) karena ezdxf tidak membawanya.
- Gambar dari rantai ini tetap DRAF sampai review manusia (skill `gambar-kerja-terukur`).
- Konektor Trimble SketchUp (MCP) belum diuji; tidak bisa menyunting .skp yang sudah ada.

- **Pembaruan 13 Des (RISET-002):** Migan3D sudah punya jalur STEP AP242 teruji (`cad.mjs`, OpenCascade lewat brepjs,
  7/7 tes lulus). Spike pertama membuat satu part lewat dua jalur (build123d dan Migan3D) lalu membandingkan volume,
  kotak batas, dan STEP yang dibaca ulang. Pemenang jadi sumber geometri; yang lain pembanding.

## Cara membatalkan
Ganti baris tabel di dokumen ini dengan keputusan baru (`supersedes`), perbarui skill `cad-dari-parameter`.
Belum ada kode CAD yang bergantung pada pilihan ini, jadi pembatalan sekarang tanpa biaya.
