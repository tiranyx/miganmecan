---
id: FUNGSI-uji-berdampak-gerbang-in
jenis: fungsi
judul: Uji berdampak: gerbang inkremental
status: aktif
cluster: evaluasi
terkait: [SKILL-uji-hanya-yang-terdampak, D-005, D-006, EPIC-001]
dibuat: 2026-12-14
diubah: 2026-12-17
---

# Fungsi — Uji berdampak: gerbang inkremental

## Tujuan (satu kalimat)

Menjalankan ulang hanya gerbang pemeriksaan yang terdampak perubahan masukan, perubahan perintah, kegagalan sebelumnya, atau gerbang hulu yang berjalan.

## Input

- `daftar` (`dict`) atau berkas JSON registri berbentuk `{"gerbang": [{"id", "perintah", "masukan", "bergantung"}]}`.
- `akar` (`str` atau `Path`): folder akar tempat pola glob masukan dibaca dan perintah dijalankan.
- `cache_path` (`str` atau `Path`): lokasi berkas cache JSON. Pada CLI, bawaannya `<akar>/.uji_berdampak/cache.json`.
- `paksa` (`bool`, bawaan `False`): bila `True`, semua gerbang dijalankan ulang walau masukan sama.
- `pelaksana` (opsional): fungsi `(perintah, cwd) -> int` pengganti `subprocess.run` untuk pengujian.
- Opsi CLI `python -m miganmecan.uji_berdampak <registri.json>`: `--akar DIR`, `--cache PATH`, `--paksa`, `--rencana`, `--rinci` (hanya bersama `--rencana`).

## Output

- `sidik_masukan(akar, pola)` -> `str` SHA-256 heksadesimal (64 karakter).
  Sidik dihitung dari daftar terurut pasangan jalur POSIX relatif dan SHA-256 isi berkas yang cocok dengan setiap glob (`Path.glob`, mendukung `**`, mengabaikan folder).
  Glob yang tidak cocok berkas mana pun menambah baris `KOSONG:<glob>` agar tetap terwakili.
- `urutan(daftar)` -> `list[str]` berisi `id` gerbang dalam urutan topologis (hulu dulu) yang stabil mengikuti urutan registri.
- `muat_cache(path)` -> `dict` isi cache JSON, atau `{}` bila berkas belum ada.
- `rencana(daftar, akar, cache)` -> `list[dict]` dengan kunci `id`, `jalankan` (`bool`), `alasan`, dan `sidik`.
  Prioritas alasan: `baru` > `gagal_sebelumnya` > `masukan_berubah` > `perintah_berubah` > `hulu_dijalankan` > `sama`.
- `jalankan(daftar, akar, cache_path, paksa=False, pelaksana=None)` -> `list[dict]` dengan kunci `id`, `dijalankan`, `alasan`, `rc`, dan `sidik`.
  Gerbang yang dilewati karena `sama` mengembalikan `rc` dari cache.
  Cache disimpan secara atomik (tulis berkas sementara lalu `os.replace`) setelah tiap gerbang selesai dengan format `{sidik, perintah, rc, waktu, sidik_berkas}` berzona UTC ISO.
- `main(argv=None)` -> `int`.
  Mencetak tabel ringkas (`id`, status jalan, alasan, `rc`).
  Mengembalikan `0` hanya bila tidak ada gerbang yang gagal (`rc != 0`) dan tidak ada gerbang yang dilewati karena `hulu_gagal`.

## Dependensi (fungsi lain, layanan, rahasia yang dibutuhkan — sebut namanya saja)

Pustaka standar Python saja (`argparse`, `datetime`, `hashlib`, `heapq`, `json`, `os`, `pathlib`, `subprocess`, `tempfile`).
Tidak memakai paket luar, layanan jaringan, atau rahasia.

## Error & batas

- `urutan` melempar `ValueError` untuk `id` ganda, hulu tidak dikenal, siklus ketergantungan, atau `perintah` kosong.
- Bila gerbang hulu gagal pada ronde berjalan, gerbang hilir dilewati dengan alasan `hulu_gagal`, `dijalankan=False`, `rc=None`, dan tidak ditulis ke cache.
- Sidik masukan gerbang hilir dihitung tepat sebelum gerbang itu dievaluasi agar berkas yang ditulis gerbang hulu ikut terdeteksi.
- Ketepatan cache bergantung pada kelengkapan pola `masukan` dan daftar `bergantung` di registri.
- Berkas yang tidak masuk pola glob tidak akan memicu ulang gerbang.

## Lokasi kode

`src/miganmecan/uji_berdampak.py`

## Test

`tests/unit/test_uji_berdampak.py`

Perintah uji:

```text
python -B -m unittest tests.unit.test_uji_berdampak
```

## Contoh pemakaian

Contoh registri `gerbang.json`:

```json
{
  "gerbang": [
    {"id": "A", "perintah": ["python", "buat_out.py"], "masukan": ["a.txt"], "bergantung": []},
    {"id": "B", "perintah": ["python", "cek_out.py"], "masukan": ["out.txt"], "bergantung": ["A"]},
    {"id": "C", "perintah": ["python", "cek_c.py"], "masukan": ["c/**/*.txt"], "bergantung": []}
  ]
}
```

Lihat rencana tanpa menjalankan perintah:

```text
python -m miganmecan.uji_berdampak gerbang.json --akar . --rencana
```

Jalankan hanya gerbang yang terdampak:

```text
python -m miganmecan.uji_berdampak gerbang.json --akar .
```

Jika hanya `a.txt` berubah, gerbang `A` dan `B` dijalankan ulang sedangkan gerbang `C` memakai hasil cache (`sama`).

### Rincian perubahan masukan (SINTETIS)

`python -m miganmecan.uji_berdampak gerbang.json --akar . --rencana --rinci`
menampilkan jalur relatif berkas yang berubah, baru, atau hilang untuk gerbang
beralasan `masukan_berubah`. Cache lama tanpa `sidik_berkas` tetap terbaca;
rincian belum tersedia sampai gerbang dijalankan kembali. Rencana tidak
menjalankan perintah atau mengubah cache. Sidik gabungan dan penulisan atomik
tetap dipertahankan.
