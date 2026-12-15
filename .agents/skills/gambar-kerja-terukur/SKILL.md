---
name: gambar-kerja-terukur
description: Pakai saat menyusun atau memeriksa gambar kerja mesin; dimensi tertelusur ke parameter, toleransi umum dan suaian, simbol las, kolom judul, revisi, BOM, dan daftar wajib sebelum gambar boleh dikirim ke bengkel.
id: SKILL-gambar-kerja-terukur
jenis: skill
judul: Gambar kerja terukur
status: draft
cluster: mekanik-dan-desain
terkait: [RISET-001, RISET-003, RISET-008]
dibuat: 2026-12-13
diubah: 2026-12-14
---

# Gambar kerja terukur

## Isi lembar wajib
- Kolom judul: nama part, nomor gambar, revisi, skala, metode proyeksi, satuan (mm), material, finishing,
  massa, toleransi umum (ISO 2768 kelas yang dipilih proyek), penggambar / pemeriksa / penyetuju, status **DRAF**.
- Pandangan cukup (ISO 128), dimensi fungsional dari datum (ISO 129, ISO 5459), tanpa rantai dimensi berlebih.
- Suaian di pasangan bergerak dan dudukan bantalan (ISO 286; nilai dari katalog bantalan).
- GD&T (ISO 1101) hanya di fitur yang fungsinya butuh.
- Simbol las (ISO 2553 atau AWS A2.4; sistem yang dipakai disebut di lembar).
- Kekasaran permukaan untuk permukaan fungsional dan zona pangan.
- Tabel BOM dengan nomor balon; tabel revisi.

## Daftar cek per fungsi sebelum gambar kerja
Cek yang relevan untuk mesinnya; yang tidak relevan ditulis "tidak berlaku" beserta alasan.
- **Aliran bahan:** bentuk masuk/keluar/perpindahan bahan, sudut dan lebar terhadap ukuran benda terbesar.
- **Penyetelan:** pivot, langkah, dan pengunci komponen yang bisa disetel.
- **Transmisi daya:** motor, reduksi, kopling, hub/flange, penegang sabuk/rantai.
- **Struktur:** profil rangka, sambungan, titik angkat dan angkur.
- **Pelindung:** guard untuk semua bagian bergerak, interlock, akses perawatan.
- **Utilitas:** listrik, udara tekan, air, pengisap debu atau asap bila prosesnya menghasilkan.
- **Suaian dan celah:** suaian pasangan bergerak, laporan celah/interferensi pada posisi ekstrem.

## Gerbang keterbacaan (RISET-006)
Gambar yang lengkap belum tentu terbaca. Sebelum lembar dikirim ke bengkel:
- **Berskala.** Tulis skala di kepala gambar dan tiap tampak (mis. 1:10). Lembar "tidak berskala" ditolak.
- **Satu lembar per part atau per langkah rakit.** Rakitan menunjukkan posisi; ukuran part ada di lembar part.
- **Balon rapi.** Maks 12 balon per tampak, disusun mengikuti posisi titiknya, garis penunjuk tidak bersilangan,
  tiap balon ada di BOM dan tiap baris BOM punya balon atau lembar sendiri.
- **Detail terhubung.** Detail berskala, berdimensi, dan ditandai di tampak induk (huruf detail + skala).
- **Deck lapangan.** Satu tampak per halaman, bukan lembar A3 yang diperkecil; sertakan indeks lembar.
- Pemeriksa otomatis: `miganmecan.lembar.cek_lembar(metadata_lembar)` harus kosong. Metadata per lembar:
  `judul` (11 medan kepala gambar), `pandangan` [{nama, skala, dimensi, balon [{no, titik (x, y), label (x, y)}]}],
  `bom` [{no, lembar_sendiri?}]. Nomor balon tidak boleh ganda dalam satu tampak; garis penunjuk tidak boleh
  bersilangan atau bertumpuk segaris.
- **Uji baca tukang** (wajib sebelum fabrikasi): beri satu lembar ke pembaca yang tidak ikut menggambar (orang bengkel,
  atau agen peran juru las/bubut). Pembaca menulis cut list dan daftar pertanyaan. Target ≤ 3 pertanyaan per lembar
  dan cut list cocok dengan BOM. Pertanyaannya menjadi perbaikan lembar.

## Aturan potong tepi (RISET-008, F11)
Tampak yang dipotong dari render/gambar harus utuh: **tinta yang menyentuh tepi bingkai potong = gagal** (gambar terpotong).
Periksa otomatis per gambar: hitung piksel gelap pada baris/kolom tepi; harus nol. Sisakan margin ≥ beberapa piksel.
**BELUM DIUJI di repo ini:** pemeriksa tepi belum ada sebagai modul; aturan dikutip dari praktik satu proyek.
Paket dua lapis (lembar pro + panduan rakit awam dari satu sumber): skill `paket-gambar-dua-lapis`.

## Rantai alat
Parameter → build123d (STEP, sumber geometri) → lembar ezdxf (dimensi, BOM, blok simbol) → PDF.
SketchUp hanya visual. Skill global terkait: `kv-ke-gambar-kerja-terukur`, `dxf-autocad-lewat-kode`, `sketchup-lewat-kode`.

## Tes merah (wajib hijau)
- [ ] Tiap dimensi tertelusur ke id parameter atau id hitungan.
- [ ] Tidak ada dimensi diambil dari render/skema konsep.
- [ ] Kolom judul lengkap dan toleransi umum tertulis.
- [ ] Tiap sambungan las bersimbol; tiap part punya baris BOM.
- [ ] Status DRAF sampai tanda tangan manusia; revisi naik dengan catatan perubahan.
- [ ] `lembar.cek_lembar` kosong untuk tiap lembar; uji baca tukang ≤ 3 pertanyaan per lembar.

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
