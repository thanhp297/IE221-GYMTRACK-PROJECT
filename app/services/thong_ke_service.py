"""Nghiệp vụ doanh thu và gói sắp hết hạn (K01–K02).
Người phụ trách: Dương Gia Thịnh.
"""

import sqlite3
from datetime import date, timedelta

from app.utils import thoi_gian


def doanh_thu(ket_noi: sqlite3.Connection, nam: int, thang: int) -> tuple[int, int]:
    """K01. Trả về số phiếu và tổng tiền thực thu, tính theo ngày trên phiếu."""
    # Ngày lưu dạng YYYY-MM-DD nên bảy ký tự đầu là kỳ thu. So sánh theo khoảng
    # chuỗi để dùng được chỉ mục, mọi tháng đều kết thúc không quá ngày 31.
    ky = f"{nam:04d}-{thang:02d}"
    dong = ket_noi.execute(
        "SELECT COUNT(*) AS so_phieu, COALESCE(SUM(so_tien_vnd), 0) AS tong"
        " FROM thanh_toan WHERE ngay_thu BETWEEN ? AND ?",
        (f"{ky}-01", f"{ky}-31"),
    ).fetchone()
    return dong["so_phieu"], dong["tong"]


def sap_het_han(ket_noi: sqlite3.Connection, so_ngay: int) -> list[dict]:
    """K02. Gói hết hạn từ hôm nay đến hết ngày thứ N, gồm cả hồ sơ tạm khóa."""
    hom_nay = thoi_gian.hom_nay()
    cac_dong = ket_noi.execute(
        "SELECT hv.id AS hoi_vien_id, hv.ho_ten, dk.id AS dang_ky_id, dk.den_ngay"
        " FROM dang_ky_goi_tap AS dk JOIN hoi_vien AS hv ON hv.id = dk.hoi_vien_id"
        " WHERE dk.den_ngay BETWEEN ? AND ?"
        " ORDER BY dk.den_ngay, hv.id",
        (hom_nay.isoformat(), (hom_nay + timedelta(days=so_ngay)).isoformat()),
    )
    return [
        {**dict(dong), "con_lai": (date.fromisoformat(dong["den_ngay"]) - hom_nay).days}
        for dong in cac_dong
    ]
