---
name: uji-hanya-yang-terdampak
description: Pakai setelah perubahan kecil pada parameter, kode, atau dokumen agar hanya gerbang pemeriksaan yang terdampak yang dijalankan ulang.
id: SKILL-uji-hanya-yang-terdampak
jenis: skill
judul: uji-hanya-yang-terdampak
status: aktif
cluster: evaluasi
terkait: [FUNGSI-uji-berdampak-gerbang-in, SKILL-gerbang-model-beku, SKILL-soal-emas-dan-metamorfik, D-006]
dibuat: 2026-12-14
diubah: 2026-12-14
---

# uji-hanya-yang-terdampak

## Kapan dipakai

Pakai skill ini setiap kali melakukan revisi kecil pada proyek mesin atau perpustakaan kalkulator yang memiliki banyak gerbang pemeriksaan.
Jangan mengulang seluruh rangkaian simulasi, render, atau audit dari nol bila hanya sebagian kecil masukan yang berubah.

### Pembanding alat

Empat alat pembanding sudah ditinjau sebelum memilih pendekatan ini:

- `make`: umum dipakai, tetapi bergantung pada stempel waktu (`mtime`) dan rawan beda perilaku di Windows.
- `doit`: memeriksa status terbaru lewat hash MD5 berkas ketergantungan (file-dep up-to-date check), namun menambah dependensi Python luar.
- `snakemake`: kuat untuk alur data besar, tetapi terlalu berat untuk registri gerbang kecil.
- `dvc`: lengkap untuk versi data dan pipeline, namun butuh pemasangan dan struktur proyek tambahan.

Alat kecil `miganmecan.uji_berdampak` dipilih karena memakai pustaka standar Python saja.
Alat ini bebas dependensi luar, berjalan mulus di Windows, dan memakai sidik SHA-256 isi berkas, bukan `mtime`.

## Langkah

1. Daftarkan setiap gerbang pemeriksaan dalam satu berkas registri JSON.
   Untuk tiap gerbang, tulis `id`, `perintah`, pola berkas `masukan`, dan daftar gerbang hulu di `bergantung`.
2. Kumpulkan beberapa perbaikan kecil dalam satu gelombang sebelum menjalankan gerbang ulang.
   Menjalankan gerbang untuk tiap suntingan satu baris membuang waktu tanpa menambah kejelasan.
3. Jalankan mode rencana dulu (`--rencana`) untuk memastikan daftar gerbang terdampak masuk akal.
   Sebuah gerbang hanya berjalan ulang bila berstatus `baru`, `gagal_sebelumnya`, `masukan_berubah`, `perintah_berubah`, atau `hulu_dijalankan`.
4. Simpan gerbang mahal di balik cache `uji_berdampak`.
   Gerbang mahal mencakup simulasi, render, uji mutasi, dan tinjauan otomatis.
   Jika perubahan tidak menyentuh berkas masukan gerbang mahal itu, pakai ulang hasil cache beserta sidik SHA-256 sebagai bukti.
5. Arahkan uji mutasi hanya ke fungsi atau modul yang benar-benar berubah.
   Jangan mengulang uji mutasi pada fungsi yang sidik berkasnya tidak bergeser.
6. Jalankan `python -m miganmecan.uji_berdampak <registri.json> --akar <folder>` dan pastikan kode keluar `0`.

## Verifikasi

- Jalankan `--rencana` setelah semua gerbang hijau.
  Semua gerbang harus berstatus `sama` dan tidak ada yang dijadwalkan jalan.
- Ubah satu berkas masukan milik satu gerbang saja.
  Pastikan hanya gerbang itu dan gerbang hilirnya yang berjalan, sementara gerbang independen tetap `sama`.
- Periksa berkas cache JSON (`.uji_berdampak/cache.json`).
  Setiap gerbang yang lulus harus menyimpan `sidik` 64 karakter, `perintah`, `rc: 0`, dan `waktu` UTC.
- Uji juga kasus hulu gagal: gerbang hilir harus dilewati dengan alasan `hulu_gagal`, lalu berjalan kembali setelah hulu diperbaiki.

## Jebakan yang sudah diketahui

- **Pola `masukan` tidak lengkap**: bila berkas konfigurasi atau templat lupa didaftarkan, perubahannya tidak memicu ulang gerbang.
- **Lupa mencatat ketergantungan `bergantung`**: gerbang hilir bisa memakai berkas keluaran lama bila urutan hulu-hilir tidak ditulis.
- **Mengandalkan `mtime`**: menyalin berkas atau pindah cabang git mengubah waktu ubah walau isi sama; selalu pakai sidik SHA-256.
- **Menjalankan semua gerbang setelah edit satu kata**: kumpulkan perbaikan kecil dulu, lalu jalankan satu putaran gerbang berdampak.
- **Menguji mutasi seluruh repo untuk satu fungsi**: batasi uji mutasi ke fungsi yang diubah agar waktu umpan balik tetap singkat.
