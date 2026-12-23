"""API gói tập và thu tiền tại quầy (G01–G05, D01–D03).
Người phụ trách: Dương Gia Thịnh.
"""

from typing import Annotated

from fastapi import APIRouter, Path

from app.models.dang_ky_goi_tap import DangKyGoiTap
from app.models.thanh_toan import ThanhToan
from app.routers.auth import Admin, KetNoi
from app.schemas.goi_tap import (
    SO_NGUYEN_TOI_DA,
    DangKyGoi,
    DuLieuGoiTap,
    GiaHanGoi,
    KetQuaThuTien,
    KetQuaXoaGoi,
    MaPhieu,
    ThongTinDangKy,
    ThongTinGoiTap,
    ThongTinPhieu,
)
from app.services import goi_tap_service

router = APIRouter(prefix="/api")

IdTrenUrl = Annotated[int, Path(gt=0, le=SO_NGUYEN_TOI_DA)]

DANH_MUC = ["Gói tập"]
THU_TIEN = ["Đăng ký và thanh toán"]


@router.get("/goi-tap", tags=DANH_MUC, summary="G01 · Xem danh mục gói tập")
def danh_sach_goi(ket_noi: KetNoi) -> list[ThongTinGoiTap]:
    return [
        ThongTinGoiTap.model_validate(goi) for goi in goi_tap_service.danh_sach_goi(ket_noi)
    ]


@router.get("/goi-tap/{id}", tags=DANH_MUC, summary="G02 · Xem một gói tập")
def xem_goi(id: IdTrenUrl, ket_noi: KetNoi) -> ThongTinGoiTap:
    return ThongTinGoiTap.model_validate(goi_tap_service.lay_goi(ket_noi, id))


@router.post("/goi-tap", status_code=201, tags=DANH_MUC, summary="G03 · Thêm gói tập")
def them_goi(du_lieu: DuLieuGoiTap, ket_noi: KetNoi, _: Admin) -> ThongTinGoiTap:
    goi = goi_tap_service.them_goi(
        ket_noi, du_lieu.ten_goi, du_lieu.so_ngay, du_lieu.gia_vnd
    )
    return ThongTinGoiTap.model_validate(goi)


@router.put("/goi-tap/{id}", tags=DANH_MUC, summary="G04 · Cập nhật gói tập")
def sua_goi(
    id: IdTrenUrl, du_lieu: DuLieuGoiTap, ket_noi: KetNoi, _: Admin
) -> ThongTinGoiTap:
    goi = goi_tap_service.sua_goi(
        ket_noi, id, du_lieu.ten_goi, du_lieu.so_ngay, du_lieu.gia_vnd
    )
    return ThongTinGoiTap.model_validate(goi)


@router.delete("/goi-tap/{id}", tags=DANH_MUC, summary="G05 · Xóa gói chưa bán")
def xoa_goi(id: IdTrenUrl, ket_noi: KetNoi, _: Admin) -> KetQuaXoaGoi:
    goi_tap_service.xoa_goi(ket_noi, id)
    return KetQuaXoaGoi(goi_tap_id=id)


def _ket_qua_thu_tien(dang_ky: DangKyGoiTap, phieu: ThanhToan) -> KetQuaThuTien:
    return KetQuaThuTien(
        dang_ky=ThongTinDangKy.model_validate(dang_ky),
        thanh_toan=ThongTinPhieu.model_validate(phieu),
    )


@router.post(
    "/dang-ky-goi", status_code=201, tags=THU_TIEN, summary="D01 · Đăng ký gói và thu tiền"
)
def ban_goi(du_lieu: DangKyGoi, ket_noi: KetNoi, _: Admin) -> KetQuaThuTien:
    return _ket_qua_thu_tien(
        *goi_tap_service.ban_goi(
            ket_noi,
            du_lieu.hoi_vien_id,
            du_lieu.goi_tap_id,
            du_lieu.ma_phieu,
            du_lieu.so_tien_vnd,
        )
    )


@router.post(
    "/dang-ky-goi/{id}/gia-han",
    status_code=201,
    tags=THU_TIEN,
    summary="D02 · Gia hạn và thu tiền",
)
def gia_han(id: IdTrenUrl, du_lieu: GiaHanGoi, ket_noi: KetNoi, _: Admin) -> KetQuaThuTien:
    return _ket_qua_thu_tien(
        *goi_tap_service.gia_han(ket_noi, id, du_lieu.ma_phieu, du_lieu.so_tien_vnd)
    )


@router.get("/thanh-toan/{ma_phieu}", tags=THU_TIEN, summary="D03 · Tra cứu phiếu thu")
def xem_phieu(ma_phieu: MaPhieu, ket_noi: KetNoi, _: Admin) -> ThongTinPhieu:
    return ThongTinPhieu.model_validate(goi_tap_service.lay_phieu(ket_noi, ma_phieu))
