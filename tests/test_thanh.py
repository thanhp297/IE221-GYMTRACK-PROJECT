"""Kịch bản cho lượt nghiệm thu sau. Mỗi ca dùng SQLite tạm riêng."""

import secrets
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import date, datetime
from threading import Barrier

import pytest
from fastapi.testclient import TestClient

from app.database.connection import mo_ket_noi
from app.main import app
from app.services import auth_service, check_in_service, goi_tap_service
from app.utils import thoi_gian
from app.utils.loi import LoiNghiepVu


@pytest.fixture
def doi_ngay(monkeypatch):
    def dat(ngay):
        luc = datetime.fromisoformat(ngay + "T17:30:00+07:00")
        monkeypatch.setattr(thoi_gian, "bay_gio", lambda: luc)
    dat("2030-04-01")
    return dat


@pytest.fixture
def api(tmp_path, monkeypatch, doi_ngay):
    monkeypatch.setenv("GYMTRACK_DB", str(tmp_path / "gym.db"))
    with TestClient(app) as client:
        yield client


def phien(api, ten, mk):
    kq = api.post("/api/dang-nhap", json={"ten_dang_nhap": ten, "mat_khau": mk})
    assert kq.status_code == 200
    return {"Authorization": "Bearer " + kq.json()["access_token"]}


@pytest.fixture
def admin(api):
    mk = secrets.token_urlsafe(12)
    with closing(mo_ket_noi()) as db:
        auth_service.tao_admin(db, "quanly", mk)
    return phien(api, "quanly", mk)


def dang_ky(api, ten):
    mk = secrets.token_urlsafe(12)
    kq = api.post("/api/dang-ky", json={
        "ten_dang_nhap": ten, "mat_khau": mk, "ho_ten": "Ngọc Mai"
    })
    assert kq.status_code == 201
    return kq.json()["hoi_vien_id"], phien(api, ten, mk)


@pytest.fixture
def goi(api, admin):
    hv, member = dang_ky(api, "maingoc")
    g = api.post("/api/goi-tap", headers=admin, json={
        "ten_goi": "Gói tháng", "so_ngay": 30, "gia_vnd": 350000
    })
    assert g.status_code == 201
    kq = api.post("/api/dang-ky-goi", headers=admin, json={
        "goi_tap_id": g.json()["id"], "hoi_vien_id": hv,
        "ma_phieu": "PT-01", "so_tien_vnd": 350000
    })
    assert kq.status_code == 201
    return hv, member, kq.json()["dang_ky"]["dang_ky_id"]


def gui(api, member, ngay="2030-04-10", so=3):
    return api.post("/api/bao-luu", headers=member, json={"tu_ngay": ngay, "so_ngay": so})


def xet(api, admin, ma, dong_y=True):
    return api.put(f"/api/bao-luu/{ma}", headers=admin, json={"dong_y": dong_y})


def test_thieu_goi_va_quyen(api, admin):
    _, member = dang_ky(api, "chuamua")
    assert api.post("/api/check-in").status_code == 401
    assert api.get("/api/check-in", headers=admin).status_code == 403
    assert api.get("/api/bao-luu", headers=member).status_code == 403
    assert api.post("/api/check-in", headers=member).status_code == 409
    assert gui(api, member).status_code == 409
    assert api.get("/api/check-in", headers=member).json() == []


def test_ho_so_khoa(api, admin, goi):
    hv, m, _ = goi
    kq = api.put(f"/api/hoi-vien/{hv}", headers=admin, json={
        "ho_ten": "Ngọc Mai", "so_dien_thoai": None, "trang_thai": "tam_khoa"})
    assert kq.status_code == 200
    assert api.post("/api/check-in", headers=m).status_code == 409
    assert gui(api, m).status_code == 409


def test_check_in_lich_su_va_thang(api, goi, doi_ngay):
    _, m, _ = goi
    url = "/api/check-in"
    tk = "/api/thong-ke/chuyen-can?nam=2030&thang="
    assert api.post(url, headers=m, json={"hoi_vien_id": 9}).status_code == 422
    assert api.post(url + "?ngay=2030-04-06", headers=m).status_code == 422
    assert api.post(url, headers=m).status_code == 201
    assert api.post(url, headers=m).json()["ma_loi"] == "TRUNG_LUOT"
    doi_ngay("2030-04-30")
    assert api.post(url, headers=m).status_code == 201
    doi_ngay("2030-05-01")
    assert api.post(url, headers=m).status_code == 409
    assert [b["ngay"] for b in api.get(url, headers=m).json()] == ["2030-04-30", "2030-04-01"]
    assert api.get(tk + "4", headers=m).json()["so_buoi"] == 2
    assert api.get(tk + "5", headers=m).json()["so_buoi"] == 0
    assert api.get(tk + "13", headers=m).status_code == 422
    _, khac = dang_ky(api, "anh02")
    assert api.get(tk + "4", headers=khac).json()["so_buoi"] == 0
    assert api.get(url, headers=khac).json() == []


