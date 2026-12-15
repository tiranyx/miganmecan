---
id: RISET-006
jenis: riset
judul: Pemeriksaan keterbacaan gambar kerja dan ketersediaan komponen
status: aktif
cluster: mekanik-dan-desain
terkait: [SKILL-gambar-kerja-terukur, SKILL-dfm-bom-dan-biaya]
dibuat: 2026-12-13
diubah: 2026-12-16
---

# Pemeriksaan keterbacaan gambar kerja dan ketersediaan komponen

Paket fabrikasi perlu memberi informasi yang cukup untuk mengukur, membuat, merakit, dan memperoleh bagian.
Berikut pola kegagalan yang bisa dicari saat meninjau gambar dan BOM.

## Keterbacaan gambar

| # | Pola kegagalan | Pemeriksaan |
|---|---|---|
| K1 | Tampak tanpa skala | tulis skala di kepala gambar dan tiap tampak, lalu cek dengan `lembar.skala_sah` |
| K2 | Balon rapat dan garis penunjuk bersilang | batasi jumlah balon per tampak dan bagi tampak yang padat |
| K3 | Rakitan hanya memuat dimensi keseluruhan | beri dimensi fungsional per tampak dan ukuran fabrikasi di lembar tiap bagian |
| K4 | Kepala gambar, toleransi, atau simbol las hilang | cek medan `lembar.WAJIB_JUDUL`, toleransi umum, dan simbol per sambungan |
| K5 | Detail terlepas dari tampak induk | beri rujukan induk, skala, dan dimensi pada tampak detail |
| K6 | Lembar kerja sulit ditemukan | sediakan indeks lembar dan rujukan dari langkah rakit ke lembar terkait |

Rujukan menurut cakupan mencakup ISO 128 untuk penyajian, ISO 7200 untuk kepala gambar, ISO 5455 untuk skala,
ISO 2768 untuk toleransi umum, ISO 2553 untuk simbol las, dan ISO 6433 untuk rujukan bagian. Aturan keterbacaan
dan ambang dalam `lembar` adalah pilihan proyek MiganMecan yang dapat diperiksa di kode.

## Ketersediaan komponen

| # | Pola kegagalan | Pemeriksaan |
|---|---|---|
| P1 | Barang bekas dipakai tanpa informasi pengganti | tandai kelas C dan catat alasan pemilihan |
| P2 | Spesifikasi barang beli tidak bisa dicari atau dibandingkan | tulis ukuran, rating, dan standar atau spesifikasi katalog yang relevan |
| P3 | Sumber terbatas dan stok tidak bisa diandalkan | catat sumber dan lead time, siapkan alternatif untuk kelas B, dan beri justifikasi untuk kelas C |
| P4 | Harga katalog dipakai tanpa tanggal atau status | bedakan asumsi, penawaran, dan faktur serta periksa umur data |

## Bukti dan batas

`tests/unit/test_lembar_pengadaan.py` memeriksa skala, kepala gambar, balon, skema BOM, dan kelas ketersediaan.
Audit kecukupan dimensi bagian, uji baca tukang, dan uji pengadaan memerlukan pemeriksaan tersendiri. Lihat
[EPIC-004](../../05-epic/EPIC-004-gambar-kerja-terbaca-dan/README.md).
