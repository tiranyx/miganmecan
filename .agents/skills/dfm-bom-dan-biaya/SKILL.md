---
name: dfm-bom-dan-biaya
description: Pakai untuk memeriksa desain dari sisi bengkel (DFM dan DFA), menyusun BOM bertingkat dan cut list dari model, rute proses, serta estimasi biaya dan waktu fabrikasi dengan harga bertanda status.
id: SKILL-dfm-bom-dan-biaya
jenis: skill
judul: DFM, BOM, dan biaya
status: draft
cluster: manufaktur-dan-industri
terkait: [RISET-001]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# DFM, BOM, dan biaya

## Langkah
1. Tiap part: buat atau beli; proses (potong laser/plasma, tekuk, bubut, frais, las, finishing).
2. Toleransi yang dijanjikan harus dalam kemampuan proses **bengkel yang dipakai** (minta angka dari bengkel;
   tanpa itu = `asumsi`).
3. DFA: kurangi jenis part, samakan baut dan profil, pakai part katalog, tab-slot untuk posisi las.
4. BOM dibangkitkan dari model/parameter: No | Part | Material | Qty | Massa | Proses | Buat/Beli | Sumber.
5. Cut list per panjang stok yang **dikonfirmasi pemasok**.
6. Biaya = material + jam proses × tarif + part beli + cadangan. Harga tanpa penawaran = `asumsi` + tanggal.

## Tes merah (wajib hijau)
- [ ] Model ↔ BOM satu-satu.
- [ ] Selisih massa model vs BOM tertulis.
- [ ] Tiap harga punya status dan tanggal.
- [ ] `pengadaan.cek_bom` kosong; ringkasan kelas A/B/C tertulis (skill `komponen-mudah-didapat`).
- [ ] Tiap part punya proses dan toleransi yang bisa dicapai prosesnya.
- [ ] Daftar temuan DFM tertulis, termasuk yang ditolak beserta alasannya.

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
