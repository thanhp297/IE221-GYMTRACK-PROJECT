"""Kết nối SQLite.
Người phụ trách: Dương Gia Thịnh.

- Mỗi yêu cầu HTTP dùng một kết nối riêng, do `lay_ket_noi` mở và đóng.
- Service nhận kết nối qua tham số, chỉ ghi dữ liệu bên trong `giao_dich`.
- Đặt biến môi trường GYMTRACK_DB để dùng tệp dữ liệu khác.
"""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

THU_MUC_GOC = Path(__file__).resolve().parents[2]
TEP_LUOC_DO = Path(__file__).with_name("schema.sql")


def duong_dan_csdl() -> str:
    """Đọc mỗi lần gọi để kiểm thử có thể đổi sang tệp tạm."""
    return os.environ.get("GYMTRACK_DB") or str(THU_MUC_GOC / "gymtrack.db")


def mo_ket_noi() -> sqlite3.Connection:
    """Mở kết nối mới, đã bật kiểm tra khóa ngoại."""
    ket_noi = sqlite3.connect(
        duong_dan_csdl(),
        # Tự quản lý BEGIN/COMMIT trong giao_dich, không để sqlite3 tự mở.
        isolation_level=None,
        # FastAPI có thể mở và dùng kết nối ở hai luồng, nhưng luôn tuần tự.
        check_same_thread=False,
    )
    ket_noi.row_factory = sqlite3.Row
    # SQLite mặc định tắt khóa ngoại và chỉ nhớ thiết lập theo từng kết nối.
    ket_noi.execute("PRAGMA foreign_keys = ON")
    return ket_noi


def khoi_tao_csdl() -> None:
    """Tạo bảy bảng nếu chưa có. Gọi lại nhiều lần không mất dữ liệu."""
    ket_noi = mo_ket_noi()
    try:
        ket_noi.executescript(TEP_LUOC_DO.read_text(encoding="utf-8"))
    finally:
        ket_noi.close()


@contextmanager
def giao_dich(ket_noi: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    """Ghi trọn vẹn khi thành công, hoàn tác tất cả khi có ngoại lệ.

    BEGIN IMMEDIATE giữ quyền ghi ngay từ đầu, nên dữ liệu vừa kiểm tra
    không bị yêu cầu khác thay đổi trước khi ghi.
    """
    ket_noi.execute("BEGIN IMMEDIATE")
    try:
        yield ket_noi
        ket_noi.execute("COMMIT")
    except BaseException:
        if ket_noi.in_transaction:
            ket_noi.execute("ROLLBACK")
        raise


def lay_ket_noi() -> Iterator[sqlite3.Connection]:
    """Dependency của FastAPI, cấp một kết nối cho mỗi yêu cầu."""
    ket_noi = mo_ket_noi()
    try:
        yield ket_noi
    finally:
        ket_noi.close()
