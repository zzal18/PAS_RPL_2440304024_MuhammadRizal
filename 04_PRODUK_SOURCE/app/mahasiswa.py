"""FR-03 lihat slot, FR-04 ajukan reservasi, FR-06 batalkan/pindahkan (BR-01, BR-02)."""
from datetime import date, timedelta

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from . import db
from .auth import role_required
from .filters import baca_rentang, baca_status
from .models import (DIAJUKAN, ROLE_DOSEN, ROLE_MAHASISWA, SLOT_DIPESAN, SLOT_TERSEDIA,
                     DAFTAR_STATUS, STATUS_AKTIF, Reservasi, Slot, User)

bp = Blueprint("mahasiswa", __name__, url_prefix="/mahasiswa")

PESAN_H1_PESAN = "Reservasi paling lambat H-1 sebelum tanggal konsultasi."
PESAN_H1_UBAH = "Pembatalan atau pemindahan paling lambat H-1 sebelum tanggal konsultasi."


def _slot_tersedia(dosen_id=None):
    """Slot Tersedia yang masih bisa dipesan (paling cepat besok, H-1)."""
    besok = date.today() + timedelta(days=1)
    q = Slot.query.filter(Slot.status == SLOT_TERSEDIA, Slot.tanggal >= besok)
    if dosen_id:
        q = q.filter(Slot.dosen_id == dosen_id)
    return q.order_by(Slot.tanggal, Slot.jam_mulai).all()


def _error_pemesanan(slot):
    """Aturan BR-01 dan BR-02 untuk memesan sebuah slot. None jika boleh."""
    if slot.status != SLOT_TERSEDIA or Reservasi.query.filter(
            Reservasi.slot_id == slot.id, Reservasi.status.in_(STATUS_AKTIF)).first():
        return "Slot sudah tidak tersedia."          # BR-01
    if not slot.masih_bisa_dipesan():
        return PESAN_H1_PESAN                        # BR-02
    return None


def _reservasi_milik_saya(reservasi_id):
    r = db.session.get(Reservasi, reservasi_id)
    if r is None or r.mahasiswa_id != current_user.id:
        abort(404)
    return r


@bp.route("/")
@role_required(ROLE_MAHASISWA)
def daftar_slot():
    """FR-03"""
    dosen_id = request.args.get("dosen", type=int)
    daftar_dosen = User.query.filter_by(role=ROLE_DOSEN).order_by(User.nama).all()
    return render_template("mahasiswa_slot_list.html", slots=_slot_tersedia(dosen_id),
                           daftar_dosen=daftar_dosen, dosen_dipilih=dosen_id)


@bp.route("/slot/<int:slot_id>/pesan", methods=["GET", "POST"])
@role_required(ROLE_MAHASISWA)
def pesan_slot(slot_id):
    """FR-04"""
    slot = db.session.get(Slot, slot_id)
    if slot is None:
        abort(404)

    if request.method == "POST":
        topik = request.form.get("topik", "").strip()
        if not topik:
            error = "Topik konsultasi wajib diisi."
        elif len(topik) > 200:
            error = "Topik maksimal 200 karakter."
        else:
            error = _error_pemesanan(slot)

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
    """FR-08: riwayat konsultasi mahasiswa, terurut tanggal, dapat difilter status."""
    status = baca_status(request.args)
    dari, sampai, dari_t, sampai_t, error = baca_rentang(request.args)
    daftar = []
    if error:
        flash(error, "danger")
    else:
        q = Reservasi.query.join(Slot).filter(Reservasi.mahasiswa_id == current_user.id)
        if status:
            q = q.filter(Reservasi.status == status)
        if dari:   # filter memakai tanggal konsultasi (tanggal slot)
            q = q.filter(Slot.tanggal >= dari)
        if sampai:
            q = q.filter(Slot.tanggal <= sampai)
        daftar = q.order_by(Slot.tanggal.desc(), Slot.jam_mulai.desc()).all()
    return render_template("mahasiswa_reservasi.html", daftar=daftar, status_dipilih=status,
                           daftar_status=DAFTAR_STATUS, dari=dari_t, sampai=sampai_t
                           ), (400 if error else 200)


def _cek_boleh_diubah(r):
    """Pembatalan/pemindahan: status harus aktif dan paling lambat H-1. None jika boleh."""
    if r.status not in STATUS_AKTIF:
        return "Hanya reservasi berstatus Diajukan atau Disetujui yang dapat diubah."
    if not r.slot.masih_bisa_dipesan():
        return PESAN_H1_UBAH
    return None


@bp.route("/reservasi/<int:reservasi_id>/batal", methods=["POST"])
@role_required(ROLE_MAHASISWA)
def batalkan_reservasi(reservasi_id):
    r = _reservasi_milik_saya(reservasi_id)
    error = _cek_boleh_diubah(r)
    if error:
        flash(error, "danger")
    else:
        r.batalkan()
        db.session.commit()
        flash("Reservasi dibatalkan. Slot kembali tersedia.", "success")
    return redirect(url_for("mahasiswa.reservasi_saya"))


@bp.route("/reservasi/<int:reservasi_id>/pindah", methods=["GET", "POST"])
@role_required(ROLE_MAHASISWA)
def pindah_reservasi(reservasi_id):
    """Memindahkan = membatalkan reservasi lama + mengajukan reservasi baru (topik sama)."""
    r = _reservasi_milik_saya(reservasi_id)
    error = _cek_boleh_diubah(r)
    if error:
        flash(error, "danger")
        return redirect(url_for("mahasiswa.reservasi_saya"))

    if request.method == "POST":
        baru = db.session.get(Slot, request.form.get("slot_baru_id", type=int) or 0)
        if baru is None:
            error = "Pilih slot tujuan terlebih dahulu."
        elif baru.id == r.slot_id:
            error = "Slot tujuan harus berbeda dari slot saat ini."
        else:
            error = _error_pemesanan(baru)

        if error:
            flash(error, "danger")
            return render_template("mahasiswa_pindah.html", r=r, slots=_slot_tersedia()), 400

        r.batalkan()  # slot lama dilepas
        db.session.add(Reservasi(slot_id=baru.id, mahasiswa_id=current_user.id,
                                 topik=r.topik, status=DIAJUKAN))
        baru.status = SLOT_DIPESAN
        db.session.commit()
        flash("Reservasi dipindahkan. Pengajuan baru menunggu persetujuan dosen.", "success")
        return redirect(url_for("mahasiswa.reservasi_saya"))

    return render_template("mahasiswa_pindah.html", r=r, slots=_slot_tersedia())
