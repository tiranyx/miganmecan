---
id: RISET-002
jenis: riset
judul: Inventaris metode fisika dan matematika untuk desain mesin
status: aktif
cluster: inti
terkait: [RISET-001, ARS-000, D-001, D-003]
dibuat: 2026-12-13
diubah: 2026-12-16
---

# Inventaris metode fisika dan matematika untuk desain mesin

Sebelum menambah kalkulator atau penghubung CAD, inventarisasi fungsi yang sudah dibutuhkan, cara mengujinya,
format masuk-keluar, status bukti, dan lisensinya. Gunakan [RISET-001](../RISET-001-pembanding-luar-alat-dan/README.md)
dan [RISET-004](../RISET-004-riset-luar-desain-mesin/README.md) untuk pembanding alat.

## Cakupan inventaris

| Bidang | Metode yang dapat dipakai ulang | Pemeriksaan minimum |
|---|---|---|
| Satuan dan nilai | satuan masukan eksplisit, analisis dimensi, status bukti yang ikut nilai | hitung ulang dengan satuan setara dan tolak masukan di luar domain |
| Statika dan kekuatan | balok Euler–Bernoulli, tekuk, poros, bantalan, tegangan dan las | bandingkan dengan hitungan tangan dan nyatakan kondisi tumpuan serta pembebanan |
| Dinamika dan penggerak | pegas, redaman, integrasi ODE, inersia dari geometri, rangkaian dan motor | uji analitik atau numerik dengan resolusi berbeda dan periksa asumsi model |
| Geometri dan gambar | B-rep, STEP, DXF, pengukuran benda dan gambar berskala | buka ulang ekspor, lalu bandingkan satuan, kotak batas, volume, dan dimensi fungsional |
| Simulasi kontak | benda tegar, gesek, restitusi, efek langkah waktu | catat parameter dan batas solver, cek jejak gerak, lalu cocokkan dengan eksperimen |
| Pengukuran fisik | ukuran sampel, selang ketidakpastian, pengukuran setelah pemanasan | dokumentasikan prosedur, data mentah, dan batas generalisasi |

Tandai kemampuan sebagai teruji hanya bila contoh kecil dapat dijalankan dengan masukan dan keluaran yang diketahui.
Untuk kode di repo ini, buktinya ada di `tests/unit/`. Pemodelan benda tegar dengan koefisien kontak asumsi
dilaporkan sebagai L2. Lihat [Tingkat simulasi mesin](../../../.agents/skills/tingkat-simulasi-mesin/SKILL.md).

## Pemilihan alat dan penghubung

- Bandingkan dua jalur CAD yang menghasilkan STEP dari satu spesifikasi. Ukur ulang volume dan kotak batas dari
  ekspornya, lalu cek dimensi serta satuan gambar DXF. Lihat [uji banding CAD](../../05-epic/EPIC-002-spike-banding-jalur-cad/README.md).
- Uji penghubung aplikasi desktop untuk parameter wajib, unit berkas, waktu habis, dan kegagalan ekspor.
  Batasi operasi yang tersedia dan jalankan sesi pengujian dengan masukan sintetis.
- Pisahkan kernel perhitungan dari antarmuka. Pakai implementasi yang sama untuk CLI, GUI, atau API.
  Catat versi, cara ukur, satuan, dan sidik parameter pada setiap hasil yang akan dipakai ulang.
- Catat lisensi sebelum mengadopsi kode atau alat. Simpan metode sebagai dokumen dan prosedur umum sebagai skill.
  Tautkan lokasi kalkulator serta pengujian sesuai [D-003](../../07-keputusan/D-003-rumah-kode-kalkulator.md).

## Cakupan dan antrean MiganMecan

Modul `mekanik`, `conveyor`, `listrik`, dan `las` menyediakan screening poros dan bantalan, aliran bahan,
daya, serta las fillet. `lembar`, `pengadaan`, `sampel`, dan `daftar_io` mendukung gambar, BOM,
analisis sampel, dan I/O. Rinciannya ada di [peta modul](../../../README.md#modules).

Untuk pengembangan berikutnya, nilai kebutuhan rangka dengan beban majemuk, kelelahan, kekuatan roda gigi,
sabuk dan rantai, motor induksi dan VFD, kelompok las, akumulasi toleransi dan suaian, kontrol, pneumatika,
serta operasi manufaktur. Tambahkan tiap metode dengan satuan, sumber, hitungan tangan, dan tes.
FEA dan DEM ditunda sesuai [D-004](../../07-keputusan/D-004-fea-dan-dem-dilewati-dul.md).
