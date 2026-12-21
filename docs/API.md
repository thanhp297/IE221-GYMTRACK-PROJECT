# Hợp đồng API GymTrack

> **Dự kiến, chưa triển khai.** Cả 24 API dưới đây chỉ là thiết kế. Hiện có duy nhất `GET /` để kiểm tra máy chủ. Các mẫu JSON mô tả dữ liệu mong đợi, không phải kết quả chạy thử.

[Trang chủ](../README.md) · [Phân công](../PHAN_CONG.md) · [Dữ liệu và ERD](DATABASE.md) · [Thành](THANH.md) · [Thịnh](THINH.md)

## Cách dùng tài liệu

- Dùng `http://127.0.0.1:8000` làm `base_url` trong Postman. Ghép trực tiếp với đường dẫn bắt đầu bằng `/api`. Khi có body, chọn **raw → JSON** và gửi `Content-Type: application/json`.
- Với yêu cầu không có body, ví dụ JSON mô tả `path`, `query` và `body` để tiện chuyển sang Postman. Chọn **Body → none**, điền tham số trên URL đúng như dòng ví dụ. Không gửi đối tượng mô tả hoặc giá trị `null` làm nội dung HTTP.
- Dùng Bearer token cho mọi API có vai trò. Gửi `Authorization: Bearer {{token_member}}` hoặc `Authorization: Bearer {{token_admin}}`. Hai vai trò dùng đường dẫn riêng. ID cá nhân lấy từ phiên, người gọi không tự chọn.
- Các ví dụ độc lập. Dùng ID, ngày và giá thật của lượt thử khi liên kết các bước. Các mốc trong JSON chỉ là dữ liệu minh họa. Biến `{{mat_khau_thu}}` cần giá trị cục bộ trước khi gửi.
- Sau khi lập trình, đối chiếu từng mục với OpenAPI tại `/openapi.json` và yêu cầu Postman. Cả hai duyệt thay đổi hợp đồng trước khi sửa các phần phụ thuộc.

## Quy ước dữ liệu dự kiến

| Dữ liệu | Quy ước chung |
|---|---|
| Trường đầu vào | Các khóa trong body mẫu đều bắt buộc. Từ chối trường thừa. ID là số nguyên dương. Chuỗi tên được bỏ khoảng trắng hai đầu. |
| Tài khoản | `ten_dang_nhap` gồm 3–32 chữ ASCII, chữ số hoặc dấu gạch dưới, duy nhất không phân biệt hoa thường. `mat_khau` dài 8–128 ký tự. Vai trò lưu bằng `admin` hoặc `member`. |
| Hồ sơ | `ho_ten` dài 2–80 ký tự. `so_dien_thoai` là chuỗi 10 chữ số bắt đầu bằng 0 hoặc `null`. Trạng thái `hoat_dong` hoặc `tam_khoa`. Tạm khóa chặn mua, gia hạn, check-in và gửi đơn. Vẫn đăng nhập, xem dữ liệu cá nhân và sửa thông tin liên hệ được. |
| Gói và phiếu | `ten_goi` dài 2–80 ký tự, duy nhất sau khi cắt khoảng trắng, so sánh đúng hoa thường. `so_ngay` của gói là số nguyên 1–365. Tiền là số nguyên VND dương. `ma_phieu` gồm 3–32 chữ in hoa ASCII, chữ số hoặc dấu gạch ngang, duy nhất cho mỗi lần thu. |
| Thời gian | Theo giờ Việt Nam (UTC+7). Ngày `YYYY-MM-DD`, giờ `HH:MM:SS`. Tính cả ngày đầu lẫn ngày cuối. `nam` từ 1 đến 9999, `thang` từ 1 đến 12, cả hai là số nguyên bắt buộc khi xem kỳ. |
| Danh sách | Trả mảng JSON, chưa phân trang cho bộ dữ liệu lớp học. Nếu không có bản ghi thì trả `200` và `[]`. |

## Phản hồi lỗi chung

Mọi API cần phiên đều có thể trả `401` nếu thiếu token, token sai hoặc hết hạn và `403` nếu sai vai trò. Đường dẫn cá nhân cần hồ sơ trả `404` nếu hồ sơ không tồn tại. Các quy ước này áp dụng cả khi mục riêng chỉ ghi lỗi nghiệp vụ.

