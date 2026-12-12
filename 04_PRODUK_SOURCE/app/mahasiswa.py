"""FR-03 lihat slot tersedia, FR-04 ajukan reservasi (menerapkan BR-01 dan BR-02)."""
from datetime import date, timedelta

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from . import db
from .auth import role_required
from .models import (DIAJUKAN, ROLE_DOSEN, ROLE_MAHASISWA, SLOT_DIPESAN, SLOT_TERSEDIA,
                     STATUS_AKTIF, Reservasi, Slot, User)

bp = Blueprint("mahasiswa", __name__, url_prefix="/mahasiswa")


@bp.route("/")
@role_required(ROLE_MAHASISWA)
def daftar_slot():
    """FR-03: hanya slot Tersedia yang masih bisa dipesan (paling cepat besok, H-1)."""
    besok = date.today() + timedelta(days=1)
    q = Slot.query.filter(Slot.status == SLOT_TERSEDIA, Slot.tanggal >= besok)

    dosen_id = request.args.get("dosen", type=int)
    if dosen_id:
        q = q.filter(Slot.dosen_id == dosen_id)

    slots = q.order_by(Slot.tanggal, Slot.jam_mulai).all()
    daftar_dosen = User.query.filter_by(role=ROLE_DOSEN).order_by(User.nama).all()
    return render_template("mahasiswa_slot_list.html", slots=slots,
                           daftar_dosen=daftar_dosen, dosen_dipilih=dosen_id)


@bp.route("/slot/<int:slot_id>/pesan", methods=["GET", "POST"])
@role_required(ROLE_MAHASISWA)
def pesan_slot(slot_id):
    slot = db.session.get(Slot, slot_id)
    if slot is None:
        abort(404)

    if request.method == "POST":
        topik = request.form.get("topik", "").strip()
        error = None

        if not topik:
            error = "Topik konsultasi wajib diisi."
        elif len(topik) > 200:
            error = "Topik maksimal 200 karakter."
        elif slot.status != SLOT_TERSEDIA or Reservasi.query.filter(
                Reservasi.slot_id == slot.id, Reservasi.status.in_(STATUS_AKTIF)).first():
            error = "Slot sudah tidak tersedia."          # BR-01
        elif not slot.masih_bisa_dipesan():
            error = "Reservasi paling lambat H-1 sebelum tanggal konsultasi."  # BR-02

        if error:
            flash(error, "danger")
            return render_template("mahasiswa_pesan.html", slot=slot, topik=topik), 400

        db.session.add(Reservasi(slot_id=slot.id, mahasiswa_id=current_user.id,
                                 topik=topik, status=DIAJUKAN))
        slot.status = SLOT_DIPESAN
        db.session.commit()
        flash("Reservasi berhasil diajukan. Menunggu persetujuan dosen.", "success")
        return redirect(url_for("mahasiswa.reservasi_saya"))

    return render_template("mahasiswa_pesan.html", slot=slot, topik="")


@bp.route("/reservasi")
@role_required(ROLE_MAHASISWA)
def reservasi_saya():
    """Daftar sementara; filter dan riwayat lengkap dibuat pada tahap FR-08."""
    daftar = (Reservasi.query.filter_by(mahasiswa_id=current_user.id)
              .order_by(Reservasi.dibuat_pada.desc()).all())
    return render_template("mahasiswa_reservasi.html", daftar=daftar)
