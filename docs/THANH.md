# Phan Đắc Thành · Hội viên và hoạt động tập luyện

[Phân công](../PHAN_CONG.md) · [API](API.md) · [Dữ liệu](DATABASE.md) · [Hướng dẫn Thịnh](THINH.md) · [GitHub](GIT_WORKFLOW.md)

Bạn là nhóm trưởng, phụ trách nhánh `thanh/hoi-vien`. Mục tiêu của phần này là trả lời được ba câu hỏi. Ai đang sử dụng dịch vụ? Người đó có được vào tập hôm nay không? Khi nghỉ được duyệt, ngày hết hạn và thống kê thay đổi thế nào?

> Đây là hướng dẫn triển khai sau khi nhóm duyệt thiết kế. Hiện chỉ kiểm tra được `GET /`. Các API dưới đây chưa hoạt động.

## Bắt đầu độc lập

1. Đọc phần `hoi_vien`, `check_in` và `bao_luu` trong thiết kế dữ liệu. Chốt với Thịnh tên trường, ID hồ sơ khác ID tài khoản và trạng thái ban đầu khi đăng ký.
2. Bắt đầu ở `app/models/hoi_vien.py` và `app/schemas/hoi_vien.py`. Liệt kê trường được xem, trường Member được sửa, trường dành cho Admin. Xác định các trường hợp trống, sai kiểu và thừa khóa.
3. Phác thảo mô hình đơn bảo lưu và buổi tập. Lập bảng trường hợp kiểm thử theo điều kiện dưới đây. Có thể chuẩn bị yêu cầu trong Postman khi chưa có máy chủ nghiệp vụ, chưa đánh dấu đạt.
4. Phác thảo sơ đồ lớp từ trách nhiệm dự kiến của hội viên, đăng ký gói, đơn bảo lưu và buổi tập. Sau khi có mã, bổ sung đúng thuộc tính, phương thức và quan hệ thực tế.

## Tệp do Thành phụ trách

| Tệp | Trách nhiệm |
|---|---|
| [`app/__init__.py`](../app/__init__.py) | Gói ứng dụng GymTrack |
| [`app/main.py`](../app/main.py) | Cấu hình FastAPI, GET / và tích hợp sau review |
| [`app/models/bao_luu.py`](../app/models/bao_luu.py) | Mô hình đơn bảo lưu |
| [`app/models/check_in.py`](../app/models/check_in.py) | Mô hình buổi tập |
| [`app/models/hoi_vien.py`](../app/models/hoi_vien.py) | Mô hình hội viên |
| [`app/routers/__init__.py`](../app/routers/__init__.py) | Các nhóm đường dẫn FastAPI |
| [`app/routers/bao_luu.py`](../app/routers/bao_luu.py) | API bảo lưu (B01–B03) |
| [`app/routers/check_in.py`](../app/routers/check_in.py) | API check-in (C01–C02) |
| [`app/routers/chuyen_can.py`](../app/routers/chuyen_can.py) | API chuyên cần (CC01) |
| [`app/routers/hoi_vien.py`](../app/routers/hoi_vien.py) | API hội viên (H01–H06) |
| [`app/schemas/__init__.py`](../app/schemas/__init__.py) | Cấu trúc dữ liệu gửi và nhận qua API |
| [`app/schemas/bao_luu.py`](../app/schemas/bao_luu.py) | Dữ liệu yêu cầu và xét duyệt bảo lưu |
| [`app/schemas/hoi_vien.py`](../app/schemas/hoi_vien.py) | Dữ liệu hồ sơ và hoạt động hội viên |
| [`app/services/bao_luu_service.py`](../app/services/bao_luu_service.py) | Nghiệp vụ bảo lưu (B01–B03) |
| [`app/services/check_in_service.py`](../app/services/check_in_service.py) | Nghiệp vụ check-in (C01–C02) |
| [`app/services/chuyen_can_service.py`](../app/services/chuyen_can_service.py) | Nghiệp vụ chuyên cần (CC01) |
| [`app/services/hoi_vien_service.py`](../app/services/hoi_vien_service.py) | Nghiệp vụ hội viên (H01–H06) |
| [`tests/__init__.py`](../tests/__init__.py) | Kiểm thử của hai thành viên |
| [`tests/test_thanh.py`](../tests/test_thanh.py) | Kiểm thử phần hội viên |

Thành còn quản lý [README](../README.md), [phân công](../PHAN_CONG.md), [hợp đồng API](API.md), [quy trình Git](GIT_WORKFLOW.md), hướng dẫn cá nhân này và [thư mục Postman](../postman/.gitkeep). Khi ghép mã, chỉ đăng ký các router đã hoàn thiện.

## Tệp phối hợp và thứ tự tích hợp

