---
name: rancang-conveyor-ulir
description: Pakai untuk merancang atau memeriksa screw conveyor, baik bahan curah (kapasitas volumetrik, fraksi isi, daya) maupun butir diskret yang menggelinding di screw (kecepatan maju, waktu tinggal, laju butir, rpm).
id: SKILL-rancang-conveyor-ulir
jenis: skill
judul: Rancang conveyor ulir
status: draft
cluster: mekanik-dan-desain
terkait: [RISET-001, RISET-003, RISET-008]
dibuat: 2026-12-13
diubah: 2026-12-14
---

# Rancang conveyor ulir

## Langkah
1. Tentukan rezim: **curah** (biji, serbuk) atau **butir diskret** (buah, produk bulat).
2. Curah: `kapasitas_curah_m3_per_jam(D, d, S, n, φ)`. Fraksi isi φ dari kelas bahan (tabel CEMA 350) berstatus
   `asumsi` sampai dicek. Daya = gesekan + bahan + kemiringan, dibagi efisiensi (metode CEMA; belum ada di kalkulator).
3. Diskret: `kecepatan_maju_m_per_s(S, n, f_maju)`, `waktu_tinggal_s(L, v, transfer)`, `laju_butir_per_jam(N, t)`
   (hukum Little), `rpm_untuk_laju(...)` untuk target. `f_maju` < 1 menampung slip: **wajib diukur di uji bangku**.
4. Klaim kapasitas memakai isi normal, bukan ruang maksimum.
5. Tabel sensitivitas: f_maju, N, waktu transfer, rpm.
6. Interferensi ukuran butir vs celah: Monte Carlo distribusi ukuran (benih acak dicatat) (antrean kalkulator).
7. Screw panjang: cek lendutan sebagai balok + bantalan ujung (`hitung-rangka-dan-poros`).

## Pelajaran rig butir bulat (RISET-008)
- **Faktor maju bukan 0,5 bawaan (F8).** Simulasi fisika proyek memberi nilai jelas lebih rendah. Tulis faktor dengan statusnya
  (asumsi / simulasi belum dikalibrasi / ukur); rpm dan kapasitas ikut statusnya (`rpm_untuk_laju`).
  Faktor dari simulasi dihitung dari **umpan terus-menerus sesudah pemanasan**, bukan median per frame dari barisan awal
  (tinjauan proyek menemukan cara hitung awal yang salah; faktor dihitung ulang sesudahnya).
- **Lebar terowongan masuk (F9).** Lebar ≥ 2·D_min mengizinkan dua butir terkecil berdampingan dan saling mengganjal:
  `geometri_rol.cek_lebar_jalur`. Syarat perlu, **bukan cukup**: di bawah 2·D_min butir tetap bisa menjepit serong di dua
  dinding (simulasi proyek masih macet). Pakai dasar V dangkal atau pemandu satu baris, dan uji macet (BELUM DIUJI
  batas aman umum; ukur di rig).
- **Sikat atas satu tinggi (F7).** Satu tinggi tetap hanya cukup bila sebaran puncak butir (D_min..D_max) ≤ lentur bulu yang
  diizinkan: `geometri_rol.cek_tinggi_sikat` menghitung jalan setel yang harus diberi lengan ayun, setelan per jalur, atau
  sortir ukuran. Menaikkan satu rol dalam pasangan tidak mengurangi sebaran
  (dikutip dari studi proyek; BELUM dihitung ulang: fungsi di sini hanya untuk dua rol sejajar).
- **Rol bergigi/berulir bersebelahan (F3):** jarak sumbu ≥ selubung gigi + celah bila motor terpisah **atau ulir kedua
  rol searah** (walau dikopel roda gigi, fase relatif berputar sepanjang sumbu). Selubung tumpang hanya boleh untuk rol
  dikopel dengan gigi lurus atau ulir berlawanan arah, pada fase yang dibangun (skill `cek-geometri-vs-hitung`).
- **Roda gigi lurus pasangan sama (F4):** `transmisi.cek_pasangan_sama`: jarak sumbu a ≥ m·z (longgar tak pernah negatif);
  dua pasang pada satu jalur dipisah bidang bila lingkaran ujung tumpang (`tumpang_selubung_gigi_mm`).
- **Segmen gir datar di atas heliks (F5):** bidang datar tidak mengikuti heliks. Celah ujung gigi tumbuh **kira-kira pangkat
  tiga** sudut busur segmen (bukan kuadrat; 6° → 3° menurunkannya ±8×): `geometri_rol.simpangan_bidang_heliks_m` memberi
  celah untuk bidang lewat dua ujung dan tengah busur (batas atas); bidang yang membagi celah rata (minimax) memberi ±0,65× nilai itu. Kuadrat berlaku untuk jalur lurus di atas busur (`sagitta_busur_m`), linear
  untuk cincin tegak lurus sumbu (`simpangan_tegak_sumbu_m`). Praktis: sedikit gigi per segmen, gerinda dan pas satu-satu.
- **Mur pisau/roda (F6):** `transmisi.ulir_mur_pisau(arah, ada_perlambatan_paksa=...)`. Perlambatan paksa = rem motor, ramp
  turun VFD, injeksi DC, plugging, jog mundur; VFD tanpa rem mekanis tetap termasuk. Dengan salah satunya mur menyusul poros
  dan mengendur: pasang kunci mur mekanis. Perilaku di mesin nyata BELUM DIUJI.
- Tes: `tests/unit/test_putaran8.py` (`TestSelubungRol`, `TestSegmenHeliks`, `TestSikatDanJalur`, `TestPasanganRodaGigi`, `TestUlirMur`),
  `tests/unit/test_putaran9.py` (`TestHeliksSearahB1`, `TestPerlambatanPaksaF2`, `TestBatasF4`).

## Tes merah (wajib hijau)
- [ ] `f_maju` berstatus `asumsi` sampai ada data uji bangku.
- [ ] Besaran waktu dinamai lengkap (total, kontak aktif, transfer).
- [ ] Ada tabel sensitivitas.
- [ ] rpm dalam batas rating gearmotor; torsi screw dari model gesekan/kontak tertulis.

## Alat & kalkulator
`miganpy.machine.conveyor` (MiganPy). Selama MiganPy (monorepo `migan`) belum terbit publik, spike `src/miganmecan/conveyor.py` di repo ini masih berlaku. Standar acuan: ANSI/CEMA 350 (curah; berbayar, rumus persis belum dicek).

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
