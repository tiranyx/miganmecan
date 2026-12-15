---
id: FUNGSI-sisi-operator-kiri-kanan
jenis: fungsi
judul: Sisi operator: kiri kanan dari posisi orang
status: aktif
cluster: kalkulator
terkait: [RISET-009]
dibuat: 2026-12-14
diubah: 2026-12-14
---

# Fungsi — Sisi operator: kiri kanan dari posisi orang

## Tujuan (satu kalimat)

Menetapkan "kiri" dan "kanan" dari posisi dan arah hadap operator, lalu mengecek setiap nama bagian yang memuat kata sisi terhadap letak geometrinya.

## Input

- `titik`, `posisi_operator` (`(x, y)` mm, denah, z ke atas): titik yang dinilai dan tempat operator berdiri.
- `arah_hadap` (`(dx, dy)`): arah wajah operator, tidak boleh vektor nol. Panjangnya tidak berpengaruh.
- `toleransi_mm` (`float`, bawaan `0`): pita di sekitar garis tengah operator yang dihitung "tengah", wajib `>= 0`.
- `bagian`: deret `(nama, (x, y))`, misalnya titik pusat tiap bagian di denah.
- Semua angka wajib nyata dan terhingga; `bool` ditolak.

## Output

- `sisi(titik, posisi_operator, arah_hadap, toleransi_mm=0)` -> `"kiri" | "kanan" | "tengah"`.
  Rumus: `v = titik - posisi`, jarak bertanda = `(d.x * v.y - d.y * v.x) / |d|`; positif = kiri.
  Contoh hitung tangan: operator di (0, 0) menghadap +x, titik (0, 100) -> `1*100 - 0*0 = 100` -> kiri.
  Operator di ujung lain (1000, 0) menghadap -x, titik yang sama -> `-100` -> kanan.
- `label_sisi(nama)` -> `"kiri" | "kanan" | None`: membaca kata utuh kiri/kanan/left/right; nama dengan dua sisi atau tanpa sisi -> `None` ("kiriman" bukan label).
- `tukar_label(nama)` -> `str`: menukar kata sisi dengan huruf besar-kecil tetap ("Sikat_Kiri_1" -> "Sikat_Kanan_1").
- `cek_label(bagian, posisi_operator, arah_hadap, toleransi_mm=0)` -> daftar `{"nama", "label", "geometri"}` untuk setiap bagian yang labelnya bertentangan dengan letaknya. Bagian berlabel yang jatuh di garis tengah ikut dihitung salah.

## Dependensi (fungsi lain, layanan, rahasia yang dibutuhkan — sebut namanya saja)

Tidak ada. Hanya pustaka standar Python.

## Error & batas

- `ValueError` untuk titik yang bukan pasangan 2 angka, angka tak terhingga, `bool`, arah hadap nol, atau toleransi negatif.
- Bekerja di denah (2D). Untuk label atas/bawah atau depan/belakang dibutuhkan fungsi lain.
- Konvensi harus ditulis sekali per mesin (posisi + arah hadap operator) dan dipakai semua dokumen. Bila model lama memakai aturan sebaliknya, terjemahkan namanya dengan `tukar_label`, jangan ekspor ulang model: ekspor ulang mengubah sidik berkas yang sudah dipin oleh salinan turunan.

## Lokasi kode

`src/miganmecan/sisi_operator.py`

## Test

`tests/unit/test_sisi_operator.py`: 11 tes, ditulis merah dulu. Lima mutan cepat (tanda dibalik, `<=` jadi `<`, jarak tanpa dibagi panjang arah, label ganda diterima, label di garis tengah dilewati) semuanya terbunuh.

## Contoh pemakaian

```python
from miganmecan.sisi_operator import cek_label, tukar_label

bagian = [("sikat_kiri", (0, 100)), ("sikat_kanan", (0, 100)), ("panel", (0, 0))]
cek_label(bagian, posisi_operator=(0, 0), arah_hadap=(1, 0))
# [{'nama': 'sikat_kanan', 'label': 'kanan', 'geometri': 'kiri'}]

# model beku dengan aturan lama: terjemahkan nama, bukan ekspor ulang
baru = [(tukar_label(n), p) for n, p in bagian]
```
