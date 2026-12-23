"""Khoảng nghỉ tính cả ngày đầu và ngày cuối."""

from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class BaoLuu:
    dang_ky_id: int
    tu_ngay: date
    den_ngay: date

    @property
    def so_ngay(self) -> int:
        return (self.den_ngay - self.tu_ngay).days + 1

    @classmethod
    def tao(cls, dang_ky_id: int, tu_ngay: date, so_ngay: int,
            hom_nay: date, han_goi: date) -> "BaoLuu":
        if not 1 <= so_ngay <= 14:
            raise ValueError("Số ngày bảo lưu phải từ 1 đến 14.")
        if tu_ngay <= hom_nay:
            raise ValueError("Chỉ có thể nghỉ từ ngày mai trở đi.")
        if (han_goi - tu_ngay).days < so_ngay - 1:
            raise ValueError("Kỳ nghỉ phải nằm trong thời hạn gói.")
        return cls(dang_ky_id, tu_ngay, tu_ngay + timedelta(days=so_ngay - 1))
