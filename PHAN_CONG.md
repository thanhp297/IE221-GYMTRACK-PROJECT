# GymTrack · Phân công đồ án

[Hướng dẫn Thành](docs/THANH.md) · [Hướng dẫn Thịnh](docs/THINH.md) · [Hợp đồng API](docs/API.md) · [Thiết kế dữ liệu](docs/DATABASE.md) · [GitHub](docs/GIT_WORKFLOW.md)

## 1. Thông tin đề tài

**GymTrack – RESTful API quản lý phòng gym** là đồ án cuối kỳ môn Kỹ thuật lập trình Python. Nhóm tự xây dựng phần máy chủ, dùng Swagger UI và Postman để trình diễn. Phạm vi không gồm frontend.

## 2. Thành viên

| Thành viên | Vai trò | Nhánh làm việc |
|---|---|---|
| Phan Đắc Thành | Nhóm trưởng, phụ trách hội viên và hoạt động tập luyện | `thanh/hoi-vien` |
| Thịnh | Thành viên, phụ trách quản trị và cơ sở dữ liệu | `thinh/quan-tri` |

## 3. Mục tiêu

- Mô tả được vòng đời một hội viên từ mở tài khoản, mua gói đến vào tập, nghỉ và gia hạn.
- Phân quyền Admin và Member. Minh họa đủ GET, POST, PUT, DELETE, cả luồng thành công và ngoại lệ.
- Lưu dữ liệu tiếng Việt có dấu trên 7 bảng SQLite, ghi nhận và đối chiếu tiền bằng VND.
- Dùng lớp Python để mô hình hóa đối tượng và quy tắc. Tách xử lý HTTP, nghiệp vụ, dữ liệu và cách trình bày JSON theo tư tưởng MVC. Mỗi người giải thích được phần của mình và điểm nối với người kia.

## 4. Công nghệ

| Công cụ | Vai trò |
|---|---|
| Python 3.10 trở lên, Visual Studio Code | Lập trình, đọc mã, gỡ lỗi |
| FastAPI, Pydantic, Uvicorn | Định tuyến, kiểm tra dữ liệu, phục vụ HTTP |
| SQLite qua `sqlite3` | Lưu dữ liệu và quản lý giao dịch |
| Postman, Swagger UI | Kiểm thử và đối chiếu hợp đồng |
| Git, GitHub | Quản lý phiên bản, Pull Request và review chéo |

## 5. Phân công tổng quan

Mục tiêu là **50/50 theo khối lượng và độ phức tạp**. Điểm dưới đây là trọng số tương đối của từng nhóm việc, gồm cả kiểm thử liên quan. Đây là cơ sở để điều chỉnh khi review, không dùng để đo thời gian.

| Nhóm việc | Thành | Điểm | Thịnh | Điểm |
|---|---|---:|---|---:|
| Nền tảng | Hồ sơ, trạng thái và quyền sửa | 9 | Thiết kế, kết nối và ràng buộc 7 bảng | 10 |
| Luồng sử dụng | Gói hiện tại, điều kiện check-in và lịch sử | 11 | Tài khoản, phiên và phân quyền | 10 |
| Giao dịch | Gửi, xét duyệt bảo lưu và điều chỉnh hạn | 12 | CRUD gói, mua, gia hạn và thu tiền | 15 |
| Báo cáo dữ liệu | Chuyên cần và kiểm thử biên tháng | 5 | Doanh thu và danh sách sắp hết hạn | 6 |
| Tích hợp và bàn giao | Tích hợp router, Collection, sơ đồ lớp, Word và PDF | 13 | Chuẩn bị dữ liệu kiểm thử, ERD và slide | 9 |
| **Tổng** | **12 API nghiệp vụ** | **50** | **12 API nghiệp vụ** | **50** |

Thành chịu thêm phần tích hợp và tổng hợp báo cáo. Thịnh phụ trách hạ tầng dữ liệu dùng chung và các giao dịch thu tiền. Cả hai cùng kiểm tra lại trọng số nếu quy tắc thay đổi hoặc một bên bị chặn.

