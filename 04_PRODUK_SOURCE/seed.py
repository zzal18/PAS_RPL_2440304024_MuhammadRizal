"""Mengisi database dengan akun contoh untuk uji coba dan demo.
Jalankan sekali: python seed.py"""
from app import create_app, db
from app.models import ROLE_ADMIN, ROLE_DOSEN, ROLE_MAHASISWA, User

AKUN = [
    ("Administrator Prodi", "admin", "admin123", ROLE_ADMIN, None),
    ("Dr. Budi Santoso", "budi", "dosen123", ROLE_DOSEN, "0912345601"),
    ("Siti Rahma, M.Kom.", "siti", "dosen123", ROLE_DOSEN, "0912345602"),
    ("Andi Pratama", "andi", "mhs123", ROLE_MAHASISWA, "2440304001"),
    ("Dewi Lestari", "dewi", "mhs123", ROLE_MAHASISWA, "2440304002"),
]

app = create_app()
with app.app_context():
    for nama, username, pw, role, nomor in AKUN:
        if User.query.filter_by(username=username).first():
            continue
        u = User(nama=nama, username=username, role=role, nomor_induk=nomor)
        u.set_password(pw)
        db.session.add(u)
    db.session.commit()
    print(f"Selesai. Jumlah akun: {User.query.count()}")
