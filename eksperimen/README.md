# eksperimen/

Spike yang menguji satu temuan riset sebelum menjadi modul atau skill.

- Satu folder per spike: `eksperimen/<id>-<nama>/` berisi `README.md` (pertanyaan, ambang yang dikunci
  sebelum data, cara menjalankan), kode, dan hasil.
- Vonis ditulis di README spike: **TERBUKTI**, **GUGUR**, atau **BELUM DIUJI** (dengan alasan), beserta angkanya.
- Spike yang terbukti dipindah ke kalkulator (`src/miganmecan/`, kelak `miganpy.machine`) lewat tes merah;
  spike yang gugur tetap di sini sebagai catatan kenapa gugur.

Belum ada spike yang selesai. Spike pertama yang direncanakan: satu part dibuat lewat dua jalur CAD
(build123d dan jalur STEP pembanding), lalu volume, massa, dan bounding box dibandingkan dengan hitungan tangan (D-001).
