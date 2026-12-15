---
id: D-006
jenis: keputusan
judul: Evaluasi skill dengan hakim deterministik dan set tersembunyi
status: aktif
cluster: inti
terkait: [RISET-004, RISET-005, D-002]
dibuat: 2026-12-13
diubah: 2026-12-13
---
# Evaluasi skill dengan hakim deterministik dan set tersembunyi

**Status: aktif.** Diputuskan dalam mandat pemilik repo, 13 Des 2026, untuk memperkuat riset, penilaian, dan evaluasi.

## Konteks
Skill dan kartu peran MiganMecan selama ini hanya punya daftar cek yang dibaca agen sendiri. RISET-004 menemukan:
agen menyetel diri ke cek yang terlihat lalu gagal di verifier tersembunyi (CADAgentBench); kode CAD yang jalan
sering salah geometri (RealCADBench); skor hakim LLM dan ukuran geometri bisa bergerak berlawanan (satu perbandingan RealCADBench). Belum ditemukan benchmark terbuka yang
memeriksa hasil hitung desain mesin terhadap rumus dalam pencarian RISET-004 (cakupan terbatas, bukan tinjauan sistematis).

## Keputusan
1. **Hakim utama deterministik.** Jawaban agen dinilai oleh kode: nilai dibanding oracle kalkulator teruji dalam
   toleransi tertulis, satuan harus cocok, status angka tidak boleh lebih tinggi dari yang sah (D-002), sumber wajib ada.
2. **Dua set soal.** *Terbuka* (`evals/soal/`, contoh dan regresi, boleh dibaca agen) dan *tersembunyi* (di luar repo,
   ditunjuk lewat variabel `MECAN_SET_TERSEMBUNYI`, tidak dirujuk di brief agen pembuat). Set tersembunyi dirotasi
   bila pernah bocor ke konteks agen.
3. **Tiga cek tambahan** selain soal emas:
   - *metamorfik*: beban ×2 → tegangan ×2; panjang kantilever ×2 → lendutan ×8; ganti satuan → hasil setara;
   - *mutasi masukan*: salah satuan, faktor hilang, angka tanpa status → harus ditolak;
   - *mutasi oracle*: kalkulator dirusak sengaja → harness harus gagal (mencegah harness yang selalu lulus).
4. **Baseline wajib.** Tiap skill dinilai dengan dan tanpa skill (atau dengan peran vs agen tunggal) pada model yang sama.
   Klaim "skill membantu" atau "lima peran lebih baik" baru boleh ditulis bila selisihnya melewati ambang yang dikunci
   sebelum jalan (pra-daftar).
5. **Penilai ≠ pembuat.** Status tidak naik oleh verifier yang sama dengan pembuatnya. LLM-judge hanya untuk butir
   naratif (kejelasan, kelengkapan), dengan rubrik ya/tidak, tukar posisi, dan model hakim berbeda dari penghasil.
6. **Format soal emas** termasuk format "kartu kenapa gagal" (studi kasus kegagalan; RISET-005 kandidat 17).

## Alasan (angka/bukti)
- RealCADBench: executability 0,57–0,81 vs Solid IoU 0,28–0,54 (RISET-004 temuan 1).
- CADAgentBench: overfit ke cek in-loop (RISET-004 temuan 2).
- Uji mutasi kalkulator bisa diulang: `python -B tests/mutasi_kalkulator.py` menerapkan mutan bernama pada salinan sementara repo dan
  mengharapkan suite `tests/unit` gagal untuk tiap mutan. Lima mutan kelompok `kalkulator` (status, inersia, diameter poros, arus 3 fasa,
  throat las) tertangkap; skrip yang sama juga menjalankan mutan domain, penilai, dan CLI dan mencetak `N/N mutan tertangkap`
  (dijalankan 13 Des 2026: 60/60; mutan yang membuat suite tidak jalan atau hanya membuat kode crash, seperti NameError
  atau ImportError, dihitung tidak sah, bukan tertangkap). Itu bukti di tingkat kalkulator dan harness, bukan bukti bahwa skill membantu agen.

## Konsekuensi / batas
- Di satu laptop, "tersembunyi" bersifat prosedural (path tidak diberikan ke agen pembuat), bukan isolasi teknis.
  Isolasi penuh butuh penilai di sesi/mesin terpisah; dicatat sebagai risiko di PRD-001.
- `periksa` memastikan soal konsisten dengan teksnya: nilai dan satuan tiap masukan, status masukan, satuan yang diminta.
  Ia tidak menangkap pembuat soal yang sengaja berbohong lewat kalimat negasi (tinjauan putaran 5: 8/9 serangan ditolak,
  yang lolos adalah negasi semantik) atau menukar label dua masukan dengan potongan yang sama-sama ada di teks
  (tinjauan putaran 6). Potongan wajib berdiri sendiri dan tidak boleh dipakai dua masukan (RISET-007). Penangkal: soal set tersembunyi dibaca orang kedua dan kuncinya dihitung ulang.
- Alasan gagal untuk set tersembunyi hanya menyebut cek yang gagal, tanpa angka, satuan, atau status yang sah, supaya kunci
  tidak bisa dihitung balik dari laporan.
- Soal butuh hitungan tangan bersumber; menulisnya mahal. Mulai 3–5 soal per peran, tambah dari kasus nyata.
- Angka lulus kecil (n < 30) dilaporkan dengan n dan selang Wilson, bukan persen saja.

## Cara membatalkan
Ganti dengan keputusan baru bila ada kerangka eval luar (Inspect AI, Harbor) yang terbukti lebih murah dirawat;
format soal sengaja JSON sederhana supaya bisa diekspor.
