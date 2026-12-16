"""Pembacaan parameter filter (status dan rentang tanggal) yang dipakai bersama."""
from datetime import datetime

from .models import DAFTAR_STATUS


def baca_status(args):
    """Status yang tidak dikenal dianggap 'semua' (None)."""
    status = args.get("status")
    return status if status in DAFTAR_STATUS else None


def _tanggal(teks):
    return datetime.strptime(teks, "%Y-%m-%d").date() if teks else None


def baca_rentang(args):
    """Mengembalikan (dari, sampai, dari_teks, sampai_teks, error)."""
    dari_t = args.get("dari", "").strip()
    sampai_t = args.get("sampai", "").strip()
    try:
        dari, sampai = _tanggal(dari_t), _tanggal(sampai_t)
    except ValueError:
        return None, None, dari_t, sampai_t, "Format tanggal tidak valid."
    if dari and sampai and dari > sampai:
        return None, None, dari_t, sampai_t, "Tanggal awal tidak boleh setelah tanggal akhir."
    return dari, sampai, dari_t, sampai_t, None
