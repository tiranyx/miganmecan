# INDEX

> Dibangkitkan oleh `buat.mjs indeks` — jangan sunting tangan. 61 dokumen: draft 34 · aktif 27 · selesai 0 · ditunda 0 · batal 0.

## (tanpa cluster)

| ID | Jenis | Judul | Status | Terkait | Dirujuk oleh |
|---|---|---|---|---|---|
| CLUSTER-struktur-dan-fisika-reka | cluster | [struktur dan fisika rekayasa](03-cluster/CLUSTER-struktur-dan-fisika-reka.md) | aktif |  |  |

## cad-dan-simulasi

| ID | Jenis | Judul | Status | Terkait | Dirujuk oleh |
|---|---|---|---|---|---|
| CLUSTER-cad-dan-simulasi | cluster | [CAD dan simulasi](03-cluster/CLUSTER-cad-dan-simulasi.md) | draft |  |  |
| EPIC-002 | epic | [Spike banding jalur CAD](05-epic/EPIC-002-spike-banding-jalur-cad/README.md) | aktif | PRD-001, D-001 | SKILL-cek-geometri-vs-hitung |
| SKILL-cad-dari-parameter | skill | [CAD dari parameter](../.agents/skills/cad-dari-parameter/SKILL.md) | draft | RISET-001, RISET-002 |  |
| SKILL-cek-geometri-vs-hitung | skill | [Cek geometri terhadap hitungan](../.agents/skills/cek-geometri-vs-hitung/SKILL.md) | draft | RISET-004, EPIC-002, RISET-008 |  |
| SKILL-gerbang-model-beku | skill | [Gerbang model beku](../.agents/skills/gerbang-model-beku/SKILL.md) | draft | RISET-008, RISET-006, SKILL-tingkat-simulasi-mesin | SKILL-paket-gambar-dua-lapis, SKILL-uji-hanya-yang-terdampak |
| SKILL-tingkat-simulasi-mesin | skill | [Tingkat simulasi mesin](../.agents/skills/tingkat-simulasi-mesin/SKILL.md) | draft | RISET-001, RISET-003, RISET-008 | FUNGSI-laju-umpan-manual-dan-ba, SKILL-gerbang-model-beku |
| D-001 | keputusan | [Tumpukan alat CAD dan hitung](07-keputusan/D-001-tumpukan-alat-cad-dan-hi.md) | aktif | RISET-001, RISET-002, ARS-000 | D-003, D-004, D-005, EPIC-002, RISET-002, RISET-004 |
| D-004 | keputusan | [FEA dan DEM dilewati dulu](07-keputusan/D-004-fea-dan-dem-dilewati-dul.md) | aktif | RISET-002, D-001 | RISET-004 |

## evaluasi

| ID | Jenis | Judul | Status | Terkait | Dirujuk oleh |
|---|---|---|---|---|---|
| RISET-009 | riset | [Metode verifikasi model, umpan, dan dokumen teknik](01-riset/RISET-009-verifikasi-model-dan-dokumen/README.md) | draft | RISET-007, RISET-008, FUNGSI-laju-umpan-manual-dan-ba, FUNGSI-uji-berdampak-gerbang-in | FUNGSI-celah-tangan-pelindung-v, FUNGSI-sisi-operator-kiri-kanan, FUNGSI-susunan-bagian-pada-as |
| FUNGSI-uji-berdampak-gerbang-in | fungsi | [Uji berdampak: gerbang inkremental](06-fungsi/FUNGSI-uji-berdampak-gerbang-in.md) | aktif | SKILL-uji-hanya-yang-terdampak, D-005, D-006, EPIC-001 | RISET-009, SKILL-uji-hanya-yang-terdampak |
| SKILL-uji-hanya-yang-terdampak | skill | [uji-hanya-yang-terdampak](../.agents/skills/uji-hanya-yang-terdampak/SKILL.md) | aktif | FUNGSI-uji-berdampak-gerbang-in, SKILL-gerbang-model-beku, SKILL-soal-emas-dan-metamorfik, D-006 | FUNGSI-uji-berdampak-gerbang-in |

## inti

