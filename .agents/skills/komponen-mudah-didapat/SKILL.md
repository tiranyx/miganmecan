---
name: komponen-mudah-didapat
description: Pakai saat memilih komponen beli dan sebelum BOM/RAB dikirim, supaya tiap barang punya spesifikasi yang bisa dicari, minimal dua sumber, harga bertanggal, dan kelas ketersediaan A/B/C yang dihitung.
id: SKILL-komponen-mudah-didapat
jenis: skill
judul: komponen-mudah-didapat
status: draft
cluster: manufaktur-dan-industri
terkait: [RISET-006, SKILL-dfm-bom-dan-biaya, RISET-008]
dibuat: 2026-12-13
diubah: 2026-12-14
---

# Komponen mudah didapat

## Kapan dipakai
Saat memilih komponen beli (bantalan, sabuk/rantai, motor, gearbox, baut, profil, plat, kabel, sensor) dan sebelum
BOM atau RAB dikirim. Mesin yang tidak bisa dibeli dan diperbaiki dari pasar terdekat belum selesai dirancang.

## Langkah
1. Pilih ukuran yang umum di pasar setempat dulu, baru ukuran khusus. Contoh kelompok yang biasanya mudah:
   bantalan duduk seri UCP/UCF 2xx, V-belt profil A/B, rantai roller ukuran 40–60, motor induksi daya standar,
   gearbox cacing seri umum, profil hollow/siku/UNP/pipa panjang stok 6 m, plat tebal umum.
   Daftar ini **asumsi** sampai dicek ke pemasok wilayah proyek. Ukuran rancang yang tidak tepat ukuran stok (mis.
   diameter pipa) dicatat di medan `ukuran` {rancang, stok_terdekat, toleransi, satuan}; selisih di atas toleransi
   fungsional ditolak, jadi ubah rancangan ke ukuran stok.
2. Tulis spesifikasi yang bisa dicari orang lain: kode standar + ukuran utama (mis. "UCP205, poros 25 mm",
   "V-belt A-45"). Kata seperti "sejenis", "menyesuaikan", "seadanya", "bekas" ditolak pemeriksa.
3. Isi minimal 2 sumber berbeda (toko teknik, distributor, marketplace), lead time, dan harga bertanggal
   dengan status `asumsi` (harga etalase) / `penawaran` / `faktur`.
4. Tulis BOM sebagai CSV dengan kolom `pengadaan.KOLOM_CSV` (contoh: `tests/unit/data/bom-contoh.csv`; `sumber`
   dipisah `;`, angka tanpa pemisah ribuan, kolom `modul` menghubungkan barang ke pohon modul; jenis `beli-pesan`
   untuk barang beli yang dibuat sesuai pesanan). Baca dengan `pengadaan.baca_csv(path)`.
5. Jalankan `pengadaan.cek_bom(baris, tanggal)`, `pengadaan.tandai(baris)` (menambah `kelas_ketersediaan`) dan
   `pengadaan.ringkas(baris, per_modul=True)`. Kelas selalu dihitung; kolom `kelas` ditolak karena ambigu:
   - **A**: ≥ 3 sumber, lead time ≤ 7 hari.
   - **B**: 2 sumber atau lead time 8–21 hari → wajib `pengganti`.
   - **C**: sumber tunggal, bekas, impor, lead time tidak diketahui atau > 21 hari → wajib `alasan_c`. Item C dengan
     alasan tertulis dibebaskan dari syarat dua sumber; tulis rencana penggantinya di alasan itu.
6. Varian dasar mesin sebaiknya tanpa item kelas C.
7. Untuk part buatan bengkel, sebut material dan bahan stoknya; cut list dari panjang stok yang dikonfirmasi pemasok
   (skill `dfm-bom-dan-biaya`).

## Pola penggerak yang mudah didapat dan jasa/qty (RISET-008)
- **Pola penggerak bengkel lokal:** motor induksi biasa + sabuk V (puli bertingkat untuk menyetel rpm) + gearbox cacing seri
  umum. Gearbox cacing satu ukuran punya torsi nominal terbatas: periksa dengan `mekanik.torsi_keluar_reduktor_nm` (motor
  kuat memutar beban, η start), `mekanik.torsi_macet_reduktor_nm` (gearbox kuat menahan macet: torsi maksimum motor ±2–3×
  nominal untuk DOL atau batas arus VFD, η jalan) dan `jumlah_reduktor_min` (skill `hitung-motor-dan-panel`) sebelum
  menaruh beberapa rol pada satu gearbox. Bandingkan dengan rating katalog sesudah faktor layanan; status `asumsi` sampai
  dicek ke katalog.
- **Jasa** (potong laser, bubut luar, upah tukang) adalah jenis baris sendiri: `jenis = jasa`, tanpa aturan dua sumber dan tanpa
  material, tetapi tetap spesifikasi jelas, qty + satuan, dan harga bertanggal.
- **Qty pecahan** hanya untuk satuan ukur (m, kg, l, jam, ...); satuan buah (pcs, set) harus bilangan bulat. 0,66 m as tidak
  perlu dibulatkan ke 1 m. CSV: desimal berkoma/titik dibaca; "1.500" ambigu tetap ditolak.
- **Status harga menurut asalnya:** listing toko/marketplace = `asumsi`, berapa pun jumlah tokonya; `penawaran` hanya dari
  jawaban tertulis penjual; `faktur` dari faktur. Medan opsional `harga.sumber_harga` (`listing`, `jawaban-tertulis`, `faktur`,
  kolom CSV `harga_sumber`) dicek terhadap status.
- Tes: `tests/unit/test_putaran8.py::TestPengadaanJasaDanQty`.

## Verifikasi
- `cek_bom` kosong untuk seluruh BOM; ringkasan kelas ditulis di RAB.
- Uji belanja (EPIC-004): orang lain mencari 5 item acak dari BOM hanya dengan spesifikasinya; semua harus ketemu.

## Jebakan yang sudah diketahui
- Barang bekas atau bagian peralatan lain yang dipakai ulang membuat desain tidak bisa diulang (RISET-006 P1, P2).
- Harga etalase daring bukan penawaran; tanpa tanggal, RAB tampak pasti padahal belum (RISET-006 P4).
- Satu penjual dengan stok banyak tetap satu sumber.
