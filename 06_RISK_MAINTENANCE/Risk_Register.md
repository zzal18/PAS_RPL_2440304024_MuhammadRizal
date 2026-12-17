# Daftar Risiko (Risk Register) — JadwalKonsul
Muhammad Rizal · NPM 2440304024 · Proyek 4 · Versi 1.1 (16 Desember 2026)

**Skala:** Kemungkinan dan Dampak dinilai Rendah / Sedang / Tinggi. Status: Terbuka / Ditangani / Selesai.
**Pemilik risiko:** seluruhnya Muhammad Rizal, karena proyek dikerjakan secara individu.

## Daftar risiko (Lampiran F)

| ID Risiko | Pernyataan Risiko | Kemungkinan | Dampak | Respons | Pemilik | Status |
|---|---|---|---|---|---|---|
| R-01 | Waktu pengerjaan terbatas (pengumpulan 18 Desember 2026) sehingga laporan atau presentasi tidak selesai tepat waktu. | Sedang | Tinggi | Mitigasi: jadwal harian per tahap; fitur inti diselesaikan lebih awal (12 Desember); tidak menambah fitur di luar kebutuhan; laporan dikerjakan bertahap pada 17 Desember; pengumpulan disiapkan pada 18 Desember pagi. | Muhammad Rizal | Ditangani |
| R-02 | Kesalahan pada logika pemesanan sehingga satu slot dipesan dua mahasiswa atau slot dosen saling tumpang tindih. | Sedang | Tinggi | Mitigasi: aturan BR-01 dan BR-03 divalidasi di sisi server; diuji otomatis pada TC-04, TC-05, dan TC-08; tes diperiksa dengan merusak aturan secara sengaja untuk memastikan tes benar-benar mendeteksi pelanggaran. | Muhammad Rizal | Ditangani |
| R-03 | Kehilangan kode atau data proyek karena laptop rusak, file terhapus, atau salah timpa. | Rendah | Tinggi | Mitigasi: setiap tahap di-commit dan di-push ke GitHub; `.gitignore` menjaga repositori tetap bersih; salinan folder final diunggah ke Google Drive saat pengumpulan. | Muhammad Rizal | Ditangani |
| R-04 | Pengguna mengakses fitur atau data yang bukan haknya (mahasiswa membuka halaman dosen/admin, atau dosen mengubah data dosen lain). | Sedang | Tinggi | Mitigasi: pembatasan akses per role (`role_required`) dan pemeriksaan kepemilikan data (hasilnya 404); diuji pada TC-19 beserta screenshot Forbidden. | Muhammad Rizal | Ditangani |
| R-05 | Tampilan aplikasi rusak saat demo karena Bootstrap dimuat dari CDN dan koneksi internet bermasalah. | Sedang | Sedang | Mitigasi: memastikan koneksi sebelum demo; menyiapkan screenshot dan rekaman cadangan sesuai anjuran panduan. Opsi lanjutan: menyimpan berkas Bootstrap secara lokal di folder aplikasi. | Muhammad Rizal | Terbuka |
| R-06 | Penulis tidak dapat menjelaskan kode atau dokumen saat klarifikasi karena sebagian artefak disusun dengan bantuan AI. | Sedang | Tinggi | Mitigasi: membaca ulang dan memahami setiap berkas; menuliskan alasan keputusan desain di laporan; mencantumkan pernyataan penggunaan AI; latihan tanya jawab klarifikasi sebelum presentasi. | Muhammad Rizal | Terbuka |
| R-07 | Perubahan kebutuhan pada tahap akhir (Change Request) merusak fitur yang sudah berjalan. | Sedang | Sedang | Mitigasi: perubahan dikerjakan di cabang (branch) terpisah; 23 tes otomatis dijalankan ulang sebagai uji regresi sebelum digabung ke cabang utama. Hasil: CR-01 digabung ke `main` (commit `140b561`) dengan regresi 23 passed dan uji penuh 26 passed. | Muhammad Rizal | Ditangani |

## Keterkaitan dengan bukti

| Risiko | Bukti pendukung |
|---|---|
| R-01 | Riwayat commit Git per tahap; jadwal pada laporan |
| R-02 | TC-04, TC-05, TC-08 pada `05_TEST_EVIDENCE/Kasus_Uji.md` (PASS, 16 Desember 2026) |
| R-03 | Repositori GitHub dan riwayat commit |
| R-04 | TC-19 (PASS) dan screenshot Forbidden pada `05_TEST_EVIDENCE/` |
| R-05 | Screenshot dan rekaman cadangan (disiapkan sebelum presentasi) |
| R-06 | Pernyataan penggunaan AI dan refleksi pada `09_REFLEKSI/` |
| R-07 | Dokumen Change Request dan hasil uji regresi pada `06_RISK_MAINTENANCE/` |

## Catatan pembaruan
Status pada tabel adalah kondisi per 16 Desember 2026. R-07 sudah diperbarui menjadi Ditangani setelah CR-01 selesai. Perbarui status R-01, R-05, dan R-06 sebelum pengumpulan pada 18 Desember 2026, sesuai keadaan sebenarnya saat itu.
