"use strict";

// Trang demo chỉ gọi API và hiển thị kết quả. Mọi quy tắc nghiệp vụ nằm ở máy chủ.

// --- Tiện ích ---

const $ = (id) => document.getElementById(id);

// Tạo phần tử bằng textContent, nên tên người dùng nhập không thể chèn mã HTML.
function el(the, thuocTinh = {}, ...con) {
  const nut = Object.assign(document.createElement(the), thuocTinh);
  nut.append(...con.flat(Infinity).filter((c) => c !== null && c !== undefined));
  return nut;
}

const tien = (so) => so.toLocaleString("vi-VN") + " đ";
const ngay = (iso) => iso.split("-").reverse().join("/");

// Ngày theo giờ Việt Nam, giống máy chủ.
function ngayVN(cong = 0) {
  return new Date(Date.now() + (7 + 24 * cong) * 3600e3).toISOString().slice(0, 10);
}

// Mỗi mã cách mã trước ít nhất một giây, để hai biểu mẫu không nhận mã trùng.
let lucPhieuCuoi = 0;
function maPhieuMoi() {
  lucPhieuCuoi = Math.max(Date.now(), lucPhieuCuoi + 1000);
  const luc = new Date(lucPhieuCuoi + 7 * 3600e3).toISOString().replace(/\D/g, "");
  return `PT-${luc.slice(2, 8)}-${luc.slice(8, 14)}`;
}

let henGio;
function thongBao(noiDung, laLoi = false) {
  const o = $("thong-bao");
  o.textContent = noiDung;
  o.className = laLoi ? "hien loi" : "hien";
  clearTimeout(henGio);
  henGio = setTimeout(() => (o.className = ""), 5000);
}

// --- Phiên đăng nhập ---

// sessionStorage tách theo tab, nên mở được Admin và Member ở hai tab cùng lúc.
const docPhien = () => JSON.parse(sessionStorage.getItem("phien") || "null");

function luuPhien(phien) {
  if (phien) sessionStorage.setItem("phien", JSON.stringify(phien));
  else sessionStorage.removeItem("phien");
}

// --- Tiến độ demo ---

// localStorage dùng chung giữa các tab, nên tab Admin và Member cộng dồn vào một danh sách.
// Chỉ lưu mã HTTP và các ID vừa gặp, không lưu token hay mật khẩu.
const docKho = (ten) => JSON.parse(localStorage.getItem(ten) || "{}");
const ghiKho = (ten, them) =>
  localStorage.setItem(ten, JSON.stringify({ ...docKho(ten), ...them }));

function ghiTienDo(viec, maHttp, nhan) {
  const ma = viec.match(/^[A-Z]+\d\d/)?.[0];
  if (!ma) return;
  // Đã từng thành công thì giữ dấu, dù lần sau cố tình gọi lỗi.
  const daGoi = docKho("da-goi");
  if (!(daGoi[ma] < 400)) ghiKho("da-goi", { [ma]: maHttp });
  if (maHttp >= 400) return;

  // Nhớ ID mới nhất để điền sẵn cho lần gọi tiếp theo.
  const dk = nhan.dang_ky;
  if (ma === "T01") ghiKho("id-moi", { hoiVien: nhan.hoi_vien_id });
  if (ma === "G03") ghiKho("id-moi", { goi: nhan.id, gia: nhan.gia_vnd });
  if (ma === "G04") ghiKho("id-moi", { goi: nhan.id, gia: nhan.gia_vnd });
  if (ma === "B01") ghiKho("id-moi", { don: nhan.id });
  if (dk) ghiKho("id-moi", { dangKy: dk.dang_ky_id, phieu: nhan.thanh_toan.ma_phieu });
}

// --- Gọi API và ghi nhật ký ---

function cheBiMat(duLieu) {
  return JSON.stringify(
    duLieu,
    (khoa, giaTri) => (["mat_khau", "access_token"].includes(khoa) ? "••••••" : giaTri),
    2
  );
}

function ghiNhatKy(viec, phuongThuc, url, gui, ma, nhan) {
  const chiTiet = el("details", {},
    el("summary", {},
      el("span", { className: `ma ${ma < 400 ? "ok" : "loi"}`, textContent: ma || "Lỗi" }),
      el("span", { className: "url", textContent: `${phuongThuc} ${url}` }),
      el("span", { className: "viec", textContent: viec })
    ),
    gui && el("p", { className: "nhan-json", textContent: "Gửi" }),
    gui && el("pre", { textContent: cheBiMat(gui) }),
    el("p", { className: "nhan-json", textContent: "Nhận" }),
    el("pre", { textContent: cheBiMat(nhan) })
  );
  // Mở sẵn các thao tác ghi và lỗi, vì đó là phần cần chỉ khi demo.
  chiTiet.open = phuongThuc !== "GET" || !(ma < 400);
  $("nhat-ky").prepend(el("li", {}, chiTiet));
}

