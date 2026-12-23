"""Nghiệp vụ gói tập và thu tiền tại quầy (G01–G05, D01–D03).
Người phụ trách: Dương Gia Thịnh.

Hai hàm dành cho phần của Thành:
- `lay_dang_ky_con_han` cho H06, C01 và B01.
- `cong_ngay_dang_ky` cho B03, gọi bên trong `giao_dich` đang xét đơn.
"""

import sqlite3
from datetime import date

from app.database.connection import giao_dich
from app.models.dang_ky_goi_tap import DangKyGoiTap
from app.models.goi_tap import GoiTap
from app.models.thanh_toan import LOAI_DANG_KY, LOAI_GIA_HAN, ThanhToan
from app.utils import thoi_gian
from app.utils.loi import LoiNghiepVu


# --- Danh mục gói (G01–G05) ---


def danh_sach_goi(ket_noi: sqlite3.Connection) -> list[GoiTap]:
    """G01."""
    return [GoiTap.tu_dong(d) for d in ket_noi.execute("SELECT * FROM goi_tap ORDER BY id")]


def lay_goi(ket_noi: sqlite3.Connection, goi_tap_id: int) -> GoiTap:
    """G02."""
    dong = ket_noi.execute("SELECT * FROM goi_tap WHERE id = ?", (goi_tap_id,)).fetchone()
    if dong is None:
        raise LoiNghiepVu(404, "KHONG_CO_GOI", "Không tìm thấy gói tập.")
    return GoiTap.tu_dong(dong)


def _kiem_tra_ten_goi(
    ket_noi: sqlite3.Connection, ten_goi: str, bo_qua_id: int | None = None
) -> None:
    dong = ket_noi.execute("SELECT id FROM goi_tap WHERE ten_goi = ?", (ten_goi,)).fetchone()
    if dong is not None and dong["id"] != bo_qua_id:
        raise LoiNghiepVu(409, "TRUNG_TEN_GOI", "Tên gói đã tồn tại.")


def them_goi(
    ket_noi: sqlite3.Connection, ten_goi: str, so_ngay: int, gia_vnd: int
) -> GoiTap:
    """G03."""
    with giao_dich(ket_noi):
        _kiem_tra_ten_goi(ket_noi, ten_goi)
        goi_id = ket_noi.execute(
            "INSERT INTO goi_tap (ten_goi, so_ngay, gia_vnd) VALUES (?, ?, ?)",
            (ten_goi, so_ngay, gia_vnd),
        ).lastrowid
    return GoiTap(goi_id, ten_goi, so_ngay, gia_vnd)


def sua_goi(
    ket_noi: sqlite3.Connection, goi_tap_id: int, ten_goi: str, so_ngay: int, gia_vnd: int
) -> GoiTap:
    """G04. Không đụng tới phiếu và hạn đã ghi."""
    with giao_dich(ket_noi):
        lay_goi(ket_noi, goi_tap_id)
        _kiem_tra_ten_goi(ket_noi, ten_goi, bo_qua_id=goi_tap_id)
        ket_noi.execute(
            "UPDATE goi_tap SET ten_goi = ?, so_ngay = ?, gia_vnd = ? WHERE id = ?",
            (ten_goi, so_ngay, gia_vnd, goi_tap_id),
        )
    return GoiTap(goi_tap_id, ten_goi, so_ngay, gia_vnd)


def xoa_goi(ket_noi: sqlite3.Connection, goi_tap_id: int) -> None:
    """G05. Gói từng bán thì giữ lại, kể cả khi mọi đăng ký đã hết hạn."""
    with giao_dich(ket_noi):
        lay_goi(ket_noi, goi_tap_id)
        if ket_noi.execute(
            "SELECT 1 FROM dang_ky_goi_tap WHERE goi_tap_id = ? LIMIT 1", (goi_tap_id,)
        ).fetchone():
            raise LoiNghiepVu(409, "GOI_DA_BAN", "Gói đã có đăng ký nên không thể xóa.")
        ket_noi.execute("DELETE FROM goi_tap WHERE id = ?", (goi_tap_id,))


