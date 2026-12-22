"""Mô hình hội viên.
Người phụ trách chính là Thành.

TODO
- Biểu diễn liên kết tới tài khoản, họ tên, số điện thoại và trạng thái.
- Phân biệt thông tin cá nhân và trạng thái do Admin quản lý.
"""

"""Mô hình hội viên.
Người phụ trách: Phan Đắc Thành.
"""


class HoiVien:
    def __init__(
        self,
        id: int,
        tai_khoan_id: int,
        ho_ten: str,
        so_dien_thoai: str | None = None,
        trang_thai: str = "hoat_dong"
    ):
        self.id = id
        self.tai_khoan_id = tai_khoan_id
        self.ho_ten = ho_ten
        self.so_dien_thoai = so_dien_thoai
        self.trang_thai = trang_thai

    def dang_hoat_dong(self) -> bool:
        """Kiểm tra hội viên có đang hoạt động hay không."""
        return self.trang_thai == "hoat_dong"

    def tam_khoa(self) -> None:
        """Chuyển hội viên sang trạng thái tạm khóa."""
        self.trang_thai = "tam_khoa"

    def mo_khoa(self) -> None:
        """Khôi phục trạng thái hoạt động của hội viên."""
        self.trang_thai = "hoat_dong"