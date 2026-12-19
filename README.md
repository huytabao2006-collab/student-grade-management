# Hệ thống quản lý điểm học tập – Trường CĐ Công nghiệp Thái Nguyên

Đồ án môn **Phân tích & Thiết kế Hệ thống Phần mềm**, lớp ET-E4.

Hệ thống web quản lý điểm học tập, xây dựng theo quy trình 10 bước của Nhà trường và biểu mẫu `BM/QLĐ/ĐTNCKH/01–03`.

> **Trạng thái dự án:** ứng dụng web chạy được đủ 7 bước, gồm giao diện, REST API (Python Flask) và MySQL 8.0, nằm trong thư mục [`web`](web). Cách cài và chạy: xem [`web/README.md`](web/README.md).

## Phạm vi

| Bước | Nội dung | Tác nhân thực hiện | Đợt lặp |
| :---: | :--- | :--- | :---: |
| 1 | Nhập điểm thường xuyên, định kỳ | Nhà giáo giảng dạy | 1 |
| 2 | Xét điều kiện thi | Nhà giáo giảng dạy | 1 |
| 4 | Tổng hợp kết quả học tập Môn học | Nhà giáo chấm thi, Nhà giáo giảng dạy | 2 |
| 5 | Ký duyệt điểm Môn học | Nhà giáo giảng dạy, Khoa chuyên môn | 2 |
| 6 | Nhập điểm Môn học (bàn giao phiếu) | Nhà giáo giảng dạy | 3 |
| 7 | Tổng hợp điểm (khóa sổ) | Phòng ĐT&NCKH | 3 |
| 10 | Lưu trữ | Phòng ĐT&NCKH, Khoa chuyên môn, Nhà giáo giảng dạy | 3 |

Bước 3, 8, 9 và biểu mẫu `BM/04` nằm ngoài phạm vi. Sinh viên là đối tượng được quản lý dữ liệu, không có tài khoản.

## Quy tắc tính điểm

- Điểm trung bình kiểm tra: `TBC = (TX_tb + 2 × ĐK_tb) / 3`, với `TX_tb`, `ĐK_tb` là trung bình các đầu điểm cùng loại.
- Được dự thi khi `TBC >= 5.0`.
- Điểm tổng kết: `0.4 × TBC + 0.6 × Thi` (ưu tiên điểm thi Lần 2 nếu có).

| Điểm chữ | A | B | C | D | F |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Thang 10 | 8.5 – 10 | 7.0 – 8.4 | 5.5 – 6.9 | 4.0 – 5.4 | dưới 4.0 |
| Thang 4 | 4.0 | 3.0 | 2.0 | 1.0 | 0 |

Trạng thái phiếu kết quả học tập:

```
Khoi_tao → Da_xet_dieu_kien → Da_ghep_diem_thi → Khoa_da_duyet → Da_gui_Phong_DTNCKH → Da_tong_hop (khóa sổ)
```

## Các tệp trong kho mã

Thư mục `web` là ứng dụng hoàn chỉnh. Các tệp ở thư mục gốc là sản phẩm của từng đợt lặp; hậu tố `_iter2`, `_iter3` chỉ đợt lặp. Các tệp `.png` là ERD, sơ đồ lớp, kiến trúc, hoạt động, tuần tự và triển khai.

| Tệp | Nội dung |
| :--- | :--- |
| `schema_final.sql` | CSDL cuối cùng: 16 bảng nghiệp vụ, trigger khóa sổ, trigger chặn ghi điểm thi cho Sinh viên không đủ điều kiện, view thống kê |
| `schema_final_dbfiddle.sql` | Bản dán trực tiếp lên db-fiddle |
| `index_iter3.html` | Giao diện mẫu đủ 7 bước |
| `api_specifications_iter3.md` | Đặc tả API Bước 6, 7, 10 |
| `api_specifications_iter2.md` | Đặc tả API Bước 1, 2, 4, 5 |
| `postman_collection_iter3.json` | Bộ yêu cầu Postman của Đợt lặp 3 |

Các tệp còn lại là phiên bản của những đợt lặp trước: `schema.sql`, `schema_iter2*.sql`, `index_iter2.html`, `postman_collection_iter2.json`. Riêng `schema.sql` theo mô hình dữ liệu cũ của Đợt lặp 1, không dùng cho phiên bản cuối.

## Cài đặt và chạy

### Ứng dụng web (Windows)

Tải kho mã về, mở thư mục `web`, bấm đúp `cai_dat.bat` một lần rồi `chay_web.bat`. Chi tiết và tài khoản mẫu ở [`web/README.md`](web/README.md).

### Chỉ cơ sở dữ liệu (MySQL 8.0 trở lên)

**Cách 1 – Trên máy:**

```bash
mysql -u root -p --default-character-set=utf8mb4 -e "source schema_final.sql"
```

Lưu ý: script **xóa và tạo lại** cơ sở dữ liệu `quan_ly_diem_cdcn_final`.

**Cách 2 – Trên db-fiddle.com:** chọn MySQL 8.0, dán nội dung `schema_final_dbfiddle.sql` vào ô *Schema SQL* rồi bấm *Run*.

### Giao diện mẫu của Đợt lặp 3

Bản này không cần máy chủ, dữ liệu chỉ nằm trong trình duyệt. Mở `index_iter3.html` bằng trình duyệt, chọn vai trò rồi bấm **Đăng Nhập**. Không cần cài đặt. Chức năng xuất Excel/PDF tải thư viện từ CDN nên cần có Internet.

| Vai trò | Thao tác chính |
| :--- | :--- |
| Nhà giáo giảng dạy | Bước 1, 2, 4, 5, 6, 10 |
| Nhà giáo chấm thi | Bước 4 (ghép điểm thi) |
| Khoa chuyên môn | Bước 5 (ký duyệt), 10 |
| Phòng ĐT&NCKH | Bước 7, 10 |

### Postman

Vào *Import*, chọn `postman_collection_iter3.json`. Biến `base_url` (`https://api.cdcn.edu.vn`) là địa chỉ minh họa. Khi web đang chạy, đổi thành `http://localhost:8000`, gọi đăng nhập rồi dán token nhận được vào biến của vai trò tương ứng (`token_gvg`...).

## Lưu ý

Toàn bộ tài khoản, mật khẩu, token và thông tin Sinh viên trong kho mã này là **dữ liệu mẫu**.
