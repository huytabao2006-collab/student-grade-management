# TÀI LIỆU ĐẶC TẢ RESTFUL API (API SPECIFICATION – CẬP NHẬT ĐỢT LẶP 2)
## HỆ THỐNG QUẢN LÝ ĐIỂM HỌC TẬP – TRƯỜNG CAO ĐẲNG CÔNG NGHIỆP THÁI NGUYÊN
*(Chuẩn hóa theo 7 bước quy trình gốc, 4 tác nhân cán bộ & CSDL `schema_final.sql` – mô hình 16 thực thể)*

---

## 1. NGUYÊN TẮC THIẾT KẾ & BẢO MẬT HỆ THỐNG
1. **Kiến trúc:** RESTful API chuẩn, định dạng trao đổi dữ liệu JSON (`Content-Type: application/json; charset=utf-8`).
2. **Cơ chế xác thực (Authentication):** Xác thực tập trung qua bảng `TAI_KHOAN`, cấp JSON Web Token (JWT) truyền qua Header: `Authorization: Bearer <token>`.
3. **Kiểm soát truy cập theo vai trò (RBAC – `NFR-01`):**
   - Phân quyền chặt chẽ cho đúng **4 tác nhân chuẩn** (mỗi vai trò liên kết 1–1 với `TAI_KHOAN`):
     - `Nhà giáo giảng dạy` (`GVG01`)
     - `Nhà giáo chấm thi` (`GVCT01`)
     - `Khoa chuyên môn` (`KCNTT`)
     - `Phòng ĐT&NCKH` (`PDT01`)
   - *Lưu ý:* `Sinh viên` là Thực thể dữ liệu được quản lý (`SINH_VIEN`), không phải tác nhân và không được cấp tài khoản đăng nhập.
   - *Quy tắc bảo mật:* Mọi truy cập trái vai trò hoặc không đúng phân công trong `PHAN_CONG_GIANG_DAY` / `KHOA_CHUYEN_MON` đều trả về `403 Forbidden`.
4. **Mã trạng thái HTTP chuẩn:**
   - `200 OK`: Yêu cầu xử lý thành công.
   - `400 Bad Request`: Dữ liệu sai định dạng, điểm ngoài đoạn `[0.0 – 10.0]`, cố tình ghép điểm thi cho Sinh viên bị cấm thi (trigger `trg_chong_thi_chui_them`), hoặc trả lại phiếu nhưng bỏ trống lý do.
   - `401 Unauthorized`: Chưa đăng nhập hoặc JWT Token hết hạn.
   - `403 Forbidden`: Không có thẩm quyền truy cập endpoint này.
   - `404 Not Found`: Không tìm thấy `ma_phieu` hoặc `ma_sv`.

---

## 2. BẢNG TỔNG HỢP DANH MỤC API THEO 7 BƯỚC QUY TRÌNH GỐC

