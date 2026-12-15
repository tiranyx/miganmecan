---
id: EPIC-002
jenis: epic
judul: Spike banding jalur CAD
status: aktif
cluster: cad-dan-simulasi
terkait: [PRD-001, D-001]
dibuat: 2026-12-13
diubah: 2026-12-13
---
# EPIC-002 Spike banding jalur CAD

Tujuan: membuktikan rantai CAD sebelum dipakai proyek (D-001; RISET-004: belum ditemukan benchmark independen build123d dalam pencarian itu).

| Story | Isi | Selesai bila |
|---|---|---|
| 1 | Satu part sederhana (pelat berlubang + flens) dari parameter, lewat build123d dan jembatan STEP Migan3D | volume, massa, bbox dari kedua jalur dibanding hitungan tangan; selisih ≤ 0,1 %. **Lalu STEP diimpor ulang** dan ketiga ukuran diukur lagi (volume, bbox, jumlah solid): hasil impor ulang harus tetap dalam selisih yang sama dan jumlah solid sama dengan sebelum ekspor (D-001) |
| 2 | Uji kegagalan senyap: boolean yang menghilangkan massa harus tertangkap cek | mutan geometri tertangkap (memakai fixture story 6) |
| 3 | Lembar DXF dari parameter (ezdxf) dibuka di CADCraft dan satu CAD 2D lain, disimpan, lalu dibuka ulang | entitas berikut **bertahan** setelah simpan dan buka ulang: layer (nama dan warna), LINE, ARC, CIRCLE, LWPOLYLINE, DIMENSION (nilai ukur), dan teks (isi dan tinggi). Entitas yang hilang atau berubah dicatat per alat |
| 4 | Sculta sebagai pratinjau/lint lewat proses terpisah | waktu dan hasil dicatat; tidak dipakai sebagai sumber geometri |
| 5 | Banding build123d vs CadQuery untuk 5 soal CAD kecil | vonis tertulis di `eksperimen/` |
| 6 | Buat **fixture reproduksi boolean**: satu part kecil dengan `union` yang menghilangkan inti padahal B-rep valid, bila bisa direproduksi | fixture ada di repo dan cek volume menangkapnya; bila tidak bisa direproduksi, klaim di RISET-004 temuan 3 tetap berlabel "pola yang dilaporkan" dan dicatat gagal direproduksi |
