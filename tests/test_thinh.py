"""Kiểm thử phần quản trị.
Người phụ trách: Dương Gia Thịnh.

Chạy tại thư mục gốc: python -m pytest tests/test_thinh.py
Mỗi ca dùng một tệp SQLite tạm, không đụng tới gymtrack.db.
"""

import secrets
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.database.connection import giao_dich, khoi_tao_csdl, mo_ket_noi
from app.routers import auth, goi_tap, thong_ke
from app.services import auth_service, goi_tap_service
from app.utils import thoi_gian
from app.utils.loi import dang_ky_xu_ly_loi

MAT_KHAU = secrets.token_urlsafe(12)
GOI = {"ten_goi": "Gói sinh viên", "so_ngay": 30, "gia_vnd": 350000}


@pytest.fixture(autouse=True)
def csdl(tmp_path, monkeypatch):
    monkeypatch.setenv("GYMTRACK_DB", str(tmp_path / "thu.db"))
    khoi_tao_csdl()


@pytest.fixture
def ket_noi(csdl):
    kn = mo_ket_noi()
    yield kn
    kn.close()


@pytest.fixture
def dat_ngay(monkeypatch):
    def dat(ngay: str) -> None:
        monkeypatch.setattr(thoi_gian, "hom_nay", lambda: date.fromisoformat(ngay))

    dat("2030-04-01")
    return dat


@pytest.fixture
def api(csdl):
    # Ứng dụng riêng cho kiểm thử, vì main.py do Thành tích hợp.
    app = FastAPI()
    dang_ky_xu_ly_loi(app)
    for nhom in (auth, goi_tap, thong_ke):
        app.include_router(nhom.router)
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


def dang_nhap(api, ten):
    kq = api.post("/api/dang-nhap", json={"ten_dang_nhap": ten, "mat_khau": MAT_KHAU})
    assert kq.status_code == 200
    return {"Authorization": f"Bearer {kq.json()['access_token']}"}


def tao_member(api, ten="ngocmai"):
    kq = api.post(
        "/api/dang-ky",
        json={"ten_dang_nhap": ten, "mat_khau": MAT_KHAU, "ho_ten": "Nguyễn Ngọc Mai"},
    )
    assert kq.status_code == 201
    return kq.json()["hoi_vien_id"]


@pytest.fixture
def admin(api, ket_noi):
    auth_service.tao_admin(ket_noi, "quanly", MAT_KHAU)
    return dang_nhap(api, "quanly")


@pytest.fixture
def hoi_vien(api):
    return tao_member(api)


@pytest.fixture
def goi(api, admin):
    return api.post("/api/goi-tap", json=GOI, headers=admin).json()["id"]


def ban(api, admin, hoi_vien, goi, phieu="PT-001", tien=350000):
    return api.post(
        "/api/dang-ky-goi",
        headers=admin,
        json={
            "hoi_vien_id": hoi_vien,
            "goi_tap_id": goi,
            "ma_phieu": phieu,
            "so_tien_vnd": tien,
        },
    )


def gia_han(api, admin, dang_ky, phieu="PT-002", tien=350000):
    return api.post(
        f"/api/dang-ky-goi/{dang_ky}/gia-han",
        headers=admin,
        json={"ma_phieu": phieu, "so_tien_vnd": tien},
    )


def kiem_loi(phan_hoi, ma_http, ma_loi):
    assert (phan_hoi.status_code, phan_hoi.json()["ma_loi"]) == (ma_http, ma_loi)
    assert set(phan_hoi.json()) == {"ma_loi", "thong_bao"}


def dem(ket_noi, bang):
    return ket_noi.execute(f"SELECT COUNT(*) FROM {bang}").fetchone()[0]


# --- SQLite ---