| STT | Bước quy trình gốc | HTTP Method | Endpoint URL | Tác nhân thực hiện | Mô tả nghiệp vụ |
| :---: | :--- | :---: | :--- | :---: | :--- |
| **0** | **Xác thực** | `POST` | `/api/v1/auth/login` | 4 Tác nhân cán bộ | Đăng nhập bảng `TAI_KHOAN`, cấp JWT Token |
| **1** | **Bước 1: Nhập điểm thường xuyên, định kỳ** | `PUT` | `/api/v1/nha-giao-giang-day/diem-thuong-xuyen-dinh-ky` | `Nhà giáo giảng dạy` | Nhập các đầu điểm TX (HS 1, tối đa 2 lần) và ĐK (HS 2, tối đa 4 lần), mỗi đầu điểm một dòng `DAU_DIEM`, điểm trong `[0.0 – 10.0]` |
| **2** | **Bước 2: Xét điều kiện thi** | `POST` | `/api/v1/nha-giao-giang-day/xet-dieu-kien-thi` | `Nhà giáo giảng dạy` | Tính `TBC = (TX_tb + 2·ĐK_tb)/3` (`TX_tb`, `ĐK_tb` là trung bình các đầu điểm cùng loại), xét Đạt (`>= 5.0`) / KĐ, khóa TX & ĐK |
| **3** | **Bước 4a: Tổng hợp kết quả học tập Môn học** *(Ghép điểm thi)* | `PUT` | `/api/v1/nha-giao-cham-thi/ghep-diem-thi` | `Nhà giáo chấm thi` | Ghi đầu điểm thi `THI_L1` / `THI_L2` vào `DAU_DIEM` (tại `Phòng ĐT&NCKH`), chặn SV cấm thi |
| **4** | **Bước 4b: Tổng hợp kết quả học tập Môn học** *(Tổng hợp môn)* | `POST` | `/api/v1/nha-giao-giang-day/tong-hop-ket-qua-hoc-tap` | `Nhà giáo giảng dạy` | Tính `TK = TBC*0.4 + Thi*0.6`, đổi Điểm chữ/Thang 4, thống kê `% A–F` |
| **5** | **Bước 5a: Ký duyệt điểm Môn học** *(Xác nhận gửi duyệt)* | `POST` | `/api/v1/nha-giao-giang-day/xac-nhan-gui-khoa` | `Nhà giáo giảng dạy` | Ký xác nhận hoàn thiện phiếu (`da_xac_nhan_gvg = true`) & chuyển `Khoa chuyên môn` |
| **6** | **Bước 5b: Ký duyệt điểm Môn học** *(Ký duyệt / Trả phiếu)* | `PUT` | `/api/v1/khoa-chuyen-mon/phe-duyet` | `Khoa chuyên môn` | Kiểm tra bảng 11 cột & `% A–F`; ký duyệt (`Khoa_da_duyet`) hoặc trả lại kèm lý do |
| **7** | **Bước 6: Nhập điểm Môn học** | `POST` | `/api/v1/nha-giao-giang-day/gui-phieu-ve-phong-dtnckh` | `Nhà giáo giảng dạy` | Ghi nhận bàn giao phiếu điểm bản gốc về `Phòng ĐT&NCKH` |
| **8** | **Bước 7: Tổng hợp điểm** | `POST` | `/api/v1/phong-dtnckh/tong-hop-diem-len-phan-mem` | `Phòng ĐT&NCKH` | Đối soát và khóa sổ điểm vĩnh viễn (`Da_tong_hop`) |
| **9** | **Bước 10: Lưu trữ** *(Excel)* | `GET` | `/api/v1/ho-so/xuat-excel?ma_phieu=PKQ-WEB-01` | `Nhà giáo giảng dạy`, `Khoa chuyên môn`, `Phòng ĐT&NCKH` | Kết xuất bảng tính Excel (`.xlsx`) chuẩn mẫu `BM/03` |
| **10** | **Bước 10: Lưu trữ** *(PDF)* | `GET` | `/api/v1/ho-so/xuat-pdf?ma_phieu=PKQ-WEB-01` | `Nhà giáo giảng dạy`, `Khoa chuyên môn`, `Phòng ĐT&NCKH` | Kết xuất tệp PDF (`.pdf`) chuẩn mẫu `BM/03` lưu trữ tối thiểu 10 năm |

---

## 3. CHI TIẾT ĐẶC TẢ CÁC ENDPOINT TRỌNG TÂM ĐỢT LẶP 2 (BƯỚC 1, 2, 4 & BƯỚC 5)

### 3.0. Xác thực & Đăng nhập (`POST /api/v1/auth/login`)
* **Request Body:**
```json
{
  "ten_dang_nhap": "gvct_dung",
  "mat_khau": "MatKhauBaoMat@123"
}
```
* **Response (`200 OK`):**
```json
{
  "success": true,
  "message": "Đăng nhập thành công.",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "ten_dang_nhap": "gvct_dung",
    "ma_dinh_danh": "GVCT01",
    "ho_va_ten": "Phạm Minh Dũng",
    "vai_tro": "Nhà giáo chấm thi"
  }
}
```

---

