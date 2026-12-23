"""Tạo tài khoản Admin từ dòng lệnh, vì API công khai chỉ tạo Member.
Người phụ trách: Dương Gia Thịnh.

Chạy tại thư mục gốc: python -m app.database.tao_admin <ten_dang_nhap>
"""

import sys
from getpass import getpass

from pydantic import ValidationError

from app.database.connection import khoi_tao_csdl, mo_ket_noi
from app.schemas.tai_khoan import TaoAdmin
from app.services import auth_service
from app.utils.loi import LoiNghiepVu


def main() -> int:
    if len(sys.argv) != 2:
        print("Cách dùng: python -m app.database.tao_admin <ten_dang_nhap>")
        return 2
    mat_khau = getpass("Mật khẩu (8-128 ký tự): ")
    if getpass("Nhập lại mật khẩu: ") != mat_khau:
        print("Hai lần nhập không khớp.")
        return 1
    try:
        du_lieu = TaoAdmin(ten_dang_nhap=sys.argv[1], mat_khau=mat_khau)
    except ValidationError:
        print("Tên đăng nhập hoặc mật khẩu sai quy cách.")
        return 1

    khoi_tao_csdl()
    ket_noi = mo_ket_noi()
    try:
        auth_service.tao_admin(ket_noi, du_lieu.ten_dang_nhap, du_lieu.mat_khau)
    except LoiNghiepVu as loi:
        print(loi.thong_bao)
        return 1
    finally:
        ket_noi.close()
    print(f"Đã tạo Admin {du_lieu.ten_dang_nhap}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
