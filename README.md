# MiganMecan

[English](#english) · [Bahasa Indonesia](#bahasa-indonesia)

## English

MiganMecan is a library of Python calculators, engineering methods, and agent skills for factory machine design.
It covers mechanical design, automation, electrical engineering, manufacturing, and welding. Calculator results
support preliminary engineering checks. Fabrication and machine-safety decisions require review by a competent person.

### Install

Use Python 3.12 or newer. From a checkout of this repository, run the following in your Python environment.

```sh
python -m pip install .
```

### Run the tests

Run both commands from the repository root. The unit suite contains 396 tests. The evaluator checks 18 public cases.

```sh
python -B -m unittest discover -s tests/unit -p "test_*.py" -v
python -B -m evals periksa
```

### Example

Select equal spur-gear pairs at a fixed centre distance. Pass the available gear modules in millimetres through
`modul_mm`. The example uses an invented catalogue. For design work, use the manufacturer's catalogue or the
applicable licensed standard. [ISO 54:1996](https://www.iso.org/standard/22644.html),
[DIN 780-1](https://www.dinmedia.de/de/norm/din-780-1/710428)

```python
from miganmecan.transmisi import pilih_pasangan_sama

# SINTETIS: invented module series and centre distance in mm.
pairs = pilih_pasangan_sama(87.5, 0.5, modul_mm=[3.5, 4.375])
print(pairs)  # [(4.375, 20, 0.0), (3.5, 25, 0.0)]
```

Each tuple contains the module in mm, tooth count, and centre-distance slack in mm. A zero slack result still
needs a check of assembly clearance. For guard reach distances, the caller supplies the applicable table and
its source. [ISO 13857:2019](https://www.iso.org/standard/69569.html),
[guard opening calculator](docs/06-fungsi/FUNGSI-celah-tangan-pelindung-v.md).

### Modules

The Python modules are under [`src/miganmecan/`](src/miganmecan/).

| Area | Modules |
|---|---|
| Mechanical loads and assemblies | `mekanik`, `transmisi`, `geometri_rol`, `susunan_as` |
| Conveying and manual feed | `conveyor`, `umpan_manual` |
| Electrical engineering and controls | `listrik`, `daftar_io` |
| Welding, drawings, and procurement | `las`, `lembar`, `pengadaan` |
| Evidence and verification | `nilai`, `sampel`, `kriteria_sim`, `uji_berdampak` |
| Guard and operator layout | `celah_tangan`, `sisi_operator` |

For workflows, see the [agent skills](.agents/skills/), [role cards](.claude/agents/), and [documentation index](docs/INDEX.md).
See [Contributing](CONTRIBUTING.md) and the [MIT license](LICENSE).

## Bahasa Indonesia

MiganMecan adalah pustaka kalkulator Python, metode teknik, dan skill agen untuk perancangan mesin pabrik.
Cakupannya meliputi desain mekanik, otomasi, kelistrikan, manufaktur, dan pengelasan. Hasil kalkulator dipakai untuk
pemeriksaan awal. Keputusan fabrikasi dan keselamatan mesin perlu ditinjau orang yang kompeten.

### Pemasangan

Gunakan Python 3.12 atau lebih baru. Jalankan perintah ini dari folder repo dalam lingkungan Python Anda.

```sh
python -m pip install .
```

### Menjalankan tes

Jalankan dari folder utama repo. Suite unit berisi 396 tes dan evaluasi memeriksa 18 soal publik.

```sh
python -B -m unittest discover -s tests/unit -p "test_*.py" -v
python -B -m evals periksa
```

### Contoh penggunaan

[Contoh roda gigi](#example) menunjukkan pemilihan pasangan roda gigi lurus sama dari deret modul
yang diisi pengguna lewat `modul_mm` dalam mm. Contoh memakai angka **SINTETIS**. Untuk desain nyata,
pakai katalog pembuat atau edisi standar yang berlisensi. Tiap hasil memberi modul, jumlah gigi,
dan kelonggaran jarak sumbu. Periksa kebutuhan celah rakit saat hasil kelonggaran nol.
[ISO 54:1996](https://www.iso.org/standard/22644.html), [DIN 780-1](https://www.dinmedia.de/de/norm/din-780-1/710428).

### Peta modul

[Peta modul](#modules) memuat beban mekanik dan rakitan, conveyor dan umpan manual, listrik dan kontrol,
las, gambar dan pengadaan, pemeriksaan bukti, serta tata letak operator dan pelindung.
Buka [daftar skill](.agents/skills/), [kartu peran](.claude/agents/), dan [indeks dokumen](docs/INDEX.md)
untuk langkah kerja. Lihat [panduan kontribusi](CONTRIBUTING.md) dan [lisensi MIT](LICENSE).
