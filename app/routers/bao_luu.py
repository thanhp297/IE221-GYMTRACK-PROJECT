"""Member gửi đơn, Admin xem và xét đơn."""

from typing import Annotated

from fastapi import APIRouter, Path

from app.routers.auth import Admin, KetNoi, Member
from app.schemas.bao_luu import DonQuanTri, GuiDon, KetQuaXetDon, XetDon
from app.schemas.goi_tap import SO_NGUYEN_TOI_DA
from app.schemas.hoi_vien import DonBaoLuuTomTat
from app.services import bao_luu_service

router = APIRouter(prefix="/api/bao-luu", tags=["Bảo lưu"])


@router.post("", status_code=201, summary="B01 · Gửi đơn bảo lưu")
def gui_don(du_lieu: GuiDon, ket_noi: KetNoi, member: Member) -> DonBaoLuuTomTat:
    don = bao_luu_service.gui_don(ket_noi, member.hoi_vien_id, du_lieu)
    return DonBaoLuuTomTat.model_validate(don)


@router.get("", summary="B02 · Danh sách đơn bảo lưu")
def danh_sach(ket_noi: KetNoi, _: Admin) -> list[DonQuanTri]:
    return [DonQuanTri.model_validate(don) for don in bao_luu_service.danh_sach(ket_noi)]


@router.put("/{id}", summary="B03 · Duyệt hoặc từ chối đơn")
def xet_don(id: Annotated[int, Path(gt=0, le=SO_NGUYEN_TOI_DA)],
            du_lieu: XetDon, ket_noi: KetNoi, _: Admin) -> KetQuaXetDon:
    ket_qua = bao_luu_service.xet_don(ket_noi, id, du_lieu.dong_y)
    return KetQuaXetDon.model_validate(ket_qua)
