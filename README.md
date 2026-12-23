# GymTrack

RESTful API quản lý phòng gym cho đồ án IE221 · Kỹ thuật lập trình Python. Phan Đắc Thành phụ trách hội viên và tích hợp. Dương Gia Thịnh phụ trách cơ sở dữ liệu, xác thực, gói tập và thu tiền.

**Bản 0.3.0** có 24 thao tác nghiệp vụ và đường dẫn kiểm tra máy chủ `GET /`. Các API bổ sung của bản này chưa được nghiệm thu.

## Cài đặt với PowerShell

Dùng Python 3.10 trở lên tại thư mục có requirements.txt. Chỉ tạo môi trường khi chưa có .venv.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Mở [Swagger UI](http://127.0.0.1:8000/docs) hoặc [OpenAPI](http://127.0.0.1:8000/openapi.json). Cơ sở dữ liệu mặc định là gymtrack.db. Đặt biến môi trường GYMTRACK_DB trước khi chạy để chọn tệp khác. Lệnh khởi động tạo các bảng còn thiếu. Giữ tệp dữ liệu ở máy cá nhân.

## Quyền và nghiệp vụ

| Nhóm | Mã | Quyền |
|---|---|---|
| Đăng ký, đăng nhập | T01–T02 | Công khai, đăng ký chỉ tạo Member |
| Hồ sơ và trạng thái | H01–H03 | Admin |
| Hồ sơ và gói cá nhân | H04–H06 | Member |
| Danh mục gói tập | G01–G05 | Xem công khai, Admin thêm, sửa, xóa |
| Bán gói, gia hạn và tra phiếu | D01–D03 | Admin |
| Vào tập, xem lịch sử | C01–C02 | Member |
| Bảo lưu | B01–B03 | Member gửi, Admin xem và xử lý |
| Chuyên cần, doanh thu và sắp hết hạn | CC01, K01–K02 | Member xem số buổi cá nhân, Admin xem hai báo cáo còn lại |

Tạo Admin một lần bằng `.\.venv\Scripts\python.exe -m app.database.tao_admin quanly`. Đăng nhập tại T02 rồi đưa giá trị access_token vào Authorize của Swagger. Không chia sẻ token, mật khẩu hoặc tệp SQLite.

## Tài liệu

- [Phân công](PHAN_CONG.md) · [API và ví dụ JSON](docs/API.md) · [7 bảng và ERD](docs/DATABASE.md)
- [Bàn giao, sơ đồ lớp và kịch bản demo](docs/BAN_GIAO.md) · [Postman Collection](postman/GymTrack.postman_collection.json)
- [Phần của Thành](docs/THANH.md) · [Phần của Thịnh](docs/THINH.md) · [Quy trình Git](docs/GIT_WORKFLOW.md)
