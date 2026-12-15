---
id: FUNGSI-susunan-bagian-pada-as
jenis: fungsi
judul: Susunan bagian pada as
status: draft
cluster: kalkulator
terkait: [RISET-009]
dibuat: 2026-12-15
diubah: 2026-12-15
---

# Fungsi — Susunan bagian pada as

## Tujuan (satu kalimat)

Memeriksa kelonggaran lubang setiap bagian lepas terhadap diameter as serta mengecek apakah bagian itu bisa dilepas lewat ujung as yang terbuka tanpa membongkar as dari rangka mesin.

## Input

- `diameter_as_maks_mm` (`float`, `> 0`): diameter maksimum as dalam milimeter (nominal + simpangan atas).
- `elemen` (`Iterable[Elemen]`, tidak kosong): daftar `Elemen(nama, jenis, lubang_min_mm=None, diameter_mm=None)` yang diurutkan sepanjang as dari ujung `"A"` ke ujung `"B"`:
  - `jenis="lepas"`: bagian yang meluncur pada as (pisau, spacer, flens, sproket); wajib memiliki `lubang_min_mm > 0` (lubang minimum = nominal + simpangan bawah).
  - `jenis="tetap"`: penghalang tetap (bantalan duduk di rangka, hub press-fit, kerah dilas) yang menutup jalur lepas.
  - `jenis="bahu"`: bahu bertingkat pada as; wajib memiliki `diameter_mm > 0`, hanya bisa dilewati bila `lubang_min_mm > diameter_mm`.
- `celah_min_mm` (`float`, `>= 0`, bawaan `0.0`): kelonggaran minimum yang disyaratkan (mm).
- `ujung_terbuka` (`Iterable[str]`, bawaan `("A", "B")`): ujung as yang terbuka untuk melepas bagian tanpa membongkar as (hanya boleh berisi `"A"` dan/atau `"B"`).
- Semua angka wajib `int`/`float` sungguhan dan terhingga (`bool`, `nan`, `inf` ditolak).

## Output

`cek_susunan(...)` mengembalikan `dict` dengan kunci:

- `pas`: daftar dict untuk setiap elemen `"lepas"` (urut A -> B), masing-masing berisi `nama`, `lubang_min_mm`, `celah_mm` (`lubang_min_mm - diameter_as_maks_mm`), dan `lulus` (`celah_mm > 0` dan `celah_mm >= celah_min_mm`).
- `lepas`: daftar dict untuk setiap elemen `"lepas"` (urut A -> B), masing-masing berisi:
  - `nama`: nama elemen.
  - `ujung`: daftar ujung yang bisa dilewati (`"A"`, `"B"`, urut A lalu B).
  - `lepas_dulu`: dict hanya untuk ujung yang bisa, berisi daftar nama bagian `"lepas"` yang harus dicopot lebih dulu dengan urutan **terluar** (terdekat ke ujung) lebih dulu.
  - `perlu_bongkar_as`: `True` bila `ujung` kosong.
- `semua_pas_lulus` (`bool`): `True` bila semua elemen `"lepas"` lulus cek kelonggaran lubang.
- `perlu_bongkar_as` (`list[str]`): daftar nama elemen `"lepas"` (urut A -> B) yang tidak bisa dilepas lewat ujung mana pun tanpa membongkar as.

## Dependensi (fungsi lain, layanan, rahasia yang dibutuhkan — sebut namanya saja)

Tidak ada. Hanya pustaka standar Python (`dataclasses`, `math`, `typing`).

## Error & batas

- `ValueError` bila `diameter_as_maks_mm <= 0`, angka non-numerik/`bool`/`nan`/`inf`, `elemen` kosong atau berisi objek bukan `Elemen`, `nama` kosong atau ganda, `jenis` di luar `("lepas", "tetap", "bahu")`, `"lepas"` tanpa `lubang_min_mm > 0`, `"bahu"` tanpa `diameter_mm > 0`, `celah_min_mm < 0`, atau `ujung_terbuka` memuat nilai selain `"A"`/`"B"`.
- Lubang sama persis dengan diameter as (`celah_mm == 0`) tetap gagal pada cek `pas`; lubang sama persis dengan diameter bahu (`lubang_min_mm == diameter_mm`) tetap tertahan pada cek `lepas`.
- Model bekerja satu dimensi sepanjang sumbu as (urutan A -> B). Gangguan radial di luar as (misalnya ruang perkakas atau rumah pelindung di samping) perlu diperiksa terpisah.

## Lokasi kode

`src/miganmecan/susunan_as.py`

## Test

`tests/unit/test_susunan_as.py`: 12 tes unit (kelonggaran lubang dan celah minimum, bagian di antara dua bantalan, ujung B terbuka, dua ujung terbuka, ujung tertutup kopling, melewati bahu, batas lubang sama dengan bahu, bagian depan tertahan menahan yang belakang, dan penolakan masukan salah).

## Contoh pemakaian

```python
from miganmecan.susunan_as import Elemen, cek_susunan

susunan = [
    Elemen("bantalan_A", "tetap"),
    Elemen("spacer_1", "lepas", lubang_min_mm=30.2),
    Elemen("pisau_1", "lepas", lubang_min_mm=30.1),
    Elemen("flens", "lepas", lubang_min_mm=30.5),
]

hasil = cek_susunan(30.0, susunan, celah_min_mm=0.05)
# hasil["semua_pas_lulus"] == True
# hasil["perlu_bongkar_as"] == []
# Untuk pisau_1: ujung == ["B"], lepas_dulu == {"B": ["flens"]}
```
