"""Dữ liệu hồ sơ hội viên.
Người phụ trách: Phan Đắc Thành.
"""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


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