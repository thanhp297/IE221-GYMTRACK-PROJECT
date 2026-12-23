"""B01–B03. Xét đơn và cộng bù trong cùng một giao dịch."""

import sqlite3
from datetime import date

from app.database.connection import giao_dich
from app.models.bao_luu import BaoLuu
from app.schemas.bao_luu import GuiDon
from app.services import goi_tap_service
from app.utils import thoi_gian
from app.utils.loi import LoiNghiepVu


def gui_don(db: sqlite3.Connection, hoi_vien_id: int, du_lieu: GuiDon) -> dict:
    with giao_dich(db):
        hom_nay = thoi_gian.hom_nay()
        hv = db.execute("SELECT trang_thai FROM hoi_vien WHERE id = ?",
                        (hoi_vien_id,)).fetchone()
        if hv is None:
            raise LoiNghiepVu(404, "KHONG_CO_HO_SO", "Không tìm thấy hồ sơ hội viên.")
        if hv["trang_thai"] != "hoat_dong":
            raise LoiNghiepVu(409, "HOI_VIEN_TAM_KHOA", "Hội viên đang bị tạm khóa.")
        dk = goi_tap_service.lay_dang_ky_con_han(db, hoi_vien_id, hom_nay)
        if dk is None:
            raise LoiNghiepVu(409, "KHONG_CO_GOI_CON_HAN", "Bạn chưa có gói còn hạn.")
        try:
            don = BaoLuu.tao(dk.dang_ky_id, du_lieu.tu_ngay, du_lieu.so_ngay,
                             hom_nay, dk.den_ngay)
        except ValueError as loi:
            raise LoiNghiepVu(422, "SAI_DU_LIEU", str(loi)) from loi

        trung = db.execute(
            """SELECT 1 FROM bao_luu WHERE dang_ky_id = ?
               AND trang_thai IN ('cho_duyet', 'da_duyet')""",
            (don.dang_ky_id,),
        ).fetchone()
        if trung:
            raise LoiNghiepVu(409, "TRUNG_DON", "Gói đã có đơn chờ hoặc đã duyệt.")
        lenh = db.execute(
            "INSERT INTO bao_luu (dang_ky_id, tu_ngay, den_ngay) VALUES (?, ?, ?)",
            (don.dang_ky_id, don.tu_ngay.isoformat(), don.den_ngay.isoformat()),
        )
        return {"id": lenh.lastrowid, "dang_ky_id": don.dang_ky_id,
                "tu_ngay": don.tu_ngay, "den_ngay": don.den_ngay, "trang_thai": "cho_duyet"}


def danh_sach(db: sqlite3.Connection) -> list[dict]:
    cac_dong = db.execute(
        """SELECT b.id, b.dang_ky_id, b.tu_ngay, b.den_ngay, b.trang_thai, d.hoi_vien_id
           FROM bao_luu AS b JOIN dang_ky_goi_tap AS d ON d.id = b.dang_ky_id
           ORDER BY b.id DESC"""
    )
    return [dict(dong) for dong in cac_dong]


def xet_don(db: sqlite3.Connection, ma_don: int, dong_y: bool) -> dict:
    with giao_dich(db):
        dong = db.execute("SELECT * FROM bao_luu WHERE id = ?", (ma_don,)).fetchone()
        if dong is None:
            raise LoiNghiepVu(404, "KHONG_CO_DON", "Không tìm thấy đơn bảo lưu.")
        if dong["trang_thai"] != "cho_duyet":
            raise LoiNghiepVu(409, "DA_XU_LY", "Đơn đã được xử lý.")
        don = BaoLuu(dong["dang_ky_id"], date.fromisoformat(dong["tu_ngay"]),
                     date.fromisoformat(dong["den_ngay"]))
        if dong_y and thoi_gian.hom_nay() >= don.tu_ngay:
            raise LoiNghiepVu(409, "DUYET_MUON", "Đã đến ngày nghỉ, chỉ có thể từ chối.")

        trang_thai = "da_duyet" if dong_y else "tu_choi"
        db.execute("UPDATE bao_luu SET trang_thai = ? WHERE id = ?", (trang_thai, ma_don))
        han_moi = None
        if dong_y:
            # Hàm dùng chung đọc lại hạn mới nhất, bao gồm các lần gia hạn vừa mua.
            try:
                dk = goi_tap_service.cong_ngay_dang_ky(db, don.dang_ky_id, don.so_ngay)
            except OverflowError as loi:
                raise LoiNghiepVu(409, "VUOT_HAN", "Hạn mới vượt giới hạn ngày.") from loi
            han_moi = dk.den_ngay
        return {"id": ma_don, "trang_thai": trang_thai, "han_moi": han_moi}
