---
name: hitung-motor-dan-panel
description: Pakai untuk memilih motor, gearmotor, dan VFD serta menyusun daftar beban, arus, kabel, susut tegangan, pengaman, dan diagram satu garis panel mesin (IEC 60204-1, PUIL 2020 atau SNI 0225:2020).
id: SKILL-hitung-motor-dan-panel
jenis: skill
judul: Hitung motor dan panel
status: draft
cluster: listrik-mesin
terkait: [RISET-001, RISET-008]
dibuat: 2026-12-13
diubah: 2026-12-14
---

# Hitung motor dan panel

## Langkah
1. Dari beban: torsi dan rpm keluaran → gearmotor dengan torsi keluaran ≥ beban × faktor layanan.
2. Daya motor: `daya_motor_kw(daya_beban, η_transmisi..., faktor_layanan)`.
3. Arus: data pelat nama bila ada; bila belum `arus_3fasa_a(...)` (status `asumsi`).
4. Cara start: DOL, bintang-segitiga, soft starter, atau VFD (kecepatan berubah, start lembut, deteksi beban lebih).
5. Kabel: kapasitas hantar arus dari tabel aturan instalasi (sebut tabel yang dipakai) × faktor koreksi (suhu, pengelompokan, cara pasang) = Iz.
   Koordinasi dengan pengaman: **Ib ≤ In ≤ Iz** (Ib = arus desain, In = rating pengaman, Iz = kapasitas kabel setelah koreksi); untuk breaker tambah **I2 ≤ 1,45·Iz**.
   Rujukan: IEC 60364-4-43 (proteksi arus lebih) dan https://www.electrical-installation.org/enwiki/Practical_values_for_a_protective_scheme .
6. `susut_tegangan_3fasa_persen(...)` dibanding batas bersumber.
7. Panel: pemutus utama yang bisa dikunci, henti darurat, trafo/catu kontrol (24 VDC pilihan umum, bukan kewajiban; pilih dan sebut dasarnya), rating IP, ruang cadangan.

## Penggerak lokal bengkel kecil dan pasokan 1 fasa (RISET-008, F13)
Pola umum: motor induksi biasa + sabuk V + gearbox cacing. Dua pemeriksaan yang sering terlewat:
- **Torsi keluar gearbox: dua cek, dua efisiensi.**
  - *Motor kuat memutar beban:* `mekanik.torsi_keluar_reduktor_nm(P, n, i, η_bawah)` (torsi nominal motor) ≥ torsi beban.
    Pakai η **start/statis** yang rendah: η gearbox cacing saat mulai jalan jauh di bawah η jalan dan turun dengan rasio.
  - *Gearbox kuat menahan macet:* `mekanik.torsi_macet_reduktor_nm(P, n, i, η_atas, faktor)` = torsi maksimum motor × i × η
    **jalan** (yang tinggi, lebih banyak torsi sampai ke keluaran). `faktor` = T_maks/T_nominal motor: ±2–3 untuk start
    langsung (DOL; baca torsi maksimum dan torsi rotor terkunci di lembar data motor), atau batas arus VFD (mis. 1,5 untuk
    150 %). Bandingkan dengan torsi maksimum/puncak katalog gearbox **sesudah faktor layanan katalog** (jam kerja per
    hari, jumlah start per jam, jenis beban kejut).
  - Macet **mendadak** menambah torsi inersia rotor dan beban berputar di atas torsi maksimum motor, jadi angka di atas
    batas bawah. Pakai faktor layanan kejut dari katalog, atau pasang kopling selip / pembatas torsi (torque limiter) di sisi gearbox.
  - Faktor torsi, η, dan faktor layanan berstatus `asumsi` sampai dicek ke lembar data motor, setelan VFD, dan katalog gearbox.
  - Beberapa rol pada satu gearbox kecil melebihi rating: `mekanik.jumlah_reduktor_min(beban_total, rating, pakai_maks)`;
    hasilnya biasanya **satu modul penggerak per jalur**.
- **Pasokan 1 fasa: start bergiliran.** `listrik.anggaran_arus_start_bergiliran_a(jalan, start)` memberi total arus jalan,
  puncak saat motor dinyalakan satu per satu (Σjalan − jalan_k + start_k, terburuk atas k), batas konservatif
  (Σjalan + start terbesar) dan puncak bila serentak. Anggaran = jumlah arus jalan + start terbesar; jeda antar start
  dibuat dengan timer kontaktor (syarat kendali, tidak dihitung di fungsi). Arus start nyata: ukur dengan tang ampere.
- Arus dijumlah secara aritmetika (batas atas; arus start dan arus jalan tidak sefase). Turun tegangan saat start dan
  kurva trip MCB dicek terpisah.
- Tes: `tests/unit/test_putaran8.py::TestPenggerakDanListrik` (tangan + properti: bergiliran ≤ konservatif ≤ ... ≤ serentak),
  `tests/unit/test_putaran9.py::TestTorsiMacetF1`.

## Tes merah (wajib hijau)
- [ ] Tiap baris motor lengkap (daya, rpm, torsi, arus, start, proteksi).
- [ ] Ib ≤ In ≤ Iz untuk tiap sirkuit; tidak ada pengaman berating di atas kapasitas kabel yang sudah dikoreksi (Iz). Breaker: I2 ≤ 1,45·Iz.
- [ ] Susut tegangan dalam batas yang bersumber.
- [ ] Pembumian semua bagian logam terbuka.
- [ ] Penurunan rating VFD karena suhu/ketinggian dicatat bila relevan.

## Alat & kalkulator
`miganpy.machine.electrical`, `mechanics.motor_power_kw`, `mechanics.torque_nm` (MiganPy). Selama MiganPy (monorepo Migan) belum terbit publik, salinan publik di repo ini yang berlaku: `src/miganmecan/listrik.py` (arus, susut tegangan) dan `src/miganmecan/mekanik.py` (daya, torsi).

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