async function goi(viec, phuongThuc, url, gui, token = docPhien()?.token) {
  const headers = {};
  if (gui) headers["Content-Type"] = "application/json";
  if (token) headers.Authorization = `Bearer ${token}`;
  let phanHoi, nhan;
  try {
    phanHoi = await fetch(url, { method: phuongThuc, headers, body: gui && JSON.stringify(gui) });
    nhan = await phanHoi.json();
  } catch {
    const loi = { ma_loi: "MAT_KET_NOI", thong_bao: "Không kết nối được máy chủ." };
    ghiNhatKy(viec, phuongThuc, url, gui, phanHoi?.status ?? 0, loi);
    throw new Error(loi.thong_bao);
  }
  ghiNhatKy(viec, phuongThuc, url, gui, phanHoi.status, nhan);
  ghiTienDo(viec, phanHoi.status, nhan);
  if (phanHoi.ok) return nhan;
  if (nhan.ma_loi === "CAN_DANG_NHAP" && token) {
    luuPhien(null);
    veTrang();
  }
  throw new Error(nhan.thong_bao || "Yêu cầu không thành công.");
}

// Chạy một thao tác ghi: khóa nút, báo kết quả rồi tải lại trang nếu thành công.
async function thucHien(nut, viec, xong) {
  nut.disabled = true;
  try {
    const kq = await viec();
    thongBao(typeof xong === "function" ? xong(kq) : xong);
    await veTrang();
  } catch (loi) {
    thongBao(loi.message, true);
  } finally {
    nut.disabled = false;
  }
}

// --- Thành phần giao diện ---

function o(nhan, ten, thuocTinh = {}) {
  return el("label", {}, nhan, el("input", { name: ten, required: true, ...thuocTinh }));
}
const oSo = (nhan, ten, thuocTinh) => o(nhan, ten, { type: "number", min: 1, ...thuocTinh });

function oChon(nhan, ten, cacMuc) {
  return el("label", {}, nhan,
    el("select", { name: ten, required: true },
      cacMuc.map(([giaTri, chu]) => el("option", { value: giaTri, textContent: chu }))));
}

function bieuMau(cacO, tenNut, gui, xong, lop = "") {
  const nut = el("button", { className: "chinh", textContent: tenNut });
  const form = el("form", { className: lop }, cacO, nut);
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    thucHien(nut, () => gui(Object.fromEntries(new FormData(form))), xong);
  });
  return form;
}

function nutBam(chu, viec, xong, lop = "") {
  const nut = el("button", { type: "button", textContent: chu, className: lop });
  nut.addEventListener("click", () => thucHien(nut, viec, xong));
  return nut;
}

const the = (tieuDe, ...con) => el("section", { className: "the" }, el("h2", { textContent: tieuDe }), con);
const chuMo = (chu) => el("p", { className: "mo", textContent: chu });

// cot: [tiêu đề, hàm lấy nội dung ô, lớp CSS]
function bang(cot, dong, khiTrong) {
  if (!dong.length) return chuMo(khiTrong);
  return el("div", { className: "cuon" }, el("table", {},
    el("thead", {}, el("tr", {}, cot.map(([ten, , lop]) => el("th", { textContent: ten, className: lop || "" })))),
    el("tbody", {}, dong.map((d) =>
      el("tr", {}, cot.map(([, lay, lop]) => el("td", { className: lop || "" }, lay(d))))))));
}

const TRANG_THAI = {
  hoat_dong: ["Hoạt động", "--la"],
  tam_khoa: ["Tạm khóa", "--do"],
  cho_duyet: ["Chờ duyệt", "--vang"],
  da_duyet: ["Đã duyệt", "--la"],
  tu_choi: ["Từ chối", "--do"],
};
function nhanTrangThai(ma) {
  const [chu, mau] = TRANG_THAI[ma];
  const nhan = el("span", { className: "nhan", textContent: chu });
  nhan.style.setProperty("--mau", `var(${mau})`);
  return nhan;
}

const cotGoi = [
  ["Tên gói", (g) => g.ten_goi],
  ["Số ngày", (g) => String(g.so_ngay), "so"],
  ["Giá", (g) => tien(g.gia_vnd), "so"],
];
const layGoi = () => goi("G01 · Danh mục gói", "GET", "/api/goi-tap");
const layHoiVien = () => goi("H01 · Danh sách hội viên", "GET", "/api/hoi-vien");

// --- Trang công khai ---

