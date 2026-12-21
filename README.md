# GymTrack

**RESTful API quản lý phòng gym** · Đồ án cuối kỳ môn Kỹ thuật lập trình Python

GymTrack hướng đến quản lý hội viên, gói tập và hoạt động tại phòng gym cho hai vai trò Admin và Member. Nhóm xây dựng API bằng Python, dùng dữ liệu tiếng Việt có dấu và tiền VND. Phạm vi đồ án không gồm frontend.

> **Trạng thái hiện tại** — Bộ khung để hai thành viên tự lập trình. Máy chủ chỉ có `GET /` cùng tài liệu tự động của FastAPI. Chưa có kết nối SQLite, bảng dữ liệu, tài khoản, API nghiệp vụ, kiểm thử nghiệp vụ hay Postman Collection. Các hợp đồng và sơ đồ dữ liệu là bản thiết kế để nhóm rà soát.

[Phân công và tiến độ](PHAN_CONG.md) · [Danh sách API](docs/API.md) · [Bảy bảng và ERD](docs/DATABASE.md) · [Quy trình GitHub](docs/GIT_WORKFLOW.md)

## Thành viên và điểm bắt đầu

| Thành viên | Vai trò | Việc có thể bắt đầu song song |
|---|---|---|
| [Phan Đắc Thành](docs/THANH.md) | Nhóm trưởng, phụ trách hội viên và tập luyện | Mô hình hội viên, dữ liệu hồ sơ theo quyền, ca thử check-in và bảo lưu. |
| [Thịnh](docs/THINH.md) | Thành viên, phụ trách quản trị và dữ liệu | Lược đồ SQLite, ràng buộc, kết nối và dữ liệu tài khoản. |

Trước khi ghép mã, thống nhất ID hồ sơ, vai trò, trạng thái, cách đọc hạn gói và phản hồi lỗi theo [hợp đồng dự kiến](docs/API.md).

## Chạy bộ khung bằng PowerShell

Cần Python 3.10 trở lên. Mở **GymTrack** trong Visual Studio Code. Terminal phải ở thư mục chứa `requirements.txt` và thư mục `app`.

### 1. Tạo môi trường ảo

```powershell
py -3 --version
py -3 -m venv .venv
```

Nếu máy dùng lệnh `python`, thay `py -3` bằng `python` sau khi kiểm tra phiên bản. Trong VS Code, chọn **Python: Select Interpreter** rồi chọn `.venv\Scripts\python.exe`.

### 2. Cài thư viện

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Các lệnh dùng trực tiếp Python của môi trường ảo nên có thể bỏ qua bước kích hoạt. Nếu muốn kích hoạt trong PowerShell, chạy `.\.venv\Scripts\Activate.ps1`.

### 3. Khởi động Uvicorn

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Giữ terminal mở khi thử API. Dừng bằng **Ctrl+C**. Nếu cổng 8000 bận, thêm `--port 8001` vào lệnh chạy và sửa cổng ở các URL bên dưới.

### 4. Kiểm tra bằng trình duyệt hoặc Postman

| Địa chỉ khi máy chủ đang chạy | Kết quả cần thấy |
|---|---|
| [GET /](http://127.0.0.1:8000/) | HTTP 200 và thông báo JSON bên dưới |
| [Swagger UI](http://127.0.0.1:8000/docs) | Một thao tác `GET /` |
| [OpenAPI](http://127.0.0.1:8000/openapi.json) | Mô tả đường dẫn đã đăng ký |

Trong Postman, tạo yêu cầu GET tới `http://127.0.0.1:8000/`, chọn **No Auth**, không gửi body và nhấn **Send**.

```json
{"thong_bao":"Máy chủ GymTrack đang hoạt động."}
```

Các URL `/api/...` trong bản thiết kế hiện trả 404. Không cần tạo database hay tài khoản để kiểm tra máy chủ.

## Công nghệ

- Python 3.10 trở lên, FastAPI, Pydantic và Uvicorn. Thư viện cài đặt được liệt kê trong [requirements.txt](requirements.txt).
- SQLite qua `sqlite3` của Python cho phần lưu trữ dự kiến.
- Postman và Swagger UI để thử API. Git, GitHub và Visual Studio Code để cộng tác.

## Chức năng dự kiến

| Nhóm | Phạm vi |
|---|---|
| Tài khoản | Đăng ký Member, đăng nhập, xác thực và phân quyền. |
| Hồ sơ | Admin quản lý hội viên. Member xem, sửa thông tin cá nhân và xem gói hiện tại. |
| Gói tập | Xem danh mục, thêm, sửa, xóa, mua, gia hạn và ghi nhận thanh toán tại quầy. |
| Hoạt động | Kiểm tra điều kiện vào tập, chống check-in trùng và xem lịch sử. |
| Bảo lưu | Gửi đơn, duyệt, từ chối và điều chỉnh hạn gói. |
| Thống kê | Chuyên cần theo tháng, doanh thu theo tháng và danh sách hội viên sắp hết hạn. |

## Cấu trúc thư mục

```text
GymTrack/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database/     connection.py, schema.sql
│   ├── models/       7 mô hình dữ liệu
│   ├── schemas/      Dữ liệu vào và ra dự kiến
│   ├── routers/      Các nhóm API dự kiến
│   ├── services/     Nghiệp vụ cần triển khai
│   └── utils/        Tiện ích chung khi cần
├── tests/            test_thanh.py, test_thinh.py
├── docs/             THANH.md, THINH.md, DATABASE.md, API.md, GIT_WORKFLOW.md
├── postman/          .gitkeep
├── .gitignore
├── requirements.txt
├── README.md
└── PHAN_CONG.md
```

Mỗi gói Python có `__init__.py`. [Bảng phân công](PHAN_CONG.md) liệt kê từng tệp và người phụ trách. Thống kê chuyên cần dùng `chuyen_can.py` và `chuyen_can_service.py`. Doanh thu và hạn gói dùng `thong_ke.py` và `thong_ke_service.py`.

## Cách tổ chức mã dự kiến

1. **Router** tiếp nhận HTTP, xác định quyền và gọi dịch vụ. **Schema** mô tả dữ liệu hợp lệ và hình dạng JSON trả về.
2. **Service** phối hợp các bước nghiệp vụ và giao dịch. **Model** biểu diễn đối tượng, trạng thái và quy tắc bằng lớp Python.
3. **Database** phụ trách kết nối và cấu trúc lưu trữ. Tách lớp dữ liệu khỏi xử lý HTTP để dễ kiểm thử và giải thích theo tư tưởng MVC. JSON là phần kết quả trình bày cho ứng dụng gọi API.

Chỉ đăng ký router sau khi có chức năng thật và đã kiểm tra. Xem [hướng dẫn Thành](docs/THANH.md) hoặc [hướng dẫn Thịnh](docs/THINH.md) để chọn việc tiếp theo.