def test_du_bay_bang_va_khoi_tao_lai_khong_mat_du_lieu(ket_noi):
    auth_service.tao_admin(ket_noi, "quanly", MAT_KHAU)
    khoi_tao_csdl()
    bang = {d[0] for d in ket_noi.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert bang == {
        "tai_khoan", "hoi_vien", "goi_tap", "dang_ky_goi_tap",
        "thanh_toan", "check_in", "bao_luu",
    }  # fmt: skip
    assert dem(ket_noi, "tai_khoan") == 1


@pytest.fixture
def du_lieu_goc(ket_noi):
    ket_noi.executescript(
        """
        INSERT INTO tai_khoan (id, ten_dang_nhap, mat_khau_bam, vai_tro)
            VALUES (1, 'mai', 'x', 'member'), (2, 'lan', 'x', 'member');
        INSERT INTO hoi_vien (id, tai_khoan_id, ho_ten) VALUES (1, 1, 'Mai Ánh');
        INSERT INTO goi_tap VALUES (1, 'Gói ngày', 1, 20000);
        INSERT INTO dang_ky_goi_tap VALUES (1, 1, 1, '2030-04-01', '2030-04-30');
        INSERT INTO check_in VALUES (1, 1, '2030-04-01', '17:30:00');
        INSERT INTO bao_luu VALUES (1, 1, '2030-04-10', '2030-04-12', 'cho_duyet');
        """
    )
    return ket_noi


@pytest.mark.parametrize(
    "lenh",
    [
        "INSERT INTO tai_khoan (ten_dang_nhap, mat_khau_bam, vai_tro) VALUES ('MAI','x','member')",
        "INSERT INTO tai_khoan (ten_dang_nhap, mat_khau_bam, vai_tro) VALUES ('mới','x','member')",
        "UPDATE tai_khoan SET token_bam = 'x' WHERE id = 1",
        "INSERT INTO hoi_vien (tai_khoan_id, ho_ten) VALUES (1, 'Hồ sơ hai')",
        "INSERT INTO hoi_vien (tai_khoan_id, ho_ten) VALUES (99, 'Sai khóa')",
        "UPDATE hoi_vien SET so_dien_thoai = '1901234567'",
        "UPDATE hoi_vien SET so_dien_thoai = '09012345a7'",
        "UPDATE hoi_vien SET trang_thai = 'khac'",
        "UPDATE goi_tap SET so_ngay = 366",
        "UPDATE goi_tap SET gia_vnd = 1.5",
        "DELETE FROM goi_tap WHERE id = 1",
        "UPDATE dang_ky_goi_tap SET den_ngay = '2030-03-31'",
        "UPDATE dang_ky_goi_tap SET den_ngay = '2030-04-31'",
        "INSERT INTO thanh_toan VALUES (1, 'pt-1', 1, 'dang_ky', 20000, '2030-04-01')",
        "INSERT INTO thanh_toan VALUES (1, 'PT-1', 1, 'khac', 20000, '2030-04-01')",
        "INSERT INTO check_in VALUES (2, 1, '2030-04-01', '18:00:00')",
        "INSERT INTO check_in VALUES (2, 1, '2030-04-02', '25:00:00')",
        "INSERT INTO bao_luu VALUES (2, 1, '2030-04-15', '2030-04-16', 'cho_duyet')",
        "UPDATE bao_luu SET den_ngay = '2030-04-24'",
    ],
)
def test_rang_buoc_chan_du_lieu_sai(du_lieu_goc, lenh):
    with pytest.raises(sqlite3.IntegrityError):
        du_lieu_goc.execute(lenh)


def test_don_bi_tu_choi_cho_phep_gui_lai(du_lieu_goc):
    du_lieu_goc.execute("UPDATE bao_luu SET trang_thai = 'tu_choi'")
    du_lieu_goc.execute(
        "INSERT INTO bao_luu VALUES (2, 1, '2030-04-10', '2030-04-23', 'cho_duyet')"
    )


def test_giao_dich_loi_thi_hoan_tac(ket_noi):
    with pytest.raises(RuntimeError):
        with giao_dich(ket_noi):
            ket_noi.execute("INSERT INTO goi_tap VALUES (1, 'Gói thử', 1, 1)")
            raise RuntimeError
    assert dem(ket_noi, "goi_tap") == 0


# --- T01, T02 và phân quyền ---


def test_dang_ky_tao_member_cung_ho_so(api, ket_noi):
    kq = api.post(
        "/api/dang-ky",
        json={"ten_dang_nhap": "ngocmai", "mat_khau": MAT_KHAU, "ho_ten": "  Nguyễn Ngọc Mai "},
    )
    assert kq.status_code == 201
    assert kq.json() == {"hoi_vien_id": 1, "ho_ten": "Nguyễn Ngọc Mai", "vai_tro": "member"}
    ho_so = ket_noi.execute("SELECT * FROM hoi_vien").fetchone()
    assert (ho_so["trang_thai"], ho_so["so_dien_thoai"]) == ("hoat_dong", None)
    assert MAT_KHAU not in ket_noi.execute("SELECT mat_khau_bam FROM tai_khoan").fetchone()[0]


def test_dang_ky_trung_ten_khac_hoa_thuong(api, hoi_vien, ket_noi):
    kq = api.post(
        "/api/dang-ky",
        json={"ten_dang_nhap": "NgocMai", "mat_khau": MAT_KHAU, "ho_ten": "Người khác"},
    )
    kiem_loi(kq, 409, "TRUNG_TEN_DANG_NHAP")
    assert dem(ket_noi, "tai_khoan") == dem(ket_noi, "hoi_vien") == 1


@pytest.mark.parametrize(
    "thay",
    [
        {"vai_tro": "admin"},
        {"ten_dang_nhap": "ab"},
        {"ten_dang_nhap": "ngọcmai"},
        {"ten_dang_nhap": "ngocmai\n"},
        {"mat_khau": "ngan"},
        {"ho_ten": "   "},
        {"ho_ten": None},
    ],
)
def test_dang_ky_sai_dau_vao(api, ket_noi, thay):
    du_lieu = {"ten_dang_nhap": "ngocmai", "mat_khau": MAT_KHAU, "ho_ten": "Ngọc Mai"}
    kiem_loi(api.post("/api/dang-ky", json=du_lieu | thay), 422, "SAI_DU_LIEU")
    assert dem(ket_noi, "tai_khoan") == 0


def test_loi_ghi_ho_so_thi_khong_con_tai_khoan(ket_noi):
    with pytest.raises(sqlite3.IntegrityError):
        auth_service.dang_ky(ket_noi, "ngocmai", MAT_KHAU, "")
    assert dem(ket_noi, "tai_khoan") == 0


def test_dang_nhap_sai_khong_phan_biet_ly_do(api, hoi_vien):
    sai_ten = api.post("/api/dang-nhap", json={"ten_dang_nhap": "ai_do", "mat_khau": MAT_KHAU})
    sai_mk = api.post("/api/dang-nhap", json={"ten_dang_nhap": "ngocmai", "mat_khau": "sai"})
    kiem_loi(sai_ten, 401, "SAI_DANG_NHAP")
    assert sai_ten.json() == sai_mk.json()
    kiem_loi(api.post("/api/dang-nhap", json={"ten_dang_nhap": "ngocmai"}), 422, "SAI_DU_LIEU")


def test_phien_thieu_sai_cu_va_het_han(api, admin, ket_noi):
    url = "/api/thong-ke/sap-het-han?so_ngay=7"
    kiem_loi(api.get(url), 401, "CAN_DANG_NHAP")
    kiem_loi(api.get(url, headers={"Authorization": "Bearer sai"}), 401, "CAN_DANG_NHAP")
    moi = dang_nhap(api, "QUANLY")
    kiem_loi(api.get(url, headers=admin), 401, "CAN_DANG_NHAP")
    assert api.get(url, headers=moi).status_code == 200
    ket_noi.execute("UPDATE tai_khoan SET het_han_token = 1")
    kiem_loi(api.get(url, headers=moi), 401, "CAN_DANG_NHAP")


API_ADMIN = [
    ("POST", "/api/goi-tap"),
    ("PUT", "/api/goi-tap/1"),
    ("DELETE", "/api/goi-tap/1"),
    ("POST", "/api/dang-ky-goi"),
    ("POST", "/api/dang-ky-goi/1/gia-han"),
    ("GET", "/api/thanh-toan/PT-001"),
    ("GET", "/api/thong-ke/doanh-thu?nam=2030&thang=4"),
    ("GET", "/api/thong-ke/sap-het-han?so_ngay=7"),
]


@pytest.mark.parametrize("phuong_thuc,url", API_ADMIN)
def test_api_quan_tri_chan_khach_va_member(api, hoi_vien, phuong_thuc, url):
    kiem_loi(api.request(phuong_thuc, url), 401, "CAN_DANG_NHAP")
    member = dang_nhap(api, "ngocmai")
    kiem_loi(api.request(phuong_thuc, url, headers=member), 403, "SAI_QUYEN")


def test_danh_tinh_cap_cho_router_cua_thanh(api, admin, ket_noi):
    tao_member(api, "nguoi_mot")
    hoi_vien_id = tao_member(api, "nguoi_hai")

    @api.app.get("/thu")
    def thu(member: auth.Member):
        return member.hoi_vien_id

    assert api.get("/thu", headers=dang_nhap(api, "nguoi_hai")).json() == hoi_vien_id
    kiem_loi(api.get("/thu", headers=admin), 403, "SAI_QUYEN")


# --- G01–G05 ---


def test_vong_doi_goi(api, admin):
    assert api.get("/api/goi-tap").json() == []
    kq = api.post("/api/goi-tap", json=GOI | {"ten_goi": " Gói sinh viên "}, headers=admin)
    assert (kq.status_code, kq.json()) == (201, {"id": 1, **GOI})
    assert api.get("/api/goi-tap").json() == [{"id": 1, **GOI}]

    kq = api.put("/api/goi-tap/1", json=GOI | {"gia_vnd": 390000}, headers=admin)
    assert (kq.status_code, kq.json()["gia_vnd"]) == (200, 390000)
    assert api.get("/api/goi-tap/1").json()["gia_vnd"] == 390000

    kq = api.delete("/api/goi-tap/1", headers=admin)
    assert (kq.status_code, kq.json()) == (200, {"goi_tap_id": 1, "da_xoa": True})
    kiem_loi(api.get("/api/goi-tap/1"), 404, "KHONG_CO_GOI")
    kiem_loi(api.put("/api/goi-tap/1", json=GOI, headers=admin), 404, "KHONG_CO_GOI")
    kiem_loi(api.delete("/api/goi-tap/1", headers=admin), 404, "KHONG_CO_GOI")


def test_trung_ten_goi(api, admin, goi):
    kiem_loi(api.post("/api/goi-tap", json=GOI, headers=admin), 409, "TRUNG_TEN_GOI")
    # Tên gói có phân biệt hoa thường.
    khac = GOI | {"ten_goi": "gói sinh viên"}
    goi_hai = api.post("/api/goi-tap", json=khac, headers=admin)
    assert goi_hai.status_code == 201
    url = f"/api/goi-tap/{goi_hai.json()['id']}"
    kiem_loi(api.put(url, json=GOI, headers=admin), 409, "TRUNG_TEN_GOI")


@pytest.mark.parametrize(
    "thay",
    [
        {"ten_goi": " "}, {"so_ngay": 0}, {"so_ngay": 366}, {"so_ngay": "30"},
        {"so_ngay": True}, {"gia_vnd": -1}, {"gia_vnd": 0}, {"gia_vnd": 1.5},
        {"gia_vnd": 10**30}, {"id": 5},
    ],
)  # fmt: skip
def test_goi_sai_du_lieu(api, admin, thay):
    kiem_loi(api.post("/api/goi-tap", json=GOI | thay, headers=admin), 422, "SAI_DU_LIEU")


@pytest.mark.parametrize("id", ["0", "-1", "abc", str(10**30)])
def test_id_goi_sai(api, id):
    kiem_loi(api.get(f"/api/goi-tap/{id}"), 422, "SAI_DU_LIEU")


def test_khong_xoa_goi_da_ban_ke_ca_khi_het_han(api, admin, hoi_vien, goi, dat_ngay):
    ban(api, admin, hoi_vien, goi)
    dat_ngay("2031-01-01")
    kiem_loi(api.delete(f"/api/goi-tap/{goi}", headers=admin), 409, "GOI_DA_BAN")


# --- D01–D03 ---


def test_ban_goi_va_tra_phieu(api, admin, hoi_vien, goi, dat_ngay):
    kq = ban(api, admin, hoi_vien, goi)
    phieu = {
        "ma_phieu": "PT-001", "dang_ky_id": 1, "loai": "dang_ky",
        "so_tien_vnd": 350000, "ngay_thu": "2030-04-01",
    }  # fmt: skip
    assert kq.status_code == 201
    assert kq.json() == {
        "dang_ky": {
            "dang_ky_id": 1, "hoi_vien_id": hoi_vien, "goi_tap_id": goi,
            "tu_ngay": "2030-04-01", "den_ngay": "2030-04-30",
        },
        "thanh_toan": phieu,
    }  # fmt: skip
    assert api.get("/api/thanh-toan/PT-001", headers=admin).json() == phieu
    kiem_loi(api.get("/api/thanh-toan/PT-999", headers=admin), 404, "KHONG_CO_PHIEU")
    kiem_loi(api.get("/api/thanh-toan/pt-001", headers=admin), 422, "SAI_DU_LIEU")


def test_goi_mot_ngay_het_han_trong_ngay(api, admin, hoi_vien, dat_ngay):
    goi = api.post("/api/goi-tap", json=GOI | {"so_ngay": 1}, headers=admin).json()["id"]
    dang_ky = ban(api, admin, hoi_vien, goi).json()["dang_ky"]
    assert dang_ky["tu_ngay"] == dang_ky["den_ngay"] == "2030-04-01"
    dat_ngay("2030-04-02")
    assert ban(api, admin, hoi_vien, goi, "PT-002").status_code == 201


def test_ban_goi_bi_tu_choi(api, admin, hoi_vien, goi, dat_ngay, ket_noi):
    kiem_loi(ban(api, admin, 99, goi), 404, "KHONG_CO_HOI_VIEN")
    kiem_loi(ban(api, admin, hoi_vien, 99), 404, "KHONG_CO_GOI")
    kiem_loi(ban(api, admin, hoi_vien, goi, tien=349999), 409, "SAI_SO_TIEN")
    ket_noi.execute("UPDATE hoi_vien SET trang_thai = 'tam_khoa'")
    kiem_loi(ban(api, admin, hoi_vien, goi), 409, "HOI_VIEN_TAM_KHOA")
    assert dem(ket_noi, "dang_ky_goi_tap") == dem(ket_noi, "thanh_toan") == 0

    ket_noi.execute("UPDATE hoi_vien SET trang_thai = 'hoat_dong'")
    assert ban(api, admin, hoi_vien, goi).status_code == 201
    dat_ngay("2030-04-30")
    kiem_loi(ban(api, admin, hoi_vien, goi, "PT-002"), 409, "CON_GOI")
    kiem_loi(ban(api, admin, tao_member(api, "nguoi_hai"), goi), 409, "TRUNG_PHIEU")
    assert dem(ket_noi, "dang_ky_goi_tap") == dem(ket_noi, "thanh_toan") == 1


def test_mua_dong_thoi_chi_mot_lan_thanh_cong(api, admin, hoi_vien, goi, ket_noi):
    with ThreadPoolExecutor(8) as nhom:
        ma = list(
            nhom.map(
                lambda i: ban(api, admin, hoi_vien, goi, f"PT-{i:03}").status_code, range(8)
            )
        )
    assert sorted(ma) == [201] + [409] * 7
    assert dem(ket_noi, "dang_ky_goi_tap") == dem(ket_noi, "thanh_toan") == 1


def test_loi_ghi_phieu_thi_hoan_tac_ca_dang_ky(
    api, admin, hoi_vien, goi, dat_ngay, ket_noi, monkeypatch
):
    def hong(*_):
        raise sqlite3.OperationalError("chi tiết nội bộ")

    with monkeypatch.context() as tam:
        tam.setattr(goi_tap_service, "_ghi_phieu", hong)
        kq = ban(api, admin, hoi_vien, goi)
        kiem_loi(kq, 500, "LOI_HE_THONG")
        assert "nội bộ" not in kq.text
    assert dem(ket_noi, "dang_ky_goi_tap") == 0

    ban(api, admin, hoi_vien, goi)
    with monkeypatch.context() as tam:
        tam.setattr(goi_tap_service, "_ghi_phieu", hong)
        kiem_loi(gia_han(api, admin, 1), 500, "LOI_HE_THONG")
    assert goi_tap_service.lay_dang_ky(ket_noi, 1).den_ngay == date(2030, 4, 30)


def test_gia_han_giu_ngay_da_cong_bu(api, admin, hoi_vien, goi, dat_ngay, ket_noi):
    """Tình huống đối chiếu trong DATABASE.md: 30 + 30 + 3 ngày, hai phiếu."""
    ban(api, admin, hoi_vien, goi)
    with giao_dich(ket_noi):
        goi_tap_service.cong_ngay_dang_ky(ket_noi, 1, 3)
    dat_ngay("2030-05-03")  # Ngày cuối vẫn còn được gia hạn.
    kq = gia_han(api, admin, 1)
    assert kq.status_code == 201
    dang_ky = kq.json()["dang_ky"]
    assert (dang_ky["dang_ky_id"], dang_ky["tu_ngay"]) == (1, "2030-04-01")
    so_ngay = date.fromisoformat(dang_ky["den_ngay"]) - date(2030, 4, 1)
    assert so_ngay.days + 1 == 63
    assert kq.json()["thanh_toan"]["loai"] == "gia_han"
    assert dem(ket_noi, "thanh_toan") == 2


def test_gia_han_theo_gia_va_thoi_luong_moi(api, admin, hoi_vien, goi, dat_ngay):
    ban(api, admin, hoi_vien, goi)
    moi = GOI | {"so_ngay": 10, "gia_vnd": 390000}
    api.put(f"/api/goi-tap/{goi}", json=moi, headers=admin)
    kiem_loi(gia_han(api, admin, 1), 409, "SAI_SO_TIEN")
    kq = gia_han(api, admin, 1, tien=390000)
    assert kq.json()["dang_ky"]["den_ngay"] == "2030-05-10"
    cu = api.get("/api/thanh-toan/PT-001", headers=admin).json()
    assert cu["so_tien_vnd"] == 350000


def test_gia_han_bi_tu_choi(api, admin, hoi_vien, goi, dat_ngay, ket_noi):
    ban(api, admin, hoi_vien, goi)
    kiem_loi(gia_han(api, admin, 99), 404, "KHONG_CO_DANG_KY")
    kiem_loi(gia_han(api, admin, 1, "PT-001"), 409, "TRUNG_PHIEU")
    ket_noi.execute("UPDATE hoi_vien SET trang_thai = 'tam_khoa'")
    kiem_loi(gia_han(api, admin, 1), 409, "HOI_VIEN_TAM_KHOA")
    ket_noi.execute("UPDATE hoi_vien SET trang_thai = 'hoat_dong'")
    dat_ngay("2030-05-01")
    kiem_loi(gia_han(api, admin, 1), 409, "GOI_HET_HAN")
    assert goi_tap_service.lay_dang_ky(ket_noi, 1).den_ngay == date(2030, 4, 30)
    assert dem(ket_noi, "thanh_toan") == 1


def test_cong_ngay_ngoai_giao_dich_bi_chan(ket_noi):
    with pytest.raises(RuntimeError):
        goi_tap_service.cong_ngay_dang_ky(ket_noi, 1, 3)


# --- K01, K02 ---


def doanh_thu(api, admin, nam, thang):
    kq = api.get(f"/api/thong-ke/doanh-thu?nam={nam}&thang={thang}", headers=admin)
    assert kq.status_code == 200
    return kq.json()["so_phieu"], kq.json()["doanh_thu_vnd"]


def test_doanh_thu_theo_ngay_thu(api, admin, hoi_vien, goi, dat_ngay):
    dat_ngay("2030-12-31")
    ban(api, admin, hoi_vien, goi)
    api.put(f"/api/goi-tap/{goi}", json=GOI | {"gia_vnd": 390000}, headers=admin)
    assert gia_han(api, admin, 1, "PT-002", 390000).status_code == 201
    dat_ngay("2031-01-01")
    gia_han(api, admin, 1, "PT-003", 390000)
    assert doanh_thu(api, admin, 2030, 12) == (2, 740000)
    assert doanh_thu(api, admin, 2031, 1) == (1, 390000)
    assert doanh_thu(api, admin, 2030, 11) == (0, 0)


@pytest.mark.parametrize(
    "url",
    [
        "doanh-thu", "doanh-thu?nam=2030", "doanh-thu?nam=2030&thang=13",
        "doanh-thu?nam=0&thang=1", "sap-het-han", "sap-het-han?so_ngay=-1",
        "sap-het-han?so_ngay=31",
    ],
)  # fmt: skip
def test_bao_cao_sai_tham_so(api, admin, url):
    kiem_loi(api.get(f"/api/thong-ke/{url}", headers=admin), 422, "SAI_DU_LIEU")


def test_sap_het_han_dung_bien_va_thu_tu(api, admin, goi, dat_ngay, ket_noi):
    def lay(so_ngay):
        kq = api.get(f"/api/thong-ke/sap-het-han?so_ngay={so_ngay}", headers=admin)
        return [(d["hoi_vien_id"], d["den_ngay"], d["con_lai"]) for d in kq.json()]

    mot, hai, ba = (tao_member(api, ten) for ten in ("mot", "hai", "ba_"))
    ban(api, admin, hai, goi, "PT-001")
    ban(api, admin, mot, goi, "PT-002")
    dat_ngay("2030-04-02")
    ban(api, admin, ba, goi, "PT-003")
    ket_noi.execute("UPDATE hoi_vien SET trang_thai = 'tam_khoa' WHERE id = ?", (mot,))

    dat_ngay("2030-04-25")
    assert lay(4) == []
    assert lay(5) == [(mot, "2030-04-30", 5), (hai, "2030-04-30", 5)]
    assert lay(6)[-1] == (ba, "2030-05-01", 6)

    gia_han(api, admin, 1, "PT-004")  # Gia hạn cho "hai", ra khỏi khoảng.
    assert lay(5) == [(mot, "2030-04-30", 5)]
    dat_ngay("2030-04-30")
    assert lay(0) == [(mot, "2030-04-30", 0)]
    dat_ngay("2030-05-01")
    assert lay(0) == [(ba, "2030-05-01", 0)]