async function trangDangNhap() {
  const vao = async (d) => {
    const kq = await goi("T02 · Đăng nhập", "POST", "/api/dang-nhap",
      { ten_dang_nhap: d.ten_dang_nhap, mat_khau: d.mat_khau }, null);
    luuPhien({ token: kq.access_token, vaiTro: kq.vai_tro, ten: d.ten_dang_nhap });
    trang = null;
  };
  const cacGoi = await layGoi();
  return [
    el("h1", { textContent: "Quản lý phòng gym" }),
    el("div", { className: "luoi" },
      the("Đăng nhập", bieuMau([
        o("Tên đăng nhập", "ten_dang_nhap", { autocomplete: "username" }),
        o("Mật khẩu", "mat_khau", { type: "password", autocomplete: "current-password" }),
      ], "Đăng nhập", vao, "Đã đăng nhập.")),
      the("Đăng ký hội viên", bieuMau([
        o("Họ tên", "ho_ten", { autocomplete: "name" }),
        o("Tên đăng nhập", "ten_dang_nhap", { autocomplete: "username" }),
        o("Mật khẩu, từ 8 ký tự", "mat_khau", { type: "password", autocomplete: "new-password" }),
      ], "Đăng ký", async (d) => {
        await goi("T01 · Đăng ký", "POST", "/api/dang-ky", d, null);
        await vao(d);
      }, "Đã tạo tài khoản và đăng nhập."))
    ),
    the("Các gói đang bán", bang(cotGoi, cacGoi, "Chưa có gói nào. Admin đăng nhập để thêm gói.")),
  ];
}

// --- Trang Admin ---

// Kết quả xem chi tiết gần nhất của H02 và G02.
let hoiVienXem = null;
let goiXem = null;

const theChiTiet = (tieuDe, cacDong) => the(tieuDe, el("dl", {},
  cacDong.map(([ten, giaTri]) => [el("dt", { textContent: ten }), el("dd", {}, giaTri)])));

async function trangHoiVien() {
  const ds = await layHoiVien();
  const xem = (h) => nutBam("Xem", async () => {
    hoiVienXem = await goi("H02 · Xem một hội viên", "GET", `/api/hoi-vien/${h.id}`);
  }, `Đã tải hồ sơ ${h.ho_ten}.`);
  const x = hoiVienXem;
  return [
    el("h1", { textContent: "Hội viên" }),
    x && theChiTiet(`Hồ sơ hội viên ${x.id}`, [
      ["Họ tên", x.ho_ten],
      ["Điện thoại", x.so_dien_thoai || "Chưa có"],
      ["Trạng thái", nhanTrangThai(x.trang_thai)],
    ]),
    el("section", { className: "the" }, bang([
      ["Mã", (h) => String(h.id)],
      ["Họ tên", (h) => h.ho_ten],
      ["Điện thoại", (h) => h.so_dien_thoai || "Chưa có"],
      ["Trạng thái", (h) => nhanTrangThai(h.trang_thai)],
      ["", (h) => {
        const khoa = h.trang_thai === "hoat_dong";
        return [xem(h), nutBam(khoa ? "Tạm khóa" : "Mở khóa",
          async () => {
            hoiVienXem = await goi("H03 · Đổi trạng thái", "PUT", `/api/hoi-vien/${h.id}`, {
              ho_ten: h.ho_ten,
              so_dien_thoai: h.so_dien_thoai,
              trang_thai: khoa ? "tam_khoa" : "hoat_dong",
            });
          },
          khoa ? `Đã tạm khóa ${h.ho_ten}.` : `Đã mở khóa ${h.ho_ten}.`,
          khoa ? "nguy" : "")];
      }, "nut"],
    ], ds, "Chưa có hội viên. Đăng xuất rồi đăng ký một tài khoản để thử.")),
  ];
}

let goiDangSua = null;

