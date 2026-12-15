---
id: RISET-007
jenis: riset
judul: Umpan balik pemakaian pertama
status: aktif
cluster: inti
terkait: [RISET-006, EPIC-004, D-003]
dibuat: 2026-12-13
diubah: 2026-12-14
---

# Umpan balik pemakaian pertama

## Pertanyaan
Apa yang kurang dari MiganMecan ketika pertama kali dipakai untuk merancang mesin nyata, dan mana yang ditutup sekarang?

## Bahan
Sesi kerja proyek mesin (workspace privat) mencatat celah MiganMecan dalam satu tabel umpan balik, ditulis umum
tanpa nama proyek, angka, atau data proyek. Bersamaan, tinjauan adversarial putaran 6 atas repo ini (model kedua,
hanya-baca) menemukan 5 BLOCKER dan 13 FIX. Label bukti: **dihitung ulang** (tiap butir punya tes di `tests/unit/`
dan mutan di `tests/mutasi_kalkulator.py`).

## Umpan balik proyek (12 butir)
| # | Celah | Tindakan | Status |
|---|---|---|---|
| 1 | Belum ada paket terpasang; skrip proyek menambah `src` ke `sys.path` | `pyproject.toml` (stdlib, tanpa dependensi); versi tercatat di laporan nilai (`versi_miganmecan`) | selesai; wheel dibangun offline |
| 2 | Tidak ada torsi ulir untuk benda diskrit | `conveyor.torsi_screw_butir_nm` + soal MEK-006 + relasi metamorfik | selesai |
| 3 | Tidak ada daya kontak gesek (sikat/pengikis) | `mekanik.daya_kontak_kw` + soal MEK-005 | selesai |
| 4 | Oracle hanya dari fungsi pustaka, model proyek tidak ikut teruji | **ditunda**: memuat kode dari berkas bebas = eksekusi kode sembarang; butuh keputusan keamanan (daftar izin + sandbox) dulu | ditunda |
| 5 | Serah terima dan NILAI belum punya JSON Schema; `sumber` teks bebas | **ditunda** ke epic berikutnya (skema + validator) | ditunda |
| 6 | Konstanta 9550 vs rumus eksak membuat regresi gagal tipis | docstring `torsi_nm`: 9550 = 60000/(2π) dibulatkan, selisih +0,0074 %; tes mengunci angkanya | selesai |
| 7 | Medan soal tak dikenal diterima diam-diam; soal bisa basi saat data berubah | `periksa` menolak medan tak dikenal; medan resmi `sumber_data` {path, sha256} gagal bila data berubah | selesai |
| 8 | Daftar I/O tanpa jumlah berbasis aturan (per motor, per line) dan baris "terbuka" | `daftar_io.jumlah_io` + `kapasitas_dengan_cadangan`; baris terbuka didaftar, tidak dihitung nol | selesai |
| 9 | Ukuran sampel karakterisasi bahan ditetapkan dengan tebakan | `sampel`: n minimum (success-run) dan rank statistik urutan untuk batas/selang persentil, tanpa asumsi distribusi | selesai |
| 10 | Format masukan pemeriksa pengadaan tidak diketahui | `pengadaan.KOLOM_CSV` + `baca_csv` + contoh `tests/unit/data/bom-contoh.csv`; kolom `modul`; jenis `beli-pesan` | selesai |
| 11 | Ukuran rancang vs ukuran stok terdekat tidak tercatat | medan `ukuran` {rancang, stok_terdekat, toleransi, satuan}; selisih > toleransi fungsional ditolak | selesai |
| 12 | "Kelas" A/B/C bentrok dengan kelas lain di dokumen | keluaran bernama `kelas_ketersediaan` dan selalu dihitung; medan/kolom `kelas` ditolak | selesai |

## Tinjauan putaran 6 (ringkas)
- **Soal emas:** potongan teks kini harus berdiri sendiri ('7,5 kW' di dalam '17,5 kW' tidak dihitung; '50 kN' di
  dalam '50 kN/m' tidak dihitung), satu potongan tidak boleh dipakai dua masukan, perbandingan nilai relatif murni
  (nilai kecil seperti 1,5e-9 m⁴ tidak lolos lewat toleransi absolut), koma desimal saja ('1.500' ditolak), satu
  angka per potongan, parameter tanpa satuan hanya menerima hitungan benda (bukan '%'), "dalam <satuan>" dicek di
  seluruh teks tetapi hanya bila kata itu memang satuan, "kalibrasi" di teks menuntut masukan berstatus kalibrasi,
  status yang dinegasi ("belum diukur") tidak dihitung, `benda/jam` = `butir/jam`.
- **Lembar:** skala wajib di tiap tampak, nomor balon ganda dalam satu tampak, garis penunjuk segaris yang bertumpuk,
  koordinat tak hingga, lembar tanpa tampak; data rusak menghasilkan pesan, bukan crash.
- **Pengadaan:** `sumber` harus daftar (teks dulu dihitung per huruf), lead time negatif/tak hingga/NaN = kelas C,
  harga tak hingga ditolak, tanda baca tidak menambah sumber, kelas C beralasan dibebaskan dari syarat dua sumber.