| ID | Jenis | Judul | Status | Terkait | Dirujuk oleh |
|---|---|---|---|---|---|
| NORTH-STAR | north-star | [MiganMecan](00-NORTH-STAR.md) | draft |  | ARS-000, RISET-001, RISET-003 |
| RISET-001 | riset | [Pembanding luar alat dan skill desain mesin](01-riset/RISET-001-pembanding-luar-alat-dan/README.md) | aktif | NORTH-STAR, ARS-000 | D-001, RISET-002, RISET-003, RISET-004, SKILL-alur-desain-mesin, SKILL-cad-dari-parameter, SKILL-desain-sambungan-las, SKILL-dfm-bom-dan-biaya, SKILL-fungsi-keselamatan-mesin, SKILL-gambar-kerja-terukur, SKILL-higiene-mesin-pangan, SKILL-hitung-motor-dan-panel, SKILL-hitung-rangka-dan-poros, SKILL-rancang-conveyor-ulir, SKILL-tingkat-simulasi-mesin, SKILL-urutan-kontrol-dan-io |
| RISET-002 | riset | [Inventaris metode fisika dan matematika untuk desain mesin](01-riset/RISET-002-inventaris-fisika-dan-ma/README.md) | aktif | RISET-001, ARS-000, D-001, D-003 | D-001, D-003, D-004, RISET-004, SKILL-cad-dari-parameter |
| RISET-003 | riset | [Pola kerja dari paket handoff konsep mesin](01-riset/RISET-003-pola-kerja-dari-paket-ha/README.md) | aktif | NORTH-STAR, ARS-000, RISET-001 | D-002, SKILL-gambar-kerja-terukur, SKILL-gerbang-naik-skala, SKILL-kapasitas-waktu-siklus, SKILL-parameter-satu-sumber, SKILL-rancang-conveyor-ulir, SKILL-status-angka-bertanda, SKILL-tingkat-simulasi-mesin |
| RISET-004 | riset | [Riset luar desain mesin agentik dan evaluasi](01-riset/RISET-004-riset-luar-desain-mesin/README.md) | aktif | RISET-001, RISET-002, D-001, D-004 | D-005, D-006, EPIC-003, RISET-005, SKILL-cek-geometri-vs-hitung, SKILL-lisensi-sebelum-bundel, SKILL-serah-terima-terstruktur |
| RISET-005 | riset | [Menilai sumber publik untuk topik desain mesin](01-riset/RISET-005-panen-konten-rekayasa-te/README.md) | aktif | RISET-004 | D-006, EPIC-003, SKILL-lisensi-sebelum-bundel |
| RISET-007 | riset | [Umpan balik pemakaian pertama](01-riset/RISET-007-umpan-balik-pemakaian-pe/README.md) | aktif | RISET-006, EPIC-004, D-003 | RISET-008, RISET-009 |
| RISET-008 | riset | [Metode pemeriksaan rig dan simulasi mesin](01-riset/RISET-008-pelajaran-iterasi-rig-da/README.md) | aktif | RISET-006, RISET-007 | RISET-009, SKILL-cek-geometri-vs-hitung, SKILL-fungsi-keselamatan-mesin, SKILL-gambar-kerja-terukur, SKILL-gerbang-model-beku, SKILL-hitung-motor-dan-panel, SKILL-komponen-mudah-didapat, SKILL-paket-gambar-dua-lapis, SKILL-rancang-conveyor-ulir, SKILL-tingkat-simulasi-mesin |
| ARS-000 | arsitektur | [Arsitektur MiganMecan (gambaran besar)](02-arsitektur/ARSITEKTUR.md) | draft | NORTH-STAR | ARS-001, D-001, RISET-001, RISET-002, RISET-003, SKILL-alur-desain-mesin |
| ARS-001 | arsitektur | [Kerangka kerja dan runtime MiganMecan](02-arsitektur/ARS-001-kerangka-kerja-dan-runti.md) | aktif | ARS-000, D-005, D-006 | ARS-002, PRD-001 |
| ARS-002 | arsitektur | [Model data dan ERD](02-arsitektur/ARS-002-model-data-dan-erd.md) | aktif | ARS-001, D-002 | PRD-001, SKILL-serah-terima-terstruktur |
| CLUSTER-inti | cluster | [Inti](03-cluster/CLUSTER-inti.md) | aktif |  |  |
| PRD-001 | prd | [MiganMecan pustaka skill harness dan runtime](04-prd/PRD-001-miganmecan-pustaka-skill.md) | aktif | ARS-001, ARS-002, D-005, D-006 | EPIC-001, EPIC-002, EPIC-003 |
| EPIC-001 | epic | [Harness evaluasi skill](05-epic/EPIC-001-harness-evaluasi-skill/README.md) | aktif | PRD-001, D-006 | FUNGSI-uji-berdampak-gerbang-in, SKILL-soal-emas-dan-metamorfik |
| EPIC-003 | epic | [Skill baru dari riset dan panen](05-epic/EPIC-003-skill-baru-dari-riset-da/README.md) | aktif | PRD-001, RISET-004, RISET-005 |  |
| SKILL-alur-desain-mesin | skill | [Alur desain mesin pabrik](../.agents/skills/alur-desain-mesin/SKILL.md) | draft | ARS-000, RISET-001 |  |
| SKILL-gerbang-naik-skala | skill | [Gerbang naik skala](../.agents/skills/gerbang-naik-skala/SKILL.md) | draft | RISET-003 |  |
| SKILL-lisensi-sebelum-bundel | skill | [Cek lisensi sebelum membundel](../.agents/skills/lisensi-sebelum-bundel/SKILL.md) | draft | RISET-004, RISET-005 |  |
| SKILL-parameter-satu-sumber | skill | [Parameter satu sumber](../.agents/skills/parameter-satu-sumber/SKILL.md) | draft | RISET-003 |  |
| SKILL-serah-terima-terstruktur | skill | [Serah terima terstruktur antarperan](../.agents/skills/serah-terima-terstruktur/SKILL.md) | draft | ARS-002, RISET-004 |  |
| SKILL-soal-emas-dan-metamorfik | skill | [Soal emas dan cek metamorfik](../.agents/skills/soal-emas-dan-metamorfik/SKILL.md) | draft | D-006, EPIC-001 | SKILL-uji-hanya-yang-terdampak |
| SKILL-status-angka-bertanda | skill | [Status angka bertanda](../.agents/skills/status-angka-bertanda/SKILL.md) | draft | RISET-003 | FUNGSI-laju-umpan-manual-dan-ba |
| D-002 | keputusan | [Tingkat kalibrasi pada status angka](07-keputusan/D-002-tingkat-kalibrasi-pada-s.md) | aktif | RISET-003 | ARS-002, D-006 |
| D-003 | keputusan | [Rumah kode kalkulator](07-keputusan/D-003-rumah-kode-kalkulator.md) | aktif | RISET-002, D-001 | D-005, FUNGSI-laju-umpan-manual-dan-ba, RISET-002, RISET-007 |
| D-005 | keputusan | [Tumpukan runtime dan bahasa](07-keputusan/D-005-tumpukan-runtime-dan-bah.md) | aktif | RISET-004, D-001, D-003 | ARS-001, FUNGSI-uji-berdampak-gerbang-in, PRD-001 |
| D-006 | keputusan | [Evaluasi skill dengan hakim deterministik dan set tersembunyi](07-keputusan/D-006-evaluasi-skill-dengan-ha.md) | aktif | RISET-004, RISET-005, D-002 | ARS-001, EPIC-001, FUNGSI-uji-berdampak-gerbang-in, PRD-001, SKILL-soal-emas-dan-metamorfik, SKILL-uji-hanya-yang-terdampak |