## 6. Phân công chi tiết

| Người | Mã | Đầu việc và kết quả cần bàn giao |
|---|---|---|
| Thành | H01–H03 | Admin xem danh sách, xem chi tiết, cập nhật hồ sơ và khóa hoặc mở lại hội viên. |
| Thành | H04–H06 | Member xem và sửa hồ sơ riêng, xem gói hiện tại kèm đơn bảo lưu, xử lý trường hợp chưa mua gói. |
| Thành | C01–C02 | Kiểm tra trạng thái, thời hạn, kỳ nghỉ, chống trùng trong ngày và hiển thị lịch sử cá nhân. |
| Thành | B01–B03 | Gửi đơn, xem danh sách, duyệt hoặc từ chối. Khi duyệt chỉ cộng ngày nghỉ một lần. |
| Thành | CC01 | Đếm buổi theo tháng của Member, đối chiếu với lịch sử. |
| Thành | Kiểm thử và tài liệu | Tự kiểm thử phần mình, quản lý Collection chung, vẽ sơ đồ lớp, tổng hợp báo cáo Word và PDF. |
| Thịnh | SQLite | Thiết kế bảy bảng, khóa và ràng buộc, quản lý kết nối, giao dịch và dữ liệu thử riêng. |
| Thịnh | T01–T02 | Đăng ký Member cùng hồ sơ, đăng nhập, cấp và xác minh phiên, kiểm tra vai trò. |
| Thịnh | G01–G05 | Xem, thêm, sửa, xóa gói. Bảo vệ gói đã bán và giá trị giao dịch cũ. |
| Thịnh | D01–D03 | Đăng ký và gia hạn gói, ghi nhận thanh toán tại quầy cùng giao dịch, đối chiếu phiếu. |
| Thịnh | K01–K02 | Tính doanh thu từ phiếu và lọc hội viên sắp hết hạn theo hạn thực tế. |
| Thịnh | Kiểm thử và tài liệu | Tự kiểm thử phần mình, chuyển ca Postman cho Thành, hoàn thiện ERD và tổng hợp slide. |

## 7. Người phụ trách từng tệp

Bảng dưới ghi nhận phân công ban đầu. Các tệp bổ sung của Thành gồm tests/test_hoi_vien.py, tests/test_api_hoi_vien.py, tài liệu bàn giao, sơ đồ lớp và Collection. Xem [bàn giao](docs/BAN_GIAO.md). Mỗi tệp có một người phụ trách chính. Người còn lại góp ý qua Pull Request. Việc phụ trách `__init__.py` chỉ áp dụng cho chính tệp đó.