| HTTP | Ý nghĩa | JSON minh họa |
|---|---|---|
| 401 | Chưa xác thực | `{"ma_loi":"CAN_DANG_NHAP","thong_bao":"Vui lòng đăng nhập lại."}` |
| 403 | Không có quyền | `{"ma_loi":"SAI_QUYEN","thong_bao":"Thao tác dành cho Admin."}` |
| 404 | Không tìm thấy | `{"ma_loi":"KHONG_CO_GOI","thong_bao":"Không tìm thấy gói tập."}` |
| 409 | Trạng thái xung đột | `{"ma_loi":"TRUNG_LUOT","thong_bao":"Bạn đã check-in hôm nay."}` |
| 422 | Dữ liệu không hợp lệ | `{"ma_loi":"SAI_DU_LIEU","thong_bao":"Tháng phải từ 1 đến 12."}` |
| 500 | Lỗi ngoài dự kiến | `{"ma_loi":"LOI_HE_THONG","thong_bao":"Không thể xử lý yêu cầu."}` |

Đây là định dạng nhóm dự kiến dùng khi bổ sung xử lý ngoại lệ. Không đưa mật khẩu, token hay chi tiết SQL vào phản hồi lỗi. Khi lỗi ghi dữ liệu, hoàn tác các thay đổi liên quan. Không tự gửi lại yêu cầu thu tiền với mã mới khi chưa đối chiếu D03.

## Tra cứu theo nhóm

