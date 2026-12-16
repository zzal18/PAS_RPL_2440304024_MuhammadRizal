"""FR-02: Dosen mengelola slot waktu konsultasi (tambah, ubah, hapus)."""
from datetime import date, datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from . import db
from .auth import role_required
from .filters import baca_rentang, baca_status
from .models import (DAFTAR_STATUS, DIAJUKAN, DISETUJUI, ROLE_DOSEN, SLOT_TERSEDIA,
                     Reservasi, Slot)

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
    elif slot.reservasi:
        # Slot pernah dipesan lalu dilepas: riwayatnya harus tetap utuh (FR-08)
        flash("Slot ini pernah dipesan dan tercatat di riwayat, sehingga tidak dapat dihapus.", "warning")
    else:
        db.session.delete(slot)
        db.session.commit()
        flash("Slot berhasil dihapus.", "success")
    return redirect(url_for("dosen.daftar_slot"))


# ---------------------------------------------------------------------------
# FR-05 setujui/tolak dan FR-07 tandai selesai
# ---------------------------------------------------------------------------
URUTAN_STATUS = {DIAJUKAN: 0, DISETUJUI: 1}  # yang perlu tindakan tampil paling atas


def _reservasi_milik_saya(reservasi_id):
    r = db.session.get(Reservasi, reservasi_id)
    if r is None or r.slot.dosen_id != current_user.id:
        abort(404)
    return r


@bp.route("/reservasi")
@role_required(ROLE_DOSEN)
def daftar_reservasi():
    daftar = (Reservasi.query.join(Slot).filter(Slot.dosen_id == current_user.id)
              .order_by(Slot.tanggal, Slot.jam_mulai).all())
    daftar.sort(key=lambda r: URUTAN_STATUS.get(r.status, 2))
    return render_template("dosen_reservasi.html", daftar=daftar)


def _proses(reservasi_id, aksi, catatan, wajib, pesan_sukses):
    r = _reservasi_milik_saya(reservasi_id)
    catatan = catatan.strip()
    if wajib and not catatan:
        flash("Catatan wajib diisi.", "danger")
        return redirect(url_for("dosen.daftar_reservasi"))
    try:
        getattr(r, aksi)(catatan)  # setujui / tolak / selesaikan
    except ValueError as e:
        flash(str(e), "warning")
        return redirect(url_for("dosen.daftar_reservasi"))
    db.session.commit()
    flash(pesan_sukses, "success")
    return redirect(url_for("dosen.daftar_reservasi"))


@bp.route("/reservasi/<int:reservasi_id>/setujui", methods=["POST"])
@role_required(ROLE_DOSEN)
def setujui_reservasi(reservasi_id):
    return _proses(reservasi_id, "setujui", request.form.get("catatan", ""), False,
                   "Reservasi disetujui.")


@bp.route("/reservasi/<int:reservasi_id>/tolak", methods=["POST"])
@role_required(ROLE_DOSEN)
def tolak_reservasi(reservasi_id):
    return _proses(reservasi_id, "tolak", request.form.get("catatan", ""), True,
                   "Reservasi ditolak. Slot kembali tersedia.")


@bp.route("/reservasi/<int:reservasi_id>/selesai", methods=["POST"])
@role_required(ROLE_DOSEN)
def selesaikan_reservasi(reservasi_id):
    return _proses(reservasi_id, "selesaikan", request.form.get("catatan_hasil", ""), True,
                   "Konsultasi ditandai selesai.")


# ---------------------------------------------------------------------------
# FR-08 riwayat konsultasi dosen
# ---------------------------------------------------------------------------
@bp.route("/riwayat")
@role_required(ROLE_DOSEN)
def riwayat():
    status = baca_status(request.args)
    dari, sampai, dari_t, sampai_t, error = baca_rentang(request.args)
    daftar = []
    if error:
        flash(error, "danger")
    else:
        q = Reservasi.query.join(Slot).filter(Slot.dosen_id == current_user.id)
        if status:
            q = q.filter(Reservasi.status == status)
        if dari:   # filter memakai tanggal konsultasi (tanggal slot)
            q = q.filter(Slot.tanggal >= dari)
        if sampai:
            q = q.filter(Slot.tanggal <= sampai)
        daftar = q.order_by(Slot.tanggal.desc(), Slot.jam_mulai.desc()).all()
    return render_template("dosen_riwayat.html", daftar=daftar, status_dipilih=status,
                           daftar_status=DAFTAR_STATUS, dari=dari_t, sampai=sampai_t
                           ), (400 if error else 200)
