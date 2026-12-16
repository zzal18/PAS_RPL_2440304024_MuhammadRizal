"""Perlengkapan bersama untuk pengujian. Setiap tes memakai database SQLite sementara
yang terpisah, sehingga data asli (instance/jadwalkonsul.db) tidak tersentuh."""
from datetime import date, time, timedelta

import pytest

from app import create_app, db
from app.models import Reservasi, Slot, User

PASSWORD = "rahasia123"
AKUN = [
    ("Budi", "budi", "dosen"),
    ("Siti", "siti", "dosen"),
    ("Andi", "andi", "mahasiswa"),
    ("Dewi", "dewi", "mahasiswa"),
    ("Admin", "admin", "admin"),
]


@pytest.fixture
def app(tmp_path):
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///" + (tmp_path / "uji.db").as_posix(),
    })
    with app.app_context():
        for nama, username, role in AKUN:
            u = User(nama=nama, username=username, role=role)
            u.set_password(PASSWORD)
            db.session.add(u)
        db.session.commit()
    return app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def masuk():
    """Login sebagai username tertentu (sesi sebelumnya di-logout dulu)."""
    def _masuk(klien, username, password=PASSWORD):
        klien.get("/logout")
        return klien.post("/login", data={"username": username, "password": password})
    return _masuk


@pytest.fixture
def ambil(app):
    """Menjalankan fungsi pembacaan database di dalam app context."""
    def _ambil(fn):
        with app.app_context():
            return fn()
    return _ambil


@pytest.fixture
def buat_slot(app):
    """Membuat slot langsung di database (hari = selisih dari hari ini). Mengembalikan id."""
    def _buat(dosen="budi", hari=3, mulai=time(9), selesai=time(10), status="Tersedia"):
        with app.app_context():
            d = User.query.filter_by(username=dosen).one()
            s = Slot(dosen_id=d.id, tanggal=date.today() + timedelta(days=hari),
                     jam_mulai=mulai, jam_selesai=selesai, lokasi="Ruang Uji", status=status)
            db.session.add(s)
            db.session.commit()
            return s.id
    return _buat


@pytest.fixture
def buat_reservasi(app):
    """Membuat reservasi langsung di database dan menyesuaikan status slot-nya."""
    def _buat(slot_id, mahasiswa="andi", status="Diajukan", topik="Topik uji"):
        with app.app_context():
            m = User.query.filter_by(username=mahasiswa).one()
            r = Reservasi(slot_id=slot_id, mahasiswa_id=m.id, topik=topik, status=status)
            db.session.add(r)
            if status in ("Diajukan", "Disetujui", "Selesai"):
                db.session.get(Slot, slot_id).status = "Dipesan"
            db.session.commit()
            return r.id
    return _buat