# --- Thời hạn đăng ký, dùng chung với phần hội viên ---


def lay_dang_ky(ket_noi: sqlite3.Connection, dang_ky_id: int) -> DangKyGoiTap:
    dong = ket_noi.execute(
        "SELECT * FROM dang_ky_goi_tap WHERE id = ?", (dang_ky_id,)
    ).fetchone()
    if dong is None:
        raise LoiNghiepVu(404, "KHONG_CO_DANG_KY", "Không tìm thấy đăng ký gói.")
    return DangKyGoiTap.tu_dong(dong)


def lay_dang_ky_con_han(
    ket_noi: sqlite3.Connection, hoi_vien_id: int, ngay: date | None = None
) -> DangKyGoiTap | None:
    """Đăng ký còn hiệu lực của hội viên, mặc định xét hôm nay. None nếu không có."""
    ngay = ngay or thoi_gian.hom_nay()
    dong = ket_noi.execute(
        "SELECT * FROM dang_ky_goi_tap"
        " WHERE hoi_vien_id = ? AND ? BETWEEN tu_ngay AND den_ngay",
        (hoi_vien_id, ngay.isoformat()),
    ).fetchone()
    return DangKyGoiTap.tu_dong(dong) if dong else None


def cong_ngay_dang_ky(
    ket_noi: sqlite3.Connection, dang_ky_id: int, so_ngay: int
) -> DangKyGoiTap:
    """Cộng ngày vào hạn đang lưu và trả về đăng ký với hạn mới.

    Hàm đọc lại hạn ngay trong giao dịch, nên gia hạn và bù ngày bảo lưu
    không ghi đè lên nhau. Người gọi phải mở `giao_dich` trước.
    """
    if not ket_noi.in_transaction:
        raise RuntimeError("cong_ngay_dang_ky phải chạy bên trong giao_dich.")
    dang_ky = lay_dang_ky(ket_noi, dang_ky_id)
    dang_ky.cong_ngay(so_ngay)
    ket_noi.execute(
        "UPDATE dang_ky_goi_tap SET den_ngay = ? WHERE id = ?",
        (dang_ky.den_ngay.isoformat(), dang_ky_id),
    )
    return dang_ky


# --- Thu tiền tại quầy (D01–D03) ---


def _kiem_tra_hoi_vien(ket_noi: sqlite3.Connection, hoi_vien_id: int) -> None:
    dong = ket_noi.execute(
        "SELECT trang_thai FROM hoi_vien WHERE id = ?", (hoi_vien_id,)
    ).fetchone()
    if dong is None:
        raise LoiNghiepVu(404, "KHONG_CO_HOI_VIEN", "Không tìm thấy hội viên.")
    if dong["trang_thai"] != "hoat_dong":
        raise LoiNghiepVu(409, "HOI_VIEN_TAM_KHOA", "Hội viên đang bị tạm khóa.")


def _kiem_tra_ma_phieu(ket_noi: sqlite3.Connection, ma_phieu: str) -> None:
    if ket_noi.execute(
        "SELECT 1 FROM thanh_toan WHERE ma_phieu = ?", (ma_phieu,)
    ).fetchone():
        raise LoiNghiepVu(409, "TRUNG_PHIEU", "Mã phiếu đã được ghi nhận.")


def _kiem_tra_so_tien(goi: GoiTap, so_tien_vnd: int) -> None:
    if not goi.dung_gia(so_tien_vnd):
        raise LoiNghiepVu(409, "SAI_SO_TIEN", "Số tiền không khớp giá hiện hành của gói.")


def _ghi_phieu(ket_noi: sqlite3.Connection, phieu: ThanhToan) -> None:
    ket_noi.execute(
        "INSERT INTO thanh_toan (ma_phieu, dang_ky_id, loai, so_tien_vnd, ngay_thu)"
        " VALUES (?, ?, ?, ?, ?)",
        (
            phieu.ma_phieu,
            phieu.dang_ky_id,
            phieu.loai,
            phieu.so_tien_vnd,
            phieu.ngay_thu.isoformat(),
        ),
    )