async function trangGoiTap() {
  const ds = await layGoi();
  const sua = ds.find((g) => g.id === goiDangSua);
  const giaTri = (d) => ({ ten_goi: d.ten_goi, so_ngay: Number(d.so_ngay), gia_vnd: Number(d.gia_vnd) });

  const nutSua = (g) => {
    const nut = el("button", { type: "button", textContent: "Sửa" });
    nut.addEventListener("click", () => { goiDangSua = g.id; veTrang(); });
    return nut;
  };
  // Bấm lần đầu để hỏi lại, bấm lần hai mới xóa.
  const nutXoa = (g) => {
    const nut = el("button", { type: "button", textContent: "Xóa", className: "nguy" });
    nut.addEventListener("click", () => {
      if (nut.textContent === "Xóa") { nut.textContent = "Bấm lại để xóa"; return; }
      nut.textContent = "Xóa";
      thucHien(nut, () => goi("G05 · Xóa gói", "DELETE", `/api/goi-tap/${g.id}`), `Đã xóa ${g.ten_goi}.`);
    });
    return nut;
  };
  const nutXem = (g) => nutBam("Xem", async () => {
    goiXem = await goi("G02 · Xem một gói", "GET", `/api/goi-tap/${g.id}`);
  }, `Đã tải ${g.ten_goi}.`);
  // Gói vừa sửa hoặc xóa thì không hiện thông tin cũ.
  const x = ds.some((g) => JSON.stringify(g) === JSON.stringify(goiXem)) ? goiXem : null;
  const huy = el("button", { type: "button", textContent: "Hủy sửa", hidden: !sua });
  huy.addEventListener("click", () => { goiDangSua = null; veTrang(); });

  return [
    el("h1", { textContent: "Gói tập" }),
    x && theChiTiet(`Gói số ${x.id}`, [
      ["Tên gói", x.ten_goi],
      ["Số ngày", String(x.so_ngay)],
      ["Giá", tien(x.gia_vnd)],
    ]),
    the(sua ? `Sửa ${sua.ten_goi}` : "Thêm gói", bieuMau([
      o("Tên gói", "ten_goi", { value: sua?.ten_goi ?? "" }),
      oSo("Số ngày", "so_ngay", { value: sua?.so_ngay ?? 30, max: 365 }),
      oSo("Giá (VND)", "gia_vnd", { value: sua?.gia_vnd ?? 350000 }),
      huy,
    ], sua ? "Lưu thay đổi" : "Thêm gói", async (d) => {
      if (sua) await goi("G04 · Sửa gói", "PUT", `/api/goi-tap/${sua.id}`, giaTri(d));
      else await goi("G03 · Thêm gói", "POST", "/api/goi-tap", giaTri(d));
      goiDangSua = null;
    }, sua ? "Đã lưu gói." : "Đã thêm gói.", "ngang")),
    el("section", { className: "the" },
      bang([...cotGoi, ["", (g) => [nutXem(g), nutSua(g), nutXoa(g)], "nut"]], ds, "Chưa có gói nào.")),
  ];
}

// Giữ giữa các lần vẽ lại, để vừa bán xong là gia hạn được ngay.
let giaHanCho = { dangKy: "", tien: "" };
let phieuVuaThu = null;

async function trangThuTien() {
  const [hoiVien, cacGoi] = await Promise.all([layHoiVien(), layGoi()]);

  const formBan = hoiVien.length && cacGoi.length ? bieuMau([
    oChon("Hội viên", "hoi_vien_id", hoiVien.map((h) => [h.id, `${h.id}. ${h.ho_ten}`])),
    oChon("Gói tập", "goi_tap_id", cacGoi.map((g) => [g.id, `${g.ten_goi}, ${g.so_ngay} ngày`])),
    o("Mã phiếu", "ma_phieu", { value: maPhieuMoi() }),
    oSo("Số tiền đã thu (VND)", "so_tien_vnd", { value: cacGoi[0].gia_vnd }),
  ], "Bán gói", async (d) => {
    const kq = await goi("D01 · Bán gói", "POST", "/api/dang-ky-goi", {
      hoi_vien_id: Number(d.hoi_vien_id),
      goi_tap_id: Number(d.goi_tap_id),
      ma_phieu: d.ma_phieu,
      so_tien_vnd: Number(d.so_tien_vnd),
    });
    giaHanCho = { dangKy: kq.dang_ky.dang_ky_id, tien: kq.thanh_toan.so_tien_vnd };
    phieuVuaThu = kq.thanh_toan;
    return kq;
  }, (kq) => `Đã bán gói, hạn đến ${ngay(kq.dang_ky.den_ngay)}.`)
    : chuMo("Cần có ít nhất một hội viên và một gói để bán.");

  // Đổi gói thì điền lại giá niêm yết.
  formBan.querySelector("[name=goi_tap_id]")?.addEventListener("change", (e) => {
    formBan.querySelector("[name=so_tien_vnd]").value =
      cacGoi.find((g) => g.id === Number(e.target.value)).gia_vnd;
  });

  return [
    el("h1", { textContent: "Thu tiền tại quầy" }),
    el("div", { className: "luoi" },
      the("Bán gói mới", formBan),
      the("Gia hạn", bieuMau([
        oSo("Mã đăng ký", "dang_ky_id", { value: giaHanCho.dangKy }),
        o("Mã phiếu", "ma_phieu", { value: maPhieuMoi() }),
        oSo("Số tiền đã thu (VND)", "so_tien_vnd", { value: giaHanCho.tien }),
      ], "Gia hạn", async (d) => {
        const kq = await goi("D02 · Gia hạn", "POST", `/api/dang-ky-goi/${Number(d.dang_ky_id)}/gia-han`,
          { ma_phieu: d.ma_phieu, so_tien_vnd: Number(d.so_tien_vnd) });
        phieuVuaThu = kq.thanh_toan;
        return kq;
      }, (kq) => `Đã gia hạn đến ${ngay(kq.dang_ky.den_ngay)}.`),
      chuMo("Tìm mã đăng ký bằng cách tra phiếu thu bên dưới, hoặc xem mục Báo cáo."))
    ),
    the("Tra phiếu thu",
      bieuMau([o("Mã phiếu", "ma_phieu", { value: phieuVuaThu?.ma_phieu ?? "" })], "Tra phiếu",
        async (d) => {
          phieuVuaThu = await goi("D03 · Tra phiếu", "GET", `/api/thanh-toan/${encodeURIComponent(d.ma_phieu)}`);
        }, "Đã tìm thấy phiếu.", "ngang"),
      phieuVuaThu && bang([
        ["Mã phiếu", (p) => p.ma_phieu],
        ["Mã đăng ký", (p) => String(p.dang_ky_id)],
        ["Loại", (p) => (p.loai === "dang_ky" ? "Mua mới" : "Gia hạn")],
        ["Ngày thu", (p) => ngay(p.ngay_thu)],
        ["Số tiền", (p) => tien(p.so_tien_vnd), "so"],
      ], [phieuVuaThu])),
  ];
}

