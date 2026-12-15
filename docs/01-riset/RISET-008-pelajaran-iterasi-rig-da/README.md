---
id: RISET-008
jenis: riset
judul: Metode pemeriksaan rig dan simulasi mesin
status: aktif
cluster: inti
terkait: [RISET-006, RISET-007]
dibuat: 2026-12-14
diubah: 2026-12-16
---

# Metode pemeriksaan rig dan simulasi mesin

Periksa geometri, sumber masukan, dan batas tiap model sebelum menggunakan hasilnya untuk membuat gambar.
Fungsi yang disebut di bawah diuji dengan hitungan, oracle independen, atau relasi metamorfik dalam
`tests/unit/test_putaran8.py`, `test_putaran9.py`, dan `test_putaran10.py`.

| # | Metode | Pemeriksaan yang tersedia |
|---|---|---|
| F1 | Bekukan spesifikasi dan model sebelum membangkitkan turunan. Periksa persetujuan, paritas model dan daftar bagian, tabrakan, kriteria simulasi, butir terbuka, dan sumber gambar. | skill `gerbang-model-beku` |
| F2 | Daftarkan kondisi lulus sebelum simulasi. Tetapkan sapuan gerak, durasi dan pemanasan, cakupan ukuran umpan, batas macet, pertumbuhan antrean, laju, dan toleransi pengulangan. | `kriteria_sim` dan skill `tingkat-simulasi-mesin` |
| F3 | Untuk rol bergigi atau berulir, periksa selubung, fase relatif, dan celah sepanjang sumbu sesuai geometri serta penggeraknya. | `geometri_rol`, rincian di bawah |
| F4 | Pada roda gigi lurus sama dengan jumlah gigi `z` dan modul `m`, sisakan jarak sumbu setidaknya `m·z`. Periksa lingkaran ujung pasangan pada bidang yang sama. | `transmisi.cek_pasangan_sama`, `pilih_pasangan_sama`, `tumpang_selubung_gigi_mm` |
| F5 | Cek simpangan saat segmen datar menempel pada heliks. Untuk sudut kecil, simpangan bidang lewat dua ujung dan tengah busur tumbuh mendekati pangkat tiga sudut. Sagitta busur untuk jalur lurus tumbuh mendekati kuadrat, dan simpangan bidang tegak sumbu mendekati linear. | `geometri_rol.simpangan_bidang_heliks_m`, `sagitta_busur_m`, `simpangan_tegak_sumbu_m` |
| F6 | Tentukan arah ulir mur dari sudut pandang ujung mur. Periksa potensi mur mengendur pada semua bentuk perlambatan paksa dan tentukan penahan yang disetujui pemasok. | `transmisi.ulir_mur_pisau`, `arah_dilihat_dari_sisi_lain` |
| F7 | Cocokkan tinggi sikat dengan sebaran puncak dari ukuran benda terkecil hingga terbesar. Bila sebaran melebihi lentur bulu yang diizinkan, hitung rentang setelan atau pilah ukuran. | `geometri_rol.tinggi_puncak_di_jepit_m` dan `cek_tinggi_sikat` untuk dua rol sejajar |
| F8 | Isi faktor maju rol atau ulir secara eksplisit. Peroleh dari gerak yang diukur selama umpan tunak, lalu rekam status faktor bersama estimasi waktu tinggal dan kapasitas. | `conveyor.kecepatan_maju_m_per_s` dan skill `tingkat-simulasi-mesin` |
| F9 | Lebar jalur di bawah dua kali ukuran benda terkecil menghalangi pasangan berdampingan. Uji juga jepitan serong, bentuk pemandu, dan lolosnya benda terbesar. | `geometri_rol.cek_lebar_jalur` menguji syarat geometri |
| F10 | Bedakan akses lewat bukaan, jangkauan lewat sisi lain, akses badan, dan bahaya jepit. Pilih cara penilaian sesuai bahaya. | `celah_tangan` untuk bukaan dengan tabel dari pemanggil |
| F11 | Susun lembar teknik dan panduan rakit dari spesifikasi beku yang sama. Periksa cakupan ukuran, keterbacaan bagi tukang, dan potongan gambar. | skill `paket-gambar-dua-lapis` dan `gambar-kerja-terukur` |
| F12 | Ukur fitur dan objek CAD pada tingkat yang sesuai. Kotak batas sebuah primitif material dapat mewakili permukaan dalam pipa, sehingga diameter luar dan dalam perlu dicek terpisah. | skill `cek-geometri-vs-hitung` |
| F13 | Cek torsi penggerak untuk memutar beban dan menahan macet secara terpisah. Gunakan efisiensi dan rating katalog sesuai kondisi dan catat asumsi kejutan beban. | `mekanik.torsi_keluar_reduktor_nm`, `torsi_macet_reduktor_nm`, `jumlah_reduktor_min`, `listrik.anggaran_arus_start_bergiliran_a` |
| F14 | Bedakan jasa dari barang, izinkan pecahan pada satuan ukur, dan pisahkan harga daftar dari penawaran serta faktur. | `pengadaan` dan skema CSV-nya |

## Geometri rol dan roda gigi

Untuk rol yang dapat mencapai semua fase relatif, jarak sumbu harus menampung selubung ujung kedua rol beserta celah.
Hal itu berlaku untuk motor terpisah, kemungkinan kopling selip, dan dua heliks searah pada rol berputar berlawanan.
Fase relatif heliks searah berubah menurut posisi memanjang dan mencakup satu putaran dalam setengah kisar.
Gunakan `cek_rol_terpisah`, `fase_relatif_di_z`, dan `jarak_ujung_min_sepanjang_sumbu_m`.

Pada kopel fase tetap dengan selubung tumpang, sediakan diameter akar agar inti dan segmen gigi ikut diperiksa.
Nilai `lolos=None` meminta bukti tambahan, misalnya pengukuran CAD untuk heliks berlawanan arah. Periksa lebar gigi,
lendutan, dan galat fabrikasi pada geometri nyata. Celah sepenampang pada heliks perlu dikoreksi ke celah normal
dengan sudut heliks atau diukur langsung di CAD.

Untuk pasangan roda gigi sama, perubahan jarak sumbu `Δa` mengubah kelonggaran tangensial dengan pendekatan
`2·Δa·tan(α)`. Longgar nol ditandai untuk diperiksa terhadap kebutuhan rakitan. Pasok deret `modul_mm` dari katalog
pembuat atau standar berlisensi yang berlaku. [ISO 54:1996](https://www.iso.org/standard/22644.html),
[DIN 780-1](https://www.dinmedia.de/de/norm/din-780-1/710428)

## Pelindung dan batas pemakaian

Gunakan tabel yang sesuai dengan bentuk dan cara jangkau. Pemanggil memasok edisi, sumber, status bukti,
dan batas akses badan pada `TabelJarakAman`. Orang kompeten memeriksa cakupan tabel dan risiko sisa.
[ISO 13857:2019](https://www.iso.org/standard/69569.html)

Gunakan prosedur penilaian celah minimum untuk bahaya jepit pada bagian tubuh yang relevan. Evaluasi
bahaya tarik-masuk pada rol secara terpisah. [ISO 13854:2017](https://www.iso.org/standard/66459.html)

Uji fisik masih diperlukan untuk mengetahui waktu tinggal, lentur sikat, macet, arus dan torsi awal,
serta perilaku pengikat saat pengereman. Untuk menilai manfaat pembekuan model, catat jumlah pekerjaan
turunan yang perlu dibangun ulang.
