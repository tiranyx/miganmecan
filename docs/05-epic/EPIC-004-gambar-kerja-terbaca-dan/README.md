---
id: EPIC-004
jenis: epic
judul: Gambar kerja terbaca dan komponen mudah didapat
status: aktif
cluster: mekanik-dan-desain
terkait: [RISET-006]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# Gambar kerja terbaca dan komponen mudah didapat

## Tujuan
Paket gambar kerja yang bisa langsung dibaca bengkel dan BOM yang bisa dibeli dari pasar terdekat (RISET-006).
Ukurannya: pertanyaan tukang per lembar dan keberhasilan uji belanja, bukan jumlah halaman.

## Story
| # | Story | Kriteria terima | Status |
|---|---|---|---|
| 1 | Pemeriksa lembar (`lembar.cek_lembar`) | skala, kepala gambar, ≤ 12 balon/tampak, garis penunjuk tidak bersilangan, balon ↔ BOM; tes + mutan | selesai |
| 2 | Pemeriksa BOM (`pengadaan.cek_bom`, kelas A/B/C) | ≥ 2 sumber, harga bertanggal ≤ 90 hari, spesifikasi tidak kabur, B → pengganti, C → alasan | selesai |
| 3 | Generator lembar ezdxf menulis metadata lembar (judul, tampak, balon, dimensi) di samping PDF | `cek_lembar` jalan otomatis di T6; balon ditata mengikuti posisi titik | rencana |
| 4 | Uji baca tukang | pembaca (orang bengkel atau agen peran juru las/bubut) menulis cut list + daftar pertanyaan dari satu lembar; target ≤ 3 pertanyaan/lembar, cut list cocok dengan BOM | rencana |
| 5 | Uji belanja | 5 item acak dari BOM dicari orang lain hanya dari spesifikasinya; 5/5 ketemu dengan ≥ 2 sumber | rencana |
| 7 | Skema BOM resmi (CSV) + pembaca, kolom modul, jenis beli-pesan, cek ukuran stok terdekat, `kelas_ketersediaan` dihitung | `pengadaan.baca_csv` membaca contoh resmi tanpa pesan; kolom asing/`kelas` ditolak; angka ambigu dilaporkan, tidak ditebak | selesai (RISET-007) |
| 6 | Data ukuran umum pasar lokal (bantalan, sabuk, rantai, motor, profil) dengan sumber dan tanggal cek | berstatus `asumsi` sampai dicek pemasok; dipakai `komponen-mudah-didapat` | rencana |

## Batas
Lolos pemeriksa otomatis itu syarat perlu, belum cukup. Tanda tangan insinyur dan uji baca tetap wajib sebelum fabrikasi.
