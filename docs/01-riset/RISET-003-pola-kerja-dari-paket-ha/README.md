---
id: RISET-003
jenis: riset
judul: Pola kerja dari paket handoff konsep mesin
status: aktif
cluster: inti
terkait: [NORTH-STAR, ARS-000, RISET-001]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# Pola kerja dari paket handoff konsep mesin

> Ditulis ulang 13 Des 2026 sebagai pola umum. Sumbernya paket konsep sebuah proyek mesin yang datanya
> tidak boleh terbit; tidak ada nama, jenis produk, revisi, angka desain, atau status proyek di sini.

## Pertanyaan

Apa yang bisa dipelajari dari paket handoff tahap konsep (dokumen, berkas parameter, skrip hitung,
tes, skema) untuk metode MiganMecan, sebelum ada CAD, gambar kerja, atau uji fisik?

## Sumber

- Satu paket handoff konsep mesin produksi dan workspace rekayasanya, dibaca 13 Des 2026.
  Isinya tidak disalin ke sini. Bukti tingkat dokumen ini: **dikutip dari catatan** (bukan dihitung ulang di repo ini).

## Temuan

### Pola yang benar dan diadopsi

1. **Label tingkat bukti di tiap angka** (target · asumsi · hitung · kalibrasi · ukur), dan status paket
   ditulis terang: "konsep, bukan untuk fabrikasi". Diadopsi di D-002 dan skill `status-angka-bertanda`.
2. **Daftar hal yang belum diketahui** ditulis sebagai daftar, bukan diisi tebakan.
3. **Satu sumber parameter** + skrip hitung tanpa dependensi + hash berkas + tes. Skill `parameter-satu-sumber`.
4. **Gerbang naik skala bertahap**: tinjauan desain → uji bangku potongan pendek → satu lajur kapasitas
   sebagian → uji terima pabrik kapasitas penuh → uji tahan panjang → uji banding terhadap proses hilir → rilis.
   Durasi tiap uji ditetapkan per proyek. Tanggal pilot bukan tanggal rilis. Skill `gerbang-naik-skala`.
5. **Keselamatan sama untuk semua varian**: varian boleh beda fitur, tidak boleh beda tingkat keselamatan.
6. **"Animasi bukan bukti"**: pratinjau kinematik dan playground tidak diklaim sebagai fisika. Skill `tingkat-simulasi-mesin`.
7. **Relasi hitung umum** yang muncul di tahap konsep: laju barang diskret dari isi jalur dan waktu tinggal
   (hukum Little), sebaran ukuran benda terhadap celah mekanisme (Monte Carlo berbenih tetap), luncur di
   bidang miring dengan gesekan, torsi, daya, energi per ton, balok, bantalan, motor. Yang belum ada di
   kalkulator masuk antrean kalkulator.

### Kesalahan yang ditemukan (jadi aturan)

| Gejala | Penyebab | Aturan MiganMecan |
|---|---|---|
| Validator gagal: lebih dari satu berkas parameter aktif | arsip asli diekstrak di dalam workspace | arsip asli masuk folder `source/` dengan SHA-256 + inventaris; validator mengecualikan `source/` |
| Status basi setelah bukti baru masuk ("belum diimpor", "belum direproduksi") | dokumen tidak diperbarui saat bukti masuk | impor bukti = wajib perbarui status di semua dokumen yang menyebutnya |
| Satu angka waktu dibaca dua cara (waktu tinggal total vs kontak aktif) | besaran waktu tidak dinamai lengkap | waktu selalu dinamai: `tinggal_total`, `kontak_aktif`, `transfer` |
| Nilai "dikunci" di satu dokumen, "kandidat" di dokumen lain | status disimpan di prosa | status melekat di nilai; prosa hanya merujuk |
| Dua nilai berbeda untuk besaran yang sama | penyalinan manual antar dokumen | satu fakta satu tempat; dokumen turunan dibangkitkan |
| Halaman turunan menulis angka desain langsung di kode | artefak turunan tidak membaca parameter | tes "tidak ada angka desain tertulis langsung" pada artefak turunan |
| Skrip pembangun menimpa dokumen sumber | masukan dan keluaran satu berkas | keluaran ke folder turunan; sumber tidak pernah ditimpa |
| Rasio kapasitas penggerak disebut "faktor keamanan" | istilah longgar | faktor keamanan hanya untuk kekuatan terhadap batas material; rasio kapasitas disebut "margin" |
| Keluaran turunan basi setelah parameter berubah | tidak ada cek hash keluaran | validator membandingkan hash parameter yang tertanam di keluaran |

### Yang biasanya belum ada di tahap konsep

Paket konsep umumnya belum memuat rincian antarmuka dan pendukung. Daftar cek umumnya ada di skill
`gambar-kerja-terukur` (dikelompokkan per fungsi: aliran bahan, penyetelan, transmisi daya, struktur,
pelindung, utilitas, suaian, celah). Paket tidak naik ke gambar kerja selama butir yang relevan kosong tanpa alasan.

## Daftar cek umum untuk proyek tahap konsep

Pola ini berlaku untuk proyek mesin mana pun yang masih di tahap konsep. Tiap butir diisi per proyek di workspace proyek,
bukan di repo ini:

| Artefak | Tahap konsep umumnya | Tanda sudah naik tahap |
|---|---|---|
| Dokumen konsep + berkas parameter + skrip hitung + tes | ada, dan skrip menghasilkan angka yang sama dengan berkas hasil | tes hijau dan hash parameter cocok |
| Model CAD, gambar kerja, BOM berharga | belum ada | daftar cek per fungsi lengkap atau beralasan |
| Simulasi terkalibrasi (DEM, FEA) | belum ada | ada data uji untuk kalibrasi (D-004) |
| Uji fisik | belum ada | prosedur, alat ukur, dan kalibrasi alat tercatat |

## Implikasi untuk MiganMecan

- Lima tingkat status (D-002, dikunci) dipakai di semua skill dan di `src/miganmecan/nilai.py`.
- Gerbang bertahap jadi skill `gerbang-naik-skala`; daftar cek per fungsi jadi bagian skill `gambar-kerja-terukur`.
- Hukum Little, Monte Carlo celah, dan luncur bidang miring masuk antrean kalkulator.
- Belum diuji: apakah model laju barang diskret cocok dengan mesin nyata (butuh uji bangku).