async function trangDuyetDon() {
  const [don, hoiVien] = await Promise.all([
    goi("B02 · Danh sách đơn", "GET", "/api/bao-luu"), layHoiVien(),
  ]);
  const ten = Object.fromEntries(hoiVien.map((h) => [h.id, h.ho_ten]));
  const xet = (d, dongY) => nutBam(dongY ? "Duyệt" : "Từ chối",
    () => goi("B03 · Xét đơn", "PUT", `/api/bao-luu/${d.id}`, { dong_y: dongY }),
    (kq) => (kq.han_moi ? `Đã duyệt, hạn mới ${ngay(kq.han_moi)}.` : "Đã từ chối đơn."),
    dongY ? "" : "nguy");
  return [
    el("h1", { textContent: "Đơn bảo lưu" }),
    el("section", { className: "the" }, bang([
      ["Hội viên", (d) => ten[d.hoi_vien_id]],
      ["Nghỉ từ", (d) => ngay(d.tu_ngay)],
      ["Đến", (d) => ngay(d.den_ngay)],
      ["Trạng thái", (d) => nhanTrangThai(d.trang_thai)],
      ["", (d) => (d.trang_thai === "cho_duyet" ? [xet(d, true), xet(d, false)] : ""), "nut"],
    ], don, "Chưa có đơn nào.")),
  ];
}

let ky = { nam: Number(ngayVN().slice(0, 4)), thang: Number(ngayVN().slice(5, 7)) };
let soNgayToi = 30;

const formKy = () => bieuMau([
  oSo("Tháng", "thang", { value: ky.thang, max: 12 }),
  oSo("Năm", "nam", { value: ky.nam, max: 9999 }),
], "Xem", async (d) => { ky = { nam: Number(d.nam), thang: Number(d.thang) }; }, "Đã cập nhật.", "ngang");

async function trangBaoCao() {
  const [dt, sap] = await Promise.all([
    goi("K01 · Doanh thu", "GET", `/api/thong-ke/doanh-thu?nam=${ky.nam}&thang=${ky.thang}`),
    goi("K02 · Sắp hết hạn", "GET", `/api/thong-ke/sap-het-han?so_ngay=${soNgayToi}`),
  ]);
  const nutGiaHan = (d) => {
    const nut = el("button", { type: "button", textContent: "Gia hạn" });
    nut.addEventListener("click", () => {
      giaHanCho = { dangKy: d.dang_ky_id, tien: "" };
      trang = "Thu tiền";
      veTrang();
    });
    return nut;
  };
  return [
    el("h1", { textContent: "Báo cáo" }),
    the("Doanh thu theo tháng",
      el("p", { className: "lon", textContent: tien(dt.doanh_thu_vnd) }),
      chuMo(`${dt.so_phieu} phiếu thu trong tháng ${dt.thang}/${dt.nam}`), formKy()),
    the("Hội viên sắp hết hạn",
      bieuMau([oSo("Trong số ngày tới (0–30)", "so_ngay", { value: soNgayToi, min: 0, max: 30 })], "Lọc",
        async (d) => { soNgayToi = Number(d.so_ngay); }, "Đã cập nhật.", "ngang"),
      bang([
        ["Hội viên", (d) => d.ho_ten],
        ["Mã đăng ký", (d) => String(d.dang_ky_id)],
        ["Hạn cuối", (d) => ngay(d.den_ngay)],
        ["Còn lại", (d) => (d.con_lai ? `${d.con_lai} ngày` : "Hôm nay"), "so"],
        ["", nutGiaHan, "nut"],
      ], sap, "Không có gói nào hết hạn trong khoảng này.")),
  ];
}

