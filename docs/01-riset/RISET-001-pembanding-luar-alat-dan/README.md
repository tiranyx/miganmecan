---
id: RISET-001
jenis: riset
judul: Pembanding luar alat dan skill desain mesin
status: aktif
cluster: inti
terkait: [NORTH-STAR, ARS-000]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# Pembanding luar alat dan skill desain mesin

## Pertanyaan

1. Skill, prompt, atau server MCP terbuka apa yang sudah membuat agen bekerja seperti insinyur mesin?
2. Rantai alat CAD berbasis kode mana yang bisa menghasilkan STEP **dan** gambar kerja berdimensi?
3. Pustaka hitung apa yang aman lisensinya untuk repo MIT?
4. Standar apa yang wajib diikuti tiap peran, dan bagaimana profesional memverifikasi sebelum fabrikasi?
5. Alat mana yang dimaksud pemilik dengan nama Sculpta dan CadCraft?

## Sumber (sitasi + tanggal akses)

Akses 13 Des 2026. Bintang, lisensi, dan tanggal push terakhir dicek langsung lewat `gh api repos/<x>`
pada 13 Des 2026. Sisanya dari halaman yang dibuka atau hasil pencarian.

| Repo | Bintang | Lisensi | Push terakhir |
|---|---|---|---|
| [earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad) | 28 658 | MIT | 2026-12-12 |
| [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta) | 22 368 | GPL-3.0 | 2026-12-13 |
| [storytold/cadcraft](https://github.com/storytold/cadcraft) | 8 989 | MIT OR Apache-2.0 | 2026-12-13 |
| [build123d/build123d](https://github.com/build123d/build123d) | 4 092 | Apache-2.0 | 2026-12-13 |
| [CadQuery/cadquery](https://github.com/CadQuery/cadquery) | 6 285 | Apache-2.0 (API: NOASSERTION) | 2026-12-13 |
| [pzfreo/build123d-mcp](https://github.com/pzfreo/build123d-mcp) | 197 | Apache-2.0 | 2026-12-11 |
| [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) | 3 721 | MIT | 2026-11-29 |
| [mozman/ezdxf](https://github.com/mozman/ezdxf) | 1 584 | MIT | 2026-12-13 |
| [JWock82/Pynite](https://github.com/JWock82/Pynite) (paket PyPI: `PyNiteFEA`; paket `PyNite` basi sejak 2018) | 802 | MIT | 2026-12-12 |
| [projectchrono/chrono](https://github.com/projectchrono/chrono) | 3 210 | BSD-3-Clause | 2026-12-13 |
| [CalebBell/fluids](https://github.com/CalebBell/fluids) | 473 | MIT | 2026-11-17 |
| [darwin/supex](https://github.com/darwin/supex) (SketchUp MCP) | 60 | MIT | 2026-12-01 |

Sumber lain: [FreeCAD TechDraw Weld Symbol](https://wiki.freecad.org/TechDraw_WeldSymbol),
[TechDraw GD&T](https://wiki.freecad.org/TechDraw_Geometric_dimensioning_and_tolerancing),
[ezdxf docs](https://ezdxf.readthedocs.io/), [ISO 5817:2023](https://www.iso.org/standard/80209.html),
[ISO 2553:2019](https://www.iso.org/standard/72740.html), [ISO 13849-1:2023](https://www.iso.org/standard/73481.html),
[EN 1672-2:2020 (katalog iTeh)](https://standards.iteh.ai/catalog/standards/cen/1715042d-5c10-42f1-a5d4-085e5be63885/en-1672-2-2020),
[ANSI/CEMA 350](https://blog.ansi.org/ansi/ansi-cema-350-2021-screw-conveyors/),
[PUIL 2020 lewat Permen ESDM 7/2021 (JDIH ESDM)](https://jdih.esdm.go.id/dokumen/view?id=2190),
[CADSmith (arXiv)](https://arxiv.org/html/2603.26512v1), [VDI 2206 (Graessler 2020)](https://www.degruyterbrill.com/document/doi/10.1515/auto-2020-0015/html).

## Temuan

### 1. Skill dan MCP yang sudah ada

- **text-to-cad** (MIT) paling dekat: folder `skills/` untuk bagian dan rakitan build123d, cek manufaktur,
  cek tegangan CalculiX, gambar kerja, URDF/MJCF. Mengirim statistik pemakaian secara bawaan (matikan).
- **build123d-mcp** (Apache-2.0): loop tulis → ukur → validasi, ekspor STEP/STL/DXF/SVG, `diff_step`.
  Mode HTTP tanpa autentikasi: jalankan lokal saja.
- **freecad-mcp** (MIT): FreeCAD + TechDraw + FEM dari agen; FreeCAD harus terbuka.
- **SketchUp MCP komunitas** (supex dll.) menjalankan Ruby sembarang (`eval_ruby`): ikat ke localhost.
  Konektor "Trimble SketchUp" tersedia di sesi Claude, belum diuji (lihat RISET-002).
- Pola riset (CADSmith): penulis kode dan validator geometri dipisah. Cocok dengan prinsip gerbang MiganMecan.

**Celah yang belum diisi siapa pun** (dalam satu putaran pencarian per topik, jadi "tidak ditemukan"
belum berarti "tidak ada"): skill **berbasis peran** yang menjaga hitungan beban, material, urutan rakit,
las, listrik, dan biaya; pemeriksaan terhadap standar (ISO 2768, ISO 2553, ISO 12100, SNI);
**tes merah per disiplin**. Itulah ruang MiganMecan.

### 2. "Sculpta" dan "CadCraft"

- **CadCraft** = kemungkinan besar [storytold/cadcraft](https://github.com/storytold/cadcraft): CAD 2D Rust,
  lisensi MIT OR Apache-2.0, DXF/DWG baca-tulis, semua perintah dimensi, CLI + server MCP. Tidak menyebut STEP atau BOM.
  Status pengembang: tahap awal (*early development*).
- **Sculpta** tidak ditemukan dengan ejaan itu. Kandidat terkuat: **Sculta** ([wrong-nebula/sculta](https://github.com/wrong-nebula/sculta)):
  pemodel 3D headless dari skrip teks, ekspor GLB/3MF/STL/OBJ/SVG/STEP AP214 (hanya bidang analitik eksak),
  SVG berdimensi, server MCP. **GPL-3.0**: tidak boleh dibundel ke repo MIT; hanya sebagai proses terpisah.
- **Terkonfirmasi pemilik (13 Des 2026):** keduanya memang alat yang dimaksud.
- **Catatan hati-hati Sculta** (dari riset lanjutan, 13 Des 2026): repo masih muda (dibuat 2 Des 2026), kernel poligon (polyhedral),
  ekspor STEP analitik terbatas (bidang, silinder, kerucut, bola, torus; sisanya jatuh ke faset datar), dan semua angka
  benchmark berasal dari pembuatnya sendiri. Pakai untuk pratinjau dan lint, **bukan** sebagai sumber geometri fabrikasi;
  jalankan sebagai proses terpisah (GPL-3.0). CADCraft: tahap awal, fidelitas berkas belum penuh; pakai untuk DXF/2D ringan.

### 3. Rantai alat CAD berbasis kode

| Alat | STEP | Gambar 2D berdimensi | GD&T / BOM / simbol las | Lisensi |
|---|---|---|---|---|
| build123d | ya | lewat ekspor SVG/DXF (build123d-mcp) | tidak | Apache-2.0 |
| CadQuery | ya | tidak | tidak | Apache-2.0 |
| FreeCAD TechDraw | ya | ya (proyeksi, dimensi, balon) | simbol las ada; GD&T terbatas; BOM tidak ditemukan | LGPL-2.1+ |
| ezdxf | tidak | ya (dimensi, layer, blok) | dibuat sendiri sebagai blok | MIT |
| SketchUp Ruby API | tidak asli | LayOut (Pro) | tidak | proprietari |
| CadCraft | tidak disebut | ya (DXF/DWG/PDF) | BOM tidak disebut | MIT OR Apache-2.0 |
| Sculta | parsial | SVG berdimensi | tidak | GPL-3.0 |

Di antara alat yang diperiksa, tidak ada pustaka terbuka yang menaruh GD&T ISO 1101, simbol las ISO 2553, dan tabel BOM sekaligus.

### 4. Pustaka hitung

Aman untuk MIT: pint, sympy, scipy, numpy (BSD), fluids (MIT), PyNiteFEA (MIT; bukan paket `PyNite` yang basi), PyChrono (BSD-3), MercuryDPM (BSD-3).
Hanya sebagai proses terpisah: anaStruct, Yade, LIGGGHTS, CalculiX (GPL). OpenSeesPy: perlu izin untuk distribusi komersial.

### 5. Standar per peran (nama dan cakupan; teks berbayar tidak disalin)

| Peran | Standar acuan |
|---|---|
| Gambar | ISO 128 (prinsip), ISO 129 (dimensi), ISO 1101 (GD&T), ISO 5459 (datum), ISO 2768 (toleransi umum), ISO 286 (suaian) |
| Las | ISO 2553 / AWS A2.4 (simbol), ISO 5817 (tingkat mutu B/C/D), AWS D1.1, ISO 15614 (kualifikasi prosedur), ISO 9606 (kualifikasi juru las), ISO 3834 |
| Keselamatan mesin | ISO 12100 (penilaian risiko), ISO 13849-1:2023 (bagian kontrol terkait keselamatan; edisi 2015: tanggal 15 Mei 2027 hanya berlaku untuk penarikan rujukan standar harmonisasi di Uni Eropa, Keputusan Pelaksanaan Komisi (UE) 2024/1329; bukan batas transisi ISO secara umum), ISO 13857 (jarak aman), IEC 60204-1 (listrik mesin) |
| Otomasi & panel | IEC 61131-3 (bahasa PLC), IEC 61439 (panel) |
| Higiene pangan | EN 1672-2:2020, EN ISO 14159, pedoman EHEDG, 3-A |
| Konveyor | ANSI/CEMA 350 (screw conveyor curah), ISO 5048 (sabuk) |
| Indonesia | PUIL 2020 = SNI 0225:2020 (adopsi IEC 60364). Kewajiban lewat Permen ESDM 7/2021 ([JDIH ESDM](https://jdih.esdm.go.id/dokumen/view?id=2190)); lingkup dan pengecualian wajib dicek per instalasi |

Status SNI untuk ISO 12100, IEC 60204-1, ISO 13849-1: **tidak ditemukan**. Jangan dianggap sudah ada.
Cakupan sebagian standar di tabel ini berasal dari halaman katalog atau pengetahuan umum, belum dari teks primer.

### 6. Metode desain

- **Pahl & Beitz**: klarifikasi tugas → konsep → rancangan bentuk → rancangan detail.
- **VDI 2206**: model-V untuk mekatronika (mekanik + elektronik + perangkat lunak dirancang bersama, diverifikasi berlapis).
- **DFMA**: kurangi jumlah bagian, mudahkan rakit. **FMEA** (AIAG-VDA): Severity, Occurrence, Detection → Action Priority.
- **Verifikasi** (dibangun benar terhadap syarat) ≠ **validasi** (membangun hal yang benar untuk pemakai).

### 7. Verifikasi sebelum fabrikasi

Urutan profesional: hitungan tangan dan batas kewajaran → FEA → prototipe → uji dan korelasi uji-analisis.
FEA dicek dulu terhadap hitungan tangan sebelum plot tegangan dipercaya. Daftar periksa dari badan resmi
(ASME dsb.) tidak ditemukan; sumber yang ada berupa blog/vendor.

## ADA / TIDAK ADA · NYATA / STUB

| Hal | Status |
|---|---|
| Skill CAD satu-bagian + ekspor STEP/DXF | ADA, NYATA (text-to-cad, build123d-mcp) |
| Skill berbasis peran dengan tes merah per disiplin | TIDAK ADA (yang ditemukan) |
| Gambar kerja dengan GD&T + simbol las + BOM dari kode | TIDAK ADA dalam satu alat (di antara alat yang diperiksa) |
| Kalkulator teruji MiganMecan | ADA, NYATA: `src/miganmecan/` tes lokal di `tests/unit/` (bisa diulang dari repo ini). Subpaket `miganpy.machine` di MiganPy (D-003): 50 tes, mutasi 13/13, hasil internal ekosistem, belum bisa diulang dari repo ini |

## Belum diuji

- Konektor Trimble SketchUp dan supex di Windows.
- Kemampuan TechDraw FreeCAD 1.0 untuk BOM dan GD&T.
- Rumus persis CEMA 350 (standar berbayar); kalkulator `conveyor.py` memakai relasi geometri dasar.
- Isi primer semua standar di tabel 5.

## Implikasi untuk proyek

Stack (dikunci di D-001, 13 Des 2026):

| Pekerjaan | Pilihan | Alasan |
|---|---|---|
| Model 3D parametrik + STEP | build123d (cadangan CadQuery) | Apache-2.0, kode murni, ada MCP untuk loop ukur |
| Lembar gambar kerja 2D | ezdxf + blok simbol las/GD&T/BOM milik MiganMecan | satu-satunya yang bisa diperiksa mesin |
| Pembanding gambar + FEM | FreeCAD TechDraw/FEM | jalur terbuka berlembar |
| Visual untuk pemilik | SketchUp (Ruby/konektor, lokal) | alat Fahmi; bukan sumber angka |
| Hitungan | stdlib dulu (`src/miganmecan`), lalu pint + sympy + scipy + fluids bila terbukti perlu; PyNiteFEA ditunda bersama FEA (D-004) | MIT/BSD, kecil, teruji |
| Simulasi lanjut | PyChrono; DEM dan CalculiX sebagai proses terpisah, ditunda | hindari GPL di paket |
| Sculta, CadCraft | dikonfirmasi pemilik (13 Des 2026); di luar inti: Sculta = pratinjau/lint, CadCraft = DXF/2D ringan | lisensi per alat: Sculta GPL-3.0; CadCraft MIT OR Apache-2.0. Keduanya muda / tahap awal |
| Layanan awan (Zoo, Onshape) | tidak dipakai di inti | prinsip milik sendiri |
