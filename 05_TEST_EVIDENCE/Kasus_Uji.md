# Kasus Uji dan Keterlacakan — JadwalKonsul
Muhammad Rizal · NPM 2440304024 · Proyek 4 · Versi 1.1 (setelah CR-01, 16 Desember 2026)

> **Status dokumen.** Kolom Hasil Aktual dan Status TC-01 sampai TC-23 diisi dari hasil `pytest -v` yang dijalankan
> penulis pada 16 Desember 2026. TC-24 (uji manual) dijalankan pada tanggal yang sama. Bila ada hasil FAIL pada pengujian
> berikutnya, jangan disembunyikan: tulis penyebab, perbaikan, dan hasil uji ulangnya di bagian "Defect dan Perbaikan".

## 1. Strategi pengujian
- **Pengujian otomatis (pytest):** 26 kasus uji (23 awal + 3 dari CR-01) pada `04_PRODUK_SOURCE/tests/test_pengujian.py`. Setiap tes memakai
  database SQLite sementara, jadi data asli tidak terpengaruh. Setiap fungsi tes diberi nama `test_tcNN_...`
  dan docstring-nya memuat ID uji, kebutuhan yang diuji, dan jenisnya.
- **Pengujian manual:** TC-24 (NFR-04, tampilan ponsel) karena memerlukan browser.
- **Cakupan jenis skenario:** positif, negatif, kondisi batas (H-1, slot berdampingan, hari H), alur status,
  keamanan akses, dan kinerja.
- **Cara menjalankan:** dari folder `04_PRODUK_SOURCE`, dengan venv aktif: `pytest -v`

## Lingkungan dan hasil eksekusi (oleh penulis)
- **Tanggal pengujian:** 16 Desember 2026
- **Lingkungan:** Windows (win32), Python 3.11.9, pytest 9.2.0, dijalankan dari `04_PRODUK_SOURCE` dengan venv aktif
- **Perintah:** `pytest -v`
- **Hasil:** 23 tes dikumpulkan, **23 passed** dalam 38,30 detik (TC-01 sampai TC-23)
- **TC-21 dijalankan terpisah** dengan `pytest -v -s`: waktu muat 0,030 detik, 1 passed dalam 1,26 detik
- **Setelah CR-01 (16 Desember 2026):** 26 tes, **26 passed** dalam 36,71 detik; regresi 23 tes lama sebelum tes baru ditambahkan: 23 passed dalam 30,98 detik (lihat `06_RISK_MAINTENANCE/Change_Request.md`)
- **TC-24** dijalankan manual di Chrome DevTools (mode perangkat, 360 × 740 px) dengan pemeriksaan Console `document.documentElement.scrollWidth <= window.innerWidth` yang bernilai `true`

## 2. Tabel kasus uji (Lampiran E)

