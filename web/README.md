# Ứng dụng web chạy thật

Giao diện, REST API và MySQL kết nối với nhau, điểm được lưu trong cơ sở dữ liệu. Chạy trên Windows 10/11 64-bit, không cần quyền quản trị.

## Cài đặt (một lần, cần Internet)

1. Cài [Python](https://www.python.org/downloads/) 3.12 trở lên, chọn **Add python.exe to PATH** (bỏ qua nếu đã có).
2. Bấm đúp `cai_dat.bat`. Script tự tải MySQL 8.0 (khoảng 235 MB), cài thư viện Python, tạo CSDL và nạp dữ liệu mẫu.

Mọi thứ nằm trong `%LOCALAPPDATA%\QLDiem`, kể cả mật khẩu CSDL và khóa JWT được sinh ngẫu nhiên cho từng máy. Muốn gỡ thì chạy `dung_mysql.bat` rồi xóa thư mục đó.

## Chạy

Bấm đúp `chay_web.bat`, trình duyệt tự mở http://localhost:8000. Khi chạy không cần Internet. Đóng cửa sổ đen để dừng web.

| Tên đăng nhập | Vai trò |
| :--- | :--- |
| `gvg_an` | Nhà giáo giảng dạy (Công nghệ thông tin) |
| `gvct_dung` | Nhà giáo chấm thi (Công nghệ thông tin) |
| `khoa_cntt` | Khoa chuyên môn (Khoa Công nghệ thông tin) |
| `pdt_admin` | Phòng ĐT&NCKH |
| `gvg_lan`, `gvct_hoa`, `khoa_cokhi` | Các vai trò tương ứng của Khoa Cơ khí, để thử phân quyền |

Mật khẩu chung của tài khoản mẫu: `MatKhauBaoMat@123`. Đây là dữ liệu demo, phải đổi trước khi dùng thật.

| Tệp | Tác dụng |
| :--- | :--- |
| `nap_lai_du_lieu_mau.bat` | Đưa dữ liệu về ban đầu để demo lại (tự sao lưu bản hiện tại trước) |
| `sao_luu.bat` | Sao lưu ngay (CSDL ra tệp `.sql`, hồ sơ BM/03 đã lưu ra tệp `.zip` cùng tên). Khi web đang chạy, hệ thống tự sao lưu 24 giờ một lần |
| `dung_mysql.bat` | Tắt MySQL |
| `kiem_thu.bat` | Chạy bộ kiểm thử tự động trên CSDL riêng, không đụng dữ liệu chính |

Phục hồi từ bản sao lưu: `%LOCALAPPDATA%\QLDiem\venv\Scripts\python.exe cong_cu.py phuc-hoi <tệp .sql>`

## Cho máy khác, điện thoại vào cùng (link tạm)

Đóng cửa sổ `chay_web.bat` nếu đang mở, rồi bấm đúp `chia_se_link.bat`. Cửa sổ hiện link `https://….trycloudflare.com`, mật khẩu demo và mở trang mã QR. Cần Internet; đóng cửa sổ thì link mất, lần sau là link khác.

- Lần đầu script tải `cloudflared` và **đổi mật khẩu mẫu** của các tài khoản thành mật khẩu demo (ngẫu nhiên, lưu trong `cau_hinh.json`). Tự đặt: `chia_se_link.bat MatKhauCuaBan1`.
- Dữ liệu đi qua máy chủ Cloudflare và ai có link đều thấy trang đăng nhập: chỉ dùng dữ liệu giả.
- Máy cài từ bản cũ cần chạy lại `cai_dat.bat` một lần để có thư viện tạo mã QR.

## Quản lý sinh viên (chức năng hỗ trợ)

Phòng ĐT&NCKH bấm **Quản lý sinh viên** ở màn hình danh sách phiếu để thêm, sửa sinh viên. Chức năng này nằm ngoài 7 bước của quy trình.

- Không xóa sinh viên; nghỉ học thì chuyển sang "Tạm hoãn" hoặc "Thôi học".
- Sinh viên mới chỉ vào các phiếu chưa chốt danh sách dự thi. Phiếu đã chốt hoặc đã khóa giữ nguyên danh sách.
- Mã sinh viên và lớp không sửa được sau khi thêm.

## Cấu trúc

| Thư mục | Vai trò |
| :--- | :--- |
| `view/` | Tầng View: HTML, CSS, JavaScript |
| `controller/` | Tầng Controller: REST API `/api/v1`, xác thực JWT, phân quyền 4 tác nhân |
| `nghiep_vu/` | Quy tắc tính điểm, máy trạng thái của phiếu, mã lỗi |
| `dao/` | Tầng DAO: truy cập MySQL |
| `bieu_mau/` | Xuất BM/01, BM/02, BM/03 ra Excel và PDF |
| `csdl/` | Lược đồ (giữ nguyên từ `schema_final.sql`) và dữ liệu mẫu |
| `kiem_thu/` | `test_he_thong.py` phủ TC-01 đến TC-24 qua API và CSDL; `test_giao_dien.py` đi hết 7 bước trên Edge |

## API bổ sung so với tài liệu đặc tả

Các endpoint trong `api_specifications_iter2.md` và `api_specifications_iter3.md` giữ nguyên đường dẫn, nội dung và mã lỗi. Web cần thêm:

| Endpoint | Tác dụng |
| :--- | :--- |
| `POST /auth/doi-mat-khau` | Đổi mật khẩu; các phiên đăng nhập cũ hết hiệu lực |
| `GET /phieu` | Danh sách phiếu theo phân công của người đăng nhập |
| `GET /phieu/{ma_phieu}` | Chi tiết bảng điểm, quyền thao tác, hồ sơ, nhật ký |
| `POST /nha-giao-giang-day/lap-phieu` | Lập phiếu cho một phân công giảng dạy |
| `GET /ho-so/danh-sach-du-thi-excel`, `-pdf` | Danh sách sinh viên được dự thi (FR-03) |
| `GET /ho-so/tai-lai/{ma_ho_so}` | Tải lại hồ sơ BM/03 đã lưu |

Ngoài ra: `xet-dieu-kien-thi` nhận thêm `"chi_xem_truoc": true` để tính mà chưa chốt; `xuat-excel` và `xuat-pdf` nhận thêm `bieu_mau=BM01` hoặc `BM02`; `diem_so: null` nghĩa là xóa đầu điểm. Hai endpoint xuất hồ sơ trả thẳng tệp, mã hồ sơ nằm ở tiêu đề `X-Ma-Ho-So`.