def test_hai_luot_dong_thoi(api, goi):
    hv, m, _ = goi
    cho = Barrier(2)

    def vao_tap():
        with closing(mo_ket_noi()) as db:
            cho.wait(timeout=5)
            try:
                check_in_service.ghi_nhan(db, hv)
                return 201
            except LoiNghiepVu as loi:
                return loi.ma_http

    with ThreadPoolExecutor(max_workers=2) as nhom:
        hai_luot = [nhom.submit(vao_tap) for _ in range(2)]
        assert sorted(f.result() for f in hai_luot) == [201, 409]
    assert len(api.get("/api/check-in", headers=m).json()) == 1


@pytest.mark.parametrize("ngay,so", [
    ("2030-04-01", 1), ("2030-04-30", 2), ("2030-04-10", 0),
    ("2030-04-10", 15), ("2030-04-31", 1), ("2030-04-10", True),
])
def test_don_khong_hop_le(api, goi, ngay, so):
    assert gui(api, goi[1], ngay, so).status_code == 422


def test_tu_choi_va_gui_lai(api, admin, goi, doi_ngay):
    _, m, _ = goi
    ma = gui(api, m).json()["id"]
    assert gui(api, m).status_code == 409
    assert xet(api, admin, ma, "false").status_code == 422
    assert xet(api, admin, 999).status_code == 404
    doi_ngay("2030-04-10")
    assert xet(api, admin, ma).status_code == 409
    assert api.post("/api/check-in", headers=m).status_code == 201
    assert xet(api, admin, ma, False).json()["han_moi"] is None
    assert gui(api, m, "2030-04-11", 14).status_code == 201
    assert api.get("/api/toi/goi-tap", headers=m).json()["goi"]["den_ngay"] == "2030-04-30"


def test_duyet_va_gia_han(api, admin, goi, doi_ngay):
    hv, m, dk = goi
    ma = gui(api, m).json()["id"]
    assert api.get("/api/bao-luu", headers=admin).json()[0]["hoi_vien_id"] == hv
    gia_han = api.post(f"/api/dang-ky-goi/{dk}/gia-han", headers=admin,
                       json={"ma_phieu": "PT-02", "so_tien_vnd": 350000})
    assert gia_han.status_code == 201
    assert xet(api, admin, ma).json()["han_moi"] == "2030-06-02"
    assert xet(api, admin, ma).status_code == 409
    assert gui(api, m).status_code == 409
    for ngay in ("2030-04-10", "2030-04-12"):
        doi_ngay(ngay)
        assert api.post("/api/check-in", headers=m).json()["ma_loi"] == "DANG_BAO_LUU"
    doi_ngay("2030-04-13")
    assert api.post("/api/check-in", headers=m).status_code == 201
    tong = api.get("/api/thong-ke/doanh-thu?nam=2030&thang=4", headers=admin).json()
    assert (tong["so_phieu"], tong["doanh_thu_vnd"]) == (2, 700000)


def test_hoan_tac_khi_cong_han_loi(api, goi, monkeypatch):
    from app.services.bao_luu_service import xet_don

    ma = gui(api, goi[1]).json()["id"]
    cong = goi_tap_service.cong_ngay_dang_ky

    def gia_lap_loi(*args):
        cong(*args)
        raise RuntimeError("Giả lập lỗi sau khi ghi hạn")

    monkeypatch.setattr(goi_tap_service, "cong_ngay_dang_ky", gia_lap_loi)
    with closing(mo_ket_noi()) as db:
        with pytest.raises(RuntimeError):
            xet_don(db, ma, True)
        assert db.execute("SELECT trang_thai FROM bao_luu").fetchone()[0] == "cho_duyet"
        assert db.execute("SELECT den_ngay FROM dang_ky_goi_tap").fetchone()[0] == "2030-04-30"
