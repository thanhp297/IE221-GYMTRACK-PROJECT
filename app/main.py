"""Khởi động GymTrack và đăng ký các nhóm API đã tích hợp."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.connection import khoi_tao_csdl
from app.routers import auth, goi_tap, hoi_vien, thong_ke
from app.utils.loi import dang_ky_xu_ly_loi


@asynccontextmanager
async def vong_doi(_: FastAPI):
    # Lược đồ dùng CREATE TABLE IF NOT EXISTS nên có thể khởi động nhiều lần.
    khoi_tao_csdl()
    yield


app = FastAPI(
    title="GymTrack",
    description="Quản lý tài khoản, hội viên, gói tập, thu tiền và báo cáo.",
    version="0.2.0",
    lifespan=vong_doi,
)

dang_ky_xu_ly_loi(app)
app.include_router(auth.router)
app.include_router(hoi_vien.router)
app.include_router(goi_tap.router)
app.include_router(thong_ke.router)


@app.get("/", summary="Kiểm tra máy chủ")
def kiem_tra_may_chu() -> dict[str, str]:
    return {"thong_bao": "Máy chủ GymTrack đang hoạt động."}
