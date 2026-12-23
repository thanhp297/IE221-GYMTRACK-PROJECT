"""Lỗi nghiệp vụ và cách chuyển thành JSON theo docs/API.md."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class LoiNghiepVu(Exception):
    """Service ném lỗi này, phần xử lý chung đổi thành phản hồi HTTP."""

    def __init__(self, ma_http: int, ma_loi: str, thong_bao: str):
        super().__init__(thong_bao)
        self.ma_http = ma_http
        self.ma_loi = ma_loi
        self.thong_bao = thong_bao


def _phan_hoi(ma_http: int, ma_loi: str, thong_bao: str) -> JSONResponse:
    return JSONResponse(
        status_code=ma_http,
        content={"ma_loi": ma_loi, "thong_bao": thong_bao},
        headers={"WWW-Authenticate": "Bearer"} if ma_http == 401 else None,
    )


def dang_ky_xu_ly_loi(app: FastAPI) -> None:
    """Gọi một lần khi tạo ứng dụng."""

    @app.exception_handler(LoiNghiepVu)
    def xu_ly_loi_nghiep_vu(_: Request, loi: LoiNghiepVu) -> JSONResponse:
        return _phan_hoi(loi.ma_http, loi.ma_loi, loi.thong_bao)

    @app.exception_handler(RequestValidationError)
    def xu_ly_sai_du_lieu(_: Request, loi: RequestValidationError) -> JSONResponse:
        # Chỉ nêu tên trường. Không trả lại giá trị vì có thể chứa mật khẩu.
        truong = {str(chi_tiet["loc"][-1]) for chi_tiet in loi.errors() if chi_tiet["loc"]}
        thong_bao = f"Dữ liệu không hợp lệ: {', '.join(sorted(truong))}."
        return _phan_hoi(422, "SAI_DU_LIEU", thong_bao)

    @app.exception_handler(Exception)
    def xu_ly_loi_he_thong(_: Request, __: Exception) -> JSONResponse:
        return _phan_hoi(500, "LOI_HE_THONG", "Không thể xử lý yêu cầu.")
