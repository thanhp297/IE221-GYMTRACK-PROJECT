"""Kiểm tra trang demo được phục vụ và không ảnh hưởng đường dẫn API."""

import pytest
from fastapi.testclient import TestClient

from frontend.chay_demo import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("GYMTRACK_DB", str(tmp_path / "thu.db"))
    with TestClient(app) as c:
        yield c


def test_trang_demo_va_api_cung_hoat_dong(client):
    for tep in ("", "app.js", "style.css"):
        assert client.get(f"/demo/{tep}").status_code == 200
    assert "thong_bao" in client.get("/").json()
    assert client.get("/api/goi-tap").json() == []
