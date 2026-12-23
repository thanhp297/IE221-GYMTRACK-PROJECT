"""Chạy API kèm trang demo trên cùng một máy chủ.
Người phụ trách: Dương Gia Thịnh.

Chạy tại thư mục gốc: python -m frontend.chay_demo [cổng]
Dữ liệu demo nằm riêng ở gymtrack_demo.db, không đụng tới gymtrack.db.
"""

import os
import sys
from pathlib import Path

import uvicorn
from fastapi.staticfiles import StaticFiles

from app.database import tao_admin
from app.database.connection import THU_MUC_GOC, khoi_tao_csdl, mo_ket_noi
from app.main import app

TEN_ADMIN = "quanly"

# html=True để /demo/ tự trả index.html. Các đường dẫn API giữ nguyên.
app.mount("/demo", StaticFiles(directory=Path(__file__).parent / "web", html=True))


def da_co_admin() -> bool:
    ket_noi = mo_ket_noi()
    try:
        lenh = "SELECT 1 FROM tai_khoan WHERE vai_tro = 'admin'"
        return ket_noi.execute(lenh).fetchone() is not None
    finally:
        ket_noi.close()


def main() -> int:
    # Windows có thể dùng cp1252 khi chuyển hướng đầu ra, không in được tiếng Việt.
    sys.stdout.reconfigure(encoding="utf-8")
    cong = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    os.environ.setdefault("GYMTRACK_DB", str(THU_MUC_GOC / "gymtrack_demo.db"))
    khoi_tao_csdl()
    if not da_co_admin():
        print(f"Lần chạy đầu: đặt mật khẩu cho Admin '{TEN_ADMIN}'.")
        sys.argv = ["tao_admin", TEN_ADMIN]
        if tao_admin.main() != 0:
            return 1
    print(f"Mở trang demo: http://127.0.0.1:{cong}/demo/")
    uvicorn.run(app, host="127.0.0.1", port=cong, log_level="warning")
    return 0


if __name__ == "__main__":
    sys.exit(main())