| Tệp nguồn | Phụ trách | Phạm vi |
|---|---|---|
| [`app/__init__.py`](app/__init__.py) | Thành | Gói ứng dụng GymTrack |
| [`app/database/__init__.py`](app/database/__init__.py) | Thịnh | Kết nối và lược đồ SQLite |
| [`app/database/connection.py`](app/database/connection.py) | Thịnh | Kết nối SQLite |
| [`app/database/schema.sql`](app/database/schema.sql) | Thịnh | Lược đồ bảy bảng và ràng buộc |
| [`app/main.py`](app/main.py) | Thành | Cấu hình FastAPI, GET / và tích hợp sau review |
| [`app/models/__init__.py`](app/models/__init__.py) | Thịnh | Các lớp mô tả dữ liệu và quy tắc của đối tượng |
| [`app/models/bao_luu.py`](app/models/bao_luu.py) | Thành | Mô hình đơn bảo lưu |
| [`app/models/check_in.py`](app/models/check_in.py) | Thành | Mô hình buổi tập |
| [`app/models/dang_ky_goi_tap.py`](app/models/dang_ky_goi_tap.py) | Thịnh | Mô hình đăng ký và thời hạn gói |
| [`app/models/goi_tap.py`](app/models/goi_tap.py) | Thịnh | Mô hình gói tập |
| [`app/models/hoi_vien.py`](app/models/hoi_vien.py) | Thành | Mô hình hội viên |
| [`app/models/tai_khoan.py`](app/models/tai_khoan.py) | Thịnh | Mô hình tài khoản |
| [`app/models/thanh_toan.py`](app/models/thanh_toan.py) | Thịnh | Mô hình phiếu thu |
| [`app/routers/__init__.py`](app/routers/__init__.py) | Thành | Các nhóm đường dẫn FastAPI |
| [`app/routers/auth.py`](app/routers/auth.py) | Thịnh | API tài khoản (T01–T02) |
| [`app/routers/bao_luu.py`](app/routers/bao_luu.py) | Thành | API bảo lưu (B01–B03) |
| [`app/routers/check_in.py`](app/routers/check_in.py) | Thành | API check-in (C01–C02) |
| [`app/routers/chuyen_can.py`](app/routers/chuyen_can.py) | Thành | API chuyên cần (CC01) |
| [`app/routers/goi_tap.py`](app/routers/goi_tap.py) | Thịnh | API gói tập và thu tiền tại quầy (G01–G05, D01–D03) |
| [`app/routers/hoi_vien.py`](app/routers/hoi_vien.py) | Thành | API hội viên (H01–H06) |
| [`app/routers/thong_ke.py`](app/routers/thong_ke.py) | Thịnh | API doanh thu và gói sắp hết hạn (K01–K02) |
| [`app/schemas/__init__.py`](app/schemas/__init__.py) | Thành | Cấu trúc dữ liệu gửi và nhận qua API |
| [`app/schemas/bao_luu.py`](app/schemas/bao_luu.py) | Thành | Dữ liệu yêu cầu và xét duyệt bảo lưu |
| [`app/schemas/goi_tap.py`](app/schemas/goi_tap.py) | Thịnh | Dữ liệu gói tập, phiếu thu và báo cáo quản trị |
| [`app/schemas/hoi_vien.py`](app/schemas/hoi_vien.py) | Thành | Dữ liệu hồ sơ và hoạt động hội viên |
| [`app/schemas/tai_khoan.py`](app/schemas/tai_khoan.py) | Thịnh | Dữ liệu đăng ký và đăng nhập |
| [`app/services/__init__.py`](app/services/__init__.py) | Thịnh | Xử lý nghiệp vụ của từng nhóm chức năng |
| [`app/services/auth_service.py`](app/services/auth_service.py) | Thịnh | Nghiệp vụ tài khoản (T01–T02) |
| [`app/services/bao_luu_service.py`](app/services/bao_luu_service.py) | Thành | Nghiệp vụ bảo lưu (B01–B03) |
| [`app/services/check_in_service.py`](app/services/check_in_service.py) | Thành | Nghiệp vụ check-in (C01–C02) |
| [`app/services/chuyen_can_service.py`](app/services/chuyen_can_service.py) | Thành | Nghiệp vụ chuyên cần (CC01) |
| [`app/services/goi_tap_service.py`](app/services/goi_tap_service.py) | Thịnh | Nghiệp vụ gói tập và thu tiền tại quầy (G01–G05, D01–D03) |
| [`app/services/hoi_vien_service.py`](app/services/hoi_vien_service.py) | Thành | Nghiệp vụ hội viên (H01–H06) |
| [`app/services/thong_ke_service.py`](app/services/thong_ke_service.py) | Thịnh | Nghiệp vụ doanh thu và gói sắp hết hạn (K01–K02) |
| [`app/utils/__init__.py`](app/utils/__init__.py) | Thịnh | Tiện ích dùng chung khi cần |
| [`tests/__init__.py`](tests/__init__.py) | Thành | Kiểm thử của hai thành viên |
| [`tests/test_thanh.py`](tests/test_thanh.py) | Thành | Kiểm thử phần hội viên |
| [`tests/test_thinh.py`](tests/test_thinh.py) | Thịnh | Kiểm thử phần quản trị |

