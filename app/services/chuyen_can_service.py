"""CC01. Dùng lịch sử của mọi gói, bao gồm gói đã hết hạn."""

import sqlite3
from calendar import monthrange
from datetime import date


def thong_ke(db: sqlite3.Connection, hoi_vien_id: int, nam: int, thang: int) -> dict:
    ngay_dau = date(nam, thang, 1)
    ngay_cuoi = date(nam, thang, monthrange(nam, thang)[1])
    so_buoi = db.execute(
        """SELECT COUNT(*) FROM check_in
           WHERE hoi_vien_id = ? AND ngay BETWEEN ? AND ?""",
        (hoi_vien_id, ngay_dau.isoformat(), ngay_cuoi.isoformat()),
    ).fetchone()[0]
    return {"nam": nam, "thang": thang, "so_buoi": so_buoi}
