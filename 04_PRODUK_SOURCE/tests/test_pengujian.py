"""Pengujian otomatis JadwalKonsul. Setiap fungsi tes = satu kasus uji (TC) pada Lampiran E.
Jalankan dari folder 04_PRODUK_SOURCE:  pytest -v"""
import re
import time as waktu
from datetime import date, timedelta

import pytest

from app import db
from app.models import Reservasi, Slot, User

from conftest import PASSWORD


def tgl(hari):
    return (date.today() + timedelta(days=hari)).isoformat()


def form_slot(hari=3, mulai="09:00", selesai="10:00", lokasi="Ruang A"):
    return {"tanggal": tgl(hari), "jam_mulai": mulai, "jam_selesai": selesai, "lokasi": lokasi}


# ============================ FR-01 Login ============================
def test_tc01_login_benar_diarahkan_sesuai_role(app, masuk):
    """TC-01 | FR-01 | positif: login benar masuk ke dashboard sesuai role."""
    tujuan = {"andi": "/mahasiswa/", "budi": "/dosen/", "admin": "/admin/"}
    for username, url in tujuan.items():
        klien = app.test_client()
        assert masuk(klien, username).status_code == 302
        assert klien.get("/").headers["Location"].endswith(url)


def test_tc02_login_salah_ditolak(client, masuk):
    """TC-02 | FR-01 | negatif: password salah ditolak dengan pesan dan tidak membuat sesi."""
    r = masuk(client, "andi", "password-salah")
    assert r.status_code == 401
    assert "Username atau password salah" in r.get_data(as_text=True)
    assert client.get("/mahasiswa/").status_code == 302  # tetap dialihkan ke login


# ============================ FR-02 Slot dosen ============================
def test_tc03_dosen_tambah_slot_valid(client, masuk, ambil):
    """TC-03 | FR-02 | positif: dosen menambah slot yang valid, slot tersimpan Tersedia."""
    masuk(client, "budi")
    assert client.post("/dosen/slot/tambah", data=form_slot()).status_code == 302
    slot = ambil(lambda: Slot.query.one())
    assert (slot.status, slot.lokasi) == ("Tersedia", "Ruang A")


def test_tc04_slot_tumpang_tindih_ditolak(client, masuk, ambil):
    """TC-04 | FR-02, BR-03 | negatif: slot yang tumpang tindih milik dosen yang sama ditolak."""
    masuk(client, "budi")
    client.post("/dosen/slot/tambah", data=form_slot(mulai="09:00", selesai="10:00"))
    r = client.post("/dosen/slot/tambah", data=form_slot(mulai="09:30", selesai="10:30"))
    assert r.status_code == 400
    assert "bentrok" in r.get_data(as_text=True)
    assert ambil(lambda: Slot.query.count()) == 1


def test_tc05_slot_berdampingan_diterima(client, masuk, ambil):
    """TC-05 | FR-02, BR-03 | batas: slot yang berakhir 10:00 dan slot yang mulai 10:00 tidak bentrok."""
    masuk(client, "budi")
    client.post("/dosen/slot/tambah", data=form_slot(mulai="09:00", selesai="10:00"))
    r = client.post("/dosen/slot/tambah", data=form_slot(mulai="10:00", selesai="11:00"))
    assert r.status_code == 302
    assert ambil(lambda: Slot.query.count()) == 2


# ============================ FR-03 Lihat slot ============================
def test_tc06_mahasiswa_hanya_lihat_slot_tersedia_mendatang(client, masuk, buat_slot):
    """TC-06 | FR-03 | positif/batas: hanya slot Tersedia dengan tanggal H-1 atau lebih yang tampil."""
    besok = buat_slot(hari=1)
    lusa = buat_slot(hari=5)
    dipesan = buat_slot(hari=2, status="Dipesan")
    hari_ini = buat_slot(hari=0)
    kemarin = buat_slot(hari=-1)
    masuk(client, "andi")
    html = client.get("/mahasiswa/").get_data(as_text=True)
    tampil = lambda sid: f"/slot/{sid}/pesan" in html
    assert tampil(besok) and tampil(lusa)
    assert not any(tampil(s) for s in (dipesan, hari_ini, kemarin))


