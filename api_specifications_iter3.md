# TÀI LIỆU ĐẶC TẢ RESTFUL API (API SPECIFICATION – ĐỢT LẶP 3 / HOÀN THIỆN)
## HỆ THỐNG QUẢN LÝ ĐIỂM HỌC TẬP – TRƯỜNG CAO ĐẲNG CÔNG NGHIỆP THÁI NGUYÊN
*(Chuẩn hóa đủ 7 bước quy trình gốc, 4 tác nhân cán bộ & CSDL hoàn chỉnh `schema_final.sql`)*

---

## 1. NGUYÊN TẮC THIẾT KẾ & BẢO MẬT HỆ THỐNG
1. **Kiến trúc:** RESTful API chuẩn, trao đổi dữ liệu JSON (`Content-Type: application/json; charset=utf-8`), riêng endpoint tải file Bước 10 trả về tệp `.xlsx` hoặc `.pdf` kèm metadata lưu trữ.
2. **Xác thực & Phân quyền RBAC (`NFR-01`):**
   - Xác thực qua bảng `TAI_KHOAN`, truyền JWT qua Header `Authorization: Bearer <token>`.
   - Chỉ cấp tài khoản cho đúng **4 tác nhân cán bộ**: `Nhà giáo giảng dạy` (`GVG01`), `Nhà giáo chấm thi` (`GVCT01`), `Khoa chuyên môn` (`KCNTT`), `Phòng ĐT&NCKH` (`PDT01`).
   - `Sinh viên` là thực thể dữ liệu được quản lý (`SINH_VIEN`), không có tài khoản đăng nhập.
3. **Mã trạng thái HTTP sử dụng:**
   - `200 OK`: Xử lý thành công.
   - `400 Bad Request`: Dữ liệu không hợp lệ hoặc phiếu chưa đúng trạng thái tiên quyết (vd: bàn giao Bước 6 khi `Khoa chuyên môn` chưa duyệt, chốt Bước 7 khi chưa bàn giao Bước 6).
   - `401 Unauthorized`: Chưa đăng nhập hoặc hết hạn JWT.
   - `403 Forbidden`: Truy cập sai vai trò (vd: `Nhà giáo chấm thi` cố xuất hồ sơ Bước 10, hoặc không phải `Phòng ĐT&NCKH` cố chốt Bước 7).
   - `404 Not Found`: Không tìm thấy mã phiếu hoặc mã `Sinh viên`.
   - `409 Conflict`: Xung đột khóa sổ — từ chối mọi thao tác thêm/sửa/xóa khi phiếu đã chốt `Da_tong_hop` (`is_locked = true`).

---

## 2. DANH MỤC API TRỌNG TÂM ĐỢT LẶP 3 (BƯỚC 6, BƯỚC 7 & BƯỚC 10)

| STT | Bước quy trình gốc | HTTP Method | Endpoint URL | Tác nhân được phép | Mã phản hồi chính |
| :---: | :--- | :---: | :--- | :--- | :--- |
| **1** | **Bước 6: Nhập điểm Môn học** | `POST` | `/api/v1/nha-giao-giang-day/gui-phieu-ve-phong-dtnckh` | `Nhà giáo giảng dạy` | `200 OK`, `400`, `403` |
| **2** | **Bước 7: Tổng hợp điểm** | `POST` | `/api/v1/phong-dtnckh/tong-hop-diem-len-phan-mem` | `Phòng ĐT&NCKH` | `200 OK`, `400`, `403`, `409` |
| **3** | **Bước 10: Lưu trữ** *(Excel)* | `GET` | `/api/v1/ho-so/xuat-excel?ma_phieu=PKQ-WEB-01` | `Phòng ĐT&NCKH`, `Khoa chuyên môn`, `Nhà giáo giảng dạy` | `200 OK`, `400`, `403` |
| **4** | **Bước 10: Lưu trữ** *(PDF)* | `GET` | `/api/v1/ho-so/xuat-pdf?ma_phieu=PKQ-WEB-01` | `Phòng ĐT&NCKH`, `Khoa chuyên môn`, `Nhà giáo giảng dạy` | `200 OK`, `400`, `403` |
| **5** | **Tra cứu Nhật ký (`AUDIT_LOGS`)** | `GET` | `/api/v1/nhat-ky/phieu/PKQ-WEB-01` | 4 Tác nhân cán bộ | `200 OK`, `404` |

*(Ghi chú: Các endpoint Bước 0, Bước 1, Bước 2, Bước 4 và Bước 5 kế thừa nguyên vẹn từ `api_specifications_iter2.md` và tự động bổ sung kiểm tra `is_locked = true` → trả `409 Conflict` sau khi chốt Bước 7).*

---

## 3. CHI TIẾT ĐẶC TẢ CÁC ENDPOINT ĐỢT LẶP 3

### 3.1. Bước 6 – Nhập điểm Môn học / Xác nhận bàn giao bản gốc (`POST /api/v1/nha-giao-giang-day/gui-phieu-ve-phong-dtnckh`)
* **Quyền hạn:** Chỉ `Nhà giáo giảng dạy` được phân công (`FR-08`, `AC-09`, `NFR-01`).
* **Điều kiện tiên quyết:** Phiếu điểm phải đang ở trạng thái `Khoa_da_duyet`.
* **Request Body:**
```json
{
  "ma_phieu": "PKQ-WEB-01",
  "ma_nha_giao": "GVG01",
  "ghi_chu_ban_giao": "Đã nộp phiếu kết quả học tập bản gốc có đủ chữ ký về Phòng ĐT&NCKH."
}
```
* **Response Thành công (`200 OK`):**
```json
{
  "success": true,
  "message": "Nhà giáo giảng dạy đã xác nhận bàn giao phiếu điểm bản gốc về Phòng ĐT&NCKH.",
  "ma_phieu": "PKQ-WEB-01",
  "trang_thai_truoc": "Khoa_da_duyet",
  "trang_thai_sau": "Da_gui_Phong_DTNCKH",
  "ngay_gui_phong_dtnckh": "2026-12-09",
  "audit_log_id": 2
}
```
* **Response Ngoại lệ (`400 Bad Request` – Phiếu chưa được `Khoa chuyên môn` duyệt):**
```json
{
  "success": false,
  "error_code": "ERR_CHUA_KHOA_DUYET",
  "message": "Phiếu điểm chưa được Khoa chuyên môn ký duyệt (Khoa_da_duyet), không thể bàn giao về Phòng ĐT&NCKH."
}
```

