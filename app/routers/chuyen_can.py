"""Chuyên cần theo tháng của người đang đăng nhập."""

from typing import Annotated

from fastapi import APIRouter, Query

from app.routers.auth import KetNoi, Member
from app.schemas.hoi_vien import ChuyenCan
from app.services import chuyen_can_service

router = APIRouter(prefix="/api/thong-ke", tags=["Chuyên cần"])


@router.get("/chuyen-can", summary="CC01 · Số buổi tập của tôi theo tháng")
def chuyen_can(
    nam: Annotated[int, Query(ge=1, le=9999)],
    thang: Annotated[int, Query(ge=1, le=12)],
    ket_noi: KetNoi,
    member: Member,
) -> ChuyenCan:
    ket_qua = chuyen_can_service.thong_ke(ket_noi, member.hoi_vien_id, nam, thang)
    return ChuyenCan.model_validate(ket_qua)
