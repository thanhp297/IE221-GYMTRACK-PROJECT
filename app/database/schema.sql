-- Lược đồ SQLite của GymTrack, gồm đúng bảy bảng theo docs/DATABASE.md.
-- Người phụ trách: Dương Gia Thịnh.
--
-- typeof(...) = 'integer' chặn số thực, vì SQLite không tự ép kiểu chặt.
-- date(x) IS x chỉ đúng khi x là một ngày có thật, dạng YYYY-MM-DD.

-- Tài khoản, vai trò và phiên đăng nhập hiện tại.
CREATE TABLE IF NOT EXISTS tai_khoan (
    id             INTEGER PRIMARY KEY CHECK (id > 0),
    ten_dang_nhap  TEXT NOT NULL COLLATE NOCASE UNIQUE
                   CHECK (length(ten_dang_nhap) BETWEEN 3 AND 32
                          AND ten_dang_nhap NOT GLOB '*[^A-Za-z0-9_]*'),
    mat_khau_bam   TEXT NOT NULL CHECK (length(mat_khau_bam) > 0),
    vai_tro        TEXT NOT NULL CHECK (vai_tro IN ('admin', 'member')),
    token_bam      TEXT UNIQUE,
    het_han_token  INTEGER
                   CHECK (het_han_token IS NULL
                          OR (typeof(het_han_token) = 'integer' AND het_han_token > 0)),
    -- Hai trường phiên cùng trống hoặc cùng có giá trị.
    CHECK ((token_bam IS NULL) = (het_han_token IS NULL))
);

-- Hồ sơ hội viên, mỗi tài khoản có tối đa một hồ sơ.
CREATE TABLE IF NOT EXISTS hoi_vien (
    id             INTEGER PRIMARY KEY CHECK (id > 0),
    tai_khoan_id   INTEGER NOT NULL UNIQUE
                   REFERENCES tai_khoan (id) ON DELETE RESTRICT,
    ho_ten         TEXT NOT NULL
                   CHECK (ho_ten = trim(ho_ten) AND length(ho_ten) BETWEEN 2 AND 80),
    so_dien_thoai  TEXT
                   CHECK (so_dien_thoai IS NULL
                          OR (length(so_dien_thoai) = 10
                              AND so_dien_thoai GLOB '0*'
                              AND so_dien_thoai NOT GLOB '*[^0-9]*')),
    trang_thai     TEXT NOT NULL DEFAULT 'hoat_dong'
                   CHECK (trang_thai IN ('hoat_dong', 'tam_khoa'))
);

-- Danh mục gói đang niêm yết.
CREATE TABLE IF NOT EXISTS goi_tap (
    id       INTEGER PRIMARY KEY CHECK (id > 0),
    ten_goi  TEXT NOT NULL UNIQUE
             CHECK (ten_goi = trim(ten_goi) AND length(ten_goi) BETWEEN 2 AND 80),
    so_ngay  INTEGER NOT NULL
             CHECK (typeof(so_ngay) = 'integer' AND so_ngay BETWEEN 1 AND 365),
    gia_vnd  INTEGER NOT NULL
             CHECK (typeof(gia_vnd) = 'integer' AND gia_vnd > 0)
);

-- Thời hạn sử dụng của từng gói đã mua.
CREATE TABLE IF NOT EXISTS dang_ky_goi_tap (
    id           INTEGER PRIMARY KEY CHECK (id > 0),
    hoi_vien_id  INTEGER NOT NULL REFERENCES hoi_vien (id) ON DELETE RESTRICT,
    goi_tap_id   INTEGER NOT NULL REFERENCES goi_tap (id) ON DELETE RESTRICT,
    tu_ngay      TEXT NOT NULL CHECK (date(tu_ngay) IS tu_ngay),
    den_ngay     TEXT NOT NULL CHECK (date(den_ngay) IS den_ngay),
    CHECK (den_ngay >= tu_ngay)
);

-- Phiếu thu khi mua hoặc gia hạn.
CREATE TABLE IF NOT EXISTS thanh_toan (
    id           INTEGER PRIMARY KEY CHECK (id > 0),
    ma_phieu     TEXT NOT NULL UNIQUE
                 CHECK (length(ma_phieu) BETWEEN 3 AND 32
                        AND ma_phieu NOT GLOB '*[^A-Z0-9-]*'),
    dang_ky_id   INTEGER NOT NULL REFERENCES dang_ky_goi_tap (id) ON DELETE RESTRICT,
    loai         TEXT NOT NULL CHECK (loai IN ('dang_ky', 'gia_han')),
    so_tien_vnd  INTEGER NOT NULL
                 CHECK (typeof(so_tien_vnd) = 'integer' AND so_tien_vnd > 0),
    ngay_thu     TEXT NOT NULL CHECK (date(ngay_thu) IS ngay_thu)
);

-- Lịch sử vào tập, mỗi người một lượt mỗi ngày.
CREATE TABLE IF NOT EXISTS check_in (
    id           INTEGER PRIMARY KEY CHECK (id > 0),
    hoi_vien_id  INTEGER NOT NULL REFERENCES hoi_vien (id) ON DELETE RESTRICT,
    ngay         TEXT NOT NULL CHECK (date(ngay) IS ngay),
    gio          TEXT NOT NULL CHECK (time(gio) IS gio),
    UNIQUE (hoi_vien_id, ngay)
);

-- Yêu cầu nghỉ và kết quả xét duyệt, kỳ nghỉ dài 1 đến 14 ngày.
CREATE TABLE IF NOT EXISTS bao_luu (
    id          INTEGER PRIMARY KEY CHECK (id > 0),
    dang_ky_id  INTEGER NOT NULL REFERENCES dang_ky_goi_tap (id) ON DELETE RESTRICT,
    tu_ngay     TEXT NOT NULL CHECK (date(tu_ngay) IS tu_ngay),
    den_ngay    TEXT NOT NULL CHECK (date(den_ngay) IS den_ngay),
    trang_thai  TEXT NOT NULL DEFAULT 'cho_duyet'
                CHECK (trang_thai IN ('cho_duyet', 'da_duyet', 'tu_choi')),
    CHECK (julianday(den_ngay) - julianday(tu_ngay) BETWEEN 0 AND 13)
);

-- Mỗi đăng ký chỉ có một đơn đang chờ hoặc đã duyệt. Đơn bị từ chối không tính.
CREATE UNIQUE INDEX IF NOT EXISTS uq_bao_luu_con_hieu_luc
    ON bao_luu (dang_ky_id) WHERE trang_thai IN ('cho_duyet', 'da_duyet');

CREATE INDEX IF NOT EXISTS ix_dang_ky_hoi_vien ON dang_ky_goi_tap (hoi_vien_id, den_ngay);
CREATE INDEX IF NOT EXISTS ix_dang_ky_goi_tap ON dang_ky_goi_tap (goi_tap_id);
CREATE INDEX IF NOT EXISTS ix_thanh_toan_dang_ky ON thanh_toan (dang_ky_id);
CREATE INDEX IF NOT EXISTS ix_thanh_toan_ngay_thu ON thanh_toan (ngay_thu);
