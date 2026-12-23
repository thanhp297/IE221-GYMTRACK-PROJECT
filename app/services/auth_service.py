"""Nghiệp vụ tài khoản (T01–T02).
Người phụ trách: Dương Gia Thịnh.
"""

import hashlib
import hmac
import secrets
import sqlite3
import time

from app.database.connection import giao_dich
from app.models.tai_khoan import ADMIN, MEMBER, DanhTinh, TaiKhoan
from app.utils.loi import LoiNghiepVu

THOI_HAN_PHIEN_GIAY = 8 * 60 * 60

# Tham số scrypt: khoảng 16 MB bộ nhớ cho mỗi lần băm.
_SCRYPT = {"n": 2**14, "r": 8, "p": 1}


def bam_mat_khau(mat_khau: str) -> str:
    """Băm kèm muối ngẫu nhiên, nên hai người trùng mật khẩu vẫn khác chuỗi băm."""
    muoi = secrets.token_bytes(16)
    return f"{muoi.hex()}${hashlib.scrypt(mat_khau.encode(), salt=muoi, **_SCRYPT).hex()}"


def dung_mat_khau(mat_khau: str, mat_khau_bam: str) -> bool:
    muoi, ma_bam = mat_khau_bam.split("$")
    thu = hashlib.scrypt(mat_khau.encode(), salt=bytes.fromhex(muoi), **_SCRYPT)
    return hmac.compare_digest(thu, bytes.fromhex(ma_bam))


# Dùng khi tên đăng nhập không tồn tại, để thời gian phản hồi không tiết lộ điều đó.
_MAT_KHAU_BAM_GIA = bam_mat_khau(secrets.token_hex(16))


def _bam_token(token: str) -> str:
    """Token vốn đã ngẫu nhiên 256 bit nên SHA-256 là đủ, không cần muối."""
    return hashlib.sha256(token.encode()).hexdigest()


def _them_tai_khoan(
    ket_noi: sqlite3.Connection, ten_dang_nhap: str, mat_khau_bam: str, vai_tro: str
) -> int:
    # Cột dùng COLLATE NOCASE nên phép so sánh này không phân biệt hoa thường.
    if ket_noi.execute(
        "SELECT 1 FROM tai_khoan WHERE ten_dang_nhap = ?", (ten_dang_nhap,)
    ).fetchone():
        raise LoiNghiepVu(409, "TRUNG_TEN_DANG_NHAP", "Tên đăng nhập đã được sử dụng.")
    return ket_noi.execute(
        "INSERT INTO tai_khoan (ten_dang_nhap, mat_khau_bam, vai_tro) VALUES (?, ?, ?)",
        (ten_dang_nhap, mat_khau_bam, vai_tro),
    ).lastrowid


def dang_ky(
    ket_noi: sqlite3.Connection, ten_dang_nhap: str, mat_khau: str, ho_ten: str
) -> int:
    """T01. Tạo Member cùng hồ sơ trong một giao dịch, trả về ID hội viên."""
    # Băm trước khi mở giao dịch để không giữ khóa ghi trong lúc tính toán.
    mat_khau_bam = bam_mat_khau(mat_khau)
    with giao_dich(ket_noi):
        tai_khoan_id = _them_tai_khoan(ket_noi, ten_dang_nhap, mat_khau_bam, MEMBER)
        return ket_noi.execute(
            "INSERT INTO hoi_vien (tai_khoan_id, ho_ten) VALUES (?, ?)",
            (tai_khoan_id, ho_ten),
        ).lastrowid


def tao_admin(ket_noi: sqlite3.Connection, ten_dang_nhap: str, mat_khau: str) -> int:
    """Admin không có hồ sơ hội viên. Không mở chức năng này qua API."""
    mat_khau_bam = bam_mat_khau(mat_khau)
    with giao_dich(ket_noi):
        return _them_tai_khoan(ket_noi, ten_dang_nhap, mat_khau_bam, ADMIN)


def dang_nhap(
    ket_noi: sqlite3.Connection, ten_dang_nhap: str, mat_khau: str
) -> tuple[str, str]:
    """T02. Trả về token mới và vai trò. Token cũ mất hiệu lực ngay."""
    dong = ket_noi.execute(
        "SELECT * FROM tai_khoan WHERE ten_dang_nhap = ?", (ten_dang_nhap,)
    ).fetchone()
    tai_khoan = TaiKhoan.tu_dong(dong) if dong else None
    khop = dung_mat_khau(
        mat_khau, tai_khoan.mat_khau_bam if tai_khoan else _MAT_KHAU_BAM_GIA
    )
    if tai_khoan is None or not khop:
        raise LoiNghiepVu(
            401, "SAI_DANG_NHAP", "Tên đăng nhập hoặc mật khẩu không đúng."
        )

    # CSDL chỉ giữ bản băm, nên lộ tệp dữ liệu cũng không dùng lại được phiên.
    token = secrets.token_urlsafe(32)
    with giao_dich(ket_noi):
        ket_noi.execute(
            "UPDATE tai_khoan SET token_bam = ?, het_han_token = ? WHERE id = ?",
            (_bam_token(token), int(time.time()) + THOI_HAN_PHIEN_GIAY, tai_khoan.id),
        )
    return token, tai_khoan.vai_tro


def xac_minh_phien(ket_noi: sqlite3.Connection, token: str | None) -> DanhTinh:
    """Đổi token thành danh tính, ném 401 nếu thiếu, sai, đã thay hoặc hết hạn."""
    dong = None
    if token:
        dong = ket_noi.execute(
            "SELECT * FROM tai_khoan WHERE token_bam = ?", (_bam_token(token),)
        ).fetchone()
    tai_khoan = TaiKhoan.tu_dong(dong) if dong else None
    if tai_khoan is None or not tai_khoan.phien_con_han(int(time.time())):
        raise LoiNghiepVu(401, "CAN_DANG_NHAP", "Vui lòng đăng nhập lại.")

    ho_so = ket_noi.execute(
        "SELECT id FROM hoi_vien WHERE tai_khoan_id = ?", (tai_khoan.id,)
    ).fetchone()
    return DanhTinh(tai_khoan.id, tai_khoan.vai_tro, ho_so["id"] if ho_so else None)


def kiem_tra_admin(danh_tinh: DanhTinh) -> None:
    if danh_tinh.vai_tro != ADMIN:
        raise LoiNghiepVu(403, "SAI_QUYEN", "Thao tác dành cho Admin.")


def kiem_tra_member(danh_tinh: DanhTinh) -> None:
    if danh_tinh.vai_tro != MEMBER:
        raise LoiNghiepVu(403, "SAI_QUYEN", "Thao tác dành cho Member.")
    if danh_tinh.hoi_vien_id is None:
        raise LoiNghiepVu(404, "KHONG_CO_HO_SO", "Không tìm thấy hồ sơ hội viên.")
