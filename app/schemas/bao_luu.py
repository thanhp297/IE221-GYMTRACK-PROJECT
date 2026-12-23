"""Hợp đồng dữ liệu B01–B03."""

import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator

from app.schemas.hoi_vien import DonBaoLuuTomTat


class GuiDon(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tu_ngay: date
    so_ngay: int = Field(strict=True, ge=1, le=14)

    @field_validator("tu_ngay", mode="before")
    @classmethod
    def dung_dinh_dang(cls, gia_tri: object) -> str:
        if not isinstance(gia_tri, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", gia_tri):
            raise ValueError("Ngày phải có dạng YYYY-MM-DD.")
        return gia_tri


class DonQuanTri(DonBaoLuuTomTat):
    hoi_vien_id: int


class XetDon(BaseModel):
    model_config = ConfigDict(extra="forbid")
    dong_y: StrictBool


class KetQuaXetDon(BaseModel):
    id: int
    trang_thai: Literal["da_duyet", "tu_choi"]
    han_moi: date | None
