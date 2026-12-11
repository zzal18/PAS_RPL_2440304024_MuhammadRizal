"""Dashboard: setiap role diarahkan ke halamannya masing-masing (FR-01)."""
from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from .auth import role_required
from .models import ROLE_ADMIN, ROLE_DOSEN, ROLE_MAHASISWA

bp = Blueprint("main", __name__)


@bp.route("/")
@login_required
def dashboard():
    tujuan = {
        ROLE_MAHASISWA: "main.dashboard_mahasiswa",
        ROLE_DOSEN: "main.dashboard_dosen",
        ROLE_ADMIN: "main.dashboard_admin",
    }
    return redirect(url_for(tujuan[current_user.role]))


@bp.route("/mahasiswa")
@role_required(ROLE_MAHASISWA)
def dashboard_mahasiswa():
    return render_template("dashboard_mahasiswa.html")


@bp.route("/dosen")
@role_required(ROLE_DOSEN)
def dashboard_dosen():
    return render_template("dashboard_dosen.html")


@bp.route("/admin")
@role_required(ROLE_ADMIN)
def dashboard_admin():
    return render_template("dashboard_admin.html")
