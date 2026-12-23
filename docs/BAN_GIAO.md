# GymTrack · Bàn giao phần hội viên

## Trạng thái

Bản 0.3.0 nối 12 thao tác của Thành với 12 thao tác của Thịnh. Sáu thao tác mới C01, C02, B01, B02, B03 và CC01 đã có mã nguồn. Số liệu 102 ca đạt thuộc bản 0.2.0. Bản 0.3.0 chưa chạy kiểm thử.

| Việc cần tìm | Đường dẫn |
|---|---|
| Luật vào tập và lịch sử | [Service check-in](../app/services/check_in_service.py) |
| Tính ngày nghỉ | [Model bảo lưu](../app/models/bao_luu.py) |
| Gửi, xét đơn và cộng hạn | [Service bảo lưu](../app/services/bao_luu_service.py) |
| Đếm buổi tháng theo hồ sơ | [Service chuyên cần](../app/services/chuyen_can_service.py) |
| Trạng thái lỗi chung | [Bộ xử lý lỗi](../app/utils/loi.py) |
| Danh mục 24 thao tác | [Hợp đồng API](API.md) |
| Bộ yêu cầu trình diễn | [GymTrack Collection](../postman/GymTrack.postman_collection.json) |
| Kịch bản tự động | [Ca mới](../tests/test_thanh.py) · [Hồ sơ](../tests/test_hoi_vien.py) · [API hồ sơ](../tests/test_api_hoi_vien.py) |

## Sơ đồ lớp nghiệp vụ

![Sơ đồ lớp GymTrack](So_do_lop.png)

Hình lược bớt các trường đăng nhập nhạy cảm. Đường nối mô tả quan hệ lưu trong SQLite. Vai trò Admin không có hồ sơ. Mỗi hồ sơ giữ lịch sử qua nhiều gói. Một đăng ký có thể có nhiều đơn bị từ chối nhưng chỉ tối đa một đơn chờ hoặc đã duyệt.

## Phần dành cho buổi nghiệm thu sau

Chỉ dùng dữ liệu giả. Nên dùng một tệp SQLite riêng cho buổi demo và không chạy máy chủ cũ trên cùng cổng. Các lệnh sau chạy từ thư mục gốc trong cùng cửa sổ PowerShell. Khi dùng lại tệp đã có tài khoản quanly, bỏ qua dòng tạo Admin.

```powershell
$env:GYMTRACK_DB = Join-Path (Get-Location) 'gymtrack_demo.db'
.\.venv\Scripts\python.exe -m pytest -q tests
.\.venv\Scripts\python.exe -m app.database.tao_admin quanly
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

1. Nhập Collection vào Postman. Đặt biến môi trường cục bộ `mat_khau_admin` bằng mật khẩu thử đã nhập. Tên mặc định là `quanly`, địa chỉ là `http://127.0.0.1:8000`. Nếu khác thì sửa `ten_admin` và `base_url`.
2. Chạy cả bốn nhóm theo thứ tự trong cùng một lượt Collection Runner. Chọn một vòng. Collection dùng biến tạm trong lượt để lưu tài khoản mới, token, ID, ngày mai theo giờ Việt Nam và mã phiếu. Chạy lẻ sẽ thiếu biến. Không bật ghi lại giá trị bí mật và không xuất môi trường chứa mật khẩu.
3. Mỗi lượt tạo tài khoản, gói, hai phiếu và hai đơn. G05 chỉ xóa gói thử vừa tạo trước đó. Dùng cơ sở dữ liệu demo tách biệt. Tránh chạy qua nửa đêm hoặc đồng thời với người khác đang ghi phiếu.
4. Phản hồi 401, 403, 409 và 422 là kết quả mong đợi ở các tình huống tương ứng. Nếu sai mã HTTP, Collection dừng để tránh ghi tiếp. Khi lệnh mua gặp sự cố, tra D03 trước khi thu lại.
5. Lưu bằng chứng với mã HTTP và JSON. Cắt bỏ token, thông tin đăng nhập, header Authorization và đường dẫn riêng. Chỉ ghi nhận kết quả sau khi thực sự chạy.

## Trình tự trình bày chung

| Lượt | Người trình bày | Thao tác | Điều cần đối chiếu |
|---|---|---|---|
| 1 | Thịnh | T01, T02 | Cùng một hội viên cho cả buổi. Phân biệt mã tài khoản với mã hội viên. |
| 2 | Thành | H04, H01, H05 | Thiếu token trả 401. Member gọi API Admin nhận 403. Tự sửa trạng thái bị từ chối. |
| 3 | Thịnh | G03, D01, D03 | Gói 30 ngày giá 350.000 VND và phiếu thu đầu tiên. |
| 4 | Thành | C01 hai lần, C02, CC01 | Một lần 201, một lần 409. Lịch sử và chuyên cần chỉ thêm một lượt. |
| 5 | Thành và Thịnh | B01, B02, B03, D02 | Từ chối đơn rồi gửi lại. Gia hạn trước khi duyệt. Ngày bù cộng vào hạn mới nhất. |
| 6 | Cả hai | H06, K01, K02 | Duyệt lại trả 409. Hai khoản thu tổng cộng 700.000 VND. Không có phiếu cho ngày bù. |

Để thử C01 trong kỳ nghỉ đã duyệt, dùng ca ngày cố định ở test_thanh.py. B01 không cho gửi kỳ nghỉ bắt đầu hôm nay.

## Checklist còn lại

- [ ] Hai thành viên review phần tích hợp và kiểm tra khi cài môi trường mới.
- [ ] Chạy lại pytest và Collection, kiểm tra đầu tháng, cuối tháng, gửi đồng thời và hoàn tác.
- [ ] Đưa ảnh đã che thông tin nhạy cảm vào báo cáo, đối chiếu với sơ đồ và mã cuối.
- [ ] Bổ sung mẫu bìa, thông tin sinh viên, slide và video theo hệ đào tạo. Khi cần quay, giữ thời lượng tối đa 15 phút và có mặt các thành viên.
- [ ] Đưa nhánh tích hợp lên GitHub và tạo Pull Request sau khi nhóm thống nhất.