### 3.0b. Bước 1 – Nhập điểm thường xuyên, định kỳ (`PUT /api/v1/nha-giao-giang-day/diem-thuong-xuyen-dinh-ky`)
* **Quyền hạn:** Chỉ `Nhà giáo giảng dạy` được phân công (`FR-01`, `NFR-01`, `NFR-02`).
* **Mô hình dữ liệu:** mỗi lần chấm là một dòng `DAU_DIEM` (`loai_diem` = `TX` hoặc `DK`, `lan_kiem_tra` = 1..2 cho TX, 1..4 cho ĐK – khớp 2 cột TX và 4 cột ĐK của `BM/QLĐ/ĐTNCKH/02`).
* **Request Body (18 đầu điểm cho 8 Sinh viên; Sinh viên `20210004` có 2 đầu điểm ĐK, `20210007` có 2 đầu điểm TX):**
```json
{
  "ma_phieu": "PKQ-WEB-01",
  "ma_nha_giao": "GVG01",
  "danh_sach_dau_diem": [
    { "ma_sv": "20210001", "loai_diem": "TX", "lan_kiem_tra": 1, "diem_so": 9.0 },
    { "ma_sv": "20210001", "loai_diem": "DK", "lan_kiem_tra": 1, "diem_so": 9.0 },
    { "ma_sv": "20210002", "loai_diem": "TX", "lan_kiem_tra": 1, "diem_so": 4.0 },
    { "ma_sv": "20210002", "loai_diem": "DK", "lan_kiem_tra": 1, "diem_so": 3.0 },
    { "ma_sv": "20210003", "loai_diem": "TX", "lan_kiem_tra": 1, "diem_so": 8.0 },
    { "ma_sv": "20210003", "loai_diem": "DK", "lan_kiem_tra": 1, "diem_so": 7.0 },
    { "ma_sv": "20210004", "loai_diem": "TX", "lan_kiem_tra": 1, "diem_so": 6.0 },
    { "ma_sv": "20210004", "loai_diem": "DK", "lan_kiem_tra": 1, "diem_so": 6.0 },
    { "ma_sv": "20210004", "loai_diem": "DK", "lan_kiem_tra": 2, "diem_so": 7.0 },
    { "ma_sv": "20210005", "loai_diem": "TX", "lan_kiem_tra": 1, "diem_so": 5.0 },
    { "ma_sv": "20210005", "loai_diem": "DK", "lan_kiem_tra": 1, "diem_so": 5.0 },
    { "ma_sv": "20210006", "loai_diem": "TX", "lan_kiem_tra": 1, "diem_so": 6.0 },
    { "ma_sv": "20210006", "loai_diem": "DK", "lan_kiem_tra": 1, "diem_so": 6.0 },
    { "ma_sv": "20210007", "loai_diem": "TX", "lan_kiem_tra": 1, "diem_so": 6.0 },
    { "ma_sv": "20210007", "loai_diem": "TX", "lan_kiem_tra": 2, "diem_so": 8.0 },
    { "ma_sv": "20210007", "loai_diem": "DK", "lan_kiem_tra": 1, "diem_so": 8.0 },
    { "ma_sv": "20210008", "loai_diem": "TX", "lan_kiem_tra": 1, "diem_so": 5.5 },
    { "ma_sv": "20210008", "loai_diem": "DK", "lan_kiem_tra": 1, "diem_so": 6.0 }
  ]
}
```
* **Response (`200 OK`):**
```json
{
  "success": true,
  "message": "Cập nhật điểm kiểm tra thường xuyên và định kỳ thành công.",
  "ma_phieu": "PKQ-WEB-01",
  "so_sv": 8,
  "so_dau_diem": 18
}
```
* **Response Ngoại lệ (`400 Bad Request` – điểm ngoài `[0.0 – 10.0]`, `NFR-02`):** `error_code = ERR_DIEM_NGOAI_DOAN`.

---

### 3.0c. Bước 2 – Xét điều kiện thi (`POST /api/v1/nha-giao-giang-day/xet-dieu-kien-thi`)
* **Quyền hạn:** Chỉ `Nhà giáo giảng dạy` được phân công (`FR-02`, `FR-03`, `AC-02`, `AC-03`).
* **Quy tắc tính:** `TX_tb` = trung bình các đầu điểm TX, `ĐK_tb` = trung bình các đầu điểm ĐK; `TBC = (TX_tb + 2·ĐK_tb)/3`, làm tròn 1 chữ số thập phân; `TBC >= 5.0` → `dieu_kien_du_thi = true`. Kết quả ghi vào `KET_QUA_HOC_TAP` (`diem_tbc_kt`, `dieu_kien_du_thi`).
* **Request Body:** `{ "ma_phieu": "PKQ-WEB-01" }`
* **Response (`200 OK`):** `trang_thai = Da_xet_dieu_kien`, `so_luong_dat = 7`, `so_luong_khong_dat = 1` (Sinh viên `20210002`, TBC = 3.3).

---

