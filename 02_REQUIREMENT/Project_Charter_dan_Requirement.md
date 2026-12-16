# Project Charter dan Spesifikasi Kebutuhan
**JadwalKonsul — Sistem Penjadwalan Konsultasi Mahasiswa dan Dosen**

| | |
|---|---|
| Nama | Muhammad Rizal |
| NPM | 2440304024 |
| Mata Kuliah | Rekayasa Perangkat Lunak (26TJ453025) |
| Jenis Proyek | Individu |
| Versi Dokumen | 1.1 (16 Desember 2026, setelah CR-01) |

---

## 1. Project Charter (Lampiran A)

| Elemen | Isi |
|---|---|
| Judul Proyek | Sistem Penjadwalan Konsultasi Mahasiswa dan Dosen (nama aplikasi: JadwalKonsul) |
| Masalah Utama | Jadwal konsultasi mahasiswa dan dosen mudah bertabrakan dan disepakati melalui banyak media (WhatsApp, chat, lisan), sehingga status dan riwayat konsultasi sulit dipantau. |
| Pemangku Kepentingan Utama | Mahasiswa, Dosen, Administrator prodi |
| Tujuan | Menyediakan satu sistem terpusat untuk mengelola slot waktu dosen, reservasi konsultasi, persetujuan, perubahan/pembatalan, dan riwayat konsultasi tanpa jadwal bentrok. |
| Ruang Lingkup yang Termasuk (In-Scope) | Login berdasarkan 3 role; dosen mengelola slot waktu; mahasiswa melihat slot dan melakukan reservasi dengan topik; dosen menyetujui/menolak; mahasiswa mengubah/membatalkan; pencatatan status; riwayat konsultasi; rekap konsultasi untuk administrator. |
| Ruang Lingkup yang Tidak Termasuk (Out-of-Scope) | Notifikasi email/WhatsApp, integrasi SIAKAD, fitur video call, aplikasi mobile native, hosting/deployment online. |
| Kriteria Keberhasilan | Seluruh FR inti lulus pengujian; tidak terjadi pemesanan ganda pada satu slot; minimal 8 test case terdokumentasi beserta bukti. |
| Risiko Utama | Waktu pengerjaan terbatas; bug pada logika bentrok jadwal; kehilangan kode/data (detail pada Risk Register). |
| NPM | 2440304024 |
| Dua Digit Terakhir NPM | 24 |
| Nomor Proyek Hasil Pemetaan | 4 — ((24 − 1) mod 20) + 1 = 4 |

---

## 2. Pemangku Kepentingan (Lampiran B)

| ID | Pemangku Kepentingan | Peran/Kepentingan | Kebutuhan Utama | Prioritas |
|---|---|---|---|---|
| ST-01 | Mahasiswa | Mengajukan konsultasi kepada dosen | Melihat slot kosong, memesan konsultasi, memantau status | Tinggi |
| ST-02 | Dosen | Menyediakan waktu konsultasi | Mengatur slot waktu, menyetujui/menolak, mencatat hasil konsultasi | Tinggi |
| ST-03 | Administrator | Mengelola sistem dan data | Mengelola akun pengguna, melihat rekap konsultasi | Sedang |

---

## 3. Kebutuhan Fungsional (Lampiran C)

