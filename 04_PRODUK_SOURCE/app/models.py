"""Model data sesuai Class Diagram (03_UML_ARSITEKTUR/04_class_diagram)."""
from datetime import date, datetime, timedelta

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from . import db, login_manager

# --- Nilai enum (disimpan sebagai teks agar mudah dibaca di database) ---
ROLE_MAHASISWA, ROLE_DOSEN, ROLE_ADMIN = "mahasiswa", "dosen", "admin"

SLOT_TERSEDIA, SLOT_DIPESAN = "Tersedia", "Dipesan"

DIAJUKAN, DISETUJUI, DITOLAK, DIBATALKAN, SELESAI = (
    "Diajukan", "Disetujui", "Ditolak", "Dibatalkan", "Selesai",
)
STATUS_AKTIF = (DIAJUKAN, DISETUJUI)  # BR-01: status yang "memegang" slot
DAFTAR_STATUS = (DIAJUKAN, DISETUJUI, DITOLAK, DIBATALKAN, SELESAI)  # filter FR-08 dan rekap FR-09


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    nomor_induk = db.Column(db.String(30))  # NPM untuk mahasiswa, NIDN untuk dosen

    slots = db.relationship("Slot", backref="dosen", lazy=True)
    reservasi = db.relationship("Reservasi", backref="mahasiswa", lazy=True)

    # NFR-02: password disimpan sebagai hash, bukan teks asli
    def set_password(self, pw):
        self.password_hash = generate_password_hash(pw)

    def cek_password(self, pw):
        return check_password_hash(self.password_hash, pw)


class Slot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dosen_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    tanggal = db.Column(db.Date, nullable=False)
    jam_mulai = db.Column(db.Time, nullable=False)
    jam_selesai = db.Column(db.Time, nullable=False)
    lokasi = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), nullable=False, default=SLOT_TERSEDIA)

    reservasi = db.relationship("Reservasi", backref="slot", lazy=True)

    def bentrok_dengan(self, lain):
        """BR-03: True jika dua slot di tanggal sama saling tumpang tindih."""
        return (
            self.tanggal == lain.tanggal
            and self.jam_mulai < lain.jam_selesai
            and lain.jam_mulai < self.jam_selesai
        )

    def masih_bisa_dipesan(self, hari_ini=None):
        """BR-02: reservasi/pembatalan paling lambat H-1."""
        hari_ini = hari_ini or date.today()
        return self.tanggal >= hari_ini + timedelta(days=1)


class Reservasi(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    slot_id = db.Column(db.Integer, db.ForeignKey("slot.id"), nullable=False)
    mahasiswa_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    topik = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), nullable=False, default=DIAJUKAN)
    catatan_dosen = db.Column(db.Text)
    catatan_hasil = db.Column(db.Text)
    dibuat_pada = db.Column(db.DateTime, default=datetime.now)
    diubah_pada = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    # --- Perubahan status. Method melempar ValueError bila perpindahan tidak sah. ---
    def setujui(self, catatan=""):
        if self.status != DIAJUKAN:
            raise ValueError("Hanya reservasi berstatus Diajukan yang dapat disetujui.")
        self.status = DISETUJUI
        self.catatan_dosen = catatan or None

    def tolak(self, catatan):
        if self.status != DIAJUKAN:
            raise ValueError("Hanya reservasi berstatus Diajukan yang dapat ditolak.")
        self.status = DITOLAK
        self.catatan_dosen = catatan
        self.slot.status = SLOT_TERSEDIA  # slot dilepas agar bisa dipesan lagi

    def batalkan(self):
        if self.status not in STATUS_AKTIF:
            raise ValueError("Hanya reservasi berstatus Diajukan atau Disetujui yang dapat dibatalkan.")
        self.status = DIBATALKAN
        self.slot.status = SLOT_TERSEDIA  # slot lama kembali tersedia

    def selesaikan(self, catatan_hasil):
        if self.status != DISETUJUI:
            raise ValueError("Hanya reservasi berstatus Disetujui yang dapat diselesaikan.")
        self.status = SELESAI
        self.catatan_hasil = catatan_hasil


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
