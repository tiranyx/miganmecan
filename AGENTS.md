# AGENTS.md — MiganMecan

Satu berkas aturan untuk semua agen (Claude, Codex, Cursor, Copilot, Gemini, Ollama, agen server).
Dokumen bernomor berfrontmatter (`id, jenis, judul, status, cluster, terkait, dibuat, diubah`) di `docs/01-…07`.
Jaga berkas ini < 150 baris.

MiganMecan = perpustakaan **metode, skill, dan kalkulator** untuk merancang mesin pabrik
oleh lima peran: insinyur mekanik/desain, mekatronika/otomasi, listrik, manufaktur/industri, dan juru las.
Repo ini **publik-siap (MIT)**: berisi pengetahuan umum saja, tidak pernah data proyek klien.

## Mulai sesi
1. Bila ada `AGENTS.local.md` (catatan kerja pemilik; diabaikan git, hanya ada di mesin pemilik), baca dan ikuti juga.
   Tanpa berkas itu, aturan di bawah sudah lengkap untuk bekerja di repo ini.
2. Bila ada, baca `docs/09-log/HANDOFF.md` (opsional, lokal, tidak ikut repo) → `docs/00-NORTH-STAR.md` → `docs/INDEX.md` → dokumen yang relevan saja.

## Peta
- `docs/00-NORTH-STAR.md` arah · `docs/INDEX.md` peta per cluster (dibangkitkan)
- `docs/01-riset` … `docs/07-keputusan`: satu dokumen per riset/arsitektur/cluster/keputusan
- `.claude/agents/mecan-*.md` kartu lima peran (subagen) · `.agents/skills/<nama>/SKILL.md` prosedur
- Kalkulator teknik: `src/miganmecan/` + `tests/unit/`. Rumah aktif per modul ada di D-003 (amandemen): kalkulator lama dirawat di dua tempat (di sini dan `miganpy.machine`, monorepo Migan, belum publik), pemeriksa baru (`lembar`, `pengadaan`, `sampel`, `daftar_io`) tinggal di sini sampai gelombang monorepo memindahkannya

## Perintah
- Tes: `python -B -m unittest discover -s tests/unit -p "test_*.py" -v` dan `python -B -m evals periksa` (keduanya harus OK sebelum commit); ubah rumus/penilai → `python -B tests/mutasi_kalkulator.py`
- Dokumen baru: salin frontmatter dokumen sejenis, pakai id berikutnya, dan tambahkan ke `docs/INDEX.md`
  (pemilik membangkitkan indeks dan memeriksa frontmatter dengan alatnya sendiri; lihat `AGENTS.local.md` bila ada)
- Hook: `git config core.hooksPath .githooks` (cek rahasia + cek bocor nama proyek)

## Aturan kerja mesin
- **Tiap angka bersatuan, berstatus, bersumber** (skill `status-angka-bertanda`). Target bukan hasil.
- **Kalkulator dulu, gambar belakangan.** Rumus baru masuk kalkulator (`src/miganmecan/` sekarang; `miganpy.machine` bila sudah publik) dengan tes merah, hitungan tangan, dan uji mutasi.
- **Satu sumber parameter** per proyek (skill `parameter-satu-sumber`); CAD/simulasi membaca, tidak menyalin angka.
- **Animasi ≠ bukti.** Label tingkat simulasi L0–L5 (skill `tingkat-simulasi-mesin`).
- **Tidak ada gambar kerja final tanpa review manusia.** Semua keluaran agen berstatus DRAF.
- Standar disebut nama + cakupan saja; teks standar berhak cipta tidak disalin.
- Keselamatan dan vonis gerbang memakai model `opus`; kerja peran memakai `sonnet`.

## Kerahasiaan
- Data proyek mesin nyata (nama klien, angka, gambar) tinggal di workspace proyeknya, **tidak pernah di repo ini**.
- Hook `cek-bocor.mjs` menolak commit yang memuat nama rahasia. Daftar katanya **hanya** di
  `config/terlarang.local.txt` (diabaikan git), tidak pernah di repo; tanpa daftar, hook memberi peringatan.
- Rahasia tidak pernah di repo, dokumen, atau chat.

## Umum
- Satu hal, satu berkas. Cari yang sudah ada sebelum membuat baru.
- Tandai ADA/TIDAK ADA, NYATA/STUB, "belum diuji". Commit ≠ terbit.
- Akhir sesi: perbarui CHANGELOG.md (dan HANDOFF.md lokal bila ada, tidak ikut repo); temuan → dokumen + skill (bila berulang).
- Bahasa: komunikasi Indonesia, komentar kode Inggris.
