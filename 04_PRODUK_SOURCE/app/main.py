"""Dashboard: setiap role diarahkan ke halamannya masing-masing (FR-01)."""
from flask import Blueprint, redirect, url_for
from flask_login import current_user, login_required

from .models import ROLE_ADMIN, ROLE_DOSEN, ROLE_MAHASISWA

bp = Blueprint("main", __name__)


@bp.route("/")
@login_required
def dashboard():
    tujuan = {
        ROLE_MAHASISWA: "mahasiswa.daftar_slot",
        ROLE_DOSEN: "dosen.daftar_slot",
        ROLE_ADMIN: "admin.rekap",
    }
    return redirect(url_for(tujuan[current_user.role]))
