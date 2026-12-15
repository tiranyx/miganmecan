---
id: D-003
jenis: keputusan
judul: Rumah kode kalkulator
status: aktif
cluster: inti
terkait: [RISET-002, D-001]
dibuat: 2026-12-13
diubah: 2026-12-16
---

# Rumah kode kalkulator

## Konteks

Kalkulator yang menyertai metode perlu tersedia sebagai kode yang dapat diperiksa dan diuji dari repo publik.
Bila fungsi yang sama juga dipakai upstream, pemilik implementasinya perlu jelas agar hasil dan API tetap selaras.

## Keputusan

- Tetapkan satu sumber utama per modul dan catat salinan yang perlu diselaraskan.
  Simpan metode, skill, dan kartu peran dalam MiganMecan.
- Distribusi publik kalkulator ada di `src/miganmecan/`, dengan tes di `tests/unit/`. Rujuk modul itu
  dalam contoh yang harus dapat dijalankan dari repo ini.
- Modul dasar `mekanik`, `conveyor`, `listrik`, `las`, dan `nilai` juga dirawat upstream. Selama
  kedua salinan dipakai, selaraskan perbaikan perilaku dan tes regresinya pada keduanya.
- Pemeriksa dan kalkulator baru, termasuk `lembar`, `pengadaan`, `sampel`, dan `daftar_io`, dirawat
  di sini sampai ada keputusan pemindahan. Saat itu, sediakan jalur migrasi API dan uji paritas sebelum
  mengganti salinan dengan dependensi yang tersedia bagi pengguna publik.
- Gunakan adaptor untuk operasi CAD dan STEP. Periksa hasil ekspor melalui uji banding sebelum menjadikannya
  sumber gambar fabrikasi. Lihat [D-001](D-001-tumpukan-alat-cad-dan-hi.md).

## Verifikasi

Jalankan tes unit dan pemeriksaan evaluasi sesuai [README](../../README.md). Untuk perubahan rumus atau penilai,
gunakan runner mutasi dan cek bahwa tes menangkap perubahan perilaku. Bila dua salinan aktif, sampel sintetis
yang sama harus menghasilkan nilai dalam toleransi yang ditentukan.
