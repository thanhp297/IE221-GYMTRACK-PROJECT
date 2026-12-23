"""C01–C02. Chỉ nhận mã hội viên từ phiên đã xác thực."""

import sqlite3

from app.database.connection import giao_dich
from app.models.check_in import CheckIn
from app.services.goi_tap_service import lay_dang_ky_con_han
from app.utils import thoi_gian
from app.utils.loi import LoiNghiepVu


def ghi_nhan(db: sqlite3.Connection, hoi_vien_id: int) -> dict:
    with giao_dich(db):
        buoi = CheckIn.tu_thoi_diem(hoi_vien_id, thoi_gian.bay_gio())
        ngay = buoi.ngay.isoformat()
        gio = buoi.gio.isoformat()
        hv = db.execute("SELECT trang_thai FROM hoi_vien WHERE id = ?",
                        (hoi_vien_id,)).fetchone()
        if hv is None:
            raise LoiNghiepVu(404, "KHONG_CO_HO_SO", "Không tìm thấy hồ sơ hội viên.")
        if hv["trang_thai"] != "hoat_dong":
            raise LoiNghiepVu(409, "HOI_VIEN_TAM_KHOA", "Hội viên đang bị tạm khóa.")
        dk = lay_dang_ky_con_han(db, hoi_vien_id, buoi.ngay)
        if dk is None:
            raise LoiNghiepVu(409, "KHONG_CO_GOI_CON_HAN", "Bạn chưa có gói còn hạn.")
        dang_nghi = db.execute(
            """SELECT 1 FROM bao_luu
               WHERE dang_ky_id = ? AND trang_thai = 'da_duyet'
               AND ? BETWEEN tu_ngay AND den_ngay""",
            (dk.dang_ky_id, ngay),
        ).fetchone()
        if dang_nghi:
            raise LoiNghiepVu(409, "DANG_BAO_LUU", "Hôm nay thuộc kỳ nghỉ đã duyệt.")

        # Chỉ xử lý xung đột của cặp hội viên và ngày. Không nuốt lỗi SQL khác.
        lenh = db.execute(
            """INSERT INTO check_in (hoi_vien_id, ngay, gio) VALUES (?, ?, ?)
               ON CONFLICT(hoi_vien_id, ngay) DO NOTHING""",
            (hoi_vien_id, ngay, gio),
        )
        if lenh.rowcount == 0:
            raise LoiNghiepVu(409, "TRUNG_LUOT", "Bạn đã check-in hôm nay.")
        return {"id": lenh.lastrowid, "ngay": ngay, "gio": gio}


def lich_su(db: sqlite3.Connection, hoi_vien_id: int) -> list[dict]:
    cac_dong = db.execute(
        """SELECT id, ngay, gio FROM check_in
           WHERE hoi_vien_id = ? ORDER BY ngay DESC, gio DESC, id DESC""",
        (hoi_vien_id,),
    )
    return [dict(dong) for dong in cac_dong]