## kalkulator

| ID | Jenis | Judul | Status | Terkait | Dirujuk oleh |
|---|---|---|---|---|---|
| FUNGSI-celah-tangan-pelindung-v | fungsi | [Celah tangan pelindung vs jarak aman](06-fungsi/FUNGSI-celah-tangan-pelindung-v.md) | draft | RISET-009, SKILL-fungsi-keselamatan-mesin |  |
| FUNGSI-laju-umpan-manual-dan-ba | fungsi | [Laju umpan manual dan batas tangan](06-fungsi/FUNGSI-laju-umpan-manual-dan-ba.md) | aktif | SKILL-kapasitas-waktu-siklus, SKILL-status-angka-bertanda, SKILL-tingkat-simulasi-mesin, D-003 | RISET-009 |
| FUNGSI-sisi-operator-kiri-kanan | fungsi | [Sisi operator: kiri kanan dari posisi orang](06-fungsi/FUNGSI-sisi-operator-kiri-kanan.md) | aktif | RISET-009 |  |
| FUNGSI-susunan-bagian-pada-as | fungsi | [Susunan bagian pada as](06-fungsi/FUNGSI-susunan-bagian-pada-as.md) | draft | RISET-009 |  |

## las-dan-fabrikasi

| ID | Jenis | Judul | Status | Terkait | Dirujuk oleh |
|---|---|---|---|---|---|
| CLUSTER-las-dan-fabrikasi | cluster | [Las dan fabrikasi](03-cluster/CLUSTER-las-dan-fabrikasi.md) | draft |  |  |
| SKILL-desain-sambungan-las | skill | [Desain sambungan las](../.agents/skills/desain-sambungan-las/SKILL.md) | draft | RISET-001 |  |
| SKILL-higiene-mesin-pangan | skill | [Higiene mesin pangan](../.agents/skills/higiene-mesin-pangan/SKILL.md) | draft | RISET-001 |  |