| Thứ tự | Việc của Thành | Cần Thịnh bàn giao |
|---|---|---|
| 1 | Nối H01–H05 vào dữ liệu thật. Ưu tiên xác minh quyền đọc và sửa. | `app/database/connection.py`, `app/database/schema.sql`, `app/services/auth_service.py` cung cấp kết nối, vai trò và ID từ phiên. |
| 2 | Làm H06, xử lý gói trống và kiểm tra ngày cuối. | `app/models/dang_ky_goi_tap.py`, `app/services/goi_tap_service.py` thống nhất cách lấy gói còn hạn. Có đăng ký thử từ D01. |
| 3 | Nối C01–C02 với kiểm tra trạng thái và ghi lịch sử. | Ràng buộc duy nhất trên hội viên và ngày trong `schema.sql`. Chốt cách đọc kỳ nghỉ đã duyệt. |
| 4 | Hoàn thiện B01–B03, thử lại C01 trong kỳ nghỉ. | Thịnh thống nhất cách cộng hạn trong giao dịch đang xét đơn. Dùng D02 để thử thứ tự gia hạn và duyệt. |
| 5 | Hoàn thiện CC01, kiểm tra K02 sau khi duyệt, ghép router vào `app/main.py`. | Thịnh cung cấp giao dịch mẫu, danh sách API quản trị đã kiểm thử và các ca lỗi cho Collection. |

Nếu đang chờ phần xác thực, tiếp tục với kiểm thử dữ liệu hồ sơ, kỳ nghỉ và quy tắc theo ngày. Không tự tạo phiên giả ở router. Đề xuất thay đổi lược đồ cho Thịnh trong [DATABASE.md](DATABASE.md).

## 12 API cần xây dựng

Cột đầu dẫn đến JSON và lỗi chi tiết. Mọi thao tác Member lấy danh tính từ token. Với CC01, hai trường kỳ nằm trên query string.

