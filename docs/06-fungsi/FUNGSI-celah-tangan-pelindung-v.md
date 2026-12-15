---
id: FUNGSI-celah-tangan-pelindung-v
jenis: fungsi
judul: Celah tangan pelindung vs jarak aman
status: draft
cluster: kalkulator
terkait: [RISET-009, SKILL-fungsi-keselamatan-mesin]
dibuat: 2026-12-15
diubah: 2026-12-16
---

# Fungsi — Celah tangan pelindung vs jarak aman

## Tujuan (satu kalimat)

Bandingkan jarak ke zona bahaya atau cari bukaan terbesar berdasarkan tabel yang berlaku, dengan sumber dan
status bukti dari pemanggil. [ISO 13857:2019](https://www.iso.org/standard/69569.html)

## Input

- `bentuk` (`str`): bentuk bukaan, salah satu `"celah"`, `"persegi"`, atau `"bulat"` (`BENTUK`).
- `e_mm` (`float`, `> 0`): ukuran bukaan dalam milimeter (lebar celah, sisi persegi, atau diameter lubang bulat).
- `jarak_bahaya_mm` (`float`, `>= 0`): jarak dari bukaan pelindung ke titik bahaya dalam milimeter.
- `tabel` (`TabelJarakAman`, wajib diisi, tidak ada bawaan):
  - `baris`: tuple `BarisTabel(e_maks_mm, sr_mm, celah_pendek=None)` dengan `e_maks_mm` naik tegas, `sr_mm` berisi ketiga bentuk (`>= 0`, tidak turun antarbaris), dan `celah_pendek` opsional `(panjang_celah_maks_mm, sr_mm)` dengan panjang `> 0` dan `sr <= sr_mm["celah"]`.
  - `akses_badan_mm`: dict batas akses badan (`> 0`) untuk ketiga bentuk.
  - `sumber`: teks tidak kosong yang menyebut sumber tabel (misalnya edisi standar ISO 13857 yang dibeli).
  - `status`: salah satu nilai pada `miganmecan.nilai.STATUS`.
- `panjang_celah_mm` (`float | None`, bawaan `None`, hanya untuk `cek_bukaan` dengan `bentuk="celah"`): panjang celah untuk aturan celah pendek; wajib `>= e_mm`.
- Semua angka wajib `int`/`float` sungguhan dan terhingga (`bool`, `nan`, `inf` ditolak).

## Output

- `validasi_tabel(tabel)` -> `None`: lolos tanpa galat bila tabel sah; mengangkat `ValueError` bila ada aturan tabel yang dilanggar.
- `cek_bukaan(bentuk, e_mm, jarak_bahaya_mm, tabel, panjang_celah_mm=None)` -> `dict` dengan kunci:
  - `vonis`: `"akses_badan"` (didahulukan bila `e_mm > akses_badan_mm[bentuk]`), `"di_luar_tabel"` (di atas baris terakhir tabel), `"lulus"` (`jarak >= sr`), atau `"gagal"` (`jarak < sr`).
  - `sr_mm`: jarak aman minimum dari tabel (mm), atau `None` untuk `"akses_badan"` / `"di_luar_tabel"`.
  - `selisih_mm`: `jarak_bahaya_mm - sr_mm`, atau `None` bila `sr_mm` adalah `None`.
  - `baris`: indeks baris tabel pertama yang `e_mm <= e_maks_mm`, atau `None`.
  - `status`, `sumber`: diteruskan dari `tabel`.
  - `pesan`: satu kalimat Bahasa Indonesia sederhana yang menjelaskan vonis.
- `celah_maks_untuk_jarak(bentuk, jarak_bahaya_mm, tabel)` -> `dict` dengan kunci `e_maks_mm`, `baris`, `status`, `sumber`: `e_maks_mm` baris terakhir yang `sr_mm[bentuk] <= jarak_bahaya_mm` dibatasi `min(e_maks, akses_badan_mm[bentuk])`, tanpa aturan celah pendek (`None` bila tidak ada baris yang memenuhi).

## Dependensi (fungsi lain, layanan, rahasia yang dibutuhkan — sebut namanya saja)

- `miganmecan.nilai.STATUS` (daftar status bukti angka).
- Pustaka standar Python saja (`dataclasses`, `math`, `typing`). Tidak ada layanan luar atau rahasia.

## Error & batas

- Pilih `tabel` dari standar berlisensi yang berlaku untuk cara jangkau dan geometri ini. Lengkapi sumber dan
  status pada masukan. Untuk bahaya jepit, gunakan penilaian celah minimum secara terpisah.
  [ISO 13854:2017](https://www.iso.org/standard/66459.html)
- `ValueError` untuk tabel tidak sah (kosong, `e_maks_mm` tidak naik tegas, `sr_mm` turun/negatif/kurang bentuk, `celah_pendek` panjang `<= 0` atau `sr` lebih besar dari `sr_mm["celah"]`, `akses_badan_mm <= 0` atau kurang bentuk, `sumber` kosong, `status` di luar `STATUS`) maupun masukan salah (bentuk asing, angka non-numerik/`bool`/`nan`/`inf`, `e_mm <= 0`, `jarak_bahaya_mm < 0`, `panjang_celah_mm` untuk bukan `"celah"` atau `< e_mm`).
- Aturan `celah_pendek` hanya dipakai di `cek_bukaan`, tidak di `celah_maks_untuk_jarak`.
- Keluaran berstatus DRAF untuk ditinjau orang kompeten keselamatan mesin.

## Lokasi kode

`src/miganmecan/celah_tangan.py`

## Test

`tests/unit/test_celah_tangan.py`: 21 tes unit (lookup baris dan batas atas inklusif, akses badan didahulukan, di luar tabel, celah pendek, validasi tabel, pencarian bukaan maksimum, dan jaminan tidak ada tabel bawaan di modul).

## Contoh pemakaian

```python
from miganmecan.celah_tangan import (
    BarisTabel,
    TabelJarakAman,
    cek_bukaan,
    celah_maks_untuk_jarak,
)

# SINTETIS: invented values to demonstrate the table interface.
tabel_contoh = TabelJarakAman(
    baris=(
        BarisTabel(e_maks_mm=5, sr_mm={"celah": 10, "persegi": 5, "bulat": 5}),
        BarisTabel(
            e_maks_mm=20,
            sr_mm={"celah": 100, "persegi": 80, "bulat": 60},
            celah_pendek=(50, 40),
        ),
    ),
    akses_badan_mm={"celah": 150, "persegi": 200, "bulat": 200},
    sumber="SINTETIS: tabel contoh",
    status="asumsi",
)

hasil = cek_bukaan("celah", 15, 120, tabel_contoh)
# hasil["vonis"] == "lulus", hasil["sr_mm"] == 100.0, hasil["selisih_mm"] == 20.0

maks = celah_maks_untuk_jarak("celah", 120, tabel_contoh)
# maks["e_maks_mm"] == 20.0, maks["baris"] == 1
```
