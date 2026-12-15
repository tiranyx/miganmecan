---
id: NORTH-STAR
jenis: north-star
judul: MiganMecan
status: draft
cluster: inti
terkait: []
dibuat: 2026-12-13
diubah: 2026-12-14
---

# North Star — MiganMecan

> LOCK: ubah hanya lewat dokumen keputusan (`tambah keputusan`).
> Status: **draft**, menunggu kunci dari Fahmi.

## Visi (2–3 tahun)

MiganMecan adalah **tim perancang mesin pabrik dalam bentuk agen AI**: metode, skill,
kalkulator teruji, dan kartu peran yang membuat agen bekerja seperti satu tim teknik:

| Peran | Tanggung jawab inti |
|---|---|
| Mechanical / Design Engineer | struktur, komponen bergerak, hitungan beban, pemilihan material, CAD 2D/3D, gambar kerja |
| Mechatronics / Automation Engineer | sensor, aktuator, PLC, logika kontrol, mode semi/otomatis |
| Electrical Engineer | panel, motor dan penggerak (VFD), daya, proteksi, keselamatan listrik mesin |
| Manufacturing / Industrial Engineer | proses pembuatan, DFM/DFA, waktu siklus, tata letak, BOM, biaya |
| Welder / Fabricator | desain sambungan las, WPS, simbol las, urutan las, distorsi, inspeksi |

Hasil akhirnya: dari kebutuhan pabrik sampai **paket fabrikasi yang bisa dikerjakan bengkel**
(gambar kerja bertoleransi, BOM, prosedur las, daftar uji), dengan **bukti** di tiap langkah.

## Masalah yang diselesaikan

1. Agen AI pandai membuat render, tetapi render bukan gambar kerja. Dimensi, toleransi, simbol
   las, dan urutan rakit sering hilang atau ditebak.
2. Angka tanpa sumber dan tanpa satuan. Asumsi screening ikut naik status menjadi "hasil".
3. Pengetahuan teknik tercecer per proyek dan per agen, tidak teruji, tidak dipakai ulang.
4. Simulasi atau animasi dianggap bukti mesin fisik.

## Prinsip kerja (tidak ditawar)

- **Tiap angka punya status**: target · asumsi screening · hasil hitung teruji · kalibrasi · hasil ukur
  (lima status, D-002). `kalibrasi` dan `ukur` wajib menyebut sumber. Status hanya naik lewat bukti.
- **Kalkulator lebih dulu dari gambar**: dimensi gambar kerja datang dari parameter + hitungan
  yang ada tesnya, bukan dari visual.
- **Gerbang per disiplin**: tiap keluaran agen lolos daftar cek perannya (tes merah) sebelum
  dipakai peran berikutnya.
- **Gambar kerja tidak diterbitkan tanpa review manusia** yang kompeten.
- **Rahasia proyek tidak masuk repo ini.** Data mesin kantor/klien tinggal di workspace proyeknya.
  MiganMecan hanya menyimpan metode umum dan contoh sintetis.

## Sasaran & metrik

| Tonggak | Isi | Ukuran lulus |
|---|---|---|
| M0 Fondasi (Des 2026) | riset, metode, 5 kartu peran, katalog skill, rantai bukti | pemeriksa frontmatter dokumen OK; tiap skill punya daftar cek + tes merah tertulis |
| M1 Kalkulator inti | satuan, rangka/balok, poros, bantalan, rantai/sabuk, screw conveyor, daya motor, las fillet | tiap fungsi lulus contoh soal bersumber (buku/standar) dalam toleransi tertulis |
| M2 Rantai CAD | parameter → model parametrik → gambar kerja (DXF/PDF) → BOM | gambar lulus checklist gambar kerja; dimensi bisa ditelusuri ke parameter |
| M3 Proyek pertama | dua mesin pabrik dikerjakan memakai skill ini | review insinyur manusia; temuan review masuk kembali ke skill |

## Non-goal

- Bukan pengganti insinyur atau juru las bersertifikat. Hasil tetap butuh tanda tangan manusia.
- Bukan mesin CAD baru. Memakai alat yang ada (SketchUp, CAD kode, Blender, dll.) lewat jembatan.
- Tidak menyalin teks standar berhak cipta (ISO, AWS, IEC, SNI). Yang dicatat: nama, cakupan,
  dan cara pemakaian.

## Batasan

- Dana terbatas, laptop mudah kehabisan memori: hitungan ringan di laptop, beban berat di mesin lain.
- Milik sendiri dulu (self-hosted), lisensi MIT untuk metode dan kode.
- Proyek rahasia (mis. mesin kantor) dikerjakan di workspace masing-masing, bukan di sini.

## Pengguna utama

1. Fahmi sebagai pemilik keputusan.
2. Agen (Claude, Codex, GPT, Gemini, model lokal) yang mengerjakan desain.
3. Nanti: bengkel/fabrikator yang membaca paket fabrikasi.

## Hubungan dengan ekosistem

MiganMecan **mengambil** fisika, matematika, dan alat 3D dari ekosistem, lalu **mengembalikan**
pengetahuan teknik mesin. Rinci di [ARS-000](02-arsitektur/ARSITEKTUR.md).
