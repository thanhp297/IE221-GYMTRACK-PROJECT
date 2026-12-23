# Thịnh · Quản trị và cơ sở dữ liệu

[Phân công](../PHAN_CONG.md) · [API](API.md) · [Dữ liệu](DATABASE.md) · [Hướng dẫn Thành](THANH.md) · [GitHub](GIT_WORKFLOW.md)

Bạn phụ trách nhánh `thinh/quan-tri`. Mục tiêu là cung cấp kết nối và danh tính cho hai nhánh, bảo đảm mỗi lần bán hoặc gia hạn có chứng từ tương ứng và báo cáo phản ánh đúng số tiền đã thu.

> SQLite, phân quyền và 12 API quản trị đã có mã và kiểm thử riêng. Các API chỉ gọi được từ máy chủ sau khi Thành ghép router vào `app/main.py`, xem [phần bàn giao](#bàn-giao-cho-thành).

## Bắt đầu độc lập

1. Đối chiếu [bảy bảng và ERD](DATABASE.md) với các trường trong [API](API.md). Chốt trước với Thành khóa liên kết tài khoản, trạng thái hồ sơ, ngày cuối hiệu lực và quyền truy cập.
2. Bắt đầu từ `app/database/schema.sql` và `app/database/connection.py`. Lập danh sách ràng buộc kiểm tra được ở từng bảng và điều kiện cần đọc nhiều bảng. Dự kiến cách thử trên dữ liệu tạm độc lập.
3. Chọn cách cấp kết nối cho từng yêu cầu. Ghi rõ bên mở, đóng và chịu trách nhiệm hoàn tác giao dịch. Thông báo giao diện cho Thành ngay khi thống nhất.
4. Phác thảo mô hình tài khoản, gói tập, đăng ký, thanh toán và dữ liệu đăng nhập, chưa cần chờ router hội viên. Chuẩn bị các ca thử giá, hạn, phiếu và phân quyền.

## Tệp do Thịnh phụ trách

| Tệp | Trách nhiệm |
|---|---|
| [`app/database/__init__.py`](../app/database/__init__.py) | Kết nối và lược đồ SQLite |
| [`app/database/connection.py`](../app/database/connection.py) | Kết nối SQLite |
| [`app/database/schema.sql`](../app/database/schema.sql) | Lược đồ bảy bảng và ràng buộc |
| [`app/models/__init__.py`](../app/models/__init__.py) | Các lớp mô tả dữ liệu và quy tắc của đối tượng |
| [`app/models/dang_ky_goi_tap.py`](../app/models/dang_ky_goi_tap.py) | Mô hình đăng ký và thời hạn gói |
| [`app/models/goi_tap.py`](../app/models/goi_tap.py) | Mô hình gói tập |
| [`app/models/tai_khoan.py`](../app/models/tai_khoan.py) | Mô hình tài khoản |
| [`app/models/thanh_toan.py`](../app/models/thanh_toan.py) | Mô hình phiếu thu |
| [`app/routers/auth.py`](../app/routers/auth.py) | API tài khoản (T01–T02) |
| [`app/routers/goi_tap.py`](../app/routers/goi_tap.py) | API gói tập và thu tiền tại quầy (G01–G05, D01–D03) |
| [`app/routers/thong_ke.py`](../app/routers/thong_ke.py) | API doanh thu và gói sắp hết hạn (K01–K02) |
| [`app/schemas/goi_tap.py`](../app/schemas/goi_tap.py) | Dữ liệu gói tập, phiếu thu và báo cáo quản trị |
| [`app/schemas/tai_khoan.py`](../app/schemas/tai_khoan.py) | Dữ liệu đăng ký và đăng nhập |
| [`app/services/__init__.py`](../app/services/__init__.py) | Xử lý nghiệp vụ của từng nhóm chức năng |
| [`app/services/auth_service.py`](../app/services/auth_service.py) | Nghiệp vụ tài khoản (T01–T02) |
| [`app/services/goi_tap_service.py`](../app/services/goi_tap_service.py) | Nghiệp vụ gói tập và thu tiền tại quầy (G01–G05, D01–D03) |
| [`app/services/thong_ke_service.py`](../app/services/thong_ke_service.py) | Nghiệp vụ doanh thu và gói sắp hết hạn (K01–K02) |
| [`app/utils/__init__.py`](../app/utils/__init__.py) | Tiện ích dùng chung khi cần |
| [`tests/test_thinh.py`](../tests/test_thinh.py) | Kiểm thử phần quản trị |

Thịnh còn phụ trách [requirements.txt](../requirements.txt), [.gitignore](../.gitignore), [DATABASE.md](DATABASE.md) và hướng dẫn cá nhân này. Giữ ERD và từ điển dữ liệu đồng bộ khi sửa lược đồ.

## Tệp phối hợp và thứ tự tích hợp

| Thứ tự | Việc của Thịnh | Phối hợp với Thành |
|---|---|---|
| 1 | Kiểm tra lược đồ, kết nối và giao dịch bằng dữ liệu thử. | Thành xác nhận trường trong `app/models/hoi_vien.py` và `app/schemas/hoi_vien.py`. |
| 2 | Xây dựng T01–T02 và kiểm tra quyền. Chuẩn bị riêng Admin cho môi trường thử. | Thống nhất với Thành cách `app/routers/hoi_vien.py` nhận `tai_khoan_id`, `vai_tro` và `hoi_vien_id` nếu là Member. |
| 3 | Làm G01–G05, D01–D03. Bàn giao cách tìm đăng ký và điều chỉnh ngày cuối trong cùng giao dịch. | Thành cần dữ liệu mua gói để tích hợp H06 và C01. Đợi H03 để thử tạm khóa hồ sơ hội viên qua API. |
| 4 | Tính K01 và K02, kiểm thử phiếu trùng, giá thay đổi và giao tháng. | Chờ `app/services/bao_luu_service.py` để kiểm tra K02 và D02 sau khi Thành duyệt bảo lưu. |
| 5 | Hoàn thiện kiểm thử, ERD và slide. | Chuyển thông tin router, ví dụ và ca lỗi cho Thành tích hợp trong `app/main.py`, `docs/API.md` và Collection. |

Có thể kiểm tra bán gói và báo cáo bằng dữ liệu thử riêng khi chưa tích hợp H03 hay B03. Chỉ đánh dấu luồng liên quan đã đạt sau khi chạy với phần thật của Thành. Chuyên cần do Thành quản lý trong hai tệp `chuyen_can`.

## 12 API cần xây dựng

Cột đầu dẫn đến hợp đồng chi tiết. Tham số kỳ của K01 và số ngày của K02 nằm trên query string. ID của D02 là mã đăng ký, khác với ID gói của G02.

| API | Quyền | Đầu vào | HTTP và đầu ra dự kiến |
|---|---|---|---|
| [T01](API.md#t01) · `POST /api/dang-ky` | Công khai | `ten_dang_nhap`, `mat_khau`, `ho_ten` | 201 · ID hội viên, họ tên, vai trò |
| [T02](API.md#t02) · `POST /api/dang-nhap` | Công khai | `ten_dang_nhap`, `mat_khau` | 200 · `access_token`, loại token, vai trò |
| [G01](API.md#g01) · `GET /api/goi-tap` | Công khai | Không có body | 200 · Mảng gói và giá |
| [G02](API.md#g02) · `GET /api/goi-tap/{id}` | Công khai | `id` trên URL | 200 · Gói theo ID |
| [G03](API.md#g03) · `POST /api/goi-tap` | Admin | `ten_goi`, `so_ngay`, `gia_vnd` | 201 · Gói kèm ID mới |
| [G04](API.md#g04) · `PUT /api/goi-tap/{id}` | Admin | `id` trên URL, `ten_goi`, `so_ngay`, `gia_vnd` | 200 · Gói đã sửa |
| [G05](API.md#g05) · `DELETE /api/goi-tap/{id}` | Admin | `id` trên URL | 200 · ID gói và `da_xoa` |
| [D01](API.md#d01) · `POST /api/dang-ky-goi` | Admin | `hoi_vien_id`, `goi_tap_id`, `ma_phieu`, `so_tien_vnd` | 201 · Đăng ký mới và phiếu thu |
| [D02](API.md#d02) · `POST /api/dang-ky-goi/{id}/gia-han` | Admin | `id` trên URL, `ma_phieu`, `so_tien_vnd` | 201 · Đăng ký đã đổi hạn và phiếu mới |
| [D03](API.md#d03) · `GET /api/thanh-toan/{ma_phieu}` | Admin | `ma_phieu` trên URL | 200 · Phiếu theo mã |
| [K01](API.md#k01) · `GET /api/thong-ke/doanh-thu` | Admin | `nam`, `thang` | 200 · Kỳ, số phiếu và tổng VND |
| [K02](API.md#k02) · `GET /api/thong-ke/sap-het-han` | Admin | `so_ngay` | 200 · Mảng hội viên, hạn và số ngày còn lại |

## Ngoại lệ và tiêu chí hoàn thành

| Chức năng | Trường hợp cần xử lý | Đạt khi |
|---|---|---|
| SQLite | Khóa ngoại sai, hồ sơ thứ hai của một tài khoản, cặp hội viên và ngày bị trùng | Có đúng 7 bảng. Ràng buộc được áp dụng trên mỗi kết nối, giao dịch lỗi không để lại dữ liệu dở dang. |
| Đăng ký T01 | Trùng tên kể cả khác hoa thường, tự gán Admin, thiếu họ tên, lỗi ghi hồ sơ | 409 khi trùng, 422 khi sai đầu vào. Thành công tạo đúng một Member cùng hồ sơ hoạt động. Không có mật khẩu trong phản hồi. |
| Đăng nhập và phân quyền T02 | Sai thông tin, token thiếu, cũ hoặc hết hạn, đúng phiên nhưng sai quyền | Đăng nhập lại thay phiên cũ. 401 cho phiên không hợp lệ, 403 cho sai vai trò. Router nhận đúng ID hồ sơ. |
| Danh mục G01–G05 | Xem khi rỗng, tên trùng, giá âm, thời lượng sai, ID thiếu, xóa gói đã bán | Danh mục công khai, chỉ Admin thay đổi được. 422 dữ liệu sai, 404 thiếu ID, 409 trùng hoặc có ràng buộc. Thay đổi giá không sửa phiếu cũ. |
| Bán gói D01 | Hội viên bị khóa, còn gói, sai số tiền, trùng mã phiếu, hai lần mua đồng thời | Tính đúng ngày đầu và cuối kể cả gói một ngày. Chỉ có một đăng ký còn hạn cùng một phiếu mua. Lỗi ghi phiếu thì hoàn tác đăng ký. |
| Gia hạn D02 và tra phiếu D03 | Gói hết hạn, hồ sơ bị khóa, gửi lại mã, phiếu thiếu, đã có cộng bù | Gia hạn hợp lệ giữ mã đăng ký và thêm một phiếu. 409 khi trùng hoặc hết hạn, 404 khi tra mã chưa có. Không mất phần cộng bù. |
| Doanh thu K01 | Kỳ sai, kỳ trống, đổi giá, mua và gia hạn khác kỳ | 422 kỳ sai. Đếm và cộng đúng số tiền trên phiếu theo ngày thu, kỳ trống trả 0. |
| Sắp hết hạn K02 | Gói hết hôm nay, đã hết, đúng biên N, vừa gia hạn hoặc được cộng bù | Lấy cả hai đầu khoảng, loại gói đã hết và hạn ngoài khoảng. Khoảng sai trả 422. |

## Kịch bản Postman sau khi có API

1. Đặt `base_url` là `http://127.0.0.1:8000`. Tạo Member qua T01 và lưu ID. Thử trùng tên và truyền thêm vai trò. Đăng nhập Member và Admin qua T02, lưu token vào biến cục bộ riêng. Gửi lại một yêu cầu với token cũ sau khi đăng nhập lại.
2. Gọi G01, G02 không cần token. Với **Bearer Token** của Member thử G03 để kiểm tra 403. Đổi sang Admin, tạo một gói thử, sửa rồi xóa và đọc lại để xác nhận 404. Tạo riêng một gói cho giao dịch.
3. Dùng D01 với mã phiếu mới và số tiền đúng giá. Kiểm tra D03 và H06. Thử mua thêm khi còn hạn và thử xóa gói đã bán. Cả hai phải trả 409. Đọc lại dữ liệu để xác nhận không phát sinh phiếu thừa.
4. Đổi giá bằng G04. Gia hạn qua D02 với mã phiếu mới và giá mới. Gửi lại cùng mã, kiểm tra 409, tra D03 cho cả hai phiếu và đối chiếu hạn qua H06. Dùng kiểm thử cá nhân để kiểm tra hoàn tác khi ghi phiếu thất bại.
5. Lấy K01 của kỳ thử trước và sau giao dịch. Chênh lệch phải bằng tổng phiếu mới trong kỳ. Gọi K02 với khoảng có chứa ngày cuối của một gói thử. Nhờ Thành duyệt đơn đủ để đẩy hạn ra ngoài khoảng, sau đó đối chiếu lại K02 và K01.
6. Chuyển cho Thành mã API, dữ liệu mẫu, quyền, mã HTTP, kết quả mong đợi và điều kiện cần tạo trước. Bỏ giá trị token, mật khẩu và đường dẫn máy cá nhân khỏi nội dung chia sẻ.

## Bàn giao cho Thành

**Ghép vào `app/main.py`** — tạo bảng khi khởi động, bật định dạng lỗi chung và đăng ký ba router.

```python
from contextlib import asynccontextmanager

from app.database.connection import khoi_tao_csdl
from app.routers import auth, goi_tap, thong_ke
from app.utils.loi import dang_ky_xu_ly_loi


@asynccontextmanager
async def vong_doi(_: FastAPI):
    khoi_tao_csdl()
    yield


app = FastAPI(..., lifespan=vong_doi)  # Giữ title, description, version hiện có.
dang_ky_xu_ly_loi(app)
app.include_router(auth.router)
app.include_router(goi_tap.router)
app.include_router(thong_ke.router)
```

**Dùng trong router và service của Thành**

| Cần | Cách gọi |
|---|---|
| Kết nối theo yêu cầu | Tham số `ket_noi: KetNoi`, nhập từ `app.routers.auth`. Tự mở và đóng. |
| Phân quyền | Tham số `admin: Admin` hoặc `member: Member`. Có `tai_khoan_id`, `vai_tro`, `hoi_vien_id`. Tự trả 401, 403 và 404 khi Member thiếu hồ sơ. |
| Ghi dữ liệu | `with giao_dich(ket_noi):`, tự hoàn tác khi có lỗi. Không lồng hai `giao_dich`. |
| Báo lỗi | `raise LoiNghiepVu(409, "TRUNG_LUOT", "Bạn đã check-in hôm nay.")` từ `app.utils.loi`. |
| Ngày giờ Việt Nam | `thoi_gian.hom_nay()` và `thoi_gian.bay_gio()` từ `app.utils`. |
| Gói còn hạn (H06, C01, B01) | `goi_tap_service.lay_dang_ky_con_han(ket_noi, hoi_vien_id)`, trả `None` nếu không có. |
| Cộng ngày bù (B03) | `goi_tap_service.cong_ngay_dang_ky(ket_noi, dang_ky_id, so_ngay)`, gọi trong `giao_dich` đang đổi trạng thái đơn. |

**Tạo Admin và chạy kiểm thử**

```powershell
.\.venv\Scripts\python.exe -m app.database.tao_admin quanly
.\.venv\Scripts\python.exe -m pytest tests/test_thinh.py
```

Dữ liệu nằm ở `gymtrack.db` tại thư mục gốc. Đặt biến `GYMTRACK_DB` để dùng tệp khác. Phiên đăng nhập kéo dài 8 giờ. Tiền tối đa 1.000 tỷ VND cho mỗi gói.

**Mã lỗi quản trị**

| HTTP | `ma_loi` |
|---|---|
| 401 | `CAN_DANG_NHAP`, `SAI_DANG_NHAP` |
| 403 | `SAI_QUYEN` |
| 404 | `KHONG_CO_HO_SO`, `KHONG_CO_HOI_VIEN`, `KHONG_CO_GOI`, `KHONG_CO_DANG_KY`, `KHONG_CO_PHIEU` |
| 409 | `TRUNG_TEN_DANG_NHAP`, `TRUNG_TEN_GOI`, `GOI_DA_BAN`, `HOI_VIEN_TAM_KHOA`, `CON_GOI`, `GOI_HET_HAN`, `TRUNG_PHIEU`, `SAI_SO_TIEN` |
| 422, 500 | `SAI_DU_LIEU`, `LOI_HE_THONG` |

## Checklist cá nhân

- [ ] Chốt bảy bảng và các trường giao tiếp với Thành.
- [x] Hoàn thành kết nối, khóa, ràng buộc, dữ liệu thử và kiểm tra hoàn tác.
- [x] Hoàn thành T01–T02, xác thực và phân quyền.
- [x] Hoàn thành G01–G05 và bảo vệ gói đã bán.
- [x] Hoàn thành D01–D03, đối chiếu phiếu và hạn gói.
- [ ] Hoàn thành K01–K02, kiểm tra sau gia hạn và bảo lưu.
- [ ] Viết kiểm thử trong `tests/test_thinh.py`, gửi ca Postman và review phần Thành.
- [ ] Cập nhật ERD, viết phần báo cáo cá nhân, tổng hợp slide và tập demo.

## Kiến thức Python cần nắm

- Lớp, thuộc tính, phương thức, kiểu dữ liệu, mô hình Pydantic, phân tách dữ liệu nội bộ và dữ liệu công khai.
- `sqlite3`, tham số truy vấn, khóa chính, khóa ngoại, tính duy nhất, giao dịch, quản lý tài nguyên và ngoại lệ.
- Xử lý ngày, so sánh khoảng, số nguyên VND và tổng hợp theo kỳ. Phân biệt giá hiện hành và tiền đã thu.
- Cách FastAPI cấp kết nối và danh tính theo yêu cầu. Phân biệt xác thực, phân quyền, băm mật khẩu và phiên đăng nhập.

## Câu hỏi phản biện

1. Vì sao Admin có thể không có hồ sơ, còn Member cần đúng một hồ sơ?
2. Tại sao phải kiểm tra khóa ngoại trên từng kết nối và thử cả luồng hoàn tác?
3. Vì sao đăng ký và phiếu thu cần ghi trong cùng một giao dịch?
4. Phân biệt đăng ký mới với gia hạn. Nếu mất kết nối lúc thu tiền thì kiểm tra gì trước khi gửi lại?
5. Vì sao đổi giá gói không làm thay đổi doanh thu cũ? Vì sao bảo lưu không tạo phiếu?
6. Kết quả K02 thay đổi ra sao nếu vừa gia hạn vừa được duyệt nghỉ? Khi nào trả 401 và khi nào trả 403?
