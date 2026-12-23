"""Dữ liệu đăng ký và đăng nhập.
Người phụ trách: Dương Gia Thịnh.
"""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

TenDangNhap = Annotated[str, Field(pattern=r"^[A-Za-z0-9_]{3,32}$")]
MatKhau = Annotated[str, Field(min_length=8, max_length=128)]
HoTen = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=80)
]


class DangKyTaiKhoan(BaseModel):
    """T01. Từ chối trường thừa để không ai tự gán vai trò."""

    model_config = ConfigDict(extra="forbid")

    ten_dang_nhap: TenDangNhap
    mat_khau: MatKhau
    ho_ten: HoTen


class TaoAdmin(BaseModel):
    """Dữ liệu nhập từ dòng lệnh khi tạo Admin."""

    ten_dang_nhap: TenDangNhap
    mat_khau: MatKhau


class DangNhap(BaseModel):
    """T02. Sai quy cách cũng chỉ là sai thông tin (401), nên không kiểm tra mẫu."""

    model_config = ConfigDict(extra="forbid")

    ten_dang_nhap: str
    mat_khau: str


class KetQuaDangKy(BaseModel):
    hoi_vien_id: int
    ho_ten: str
    vai_tro: Literal["member"]


class KetQuaDangNhap(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    vai_tro: Literal["admin", "member"]
