"""Mô hình đăng ký và thời hạn gói.
Người phụ trách: Dương Gia Thịnh.
"""

import sqlite3
from dataclasses import dataclass
from datetime import date, timedelta


@dataclass
class DangKyGoiTap:
    """Một lần mua gói. Cả `tu_ngay` và `den_ngay` đều được vào tập."""

    dang_ky_id: int
    hoi_vien_id: int
    goi_tap_id: int
    tu_ngay: date
    den_ngay: date

    @classmethod
    def tu_dong(cls, dong: sqlite3.Row) -> "DangKyGoiTap":
        return cls(
            dang_ky_id=dong["id"],
            hoi_vien_id=dong["hoi_vien_id"],
            goi_tap_id=dong["goi_tap_id"],
            tu_ngay=date.fromisoformat(dong["tu_ngay"]),
            den_ngay=date.fromisoformat(dong["den_ngay"]),
        )

    @staticmethod
    def tinh_den_ngay(tu_ngay: date, so_ngay: int) -> date:
        """Trừ 1 vì ngày đầu cũng được tính: gói một ngày hết hạn ngay hôm đó."""
        return tu_ngay + timedelta(days=so_ngay - 1)

    def con_han(self, ngay: date) -> bool:
        return self.tu_ngay <= ngay <= self.den_ngay

    def cong_ngay(self, so_ngay: int) -> None:
        """Nối thêm vào hạn hiện có, dùng cho gia hạn và bù ngày bảo lưu."""
        if so_ngay < 1:
            raise ValueError("Số ngày cộng thêm phải lớn hơn 0.")
        self.den_ngay += timedelta(days=so_ngay)