| ID Uji | Kebutuhan | Skenario / Input | Hasil Diharapkan | Hasil Aktual | Status |
|---|---|---|---|---|---|
| TC-01 | FR-01 | Login dengan akun benar untuk mahasiswa, dosen, dan admin | Masing-masing diarahkan ke dashboard role-nya (`/mahasiswa/`, `/dosen/`, `/admin/`) | Mahasiswa, dosen, dan admin masing-masing diarahkan ke dashboard role-nya. | PASS |
| TC-02 | FR-01 | Login dengan password salah | Ditolak (401), pesan "Username atau password salah", halaman terlindungi tetap tidak bisa dibuka | Login ditolak (401) dengan pesan "Username atau password salah"; halaman terlindungi tetap dialihkan ke login. | PASS |
| TC-03 | FR-02 | Dosen menambah slot valid (tanggal, jam, lokasi) | Slot tersimpan dengan status Tersedia | Slot tersimpan dengan status Tersedia. | PASS |
| TC-04 | FR-02, BR-03 | Dosen menambah slot 09:30–10:30 saat sudah ada slot 09:00–10:00 | Ditolak (400) dengan pesan bentrok; jumlah slot tetap 1 | Ditolak (400) dengan pesan bentrok; jumlah slot tetap 1. | PASS |
| TC-05 | FR-02, BR-03 | Slot 10:00–11:00 setelah slot 09:00–10:00 (batas) | Diterima, karena tidak tumpang tindih | Slot berdampingan diterima; jumlah slot menjadi 2. | PASS |
| TC-06 | FR-03 | Mahasiswa membuka daftar slot berisi slot besok, lusa, Dipesan, hari ini, dan kemarin | Hanya slot Tersedia yang tanggalnya mulai besok yang tampil | Hanya slot besok dan lusa yang tampil; slot Dipesan, hari ini, dan kemarin tidak tampil. | PASS |
| TC-07 | FR-04 | Mahasiswa memesan slot dengan topik | Reservasi berstatus Diajukan; slot menjadi Dipesan | Reservasi berstatus Diajukan; slot menjadi Dipesan. | PASS |
| TC-08 | FR-04, BR-01 | Mahasiswa kedua memesan slot yang sudah dipesan | Ditolak (400) "Slot sudah tidak tersedia"; hanya 1 reservasi | Pemesanan kedua ditolak (400) "Slot sudah tidak tersedia"; reservasi tetap 1. | PASS |
| TC-09 | FR-04, NFR-05 | Memesan dengan topik kosong atau hanya spasi | Ditolak (400) "wajib diisi"; tidak ada reservasi; slot tetap Tersedia | Topik kosong dan spasi ditolak (400); tidak ada reservasi; slot tetap Tersedia. | PASS |
| TC-10 | BR-02 | Memesan slot besok (H-1) dan slot hari ini (H-0) | Besok diterima; hari ini ditolak dengan pesan H-1 | Slot besok diterima; slot hari ini ditolak (400) dengan pesan H-1. | PASS |
| TC-11 | FR-05 | Dosen menyetujui pengajuan dengan catatan | Status Disetujui; catatan tersimpan | Status menjadi Disetujui; catatan tersimpan. | PASS |
| TC-12 | FR-05 | Dosen menolak tanpa catatan, lalu dengan catatan | Tanpa catatan gagal (status tetap Diajukan); dengan catatan menjadi Ditolak dan slot kembali Tersedia | Tolak tanpa catatan gagal (status tetap Diajukan); dengan catatan menjadi Ditolak dan slot kembali Tersedia. | PASS |
| TC-13 | FR-07 | Menandai Selesai dari status Diajukan, lalu dari Disetujui tanpa catatan, lalu dengan catatan | Dua yang pertama ditolak; yang terakhir menjadi Selesai dan catatan hasil tersimpan | Selesai dari Diajukan dan tanpa catatan ditolak; dengan catatan menjadi Selesai dan catatan hasil tersimpan. | PASS |
| TC-14 | FR-06 | Mahasiswa membatalkan reservasi (slot 3 hari lagi) | Status Dibatalkan; slot kembali Tersedia | Status Dibatalkan; slot kembali Tersedia. | PASS |
| TC-15 | FR-06, BR-02 | Membatalkan reservasi yang slot-nya hari ini; mahasiswa lain mencoba membatalkan | Pembatalan hari H ditolak (status tetap); mahasiswa lain mendapat 404 | Pembatalan hari H ditolak (status tetap Disetujui, slot tetap Dipesan); mahasiswa lain mendapat 404. | PASS |
| TC-16 | FR-06 | Memindahkan reservasi ke slot terisi, lalu ke slot kosong | Ke slot terisi ditolak; ke slot kosong: yang lama Dibatalkan, yang baru Diajukan dengan topik sama | Pindah ke slot terisi ditolak (400); ke slot kosong berhasil: reservasi lama Dibatalkan, yang baru Diajukan dengan topik sama. | PASS |
| TC-17 | FR-08 | Membuka riwayat (mahasiswa dan dosen) dengan dan tanpa filter status | Terurut tanggal terbaru dulu; filter bekerja; data pengguna/dosen lain tidak muncul | Riwayat terurut tanggal terbaru dulu; filter status bekerja; data pengguna dan dosen lain tidak muncul. | PASS |
| TC-18 | FR-09 | Admin melihat rekap semua periode, satu rentang tanggal, dan rentang terbalik | Jumlah per dosen per status benar; rentang terbalik ditolak (400) | Jumlah per dosen per status sesuai; rentang tanggal terbalik ditolak (400). | PASS |
| TC-19 | NFR-01 | Mengakses halaman dan aksi role lain; mengakses tanpa login; memproses data dosen lain | 403 untuk lintas role; dialihkan ke login bila belum login; 404 untuk data milik dosen lain | Akses lintas role mendapat 403; tanpa login dialihkan ke /login; data dosen lain mendapat 404 dan tidak berubah. | PASS |
| TC-20 | NFR-02 | Memeriksa kolom password semua akun di database | Bukan teks asli; berformat hash; verifikasi benar/salah bekerja | Password tersimpan sebagai hash, bukan teks asli; verifikasi benar dan salah bekerja. | PASS |
| TC-21 | NFR-03 | Memuat daftar slot dengan 100 data | Tampil ≤ 3 detik (waktu aktual dicetak oleh tes, lihat dengan `pytest -v -s`) | Waktu muat daftar slot (100 data): 0,030 detik (batas 3 detik). | PASS |
| TC-22 | NFR-05 | Mengirim form kosong, tanggal lewat, jam terbalik, format salah, data tidak ada, topik 201 karakter, tanggal rekap ngawur | Semua menghasilkan kode 400/404 dengan pesan, tidak ada error 500 | Semua input tidak valid menghasilkan 400 atau 404 dengan pesan; tidak ada error 500. | PASS |
| TC-23 | FR-02, FR-08 | Menghapus slot bersih, slot yang pernah ditolak (punya riwayat), dan slot yang sedang dipesan | Slot bersih terhapus; dua lainnya tetap ada; tidak ada error 500; riwayat utuh (uji regresi D-01) | Slot bersih terhapus; slot berriwayat dan slot dipesan tetap ada; tidak ada error 500; riwayat utuh. | PASS |
| TC-24 | NFR-04 | **Manual:** buka aplikasi di Chrome, tekan F12, aktifkan mode perangkat (toggle device toolbar), atur lebar **360 px**. Buka halaman: daftar slot, reservasi saya, pindah, slot saya, pengajuan masuk, riwayat dosen, form tambah slot, rekap admin | Tidak ada scroll horizontal pada halaman mana pun | Diuji manual di Chrome DevTools (mode perangkat, 360 × 740 px). Halaman login serta halaman utama mahasiswa, dosen, dan admin diperiksa; pemeriksaan `document.documentElement.scrollWidth <= window.innerWidth` bernilai `true`; tidak ada scroll horizontal. | PASS |
| TC-25 | FR-08, CR-01 | Riwayat mahasiswa dan dosen difilter rentang tanggal konsultasi: dari saja, sampai saja, dari dan sampai, satu hari persis (dari = sampai), digabung status, dan rentang tanpa data | Hanya konsultasi dalam rentang yang tampil (batas inklusif), terurut tanggal terbaru dulu; rentang tanpa data menghasilkan tabel kosong | Rentang tanggal memfilter riwayat mahasiswa dan dosen dengan benar, termasuk satu hari persis dan gabungan dengan status | PASS |
| TC-26 | FR-09, CR-01 | Rekap admin difilter dosen, status, dan digabung periode; dosen tidak ada; status tidak dikenal | Dosen lain tidak tampil; filter status menampilkan satu kolom + Total; dosen tidak ada menampilkan "Tidak ada data yang sesuai filter"; status tidak dikenal dianggap semua | Filter dosen, status, dan gabungannya menghasilkan angka yang benar; kasus dosen tidak ada dan status tidak dikenal tertangani | PASS |
| TC-27 | NFR-05, CR-01 | Filter tanggal terbalik dan format tanggal salah pada riwayat mahasiswa, riwayat dosen, dan rekap admin | Ditolak (400) dengan pesan "tidak boleh setelah" atau "Format tanggal tidak valid"; data tidak ditampilkan; tidak ada error 500 | Ketiga halaman menolak filter tidak valid dengan pesan yang sesuai, tanpa error 500 | PASS |

