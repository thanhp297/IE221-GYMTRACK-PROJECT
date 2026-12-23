"""Mô hình tài khoản.
Người phụ trách: Dương Gia Thịnh.
"""

import sqlite3
from dataclasses import dataclass, field

ADMIN = "admin"
MEMBER = "member"


@dataclass
class TaiKhoan:
    """Tài khoản đầy đủ, chỉ dùng trong service, không trả ra API."""

    id: int
    ten_dang_nhap: str
    vai_tro: str
    # repr=False để không lộ dữ liệu xác thực khi in hoặc ghi log.
    mat_khau_bam: str = field(repr=False)
    token_bam: str | None = field(default=None, repr=False)
    het_han_token: int | None = None

    @classmethod
    def tu_dong(cls, dong: sqlite3.Row) -> "TaiKhoan":
        return cls(**dict(dong))

    def phien_con_han(self, thoi_diem: int) -> bool:
        """Kiểm tra phiên tại một thời điểm tính bằng giây Unix."""
        return self.het_han_token is not None and thoi_diem < self.het_han_token


@dataclass(frozen=True)
class DanhTinh:
    """Người đang gọi API. `hoi_vien_id` là None với Admin."""

    tai_khoan_id: int
    vai_tro: str
    hoi_vien_id: int | None
