"""Mô hình gói tập.
Người phụ trách: Dương Gia Thịnh.
"""

import sqlite3
from dataclasses import dataclass

SO_NGAY_TOI_DA = 365


@dataclass
class GoiTap:
    """Gói đang niêm yết, giá là số nguyên VND."""

    id: int
    ten_goi: str
    so_ngay: int
    gia_vnd: int

    @classmethod
    def tu_dong(cls, dong: sqlite3.Row) -> "GoiTap":
        return cls(**dict(dong))

    def dung_gia(self, so_tien_vnd: int) -> bool:
        """Quầy phải thu đúng giá hiện hành, không thu thiếu hay thừa."""
        return so_tien_vnd == self.gia_vnd