**Catatan TC-21:** waktu diukur dengan menjalankan `pytest -v -s tests/test_pengujian.py::test_tc21_nfr03_halaman_daftar_slot_dibawah_3_detik`
(hasil: 0,030 detik).

## 3. Defect dan perbaikan

| ID | Ditemukan | Gejala | Penyebab | Perbaikan | Uji ulang |
|---|---|---|---|---|---|
| D-01 | Uji manual Tahap 4 (oleh penulis) | Menghapus slot yang sebelumnya pernah dipesan lalu ditolak menghasilkan error 500 | Slot kembali Tersedia tetapi masih ditautkan oleh baris riwayat di tabel reservasi; penghapusan membuat `reservasi.slot_id` menjadi kosong, melanggar batasan NOT NULL | Penghapusan ditolak dengan pesan jelas bila slot punya riwayat (`dosen.py`, fungsi `hapus_slot`) | TC-23 (gagal pada kode lama dengan `IntegrityError`; **PASS** pada pengujian penulis, 16 Des 2026) |
| D-02 | Pemeriksaan tampilan ponsel 360 px | Halaman "Slot Saya" (dosen) melebar 3 px sehingga muncul scroll horizontal | Tiga tombol di baris judul tidak dapat turun baris | Menambahkan `flex-wrap` pada baris judul dan kelompok tombol (`dosen_slot_list.html`) | TC-24 (pengukuran awal memakai browser otomatis pada 9 halaman: lolos; **PASS** pada pengujian manual penulis, 16 Des 2026) |
| D-03 | Pemeriksaan kualitas tes | Setelah aturan akses data diubah sehingga dosen bisa melihat riwayat dosen lain, semua tes tetap lulus | Data uji TC-17 hanya memuat satu dosen, sehingga kebocoran antar-dosen tidak terdeteksi | Menambah data dosen kedua dan assertion isolasi pada TC-17 dan TC-19 | Perusakan yang sama kini membuat TC-17 gagal; seluruh tes **PASS** pada kode yang benar |

