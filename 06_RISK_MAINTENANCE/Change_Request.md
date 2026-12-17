# Permintaan Perubahan (Change Request) — CR-01
Muhammad Rizal · NPM 2440304024 · Proyek 4 · JadwalKonsul

## 1. Formulir CR (Lampiran G)

| Komponen | Isi |
|---|---|
| CR ID | CR-01 |
| Pemohon | Muhammad Rizal, sebagai pengguna yang mencoba aplikasi pada uji coba manual |
| Tanggal diminta | 12 Desember 2026 (ditemukan saat uji coba manual fitur riwayat dan rekap) |
| Tanggal disetujui dan dikerjakan | 16 Desember 2026 |
| Perubahan yang Diminta | (1) Menambah filter **rentang tanggal konsultasi** pada riwayat mahasiswa dan riwayat dosen. (2) Menambah filter **dosen** dan filter **status** pada rekap administrator, di samping rentang tanggal yang sudah ada. |
| Alasan | Pada versi awal, riwayat hanya dapat difilter berdasarkan status dan rekap hanya berdasarkan rentang tanggal. Pengguna dengan riwayat yang banyak sulit menemukan konsultasi pada periode tertentu, dan administrator perlu melihat satu dosen atau satu status saja. Permintaan ini sempat ditunda karena panduan menekankan fitur inti, lalu dikerjakan sebagai CR agar proses perubahannya terdokumentasi. |
| Bagian Terdampak | **Kebutuhan** (FR-08, FR-09) · **Antarmuka Pengguna** (3 halaman) · **Pengujian** (3 tes baru) · **Dokumentasi** (requirement, kasus uji, keterlacakan). *Tidak terdampak:* Data (skema database tidak berubah) dan Arsitektur (tetap monolit MVC). |
| Rencana Perubahan | Lihat bagian 3. |
| Pengujian Regresi | Lihat bagian 4. |
| Hasil | Lihat bagian 5. |
| Status CR | **Selesai.** Hasil pada bagian 5 sudah diisi dan cabang digabung ke `main` (commit `140b561`) |

## 2. Analisis dampak

| Artefak | Terdampak | Tindakan |
|---|---|---|
| `02_REQUIREMENT` | Ya: kriteria penerimaan FR-08 dan FR-09 | Diubah, dokumen menjadi versi 1.1 dengan tabel riwayat perubahan |
| Use Case, Class, Activity/Sequence | Tidak | Tidak ada aktor, fungsi, atau entitas baru; filter adalah bagian dari use case "Lihat Riwayat" dan "Lihat Rekap" |
| Diagram Arsitektur | Tidak | Tidak ada komponen baru di luar fungsi bantu pada controller |
| Database | Tidak | Filter hanya menambah kondisi pada query |
| `app/filters.py` | Ya (baru) | Satu tempat untuk membaca status dan rentang tanggal; dipakai tiga halaman |
| `app/mahasiswa.py`, `app/dosen.py` | Ya | Query riwayat menerima filter tanggal; filter tanggal salah menghasilkan 400 dengan pesan |
| `app/admin.py` | Ya | Rekap menerima filter dosen dan status; kolom dibatasi ke status terpilih |
| Template | Ya | `_filter_riwayat.html` (baru) menggantikan `_filter_status.html`; tiga halaman menyesuaikan |
| `tests/test_pengujian.py` | Ya | Tes lama tidak diubah; ditambah TC-25, TC-26, TC-27 |
| `05_TEST_EVIDENCE/Kasus_Uji.md` | Ya | Ditambah baris TC-25 sampai TC-27 dan keterlacakan FR-08/FR-09 |
| Risk Register | Ya | R-07 (risiko perubahan akhir) menjadi bahan uji regresi pada CR ini |

**Keputusan desain**
- Filter tanggal memakai **tanggal konsultasi** (tanggal slot), konsisten dengan rekap admin. Batas tanggal bersifat inklusif.
- Nilai status yang tidak dikenal dianggap "semua status" (tidak menyebabkan error).
- Tanggal terbalik atau format salah ditolak dengan kode 400 dan pesan jelas, tanpa menampilkan data (NFR-05).
- Pembacaan filter dipusatkan di `filters.py` agar aturannya tidak ditulis tiga kali.

## 3. Rencana perubahan dan jejak Git
Seluruh perubahan dikerjakan pada cabang **`cr-01-filter-tanggal-dosen`**, tidak langsung di `main`.