| API | Quyền | Đầu vào | HTTP và đầu ra dự kiến |
|---|---|---|---|
| [H01](API.md#h01) · `GET /api/hoi-vien` | Admin | Không có body | 200 · Mảng hồ sơ |
| [H02](API.md#h02) · `GET /api/hoi-vien/{id}` | Admin | `id` trên URL | 200 · Hồ sơ được chọn |
| [H03](API.md#h03) · `PUT /api/hoi-vien/{id}` | Admin | `id` trên URL, `ho_ten`, `so_dien_thoai`, `trang_thai` | 200 · Hồ sơ với trạng thái mới |
| [H04](API.md#h04) · `GET /api/toi` | Member | Không có body | 200 · Hồ sơ theo phiên |
| [H05](API.md#h05) · `PUT /api/toi` | Member | `ho_ten`, `so_dien_thoai` | 200 · Hồ sơ sau khi sửa |
| [H06](API.md#h06) · `GET /api/toi/goi-tap` | Member | Không có body | 200 · `goi` và mảng `bao_luu` |
| [C01](API.md#c01) · `POST /api/check-in` | Member | Không có body | 201 · ID buổi, ngày, giờ |
| [C02](API.md#c02) · `GET /api/check-in` | Member | Không có body | 200 · Mảng buổi tập mới nhất trước |
| [B01](API.md#b01) · `POST /api/bao-luu` | Member | `tu_ngay`, `so_ngay` | 201 · Đơn `cho_duyet` và ngày cuối kỳ nghỉ |
| [B02](API.md#b02) · `GET /api/bao-luu` | Admin | Không có body | 200 · Danh sách đơn kèm mã hội viên |
| [B03](API.md#b03) · `PUT /api/bao-luu/{id}` | Admin | `id` trên URL, `dong_y` | 200 · ID đơn, trạng thái và `han_moi` hoặc `null` |
| [CC01](API.md#cc01) · `GET /api/thong-ke/chuyen-can` | Member | `nam`, `thang` | 200 · Năm, tháng và `so_buoi` |

## Ngoại lệ và tiêu chí hoàn thành

| Chức năng | Trường hợp cần xử lý | Đạt khi |
|---|---|---|
| Quản lý hồ sơ H01–H03 | 401 thiếu phiên, 403 sai quyền, 404 thiếu ID, 422 trạng thái sai | Admin xem và cập nhật được hồ sơ. Khóa tạm không xóa lịch sử. Mở lại khôi phục quyền theo hạn hiện có. |
| Hồ sơ cá nhân H04–H05 | Hai Member khác nhau, cố gửi `id` hoặc `trang_thai`, số điện thoại sai | Chỉ sửa đúng hồ sơ của phiên. Trường vượt quyền bị từ chối bằng 422. Bỏ số điện thoại bằng `null` vẫn giữ họ tên. |
| Gói hiện tại H06 | Chưa mua, ngày cuối, sau ngày cuối, trong kỳ nghỉ | Phân biệt gói trống và gói đang nghỉ. Trả đúng các đơn thuộc đăng ký hiện tại. |
| Check-in C01 | Chưa mua, tạm khóa, hết hạn, đang nghỉ, hai yêu cầu cùng ngày | Các trường hợp bị chặn trả 409. Ngày cuối còn vào được nếu đủ điều kiện. Hai lượt đồng thời chỉ tạo một bản ghi. |
| Lịch sử C02 | Chưa tập, đã tập, đã đổi gói | Đúng người, mới nhất trước, không mất các lượt thuộc gói cũ. |
| Gửi và xem đơn B01–B02 | Nghỉ 0 hoặc 15 ngày, ngày bắt đầu không hợp lệ, vượt hạn, trùng đơn, sai quyền | Lỗi khoảng ngày trả 422, đơn trùng trả 409. Chỉ Admin xem toàn bộ. Đơn chờ chưa chặn check-in. |
| Quyết định B03 | Đơn thiếu, đã xử lý, duyệt trễ, từ chối, lỗi khi ghi hạn | 404 khi thiếu đơn, 409 khi duyệt lặp hoặc trễ. Duyệt cộng đủ số ngày một lần, từ chối giữ hạn. Lỗi ghi phải hoàn tác cả hai thay đổi. |
| Chuyên cần CC01 | Tháng trống, hai tháng liền nhau, giao năm, tháng 13 | Khớp số lượt trong C02 của đúng người và kỳ. Tháng trống có 0 buổi, kỳ sai trả 422. |

## Kịch bản Postman sau khi có API

1. Tạo Collection GymTrack với `base_url` là `http://127.0.0.1:8000`. Tách thư mục theo nhóm API. Đặt tên yêu cầu theo mã. Dùng biến cục bộ cho `token_admin`, `token_member` và các ID, xóa giá trị riêng khi xuất.
2. Tạo hai Member bằng T01, đăng nhập riêng bằng T02. Với **Bearer Token**, dùng token Member thứ nhất để sửa H05, rồi đọc H04 của người thứ hai. Thử gọi H01 bằng Member và kiểm tra 403. Dùng Admin để kiểm tra khóa và mở lại qua H03.
3. Kiểm tra H06 trước khi mua. Nhờ luồng Admin D01 tạo gói đủ dài rồi gửi C01 hai lần với **Body → none**. Kiểm tra lần lượt 201 và 409. Đối chiếu C02 cùng CC01 cho đúng tháng.
4. Qua B01 gửi kỳ nghỉ hợp lệ. Admin xem B02, dùng B03 từ chối, kiểm tra H06 giữ hạn. Gửi lại đơn mới, duyệt và kiểm tra hạn tăng đúng số ngày. Lặp quyết định để kiểm tra 409.
5. Dùng bộ dữ liệu thử có kỳ nghỉ đã duyệt bao gồm hôm nay và chưa có check-in hôm nay. Kiểm tra C01 bị chặn. Thử biên đầu, cuối và sau kỳ nghỉ trong kiểm thử cá nhân với dữ liệu tách biệt.
6. Mỗi yêu cầu cần đối chiếu mã HTTP, trường JSON và trạng thái sau thao tác. Gộp ca của Thịnh, chạy lại theo luồng chung, lưu bằng chứng đã bỏ token và dữ liệu riêng.

## Checklist cá nhân

- [ ] Chốt trường hồ sơ và quyền sửa với Thịnh.
- [ ] Hoàn thành mô hình, schema và H01–H05.
- [ ] Hoàn thành H06, gồm trường hợp chưa có gói.
- [ ] Hoàn thành C01–C02, kiểm tra chống trùng cả khi gửi đồng thời.
- [ ] Hoàn thành B01–B03, xác minh ngày bù và không cộng lặp.
- [ ] Hoàn thành CC01, đối chiếu với lịch sử và kiểm tra biên tháng.
- [ ] Viết kiểm thử trong `tests/test_thanh.py`, review phần Thịnh và tích hợp.
- [ ] Hoàn thiện Collection chung và sơ đồ lớp khớp với mã.
- [ ] Viết nội dung phần mình, tổng hợp Word và PDF, tập demo và phản biện.

## Kiến thức Python cần nắm

- Lớp, đối tượng, thuộc tính, phương thức và đóng gói. Phân biệt mô hình nghiệp vụ với dữ liệu vào và ra của Pydantic.
- Danh sách, từ điển, kiểu tùy chọn, chú thích kiểu và kiểm tra trường theo vai trò.
- Ngày, giờ, khoảng ngày, biên tháng và múi giờ. Phân biệt thời hạn với số lượt thực tế.
- Ngoại lệ, giao dịch, ràng buộc duy nhất và cách kiểm thử trường hợp lỗi. Hiểu cách FastAPI chuyển danh tính đã xác thực tới router.

## Câu hỏi phản biện

1. Vì sao H05 không cho phép chọn mã hội viên hoặc thay đổi trạng thái?
2. Nếu hai thiết bị cùng gửi check-in, bước kiểm tra trước khi ghi có đủ không?
3. Gói hết hạn hôm nay có được tập không? Nếu hôm nay là ngày nghỉ cuối thì sao?
4. Làm sao ngăn duyệt hai lần và bảo toàn phần gia hạn vừa mua?
5. Tại sao chuyên cần tháng trước vẫn đọc được sau khi đổi gói?
6. Trên sơ đồ lớp, thành phần nào xử lý HTTP, thành phần nào giữ quy tắc và thành phần nào cung cấp dữ liệu?