| ID | Jenis | Kebutuhan | Sumber | Kriteria Penerimaan |
|---|---|---|---|---|
| FR-01 | Fungsional | Pengguna dapat login dan diarahkan ke dashboard sesuai role. | ST-01, ST-02, ST-03 | Kredensial benar → masuk dashboard sesuai role; kredensial salah → pesan error tampil. |
| FR-02 | Fungsional | Dosen dapat menambah, mengubah, dan menghapus slot waktu (tanggal, jam mulai, jam selesai, lokasi). | ST-02 | Slot tersimpan; slot yang tumpang tindih dengan slot lain milik dosen yang sama ditolak. |
| FR-03 | Fungsional | Mahasiswa dapat melihat daftar slot dosen yang tersedia. | ST-01 | Hanya slot berstatus Tersedia dengan tanggal mendatang yang ditampilkan. |
| FR-04 | Fungsional | Mahasiswa dapat mengajukan reservasi pada slot dengan mengisi topik konsultasi. | ST-01 | Topik wajib diisi; status reservasi menjadi Diajukan; slot menjadi Dipesan. |
| FR-05 | Fungsional | Dosen dapat menyetujui atau menolak reservasi disertai catatan. | ST-02 | Status reservasi berubah menjadi Disetujui atau Ditolak; jika Ditolak, slot kembali Tersedia. |
| FR-06 | Fungsional | Mahasiswa dapat membatalkan atau memindahkan reservasi ke slot lain. | ST-01 | Hanya dapat dilakukan paling lambat H-1; status menjadi Dibatalkan dan slot lama kembali Tersedia. |
| FR-07 | Fungsional | Dosen dapat menandai konsultasi Selesai disertai catatan hasil. | ST-02 | Status menjadi Selesai dan catatan hasil tersimpan. |
| FR-08 | Fungsional | Mahasiswa dan dosen dapat melihat riwayat konsultasi beserta statusnya. | ST-01, ST-02 | Riwayat tampil terurut tanggal dan dapat difilter berdasarkan status dan rentang tanggal konsultasi. *(diubah oleh CR-01)* |
| FR-09 | Fungsional | Administrator dapat melihat rekap jumlah konsultasi per dosen per periode. | ST-03 | Rekap menampilkan jumlah konsultasi per status untuk rentang tanggal yang dipilih, dan dapat difilter berdasarkan dosen serta status. *(diubah oleh CR-01)* |

---

## 4. Kebutuhan Nonfungsional

| ID | Jenis | Kebutuhan | Sumber | Kriteria Penerimaan |
|---|---|---|---|---|
| NFR-01 | Keamanan | Fungsi setiap role hanya dapat diakses oleh role yang berwenang. | ST-03 | Mahasiswa yang mengakses URL halaman dosen/admin mendapat respons 403 atau dialihkan. |
| NFR-02 | Keamanan | Password pengguna disimpan dalam bentuk hash. | ST-03 | Kolom password di database tidak berisi teks asli. |
| NFR-03 | Kinerja | Halaman daftar slot tampil dalam waktu ≤ 3 detik. | ST-01 | Diuji pada lingkungan lokal dengan 100 data slot. |
| NFR-04 | Usabilitas | Tampilan dapat digunakan pada layar ponsel. | ST-01, ST-02 | Tidak ada scroll horizontal pada lebar layar 360 px. |
| NFR-05 | Keandalan | Input tidak valid ditolak dengan pesan yang jelas tanpa menyebabkan aplikasi error. | ST-01, ST-02 | Form kosong atau tanggal yang sudah lewat menampilkan pesan error, bukan crash. |

---

## 5. Aturan Bisnis dan Validasi

| ID | Aturan |
|---|---|
| BR-01 | Satu slot hanya boleh memiliki satu reservasi aktif (Diajukan/Disetujui). |
| BR-02 | Reservasi dan pembatalan hanya dapat dilakukan paling lambat H-1 sebelum tanggal konsultasi. |
| BR-03 | Slot milik dosen yang sama tidak boleh tumpang tindih waktunya. |

---

## 6. Alur Perubahan Status

**Reservasi:**

```
Diajukan ──► Disetujui ──► Selesai
   │             │
   ├──► Ditolak  │
   │             │
   └──► Dibatalkan ◄┘
```

- Diajukan → Disetujui / Ditolak (oleh dosen)
- Disetujui → Selesai (oleh dosen)
- Diajukan / Disetujui → Dibatalkan (oleh mahasiswa, paling lambat H-1)

**Slot:** Tersedia ⇄ Dipesan

---

## 7. Prioritas Kebutuhan

| Prioritas | Kebutuhan |
|---|---|
| Inti (wajib selesai) | FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-08, NFR-01, NFR-02, NFR-05 |
| Pendukung | FR-07, FR-09, NFR-03, NFR-04 |

---

## 8. Riwayat Perubahan Dokumen

| Versi | Tanggal | Perubahan | Referensi |
|---|---|---|---|
| 1.0 | 12 Desember 2026 | Dokumen awal | - |
| 1.1 | 16 Desember 2026 | Kriteria penerimaan FR-08 (filter rentang tanggal) dan FR-09 (filter dosen dan status) diperluas | CR-01 |

---

*Catatan penggunaan AI: draf dokumen ini disusun dengan bantuan Claude (Anthropic) sebagai alat curah gagasan, lalu ditinjau dan disesuaikan oleh penulis.*