*(Tambahkan baris baru bila kamu menemukan defect lain saat menjalankan uji manual.)*

## 4. Matriks keterlacakan (Traceability Matrix)

| Kebutuhan | Modul / artefak | Kasus uji | Bukti |
|---|---|---|---|
| FR-01 Login per role | `auth.py`, `main.py`, `login.html` | TC-01, TC-02 | `Tampilan pada mahasiswa.png`; `Tampilan pada halaman dosen.png`; `Pengujian.png` |
| FR-02 Kelola slot dosen | `dosen.py` (slot), `models.Slot.bentrok_dengan` | TC-03, TC-04, TC-05, TC-23 | `Tambah Slot.png`; `Waktu Bentrok.png`; `Hapus Slot.png`; `Pengujian.png` |
| FR-03 Lihat slot tersedia | `mahasiswa.py` (`daftar_slot`) | TC-06 | `Slot muncul di halaman mahasiswa.png`; `Pengujian.png` |
| FR-04 Ajukan reservasi + topik | `mahasiswa.py` (`pesan_slot`) | TC-07, TC-08, TC-09, TC-10 | `Reservasi, dan status diajukan.png`; `Perihal tidak boleh kosong.png`; `Slot yang sudah dipesan tidak akan terlihat lagi di mhs lain.png`; `Pengujian.png` |
| FR-05 Setujui / tolak | `dosen.py` (reservasi), `models.Reservasi.setujui/tolak` | TC-11, TC-12 | `Reservasi disetujui.png`; `Reservasi ditolak tanpa catatan.png`; `Reservasi berhasil ditolak dengan catatan dan slot kembali terbuka.png`; `Pengujian.png` |
| FR-06 Batal / pindah | `mahasiswa.py`, `models.Reservasi.batalkan` | TC-14, TC-15, TC-16 | `Membatalkan slot yang dipilih.png`; `Melakukan pemindahan slot.png`; `Slot dipindahkan dan status slot tadi menjadi dibatalkan.png`; `Pengujian.png` |
| FR-07 Tandai selesai | `dosen.py`, `models.Reservasi.selesaikan` | TC-13 | `Konsultasi selesai dengan hasil yang di catatan.png`; `Pengujian.png` |
| FR-08 Riwayat + filter status | `mahasiswa.py`, `dosen.py` (riwayat) | TC-17, TC-23, TC-25 | `Filter status pada riwayat reservasi mahasiswa.png`; `Riwayat dan filter status pada bagian dosen.png`; screenshot filter tanggal riwayat mahasiswa dan dosen (CR-01); `Pengujian.png` (26 passed) |
| FR-09 Rekap admin | `admin.py` | TC-18, TC-26 | `Rekapan konsultasi per dosen pada bagian admin dan bisa menggunakan rentang tanggal.png`; `Error ketika tanggal DARI lebih besar dari tanggal SAMPAI.png`; screenshot rekap dengan filter dosen dan status (CR-01); `Pengujian.png` |
| BR-01 Satu slot satu reservasi aktif | `mahasiswa._error_pemesanan` | TC-08 | `Slot yang sudah dipesan tidak akan terlihat lagi di mhs lain.png`; `Pengujian.png` |
| BR-02 Paling lambat H-1 | `models.Slot.masih_bisa_dipesan` | TC-06, TC-10, TC-15 | `Pengujian.png`; `hasil_pytest.txt` |
| BR-03 Slot tidak tumpang tindih | `models.Slot.bentrok_dengan` | TC-04, TC-05 | `Waktu Bentrok.png`; `Pengujian.png` |
| NFR-01 Pembatasan akses role | `auth.role_required` | TC-19 | `Login sebagai mhs, tapi ubah alamat web jadi dosen.png`; `Pengujian.png` |
| NFR-02 Password ter-hash | `models.User.set_password` | TC-20 | `Pengujian.png`; `hasil_pytest.txt` |
| NFR-03 Daftar slot ≤ 3 detik | `mahasiswa.daftar_slot` | TC-21 | screenshot `pytest -v -s` TC-21 (waktu muat 0,030 detik); `hasil_pytest.txt` |
| NFR-04 Layak di ponsel | `base.html` (Bootstrap responsif) | TC-24 | `Pengujian 360px.png`; screenshot 360 px halaman lain |
| NFR-05 Input tidak valid ditolak | validasi di seluruh route | TC-09, TC-22, TC-27 | `Perihal tidak boleh kosong.png`; `Tanggal sudah lewat.png`; `Pengujian.png` |

Kolom **Bukti** berisi nama berkas di folder `05_TEST_EVIDENCE/`. Semua kasus otomatis juga dibuktikan oleh `Pengujian.png` dan `hasil_pytest.txt`.