def ban_goi(
    ket_noi: sqlite3.Connection,
    hoi_vien_id: int,
    goi_tap_id: int,
    ma_phieu: str,
    so_tien_vnd: int,
) -> tuple[DangKyGoiTap, ThanhToan]:
    """D01. Lưu đăng ký và phiếu cùng nhau, lỗi một bên thì hoàn tác cả hai."""
    with giao_dich(ket_noi):
        hom_nay = thoi_gian.hom_nay()
        # Xét mã phiếu sớm để người gửi lại sau khi mất mạng biết tiền đã được ghi.
        _kiem_tra_ma_phieu(ket_noi, ma_phieu)
        _kiem_tra_hoi_vien(ket_noi, hoi_vien_id)
        goi = lay_goi(ket_noi, goi_tap_id)
        if lay_dang_ky_con_han(ket_noi, hoi_vien_id, hom_nay):
            raise LoiNghiepVu(409, "CON_GOI", "Hội viên còn gói, hãy dùng gia hạn.")
        _kiem_tra_so_tien(goi, so_tien_vnd)

        den_ngay = DangKyGoiTap.tinh_den_ngay(hom_nay, goi.so_ngay)
        dang_ky_id = ket_noi.execute(
            "INSERT INTO dang_ky_goi_tap (hoi_vien_id, goi_tap_id, tu_ngay, den_ngay)"
            " VALUES (?, ?, ?, ?)",
            (hoi_vien_id, goi_tap_id, hom_nay.isoformat(), den_ngay.isoformat()),
        ).lastrowid
        dang_ky = DangKyGoiTap(dang_ky_id, hoi_vien_id, goi_tap_id, hom_nay, den_ngay)
        phieu = ThanhToan(ma_phieu, dang_ky_id, LOAI_DANG_KY, so_tien_vnd, hom_nay)
        _ghi_phieu(ket_noi, phieu)
    return dang_ky, phieu


def gia_han(
    ket_noi: sqlite3.Connection, dang_ky_id: int, ma_phieu: str, so_tien_vnd: int
) -> tuple[DangKyGoiTap, ThanhToan]:
    """D02. Giữ mã đăng ký và ngày đầu, cộng thời lượng đang bán vào hạn hiện có."""
    with giao_dich(ket_noi):
        hom_nay = thoi_gian.hom_nay()
        _kiem_tra_ma_phieu(ket_noi, ma_phieu)
        dang_ky = lay_dang_ky(ket_noi, dang_ky_id)
        _kiem_tra_hoi_vien(ket_noi, dang_ky.hoi_vien_id)
        if not dang_ky.con_han(hom_nay):
            raise LoiNghiepVu(409, "GOI_HET_HAN", "Gói đã hết hạn, hãy đăng ký mới.")
        goi = lay_goi(ket_noi, dang_ky.goi_tap_id)
        _kiem_tra_so_tien(goi, so_tien_vnd)

        dang_ky = cong_ngay_dang_ky(ket_noi, dang_ky_id, goi.so_ngay)
        phieu = ThanhToan(ma_phieu, dang_ky_id, LOAI_GIA_HAN, so_tien_vnd, hom_nay)
        _ghi_phieu(ket_noi, phieu)
    return dang_ky, phieu


def lay_phieu(ket_noi: sqlite3.Connection, ma_phieu: str) -> ThanhToan:
    """D03."""
    dong = ket_noi.execute(
        "SELECT * FROM thanh_toan WHERE ma_phieu = ?", (ma_phieu,)
    ).fetchone()
    if dong is None:
        raise LoiNghiepVu(404, "KHONG_CO_PHIEU", "Không tìm thấy phiếu thu.")
    return ThanhToan.tu_dong(dong)
