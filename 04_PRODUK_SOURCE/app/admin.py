"""FR-09: Administrator melihat rekap konsultasi per dosen per periode."""
from flask import Blueprint, flash, render_template, request
from sqlalchemy import func

from . import db
from .auth import role_required
from .filters import baca_rentang, baca_status
from .models import DAFTAR_STATUS, ROLE_ADMIN, ROLE_DOSEN, Reservasi, Slot, User

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@role_required(ROLE_ADMIN)
def rekap():
    status = baca_status(request.args)
    dosen_id = request.args.get("dosen", type=int)
    dari, sampai, dari_t, sampai_t, error = baca_rentang(request.args)

    kolom = (status,) if status else DAFTAR_STATUS   # filter status: tampilkan satu kolom saja
    semua_dosen = User.query.filter_by(role=ROLE_DOSEN).order_by(User.nama).all()
    baris, total_kolom = [], [0] * len(kolom)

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
        hitung = {}  # filter status cukup lewat variabel `kolom` (hanya status terpilih yang dibaca)
        for d_id, st, n in q.group_by(Slot.dosen_id, Reservasi.status):
            hitung.setdefault(d_id, {})[st] = n

        for d in semua_dosen:
            if dosen_id and d.id != dosen_id:
                continue
            jumlah = [hitung.get(d.id, {}).get(s, 0) for s in kolom]
            baris.append({"dosen": d, "jumlah": jumlah, "total": sum(jumlah)})
            total_kolom = [a + b for a, b in zip(total_kolom, jumlah)]

    return render_template("admin_rekap.html", baris=baris, kolom=kolom, total_kolom=total_kolom,
                           total_semua=sum(total_kolom), dari=dari_t, sampai=sampai_t,
                           semua_dosen=semua_dosen, dosen_dipilih=dosen_id,
                           daftar_status=DAFTAR_STATUS, status_dipilih=status
                           ), (400 if error else 200)
