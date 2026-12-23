# Thiết kế dữ liệu GymTrack

> **Đã triển khai 7 bảng SQLite** trong [lược đồ](../app/database/schema.sql). Chưa có dữ liệu mẫu. Thịnh phụ trách SQLite, khóa, ràng buộc và ERD. Thành rà soát các quy tắc hội viên, check-in và bảo lưu.

[Hợp đồng API](API.md) · [Phân công](../PHAN_CONG.md) · [Trang chủ](../README.md)

## Sơ đồ quan hệ

```mermaid
erDiagram
    tai_khoan ||--o| hoi_vien : "gắn với"
    hoi_vien ||--o{ dang_ky_goi_tap : "đăng ký"
    goi_tap ||--o{ dang_ky_goi_tap : "được chọn"
    dang_ky_goi_tap ||--|{ thanh_toan : "phát sinh"
    hoi_vien ||--o{ check_in : "vào tập"
    dang_ky_goi_tap ||--o{ bao_luu : "có đơn"
    tai_khoan {
        INTEGER id PK
        TEXT ten_dang_nhap UK
        TEXT mat_khau_bam
        TEXT vai_tro
        TEXT token_bam UK
        INTEGER het_han_token
    }
    hoi_vien {
        INTEGER id PK
        INTEGER tai_khoan_id FK, UK
        TEXT ho_ten
        TEXT so_dien_thoai
        TEXT trang_thai
    }
    goi_tap {
        INTEGER id PK
        TEXT ten_goi UK
        INTEGER so_ngay
        INTEGER gia_vnd
    }
    dang_ky_goi_tap {
        INTEGER id PK
        INTEGER hoi_vien_id FK
        INTEGER goi_tap_id FK
        TEXT tu_ngay
        TEXT den_ngay
    }
    thanh_toan {
        INTEGER id PK
        TEXT ma_phieu UK
        INTEGER dang_ky_id FK
        TEXT loai
        INTEGER so_tien_vnd
        TEXT ngay_thu
    }
    check_in {
        INTEGER id PK
        INTEGER hoi_vien_id FK
        TEXT ngay
        TEXT gio
    }
    bao_luu {
        INTEGER id PK
        INTEGER dang_ky_id FK
        TEXT tu_ngay
        TEXT den_ngay
        TEXT trang_thai
    }
```

| Quan hệ | Cách đọc |
|---|---|
| Tài khoản → hồ sơ | Một tài khoản gắn với 0 hoặc 1 hồ sơ tùy vai trò. Mỗi hồ sơ thuộc đúng một tài khoản. |
| Hội viên → đăng ký ← gói tập | Hai phía đều có thể chưa có đăng ký hoặc có nhiều đăng ký. Mỗi lần đăng ký gắn đúng một người với đúng một gói. |
| Đăng ký → thanh toán | Một hoặc nhiều phiếu sau khi giao dịch hoàn tất. Mỗi phiếu thuộc đúng một đăng ký. |
| Hội viên → check-in | Từ 0 đến nhiều buổi tập. Mỗi buổi thuộc một hội viên. |
| Đăng ký → bảo lưu | Từ 0 đến nhiều đơn, gồm các lần từ chối. Mỗi đơn thuộc một đăng ký. |

## Quy ước khi đọc từ điển dữ liệu

- **PK** là khóa chính, **FK** là khóa ngoại, **UK** là khóa duy nhất. Mọi ID là số nguyên dương. Các trường bắt buộc trừ khi có ghi cho phép NULL.
- Ngày lưu dạng `YYYY-MM-DD`, giờ dạng `HH:MM:SS` theo UTC+7. Cả hai đầu khoảng đều được tính. Gói một ngày bắt đầu và kết thúc cùng ngày. Tiền dùng số nguyên VND.
- Bật kiểm tra khóa ngoại trên từng kết nối. Chặn xóa bản ghi cha khi còn bản ghi con. Không xóa lịch sử khi khóa hội viên.
- **Thịnh** phụ trách lược đồ của cả bảy bảng. Người ghi ở mỗi mục phụ trách lớp mô hình và quy tắc nghiệp vụ liên quan. Các điều kiện nhiều bảng cần được kiểm tra trong giao dịch ở tầng dịch vụ.

## Từ điển dữ liệu

### 1. `tai_khoan`

Xác định tài khoản và phiên đăng nhập của Admin hoặc Member. **Thịnh** phụ trách mô hình.

| Thuộc tính | Kiểu SQLite | Khóa | Ý nghĩa và ràng buộc |
|---|---|---|---|
| `id` | INTEGER | PK | Mã tài khoản. |
| `ten_dang_nhap` | TEXT | UK | Duy nhất không phân biệt hoa thường, 3–32 chữ ASCII, số hoặc dấu gạch dưới. |
| `mat_khau_bam` | TEXT | — | Chuỗi băm mật khẩu không rỗng, không lưu bản rõ. |
| `vai_tro` | TEXT | — | Một trong `admin` và `member`. Đăng ký công khai chỉ tạo `member`. |
| `token_bam` | TEXT | UK | Cho phép NULL. Giá trị băm của token phiên hiện tại, duy nhất nếu có. |
| `het_han_token` | INTEGER | — | Cho phép NULL. Thời điểm hết hạn theo giây Unix, dương nếu có. Hai trường phiên cùng trống hoặc cùng có giá trị. |

