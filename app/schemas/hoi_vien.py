"""Dữ liệu hồ sơ hội viên.
Người phụ trách: Phan Đắc Thành.
"""

from datetime import date, time
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.schemas.goi_tap import ThongTinDangKy


# Quy định dữ liệu họ tên
HoTen = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=2,
        max_length=80
    )
]

# Quy định dữ liệu số điện thoại
SoDienThoai = Annotated[
    str,
    Field(pattern=r"^0[0-9]{9}$")
]

# Các trạng thái hợp lệ của hội viên
TrangThai = Literal["hoat_dong", "tam_khoa"]


class CapNhatCaNhan(BaseModel):
    """Dữ liệu hội viên cập nhật hồ sơ cá nhân."""

    model_config = ConfigDict(extra="forbid")

    ho_ten: HoTen
    so_dien_thoai: SoDienThoai | None


class CapNhatHoiVien(CapNhatCaNhan):
    """Dữ liệu Admin cập nhật thông tin hội viên."""

    trang_thai: TrangThai


class HoSoHoiVien(BaseModel):
    """Dữ liệu hồ sơ hội viên trả về cho người dùng."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(gt=0)
    ho_ten: HoTen
    so_dien_thoai: SoDienThoai | None
    trang_thai: TrangThai


class GoiDangDung(ThongTinDangKy):
    """Dùng lại các trường đăng ký gói của Thịnh, bổ sung tên để hiển thị."""

    ten_goi: str


class DonBaoLuuTomTat(BaseModel):
    id: int
    dang_ky_id: int
    tu_ngay: date
    den_ngay: date
    trang_thai: Literal["cho_duyet", "da_duyet", "tu_choi"]


class GoiHienTai(BaseModel):
    """H06. Gói có thể trống khi hội viên chưa mua hoặc đã hết hạn."""

    goi: GoiDangDung | None
    bao_luu: list[DonBaoLuuTomTat]


class BuoiTap(BaseModel):
    """C01 và C02. Mỗi lượt chỉ hiển thị mã, ngày và giờ."""

    id: int
    ngay: date
    gio: time


class ChuyenCan(BaseModel):
    nam: int
    thang: int
    so_buoi: int = Field(ge=0)