// --- Trang Member ---

async function trangTapLuyen() {
  const [goiHT, lichSu, cc] = await Promise.all([
    goi("H06 · Gói hiện tại", "GET", "/api/toi/goi-tap"),
    goi("C02 · Lịch sử tập", "GET", "/api/check-in"),
    goi("CC01 · Chuyên cần", "GET", `/api/thong-ke/chuyen-can?nam=${ky.nam}&thang=${ky.thang}`),
  ]);
  const g = goiHT.goi;
  return [
    el("h1", { textContent: "Tập luyện" }),
    el("div", { className: "luoi" },
      the("Gói hiện tại",
        g ? el("p", { className: "lon", textContent: g.ten_goi }) : chuMo("Bạn chưa có gói. Hãy mua tại quầy."),
        g && chuMo(`Từ ${ngay(g.tu_ngay)} đến hết ${ngay(g.den_ngay)}`),
        nutBam("Check-in", () => goi("C01 · Check-in", "POST", "/api/check-in"),
          (kq) => `Đã check-in lúc ${kq.gio.slice(0, 5)}.`, "chinh")),
      the("Chuyên cần",
        el("p", { className: "lon", textContent: `${cc.so_buoi} buổi` }),
        chuMo(`Trong tháng ${cc.thang}/${cc.nam}`), formKy())
    ),
    g && the("Bảo lưu",
      bieuMau([
        o("Nghỉ từ ngày", "tu_ngay", { type: "date", min: ngayVN(1), value: ngayVN(1) }),
        oSo("Số ngày nghỉ (1–14)", "so_ngay", { value: 3, max: 14 }),
      ], "Gửi đơn", (d) => goi("B01 · Gửi đơn", "POST", "/api/bao-luu",
        { tu_ngay: d.tu_ngay, so_ngay: Number(d.so_ngay) }), "Đã gửi đơn, chờ Admin duyệt.", "ngang"),
      bang([
        ["Nghỉ từ", (d) => ngay(d.tu_ngay)],
        ["Đến", (d) => ngay(d.den_ngay)],
        ["Trạng thái", (d) => nhanTrangThai(d.trang_thai)],
      ], goiHT.bao_luu, "Gói này chưa có đơn bảo lưu.")),
    the("Lịch sử tập", bang([
      ["Ngày", (b) => ngay(b.ngay)],
      ["Giờ vào", (b) => b.gio.slice(0, 5)],
    ], lichSu, "Chưa có buổi tập nào.")),
  ];
}

async function trangHoSo() {
  const h = await goi("H04 · Hồ sơ của tôi", "GET", "/api/toi");
  return [
    el("h1", { textContent: "Hồ sơ của tôi" }),
    el("section", { className: "the" },
      el("p", {}, `Mã hội viên ${h.id}. `, nhanTrangThai(h.trang_thai)),
      bieuMau([
        o("Họ tên", "ho_ten", { value: h.ho_ten }),
        o("Số điện thoại, để trống nếu không có", "so_dien_thoai",
          { type: "tel", value: h.so_dien_thoai ?? "", required: false }),
      ], "Lưu hồ sơ", (d) => goi("H05 · Sửa hồ sơ", "PUT", "/api/toi",
        { ho_ten: d.ho_ten, so_dien_thoai: d.so_dien_thoai || null }), "Đã lưu hồ sơ.")),
  ];
}

// --- Tất cả API ---

