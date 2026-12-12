"""FR-09: Administrator melihat rekap konsultasi per dosen per periode."""
from datetime import datetime

from flask import Blueprint, flash, render_template, request
from sqlalchemy import func

from . import db
from .auth import role_required
from .models import DAFTAR_STATUS, ROLE_ADMIN, ROLE_DOSEN, Reservasi, Slot, User

bp = Blueprint("admin", __name__, url_prefix="/admin")


def _tanggal(teks):
    return datetime.strptime(teks, "%Y-%m-%d").date() if teks else None


@bp.route("/")
@role_required(ROLE_ADMIN)
def rekap():
    dari_teks = request.args.get("dari", "").strip()
    sampai_teks = request.args.get("sampai", "").strip()
    error = None
    try:
        dari, sampai = _tanggal(dari_teks), _tanggal(sampai_teks)
    except ValueError:
        dari = sampai = None
        error = "Format tanggal tidak valid."
    if not error and dari and sampai and dari > sampai:
        error = "Tanggal awal tidak boleh setelah tanggal akhir."

    baris, total_kolom = [], [0] * len(DAFTAR_STATUS)
    if error:
        flash(error, "danger")
    else:
        # Periode dihitung berdasarkan tanggal konsultasi (tanggal slot)
        q = (db.session.query(Slot.dosen_id, Reservasi.status, func.count(Reservasi.id))
             .join(Slot, Reservasi.slot_id == Slot.id))
        if dari:
            q = q.filter(Slot.tanggal >= dari)
        if sampai:
            q = q.filter(Slot.tanggal <= sampai)
        hitung = {}
        for dosen_id, status, n in q.group_by(Slot.dosen_id, Reservasi.status):
            hitung.setdefault(dosen_id, {})[status] = n

        for d in User.query.filter_by(role=ROLE_DOSEN).order_by(User.nama).all():
            jumlah = [hitung.get(d.id, {}).get(s, 0) for s in DAFTAR_STATUS]
            baris.append({"dosen": d, "jumlah": jumlah, "total": sum(jumlah)})
            total_kolom = [a + b for a, b in zip(total_kolom, jumlah)]

    return render_template("admin_rekap.html", baris=baris, kolom=DAFTAR_STATUS,
                           total_kolom=total_kolom, total_semua=sum(total_kolom),
                           dari=dari_teks, sampai=sampai_teks), (400 if error else 200)