Tài khoản Member có đúng một hồ sơ, Admin không có hồ sơ. Tạo tài khoản và hồ sơ cùng giao dịch. Đăng nhập lại thay phiên cũ.

### 2. `hoi_vien`

Lưu hồ sơ và trạng thái sử dụng dịch vụ. **Thành** phụ trách mô hình.

| Thuộc tính | Kiểu SQLite | Khóa | Ý nghĩa và ràng buộc |
|---|---|---|---|
| `id` | INTEGER | PK | Mã hội viên độc lập với mã tài khoản. |
| `tai_khoan_id` | INTEGER | FK, UK | Tham chiếu `tai_khoan.id`, duy nhất. |
| `ho_ten` | TEXT | — | 2–80 ký tự sau khi bỏ khoảng trắng hai đầu, giữ tiếng Việt có dấu. |
| `so_dien_thoai` | TEXT | — | Cho phép NULL. Nếu có, gồm 10 chữ số bắt đầu bằng 0. |
| `trang_thai` | TEXT | — | Mặc định `hoat_dong`, có thể chuyển sang `tam_khoa`. |

Thành quản lý thay đổi hồ sơ. Thịnh tạo dòng đầu khi đăng ký tài khoản. Khóa tạm giữ nguyên dữ liệu và thời hạn. Member không được tự đổi trạng thái.

### 3. `goi_tap`

Lưu thông tin niêm yết khi bán gói tại quầy. **Thịnh** phụ trách mô hình.

| Thuộc tính | Kiểu SQLite | Khóa | Ý nghĩa và ràng buộc |
|---|---|---|---|
| `id` | INTEGER | PK | Mã gói. |
| `ten_goi` | TEXT | UK | 2–80 ký tự, bỏ khoảng trắng hai đầu, duy nhất có phân biệt hoa thường. |
| `so_ngay` | INTEGER | — | Số nguyên từ 1 đến 365. |
| `gia_vnd` | INTEGER | — | Giá bán nguyên, lớn hơn 0 VND. |

Gói đã có đăng ký không được xóa. Thay đổi giá hay thời lượng chỉ ảnh hưởng đến lần thu tiếp theo.

### 4. `dang_ky_goi_tap`

Gắn một hội viên với một gói trong khoảng hiệu lực cụ thể. **Thịnh** phụ trách mô hình.

| Thuộc tính | Kiểu SQLite | Khóa | Ý nghĩa và ràng buộc |
|---|---|---|---|
| `id` | INTEGER | PK | Mã đăng ký, dùng cho gia hạn, thu tiền và bảo lưu. |
| `hoi_vien_id` | INTEGER | FK | Tham chiếu `hoi_vien.id`. |
| `goi_tap_id` | INTEGER | FK | Tham chiếu `goi_tap.id`. |
| `tu_ngay` | TEXT | — | Ngày bắt đầu sử dụng. |
| `den_ngay` | TEXT | — | Ngày cuối còn hiệu lực, không trước `tu_ngay`. |

Nhiều lần mua tạo lịch sử, các khoảng của cùng một người không chồng nhau. Gia hạn khi còn hiệu lực giữ nguyên mã đăng ký, cộng số ngày gói đang bán vào hạn hiện có. Sau khi hết hạn, lập đăng ký mới. Thành dùng quy ước thời hạn do Thịnh phụ trách khi duyệt đơn.

### 5. `thanh_toan`

Lưu mỗi lần thu tiền khi đăng ký hoặc gia hạn. **Thịnh** phụ trách mô hình.

| Thuộc tính | Kiểu SQLite | Khóa | Ý nghĩa và ràng buộc |
|---|---|---|---|
| `id` | INTEGER | PK | Mã nội bộ của lần thu. |
| `ma_phieu` | TEXT | UK | Mã phiếu duy nhất tại quầy, 3–32 chữ hoa ASCII, chữ số hoặc dấu gạch ngang. |
| `dang_ky_id` | INTEGER | FK | Tham chiếu `dang_ky_goi_tap.id`, có thể lặp khi gia hạn. |
| `loai` | TEXT | — | Một trong `dang_ky` và `gia_han`. |
| `so_tien_vnd` | INTEGER | — | Số nguyên dương, bằng giá niêm yết tại lần thu. |
| `ngay_thu` | TEXT | — | Ngày thu tiền thực tế, dùng để xác định kỳ doanh thu. |

Mỗi đăng ký đã hoàn tất có một phiếu mua ban đầu và có thể có nhiều phiếu gia hạn. Một mã phiếu chỉ ghi nhận một lần. Doanh thu lấy từ phiếu, không tính lại theo bảng giá.