# ============================ FR-04 Reservasi ============================
def test_tc07_reservasi_valid_berstatus_diajukan(client, masuk, buat_slot, ambil):
    """TC-07 | FR-04 | positif: reservasi dengan topik menjadi Diajukan dan slot menjadi Dipesan."""
    sid = buat_slot()
    masuk(client, "andi")
    assert client.post(f"/mahasiswa/slot/{sid}/pesan", data={"topik": "Bimbingan Bab 3"}).status_code == 302
    r = ambil(lambda: Reservasi.query.one())
    assert (r.status, r.topik) == ("Diajukan", "Bimbingan Bab 3")
    assert ambil(lambda: db.session.get(Slot, sid).status) == "Dipesan"


def test_tc08_slot_tidak_bisa_dipesan_dua_mahasiswa(app, masuk, buat_slot, ambil):
    """TC-08 | FR-04, BR-01 | negatif: slot yang sudah dipesan tidak dapat dipesan mahasiswa lain."""
    sid = buat_slot()
    a, b = app.test_client(), app.test_client()
    masuk(a, "andi"); masuk(b, "dewi")
    assert a.post(f"/mahasiswa/slot/{sid}/pesan", data={"topik": "Topik Andi"}).status_code == 302
    r = b.post(f"/mahasiswa/slot/{sid}/pesan", data={"topik": "Topik Dewi"})
    assert r.status_code == 400
    assert "tidak tersedia" in r.get_data(as_text=True)
    assert ambil(lambda: Reservasi.query.count()) == 1


def test_tc09_topik_kosong_ditolak(client, masuk, buat_slot, ambil):
    """TC-09 | FR-04, NFR-05 | negatif: topik kosong atau hanya spasi ditolak, slot tidak berubah."""
    sid = buat_slot()
    masuk(client, "andi")
    for topik in ("", "   "):
        r = client.post(f"/mahasiswa/slot/{sid}/pesan", data={"topik": topik})
        assert r.status_code == 400
        assert "wajib diisi" in r.get_data(as_text=True)
    assert ambil(lambda: Reservasi.query.count()) == 0
    assert ambil(lambda: db.session.get(Slot, sid).status) == "Tersedia"


def test_tc10_batas_h_minus_1_pada_pemesanan(client, masuk, buat_slot, ambil):
    """TC-10 | BR-02 | batas: slot besok (H-1) boleh dipesan, slot hari ini (H-0) ditolak."""
    besok, hari_ini = buat_slot(hari=1), buat_slot(hari=0)
    masuk(client, "andi")
    assert client.post(f"/mahasiswa/slot/{besok}/pesan", data={"topik": "A"}).status_code == 302
    r = client.post(f"/mahasiswa/slot/{hari_ini}/pesan", data={"topik": "B"})
    assert r.status_code == 400
    assert "H-1" in r.get_data(as_text=True)
    assert ambil(lambda: Reservasi.query.count()) == 1


# ============================ FR-05 / FR-07 Dosen memproses ============================
def test_tc11_dosen_menyetujui_reservasi(client, masuk, buat_slot, buat_reservasi, ambil):
    """TC-11 | FR-05 | positif: dosen menyetujui pengajuan beserta catatan."""
    rid = buat_reservasi(buat_slot())
    masuk(client, "budi")
    assert client.post(f"/dosen/reservasi/{rid}/setujui", data={"catatan": "Silakan datang"}).status_code == 302
    r = ambil(lambda: db.session.get(Reservasi, rid))
    assert (r.status, r.catatan_dosen) == ("Disetujui", "Silakan datang")


