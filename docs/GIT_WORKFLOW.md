# GitHub cho nhóm hai người

[Trang chủ](../README.md) · [Người phụ trách từng tệp](../PHAN_CONG.md) · [Thành](THANH.md) · [Thịnh](THINH.md)

Sau khi bộ khung đã có trên nhánh `main`, mỗi thành viên làm theo hướng dẫn dưới đây. Thư mục gốc của kho GymTrack chứa trực tiếp `app/`, `docs/`, `tests/` và `requirements.txt`.

## 1. Chọn nhánh

| Nhánh | Người sử dụng | Nội dung |
|---|---|---|
| `main` | Cả hai | Mã đã review và chạy được. |
| `thanh/hoi-vien` | Phan Đắc Thành | Hồ sơ, check-in, bảo lưu, chuyên cần, tích hợp và tài liệu chung. |
| `thinh/quan-tri` | Thịnh | SQLite, tài khoản, danh mục, thanh toán, doanh thu và sắp hết hạn. |

Mỗi người làm trên bản clone riêng. Trước khi chuyển nhánh, kiểm tra `git status`. Nếu còn thay đổi, hoàn tất hoặc lưu riêng phần đang làm để tránh mang nhầm sang nhánh khác.

## 2. Clone lần đầu

Dùng URL HTTPS của kho nhóm trong lệnh dưới đây. Chạy trong thư mục cha ở vị trí chưa có thư mục đích. Tên `GymTrack-LamViec` giúp phân biệt bản clone với bản gốc.

```powershell
git clone https://github.com/thanhp297/IE221-GYMTRACK-PROJECT.git GymTrack-LamViec
Set-Location -LiteralPath .\GymTrack-LamViec
git remote -v
git switch main
git pull --ff-only origin main
git branch --all
```

Nếu đã có bản clone, mở thư mục đó và bắt đầu từ bước đồng bộ. Không clone chồng vào dự án đang chứa bài làm.

## 3. Tạo hoặc chuyển nhánh

Nếu nhánh cá nhân chưa tồn tại, tạo từ `main` đã cập nhật. **Mỗi người chỉ chạy lệnh của mình**.

Thành dùng

```powershell
git switch -c thanh/hoi-vien
```

Thịnh dùng

```powershell
git switch -c thinh/quan-tri
```

Nếu nhánh chỉ có trên GitHub, dùng `git fetch origin` rồi `git switch --track origin/thanh/hoi-vien` hoặc `git switch --track origin/thinh/quan-tri`. Nếu đã có ở máy, dùng `git switch thanh/hoi-vien` hoặc `git switch thinh/quan-tri`. Chỉ dùng `-c` khi tạo mới.

## 4. Đồng bộ trước khi làm việc

Ví dụ cho Thành khi nhánh đã được push. Thịnh thay `thanh/hoi-vien` bằng `thinh/quan-tri` ở cả hai lệnh có tên nhánh.

```powershell
git status
git switch main
git pull --ff-only origin main
git switch thanh/hoi-vien
git pull --ff-only origin thanh/hoi-vien
git merge main
```

Nếu chưa push lần đầu, bỏ qua bước pull nhánh cá nhân. Nếu `--ff-only` dừng vì lịch sử đã phân kỳ, xem `git log --oneline --graph --all -15`, đối chiếu với bạn cùng nhóm và thống nhất cách gộp. Tránh ghi đè lịch sử đã chia sẻ.

## 5. Add, commit và push

Kiểm tra đúng nhánh, xem diff và chỉ stage tệp thuộc thay đổi. Ví dụ sau khi Thành đã hoàn thành một phần hồ sơ

```powershell
git branch --show-current
git status
git diff
git add app/models/hoi_vien.py app/schemas/hoi_vien.py
git diff --staged
git commit -m "feat(hoi-vien) thêm dữ liệu hồ sơ cá nhân"
git push -u origin thanh/hoi-vien
```

Ví dụ tương ứng cho Thịnh sau khi đã kiểm tra ràng buộc