// [mã, tên, quyền, phương thức, đường dẫn, body mẫu]. `n` là các ID vừa dùng gần nhất.
function danhSachApi(n) {
  const hv = n.hoiVien ?? 1, g = n.goi ?? 1, dk = n.dangKy ?? 1, don = n.don ?? 1;
  const gia = n.gia ?? 350000;
  const kyUrl = `nam=${ky.nam}&thang=${ky.thang}`;
  const taiKhoan = { ten_dang_nhap: "", mat_khau: "" };
  const hoSo = { ho_ten: "Nguyễn Ngọc Mai", so_dien_thoai: "0901234567" };
  const goiMau = { ten_goi: "Gói sinh viên", so_ngay: 30, gia_vnd: gia };
  const phieu = () => ({ ma_phieu: maPhieuMoi(), so_tien_vnd: gia });
  return {
    "Tài khoản": [
      ["T01", "Đăng ký", "Công khai", "POST", "/api/dang-ky", { ...taiKhoan, ho_ten: "Nguyễn Ngọc Mai" }],
      ["T02", "Đăng nhập", "Công khai", "POST", "/api/dang-nhap", taiKhoan],
    ],
    "Hội viên": [
      ["H01", "Danh sách hội viên", "Admin", "GET", "/api/hoi-vien"],
      ["H02", "Xem một hội viên", "Admin", "GET", `/api/hoi-vien/${hv}`],
      ["H03", "Sửa hồ sơ và trạng thái", "Admin", "PUT", `/api/hoi-vien/${hv}`, { ...hoSo, trang_thai: "hoat_dong" }],
      ["H04", "Hồ sơ của tôi", "Member", "GET", "/api/toi"],
      ["H05", "Sửa hồ sơ của tôi", "Member", "PUT", "/api/toi", hoSo],
      ["H06", "Gói hiện tại và đơn bảo lưu", "Member", "GET", "/api/toi/goi-tap"],
    ],
    "Gói tập": [
      ["G01", "Danh mục gói", "Công khai", "GET", "/api/goi-tap"],
      ["G02", "Xem một gói", "Công khai", "GET", `/api/goi-tap/${g}`],
      ["G03", "Thêm gói", "Admin", "POST", "/api/goi-tap", goiMau],
      ["G04", "Sửa gói", "Admin", "PUT", `/api/goi-tap/${g}`, goiMau],
      ["G05", "Xóa gói chưa bán", "Admin", "DELETE", `/api/goi-tap/${g}`],
    ],
    "Thu tiền": [
      ["D01", "Bán gói", "Admin", "POST", "/api/dang-ky-goi", { hoi_vien_id: hv, goi_tap_id: g, ...phieu() }],
      ["D02", "Gia hạn", "Admin", "POST", `/api/dang-ky-goi/${dk}/gia-han`, phieu()],
      ["D03", "Tra phiếu thu", "Admin", "GET", `/api/thanh-toan/${n.phieu ?? "PT-001"}`],
    ],
    "Check-in và chuyên cần": [
      ["C01", "Check-in", "Member", "POST", "/api/check-in"],
      ["C02", "Lịch sử tập", "Member", "GET", "/api/check-in"],
      ["CC01", "Chuyên cần theo tháng", "Member", "GET", `/api/thong-ke/chuyen-can?${kyUrl}`],
    ],
    "Bảo lưu": [
      ["B01", "Gửi đơn", "Member", "POST", "/api/bao-luu", { tu_ngay: ngayVN(1), so_ngay: 3 }],
      ["B02", "Danh sách đơn", "Admin", "GET", "/api/bao-luu"],
      ["B03", "Duyệt hoặc từ chối", "Admin", "PUT", `/api/bao-luu/${don}`, { dong_y: true }],
    ],
    "Báo cáo": [
      ["K01", "Doanh thu theo tháng", "Admin", "GET", `/api/thong-ke/doanh-thu?${kyUrl}`],
      ["K02", "Sắp hết hạn", "Admin", "GET", "/api/thong-ke/sap-het-han?so_ngay=30"],
    ],
  };
}