### 3.1. Bước 4a – Ghép điểm thi kết thúc Môn học (`PUT /api/v1/nha-giao-cham-thi/ghep-diem-thi`)
* **Quyền hạn:** Chỉ `Nhà giáo chấm thi` được phân công (`FR-04`, `AC-05`, `NFR-01`).
* **Request Body (Trường hợp chuẩn – 7 Sinh viên đủ điều kiện, mỗi lần thi một đầu điểm; thi lại Lần 2 là một dòng `THI_L2`; vắng thi `0.0`):**
```json
{
  "ma_phieu": "PKQ-WEB-01",
  "ma_nha_giao": "GVCT01",
  "danh_sach_dau_diem_thi": [
    { "ma_sv": "20210001", "loai_diem": "THI_L1", "lan_kiem_tra": 1, "diem_so": 9.5 },
    { "ma_sv": "20210003", "loai_diem": "THI_L1", "lan_kiem_tra": 1, "diem_so": 8.0 },
    { "ma_sv": "20210004", "loai_diem": "THI_L1", "lan_kiem_tra": 1, "diem_so": 6.0 },
    { "ma_sv": "20210005", "loai_diem": "THI_L1", "lan_kiem_tra": 1, "diem_so": 4.5 },
    { "ma_sv": "20210006", "loai_diem": "THI_L1", "lan_kiem_tra": 1, "diem_so": 3.0 },
    { "ma_sv": "20210006", "loai_diem": "THI_L2", "lan_kiem_tra": 1, "diem_so": 7.5 },
    { "ma_sv": "20210007", "loai_diem": "THI_L1", "lan_kiem_tra": 1, "diem_so": 9.0 },
    { "ma_sv": "20210008", "loai_diem": "THI_L1", "lan_kiem_tra": 1, "diem_so": 0.0, "ghi_chu": "Vắng thi" }
  ]
}
```
* **Response Thành công (`200 OK`):**
```json
{
  "success": true,
  "message": "Nhà giáo chấm thi ghép điểm thi kết thúc Môn học thành công.",
  "ma_phieu": "PKQ-WEB-01",
  "so_sv_da_ghep": 7,
  "so_dau_diem": 8,
  "trang_thai": "Da_ghep_diem_thi"
}
```
* **Response Ngoại lệ 1 (`400 Bad Request` – Chặn Sinh viên bị Cấm thi `AC-05` / trigger `trg_chong_thi_chui_them`):**
```json
{
  "success": false,
  "error_code": "ERR_CAM_THI",
  "message": "Từ chối ghép điểm! Sinh viên 20210002 (Trần Thị Bình) không đủ điều kiện dự thi (TBC = 3.3 < 5.0)."
}
```
* **Response Ngoại lệ 2 (`403 Forbidden` – Chặn sai vai trò `NFR-01`):**
```json
{
  "success": false,
  "error_code": "ERR_FORBIDDEN_ROLE",
  "message": "Truy cập bị từ chối! Chỉ Nhà giáo chấm thi được phân công mới có quyền ghép điểm thi kết thúc."
}
```

---

### 3.2. Bước 4b – Tổng hợp kết quả học tập Môn học (`POST /api/v1/nha-giao-giang-day/tong-hop-ket-qua-hoc-tap`)
* **Quyền hạn:** Chỉ `Nhà giáo giảng dạy` phụ trách Môn học (`FR-05`, `FR-06`, `AC-06`, `AC-07`).
* **Request Body:**
```json
{
  "ma_phieu": "PKQ-WEB-01"
}
```
* **Response (`200 OK` – Khớp 100% với 8 Sinh viên & `v_thong_ke_xep_loai_bm03`):**
```json
{
  "success": true,
  "message": "Tổng hợp kết quả học tập Môn học hoàn tất.",
  "ma_phieu": "PKQ-WEB-01",
  "da_tong_hop_mon": true,
  "thong_ke_xep_loai": {
    "tong_so_sv": 8,
    "loai_A": { "so_luong": 2, "ty_le": "25.0%" },
    "loai_B": { "so_luong": 1, "ty_le": "12.5%" },
    "loai_C": { "so_luong": 2, "ty_le": "25.0%" },
    "loai_D": { "so_luong": 1, "ty_le": "12.5%" },
    "loai_F": { "so_luong": 2, "ty_le": "25.0%" }
  },
  "danh_sach_ket_qua": [
    { "ma_sv": "20210001", "tbc": 9.0, "diem_thi_ap_dung": 9.5, "diem_tong_ket_10": 9.3, "diem_chu": "A", "diem_thang_4": 4.0 },
    { "ma_sv": "20210002", "tbc": 3.3, "diem_thi_ap_dung": null, "diem_tong_ket_10": null, "diem_chu": "F", "diem_thang_4": 0.0, "ghi_chu": "Cấm thi" },
    { "ma_sv": "20210003", "tbc": 7.3, "diem_thi_ap_dung": 8.0, "diem_tong_ket_10": 7.7, "diem_chu": "B", "diem_thang_4": 3.0 },
    { "ma_sv": "20210004", "tbc": 6.3, "diem_thi_ap_dung": 6.0, "diem_tong_ket_10": 6.1, "diem_chu": "C", "diem_thang_4": 2.0 },
    { "ma_sv": "20210005", "tbc": 5.0, "diem_thi_ap_dung": 4.5, "diem_tong_ket_10": 4.7, "diem_chu": "D", "diem_thang_4": 1.0 },
    { "ma_sv": "20210006", "tbc": 6.0, "diem_thi_ap_dung": 7.5, "diem_tong_ket_10": 6.9, "diem_chu": "C", "diem_thang_4": 2.0, "ghi_chu": "Thi lại Lần 2" },
    { "ma_sv": "20210007", "tbc": 7.7, "diem_thi_ap_dung": 9.0, "diem_tong_ket_10": 8.5, "diem_chu": "A", "diem_thang_4": 4.0 },
    { "ma_sv": "20210008", "tbc": 5.8, "diem_thi_ap_dung": 0.0, "diem_tong_ket_10": 2.3, "diem_chu": "F", "diem_thang_4": 0.0, "ghi_chu": "Vắng thi" }
  ]
}
```

