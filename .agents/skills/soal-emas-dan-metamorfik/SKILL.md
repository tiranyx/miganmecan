---
name: soal-emas-dan-metamorfik
description: Use when writing or reviewing an evaluation problem for a MiganMecan skill or role: hand-calculated key, tolerance, allowed evidence status, metamorphic relations, and answer mutants the grader must reject (D-006).
id: SKILL-soal-emas-dan-metamorfik
jenis: skill
judul: Soal emas dan cek metamorfik
status: draft
cluster: inti
terkait: [D-006, EPIC-001]
dibuat: 2026-12-13
diubah: 2026-12-14
---

# Soal emas dan cek metamorfik

## Kapan dipakai
Saat menambah soal ke `evals/soal/` (terbuka) atau set tersembunyi, atau saat skill/peran baru butuh cara diukur.

## Langkah
1. Pilih satu fungsi kalkulator sebagai oracle (`modul.fungsi`). Belum ada fungsinya? Tulis dulu dengan tes merah.
2. Tulis soal dalam kalimat lugas. Sebut status tiap masukan: target, asumsi, hitung, atau ukur. Isi tiga medan per masukan:
   `masukan` (nilai dalam satuan dasar parameter: `_kw` kW, `_m` m, `_pa` Pa, dst.), `tertulis` (potongan teks persis dari soal,
   mis. `"7,5 kW"`, `"poros 0,06 m"`), dan `status_masukan`. Semua parameter fungsi oracle wajib diisi; nilai bawaan tidak boleh
   diam-diam terpakai.
3. `status_maks` wajib sama dengan turunan `status_masukan`, dari masukan terlemah (D-002, lima status): ada target/asumsi → `asumsi`; selain itu ada kalibrasi → `kalibrasi`; selain itu → `hitung`. (`ukur` tidak pernah keluar dari hitungan.) Masukan `kalibrasi` dan `ukur` wajib menyebut sumber.
4. Hitung kunci **dengan tangan**, tulis langkahnya di `hitung_tangan`, simpan angkanya di `kunci_tangan`. Jangan menyalin keluaran kalkulator.
5. Pilih `toleransi_rel`: 0,5 % untuk rumus tertutup; 0,1 % untuk hasil eksak (rpm sinkron).
6. Tambah relasi metamorfik yang pasti benar secara fisika: beban ×2 → ×2, panjang ×2 → ×16 untuk L⁴, diameter ×2 → ×8 untuk d³.
7. Sebut sumber rumus dengan nama (hubungan fisika, nama standar + bab), bukan salinan teks standar.
8. Fungsi oracle baru: daftarkan satuan keluarannya di `SATUAN_KELUARAN` (`evals/oracle.py`).
9. Jalankan `python -B -m evals periksa` sampai LULUS. `periksa` menolak soal yang:
   - satuannya beda dengan satuan keluaran oracle, atau beda dengan satuan yang diminta teks: "dalam mm", "dalam satuan
     kN·m", "(mm)", "[mm]", atau nama satuan yang ditulis lengkap ("dalam milimeter", "dalam newton meter" = N·m);
   - nilai masukannya tidak sama dengan potongan `tertulis` setelah satuan diurai (7,5 kW ≠ 7500; "1450 rpm" bukan kW),
     potongannya tidak ada di teks, masukan teksnya hanya cocok sebagian kata, atau memakai `_posisi`;
   - `status_maks`-nya bukan turunan `status_masukan`, status non-`hitung` yang dipakai tidak tersebut di teks, atau teks
     menyebut asumsi/target/kalibrasi tanpa masukan berstatus itu. Kata status dikenali dari awal kata, boleh berawalan
     di/ter/ber/me/meng/meny/per/peng: asumsi = asumsi, anggap, perkira, estimasi, taksir, kira-kira ("dianggap",
     "perkiraan"); target = target, sasaran; ukur = "terukur", "diukur", "pengukuran" (bukan "ukuran"). "tanggapan"
     tidak dihitung sebagai "anggap". Tidak dihitung: negasi sebelum ("belum diukur") atau sesudah ("kalibrasi belum
     ada/tidak tersedia/tidak dilakukan"), dan kalibrasi alat ("diukur dengan alat/instrumen/sensor/timbangan yang sudah
     dikalibrasi" = status ukur, bukan kalibrasi);
   - teks soal/hitung tangan/sumber rumusnya kosong;
   - memuat medan tak dikenal (medan resmi: `id, peran, judul, soal, fungsi_oracle, masukan, tertulis, status_masukan,
     satuan, toleransi_rel, status_maks, hitung_tangan, kunci_tangan, sumber_rumus, metamorfik, kunci_keluaran,
     sumber_data`), atau `sumber_data` {path, sha256} yang datanya sudah berubah.
   Potongan `tertulis` harus berdiri sendiri di teks (tidak menempel ke angka atau satuan lain), satu angka berkoma
   desimal per potongan, dan satu potongan hanya untuk satu masukan. Teks tepat di depan potongan tidak boleh berupa
   angka + spasi ("1 120 N": tulis "1120 N"; juga spasi sempit/tak-putus), tanda / × · * ÷, atau angka + x ("2 x 3 kN").
   Parameter tanpa satuan (`satuan_parameter(nama) == ""`): potongan wajib memuat kata, yaitu label ("efisiensi 0,9",
   "cosφ 0,85") atau benda yang dihitung ("4 kutub", "20 benda"), dan kata sesudahnya di teks tidak boleh %, persen,
   kata pengali/hitungan (pasang, kali, lusin, ribu, juta, rb, x) atau satuan ("2 pasang kutub" = 4 kutub).
   Satuan yang dikenal di potongan, selain simbol SI: Nm, kNm, detik, menit (×60 s), jam (×3600 s), dan "X per jam"
   (dibaca X/jam, mis. "2400 benda per jam").
10. `periksa` tidak pernah crash: data rusak (oracle bukan teks, kunci metamorfik yang bukan masukan, kunci oracle 0
    dengan relasi metamorfik, galat oracle di relasi) menjadi pesan "<id>: …".

## Verifikasi
- Harness gagal bila kunci diubah 2 % atau kalkulator dirusak 1 % (tes di `tests/unit/test_evals.py`).
- Penilai menolak semua jawaban rusak: nilai ×1000, meleset 3× toleransi, satuan salah, status dinaikkan, sumber kosong.

## Jebakan yang sudah diketahui
- Kunci yang disalin dari kalkulator membuat harness memeriksa dirinya sendiri: selalu hitung ulang dengan tangan.
- Relasi metamorfik dengan suku tetap (mis. waktu transfer ditambahkan) tidak proporsional: kosongkan relasinya.
- Soal set tersembunyi tidak pernah masuk repo publik; simpan di folder yang ditunjuk `MECAN_SET_TERSEMBUNYI`.
- `periksa` menangkap soal yang tidak konsisten, bukan pembuat soal yang sengaja berbohong dengan kalimat negasi
  ("bukan bantalan rol" lalu masukan `rol`). Soal set tersembunyi dibaca orang kedua sebelum dipakai.
- Nilai yang dihitung dari asumsi tetap berstatus `asumsi` di `status_masukan` ("50 kN, hitung dari beban asumsi").
- Tulis "belum diukur" / "belum dikalibrasi" bila status itu memang belum ada; negasi tidak dihitung sebagai status.