def test_tc12_penolakan_wajib_catatan_dan_melepas_slot(client, masuk, buat_slot, buat_reservasi, ambil):
    """TC-12 | FR-05 | negatif+positif: menolak tanpa catatan gagal; menolak dengan catatan melepas slot."""
    sid = buat_slot()
    rid = buat_reservasi(sid)
    masuk(client, "budi")
    client.post(f"/dosen/reservasi/{rid}/tolak", data={"catatan": "  "})
    assert ambil(lambda: db.session.get(Reservasi, rid).status) == "Diajukan"
    client.post(f"/dosen/reservasi/{rid}/tolak", data={"catatan": "Jadwal bentrok"})
    assert ambil(lambda: db.session.get(Reservasi, rid).status) == "Ditolak"
    assert ambil(lambda: db.session.get(Slot, sid).status) == "Tersedia"


def test_tc13_alur_status_menuju_selesai(client, masuk, buat_slot, buat_reservasi, ambil):
    """TC-13 | FR-07 | alur status: Selesai hanya dari Disetujui dan wajib catatan hasil."""
    rid = buat_reservasi(buat_slot())
    masuk(client, "budi")
    client.post(f"/dosen/reservasi/{rid}/selesai", data={"catatan_hasil": "x"})        # dari Diajukan
    assert ambil(lambda: db.session.get(Reservasi, rid).status) == "Diajukan"
    client.post(f"/dosen/reservasi/{rid}/setujui", data={})
    client.post(f"/dosen/reservasi/{rid}/selesai", data={"catatan_hasil": ""})         # tanpa catatan
    assert ambil(lambda: db.session.get(Reservasi, rid).status) == "Disetujui"
    client.post(f"/dosen/reservasi/{rid}/selesai", data={"catatan_hasil": "Bab 3 direvisi"})
    r = ambil(lambda: db.session.get(Reservasi, rid))
    assert (r.status, r.catatan_hasil) == ("Selesai", "Bab 3 direvisi")


# ============================ FR-06 Batal / pindah ============================
def test_tc14_mahasiswa_membatalkan_reservasi(client, masuk, buat_slot, buat_reservasi, ambil):
    """TC-14 | FR-06 | positif: pembatalan mengubah status dan mengembalikan slot menjadi Tersedia."""
    sid = buat_slot(hari=3)
    rid = buat_reservasi(sid, status="Disetujui")
    masuk(client, "andi")
    assert client.post(f"/mahasiswa/reservasi/{rid}/batal").status_code == 302
    assert ambil(lambda: db.session.get(Reservasi, rid).status) == "Dibatalkan"
    assert ambil(lambda: db.session.get(Slot, sid).status) == "Tersedia"


def test_tc15_pembatalan_pada_hari_h_ditolak(app, masuk, buat_slot, buat_reservasi, ambil):
    """TC-15 | FR-06, BR-02 | batas+negatif: batal di hari H ditolak; reservasi orang lain tidak bisa disentuh."""
    sid = buat_slot(hari=0)
    rid = buat_reservasi(sid, status="Disetujui")
    andi, dewi = app.test_client(), app.test_client()
    masuk(andi, "andi"); masuk(dewi, "dewi")
    andi.post(f"/mahasiswa/reservasi/{rid}/batal")
    assert ambil(lambda: db.session.get(Reservasi, rid).status) == "Disetujui"
    assert ambil(lambda: db.session.get(Slot, sid).status) == "Dipesan"
    assert dewi.post(f"/mahasiswa/reservasi/{rid}/batal").status_code == 404


