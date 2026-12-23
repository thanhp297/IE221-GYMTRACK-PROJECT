"""Kiểm thử qua HTTP với SQLite tạm, dùng chính ứng dụng ở app/main.py."""

import secrets
import sqlite3
from contextlib import closing
from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.database.connection import mo_ket_noi
from app.main import app
from app.schemas.hoi_vien import CapNhatCaNhan
from app.services.auth_service import tao_admin
from app.services.hoi_vien_service import HoiVienService
from app.utils import thoi_gian


@pytest.fixture
def api(tmp_path, monkeypatch):
    # Cấu hình trước khi khởi động để không chạm vào gymtrack.db.
    monkeypatch.setenv("GYMTRACK_DB", str(tmp_path / "hoi_vien.db"))
    monkeypatch.setattr(thoi_gian, "hom_nay", lambda: date(2030, 4, 1))
    with TestClient(app) as client:
        yield client


def dang_nhap(api, ten, mat_khau):
    kq = api.post("/api/dang-nhap", json={"ten_dang_nhap": ten, "mat_khau": mat_khau})
    assert kq.status_code == 200
    return {"Authorization": "Bearer " + kq.json()["access_token"]}


def tao_member(api, ten="ngocmai", ho_ten="Nguyễn Ngọc Mai"):
    mat_khau = secrets.token_urlsafe(16)
    kq = api.post("/api/dang-ky", json={
        "ten_dang_nhap": ten, "mat_khau": mat_khau, "ho_ten": ho_ten,
    })
    assert kq.status_code == 201
    return kq.json()["hoi_vien_id"], dang_nhap(api, ten, mat_khau)


@pytest.fixture
def admin(api):
    mat_khau = secrets.token_urlsafe(16)
    with closing(mo_ket_noi()) as db:
        tao_admin(db, "quanly", mat_khau)
    return dang_nhap(api, "quanly", mat_khau)


def test_thieu_token(api):
    kq = api.get("/api/toi")
    assert kq.status_code == 401
    assert kq.json()["ma_loi"] == "CAN_DANG_NHAP"


def test_member_khong_xem_duoc_danh_sach(api):
    _, member = tao_member(api)
    kq = api.get("/api/hoi-vien", headers=member)
    assert kq.status_code == 403
    assert kq.json()["ma_loi"] == "SAI_QUYEN"


def test_h01_h02_h04_cung_mot_ho_so(api, admin):
    ma, member = tao_member(api)
    ho_so = api.get("/api/toi", headers=member).json()
    assert ho_so == {"id": ma, "ho_ten": "Nguyễn Ngọc Mai",
                     "so_dien_thoai": None, "trang_thai": "hoat_dong"}
    assert api.get("/api/hoi-vien", headers=admin).json() == [ho_so]
    assert api.get(f"/api/hoi-vien/{ma}", headers=admin).json() == ho_so


def test_h02_id_sai_va_id_chua_co(api, admin):
    assert api.get("/api/hoi-vien/0", headers=admin).status_code == 422
    kq = api.get("/api/hoi-vien/999", headers=admin)
    assert kq.status_code == 404
    assert kq.json()["ma_loi"] == "KHONG_CO_HOI_VIEN"


def test_h03_h05_nguoi_bi_khoa_van_sua_lien_he(api, admin):
    ma, member = tao_member(api)
    _, nguoi_khac = tao_member(api, "anh02", "Minh Anh")
    du_lieu = {"ho_ten": "Ngọc Mai", "so_dien_thoai": "0901234567"}
    khoa = dict(du_lieu, trang_thai="tam_khoa")
    url = f"/api/hoi-vien/{ma}"
    assert api.put(url, json=khoa, headers=member).status_code == 403
    assert api.put(url, json=khoa, headers=admin).status_code == 200
    sua = api.put("/api/toi", headers=member, json=dict(du_lieu, so_dien_thoai=None))
    assert sua.status_code == 200
    assert sua.json()["trang_thai"] == "tam_khoa"
    assert api.get(url, headers=admin).json()["so_dien_thoai"] is None
    assert api.get("/api/toi", headers=nguoi_khac).json()["ho_ten"] == "Minh Anh"


@pytest.mark.parametrize("sai", [{"trang_thai": "hoat_dong"}, {"id": 9}, {"so_dien_thoai": "123"}])
def test_h05_tu_choi_du_lieu_sai(api, sai):
    _, member = tao_member(api)
    du_lieu = {"ho_ten": "Tên mới", "so_dien_thoai": None}
    kq = api.put("/api/toi", headers=member, json=du_lieu | sai)
    assert kq.status_code == 422
    assert kq.json()["ma_loi"] == "SAI_DU_LIEU"
    assert api.get("/api/toi", headers=member).json()["ho_ten"] == "Nguyễn Ngọc Mai"


def test_h06_truoc_va_sau_khi_mua_goi(api, admin):
    ma, member = tao_member(api)
    url = "/api/toi/goi-tap"
    assert api.get(url, headers=member).json() == {"goi": None, "bao_luu": []}
    goi = {"ten_goi": "Gói sinh viên", "so_ngay": 30, "gia_vnd": 350000}
    tao = api.post("/api/goi-tap", headers=admin, json=goi)
    assert tao.status_code == 201
    mua = {"hoi_vien_id": ma, "goi_tap_id": tao.json()["id"],
           "ma_phieu": "PT-001", "so_tien_vnd": 350000}
    ban = api.post("/api/dang-ky-goi", headers=admin, json=mua)
    assert ban.status_code == 201
    du_kien = dict(ban.json()["dang_ky"], ten_goi=goi["ten_goi"])
    assert api.get(url, headers=member).json() == {"goi": du_kien, "bao_luu": []}


def test_hoan_tac_neu_loi_sau_khi_ghi(api, monkeypatch):
    tao_member(api)
    with closing(mo_ket_noi()) as db:
        ma = db.execute("SELECT tai_khoan_id FROM hoi_vien").fetchone()[0]
        dich_vu = HoiVienService(db, "member", ma)

        def loi_doc():
            raise sqlite3.OperationalError("Lỗi giả lập sau UPDATE")

        monkeypatch.setattr(dich_vu, "xem_ca_nhan", loi_doc)
        with pytest.raises(sqlite3.OperationalError):
            dich_vu.sua_ca_nhan(CapNhatCaNhan(ho_ten="Tên mới", so_dien_thoai=None))
        assert not db.in_transaction
        assert db.execute("SELECT ho_ten FROM hoi_vien").fetchone()[0] == "Nguyễn Ngọc Mai"
