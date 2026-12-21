"""Khởi động GymTrack và kiểm tra máy chủ. Thành phụ trách tích hợp."""

from fastapi import FastAPI

app = FastAPI(
    title="GymTrack",
    description="Khung RESTful API quản lý phòng gym. Hiện chỉ có GET /.",
    version="0.1.0",
)


@app.get("/", summary="Kiểm tra máy chủ")
def kiem_tra_may_chu() -> dict[str, str]:
    return {"thong_bao": "Máy chủ GymTrack đang hoạt động."}
