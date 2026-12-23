"""Dữ liệu gói tập, phiếu thu và báo cáo quản trị.
Người phụ trách: Dương Gia Thịnh.
"""

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.models.goi_tap import SO_NGAY_TOI_DA

# Số nguyên lớn nhất SQLite lưu được. Vượt mức này phải là 422, không phải 500.
SO_NGUYEN_TOI_DA = 2**63 - 1

# strict=True từ chối "30", 30.0 và true thay vì tự đổi thành số nguyên.
MaSo = Annotated[int, Field(strict=True, gt=0, le=SO_NGUYEN_TOI_DA)]
# Chặn trên 1.000 tỷ để tổng doanh thu không tràn số nguyên của SQLite.
TienVND = Annotated[int, Field(strict=True, gt=0, le=1_000_000_000_000)]
MaPhieu = Annotated[str, Field(pattern=r"^[A-Z0-9-]{3,32}$")]
TenGoi = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=80)
]


class DuLieuGoiTap(BaseModel):
    """G03 và G04 cùng nhận đủ ba trường."""

    model_config = ConfigDict(extra="forbid")

    ten_goi: TenGoi
    so_ngay: Annotated[int, Field(strict=True, ge=1, le=SO_NGAY_TOI_DA)]
    gia_vnd: TienVND


class ThongTinGoiTap(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ten_goi: str
    so_ngay: int
    gia_vnd: int


class KetQuaXoaGoi(BaseModel):
    goi_tap_id: int
    da_xoa: Literal[True] = True


class GiaHanGoi(BaseModel):
    """D02."""

    model_config = ConfigDict(extra="forbid")

    ma_phieu: MaPhieu
    so_tien_vnd: TienVND


class DangKyGoi(GiaHanGoi):
    """D01, thêm người mua và gói được chọn."""

    hoi_vien_id: MaSo
    goi_tap_id: MaSo


class ThongTinDangKy(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    dang_ky_id: int
    hoi_vien_id: int
    goi_tap_id: int
    tu_ngay: date
    den_ngay: date


class ThongTinPhieu(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ma_phieu: str
    dang_ky_id: int
    loai: Literal["dang_ky", "gia_han"]
    so_tien_vnd: int
    ngay_thu: date


class KetQuaThuTien(BaseModel):
    dang_ky: ThongTinDangKy
    thanh_toan: ThongTinPhieu


class DoanhThu(BaseModel):
    nam: int
    thang: int
    so_phieu: int
    doanh_thu_vnd: int


class SapHetHan(BaseModel):
    hoi_vien_id: int
    ho_ten: str
    dang_ky_id: int
    den_ngay: date
    con_lai: int