### 6. `check_in`

Ghi nhận lần vào tập hợp lệ để xem lịch sử và tính chuyên cần. **Thành** phụ trách mô hình.

| Thuộc tính | Kiểu SQLite | Khóa | Ý nghĩa và ràng buộc |
|---|---|---|---|
| `id` | INTEGER | PK | Mã buổi tập. |
| `hoi_vien_id` | INTEGER | FK | Tham chiếu `hoi_vien.id`. |
| `ngay` | TEXT | — | Ngày do máy chủ ghi nhận. |
| `gio` | TEXT | — | Giờ vào phòng do máy chủ ghi nhận. |

Cặp `(hoi_vien_id, ngay)` duy nhất, kể cả khi hai yêu cầu đến cùng lúc. Chỉ ghi nếu hội viên hoạt động, còn hạn và nằm ngoài khoảng nghỉ đã duyệt. Đếm theo người và ngày, không phụ thuộc gói hiện tại.

### 7. `bao_luu`

Lưu yêu cầu nghỉ và quyết định của Admin theo từng đăng ký. **Thành** phụ trách mô hình.

| Thuộc tính | Kiểu SQLite | Khóa | Ý nghĩa và ràng buộc |
|---|---|---|---|
| `id` | INTEGER | PK | Mã đơn. |
| `dang_ky_id` | INTEGER | FK | Tham chiếu `dang_ky_goi_tap.id`. |
| `tu_ngay` | TEXT | — | Ngày nghỉ đầu tiên, sau ngày gửi đơn. |
| `den_ngay` | TEXT | — | Ngày nghỉ cuối, không trước ngày đầu. Tổng kỳ nghỉ 1–14 ngày. |
| `trang_thai` | TEXT | — | Mặc định `cho_duyet`, chỉ được chuyển một lần sang `da_duyet` hoặc `tu_choi`. |

Kỳ nghỉ nằm trong hạn gói lúc gửi. Mỗi đăng ký chỉ có tối đa một đơn chờ hoặc đã duyệt, dù có gia hạn. Có thể gửi lại sau khi bị từ chối. Duyệt trước ngày nghỉ, cộng số ngày nghỉ đúng một lần. Từ chối giữ hạn cũ.

## Ràng buộc nằm ở đâu

| Nơi kiểm tra | Nội dung |
|---|---|
| `schema.sql` | Kiểu, định dạng, khoảng giá trị, khóa ngoại, tính duy nhất. Chỉ mục `uq_bao_luu_con_hieu_luc` giữ tối đa một đơn chờ hoặc đã duyệt cho mỗi đăng ký. |
| Service, trong `giao_dich` | Điều kiện nhiều bảng: hội viên hoạt động, các khoảng đăng ký không chồng nhau, tiền khớp giá, Member có đúng một hồ sơ. |

`giao_dich` dùng `BEGIN IMMEDIATE`, nên hai yêu cầu ghi chạy lần lượt và bước kiểm tra luôn thấy dữ liệu mới nhất.

## Các điểm hai người cần kiểm tra cùng nhau

| Thao tác | Yêu cầu sau khi hoàn tất | Khi xảy ra lỗi |
|---|---|---|
| [Đăng ký tài khoản](API.md#t01) | Có đủ tài khoản và hồ sơ. | Không để tài khoản Member thiếu hồ sơ. |
| [Bán gói](API.md#d01) hoặc [gia hạn](API.md#d02) | Xác nhận trạng thái hội viên, giá, mã phiếu và hạn mới trong cùng giao dịch. | Nếu ghi phiếu lỗi, không tạo gói hoặc đổi hạn. |
| [Duyệt bảo lưu](API.md#b03) | Cập nhật trạng thái và hạn trong một giao dịch. Đọc hạn hiện tại khi cập nhật để giữ phần đã gia hạn. | Không cộng lần hai hoặc làm mất ngày đã mua. |
| [Check-in](API.md#c01) | Soát điều kiện trước khi ghi, dùng ràng buộc duy nhất cho cặp hội viên và ngày. | Một lượt thành công, lượt trùng trả 409 và không có dòng thừa. |
| [Chuyên cần](API.md#cc01) và [doanh thu](API.md#k01) | Lọc theo `check_in.ngay` hoặc `thanh_toan.ngay_thu` trong kỳ tương ứng. | Tháng trống cho kết quả 0. Dữ liệu tháng liền kề không được tính. |

**Tình huống đối chiếu** — Một gói 30 ngày được mua với giá 350.000 VND. Nếu gia hạn thêm 30 ngày cùng giá rồi duyệt nghỉ 3 ngày, thời hạn bao phủ 63 ngày theo lịch, trong đó có 3 ngày nghỉ. Có hai phiếu với tổng 700.000 VND. Bảo lưu không tạo phiếu. Nếu hai phiếu cùng kỳ, báo cáo kỳ đó phải khớp tổng trên.
