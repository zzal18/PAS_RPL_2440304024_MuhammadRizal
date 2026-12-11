"""FR-01 Login per role dan NFR-01 pembatasan akses."""
from functools import wraps

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from .models import User

bp = Blueprint("auth", __name__)


def role_required(role):
    """Dekorator NFR-01: hanya role tertentu yang boleh membuka halaman."""
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role != role:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()

        if user is None or not user.cek_password(password):
            flash("Username atau password salah.", "danger")
            return render_template("login.html", username=username), 401

        login_user(user)
        flash(f"Selamat datang, {user.nama}!", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("login.html")


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Anda telah logout.", "info")
    return redirect(url_for("auth.login"))