def test_tc16_memindahkan_reservasi(client, masuk, buat_slot, buat_reservasi, ambil):
    """TC-16 | FR-06 | positif+negatif: pindah ke slot kosong berhasil; pindah ke slot terisi ditolak."""
    lama, kosong, terisi = buat_slot(hari=2), buat_slot(hari=4), buat_slot(hari=6, status="Dipesan")
    rid = buat_reservasi(lama, status="Disetujui", topik="Topik asal")
    masuk(client, "andi")
    assert client.post(f"/mahasiswa/reservasi/{rid}/pindah", data={"slot_baru_id": terisi}).status_code == 400
    assert ambil(lambda: db.session.get(Reservasi, rid).status) == "Disetujui"
    assert client.post(f"/mahasiswa/reservasi/{rid}/pindah", data={"slot_baru_id": kosong}).status_code == 302
    assert ambil(lambda: db.session.get(Reservasi, rid).status) == "Dibatalkan"
    assert ambil(lambda: db.session.get(Slot, lama).status) == "Tersedia"
    baru = ambil(lambda: Reservasi.query.filter_by(slot_id=kosong).one())
    assert (baru.status, baru.topik) == ("Diajukan", "Topik asal")
    assert ambil(lambda: db.session.get(Slot, kosong).status) == "Dipesan"


# ============================ FR-08 Riwayat ============================
def test_tc17_riwayat_terurut_terfilter_dan_terisolasi(app, masuk, buat_slot, buat_reservasi):
    """TC-17 | FR-08 | positif: riwayat terurut tanggal (terbaru dulu), filter status, data antar-pengguna/dosen terpisah."""
    for hari, status, mhs in [(2, "Diajukan", "andi"), (6, "Selesai", "andi"),
                              (4, "Dibatalkan", "andi"), (3, "Selesai", "dewi")]:
        buat_reservasi(buat_slot(hari=hari), mahasiswa=mhs, status=status, topik=f"Topik-{hari}")
    # reservasi milik dosen lain (siti): tidak boleh muncul di halaman budi
    buat_reservasi(buat_slot(dosen="siti", hari=7), mahasiswa="andi", status="Diajukan", topik="Topik-7")
    urutan = lambda html: [int(x) for x in re.findall(r"Topik-(\d+)", html)]

    andi = app.test_client(); masuk(andi, "andi")
    assert urutan(andi.get("/mahasiswa/reservasi").get_data(as_text=True)) == [7, 6, 4, 2]  # andi: semua miliknya
    assert urutan(andi.get("/mahasiswa/reservasi?status=Selesai").get_data(as_text=True)) == [6]

    budi = app.test_client(); masuk(budi, "budi")
    assert urutan(budi.get("/dosen/riwayat").get_data(as_text=True)) == [6, 4, 3, 2]
    assert urutan(budi.get("/dosen/riwayat?status=Selesai").get_data(as_text=True)) == [6, 3]
    assert 7 not in urutan(budi.get("/dosen/reservasi").get_data(as_text=True))   # halaman pengajuan masuk juga terisolasi

    siti = app.test_client(); masuk(siti, "siti")
    assert urutan(siti.get("/dosen/riwayat").get_data(as_text=True)) == [7]


# ============================ FR-09 Rekap ============================
def test_tc18_rekap_admin_per_dosen_per_periode(client, masuk, buat_slot, buat_reservasi):
    """TC-18 | FR-09 | positif+negatif: jumlah per dosen per status benar; rentang tanggal terbalik ditolak."""
    for dosen, hari, status in [("budi", 2, "Diajukan"), ("budi", 3, "Disetujui"), ("budi", 5, "Selesai"),
                                ("budi", 9, "Selesai"), ("siti", 4, "Dibatalkan")]:
        buat_reservasi(buat_slot(dosen=dosen, hari=hari), status=status)
    masuk(client, "admin")

    def baris(url, nama):  # urutan kolom: Diajukan, Disetujui, Ditolak, Dibatalkan, Selesai, Total
        html = client.get(url).get_data(as_text=True)
        m = re.search(rf'<td class="text-start">{nama}</td>(.*?)</tr>', html, re.S)
        return [int(x) for x in re.findall(r"<td[^>]*>(\d+)</td>", m.group(1))]

    assert baris("/admin/", "Budi") == [1, 1, 0, 0, 2, 4]
    assert baris("/admin/", "Siti") == [0, 0, 0, 1, 0, 1]
    periode = f"/admin/?dari={tgl(4)}&sampai={tgl(9)}"
    assert baris(periode, "Budi") == [0, 0, 0, 0, 2, 2]
    assert baris(periode, "Siti") == [0, 0, 0, 1, 0, 1]
    assert client.get(f"/admin/?dari={tgl(9)}&sampai={tgl(1)}").status_code == 400