```powershell
git branch --show-current
git status
git diff
git add app/database/schema.sql tests/test_thinh.py
git diff --staged
git commit -m "feat(database) thêm ràng buộc hồ sơ hội viên"
git push -u origin thinh/quan-tri
```

Sau lần đặt nhánh theo dõi bằng `-u`, có thể dùng `git push` trên đúng nhánh. Kiểm tra kỹ diff để tránh đưa tệp SQLite, môi trường ảo, token hoặc mật khẩu lên GitHub.

### Quy ước commit

Dùng `loại(phạm-vi) mô tả ngắn`, một ý chính cho mỗi commit. Viết mô tả bằng tiếng Việt có dấu, bắt đầu bằng động từ.

| Loại | Ví dụ |
|---|---|
| `feat` | `feat(bao-luu) thêm bước xét duyệt đơn` |
| `fix` | `fix(goi-tap) giữ nguyên hạn đã được cộng bù` |
| `test` | `test(check-in) kiểm tra hai lượt cùng ngày` |
| `docs` | `docs(api) mô tả lỗi trùng mã phiếu` |
| `refactor` | `refactor(auth) tách bước kiểm tra vai trò` |
| `chore` | `chore(deps) cập nhật thư viện dự án` |

## 6. Tạo Pull Request và review

1. Trên GitHub chọn **Pull requests → New pull request**. Chọn `base: main` và `compare` là nhánh cá nhân. Kiểm tra danh sách tệp trước khi tạo.
2. Đặt tiêu đề theo chức năng. Mô tả mã API, thay đổi dữ liệu, cách chạy thử, kết quả thực tế và phần còn chờ. Chỉ đính kèm bằng chứng đã loại bỏ dữ liệu riêng.
3. Mời người còn lại review. Người review xem **Files changed**, đối chiếu [API](API.md) và [DATABASE](DATABASE.md), thử trường hợp đúng, sai quyền và dữ liệu biên có liên quan.
4. Nếu cần sửa, tác giả commit và push tiếp vào cùng nhánh. Pull Request cập nhật theo nhánh. Người review kiểm tra lại rồi chọn **Approve** khi đạt.

## 7. Xử lý xung đột khi merge

Thực hiện trên nhánh cá nhân. Nếu Git báo conflict khi `git merge main`, kiểm tra `git status` và mở từng tệp xung đột trong VS Code.

- Đọc hai phía giữa các dấu `<<<<<<<`, `=======`, `>>>>>>>`. Trong lần merge này, **Current** là nhánh cá nhân, **Incoming** là `main`.
- Trao đổi với người phụ trách tệp. Giữ thay đổi cần thiết của cả hai, bỏ dấu xung đột và kiểm tra lại nội dung cuối.
- Ví dụ nếu chỉ [hợp đồng API](API.md) bị xung đột, sau khi sửa chạy các lệnh sau. Thay tên tệp và stage đủ các tệp đã giải quyết trong trường hợp khác.

```powershell
git add docs/API.md
git status
git diff --staged --check
git diff --staged
```

Chạy lại kiểm thử liên quan. Khi tất cả xung đột đã được giải quyết và Git vẫn đang ở trạng thái merge, hoàn tất bằng

```powershell
git merge --continue
git push
```

Nếu chọn nhầm nhánh và chưa hoàn tất merge, `git merge --abort` hủy lần merge đang diễn ra. Kiểm tra lại `git status` trước khi tiếp tục. Không dùng force push để xử lý conflict.

## 8. Merge vào main và tiếp tục

Sau khi review đạt và các kiểm tra đã qua, chọn **Merge pull request → Confirm merge** trên GitHub. Nhóm nên dùng merge commit để tiếp tục sử dụng hai nhánh dài hạn. Giữ nhánh cá nhân nếu còn làm việc. Cả hai lặp lại bước 4 rồi đẩy nhánh đã đồng bộ bằng `git push`.

Khi kiểm tra tích hợp, chạy lại máy chủ theo [README](../README.md) và thử các ca giao nhau như mua gói, check-in và bảo lưu. Ghi lỗi mới thành đầu việc cho đúng người phụ trách.
