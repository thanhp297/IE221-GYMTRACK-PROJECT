"""Bài 3 · Xử lý hồ sơ hội viên và gói hiện tại (H01–H06)."""

import sqlite3
from datetime import date, datetime, timedelta, timezone

from app.models.hoi_vien import HoiVien
from app.schemas.hoi_vien import CapNhatCaNhan, CapNhatHoiVien, HoSoHoiVien


class KhongTimThayHoiVien(LookupError):
    """Router có thể chuyển lỗi này thành HTTP 404."""


class SaiQuyen(PermissionError):
    """Router có thể chuyển lỗi này thành HTTP 403."""


class HoiVienService:
    """Tạo một đối tượng cho mỗi yêu cầu sau khi xác thực.

    Router lấy vai trò và mã tài khoản từ phiên đã xác thực của Thịnh.
    Không lấy hai giá trị này từ dữ liệu người dùng gửi lên.
    """

    def __init__(self, db: sqlite3.Connection, vai_tro: str, tai_khoan_id: int):
        self.db = db
        self.vai_tro = vai_tro
        self.tai_khoan_id = tai_khoan_id

    def _kiem_tra_quyen(self, quyen_can: str) -> None:
        if self.vai_tro != quyen_can:
            raise SaiQuyen("Bạn không có quyền thực hiện thao tác này.")

    def _truy_van(self, sql: str, tham_so: tuple = ()) -> sqlite3.Cursor:
        # Chỉ thay đổi cách đọc dòng trên con trỏ này.
        con_tro = self.db.cursor()
        con_tro.row_factory = sqlite3.Row
        return con_tro.execute(sql, tham_so)

    @staticmethod
    def _doc_hoi_vien(dong: sqlite3.Row | None) -> HoiVien:
        if dong is None:
            raise KhongTimThayHoiVien("Không tìm thấy hồ sơ hội viên.")
        return HoiVien(**dict(dong))

    def _tim_theo_id(self, hoi_vien_id: int) -> HoiVien:
        dong = self._truy_van(
            """SELECT id, tai_khoan_id, ho_ten, so_dien_thoai, trang_thai
               FROM hoi_vien WHERE id = ?""",
            (hoi_vien_id,),
        ).fetchone()
        return self._doc_hoi_vien(dong)

    def _tim_ca_nhan(self) -> HoiVien:
        # H04–H06 luôn dùng tài khoản từ phiên, không cho chọn người khác.
        self._kiem_tra_quyen("member")
        dong = self._truy_van(
            """SELECT id, tai_khoan_id, ho_ten, so_dien_thoai, trang_thai
               FROM hoi_vien WHERE tai_khoan_id = ?""",
            (self.tai_khoan_id,),
        ).fetchone()
        return self._doc_hoi_vien(dong)

    def danh_sach(self) -> list[HoSoHoiVien]:
        """H01. Admin xem tất cả hội viên, kể cả người bị tạm khóa."""
        self._kiem_tra_quyen("admin")
        cac_dong = self._truy_van(
            """SELECT id, tai_khoan_id, ho_ten, so_dien_thoai, trang_thai
               FROM hoi_vien ORDER BY id ASC"""
        ).fetchall()

        ket_qua = []
        for dong in cac_dong:
            hoi_vien = self._doc_hoi_vien(dong)
            ket_qua.append(HoSoHoiVien.model_validate(hoi_vien))
        return ket_qua

    def chi_tiet(self, hoi_vien_id: int) -> HoSoHoiVien:
        """H02. Admin xem hồ sơ theo mã hội viên."""
        self._kiem_tra_quyen("admin")
        return HoSoHoiVien.model_validate(self._tim_theo_id(hoi_vien_id))

    def cap_nhat(self, hoi_vien_id: int, du_lieu: CapNhatHoiVien) -> HoSoHoiVien:
        """H03. Admin sửa ba trường, giữ nguyên tài khoản và lịch sử."""
        self._kiem_tra_quyen("admin")
        with self.db:
            hoi_vien = self._tim_theo_id(hoi_vien_id)
            if du_lieu.trang_thai == "tam_khoa":
                hoi_vien.tam_khoa()
            else:
                hoi_vien.mo_khoa()

            self._truy_van(
                """UPDATE hoi_vien
                   SET ho_ten = ?, so_dien_thoai = ?, trang_thai = ?
                   WHERE id = ?""",
                (du_lieu.ho_ten, du_lieu.so_dien_thoai,
                 hoi_vien.trang_thai, hoi_vien_id),
            )
            return self.chi_tiet(hoi_vien_id)

    def xem_ca_nhan(self) -> HoSoHoiVien:
        """H04. Member xem hồ sơ của chính mình."""
        return HoSoHoiVien.model_validate(self._tim_ca_nhan())

    def sua_ca_nhan(self, du_lieu: CapNhatCaNhan) -> HoSoHoiVien:
        """H05. Không ghi vào cột trạng thái, kể cả khi hội viên bị khóa."""
        self._kiem_tra_quyen("member")
        with self.db:
            self._truy_van(
                """UPDATE hoi_vien SET ho_ten = ?, so_dien_thoai = ?
                   WHERE tai_khoan_id = ?""",
                (du_lieu.ho_ten, du_lieu.so_dien_thoai, self.tai_khoan_id),
            )
            return self.xem_ca_nhan()

    def goi_hien_tai(self, *, hom_nay: date | None = None) -> dict:
        """H06. Router gọi không truyền ngày. Tham số ngày chỉ dùng để test."""
        hoi_vien = self._tim_ca_nhan()
        if hom_nay is None:
            gio_viet_nam = timezone(timedelta(hours=7))
            hom_nay = datetime.now(gio_viet_nam).date()

        # Ngày được lưu theo YYYY-MM-DD. BETWEEN tính cả hai ngày biên.
        goi = self._truy_van(
            """SELECT dk.id AS dang_ky_id, dk.hoi_vien_id, dk.goi_tap_id,
                      dk.tu_ngay, dk.den_ngay, g.ten_goi
               FROM dang_ky_goi_tap AS dk
               JOIN goi_tap AS g ON g.id = dk.goi_tap_id
               WHERE dk.hoi_vien_id = ? AND ? BETWEEN dk.tu_ngay AND dk.den_ngay
               ORDER BY dk.tu_ngay DESC, dk.id DESC LIMIT 1""",
            (hoi_vien.id, hom_nay.isoformat()),
        ).fetchone()

        if goi is None:
            return {"goi": None, "bao_luu": []}

        cac_don = self._truy_van(
            """SELECT id, dang_ky_id, tu_ngay, den_ngay, trang_thai
               FROM bao_luu WHERE dang_ky_id = ? ORDER BY id""",
            (goi["dang_ky_id"],),
        ).fetchall()
        return {"goi": dict(goi), "bao_luu": [dict(don) for don in cac_don]}
