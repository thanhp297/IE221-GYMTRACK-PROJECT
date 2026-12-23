"""API doanh thu và gói sắp hết hạn (K01–K02).
Người phụ trách: Dương Gia Thịnh.
"""

from typing import Annotated

from fastapi import APIRouter, Query

from app.routers.auth import Admin, KetNoi
from app.schemas.goi_tap import DoanhThu, SapHetHan
from app.services import thong_ke_service

router = APIRouter(prefix="/api/thong-ke", tags=["Báo cáo quản trị"])


@router.get("/doanh-thu", summary="K01 · Doanh thu theo tháng")
def doanh_thu(
    nam: Annotated[int, Query(ge=1, le=9999)],
    thang: Annotated[int, Query(ge=1, le=12)],
    ket_noi: KetNoi,
    _: Admin,
) -> DoanhThu:
    so_phieu, tong = thong_ke_service.doanh_thu(ket_noi, nam, thang)
    return DoanhThu(nam=nam, thang=thang, so_phieu=so_phieu, doanh_thu_vnd=tong)


@router.get("/sap-het-han", summary="K02 · Hội viên sắp hết hạn")
def sap_het_han(
    so_ngay: Annotated[int, Query(ge=0, le=30)], ket_noi: KetNoi, _: Admin
) -> list[SapHetHan]:
    return [SapHetHan(**dong) for dong in thong_ke_service.sap_het_han(ket_noi, so_ngay)]
