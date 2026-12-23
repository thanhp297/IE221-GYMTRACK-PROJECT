"""Dữ liệu của một lần vào tập, tính theo giờ Việt Nam."""

from dataclasses import dataclass
from datetime import date, datetime, time


@dataclass(frozen=True)
class CheckIn:
    hoi_vien_id: int
    ngay: date
    gio: time

    @classmethod
    def tu_thoi_diem(cls, hoi_vien_id: int, luc: datetime) -> "CheckIn":
        # Lấy ngày và giờ từ cùng một lần đọc đồng hồ.
        return cls(hoi_vien_id, luc.date(), luc.time().replace(microsecond=0))