---

### 3.3. Bước 5a – Nhà giáo giảng dạy ký xác nhận & chuyển Khoa chuyên môn (`POST /api/v1/nha-giao-giang-day/xac-nhan-gui-khoa`)
* **Quyền hạn:** Chỉ `Nhà giáo giảng dạy` phụ trách Môn học (đầu Bước 5 gốc).
* **Request Body:**
```json
{
  "ma_phieu": "PKQ-WEB-01",
  "xac_nhan_gvg": true
}
```
* **Response (`200 OK`):**
```json
{
  "success": true,
  "message": "Nhà giáo giảng dạy đã ký xác nhận hoàn thiện Phiếu kết quả học tập và chuyển lên Khoa chuyên môn.",
  "ma_phieu": "PKQ-WEB-01",
  "da_tong_hop_mon": true,
  "da_xac_nhan_gvg": true,
  "ngay_gvg_xac_nhan": "2026-12-03"
}
```

---

### 3.4. Bước 5b – Khoa chuyên môn ký duyệt điểm Môn học / Trả lại phiếu (`PUT /api/v1/khoa-chuyen-mon/phe-duyet`)
* **Quyền hạn:** Chỉ `Khoa chuyên môn` quản lý Môn học/Lớp học (`FR-07`, `AC-08`, `NFR-01`).
* **Request Body (Nhánh chuẩn – Ký duyệt):**
```json
{
  "ma_phieu": "PKQ-WEB-01",
  "ma_khoa_duyet": "KCNTT",
  "xac_nhan": true,
  "y_kien_khoa_duyet": "Đồng ý phê duyệt, bảng điểm đảm bảo đúng quy chế đào tạo."
}
```
* **Response Ký duyệt thành công (`200 OK`):**
```json
{
  "success": true,
  "message": "Khoa chuyên môn đã ký duyệt điểm Môn học thành công.",
  "ma_phieu": "PKQ-WEB-01",
  "ma_khoa_duyet": "KCNTT",
  "trang_thai": "Khoa_da_duyet",
  "ngay_khoa_duyet": "2026-12-03"
}
```
* **Response Nhánh rẽ nhánh – Trả lại phiếu (`200 OK`, khi `xac_nhan: false` và có lý do):**
```json
{
  "success": true,
  "message": "Khoa chuyên môn đã trả lại phiếu yêu cầu Nhà giáo giảng dạy và Nhà giáo chấm thi rà soát lại.",
  "ma_phieu": "PKQ-WEB-01",
  "trang_thai": "Da_xet_dieu_kien",
  "da_tong_hop_mon": false,
  "da_xac_nhan_gvg": false,
  "y_kien_khoa_duyet": "Đề nghị kiểm tra lại điểm thi Lần 2 của Sinh viên 20210006 so với bài thi gốc."
}
```
* **Response Ngoại lệ (`400 Bad Request` – Trả lại phiếu nhưng bỏ trống lý do):**
```json
{
  "success": false,
  "error_code": "ERR_EMPTY_REJECT_REASON",
  "message": "Vui lòng nhập rõ lý do trả lại phiếu (y_kien_khoa_duyet) để Nhà giáo giảng dạy và Nhà giáo chấm thi rà soát."
}
```