# ============================ NFR ============================
def test_tc19_nfr01_pembatasan_akses_antar_role(app, masuk, buat_slot, buat_reservasi, ambil):
    """TC-19 | NFR-01 | negatif: halaman hanya dapat dibuka role yang berwenang."""
    terlarang = {
        "andi": ["/dosen/", "/dosen/reservasi", "/dosen/riwayat", "/admin/"],
        "budi": ["/mahasiswa/", "/mahasiswa/reservasi", "/admin/"],
        "admin": ["/dosen/", "/mahasiswa/"],
    }
    for username, daftar in terlarang.items():
        klien = app.test_client(); masuk(klien, username)
        for url in daftar:
            assert klien.get(url).status_code == 403, f"{username} seharusnya dilarang membuka {url}"
    klien = app.test_client(); masuk(klien, "andi")
    assert klien.post("/dosen/slot/tambah", data=form_slot()).status_code == 403   # aksi, bukan hanya halaman
    # dosen tidak boleh memproses reservasi/slot milik dosen lain (isolasi data)
    sid = buat_slot(dosen="siti")
    rid = buat_reservasi(sid)
    budi = app.test_client(); masuk(budi, "budi")
    assert budi.post(f"/dosen/reservasi/{rid}/setujui").status_code == 404
    assert budi.post(f"/dosen/slot/{sid}/hapus").status_code == 404
    assert ambil(lambda: db.session.get(Reservasi, rid).status) == "Diajukan"
    anonim = app.test_client()
    for url in ("/mahasiswa/", "/dosen/", "/admin/"):
        r = anonim.get(url)
        assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_tc20_nfr02_password_disimpan_sebagai_hash(app, ambil):
    """TC-20 | NFR-02 | positif: kolom password di database bukan teks asli."""
    for u in ambil(lambda: User.query.all()):
        assert u.password_hash != PASSWORD and PASSWORD not in u.password_hash
        assert u.password_hash.startswith(("scrypt:", "pbkdf2:"))
        assert u.cek_password(PASSWORD) and not u.cek_password("salah")


