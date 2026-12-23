"""Lượt vào tập và lịch sử cá nhân."""

from fastapi import APIRouter, Depends, Request

from app.routers.auth import KetNoi, Member
from app.schemas.hoi_vien import BuoiTap
from app.services import check_in_service
from app.utils.loi import LoiNghiepVu

router = APIRouter(prefix="/api/check-in", tags=["Check-in"])


async def khong_nhan_du_lieu(request: Request) -> None:
    # FastAPI có thể bỏ qua nội dung khi endpoint không khai báo body.
    if request.query_params or await request.body():
        raise LoiNghiepVu(422, "SAI_DU_LIEU", "Check-in không nhận dữ liệu gửi kèm.")


@router.post("", status_code=201, summary="C01 · Ghi nhận buổi tập")
def ghi_nhan(ket_noi: KetNoi, member: Member, _: None = Depends(khong_nhan_du_lieu)) -> BuoiTap:
    return BuoiTap.model_validate(check_in_service.ghi_nhan(ket_noi, member.hoi_vien_id))


@router.get("", summary="C02 · Lịch sử tập của tôi")
def lich_su(ket_noi: KetNoi, member: Member) -> list[BuoiTap]:
    return [BuoiTap.model_validate(dong)
            for dong in check_in_service.lich_su(ket_noi, member.hoi_vien_id)]
