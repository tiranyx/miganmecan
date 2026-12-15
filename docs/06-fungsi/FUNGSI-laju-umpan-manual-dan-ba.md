---
id: FUNGSI-laju-umpan-manual-dan-ba
jenis: fungsi
judul: Laju umpan manual dan batas tangan
status: aktif
cluster: kalkulator
terkait: [SKILL-kapasitas-waktu-siklus, SKILL-status-angka-bertanda, SKILL-tingkat-simulasi-mesin, D-003]
dibuat: 2026-12-14
diubah: 2026-12-16
---

# Fungsi — Laju umpan manual dan batas tangan

## Tujuan (satu kalimat)

Menghitung batas atas kapasitas mesin, batas laju tangan operator, batas siklus tangan, intensitas kerja, dan kebutuhan jumlah mesin saat butir diumpankan secara manual ke dudukan bergerak.

## Input

Semua parameter masukan wajib berupa angka nyata yang terhingga.

- `selang_dudukan_s` (`float`, detik): jarak waktu antar dudukan pada satu jalur, wajib `> 0`.
- `jalur` (`int`): jumlah jalur dudukan pada satu mesin, wajib bilangan bulat `>= 1`.
- `massa_butir_kg` (`float`, kg): massa rata-rata satu butir, wajib `> 0`.
- `siklus_tangan_s` (`float`, detik): waktu dasar satu tangan menaruh satu butir, wajib `> 0`. Angka ini berstatus asumsi sampai diukur dengan stopwatch.
- `tangan` (`int`): jumlah tangan aktif yang mengumpan, wajib bilangan bulat `>= 1`.
- `kelonggaran_lelah` (`float`, bawaan `0.0`), fraksi tambahan waktu karena kelelahan, wajib `>= 0`.
- `tambahan_jangkauan_s` (`float`, detik, bawaan `0.0`): tambahan waktu gerak jangkauan per butir, wajib `>= 0`.
- `target_kg_per_jam` (`float`, kg/jam): target laju untuk mencari siklus tangan maksimum, wajib `> 0`.
- `orang` (`int`): jumlah operator, wajib bilangan bulat `>= 1`.
- `kg_per_jam`, `kebutuhan_kg_per_jam`, `kg_per_jam_per_mesin` (`float`, kg/jam): laju aliran butir, wajib `> 0`.

## Output

Semua angka laju yang dihasilkan adalah **batas atas** dari parameter masukan. Hitungan tangan berikut
memakai data **SINTETIS** berstatus `asumsi`.

- `kapasitas_mesin_kg_per_jam(selang_dudukan_s, jalur, massa_butir_kg)` -> `float` (kg/jam).
  Rumus: `3600 / selang_dudukan_s * jalur * massa_butir_kg`.
  Dengan selang 0,75 detik, tiga jalur, dan massa 0,4 kg, hasilnya `3600 / 0.75 * 3 * 0.4 = 5760 kg/jam`.
- `laju_tangan_maks_kg_per_jam(siklus_tangan_s, tangan, massa_butir_kg, kelonggaran_lelah=0.0, tambahan_jangkauan_s=0.0)` -> `float` (kg/jam).
  Rumus: `tangan * 3600 / ((siklus_tangan_s + tambahan_jangkauan_s) * (1 + kelonggaran_lelah)) * massa_butir_kg`.
  Dengan waktu siklus 1,25 detik, jangkauan 0,25 detik, dan kelonggaran 0,2, dua tangan memberi
  `2 * 3600 / ((1.25 + 0.25) * 1.2) * 0.4 = 1600 kg/jam`.
- `laju_batas_kg_per_jam(...)` -> `dict` dengan kunci `kg_per_jam`, `dibatasi` (`"tangan"` atau `"mesin"`), `kapasitas_mesin_kg_per_jam`, dan `laju_tangan_kg_per_jam`.
  Bila kapasitas mesin dan laju tangan sama persis, `dibatasi` bernilai `"mesin"`.