- **Runner mutasi:** mutan yang hanya membuat kode crash (NameError, ImportError, SyntaxError) dihitung tidak sah.
- Satu mutan lama ternyata setara setelah perbaikan (n minimum dengan loop koreksi); fungsinya diubah ke koreksi
  satu langkah dan diberi tes tepat di batas bilangan bulat.

## Tinjauan putaran 7 (ringkas)
Tinjauan adversarial ketujuh menulis 21 serangan pada gerbang soal dan serangan tambahan pada `lembar`, `pengadaan`,
`sampel`, `daftar_io`. Sebelum perbaikan: 21/21 hasil berlawanan dengan harapan (12 teks salah lolos, 6 teks benar
ditolak, 3 crash). Sesudah: 21/21 sesuai harapan. Tes merah dulu: 31 tes baru (`tests/unit/test_putaran7.py`); 27 dari
30 tes pertama gagal sebelum perbaikan.
- **Angka tanpa satuan:** potongan wajib memuat kata ("efisiensi 0,9", "4 kutub"); kata sesudahnya di teks tidak boleh
  %, persen, kata pengali/hitungan (pasang, kali, lusin, ribu, juta, rb, x) atau satuan. "2 pasang kutub" tidak lagi
  dibaca 2 kutub (kunci 3000 rpm, seharusnya 1500 rpm).
- **Konteks depan potongan:** angka + spasi ("1 120 N", juga spasi sempit/tak-putus) dan tanda / × · * ÷ atau angka + x
  ("1/2 m", "2 × 3 kN") membuat potongan tidak berdiri sendiri.
- **Satuan yang diminta:** selain "dalam X", kini "dalam satuan X", "(X)", "[X]" dan nama satuan tertulis lengkap
  (milimeter, newton meter, detik, persen, …) dicocokkan ke satuan soal.
- **Kata status:** satu daftar akar untuk cek dua arah (asumsi: asumsi/anggap/perkira/estimasi/taksir/kira-kira;
  target: target/sasaran), dari awal kata dengan awalan opsional; "tanggapan" bukan "anggap", "ukuran" bukan "ukur".
  Negasi sesudah kata ("kalibrasi belum ada") dan kalibrasi alat ("alat yang sudah dikalibrasi") tidak dihitung.
- **Alias:** Nm, kNm, detik, menit (×60), jam (×3600) dan "X per jam".
- **Tanpa crash:** `periksa` membungkus tiap soal; oracle bukan teks, kunci metamorfik yang bukan masukan, dan kunci 0
  dengan relasi metamorfik ditolak dengan pesan eksplisit.
- **Lembar:** toleransi relatif untuk garis segaris (koordinat desimal), nomor balon/BOM dinormalkan (1 = "1"),
  nomor BOM ganda ditolak, bilangan bulat raksasa jadi pesan.
- **Pengadaan:** kolom CSV ganda ditolak, "0.125" dibaca 0,125 (hanya bagian bulat 1-3 digit bukan nol + 3 digit yang
  ambigu), `kelas_ketersediaan` di part buatan ditolak, huruf pengisi tak terlihat tidak dihitung sebagai teks.
- **Sampel:** `rank_selang` memberi None bila rank 1 pun melewati α/2 (janji tiap ekor ≤ α/2 kini dijaga; tes menyapu
  n < 200, tiga p, tiga c).
- **Daftar I/O:** tag ganda dan cadangan bool ditolak.
- **Runner mutasi:** tiap putaran melaporkan mutan yang tertangkap hanya lewat ERROR. Dua mutan lama ternyata mutan
  crash (rentang toleransi soal, fraksi maju) dan diganti mutan perilaku; tes "angka raksasa" kini gagal (FAIL) bila
  terjadi exception. 31 mutan baru, satu atau lebih per perbaikan, semuanya tertangkap lewat FAIL.
- Di luar lingkup putaran ini (dicatat, belum diubah): `ringkas(per_modul=True)` dengan `modul` berupa daftar crash;
  qty superskrip ("²") di CSV memberi ValueError mentah; tanggal ISO dasar ("20261201") diterima; tiga cabang satu toko
  dihitung tiga sumber.

## Vonis
| Klaim | Vonis | Bukti |
|---|---|---|
| 10 dari 12 celah proyek tertutup di tingkat modul | **TERBUKTI** | 149 tes; 60/60 mutan tertangkap, masing-masing menyebut tes yang gagal |
| Semua serangan putaran 6 yang bisa ditangkap secara sintaks kini ditolak | **TERBUKTI** (tingkat tes) | tes per serangan di `test_evals.py`, `test_lembar_pengadaan.py` |
| Pembuat soal yang sengaja salah memasangkan label (C dan P ditukar dengan potongan yang benar-benar ada) atau berbohong lewat negasi | **BATAS DIKETAHUI** | tidak bisa dibedakan secara sintaks; penangkal: soal tersembunyi dibaca orang kedua dan kunci dihitung ulang (D-006) |
| Semua serangan putaran 7 ditolak, teks benar yang dulu ditolak kini lolos | **TERBUKTI** (tingkat tes) | 180 tes; 90/90 mutan tertangkap, 0 hanya lewat ERROR; skrip serangan peninjau diulang: 21/21 sesuai harapan |
| Modul baru membantu proyek nyata | **BELUM DIUJI** | menunggu pemakaian berikutnya di proyek; umpan balik masuk lewat tabel yang sama |
