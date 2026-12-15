---
id: D-002
jenis: keputusan
judul: Tingkat kalibrasi pada status angka
status: aktif
cluster: inti
terkait: [RISET-003]
dibuat: 2026-12-13
diubah: 2026-12-14
---

# Tingkat kalibrasi pada status angka

**Status: DIKUNCI** oleh pemilik repo (Fahmi Ghani), 13 Des 2026.

## Konteks
Semula kalkulator dan skill memakai empat status: `target`, `asumsi`, `hitung`, `ukur`.
Paket riset mesin yang dipanen (RISET-003) memakai lima tingkat, termasuk "terkalibrasi": model yang
parameternya dicocokkan ke data ukur. Tanpa tingkat ini, model terkalibrasi bisa terbaca sebagai `ukur`
(berlebihan) atau `asumsi` (meremehkan).

## Keputusan
Tambah `kalibrasi` di antara `hitung` dan `ukur`:
`target` · `asumsi` · `hitung` · `kalibrasi` · `ukur`.
Syarat `kalibrasi`: data ukur sumber tercatat, data validasi terpisah, rentang berlaku tertulis.
Hitungan dari masukan `kalibrasi` menghasilkan paling tinggi `kalibrasi`, dan hanya di dalam rentang berlaku.

## Alasan (angka/bukti)
Pola dari RISET-003: klaim simulasi fisika sering naik status tanpa data ukur; tingkat eksplisit mencegahnya.
Skill `tingkat-simulasi-mesin` sudah memisahkan L4 (terkalibrasi) dari L5 (uji fisik).

## Konsekuensi / batas
Dikerjakan 13 Des 2026 di MiganPy (monorepo Migan, belum publik): tes `calibrated` merah dulu lalu hijau,
mutan tertangkap (hasil internal ekosistem, belum bisa diulang dari repo ini).
Kalkulator publik `src/miganmecan/nilai.py` juga sudah memakai kelima status; `kalibrasi` dan `ukur` menolak masukan tanpa sumber.
Bukti yang bisa diulang: tes lokal (`python -B -m unittest discover -s tests/unit -p "test_*.py"`).

## Amandemen 14 Des 2026 (masukan campuran)
Dicatat oleh agen pemegang proyek atas temuan F10 tinjauan independen putaran 8; butir keputusan di atas tetap.
Kalimat "hitungan dari masukan `kalibrasi` menghasilkan paling tinggi `kalibrasi`" dipertegas menjadi aturan
**masukan terlemah**: hasil `kalibrasi` hanya bila semua masukan `kalibrasi` atau `ukur` (minimal satu `kalibrasi`).
Campuran `hitung` + `kalibrasi` menghasilkan `hitung`; ada `target`/`asumsi` tetap menghasilkan `asumsi`.

Alasan: nilai turunan tidak bisa lebih kuat dari masukan terlemahnya. Sebelumnya satu masukan `kalibrasi` menaikkan
seluruh hasil ke `kalibrasi` walau masukan lain hanya `hitung` (misalnya rumus yang belum pernah dicocokkan ke data),
jadi status hasil mengklaim validasi yang tidak dimiliki sebagian masukannya.

Diterapkan di `src/miganmecan/nilai.py` (`status_turunan`) dan penilai `evals` (`turunkan_status`); dikunci tes
`tests/unit/test_putaran9.py::TestStatusTurunanF10` (tangan + properti untuk semua kombinasi tiga status) dan dua mutan.
Salinan di `miganpy.machine` (monorepo) belum diubah dari repo ini: perlu PR terpisah (aturan "perbaiki di dua tempat", D-003).

## Cara membatalkan
Tetap empat status; model terkalibrasi berstatus `asumsi` dengan catatan "dikalibrasi terhadap <data>".