---

### 3.2. Bước 7 – Tổng hợp điểm & Khóa sổ vĩnh viễn (`POST /api/v1/phong-dtnckh/tong-hop-diem-len-phan-mem`)
* **Quyền hạn:** Chỉ `Phòng ĐT&NCKH` (`FR-09`, `AC-10`, `NFR-01`, `NFR-02`).
* **Điều kiện tiên quyết:** Phiếu điểm phải đang ở trạng thái `Da_gui_Phong_DTNCKH` (`ngay_gui_phong_dtnckh IS NOT NULL`).
* **Request Body:**
```json
{
  "ma_phieu": "PKQ-WEB-01",
  "ma_chuyen_vien_tong_hop": "PDT01",
  "xac_nhan_khoa_so": true
}
```
* **Response Thành công (`200 OK`):**
```json
{
  "success": true,
  "message": "Phòng ĐT&NCKH đã đối soát, tổng hợp điểm và khóa sổ vĩnh viễn thành công.",
  "ma_phieu": "PKQ-WEB-01",
  "ma_chuyen_vien_tong_hop": "PDT01",
  "trang_thai": "Da_tong_hop",
  "ngay_tong_hop": "2026-12-09",
  "is_locked": true,
  "read_only": true,
  "audit_log_id": 3
}
```
* **Response Ngoại lệ 1 (`409 Conflict` – Chặn sửa điểm hoặc gọi chốt lại khi phiếu đã khóa sổ `is_locked = true`):**
```json
{
  "success": false,
  "error_code": "ERR_SHEET_LOCKED",
  "trigger_guard": "chk_chan_thao_tac_phieu_da_khoa_so",
  "message": "Từ chối thao tác! Phiếu điểm PKQ-WEB-01 đã khóa sổ vĩnh viễn (Da_tong_hop | is_locked = true), không thể chỉnh sửa."
}
```
* **Response Ngoại lệ 2 (`400 Bad Request` – Chưa bàn giao ở Bước 6):**
```json
{
  "success": false,
  "error_code": "ERR_CHUA_BAN_GIAO_B6",
  "message": "Phiếu điểm chưa được Nhà giáo giảng dạy xác nhận bàn giao ở Bước 6 (Da_gui_Phong_DTNCKH)."
}
```
* **Response Ngoại lệ 3 (`403 Forbidden` – Sai vai trò `Phòng ĐT&NCKH`):**
```json
{
  "success": false,
  "error_code": "ERR_FORBIDDEN_ROLE",
  "message": "Truy cập bị từ chối! Chỉ Phòng ĐT&NCKH mới có quyền tổng hợp điểm và khóa sổ vĩnh viễn."
}
```

---

### 3.3. Bước 10 – Lưu trữ hồ sơ chuẩn `BM/03` (Excel `.xlsx` & PDF `.pdf`)
* **Endpoints:**
  * `GET /api/v1/ho-so/xuat-excel?ma_phieu=PKQ-WEB-01`
  * `GET /api/v1/ho-so/xuat-pdf?ma_phieu=PKQ-WEB-01`
* **Quyền hạn:** Chỉ cấp cho 3 tác nhân (`Phòng ĐT&NCKH`, `Khoa chuyên môn`, `Nhà giáo giảng dạy`); chặn `Nhà giáo chấm thi` (`403 Forbidden` – `AC-11`).
* **Response Thành công (`200 OK` – Metadata tệp xuất & bản ghi `LUU_TRU_HO_SO`):**
```json
{
  "success": true,
  "message": "Kết xuất hồ sơ chuẩn biểu mẫu BM/QLĐ/ĐTNCKH/03 và lưu lịch sử lưu trữ thành công.",
  "ho_so_luu_tru": {
    "ma_ho_so": "HS-BM03-002",
    "ma_phieu": "PKQ-WEB-01",
    "dinh_dang": "PDF",
    "ten_file": "BM03_PKQ-WEB-01_C22-CNTT1.pdf",
    "nguoi_xuat": "pdt_admin",
    "vai_tro_xuat": "Phòng ĐT&NCKH",
    "ngay_xuat": "2026-12-09 11:15:00",
    "thoi_han_luu_nam": 10
  },
  "thong_ke_bm03": {
    "tong_so_sv": 8,
    "loai_A": "25.0%",
    "loai_B": "12.5%",
    "loai_C": "25.0%",
    "loai_D": "12.5%",
    "loai_F": "25.0%"
  }
}
```
* **Response Ngoại lệ (`403 Forbidden` – Chặn `Nhà giáo chấm thi` ở Bước 10):**
```json
{
  "success": false,
  "error_code": "ERR_FORBIDDEN_ARCHIVE",
  "message": "Truy cập bị từ chối! Nhà giáo chấm thi không có quyền xuất và lưu trữ hồ sơ điểm BM/03."
}
```
