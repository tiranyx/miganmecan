---
name: hitung-rangka-dan-poros
description: Pakai untuk hitungan screening rangka baja, balok, kolom, poros, dan bantalan mesin (beban, momen, lendutan, tekuk, diameter poros, umur bantalan) dengan hitungan kalkulator yang dicek silang ke hitungan tangan bersumber.
id: SKILL-hitung-rangka-dan-poros
jenis: skill
judul: Hitung rangka dan poros
status: draft
cluster: mekanik-dan-desain
terkait: [RISET-001]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# Hitung rangka dan poros

## Langkah
1. Daftar kasus beban: mati, hidup/produk, dinamis/kejut, angkat dan pindah, perawatan (orang berdiri).
2. Diagram benda bebas tiap komponen penahan beban.
3. Balok: `balok_sederhana_merata` / `balok_sederhana_titik_tengah`; kolom: `beban_kritis_euler_n` dengan K sesuai tumpuan.
4. Penampang: pakai tabel profil pabrik bila ada. `momen_inersia_pipa_kotak_m4` mengabaikan radius sudut
   (sedikit lebih besar dari tabel), jadi hanya untuk screening. Fungsi itu mengembalikan inersia terhadap sumbu
   sejajar lebar (lentur ke arah tinggi): sumbu kuat hanya bila tinggi ≥ lebar; tukar sisi untuk sumbu lainnya.
5. Tegangan σ = M/Z dibanding `tegangan_izin_pa(σy, FS)`; FS dan batas lendutan ditetapkan proyek dengan sumber.
6. Poros: `diameter_poros_gabungan_m` (Km, Kt). Bawaan Km=1,5 dan Kt=1,0 setara faktor kode poros ASME klasik untuk poros berputar dengan beban bertahap; pilih ulang untuk beban kejut (nama saja, tabel tidak disalin). Tambah konsentrasi tegangan alur pasak, cek putaran kritis.
7. Bantalan: `umur_bantalan_jam` ≥ target jam operasi; beban ekuivalen dari katalog pabrik bantalan.
8. Cek silang: bandingkan hasil kalkulator dengan hitungan tangan atau contoh soal bersumber (buku elemen mesin). FEA rangka 3D sebagai jalur kedua **ditunda** (D-004; kandidat `PyNiteFEA`, MIT, bukan paket `PyNite` yang basi); tulis "tanpa FEA" di laporan hitung.

## Tes merah (wajib hijau)
- [ ] Semua kasus beban tertulis, termasuk perawatan dan angkat.
- [ ] FS tiap komponen tertulis dengan alasan.
- [ ] Batas lendutan bersumber (bukan karangan agen).
- [ ] Hasil kalkulator cocok dengan hitungan tangan/contoh soal bersumber dalam toleransi tertulis, atau selisihnya dijelaskan.
- [ ] Rumus baru masuk kalkulator dengan tes merah dulu.

## Alat & kalkulator
Salinan publik `src/miganmecan/mekanik.py` di repo ini yang berlaku sekarang; rumah tujuannya `miganpy.machine.mechanics` di MiganPy (monorepo Migan, belum publik; D-003). Sumber rumus: buku elemen mesin (Shigley / Mott / Budynas), relasi baku.

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
