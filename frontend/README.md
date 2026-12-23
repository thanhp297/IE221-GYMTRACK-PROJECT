# Trang demo GymTrack

Trang web nhỏ (HTML, CSS, JavaScript thuần) gọi trực tiếp API của nhóm. Cột bên phải ghi lại từng yêu cầu kèm mã HTTP và JSON, che mật khẩu và token. Trang chỉ phục vụ trình diễn, không nằm trong phạm vi chính của đồ án.

## Chạy

```powershell
.\.venv\Scripts\python.exe -m frontend.chay_demo
```

Lần đầu, lệnh hỏi mật khẩu cho Admin `quanly`. Sau đó mở <http://127.0.0.1:8000/demo/>. Dữ liệu nằm ở `gymtrack_demo.db`. Muốn làm lại từ đầu thì dừng máy chủ và xóa tệp này. Đổi cổng bằng cách thêm số, ví dụ `-m frontend.chay_demo 8001`.

## Kịch bản gợi ý

Mở hai tab, một tab Member và một tab Admin. Mỗi tab giữ phiên riêng.

1. **Member** đăng ký tài khoản, bấm Check-in khi chưa có gói (409).
2. **Admin** thêm gói 30 ngày, bán gói cho hội viên, rồi bán lần nữa (409).
3. **Member** tải lại trang, check-in (201), check-in lần hai (409), gửi đơn bảo lưu.
4. **Admin** gia hạn gói rồi duyệt đơn. Hạn mới gồm cả phần gia hạn và ngày bù.
5. **Admin** mở Báo cáo, đối chiếu doanh thu với hai phiếu.
6. Hai nút ở đầu nhật ký minh họa lỗi 401 và 403.

## Demo đủ 24 API

Trang **Tất cả API** liệt kê 24 API theo nhóm. Bấm vào từng dòng để sửa đường dẫn, body JSON rồi gọi. ID và mã phiếu được điền sẵn theo lần gọi gần nhất. Số đếm ở đầu trang cộng cả API đã chạy ở trang khác và tab khác. Bấm **Đánh dấu lại từ đầu** trước mỗi buổi demo.

G05 chỉ xóa được gói chưa bán, nên hãy thêm một gói riêng để xóa.
