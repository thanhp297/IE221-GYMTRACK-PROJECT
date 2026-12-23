"""API tài khoản (T01–T02) và các dependency phân quyền dùng chung.
Người phụ trách: Dương Gia Thịnh.

Router khác khai báo tham số kiểu `Admin` hoặc `Member` để yêu cầu quyền:

    @router.get("/api/toi")
    def xem_ho_so(ket_noi: KetNoi, member: Member):
        ...  # member.hoi_vien_id lấy từ token
"""

import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.database.connection import lay_ket_noi
from app.models.tai_khoan import MEMBER, DanhTinh
from app.schemas.tai_khoan import (
    DangKyTaiKhoan,
    DangNhap,
    KetQuaDangKy,
    KetQuaDangNhap,
)
from app.services import auth_service

router = APIRouter(prefix="/api", tags=["Tài khoản"])

KetNoi = Annotated[sqlite3.Connection, Depends(lay_ket_noi)]

# auto_error=False để tự trả 401 theo định dạng lỗi chung của nhóm.
_bearer = HTTPBearer(auto_error=False)


def lay_danh_tinh(
    ket_noi: KetNoi,
    thong_tin: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> DanhTinh:
    return auth_service.xac_minh_phien(
        ket_noi, thong_tin.credentials if thong_tin else None
    )


def yeu_cau_admin(danh_tinh: Annotated[DanhTinh, Depends(lay_danh_tinh)]) -> DanhTinh:
    auth_service.kiem_tra_admin(danh_tinh)
    return danh_tinh


def yeu_cau_member(danh_tinh: Annotated[DanhTinh, Depends(lay_danh_tinh)]) -> DanhTinh:
    auth_service.kiem_tra_member(danh_tinh)
    return danh_tinh


Admin = Annotated[DanhTinh, Depends(yeu_cau_admin)]
Member = Annotated[DanhTinh, Depends(yeu_cau_member)]


@router.post("/dang-ky", status_code=201, summary="T01 · Đăng ký tài khoản")
def dang_ky(du_lieu: DangKyTaiKhoan, ket_noi: KetNoi) -> KetQuaDangKy:
    hoi_vien_id = auth_service.dang_ky(
        ket_noi, du_lieu.ten_dang_nhap, du_lieu.mat_khau, du_lieu.ho_ten
    )
    return KetQuaDangKy(hoi_vien_id=hoi_vien_id, ho_ten=du_lieu.ho_ten, vai_tro=MEMBER)


@router.post("/dang-nhap", summary="T02 · Đăng nhập")
def dang_nhap(du_lieu: DangNhap, ket_noi: KetNoi) -> KetQuaDangNhap:
    token, vai_tro = auth_service.dang_nhap(
        ket_noi, du_lieu.ten_dang_nhap, du_lieu.mat_khau
    )
    return KetQuaDangNhap(access_token=token, vai_tro=vai_tro)