| Langkah | Isi | Commit |
|---|---|---|
| 1 | Perubahan kode (filter) | `8577a19` — `CR-01 (kode): tambah filter tanggal pada riwayat dan filter dosen/status pada rekap` |
| 2 | Uji regresi 23 tes lama (sebelum tes baru ditambahkan) | (hasil dicatat pada bagian 4) |
| 3 | Tes baru TC-25 sampai TC-27, dokumen requirement v1.1, dokumen CR | `098a150` — `CR-01 (tes dan dokumen): tambah TC-25 sampai TC-27, requirement v1.1, dokumen CR` |
| 4 | Uji penuh 26 tes, gabung ke `main` | `140b561` — `Merge CR-01: filter tanggal dan dosen` |

## 4. Pengujian regresi

| No | Pengujian | Perintah | Hasil Diharapkan | Hasil Aktual | Status |
|---|---|---|---|---|---|
| 1 | **Regresi:** 23 tes lama dijalankan pada kode yang sudah diubah, sebelum tes baru ditambahkan | `pytest -v` | 23 passed (fitur lama tidak rusak) | 23 passed dalam 30,98 detik (16 Des 2026) | PASS |
| 2 | **Uji penuh:** 23 tes lama + 3 tes baru | `pytest -v` | 26 passed | 26 passed dalam 36,71 detik, termasuk TC-25, TC-26, TC-27 | PASS |
| 3 | **Uji manual** riwayat dan filter tanggal pada tampilan | lihat bagian 6 | Filter bekerja; tanggal terbalik menampilkan pesan error | Filter bekerja pada riwayat mahasiswa dan riwayat dosen (rentang 13–16 Des 2026, 3 baris sesuai) dan pada rekap admin (dosen Dr. Budi Santoso, status Diajukan, periode 13–15 Des 2026: 1 konsultasi). Kasus tanggal terbalik tidak difoto; kasus itu dicakup TC-27 (otomatis). | PASS |

**Catatan kualitas tes (dibantu AI):** untuk memastikan tes baru benar-benar mendeteksi kesalahan, tujuh aturan filter
dirusak secara sengaja pada salinan kode dan tes dijalankan. Enam perusakan terdeteksi oleh tes yang tepat. Satu
perusakan (filter status pada query rekap) tidak terdeteksi karena kodenya ternyata berlebih; kode berlebih itu
dihapus, dan perusakan yang relevan (pembatasan kolom status) setelahnya terdeteksi oleh TC-26.

## 5. Hasil
| Butir | Hasil |
|---|---|
| Regresi (23 tes lama) | **Lulus**: 23 passed (30,98 detik). Fitur lama tidak terpengaruh oleh perubahan. |
| Uji penuh (26 tes) | **Lulus**: 26 passed (36,71 detik). Fungsi baru terbukti oleh TC-25, TC-26, TC-27. |
| Uji manual | **Lulus** untuk tiga halaman: riwayat mahasiswa, riwayat dosen, dan rekap admin. Screenshot tersimpan di `05_TEST_EVIDENCE/`. |
| Commit langkah 1 | `8577a19` (cabang `cr-01-filter-tanggal-dosen`) |
| Commit langkah 3 | `098a150` (cabang `cr-01-filter-tanggal-dosen`) |
| Commit merge ke `main` | `140b561` (digabung dengan `--no-ff`, sehingga cabang terlihat di riwayat Git) |
| Kesimpulan | Perubahan CR-01 diterapkan tanpa merusak fitur yang sudah ada dan fungsi barunya terbukti berjalan. Cabang `cr-01-filter-tanggal-dosen` sudah digabung ke `main` dan CR dinyatakan selesai. |

**Pengamatan tambahan saat uji manual:** pada screenshot riwayat, reservasi tanggal 15-12-2026 masih berstatus *Diajukan*
meskipun tanggal konsultasinya sudah lewat. Sistem belum menutup (kedaluwarsa) pengajuan yang tidak diproses dosen. Ini
bukan bagian CR-01; dicatat sebagai keterbatasan dan bahan pengembangan lanjutan pada laporan.

## 6. Langkah uji manual
1. Login `andi`, buka **Riwayat Reservasi Saya**, isi **Tanggal konsultasi dari** dan **Sampai**, klik **Terapkan**.
2. Gabungkan dengan filter status. Klik **Reset** untuk kembali.
3. Isi tanggal dari yang lebih besar dari sampai. Harus muncul pesan "Tanggal awal tidak boleh setelah tanggal akhir" dan tabel kosong.
4. Login `budi`, ulangi pada halaman **Riwayat**.
5. Login `admin`, pilih satu dosen, lalu satu status, lalu gabungkan dengan rentang tanggal.
6. Ambil screenshot langkah 1, 3, dan 5 untuk `05_TEST_EVIDENCE/`.
