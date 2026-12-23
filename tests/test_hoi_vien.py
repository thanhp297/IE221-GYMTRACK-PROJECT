"""Kiểm thử Bài 3 với SQLite trong bộ nhớ. Chạy từ thư mục gốc dự án."""

import sqlite3
import unittest
from datetime import date

from app.schemas.hoi_vien import CapNhatCaNhan, CapNhatHoiVien
from app.services.hoi_vien_service import (
    HoiVienService, KhongTimThayHoiVien, SaiQuyen,
)


class KiemThuHoiVien(unittest.TestCase):
    def setUp(self):
        # Mỗi bài thử có dữ liệu riêng. Các bảng này chỉ dùng cho kiểm thử.
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row  # Cùng cách đọc dòng với kết nối của Thịnh.
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE hoi_vien (
                id INTEGER PRIMARY KEY, tai_khoan_id INTEGER UNIQUE NOT NULL,
                ho_ten TEXT NOT NULL, so_dien_thoai TEXT, trang_thai TEXT NOT NULL
            );
            CREATE TABLE goi_tap (id INTEGER PRIMARY KEY, ten_goi TEXT);
            CREATE TABLE dang_ky_goi_tap (
                id INTEGER PRIMARY KEY, hoi_vien_id INTEGER, goi_tap_id INTEGER,
                tu_ngay TEXT, den_ngay TEXT
            );
            CREATE TABLE bao_luu (
                id INTEGER PRIMARY KEY, dang_ky_id INTEGER,
                tu_ngay TEXT, den_ngay TEXT, trang_thai TEXT
            );

            INSERT INTO hoi_vien VALUES
                (9, 7, 'Minh Anh', NULL, 'tam_khoa'),
                (7, 5, 'Nguyễn Ngọc Mai', '0901234567', 'hoat_dong');
            INSERT INTO goi_tap VALUES (3, 'Gói sinh viên');
            INSERT INTO dang_ky_goi_tap VALUES
                (11, 7, 3, '2030-03-01', '2030-03-31'),
                (12, 7, 3, '2030-04-01', '2030-04-30');
            INSERT INTO bao_luu VALUES
                (8, 11, '2030-03-10', '2030-03-12', 'tu_choi'),
                (9, 12, '2030-04-10', '2030-04-12', 'da_duyet');
        """)
        # Đây là dữ liệu thử cho Service. Không tạo tài khoản hay token thật.
        self.admin = HoiVienService(self.db, "admin", 1)
        self.mai = HoiVienService(self.db, "member", 5)
        self.anh = HoiVienService(self.db, "member", 7)

    def test_h01_danh_sach_co_nguoi_bi_khoa(self):
        ds = self.admin.danh_sach()
        self.assertEqual([hv.id for hv in ds], [7, 9])
        self.assertEqual(ds[1].trang_thai, "tam_khoa")

    def test_h01_danh_sach_rong(self):
        self.db.execute("DELETE FROM hoi_vien")
        self.assertEqual(self.admin.danh_sach(), [])

    def test_h02_khong_tra_ma_tai_khoan(self):
        ho_so = self.admin.chi_tiet(7).model_dump()
        self.assertEqual(ho_so["ho_ten"], "Nguyễn Ngọc Mai")
        self.assertNotIn("tai_khoan_id", ho_so)

    def test_h02_khong_tim_thay(self):
        with self.assertRaises(KhongTimThayHoiVien):
            self.admin.chi_tiet(999)

    def test_h03_khoa_va_mo_khoa(self):
        for trang_thai in ("tam_khoa", "hoat_dong"):
            sua = CapNhatHoiVien(
                ho_ten="Nguyễn Mai", so_dien_thoai=None, trang_thai=trang_thai
            )
            self.admin.cap_nhat(7, sua)
            ket_qua = self.mai.xem_ca_nhan()
            self.assertEqual(ket_qua.trang_thai, trang_thai)
            self.assertEqual(ket_qua.ho_ten, "Nguyễn Mai")
            self.assertIsNone(ket_qua.so_dien_thoai)
            self.assertFalse(self.db.in_transaction)

    def test_h04_phan_biet_hai_loai_id(self):
        # Tài khoản 7 là Anh, trong khi hội viên 7 lại là Mai.
        self.assertEqual(self.anh.xem_ca_nhan().id, 9)
        self.assertEqual(self.mai.xem_ca_nhan().id, 7)

    def test_h05_xoa_so_dien_thoai_dung_nguoi(self):
        sua = CapNhatCaNhan(ho_ten="  Mai An  ", so_dien_thoai=None)
        self.mai.sua_ca_nhan(sua)
        self.assertIsNone(self.admin.chi_tiet(7).so_dien_thoai)
        self.assertEqual(self.admin.chi_tiet(7).ho_ten, "Mai An")
        self.assertEqual(self.admin.chi_tiet(9).ho_ten, "Minh Anh")

    def test_h05_nguoi_bi_khoa_van_sua_duoc_lien_he(self):
        sua = CapNhatCaNhan(ho_ten="Minh Anh", so_dien_thoai="0987654321")
        self.anh.sua_ca_nhan(sua)
        hv = self.admin.chi_tiet(9)
        self.assertEqual(hv.so_dien_thoai, "0987654321")
        self.assertEqual(hv.trang_thai, "tam_khoa")

    def test_h06_chua_mua_goi(self):
        self.assertEqual(self.anh.goi_hien_tai(hom_nay=date(2030, 4, 1)),
                         {"goi": None, "bao_luu": []})

    def test_h06_ngay_dau_va_cuoi(self):
        for ngay in (1, 30):
            kq = self.mai.goi_hien_tai(hom_nay=date(2030, 4, ngay))
            self.assertEqual(kq["goi"]["dang_ky_id"], 12)
            self.assertEqual(kq["goi"]["ten_goi"], "Gói sinh viên")

    def test_h06_sau_ngay_cuoi(self):
        self.assertEqual(self.mai.goi_hien_tai(hom_nay=date(2030, 5, 1)),
                         {"goi": None, "bao_luu": []})

    def test_h06_dang_nghi_chi_lay_don_cua_goi_nay(self):
        kq = self.mai.goi_hien_tai(hom_nay=date(2030, 4, 11))
        self.assertEqual(kq["goi"]["dang_ky_id"], 12)
        self.assertEqual([don["id"] for don in kq["bao_luu"]], [9])

    def test_tai_khoan_chua_co_ho_so(self):
        nguoi_moi = HoiVienService(self.db, "member", 99)
        sua = CapNhatCaNhan(ho_ten="Thành", so_dien_thoai=None)
        for ham, tham_so in [(nguoi_moi.xem_ca_nhan, ()),
                             (nguoi_moi.sua_ca_nhan, (sua,)),
                             (nguoi_moi.goi_hien_tai, ())]:
            with self.subTest(ham=ham.__name__), self.assertRaises(KhongTimThayHoiVien):
                ham(*tham_so)

    def test_chan_sai_vai_tro(self):
        sua = CapNhatHoiVien(ho_ten="Mai An", so_dien_thoai=None, trang_thai="tam_khoa")
        for ham, tham_so in [(self.mai.danh_sach, ()), (self.mai.chi_tiet, (9,)),
                             (self.mai.cap_nhat, (7, sua)), (self.admin.xem_ca_nhan, ()),
                             (self.admin.sua_ca_nhan, (sua,)), (self.admin.goi_hien_tai, ())]:
            with self.subTest(ham=ham.__name__), self.assertRaises(SaiQuyen):
                ham(*tham_so)
        self.assertEqual(self.mai.xem_ca_nhan().trang_thai, "hoat_dong")


if __name__ == "__main__":
    unittest.main()
