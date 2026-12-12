"""FR-02: Dosen mengelola slot waktu konsultasi (tambah, ubah, hapus)."""
from datetime import date, datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from . import db
from .auth import role_required
from .models import ROLE_DOSEN, SLOT_TERSEDIA, Slot

bp = Blueprint("dosen", __name__, url_prefix="/dosen")


def _validasi_slot(form, slot_id=None):
    """Mengembalikan (data, daftar_error). Dipakai oleh tambah dan ubah."""
    errors = []
    lokasi = form.get("lokasi", "").strip()
    try:
        tanggal = datetime.strptime(form.get("tanggal", ""), "%Y-%m-%d").date()
        jam_mulai = datetime.strptime(form.get("jam_mulai", ""), "%H:%M").time()
        jam_selesai = datetime.strptime(form.get("jam_selesai", ""), "%H:%M").time()
    except ValueError:
        return None, ["Tanggal, jam mulai, dan jam selesai wajib diisi dengan format yang benar."]

    if not lokasi:
        errors.append("Lokasi wajib diisi.")
    if tanggal < date.today():
        errors.append("Tanggal tidak boleh sudah lewat.")
    if jam_selesai <= jam_mulai:
        errors.append("Jam selesai harus lebih besar dari jam mulai.")

    data = dict(tanggal=tanggal, jam_mulai=jam_mulai, jam_selesai=jam_selesai, lokasi=lokasi)
    if errors:
        return data, errors

    # BR-03: tidak boleh tumpang tindih dengan slot lain milik dosen yang sama
    calon = Slot(dosen_id=current_user.id, **data)
    for lain in Slot.query.filter_by(dosen_id=current_user.id, tanggal=tanggal).all():
        if lain.id != slot_id and calon.bentrok_dengan(lain):
            errors.append(
                f"Waktu bentrok dengan slot lain ({lain.jam_mulai:%H:%M}-{lain.jam_selesai:%H:%M})."
            )
            break
    return data, errors


def _slot_milik_saya(slot_id):
    slot = db.session.get(Slot, slot_id)
    if slot is None or slot.dosen_id != current_user.id:
        abort(404)
    return slot


@bp.route("/")
@role_required(ROLE_DOSEN)
def daftar_slot():
    slots = (Slot.query.filter_by(dosen_id=current_user.id)
             .order_by(Slot.tanggal, Slot.jam_mulai).all())
    return render_template("dosen_slot_list.html", slots=slots)


@bp.route("/slot/tambah", methods=["GET", "POST"])
@role_required(ROLE_DOSEN)
def tambah_slot():
    if request.method == "POST":
        data, errors = _validasi_slot(request.form)
        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("dosen_slot_form.html", judul="Tambah Slot", f=request.form), 400
        db.session.add(Slot(dosen_id=current_user.id, status=SLOT_TERSEDIA, **data))
        db.session.commit()
        flash("Slot berhasil ditambahkan.", "success")
        return redirect(url_for("dosen.daftar_slot"))
    return render_template("dosen_slot_form.html", judul="Tambah Slot", f={})


@bp.route("/slot/<int:slot_id>/ubah", methods=["GET", "POST"])
@role_required(ROLE_DOSEN)
def ubah_slot(slot_id):
    slot = _slot_milik_saya(slot_id)
    if slot.status != SLOT_TERSEDIA:
        flash("Slot yang sudah dipesan tidak dapat diubah.", "warning")
        return redirect(url_for("dosen.daftar_slot"))

    if request.method == "POST":
        data, errors = _validasi_slot(request.form, slot_id=slot.id)
        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("dosen_slot_form.html", judul="Ubah Slot", f=request.form), 400
        for k, v in data.items():
            setattr(slot, k, v)
        db.session.commit()
        flash("Slot berhasil diperbarui.", "success")
        return redirect(url_for("dosen.daftar_slot"))

    f = dict(tanggal=slot.tanggal.isoformat(), jam_mulai=slot.jam_mulai.strftime("%H:%M"),
             jam_selesai=slot.jam_selesai.strftime("%H:%M"), lokasi=slot.lokasi)
    return render_template("dosen_slot_form.html", judul="Ubah Slot", f=f)


@bp.route("/slot/<int:slot_id>/hapus", methods=["POST"])
@role_required(ROLE_DOSEN)
def hapus_slot(slot_id):
    slot = _slot_milik_saya(slot_id)
    if slot.status != SLOT_TERSEDIA:
        flash("Slot yang sudah dipesan tidak dapat dihapus.", "warning")
    else:
        db.session.delete(slot)
        db.session.commit()
        flash("Slot berhasil dihapus.", "success")
    return redirect(url_for("dosen.daftar_slot"))
