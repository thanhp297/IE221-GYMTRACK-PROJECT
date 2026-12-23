"""Mô hình phiếu thu.
Người phụ trách: Dương Gia Thịnh.
"""

import sqlite3
from dataclasses import dataclass
from datetime import date

LOAI_DANG_KY = "dang_ky"
LOAI_GIA_HAN = "gia_han"


@dataclass(frozen=True)
class ThanhToan:
    """Phiếu đã thu thì không sửa, nên đổi giá gói không ảnh hưởng doanh thu cũ."""

    ma_phieu: str
    dang_ky_id: int
    loai: str
    so_tien_vnd: int
    ngay_thu: date

    @classmethod
    def tu_dong(cls, dong: sqlite3.Row) -> "ThanhToan":
        return cls(
            ma_phieu=dong["ma_phieu"],
            dang_ky_id=dong["dang_ky_id"],
            loai=dong["loai"],
            so_tien_vnd=dong["so_tien_vnd"],
            ngay_thu=date.fromisoformat(dong["ngay_thu"]),
        )
