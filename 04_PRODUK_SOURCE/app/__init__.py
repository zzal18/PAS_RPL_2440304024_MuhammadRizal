"""Pembuatan aplikasi Flask (application factory)."""
import os

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Silakan login terlebih dahulu."
login_manager.login_message_category = "warning"


def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)

    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-jadwalkonsul-ganti-saat-produksi"),
        SQLALCHEMY_DATABASE_URI="sqlite:///" + os.path.join(app.instance_path, "jadwalkonsul.db"),
    )
    if config:  # dipakai saat pengujian (database terpisah)
        app.config.update(config)

    db.init_app(app)
    login_manager.init_app(app)

    from . import models  # noqa: F401  (mendaftarkan tabel)
    from .admin import bp as admin_bp
    from .auth import bp as auth_bp
    from .dosen import bp as dosen_bp
    from .mahasiswa import bp as mahasiswa_bp
    from .main import bp as main_bp

    app.register_blueprint(admin_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(dosen_bp)
    app.register_blueprint(mahasiswa_bp)

    with app.app_context():
        db.create_all()

    return app
