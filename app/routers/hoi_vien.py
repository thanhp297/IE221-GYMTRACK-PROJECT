"""H01–H06. Nhận yêu cầu HTTP và gọi dịch vụ hội viên."""

from typing import Annotated

from fastapi import APIRouter, Path

from app.routers.auth import Admin, KetNoi, Member
from app.schemas.goi_tap import SO_NGUYEN_TOI_DA
from app.schemas.hoi_vien import (
    CapNhatCaNhan, CapNhatHoiVien, GoiHienTai, HoSoHoiVien,
)
from app.services.hoi_vien_service import HoiVienService

router = APIRouter(prefix="/api", tags=["Hội viên"])
MaHoiVien = Annotated[int, Path(gt=0, le=SO_NGUYEN_TOI_DA)]


@router.get("/hoi-vien", summary="H01 · Danh sách hội viên")
def danh_sach(ket_noi: KetNoi, admin: Admin) -> list[HoSoHoiVien]:
    dich_vu = HoiVienService(ket_noi, admin.vai_tro, admin.tai_khoan_id)
    return dich_vu.danh_sach()


@router.get("/hoi-vien/{id}", summary="H02 · Xem một hội viên")
def chi_tiet(id: MaHoiVien, ket_noi: KetNoi, admin: Admin) -> HoSoHoiVien:
    dich_vu = HoiVienService(ket_noi, admin.vai_tro, admin.tai_khoan_id)
    return dich_vu.chi_tiet(id)


@router.put("/hoi-vien/{id}", summary="H03 · Sửa hồ sơ và trạng thái")
def cap_nhat(
    id: MaHoiVien, du_lieu: CapNhatHoiVien, ket_noi: KetNoi, admin: Admin
) -> HoSoHoiVien:
    dich_vu = HoiVienService(ket_noi, admin.vai_tro, admin.tai_khoan_id)
    return dich_vu.cap_nhat(id, du_lieu)


# Từ H04, không nhận mã tài khoản hay mã hội viên từ người dùng.
@router.get("/toi", summary="H04 · Xem hồ sơ của tôi")
def xem_ca_nhan(ket_noi: KetNoi, member: Member) -> HoSoHoiVien:
    dich_vu = HoiVienService(ket_noi, member.vai_tro, member.tai_khoan_id)
    return dich_vu.xem_ca_nhan()


@router.put("/toi", summary="H05 · Sửa hồ sơ của tôi")
def sua_ca_nhan(
    du_lieu: CapNhatCaNhan, ket_noi: KetNoi, member: Member
) -> HoSoHoiVien:
    dich_vu = HoiVienService(ket_noi, member.vai_tro, member.tai_khoan_id)
    return dich_vu.sua_ca_nhan(du_lieu)


@router.get("/toi/goi-tap", summary="H06 · Gói hiện tại và đơn bảo lưu")
def goi_hien_tai(ket_noi: KetNoi, member: Member) -> GoiHienTai:
    dich_vu = HoiVienService(ket_noi, member.vai_tro, member.tai_khoan_id)
    return GoiHienTai.model_validate(dich_vu.goi_hien_tai())