def test_tc21_nfr03_halaman_daftar_slot_dibawah_3_detik(app, client, masuk, buat_slot):
    """TC-21 | NFR-03 | kinerja: halaman daftar slot dengan 100 data tampil <= 3 detik."""
    from datetime import time as jam
    with app.app_context():
        dosen = User.query.filter_by(username="budi").one()
        for i in range(100):
            db.session.add(Slot(dosen_id=dosen.id, tanggal=date.today() + timedelta(days=1 + i // 8),
                                jam_mulai=jam(8 + i % 8), jam_selesai=jam(9 + i % 8),
                                lokasi="Ruang Uji", status="Tersedia"))
        db.session.commit()
    masuk(client, "andi")
    mulai = waktu.perf_counter()
    r = client.get("/mahasiswa/")
    durasi = waktu.perf_counter() - mulai
    print(f"\nWaktu muat daftar slot (100 data): {durasi:.3f} detik")
    assert r.status_code == 200 and r.get_data(as_text=True).count("/pesan") == 100
    assert durasi <= 3.0


def test_tc22_nfr05_input_tidak_valid_tidak_membuat_aplikasi_crash(app, masuk, buat_slot):
    """TC-22 | NFR-05 | negatif: input tidak valid menghasilkan pesan/kode 4xx, bukan error 500."""
    dosen = app.test_client(); masuk(dosen, "budi")
    kasus_dosen = [
        ("/dosen/slot/tambah", {}),                                             # form kosong
        ("/dosen/slot/tambah", form_slot(hari=-1)),                             # tanggal sudah lewat
        ("/dosen/slot/tambah", form_slot(mulai="11:00", selesai="10:00")),      # jam terbalik
        ("/dosen/slot/tambah", {**form_slot(), "tanggal": "bukan-tanggal"}),    # format salah
        ("/dosen/slot/tambah", form_slot(lokasi="")),                           # lokasi kosong
    ]
    for url, data in kasus_dosen:
        assert dosen.post(url, data=data).status_code == 400, (url, data)
    assert dosen.post("/dosen/reservasi/999/setujui").status_code == 404        # data tidak ada

    mhs = app.test_client(); masuk(mhs, "andi")
    assert mhs.post("/mahasiswa/slot/999/pesan", data={"topik": "x"}).status_code == 404
    assert mhs.post(f"/mahasiswa/slot/{buat_slot()}/pesan", data={"topik": "x" * 201}).status_code == 400

    admin = app.test_client(); masuk(admin, "admin")
    assert admin.get("/admin/?dari=ngawur").status_code == 400


# ============================ Regresi defect D-01 ============================
def test_tc23_hapus_slot_berriwayat_tidak_error(client, masuk, buat_slot, buat_reservasi, ambil):
    """TC-23 | FR-02, FR-08 | regresi D-01: slot yang pernah dipesan tidak dihapus (riwayat utuh), tanpa error 500."""
    bersih = buat_slot(hari=3)                                   # belum pernah dipesan
    berriwayat = buat_slot(hari=4)
    rid = buat_reservasi(berriwayat, status="Ditolak")           # ditolak -> slot Tersedia tapi punya riwayat
    dipesan = buat_slot(hari=5)
    buat_reservasi(dipesan, status="Diajukan")
    masuk(client, "budi")
    for sid in (bersih, berriwayat, dipesan):
        assert client.post(f"/dosen/slot/{sid}/hapus").status_code == 302   # tidak 500
    assert ambil(lambda: db.session.get(Slot, bersih)) is None               # slot bersih terhapus
    assert ambil(lambda: db.session.get(Slot, berriwayat)) is not None       # slot berriwayat tetap ada
    assert ambil(lambda: db.session.get(Slot, dipesan)) is not None          # slot dipesan tetap ada
    assert ambil(lambda: db.session.get(Reservasi, rid).status) == "Ditolak" # riwayat tidak rusak


# ============================ CR-01: filter tanggal dan dosen ============================
def _urutan(html):
    return [int(x) for x in re.findall(r"Topik-(\d+)", html)]


def test_tc25_cr01_filter_tanggal_pada_riwayat(app, masuk, buat_slot, buat_reservasi):
    """TC-25 | FR-08, CR-01 | positif+batas: riwayat dapat difilter rentang tanggal konsultasi (batas inklusif) dan digabung dengan status."""
    for hari, status, mhs in [(2, "Diajukan", "andi"), (6, "Selesai", "andi"),
                              (4, "Dibatalkan", "andi"), (3, "Selesai", "dewi")]:
        buat_reservasi(buat_slot(hari=hari), mahasiswa=mhs, status=status, topik=f"Topik-{hari}")

    andi = app.test_client(); masuk(andi, "andi")
    riwayat = lambda q: _urutan(andi.get("/mahasiswa/reservasi" + q).get_data(as_text=True))
    assert riwayat(f"?dari={tgl(3)}") == [6, 4]
    assert riwayat(f"?sampai={tgl(5)}") == [4, 2]
    assert riwayat(f"?dari={tgl(3)}&sampai={tgl(5)}") == [4]
    assert riwayat(f"?dari={tgl(4)}&sampai={tgl(4)}") == [4]                     # batas: satu hari persis
    assert riwayat(f"?dari={tgl(3)}&status=Selesai") == [6]                      # digabung dengan status
    assert riwayat(f"?dari={tgl(20)}") == []                                     # tidak ada data

    budi = app.test_client(); masuk(budi, "budi")
    dosen = lambda q: _urutan(budi.get("/dosen/riwayat" + q).get_data(as_text=True))
    assert dosen(f"?dari={tgl(3)}&sampai={tgl(6)}") == [6, 4, 3]
    assert dosen(f"?dari={tgl(3)}&sampai={tgl(6)}&status=Selesai") == [6, 3]


def test_tc26_cr01_filter_dosen_dan_status_pada_rekap(client, masuk, buat_slot, buat_reservasi, ambil):
    """TC-26 | FR-09, CR-01 | positif: rekap admin dapat difilter dosen, status, dan digabung dengan periode."""
    for dosen, hari, status in [("budi", 2, "Diajukan"), ("budi", 3, "Disetujui"), ("budi", 5, "Selesai"),
                                ("budi", 9, "Selesai"), ("siti", 4, "Dibatalkan")]:
        buat_reservasi(buat_slot(dosen=dosen, hari=hari), status=status)
    id_siti = ambil(lambda: User.query.filter_by(username="siti").one().id)
    masuk(client, "admin")

    def baris(q, nama):
        html = client.get("/admin/" + q).get_data(as_text=True)
        m = re.search(rf'<td class="text-start">{nama}</td>(.*?)</tr>', html, re.S)
        return [int(x) for x in re.findall(r"<td[^>]*>(\d+)</td>", m.group(1))] if m else None

    # urutan kolom penuh: Diajukan, Disetujui, Ditolak, Dibatalkan, Selesai, Total
    assert baris("", "Budi") == [1, 1, 0, 0, 2, 4]
    assert baris(f"?dosen={id_siti}", "Siti") == [0, 0, 0, 1, 0, 1]
    assert baris(f"?dosen={id_siti}", "Budi") is None                            # dosen lain tidak tampil
    assert baris("?status=Selesai", "Budi") == [2, 2]                            # hanya kolom Selesai + Total
    assert baris("?status=Selesai", "Siti") == [0, 0]
    assert baris(f"?dosen={id_siti}&status=Dibatalkan", "Siti") == [1, 1]
    assert baris(f"?status=Selesai&dari={tgl(6)}", "Budi") == [1, 1]             # gabungan status + periode
    html = client.get("/admin/?dosen=999").get_data(as_text=True)                # dosen tidak ada
    assert client.get("/admin/?dosen=999").status_code == 200
    assert "Tidak ada data yang sesuai filter" in html
    assert baris("?status=ngawur", "Budi") == [1, 1, 0, 0, 2, 4]                 # status tidak dikenal = semua


def test_tc27_cr01_filter_tidak_valid_ditolak_dengan_pesan(app, masuk, buat_slot, buat_reservasi):
    """TC-27 | NFR-05, CR-01 | negatif: tanggal terbalik atau format salah pada filter ditolak (400) di tiga halaman, tanpa error 500."""
    buat_reservasi(buat_slot(hari=3), topik="Topik-3")
    halaman = [("andi", "/mahasiswa/reservasi"), ("budi", "/dosen/riwayat"), ("admin", "/admin/")]
    for username, url in halaman:
        klien = app.test_client(); masuk(klien, username)
        terbalik = klien.get(f"{url}?dari={tgl(9)}&sampai={tgl(1)}")
        assert terbalik.status_code == 400
        assert "tidak boleh setelah" in terbalik.get_data(as_text=True)
        assert "Topik-3" not in terbalik.get_data(as_text=True)                  # tidak menampilkan data saat filter salah
        salah = klien.get(f"{url}?dari=bukan-tanggal")
        assert salah.status_code == 400
        assert "Format tanggal tidak valid" in salah.get_data(as_text=True)
        assert klien.get(f"{url}?status=ngawur").status_code == 200              # status tidak dikenal dianggap semua