function trangTatCaApi() {
  const tienDo = el("p", { className: "lon" });
  const dauMuc = {};

  function veTienDo() {
    const daGoi = docKho("da-goi");
    const xong = Object.keys(dauMuc).filter((ma) => daGoi[ma] < 400).length;
    tienDo.textContent = `${xong}/${Object.keys(dauMuc).length}`;
    for (const [ma, dau] of Object.entries(dauMuc)) {
      const kq = daGoi[ma];
      dau.textContent = !kq ? "Chưa gọi" : kq < 400 ? `Đã chạy, ${kq}` : `Mới gặp lỗi ${kq}`;
      dau.style.setProperty("--mau", `var(${!kq ? "--vien" : kq < 400 ? "--la" : "--do"})`);
    }
  }

  // Mẫu được tạo lúc mở mục, để luôn dùng ID mới nhất.
  function mucApi([ma, ten, quyen, phuongThuc, url]) {
    dauMuc[ma] = el("span", { className: "nhan" });
    const cho = el("div", { className: "goi-api" });
    const muc = el("details", { className: "muc-api" },
      el("summary", {},
        el("strong", { textContent: ma }),
        el("span", {}, ten, el("span", { className: "duong-dan", textContent: `${phuongThuc} ${url.split("?")[0]}` })),
        el("span", { className: "mo", textContent: quyen }),
        dauMuc[ma]),
      cho);
    muc.addEventListener("toggle", () => {
      if (!muc.open) return;
      const [, , , , urlMau, mau] = Object.values(danhSachApi(docKho("id-moi"))).flat().find((a) => a[0] === ma);
      const oUrl = o("Đường dẫn", "url", { value: urlMau, pattern: "/api/.*" });
      const oBody = mau && el("label", {}, "Body JSON",
        el("textarea", { name: "body", rows: Object.keys(mau).length + 2, spellcheck: false,
          value: JSON.stringify(mau, null, 2) }));
      const nut = el("button", { className: "chinh", textContent: `Gọi ${ma}` });
      const form = el("form", {}, oUrl, oBody, nut);
      form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const d = Object.fromEntries(new FormData(form));
        let gui;
        try {
          gui = d.body === undefined ? undefined : JSON.parse(d.body);
        } catch {
          thongBao("Body chưa đúng cú pháp JSON.", true);
          return;
        }
        nut.disabled = true;
        try {
          const kq = await goi(`${ma} · ${ten}`, phuongThuc, d.url, gui, ["T01", "T02"].includes(ma) ? null : undefined);
          thongBao(`${ma} thành công. Xem JSON ở nhật ký.`);
          if (ma === "T02") {
            // Token cũ của tài khoản này vừa bị thay, nên chuyển sang phiên mới.
            luuPhien({ token: kq.access_token, vaiTro: kq.vai_tro, ten: gui.ten_dang_nhap });
            await veTrang();
          }
        } catch (loi) {
          thongBao(loi.message, true);
        } finally {
          nut.disabled = false;
          veTienDo();
        }
      });
      cho.replaceChildren(form);
    });
    return muc;
  }

  const nhom = Object.entries(danhSachApi(docKho("id-moi"))).map(([ten, cacApi]) => the(ten, cacApi.map(mucApi)));
  const lamLai = el("button", { type: "button", textContent: "Đánh dấu lại từ đầu" });
  lamLai.addEventListener("click", () => {
    // Bỏ cả ID đã nhớ, vì chúng không còn đúng sau khi xóa tệp dữ liệu demo.
    localStorage.removeItem("da-goi");
    localStorage.removeItem("id-moi");
    veTrang();
  });
  veTienDo();
  return [
    el("h1", { textContent: "Tất cả API" }),
    el("section", { className: "the" }, tienDo,
      chuMo("API đã chạy thành công, tính cả khi dùng các trang khác và tab khác. Mỗi API dùng quyền của tài khoản đang đăng nhập, sai vai trò sẽ nhận 403."),
      lamLai),
    ...nhom,
  ];
}

// --- Điều hướng ---

const MENU = {
  khach: { "Đăng nhập": trangDangNhap, "Tất cả API": trangTatCaApi },
  admin: {
    "Hội viên": trangHoiVien,
    "Gói tập": trangGoiTap,
    "Thu tiền": trangThuTien,
    "Đơn bảo lưu": trangDuyetDon,
    "Báo cáo": trangBaoCao,
    "Tất cả API": trangTatCaApi,
  },
  member: { "Tập luyện": trangTapLuyen, "Hồ sơ": trangHoSo, "Tất cả API": trangTatCaApi },
};

let trang = null;
let luotVe = 0;

async function veTrang() {
  const luot = ++luotVe;
  const phien = docPhien();
  const menu = MENU[phien?.vaiTro ?? "khach"];
  if (!menu[trang]) trang = Object.keys(menu)[0];

  $("menu").replaceChildren(...Object.keys(menu).map((ten) => {
    const nut = el("button", { type: "button", textContent: ten });
    if (ten === trang) nut.setAttribute("aria-current", "page");
    nut.addEventListener("click", () => { trang = ten; goiDangSua = null; veTrang(); });
    return nut;
  }));
  const thoat = el("button", { type: "button", textContent: "Đăng xuất" });
  thoat.addEventListener("click", () => { luuPhien(null); location.reload(); });
  $("tai-khoan").replaceChildren(
    ...(phien ? [`${phien.ten} (${phien.vaiTro === "admin" ? "Admin" : "Member"})`, thoat] : []));
  $("thu-403").hidden = !phien;

  let noiDung;
  try {
    noiDung = await menu[trang]();
  } catch (loi) {
    const thuLai = el("button", { type: "button", textContent: "Tải lại" });
    thuLai.addEventListener("click", veTrang);
    noiDung = [el("p", { textContent: loi.message }), thuLai];
  }
  // Bỏ kết quả cũ nếu người dùng đã chuyển trang trong lúc chờ.
  if (luot === luotVe) $("noi-dung").replaceChildren(...noiDung.filter(Boolean));
}

const thuLoi = (viec) => viec().catch((loi) => thongBao(loi.message, true));

$("xoa-nhat-ky").addEventListener("click", () => $("nhat-ky").replaceChildren());
$("thu-401").addEventListener("click", () =>
  thuLoi(() => goi("Thử · Không gửi token", "GET", "/api/hoi-vien", undefined, null)));
$("thu-403").addEventListener("click", () => thuLoi(() =>
  docPhien().vaiTro === "admin"
    ? goi("Thử · Admin gọi API của Member", "GET", "/api/toi")
    : goi("Thử · Member gọi API của Admin", "GET", "/api/hoi-vien")));

veTrang();
