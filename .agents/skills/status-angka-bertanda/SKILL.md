---
name: status-angka-bertanda
description: Pakai setiap kali menulis, menyalin, atau menghitung angka desain mesin; tiap angka wajib bersatuan, berstatus (target, asumsi, hitung, kalibrasi, ukur) dan bersumber, dan status hasil hitung mengikuti masukan terlemah.
id: SKILL-status-angka-bertanda
jenis: skill
judul: Status angka bertanda
status: draft
cluster: inti
terkait: [RISET-003]
dibuat: 2026-12-13
diubah: 2026-12-14
---

# Status angka bertanda

## Kapan dipakai
Selalu: spesifikasi, laporan hitung, BOM, gambar, laporan simulasi, pesan "selesai".

## Tangga status
| Status | Arti | Naik dengan |
|---|---|---|
| `target` | yang ingin dicapai pemilik | tidak naik; target bukan hasil |
| `asumsi` | perkiraan, nilai katalog belum dicek, angka dari chat | sumber primer atau ukur |
| `hitung` | keluaran kalkulator teruji dari masukan non-asumsi | ukur |
| `kalibrasi` | model dicocokkan ke data ukur, divalidasi di data terpisah, rentang berlaku tertulis | ukur langsung |
| `ukur` | hasil ukur nyata: alat, tanggal, sampel, n, pengukur tercatat | ulangi ukur |

Aturan turunan (`miganmecan.nilai.status_turunan`, D-002 amandemen 14 Des 2026): hasil **tidak pernah lebih kuat dari
masukan terlemah**. Ada masukan `target`/`asumsi` → hasil `asumsi`; selain itu, `kalibrasi` hanya bila **semua** masukan
`kalibrasi` atau `ukur` dan minimal satu `kalibrasi` (berlaku hanya di rentang kalibrasinya); selain itu → `hitung`
(misalnya `hitung` + `kalibrasi` → `hitung`). Hitungan tidak pernah menghasilkan `ukur`. Nilai `kalibrasi` dan `ukur` wajib bersumber.

## Langkah
1. Tulis angka sebagai baris tabel: Besaran | Nilai | Satuan | Status | Sumber.
2. Besaran waktu dan kapasitas dinamai lengkap (`tinggal_total`, `kontak_aktif`, `transfer`; `isi_normal` vs `ruang_maks`).
3. Hitung lewat kalkulator (`Nilai`, `turunan`) supaya status ikut otomatis.
4. "Faktor keamanan" hanya untuk kekuatan terhadap batas material. Rasio kapasitas lain disebut "margin".

## Tes merah (wajib hijau)
- [ ] Tidak ada angka tanpa satuan.
- [ ] Tidak ada hasil berstatus `hitung` yang memakai masukan `asumsi`.
- [ ] Tidak ada `ukur` tanpa catatan pengukuran.
- [ ] Tidak ada `kalibrasi` tanpa data sumber, data validasi terpisah, dan rentang berlaku.
- [ ] Target tidak pernah ditampilkan sebagai hasil.
- [ ] Margin tidak disebut faktor keamanan.

## Alat & kalkulator
`miganpy.machine.quantity` (`Quantity`, `derived_status`, `derive`; label Indonesia di `LABEL_ID`), tes publik yang bisa diulang di `tests/unit/test_kalkulator.py` (`python -B -m unittest discover -s tests/unit -p "test_*.py"`). Selama MiganPy (monorepo Migan) belum terbit publik, salinan publik `src/miganmecan/nilai.py` di repo ini yang berlaku; ia sudah memakai kelima status.

## Keputusan
D-002 (dikunci pemilik 13 Des 2026): tingkat `kalibrasi` di antara `hitung` dan `ukur`.

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
