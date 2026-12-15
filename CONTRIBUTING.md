# Contributing to MiganMecan

[English](#english) · [Bahasa Indonesia](#bahasa-indonesia)

## English

### Report an issue

Search existing issues first. Include your Python version, operating system, the function or document affected,
and a minimal reproduction with synthetic inputs. For a numerical issue, include units, expected and actual
results, and a reference or independent hand calculation.

### Submit a pull request

1. Keep the change focused and describe the problem and the evidence for the fix.
2. For a bug or new calculation, write a regression test and show it failing before the fix. Preserve the
   existing assertions and check the expected result against an independent hand calculation where applicable.
3. Run both commands in the [README](README.md#run-the-tests). When changing a formula or evaluator, also run
   `python -B tests/mutasi_kalkulator.py`. Include the results with the PR.
4. Update the relevant documentation and label every invented example **SINTETIS**. Include units and the
   source or status of numerical inputs.

Keep project, employer, and client data out of issues, PRs, fixtures, and screenshots. Link to the official
standards page and describe its scope in your own words. Use synthetic data for examples and tests. Submit
only work you have the right to contribute under the [MIT license](LICENSE) and leave copyrighted standard
tables out of submissions.

### Code of conduct

Treat contributors with respect, discuss evidence and changes constructively, and respect other people's privacy.
Harassment, discrimination, and disclosure of private information are grounds for removal from the discussion.

## Bahasa Indonesia

### Melaporkan isu

Cari isu yang sudah ada. Sertakan versi Python, sistem operasi, fungsi atau dokumen yang terdampak, serta cara
mengulang masalah dengan masukan sintetis. Untuk masalah angka, tulis satuan, hasil yang diharapkan, hasil yang
muncul, dan rujukan atau hitungan tangan independen.

### Mengajukan pull request

1. Batasi perubahan pada masalah yang dibahas. Tulis masalah dan bukti perbaikannya.
2. Untuk bug atau perhitungan baru, tulis tes regresi dan buktikan gagal sebelum perbaikan. Pertahankan asersi
   yang ada dan cocokkan hasil dengan hitungan tangan independen jika relevan.
3. Jalankan kedua perintah di [README](README.md#menjalankan-tes). Untuk perubahan rumus atau penilai, jalankan
   juga `python -B tests/mutasi_kalkulator.py`. Sertakan hasilnya dalam PR.
4. Perbarui dokumen terkait dan beri label **SINTETIS** pada setiap contoh buatan. Tulis satuan dan sumber atau
   status angka.

Jaga data proyek, tempat kerja, dan klien agar tetap di ruang privat. Tautkan halaman resmi standar dan
jelaskan cakupannya dengan kata sendiri. Pakai data sintetis dalam contoh dan tes. Kirim hanya karya yang
boleh Anda kontribusikan dengan [lisensi MIT](LICENSE). Untuk tabel standar berhak cipta, sertakan rujukan saja.

### Kode etik

Hormati sesama kontributor, bahas bukti dan perubahan secara konstruktif, dan jaga privasi orang lain.
Pelecehan, diskriminasi, dan pengungkapan informasi privat dapat berujung pada penghapusan dari diskusi.