| Chức năng | Người phụ trách | Đường dẫn đến từng hợp đồng |
|---|---|---|
| Tài khoản | Thịnh | [T01](#t01) · [T02](#t02) |
| Hội viên | Thành | [H01](#h01) · [H02](#h02) · [H03](#h03) · [H04](#h04) · [H05](#h05) · [H06](#h06) |
| Danh mục gói tập | Thịnh | [G01](#g01) · [G02](#g02) · [G03](#g03) · [G04](#g04) · [G05](#g05) |
| Đăng ký, gia hạn và thanh toán | Thịnh | [D01](#d01) · [D02](#d02) · [D03](#d03) |
| Check-in và lịch sử | Thành | [C01](#c01) · [C02](#c02) |
| Bảo lưu | Thành | [B01](#b01) · [B02](#b02) · [B03](#b03) |
| Chuyên cần | Thành | [CC01](#cc01) |
| Báo cáo quản trị | Thịnh | [K01](#k01) · [K02](#k02) |

## Tài khoản

<a id="t01"></a>

### T01 · Đăng ký tài khoản

**`POST /api/dang-ky`** · Công khai · Thịnh

Tạo tài khoản Member và hồ sơ hoạt động trong cùng giao dịch. Chưa cần số điện thoại. Admin được nhóm chuẩn bị riêng trong dữ liệu thử sau này.

**Request JSON**

```json
{"ten_dang_nhap":"ngocmai","mat_khau":"{{mat_khau_thu}}","ho_ten":"Nguyễn Ngọc Mai"}
```

**Response JSON · HTTP 201**

```json
{"hoi_vien_id":7,"ho_ten":"Nguyễn Ngọc Mai","vai_tro":"member"}
```

**Lỗi** — 409 trùng tên đăng nhập, 422 tên hoặc mật khẩu sai quy cách, họ tên rỗng hay tự truyền vai trò.

<a id="t02"></a>

### T02 · Đăng nhập

**`POST /api/dang-nhap`** · Công khai · Thịnh

Xác thực cả hai vai trò. Phát token mới, thay phiên cũ. Dùng tài khoản Admin sẽ nhận vai trò `admin`. Không trả dữ liệu mật khẩu.

**Request JSON**

```json
{"ten_dang_nhap":"ngocmai","mat_khau":"{{mat_khau_thu}}"}
```

**Response JSON · HTTP 200**

```json
{"access_token":"<token_minh_hoa>","token_type":"bearer","vai_tro":"member"}
```

**Lỗi** — 401 sai thông tin đăng nhập, 422 thiếu trường hoặc sai kiểu.

## Hội viên

<a id="h01"></a>

### H01 · Liệt kê hội viên

**`GET /api/hoi-vien`** · Admin · Thành

Bao gồm cả hồ sơ tạm khóa, xếp theo ID tăng dần. Hồ sơ được tạo qua T01.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{},"query":{},"body":null}
```

**Response JSON · HTTP 200**

```json
[{"id":7,"ho_ten":"Nguyễn Ngọc Mai","so_dien_thoai":"0901234567","trang_thai":"hoat_dong"}]
```

**Lỗi** — 401 thiếu phiên, 403 Member yêu cầu danh sách.

<a id="h02"></a>

### H02 · Xem chi tiết hội viên

**`GET /api/hoi-vien/{id}`** · Admin · Thành

URL mẫu `/api/hoi-vien/7`

Tra cứu theo ID hội viên, không dùng ID tài khoản.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{"id":7},"query":{},"body":null}
```

**Response JSON · HTTP 200**

```json
{"id":7,"ho_ten":"Nguyễn Ngọc Mai","so_dien_thoai":"0901234567","trang_thai":"hoat_dong"}
```

**Lỗi** — 404 chưa có hồ sơ, 422 ID không hợp lệ.

<a id="h03"></a>

### H03 · Cập nhật hồ sơ và trạng thái

**`PUT /api/hoi-vien/{id}`** · Admin · Thành

URL mẫu `/api/hoi-vien/7`

Thay toàn bộ ba trường quản lý. Chọn `hoat_dong` để mở lại. Giữ nguyên tài khoản, lịch sử và hạn gói.

**Request JSON**

```json
{"ho_ten":"Nguyễn Ngọc Mai","so_dien_thoai":"0901234567","trang_thai":"tam_khoa"}
```

**Response JSON · HTTP 200**

```json
{"id":7,"ho_ten":"Nguyễn Ngọc Mai","so_dien_thoai":"0901234567","trang_thai":"tam_khoa"}
```

**Lỗi** — 404 thiếu hồ sơ, 422 sai trạng thái, sai số điện thoại hoặc gửi kèm vai trò.

<a id="h04"></a>

### H04 · Xem hồ sơ cá nhân

**`GET /api/toi`** · Member · Thành

Xác định hồ sơ từ token, kể cả khi bị tạm khóa.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{},"query":{},"body":null}
```

**Response JSON · HTTP 200**

```json
{"id":7,"ho_ten":"Nguyễn Ngọc Mai","so_dien_thoai":"0901234567","trang_thai":"hoat_dong"}
```

**Lỗi** — 404 tài khoản chưa gắn hồ sơ.

<a id="h05"></a>

### H05 · Cập nhật hồ sơ cá nhân

**`PUT /api/toi`** · Member · Thành

Thay họ tên và số điện thoại của chính mình. Truyền `null` để bỏ số điện thoại. Trạng thái do Admin quản lý.

**Request JSON**

```json
{"ho_ten":"Nguyễn Ngọc Mai","so_dien_thoai":"0901234567"}
```

**Response JSON · HTTP 200**

```json
{"id":7,"ho_ten":"Nguyễn Ngọc Mai","so_dien_thoai":"0901234567","trang_thai":"hoat_dong"}
```

**Lỗi** — 404 thiếu hồ sơ, 422 thiếu trường, sai định dạng hoặc gửi thêm ID hay trạng thái.

<a id="h06"></a>

### H06 · Xem gói hiện tại và đơn bảo lưu

**`GET /api/toi/goi-tap`** · Member · Thành

Lấy đăng ký còn hạn, kể cả trong kỳ nghỉ, cùng các đơn thuộc đăng ký đó. Nếu không có gói, trả `{"goi":null,"bao_luu":[]}` với 200.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{},"query":{},"body":null}
```

**Response JSON · HTTP 200**

```json
{
  "goi": {
    "dang_ky_id": 12,
    "hoi_vien_id": 7,
    "goi_tap_id": 3,
    "tu_ngay": "2030-04-01",
    "den_ngay": "2030-04-30",
    "ten_goi": "Gói sinh viên"
  },
  "bao_luu": [
    {
      "id": 9,
      "dang_ky_id": 12,
      "tu_ngay": "2030-04-10",
      "den_ngay": "2030-04-12",
      "trang_thai": "cho_duyet"
    }
  ]
}
```

**Lỗi** — 404 không tìm thấy hồ sơ gắn với phiên.

## Danh mục gói tập

<a id="g01"></a>

### G01 · Xem danh mục gói tập

**`GET /api/goi-tap`** · Công khai · Thịnh

Danh sách xếp theo ID tăng dần, giá hiện hành tính bằng VND. Chưa có gói trả `[]`.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{},"query":{},"body":null}
```

**Response JSON · HTTP 200**

```json
[{"id":3,"ten_goi":"Gói sinh viên","so_ngay":30,"gia_vnd":350000}]
```

**Lỗi** — Không có lỗi nghiệp vụ dự kiến. 500 nếu không đọc được dữ liệu do lỗi máy chủ.

<a id="g02"></a>

### G02 · Xem một gói tập

**`GET /api/goi-tap/{id}`** · Công khai · Thịnh

URL mẫu `/api/goi-tap/3`

Lấy thông tin đang niêm yết theo ID gói.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{"id":3},"query":{},"body":null}
```

**Response JSON · HTTP 200**

```json
{"id":3,"ten_goi":"Gói sinh viên","so_ngay":30,"gia_vnd":350000}
```

**Lỗi** — 404 gói không tồn tại, 422 ID không hợp lệ.

<a id="g03"></a>

### G03 · Thêm gói tập

**`POST /api/goi-tap`** · Admin · Thịnh

Tên riêng biệt, số ngày và giá hợp lệ. Máy chủ cấp ID.

**Request JSON**

```json
{"ten_goi":"Gói sinh viên","so_ngay":30,"gia_vnd":350000}
```

**Response JSON · HTTP 201**

```json
{"id":3,"ten_goi":"Gói sinh viên","so_ngay":30,"gia_vnd":350000}
```

**Lỗi** — 409 trùng tên gói, 422 tên rỗng, số ngày hay giá sai.

<a id="g04"></a>

### G04 · Cập nhật gói tập

**`PUT /api/goi-tap/{id}`** · Admin · Thịnh

URL mẫu `/api/goi-tap/3`

Thay cả ba trường. Giá và thời lượng mới chỉ áp dụng cho lần mua hoặc gia hạn tiếp theo, giữ nguyên các phiếu và hạn đã ghi.

**Request JSON**

```json
{"ten_goi":"Gói sinh viên","so_ngay":30,"gia_vnd":390000}
```

**Response JSON · HTTP 200**

```json
{"id":3,"ten_goi":"Gói sinh viên","so_ngay":30,"gia_vnd":390000}
```

**Lỗi** — 404 không có gói, 409 trùng tên gói khác, 422 sai hoặc thiếu trường.

<a id="g05"></a>

### G05 · Xóa gói chưa bán

**`DELETE /api/goi-tap/{id}`** · Admin · Thịnh

URL mẫu `/api/goi-tap/8`

Chỉ xóa gói chưa từng có đăng ký. Nếu tất cả đăng ký đã hết hạn, vẫn giữ gói để bảo toàn lịch sử.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{"id":8},"query":{},"body":null}
```

**Response JSON · HTTP 200**

```json
{"goi_tap_id":8,"da_xoa":true}
```

**Lỗi** — 404 gói không tồn tại, 409 đã có đăng ký, 422 sai ID.

## Đăng ký, gia hạn và thanh toán

<a id="d01"></a>

### D01 · Đăng ký gói và ghi nhận tiền tại quầy

**`POST /api/dang-ky-goi`** · Admin · Thịnh

Admin xác nhận đã thu đủ theo giá hiện hành. Hội viên hoạt động và chưa có gói còn hạn. Tính từ hôm nay, lưu đăng ký và phiếu cùng nhau.

**Request JSON**

```json
{"hoi_vien_id":7,"goi_tap_id":3,"ma_phieu":"PT-001","so_tien_vnd":350000}
```

**Response JSON · HTTP 201**

```json
{
  "dang_ky": {
    "dang_ky_id": 12,
    "hoi_vien_id": 7,
    "goi_tap_id": 3,
    "tu_ngay": "2030-04-01",
    "den_ngay": "2030-04-30"
  },
  "thanh_toan": {
    "ma_phieu": "PT-001",
    "dang_ky_id": 12,
    "loai": "dang_ky",
    "so_tien_vnd": 350000,
    "ngay_thu": "2030-04-01"
  }
}
```

**Lỗi** — 404 không có hội viên hoặc gói, 409 tạm khóa, còn gói, trùng phiếu hoặc tiền khác giá, 422 dữ liệu sai.

<a id="d02"></a>

### D02 · Gia hạn và ghi nhận tiền tại quầy

**`POST /api/dang-ky-goi/{id}/gia-han`** · Admin · Thịnh

URL mẫu `/api/dang-ky-goi/12/gia-han`

ID là mã đăng ký còn hạn của hội viên hoạt động. Admin xác nhận đã thu đủ tiền theo giá hiện hành. Giữ ngày đầu, cộng thời lượng đang bán của chính gói vào ngày cuối hiện có và tạo phiếu mới trong cùng giao dịch. Nếu hết hạn, dùng D01.

**Request JSON**

```json
{"ma_phieu":"PT-002","so_tien_vnd":350000}
```

**Response JSON · HTTP 201**

```json
{
  "dang_ky": {
    "dang_ky_id": 12,
    "hoi_vien_id": 7,
    "goi_tap_id": 3,
    "tu_ngay": "2030-04-01",
    "den_ngay": "2030-05-30"
  },
  "thanh_toan": {
    "ma_phieu": "PT-002",
    "dang_ky_id": 12,
    "loai": "gia_han",
    "so_tien_vnd": 350000,
    "ngay_thu": "2030-04-25"
  }
}
```

**Lỗi** — 404 đăng ký không tồn tại, 409 tạm khóa, hết hạn, trùng phiếu hoặc tiền khác giá, 422 sai dữ liệu.

<a id="d03"></a>

### D03 · Tra cứu phiếu thu

**`GET /api/thanh-toan/{ma_phieu}`** · Admin · Thịnh

URL mẫu `/api/thanh-toan/PT-001`

Đối chiếu số tiền đã ghi nhận bằng mã phiếu tại quầy. Tra cứu trước khi thử lại nếu mất kết nối lúc thu tiền.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{"ma_phieu":"PT-001"},"query":{},"body":null}
```

**Response JSON · HTTP 200**

```json
{"ma_phieu":"PT-001","dang_ky_id":12,"loai":"dang_ky","so_tien_vnd":350000,"ngay_thu":"2030-04-01"}
```

**Lỗi** — 404 chưa có mã phiếu, 422 mã sai quy cách.

## Check-in và lịch sử

<a id="c01"></a>

### C01 · Ghi nhận một buổi tập

**`POST /api/check-in`** · Member · Thành

Máy chủ lấy ngày giờ. Hội viên phải hoạt động, có gói còn hạn và ngoài kỳ nghỉ đã duyệt. Mỗi người chỉ vào tập một lần mỗi ngày.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{},"query":{},"body":null}
```

**Response JSON · HTTP 201**

```json
{"id":21,"ngay":"2030-04-01","gio":"17:30:00"}
```

**Lỗi** — 409 hồ sơ tạm khóa, thiếu gói, hết hạn, đang nghỉ hoặc đã check-in hôm nay. 422 nếu cố gửi ngày hay ID.

<a id="c02"></a>

### C02 · Xem lịch sử tập cá nhân

**`GET /api/check-in`** · Member · Thành

Chỉ trả các lượt của người đang đăng nhập, mới nhất trước. Người chưa tập nhận danh sách rỗng.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{},"query":{},"body":null}
```

**Response JSON · HTTP 200**

```json
[{"id":21,"ngay":"2030-04-01","gio":"17:30:00"}]
```

**Lỗi** — 404 không tìm thấy hồ sơ, 403 Admin dùng đường dẫn cá nhân.

## Bảo lưu

<a id="b01"></a>

### B01 · Gửi yêu cầu bảo lưu

**`POST /api/bao-luu`** · Member · Thành

Hồ sơ hoạt động và có gói. Nghỉ 1–14 ngày, từ ngày mai trở đi, kết thúc trong hạn gói. Mỗi đăng ký có tối đa một đơn đang chờ hoặc đã duyệt. Đơn bị từ chối cho phép gửi lại.

**Request JSON**

```json
{"tu_ngay":"2030-04-10","so_ngay":3}
```

**Response JSON · HTTP 201**

```json
{"id":9,"dang_ky_id":12,"tu_ngay":"2030-04-10","den_ngay":"2030-04-12","trang_thai":"cho_duyet"}
```

**Lỗi** — 409 tạm khóa, thiếu gói hoặc đã có đơn còn hiệu lực. 422 kỳ nghỉ không hợp lệ.

<a id="b02"></a>

### B02 · Xem danh sách đơn

**`GET /api/bao-luu`** · Admin · Thành

Liệt kê tất cả trạng thái, mới nhất trước. Dùng ID đơn khi xét duyệt.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{},"query":{},"body":null}
```

**Response JSON · HTTP 200**

```json
[
  {
    "id": 9,
    "dang_ky_id": 12,
    "tu_ngay": "2030-04-10",
    "den_ngay": "2030-04-12",
    "trang_thai": "cho_duyet",
    "hoi_vien_id": 7
  }
]
```

**Lỗi** — 401 thiếu phiên, 403 Member truy cập danh sách.

<a id="b03"></a>

### B03 · Duyệt hoặc từ chối bảo lưu

**`PUT /api/bao-luu/{id}`** · Admin · Thành

URL mẫu `/api/bao-luu/9`

Chỉ xử lý đơn chờ. Duyệt trước ngày nghỉ và cộng đủ số ngày nghỉ đúng một lần trong cùng giao dịch với đổi trạng thái. Nếu đã đến ngày nghỉ, chỉ được từ chối. Với `{"dong_y":false}`, trả `{"id":9,"trang_thai":"tu_choi","han_moi":null}` và giữ hạn cũ.

**Request JSON**

```json
{"dong_y":true}
```

**Response JSON · HTTP 200**

```json
{"id":9,"trang_thai":"da_duyet","han_moi":"2030-05-03"}
```

**Lỗi** — 404 thiếu đơn, 409 duyệt muộn hoặc xử lý lặp, 422 giá trị khác boolean.

## Chuyên cần

<a id="cc01"></a>

### CC01 · Thống kê chuyên cần cá nhân

**`GET /api/thong-ke/chuyen-can`** · Member · Thành

URL mẫu `/api/thong-ke/chuyen-can?nam=2030&thang=4`

Đếm ngày có check-in của chính Member trong tháng, kể cả khi gói hiện đã hết. Tháng trống trả số 0.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{},"query":{"nam":2030,"thang":4},"body":null}
```

**Response JSON · HTTP 200**

```json
{"nam":2030,"thang":4,"so_buoi":1}
```

**Lỗi** — 422 thiếu tháng, năm hoặc kỳ không hợp lệ.

## Báo cáo quản trị

<a id="k01"></a>

### K01 · Thống kê doanh thu theo tháng

**`GET /api/thong-ke/doanh-thu`** · Admin · Thịnh

URL mẫu `/api/thong-ke/doanh-thu?nam=2030&thang=4`

Cộng phiếu theo ngày thu, gồm cả mua và gia hạn. Tháng trống trả 0 cho cả số phiếu và doanh thu.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{},"query":{"nam":2030,"thang":4},"body":null}
```

**Response JSON · HTTP 200**

```json
{"nam":2030,"thang":4,"so_phieu":2,"doanh_thu_vnd":700000}
```

**Lỗi** — 422 thiếu hoặc sai kỳ thống kê.

<a id="k02"></a>

### K02 · Liệt kê hội viên sắp hết hạn

**`GET /api/thong-ke/sap-het-han`** · Admin · Thịnh

URL mẫu `/api/thong-ke/sap-het-han?so_ngay=7`

Lấy gói hết hạn từ hôm nay đến hết ngày thứ N sau hôm nay, gồm cả hồ sơ tạm khóa. Sắp theo hạn tăng rồi ID hội viên. Ví dụ xem ngày 25/04 khi gói chưa được gia hạn hay bảo lưu.

**Yêu cầu không có body · mô tả bằng JSON**

```json
{"path":{},"query":{"so_ngay":7},"body":null}
```

**Response JSON · HTTP 200**

```json
[{"hoi_vien_id":7,"ho_ten":"Nguyễn Ngọc Mai","dang_ky_id":12,"den_ngay":"2030-04-30","con_lai":5}]
```

**Lỗi** — 422 thiếu `so_ngay` hoặc nằm ngoài 0–30.