| Tệp hỗ trợ | Phụ trách | Cách phối hợp |
|---|---|---|
| [requirements.txt](requirements.txt), [.gitignore](.gitignore) | Thịnh | Báo cho Thành trước khi thay đổi môi trường. |
| [README.md](README.md), [PHAN_CONG.md](PHAN_CONG.md), [GIT_WORKFLOW.md](docs/GIT_WORKFLOW.md) | Thành | Hai người rà soát khi đổi quy trình. |
| [API.md](docs/API.md) | Thành | Thịnh đề xuất thay đổi của phần quản trị, hai người cùng chốt. |
| [DATABASE.md](docs/DATABASE.md) | Thịnh | Thành rà soát mô hình hội viên, lịch sử, bảo lưu. |
| [THANH.md](docs/THANH.md), [THINH.md](docs/THINH.md) | Thành, Thịnh tương ứng | Mỗi người cập nhật checklist của mình. |
| [postman/.gitkeep](postman/.gitkeep) và [Collection](postman/GymTrack.postman_collection.json) | Thành | Thịnh cung cấp yêu cầu mẫu và kết quả mong đợi. |

**Tách thống kê** — Thành chỉ sửa cặp `chuyen_can` cho chuyên cần. Thịnh chỉ sửa cặp `thong_ke` cho doanh thu và gói sắp hết hạn. Thành ghép từng router vào `main.py` sau khi chức năng tương ứng đã chạy và được review.

## 8. Danh sách API

Mã trong bảng liên kết đến dữ liệu vào, phản hồi và lỗi dự kiến. `GET /` là đường dẫn kiểm tra máy chủ, không tính vào phần nghiệp vụ.

### Thành

