---
id: D-005
jenis: keputusan
judul: Tumpukan runtime dan bahasa
status: aktif
cluster: inti
terkait: [RISET-004, D-001, D-003]
dibuat: 2026-12-13
diubah: 2026-12-13
---
# Tumpukan runtime dan bahasa

**Status: aktif.** Diputuskan oleh lead agen proyek (Claude Code) dalam mandat pemilik repo, 13 Des 2026, untuk memegang
kendali teknis. Bisa dibatalkan murah; lihat bagian terakhir.

## Konteks
Pemilik meminta kerangka kerja, alur runtime, dan lapisan operasi yang andal, mutakhir, terukur, ringan, dan bisa terus
dikembangkan, dengan bahasa pemrograman modern yang paling cocok. RISET-004 membandingkan Python 3.13/3.14,
Rust+WASM, DBOS, Temporal, LangGraph, dan MCP spec 2026-07-28.

## Keputusan
| Lapis | Pilihan | Kenapa |
|---|---|---|
| Bahasa inti | **Python 3.13** (batas bawah 3.11) | semua pustaka CAD kode (build123d 0.14, CadQuery 2.8, OCP) hidup di Python; build123d belum mendukung 3.15 |
| Lingkungan | **uv** (kunci versi, `uv run`) | cepat, satu berkas kunci, MIT/Apache |
| Kalkulator | **stdlib saja** (`src/miganmecan/`, kelak `miganpy.machine`) | tanpa dependensi = bisa diaudit, tahan lama; D-003 |
| Uji | `unittest`/pytest + **hypothesis** (uji properti/metamorfik) + uji mutasi | hakim deterministik (D-006) |
| Skema data | **JSON Schema 2020-12** untuk `parameters.json`, serah terima, catatan gerbang | sama dengan skema alat MCP 2026-07-28 |
| Alur kerja | **DAG gerbang polos**: fungsi Python murni + catatan JSON per jalan (append-only, ber-hash) | cukup untuk M0–M1; mudah dites |
| Durabilitas | **DBOS** (SQLite bawaan) hanya di M2 bila alur panjang terbukti perlu pulih dari crash | menunda dependensi sampai ada bukti |
| CAD inti | build123d + ezdxf (D-001) sebagai *extra* opsional `miganmecan[cad]` (**rencana**; belum ada berkas paket di repo ini) | inti tetap ringan tanpa OCP |
| Alat Rust | Sculta, CADCraft dipanggil sebagai **proses terpisah** (CLI/MCP) | kecepatan Rust tanpa menulis kernel sendiri. Proses terpisah adalah pilihan arsitektur yang menurunkan risiko lisensi, bukan jaminan hukum: syarat lisensi tepat tiap artefak (mis. GPLv3 §5 bila menyerahkan karya yang dimodifikasi) ditinjau saat integrasi atau distribusi |
| Jembatan TypeScript | hanya jembatan STEP Migan3D (`cad.mjs`) sebagai pembanding | sudah ada dan teruji di ekosistem |
| Antarmuka | **CLI dulu**, lalu server MCP spec 2026-07-28 (stateless). **Rencana:** `python -m miganmecan ...`. **Yang ada hari ini:** `python -B -m evals` (periksa harness, nilai jawaban) | satu inti, banyak pintu |

Tidak dipakai sekarang: Python 3.14 free-threaded (JIT tidak jalan di mode itu, wheel OCP belum terverifikasi),
Temporal (butuh server), LangGraph (kerangka agen kedua di samping Claude Code), SysML v2 dan Modelica (terlalu berat untuk skala sekarang).

## Alasan (angka/bukti)
- build123d 0.14.0 mensyaratkan Python `>=3.11,<3.15`; CadQuery 2.8.0 `>=3.11` (PyPI, 13 Des 2026).
- uv 0.13.15 (MIT OR Apache-2.0), hypothesis 6.173.2 (MPL-2.0), DBOS 3.7.0 (MIT): versi, tanggal, dan tingkat bukti ada di tabel "Versi yang dirujuk keputusan" RISET-004 §7.
- Belum ditemukan pustaka permisif untuk las/roda gigi/bend allowance dalam pencarian RISET-004 (cakupan: bagian "Cakupan pencarian" di sana; bukan tinjauan sistematis, jadi bukan bukti bahwa pustaka itu tidak ada): kode inti memang harus kita tulis, jadi bahasa yang paling mudah diuji dan dibaca insinyur menang.
- Rust dipakai lewat alat yang sudah ada; menulis kernel CAD sendiri tidak masuk lingkup.

## Konsekuensi / batas
- Satu bahasa inti menurunkan biaya kontributor; harga: Python lebih lambat untuk simulasi berat. Bila profil membuktikan ada titik panas (mis. Monte Carlo jutaan sampel), titik itu boleh pindah ke Rust/NumPy dengan tes paritas.
- Klaim "lebih ringan/lebih cepat" untuk tumpukan ini BELUM DIUKUR sebagai satu rangkaian; diukur di EPIC-001 (waktu jalan harness) dan EPIC-002 (waktu CAD).

## Cara membatalkan
Ganti lapis per lapis dengan keputusan baru (`supersedes: D-005`). Karena inti stdlib dan alur berupa fungsi murni,
memindah durabilitas ke DBOS atau antarmuka ke MCP tidak mengubah kalkulator maupun skill.