- `siklus_tangan_maks_s(target_kg_per_jam, tangan, massa_butir_kg, kelonggaran_lelah=0.0, tambahan_jangkauan_s=0.0)` -> `float` (detik).
  Rumus: `tangan * 3600 * massa_butir_kg / (target_kg_per_jam * (1 + kelonggaran_lelah)) - tambahan_jangkauan_s`.
  Untuk target 2400 kg/jam, `2 * 3600 * 0.4 / (2400 * 1.2) - 0.25 = 0.75 s`.
- `kerja_orang_jam_per_ton(orang, kg_per_jam)` -> `float` (orang-jam/ton).
  Rumus: `orang / (kg_per_jam / 1000)`.
  Tiga operator pada 4800 kg/jam memberi `3 / 4.8 = 0.625 orang-jam/ton`.
- `jumlah_mesin(kebutuhan_kg_per_jam, kg_per_jam_per_mesin)` -> `int`.
  Bulatkan `kebutuhan_kg_per_jam / kg_per_jam_per_mesin` ke atas dengan penanganan galat bilangan pecahan.
  Untuk kebutuhan 27000 kg/jam dan laju 2400 kg/jam per mesin, `ceil(27000 / 2400) = 12 mesin`.
- `butir_per_detik_per_orang(kg_per_jam, orang, massa_butir_kg)` -> `float` (butir/detik/orang).
  Rumus: `kg_per_jam / massa_butir_kg / 3600 / orang`.
  Untuk 3240 kg/jam, massa 0,4 kg, dan dua operator, `3240 / 0.4 / 3600 / 2 = 1.125 butir/detik/orang`.

## Dependensi (fungsi lain, layanan, rahasia yang dibutuhkan — sebut namanya saja)

Pustaka standar Python saja (`math`).
Tidak memakai paket luar, layanan jaringan, atau rahasia.

## Error & batas

- Semua angka laju adalah batas atas tanpa variasi waktu tangan dan tanpa dudukan terlewat.
- Simulasi kejadian diskret dapat memperkirakan dampak variasi waktu dan dudukan terlewat. Ukur laju pada pilot.
- Nilai `siklus_tangan_s` tetap berstatus asumsi sampai diukur dengan stopwatch.
- Masukan `nan`, `inf`, nol, atau negatif pada parameter positif melempar `ValueError`.
- Nilai `kelonggaran_lelah` atau `tambahan_jangkauan_s` yang negatif melempar `ValueError`.
- Parameter `jalur`, `tangan`, dan `orang` menolak `bool`, `float`, dan angka `< 1` dengan `ValueError`.
- `siklus_tangan_maks_s` melempar `ValueError` bila target mustahil dicapai sehingga siklus hasil `<= 0`.

## Lokasi kode

`src/miganmecan/umpan_manual.py`

## Test

`tests/unit/test_umpan_manual.py`

Perintah uji:

```text
python -B -m unittest discover -s tests/unit -p "test_umpan_manual.py"
```

## Contoh pemakaian

```python
from miganmecan import umpan_manual as um

# SINTETIS: assumed inputs for a reproducible hand calculation.
hasil = um.laju_batas_kg_per_jam(
    selang_dudukan_s=0.75,
    jalur=3,
    massa_butir_kg=0.4,
    siklus_tangan_s=1.25,
    tangan=2,
    kelonggaran_lelah=0.2,
    tambahan_jangkauan_s=0.25,
)
# hasil["dibatasi"] == "tangan"
# hasil["kg_per_jam"] ~= 1600.0 (upper bound)

siklus_perlu = um.siklus_tangan_maks_s(
    2400, tangan=2, massa_butir_kg=0.4, kelonggaran_lelah=0.2, tambahan_jangkauan_s=0.25
)
# siklus_perlu ~= 0.75 s

mesin = um.jumlah_mesin(27000, 2400)
# mesin == 12
```