| Mã | Phương thức và URL | Quyền | Chức năng |
|---|---|---|---|
| [H01](docs/API.md#h01) | `GET /api/hoi-vien` | Admin | Liệt kê hội viên |
| [H02](docs/API.md#h02) | `GET /api/hoi-vien/{id}` | Admin | Xem chi tiết hội viên |
| [H03](docs/API.md#h03) | `PUT /api/hoi-vien/{id}` | Admin | Cập nhật hồ sơ và trạng thái |
| [H04](docs/API.md#h04) | `GET /api/toi` | Member | Xem hồ sơ cá nhân |
| [H05](docs/API.md#h05) | `PUT /api/toi` | Member | Cập nhật hồ sơ cá nhân |
| [H06](docs/API.md#h06) | `GET /api/toi/goi-tap` | Member | Xem gói hiện tại và đơn bảo lưu |
| [C01](docs/API.md#c01) | `POST /api/check-in` | Member | Ghi nhận một buổi tập |
| [C02](docs/API.md#c02) | `GET /api/check-in` | Member | Xem lịch sử tập cá nhân |
| [B01](docs/API.md#b01) | `POST /api/bao-luu` | Member | Gửi yêu cầu bảo lưu |
| [B02](docs/API.md#b02) | `GET /api/bao-luu` | Admin | Xem danh sách đơn |
| [B03](docs/API.md#b03) | `PUT /api/bao-luu/{id}` | Admin | Duyệt hoặc từ chối bảo lưu |
| [CC01](docs/API.md#cc01) | `GET /api/thong-ke/chuyen-can` | Member | Thống kê chuyên cần cá nhân |

### Thịnh

| Mã | Phương thức và URL | Quyền | Chức năng |
|---|---|---|---|
| [T01](docs/API.md#t01) | `POST /api/dang-ky` | Công khai | Đăng ký tài khoản |
| [T02](docs/API.md#t02) | `POST /api/dang-nhap` | Công khai | Đăng nhập |
| [G01](docs/API.md#g01) | `GET /api/goi-tap` | Công khai | Xem danh mục gói tập |
| [G02](docs/API.md#g02) | `GET /api/goi-tap/{id}` | Công khai | Xem một gói tập |
| [G03](docs/API.md#g03) | `POST /api/goi-tap` | Admin | Thêm gói tập |
| [G04](docs/API.md#g04) | `PUT /api/goi-tap/{id}` | Admin | Cập nhật gói tập |
| [G05](docs/API.md#g05) | `DELETE /api/goi-tap/{id}` | Admin | Xóa gói chưa bán |
| [D01](docs/API.md#d01) | `POST /api/dang-ky-goi` | Admin | Đăng ký gói và ghi nhận tiền tại quầy |
| [D02](docs/API.md#d02) | `POST /api/dang-ky-goi/{id}/gia-han` | Admin | Gia hạn và ghi nhận tiền tại quầy |
| [D03](docs/API.md#d03) | `GET /api/thanh-toan/{ma_phieu}` | Admin | Tra cứu phiếu thu |
| [K01](docs/API.md#k01) | `GET /api/thong-ke/doanh-thu` | Admin | Thống kê doanh thu theo tháng |
| [K02](docs/API.md#k02) | `GET /api/thong-ke/sap-het-han` | Admin | Liệt kê hội viên sắp hết hạn |

## 9. Công việc chung

- [ ] Chốt thiết kế dữ liệu, quan hệ, kiểu ngày, đơn vị VND và quy ước khoảng hiệu lực.
- [ ] Chốt URL, trường JSON, lỗi, cách xác thực và dữ liệu danh tính cung cấp cho router.
- [ ] Review chéo, tích hợp từng nhóm API, kiểm thử toàn hệ thống bằng Postman.
- [ ] Mỗi người viết nội dung báo cáo phần mình, đối chiếu sơ đồ với mã và tập demo, phản biện.

## 10. Thứ tự triển khai

| Giai đoạn | Thành | Thịnh | Điều kiện chuyển tiếp |
|---|---|---|---|
| 1. Chốt thiết kế | Rà soát hồ sơ và luồng hội viên | Rà soát bảng, khóa, vai trò và phiếu | Thống nhất hợp đồng giữa hai nhánh. |
| 2. Làm song song | Mô hình, schema hồ sơ, bảo lưu và ca kiểm thử | Lược đồ, kết nối SQLite, mô hình tài khoản | Kiểm tra riêng được dữ liệu đầu vào và ràng buộc. |
| 3. Nối tài khoản | Quản lý hồ sơ và quyền sửa | Đăng ký, đăng nhập, phân quyền và CRUD gói | Member xem được hồ sơ, Admin quản lý được gói. |
| 4. Nối giao dịch | Gói hiện tại, check-in và lịch sử | Bán gói, gia hạn, phiếu thu | Một hội viên mua gói và check-in đúng một lần trong ngày. |
| 5. Hoàn thiện nghiệp vụ | Bảo lưu, tính lại hạn và chuyên cần | Doanh thu, sắp hết hạn và kiểm tra sau đổi hạn | Báo cáo khớp dữ liệu và xử lý được thao tác lặp. |
| 6. Nghiệm thu | Collection, sơ đồ lớp và báo cáo | ERD, dữ liệu demo và slide | Chạy lại từ môi trường sạch, cả hai bảo vệ được luồng chung. |

## 11. Phụ thuộc giữa các nhiệm vụ

| Bên cung cấp | Điểm bàn giao | Bên sử dụng |
|---|---|---|
| Thành | Trường `ho_ten`, điện thoại tùy chọn, trạng thái ban đầu của hồ sơ | Thịnh tạo đúng hồ sơ khi đăng ký T01. |
| Thịnh | Kết nối theo yêu cầu, danh tính gồm `tai_khoan_id`, `vai_tro` và `hoi_vien_id` nếu là Member | Thành gắn quyền vào hồ sơ, check-in và bảo lưu. |
| Thịnh | Đăng ký còn hạn, cách đọc và cập nhật `den_ngay` trong giao dịch hiện tại | Thành dùng cho H06, C01 và B03, tránh tự ghi đè hạn bằng dữ liệu cũ. |
| Thành | Kết quả duyệt, từ chối và ngày cuối sau khi cộng bù | Thịnh kiểm tra gia hạn và K02 khi có bảo lưu. |
| Cả hai | Mẫu dữ liệu, quyền và ca lỗi theo mã API | Thành tích hợp Collection, cả hai chạy lại và xác nhận. |

## 12. Tiêu chí nghiệm thu

- Môi trường mới chạy được theo README. OpenAPI liệt kê đúng các API đã tích hợp. Dữ liệu tiếng Việt có dấu và số tiền nguyên VND hiển thị đúng.
- Có đủ 7 bảng, khóa và quan hệ khớp ERD. Hai tài khoản Member không xem hoặc sửa chéo hồ sơ. Kiểm tra được cả 401 và 403.
- Kiểm tra đủ bốn phương thức HTTP. Thử sai dữ liệu, ID thiếu, thao tác trùng và lỗi giao dịch. Không để lại bản ghi dở dang.
- Check-in trùng chỉ có một lượt. Đơn đã xử lý không tăng hạn lần nữa. Gia hạn và bảo lưu giữ đúng tổng số ngày. Doanh thu vẫn đúng sau khi đổi giá.
- Đối chiếu lịch sử với chuyên cần, phiếu thu với doanh thu và gói hiện tại với danh sách sắp hết hạn. Chạy lại được bằng Postman với dữ liệu thử riêng.
- Mỗi người chỉ rõ trách nhiệm của lớp, router, schema và service trên sơ đồ, giải thích một luồng thành công và một ngoại lệ.

## 13. Checklist nghiệm thu đồ án

- [x] Có bộ khung thư mục, cấu hình FastAPI và `GET /`.
- [x] Có bản dự thảo phân công, hợp đồng API và ERD để nhóm rà soát.
- [ ] Cả hai phê duyệt thiết kế và quy ước chung.
- [ ] Thịnh hoàn thành SQLite, tài khoản và phân quyền.
- [x] Thành hoàn thành hồ sơ và gói hiện tại (bản 0.2.0).
- [ ] Thịnh hoàn thành CRUD gói, mua, gia hạn và phiếu thu.
- [x] Thành viết mã check-in, lịch sử, bảo lưu và chuyên cần.
- [ ] Nghiệm thu bản 0.3.0 và ghi kết quả thực tế.
- [ ] Thịnh hoàn thành doanh thu và danh sách sắp hết hạn.
- [ ] Mỗi người hoàn thành kiểm thử cá nhân và review phần của bạn cùng nhóm.
- [ ] Tích hợp, chạy Collection, sửa lỗi và lưu bằng chứng kiểm thử.
- [ ] Cập nhật sơ đồ lớp, ERD, báo cáo Word, PDF và slide theo mã cuối cùng.
- [ ] Chạy thử demo và chuẩn bị trả lời phản biện.

## 14. Quy trình GitHub

1. Sau khi có repository chung, mỗi người đồng bộ `main` và làm việc trên nhánh cá nhân.
2. Commit theo một thay đổi dễ kiểm tra. Ghi mã API liên quan trong mô tả Pull Request.
3. Người còn lại review, chạy lại ca thử và góp ý. Tác giả giải quyết xung đột cùng người phụ trách tệp.
4. Sau khi đạt tiêu chí, merge vào `main` và đồng bộ về cả hai nhánh. Xem [hướng dẫn lệnh Git](docs/GIT_WORKFLOW.md).

## 15. Báo cáo và thuyết trình

| Thành viên | Báo cáo và sản phẩm | Phần trình bày |
|---|---|---|
| Thành | Viết phần hội viên, minh họa OOP và phân tách trách nhiệm, sơ đồ lớp, bằng chứng Postman. Tổng hợp Word và xuất PDF. | Demo hồ sơ, check-in trùng, bảo lưu và số buổi theo tháng. |
| Thịnh | Viết phần SQLite, xác thực, gói và doanh thu. Cập nhật ERD và tổng hợp slide từ nội dung hai người. | Demo đăng ký, phân quyền, thu tiền, gia hạn và đối chiếu doanh thu. |
| Cả hai | Kiểm tra tên trường, sơ đồ, ảnh minh họa và kết quả khớp phiên bản nộp. | Nối hai phần bằng cùng một hội viên. Đổi vai đặt câu hỏi về lỗi và tính toàn vẹn dữ liệu. |

