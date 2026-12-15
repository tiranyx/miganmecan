---
name: urutan-kontrol-dan-io
description: Pakai untuk menyusun urutan proses, mode operasi (manual, semi, otomatis, perawatan), state machine, dan daftar I/O mesin sebelum memilih PLC atau menulis program IEC 61131-3.
id: SKILL-urutan-kontrol-dan-io
jenis: skill
judul: Urutan kontrol dan I/O
status: draft
cluster: mekatronika-dan-otomasi
terkait: [RISET-001]
dibuat: 2026-12-13
diubah: 2026-12-13
---

# Urutan kontrol dan I/O

## Langkah
1. Tulis siklus normal dalam kalimat pendek, satu langkah satu baris.
2. State machine: Mati → Siap → Jalan ↔ Tahan → Gangguan → Darurat → Perawatan. Tiap transisi punya syarat.
3. Daftar gangguan: macet, sensor putus, pintu dibuka, listrik/udara hilang, beban lebih, e-stop.
4. Daftar I/O diturunkan dari urutan: Tag | Jenis (DI/DO/AI/AO) | Perangkat | Fungsi | Keadaan aman saat putus.
5. Jumlah per baris boleh berupa aturan `{"per": "motor", "kali": 2}` (2 titik per motor) atau `"terbuka"` bila masih
   menunggu penilaian risiko. Hitung per varian dengan `miganmecan.daftar_io.jumlah_io(baris, {"motor": 6, "line": 2})`:
   baris terbuka didaftar terpisah, tidak dihitung nol.
6. Ukuran PLC: `daftar_io.kapasitas_dengan_cadangan(jumlah, cadangan)` dengan cadangan yang ditetapkan proyek (tulis
   angkanya dan alasannya). Ukuran PLC belum final selama masih ada baris terbuka.
7. Struktur program: satu blok fungsi per modul; logika keselamatan terpisah (skill `fungsi-keselamatan-mesin`).

## Tes merah (wajib hijau)
- [ ] Tiap state punya syarat masuk dan keluar.
- [ ] Tiap keluaran punya keadaan aman saat daya hilang.
- [ ] Tiap sensor punya perilaku saat kabel putus.
- [ ] Deteksi macet ada (sensor atau batas arus/torsi) dan reaksinya tertulis.
- [ ] Cadangan I/O tertulis.

## Status

DRAF (13 Des 2026). Belum dipakai di proyek nyata. Naik ke `teruji` setelah dipakai satu proyek dan lolos review manusia; temuan review ditulis balik ke skill ini.
