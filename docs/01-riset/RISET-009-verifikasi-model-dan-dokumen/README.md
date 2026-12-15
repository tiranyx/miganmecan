---
id: RISET-009
jenis: riset
judul: Metode verifikasi model, umpan, dan dokumen teknik
status: draft
cluster: evaluasi
terkait: [RISET-007, RISET-008, FUNGSI-laju-umpan-manual-dan-ba, FUNGSI-uji-berdampak-gerbang-in]
dibuat: 2026-12-14
diubah: 2026-12-16
---

# Metode verifikasi model, umpan, dan dokumen teknik

Metode berikut membantu menyaring kapasitas, memeriksa model, dan menyiapkan gambar kerja.
Bukti yang tersedia di repo ditunjukkan dengan nama fungsi atau skill. Metode lain perlu diuji
pada konfigurasi yang akan digunakan.

| # | Metode | Pemeriksaan atau tindak lanjut |
|---|---|---|
| 1 | Pisahkan kapasitas dudukan dari laju umpan efektif tangan. Laju teori mengikuti batas yang lebih rendah. | `umpan_manual` dan `test_umpan_manual.py`; ukur siklus operator pada pilot |
| 2 | Jalankan gerbang yang terdampak menurut sidik masukan, perintah, dan dependensi. Simpan hasil secara atomik. | `uji_berdampak` dan skill `uji-hanya-yang-terdampak` |
| 3 | Kaitkan tiap turunan dengan sidik sumbernya dan cek apakah revisi itu masih berlaku sebelum serah terima. | catat sumber pada manifest turunan |
| 4 | Periksa jejak setiap benda sebelum menghitung laju. Tandai lonjakan kecepatan, keadaan akhir yang salah, dan penempatan umpan yang bertumpuk. | validasi aturan jarak taruh dan konsistensi jumlah benda |
| 5 | Periksa bukaan, akses badan, dan jalur jangkau lain terhadap zona bahaya. Catat risiko sisa. | `celah_tangan` dengan tabel pengguna; lihat rujukan standar di bawah |
| 6 | Periksa lubang setiap bagian terhadap diameter as dan penghalang di jalur lepas. Pertimbangkan rakitan yang dapat dilepas jika akses servis terbatas. | `susunan_as` dan `test_susunan_as.py` |
| 7 | Uji panduan rakit dengan pertanyaan dari pembaca independen. Catat halaman membingungkan dan ulangi uji sesudah perbaikan. | skill `paket-gambar-dua-lapis` |
| 8 | Ulangi cek yang terdampak oleh perubahan dan gunakan ulang bukti lama bila masukan yang relevan tetap sama. | skill `uji-hanya-yang-terdampak` |
| 9 | Cek paritas ekspor 3D per grup, kotak batas, elemen geometri, dan satuan. Tetapkan toleransi sebelum ekspor. | bandingkan dengan spesifikasi dan sidik model sumber |
| 10 | Cocokkan model simulator dengan revisi CAD dan catat asumsi fisikanya. Periksa jejak sebelum memakai simulasi untuk latihan umpan. | skill `tingkat-simulasi-mesin` |
| 11 | Untuk koreksi lewat gambar beranotasi, catat keputusan, dokumen yang terdampak, dan urutan penerapannya. | tinjau konsistensi model dan dokumen |
| 12 | Ukur waktu tunggu dan biaya komputasi secara terpisah. Batasi kerja turunan pada keluaran yang dibutuhkan dan berikan brief yang relevan. | catat hasil per tahap |
| 13 | Tetapkan posisi serta arah hadap operator sebelum memberi label kiri atau kanan. Gunakan pemetaan untuk menerjemahkan label model beku. | `sisi_operator` dan `test_sisi_operator.py` |
| 14 | Jika label berubah, periksa dulu apakah geometri dan angka tetap sama sebelum menggunakan ulang sertifikat. Catat sidik berkas yang ditinjau. | cek masukan yang memengaruhi klaim |
| 15 | Daftarkan revisi model yang sah bagi setiap tampak ketika dokumen memakai beberapa model sumber. | cek referensi render terhadap daftar tersebut |
| 16 | Cocokkan render dengan model per bagian dan cek jumlah benda yang terlihat. | tinjau bagian kecil selain bentuk keseluruhan |
| 17 | Pisahkan nama tampil dari kunci data. | verifikasi pemetaan nama saat merender dan memeriksa dokumen |
| 18 | Gunakan kembali generator panduan dengan skema yang sama dan konfigurasi terpisah. Bekukan masukan sebelum membangun dokumen. | cek sidik awal dan akhir build |
| 19 | Saat menyaring data harga, bedakan kode inventaris dan indikator harga. | uji contoh sintetis yang sah dan yang harus disaring |
| 20 | Beri status DRAF dan tandai butir yang belum lengkap untuk ditinjau. | catat persetujuan sebelum menerbitkan gambar kerja |
| 21 | Kunci kriteria simulasi sebelum melihat hasil. Nilai laju keluar terhadap target umpan agar penahanan masukan tetap terlihat. | `kriteria_sim` dan skill `tingkat-simulasi-mesin` |
| 22 | Untuk mengukur siklus tangan lewat simulator, periksa kesesuaian jam simulasi dengan jam nyata, keutuhan jejak input, dan durasi minimum yang didaftarkan. | validasi terhadap pengukuran operator sebelum menggunakan hasil sebagai bukti |
| 23 | Bila pemindai memberi positif palsu untuk artefak pihak ketiga, tinjau pengecualian per berkas dan sidik. Perubahan berikutnya tetap diperiksa. | uji bahwa pengecualian berhenti berlaku ketika isi berubah |
| 24 | Periksa cakupan tiap mesin ketika paket memuat beberapa konfigurasi. | cocokkan tampak dan langkah yang tersedia dengan daftar kebutuhan masing-masing |

## Pelindung dan rujukan fungsi

Untuk bukaan pelindung, pasok tabel dari edisi berlisensi yang berlaku. Pilih aturan sesuai bentuk,
ukuran, dan cara jangkau. [ISO 13857:2019](https://www.iso.org/standard/69569.html)

- [Laju umpan manual](../../06-fungsi/FUNGSI-laju-umpan-manual-dan-ba.md)
- [Uji terdampak](../../06-fungsi/FUNGSI-uji-berdampak-gerbang-in.md)
- [Celah tangan pelindung](../../06-fungsi/FUNGSI-celah-tangan-pelindung-v.md)
- [Susunan bagian pada as](../../06-fungsi/FUNGSI-susunan-bagian-pada-as.md)