## listrik-mesin

| ID | Jenis | Judul | Status | Terkait | Dirujuk oleh |
|---|---|---|---|---|---|
| CLUSTER-listrik-mesin | cluster | [Listrik mesin](03-cluster/CLUSTER-listrik-mesin.md) | draft |  |  |
| SKILL-hitung-motor-dan-panel | skill | [Hitung motor dan panel](../.agents/skills/hitung-motor-dan-panel/SKILL.md) | draft | RISET-001, RISET-008 |  |

## manufaktur-dan-industri

| ID | Jenis | Judul | Status | Terkait | Dirujuk oleh |
|---|---|---|---|---|---|
| CLUSTER-manufaktur-dan-industri | cluster | [Manufaktur dan industri](03-cluster/CLUSTER-manufaktur-dan-industri.md) | draft |  |  |
| SKILL-dfm-bom-dan-biaya | skill | [DFM, BOM, dan biaya](../.agents/skills/dfm-bom-dan-biaya/SKILL.md) | draft | RISET-001 | RISET-006, SKILL-komponen-mudah-didapat |
| SKILL-kapasitas-waktu-siklus | skill | [Kapasitas dan waktu siklus](../.agents/skills/kapasitas-waktu-siklus/SKILL.md) | draft | RISET-003 | FUNGSI-laju-umpan-manual-dan-ba |
| SKILL-komponen-mudah-didapat | skill | [komponen-mudah-didapat](../.agents/skills/komponen-mudah-didapat/SKILL.md) | draft | RISET-006, SKILL-dfm-bom-dan-biaya, RISET-008 |  |
| SKILL-paket-gambar-dua-lapis | skill | [Paket gambar dua lapis](../.agents/skills/paket-gambar-dua-lapis/SKILL.md) | draft | RISET-008, RISET-006, SKILL-gambar-kerja-terukur, SKILL-gerbang-model-beku |  |

## mekanik-dan-desain

| ID | Jenis | Judul | Status | Terkait | Dirujuk oleh |
|---|---|---|---|---|---|
| RISET-006 | riset | [Pemeriksaan keterbacaan gambar kerja dan ketersediaan komponen](01-riset/RISET-006-pelajaran-paket-gambar-k/README.md) | aktif | SKILL-gambar-kerja-terukur, SKILL-dfm-bom-dan-biaya | EPIC-004, RISET-007, RISET-008, SKILL-gerbang-model-beku, SKILL-komponen-mudah-didapat, SKILL-paket-gambar-dua-lapis |
| CLUSTER-mekanik-dan-desain | cluster | [Mekanik dan desain](03-cluster/CLUSTER-mekanik-dan-desain.md) | draft |  |  |
| EPIC-004 | epic | [Gambar kerja terbaca dan komponen mudah didapat](05-epic/EPIC-004-gambar-kerja-terbaca-dan/README.md) | aktif | RISET-006 | RISET-007 |
| SKILL-gambar-kerja-terukur | skill | [Gambar kerja terukur](../.agents/skills/gambar-kerja-terukur/SKILL.md) | draft | RISET-001, RISET-003, RISET-008 | RISET-006, SKILL-paket-gambar-dua-lapis |
| SKILL-hitung-rangka-dan-poros | skill | [Hitung rangka dan poros](../.agents/skills/hitung-rangka-dan-poros/SKILL.md) | draft | RISET-001 |  |
| SKILL-rancang-conveyor-ulir | skill | [Rancang conveyor ulir](../.agents/skills/rancang-conveyor-ulir/SKILL.md) | draft | RISET-001, RISET-003, RISET-008 |  |

## mekatronika-dan-otomasi

| ID | Jenis | Judul | Status | Terkait | Dirujuk oleh |
|---|---|---|---|---|---|
| CLUSTER-mekatronika-dan-otomasi | cluster | [Mekatronika dan otomasi](03-cluster/CLUSTER-mekatronika-dan-otomasi.md) | draft |  |  |
| SKILL-fungsi-keselamatan-mesin | skill | [Fungsi keselamatan mesin](../.agents/skills/fungsi-keselamatan-mesin/SKILL.md) | draft | RISET-001, RISET-008 | FUNGSI-celah-tangan-pelindung-v |
| SKILL-urutan-kontrol-dan-io | skill | [Urutan kontrol dan I/O](../.agents/skills/urutan-kontrol-dan-io/SKILL.md) | draft | RISET-001 |  |
