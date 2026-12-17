# JadwalKonsul — Sistem Penjadwalan Konsultasi Mahasiswa dan Dosen

PAS Rekayasa Perangkat Lunak (26TJ453025), Program Studi Sarjana Teknik Komputer, Universitas Borneo Tarakan

| | |
|---|---|
| Nama | Muhammad Rizal |
| NPM | 2440304024 |
| Proyek | No. 4 (individu), Tema 1 |
| Repositori | https://github.com/zzal18/PAS_RPL_2440304024_MuhammadRizal |

## Deskripsi singkat
Aplikasi web untuk mengelola jadwal konsultasi mahasiswa dan dosen: dosen membuka slot waktu, mahasiswa memesan dengan topik, dosen menyetujui atau menolak dan menandai selesai, mahasiswa dapat membatalkan atau memindahkan reservasi (paling lambat H-1), dan administrator melihat rekap. Aturan bisnis: satu slot satu reservasi aktif, batas H-1, dan slot dosen tidak boleh tumpang tindih.

Teknologi: Python 3.11, Flask, Flask-SQLAlchemy (SQLite), Flask-Login, Jinja2 dengan Bootstrap 5 (CDN, butuh internet), pytest.

## Struktur folder
| Folder | Isi |
|---|---|
| `01_LAPORAN` | Laporan akhir |
| `02_REQUIREMENT` | Piagam proyek, stakeholder, FR, NFR, aturan bisnis |
| `03_UML_ARSITEKTUR` | Use case, activity, sequence, class, arsitektur |
| `04_PRODUK_SOURCE` | Kode sumber aplikasi dan tes |
| `05_TEST_EVIDENCE` | Kasus uji, matriks keterlacakan, screenshot bukti |
| `06_RISK_MAINTENANCE` | Risk register dan Change Request CR-01 |
| `07_GIT_EVIDENCE` | Riwayat Git dan screenshot GitHub |
| `08_PRESENTASI` | Slide dan video presentasi |
| `09_REFLEKSI` | Refleksi individu dan pernyataan penggunaan AI |

## Cara menjalankan (Windows, CMD)
```
cd 04_PRODUK_SOURCE
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed.py
python run.py
```
Buka http://127.0.0.1:5000 di browser. `seed.py` membuat akun contoh (aman dijalankan ulang).

## Akun contoh
| Role | Username | Password |
|---|---|---|
| Administrator | admin | admin123 |
| Dosen | budi (Dr. Budi Santoso) | dosen123 |
| Dosen | siti (Siti Rahma, M.Kom.) | dosen123 |
| Mahasiswa | andi | mhs123 |
| Mahasiswa | dewi | mhs123 |

Kata sandi ini hanya untuk demo lokal.

## Cara menjalankan pengujian
```
cd 04_PRODUK_SOURCE
venv\Scripts\activate
pytest -v
```
Hasil yang diharapkan: 26 passed (TC-24, uji tampilan ponsel 360 px, dijalankan manual lewat Chrome DevTools). Detail kasus uji ada di `05_TEST_EVIDENCE/Kasus_Uji.md`.

## Keterbatasan
- Reservasi yang tanggalnya sudah lewat tetap berstatus Diajukan (belum ada kedaluwarsa otomatis).
- Akun dibuat lewat `seed.py`; belum ada halaman kelola akun.
- Hanya berjalan lokal dengan kunci rahasia pengembangan; Bootstrap dimuat dari CDN.

## Penggunaan AI
Claude (Anthropic) membantu menyusun draf dokumen, kode, dan tes. Keputusan, eksekusi tes, screenshot bukti, dan commit dilakukan oleh penulis. Rinciannya ada di laporan (bagian 6.4) dan `09_REFLEKSI`.