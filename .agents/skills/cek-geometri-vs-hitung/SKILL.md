---
name: cek-geometri-vs-hitung
description: Use after any CAD-as-code or STEP export step: compare the model's measured volume, mass, bounding box and solid count with hand calculation before trusting the geometry, because valid B-rep and successful scripts can still be wrong.
id: SKILL-cek-geometri-vs-hitung
jenis: skill
judul: Cek geometri terhadap hitungan
status: draft
cluster: cad-dan-simulasi
terkait: [RISET-004, EPIC-002, RISET-008]
dibuat: 2026-12-13
diubah: 2026-12-14
---

# Cek geometri terhadap hitungan

## Kapan dipakai
Setiap kali model 3D dibuat atau diubah lewat kode (build123d, CadQuery, jembatan STEP), sebelum model dipakai
untuk gambar kerja, BOM, atau massa.

## Langkah
1. Dari `parameters.json`, hitung dengan tangan: volume (penjumlahan bentuk dasar dikurangi lubang), massa (volume × massa jenis bersumber), bounding box.
2. Ukur dari model: volume, massa, bounding box, jumlah solid, apakah tertutup (watertight).
3. Bandingkan. Batas awal: volume dan massa ≤ 0,1 % untuk part prismatik; bbox sama dalam toleransi gambar.
4. Jumlah solid harus sesuai rencana (1 untuk part tunggal). Solid tambahan atau hilang = gagal.
5. Simpan hasil ukur sebagai NILAI berstatus `hitung` dengan sumber "ukur model revisi <hash>".

## Gigi dan selubung antar rol (RISET-008, F3; dikoreksi putaran 9)
Dua rol bergigi/berulir bersebelahan yang berputar berlawanan arah. Pertanyaan pertama: **apakah fase relatifnya sama di
sepanjang sumbu?** Bila tidak, semua fase pasti tercapai, jadi satu pose bukan bukti.
- Hitung selubung (diameter lingkaran ujung gigi, bukan pipa): `geometri_rol.celah_selubung_m(a, D)` = a − D (rol sama).
- **Wajib celah selubung ≥ celah_min** (jarak sumbu ≥ selubung + celah) bila salah satu berlaku:
  rol bermotor terpisah; kopling bisa selip (rantai kendur); **ulir kedua rol searah** (sama-sama kanan atau sama-sama
  kiri), walau dikopel roda gigi; bentuk gigi tidak disebut. Untuk ulir searah fase relatif berputar sepanjang sumbu,
  φ(z) = φ₀ − 2·(2π/kisar)·z, jadi semua fase muncul dalam setengah kisar.
- **Fase tetap hanya** untuk rol yang dikopel mekanis dengan gigi lurus (sejajar sumbu) atau ulir **berlawanan arah**
  (rol kedua = bayangan cermin rol pertama). Hanya kasus ini yang boleh lolos dengan selubung tumpang, dan hanya pada fase
  yang benar-benar dibangun: `cek_rol_terpisah(a, D, celah_min, digerakkan_terpisah=False, ulir="berlawanan",
  jumlah_gigi=n, fase_dibangun_rad=φ, diameter_akar_m=d_akar)`. Tiga cek berurutan: (1) jarak titik ujung ≥ celah_min;
  (2) inti rol lawan: a ≥ R_ujung + R_akar + celah_min; (3) **badan gigi**: tiap gigi = segmen radial dari akar ke ujung
  (lebar nol, gigi tertipis), jarak segmen terkecil (`jarak_gigi_min_m`) dikurangi galat grid ≥ celah_min. Tanpa
  `jumlah_gigi` dan fase, atau tanpa `diameter_akar_m`, hasilnya `lolos=None` (belum dinilai; `inti_dicek=False` bila akar
  yang kurang), bukan lolos. Model ini bukan profil gigi nyata: lebar gigi, bentuk profil, lendutan poros belum ikut, jadi
  `True` berarti "tidak ada tabrakan pada model segmen", bukan bukti; sapu di CAD. Ulir **berlawanan** (heliks): jarak
  sepenampang ≥ jarak normal sisi gigi, jadi lolos tidak bisa dipastikan (`None`, ukur di CAD); gagal tetap `False`.
  `digerakkan_terpisah=None` (penggerak tidak diketahui) dengan selubung tumpang memberi `None`, bukan lolos.
  Jaga kopling tetap terkunci.
- Sapuan sepanjang sumbu: `jarak_ujung_min_sepanjang_sumbu_m(..., kisar, ulir)`. Untuk ulir searah semua fase tercapai,
  jadi hasilnya jarak dua lingkaran ujung (tepat, tidak bergantung fase yang dibangun; 0 bila selubung tumpang). Tepat untuk
  rol sepanjang ≥ kisar/(2n); beri `panjang_rol_m` (lewat `jarak_ujung_sumbu_status`, hasil `batas_bawah`): rol lebih pendek
  memberi batas bawah yang aman, bukan nilai tepat. `sapu_fase` memberi semua fase dalam satu penampang. Jarak ujung dihitung sebagai
  titik pada penampang yang sama: untuk heliks celah sepenampang ≥ celah normal (tegak lurus sisi gigi); kalikan cos(sudut
  heliks) atau ukur di CAD. Tambahkan lebar gigi.
- Dalam CAD/Blender: sapu N posisi per putaran **di beberapa penampang sepanjang sumbu** (minimal setengah kisar untuk
  ulir searah) dan untuk beberapa fase; laporkan celah terkecil, bukan hanya "0 tabrakan".
- Tes: `tests/unit/test_putaran8.py::TestSelubungRol`, `tests/unit/test_putaran9.py::TestHeliksSearahB1` (oracle 3D dua
  heliks: berlawanan arah 0,17 m, searah ≈ 0 pada a = 0,17 m, R = 0,09 m, kisar 0,24 m, fase dibangun π).

## Verifikasi
- Uji kegagalan senyap: buat versi model dengan boolean yang salah (lubang menembus inti); cek harus gagal.
- Hasil cek dicatat di catatan jalan (ARS-001), bukan di prosa.

## Jebakan yang sudah diketahui
- `valid=True` pada B-rep tidak berarti massa benar: operasi union/cut bisa menghilangkan inti (RISET-004 temuan 3).
- Skrip yang jalan tanpa galat sering tetap salah geometri (RealCADBench, RISET-004 temuan 1).
- Render atau tangkapan layar bukan bukti ukuran.
- **Ukur per objek atau fitur, bukan per primitif material (RISET-008, F12).** Bounding box mesh glTF yang dikelompokkan per
  material melaporkan lubang dalam pipa sebagai diameter pipa: alarm palsu. Bandingkan per objek dengan spek yang
  menyebut tebal dinding (lubang = OD − 2·tebal). Kasus ini ditemukan dan ditutup di proyek; skrip ukurnya tidak
  ada di repo ini (BELUM DIUJI sebagai alat, hanya sebagai aturan).
