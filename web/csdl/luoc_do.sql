-- Lược đồ CSDL của web: PHẦN A, B, C của code/schema_final.sql, giữ nguyên (16 bảng, 1 view, 10 trigger).
-- Dữ liệu mẫu nạp riêng bằng csdl/du_lieu_mau.py để mật khẩu được băm thật.

-- ============================================================================
-- PHẦN A: NHÓM THỰC THỂ ĐỘC LẬP (TÀI KHOẢN, 4 TÁC NHÂN & DANH MỤC NỀN TẢNG)
-- ============================================================================

-- 1. Tầng xác thực định danh hệ thống (CHỈ cấp cho 4 tác nhân cán bộ)
CREATE TABLE TAI_KHOAN (
    ten_dang_nhap VARCHAR(50) PRIMARY KEY,
    mat_khau_bam VARCHAR(255) NOT NULL,
    vai_tro ENUM(
        'Nhà giáo giảng dạy',
        'Nhà giáo chấm thi',
        'Khoa chuyên môn',
        'Phòng ĐT&NCKH'
    ) NOT NULL,
    trang_thai BOOLEAN NOT NULL DEFAULT TRUE,
    ngay_kich_hoat DATE NOT NULL DEFAULT (CURRENT_DATE)
);

-- 2a. Thực thể cha: Nhà giáo (thuộc tính chung; liên kết 1-1 với TAI_KHOAN)
CREATE TABLE NHA_GIAO (
    ma_nha_giao VARCHAR(20) PRIMARY KEY,
    ten_dang_nhap VARCHAR(50) NOT NULL UNIQUE,
    ho_va_ten VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    bo_mon VARCHAR(100) NOT NULL,
    FOREIGN KEY (ten_dang_nhap) REFERENCES TAI_KHOAN(ten_dang_nhap) ON DELETE RESTRICT
);

-- 2b. Thực thể con: Nhà giáo giảng dạy (PK đồng thời là FK tới NHA_GIAO)
CREATE TABLE NHA_GIAO_GIANG_DAY (
    ma_nha_giao VARCHAR(20) PRIMARY KEY,
    hoc_ham_hoc_vi VARCHAR(50) NULL,
    FOREIGN KEY (ma_nha_giao) REFERENCES NHA_GIAO(ma_nha_giao) ON DELETE RESTRICT
);

-- 2c. Thực thể con: Nhà giáo chấm thi (PK đồng thời là FK tới NHA_GIAO)
CREATE TABLE NHA_GIAO_CHAM_THI (
    ma_nha_giao VARCHAR(20) PRIMARY KEY,
    phong_cham_tap_trung VARCHAR(100) NOT NULL DEFAULT 'Phòng ĐT&NCKH',
    FOREIGN KEY (ma_nha_giao) REFERENCES NHA_GIAO(ma_nha_giao) ON DELETE RESTRICT
);

-- 2d. Hồ sơ tác nhân: Khoa chuyên môn (Liên kết 1-1 với TAI_KHOAN)
CREATE TABLE KHOA_CHUYEN_MON (
    ma_khoa VARCHAR(20) PRIMARY KEY,
    ten_dang_nhap VARCHAR(50) NOT NULL UNIQUE,
    ten_khoa VARCHAR(150) NOT NULL,
    ho_va_ten_nguoi_duyet VARCHAR(100) NOT NULL,
    chuc_vu_nguoi_duyet VARCHAR(100) NOT NULL,
    FOREIGN KEY (ten_dang_nhap) REFERENCES TAI_KHOAN(ten_dang_nhap) ON DELETE RESTRICT
);

-- 2e. Hồ sơ tác nhân: Phòng ĐT&NCKH (Liên kết 1-1 với TAI_KHOAN)
CREATE TABLE PHONG_DT_NCKH (
    ma_chuyen_vien VARCHAR(20) PRIMARY KEY,
    ten_dang_nhap VARCHAR(50) NOT NULL UNIQUE,
    ho_va_ten VARCHAR(100) NOT NULL,
    chuc_vu_quan_ly VARCHAR(100) NOT NULL,
    FOREIGN KEY (ten_dang_nhap) REFERENCES TAI_KHOAN(ten_dang_nhap) ON DELETE RESTRICT
);

-- 3. Danh mục Lớp học
CREATE TABLE LOP_HOC (
    ma_lop VARCHAR(20) PRIMARY KEY,
    ten_lop VARCHAR(100) NOT NULL,
    nien_khoa VARCHAR(20) NOT NULL,
    ma_khoa VARCHAR(20) NOT NULL,
    si_so INT NOT NULL CHECK (si_so > 0),
    FOREIGN KEY (ma_khoa) REFERENCES KHOA_CHUYEN_MON(ma_khoa) ON DELETE RESTRICT
);

-- 4. Thực thể Sinh viên (ĐỐI TƯỢNG QUẢN LÝ DỮ LIỆU - KHÔNG PHẢI TÁC NHÂN)
CREATE TABLE SINH_VIEN (
    ma_sv VARCHAR(20) PRIMARY KEY,
    ho_dem VARCHAR(70) NOT NULL,
    ten_sv VARCHAR(30) NOT NULL,
    ngay_sinh DATE NOT NULL,
    trang_thai_hoc_tap ENUM('Đang học', 'Thôi học', 'Tạm hoãn') NOT NULL DEFAULT 'Đang học',
    ma_lop VARCHAR(20) NOT NULL,
    FOREIGN KEY (ma_lop) REFERENCES LOP_HOC(ma_lop) ON DELETE RESTRICT
);

-- 5. Danh mục Môn học
CREATE TABLE MON_HOC (
    ma_mon VARCHAR(20) PRIMARY KEY,
    ten_mon VARCHAR(150) NOT NULL,
    so_tin_chi INT NOT NULL CHECK (so_tin_chi > 0),
    hinh_thuc ENUM('Lý thuyết', 'Thực hành') NOT NULL DEFAULT 'Thực hành',
    he_so_tbc DECIMAL(3,1) NOT NULL DEFAULT 0.4 CHECK (he_so_tbc = 0.4),
    he_so_thi DECIMAL(3,1) NOT NULL DEFAULT 0.6 CHECK (he_so_thi = 0.6),
    ma_khoa VARCHAR(20) NOT NULL,
    FOREIGN KEY (ma_khoa) REFERENCES KHOA_CHUYEN_MON(ma_khoa) ON DELETE RESTRICT
);

-- ============================================================================
-- PHẦN B: NHÓM NGHIỆP VỤ ĐIỂM, KHÓA SỔ, NHẬT KÝ & LƯU TRỮ (MỞ RỘNG ĐỢT LẶP 3)
-- ============================================================================

-- 6. Mối liên kết 3 ngôi: Phân công giảng dạy (Nhà giáo giảng dạy - Môn học - Lớp học)
CREATE TABLE PHAN_CONG_GIANG_DAY (
    ma_phan_cong VARCHAR(30) PRIMARY KEY,
    ma_nha_giao VARCHAR(20) NOT NULL,
    ma_mon VARCHAR(20) NOT NULL,
    ma_lop VARCHAR(20) NOT NULL,
    hoc_ky INT NOT NULL CHECK (hoc_ky IN (1, 2)),
    nam_hoc VARCHAR(20) NOT NULL,
    UNIQUE KEY uq_phan_cong_3_ngoi (ma_nha_giao, ma_mon, ma_lop, hoc_ky, nam_hoc),
    FOREIGN KEY (ma_nha_giao) REFERENCES NHA_GIAO_GIANG_DAY(ma_nha_giao) ON DELETE RESTRICT,
    FOREIGN KEY (ma_mon) REFERENCES MON_HOC(ma_mon) ON DELETE RESTRICT,
    FOREIGN KEY (ma_lop) REFERENCES LOP_HOC(ma_lop) ON DELETE RESTRICT
);

-- 6b. Phân công chấm thi: ai chấm thi môn nào, ở lần thi nào (một lần thi có thể có nhiều người chấm)
CREATE TABLE PHAN_CONG_CHAM_THI (
    ma_phan_cong_cham VARCHAR(30) PRIMARY KEY,
    lan_thi INT NOT NULL DEFAULT 1 CHECK (lan_thi IN (1, 2)),
    ma_phan_cong VARCHAR(30) NOT NULL,
    ma_nha_giao VARCHAR(20) NOT NULL,
    UNIQUE KEY uq_phan_cong_cham (ma_phan_cong, lan_thi, ma_nha_giao),
    FOREIGN KEY (ma_phan_cong) REFERENCES PHAN_CONG_GIANG_DAY(ma_phan_cong) ON DELETE RESTRICT,
    FOREIGN KEY (ma_nha_giao) REFERENCES NHA_GIAO_CHAM_THI(ma_nha_giao) ON DELETE RESTRICT
);

-- 7. Phiếu kết quả học tập (Biểu mẫu BM/QLĐ/ĐTNCKH/03 - Đủ 6 trạng thái Bước 1..10)
CREATE TABLE PHIEU_KET_QUA_HOC_TAP (
    ma_phieu VARCHAR(30) PRIMARY KEY,
    ma_phan_cong VARCHAR(30) NOT NULL,
    lan_thi INT NOT NULL DEFAULT 1 CHECK (lan_thi IN (1, 2)),
    hinh_thuc_thi VARCHAR(50) NOT NULL,
    trang_thai ENUM(
        'Khoi_tao',
        'Da_xet_dieu_kien',
        'Da_ghep_diem_thi',
        'Khoa_da_duyet',
        'Da_gui_Phong_DTNCKH',
        'Da_tong_hop'
    ) NOT NULL DEFAULT 'Khoi_tao',
    ngay_lap DATE NOT NULL DEFAULT (CURRENT_DATE),

    -- Mở rộng Đợt lặp 2 (Bước 4 & Bước 5)
    da_tong_hop_mon BOOLEAN NOT NULL DEFAULT FALSE,
    da_xac_nhan_gvg BOOLEAN NOT NULL DEFAULT FALSE,
    ngay_gvg_xac_nhan DATE NULL,
    ma_khoa_duyet VARCHAR(20) NULL,
    ngay_khoa_duyet DATE NULL,
    y_kien_khoa_duyet TEXT NULL,

    -- Mở rộng Đợt lặp 3 (Bước 6: Nhập điểm Môn học & Bước 7: Tổng hợp điểm)
    ngay_gui_phong_dtnckh DATE NULL,
    ma_chuyen_vien_tong_hop VARCHAR(20) NULL,
    ngay_tong_hop DATE NULL,
    is_locked BOOLEAN NOT NULL DEFAULT FALSE,

    UNIQUE KEY uq_phieu_theo_lan_thi (ma_phan_cong, lan_thi),
    FOREIGN KEY (ma_phan_cong) REFERENCES PHAN_CONG_GIANG_DAY(ma_phan_cong) ON DELETE RESTRICT,
    FOREIGN KEY (ma_khoa_duyet) REFERENCES KHOA_CHUYEN_MON(ma_khoa) ON DELETE RESTRICT,
    FOREIGN KEY (ma_chuyen_vien_tong_hop) REFERENCES PHONG_DT_NCKH(ma_chuyen_vien) ON DELETE RESTRICT,

    -- Ràng buộc Bước 5: Chỉ chuyển Khoa_da_duyet khi đã tổng hợp & Nhà giáo giảng dạy đã xác nhận
    CONSTRAINT chk_dieu_kien_khoa_duyet CHECK (
        trang_thai <> 'Khoa_da_duyet'
        OR (da_tong_hop_mon = TRUE AND da_xac_nhan_gvg = TRUE AND ngay_khoa_duyet IS NOT NULL)
    ),

    -- Ràng buộc Bước 6 (AC-09): Chỉ chuyển Da_gui_Phong_DTNCKH khi Khoa chuyên môn đã ký duyệt
    CONSTRAINT chk_dieu_kien_gui_phong CHECK (
        trang_thai NOT IN ('Da_gui_Phong_DTNCKH', 'Da_tong_hop')
        OR (ngay_khoa_duyet IS NOT NULL AND ngay_gui_phong_dtnckh IS NOT NULL)
    ),

    -- Ràng buộc Bước 7 (AC-10): Chỉ chốt Da_tong_hop khi đã qua Bước 6 và bật khóa cứng is_locked = TRUE
    CONSTRAINT chk_dieu_kien_khoa_so CHECK (
        trang_thai <> 'Da_tong_hop'
        OR (ngay_gui_phong_dtnckh IS NOT NULL AND ngay_tong_hop IS NOT NULL AND is_locked = TRUE)
    )
);

-- 8a. Kết quả học tập: dữ liệu DẪN XUẤT do hệ thống tự tính cho từng sinh viên trên một phiếu (BM/03)
--     Quy tắc tính (lưu ý khi một loại điểm có nhiều đầu điểm):
--       TX_tb  = trung bình các đầu điểm TX;  DK_tb = trung bình các đầu điểm DK
--       diem_tbc_kt = (TX_tb + 2*DK_tb) / 3  (>= 5.0 mới được dự thi)
--       diem_tong_ket_10 = 0.4*diem_tbc_kt + 0.6*điểm thi (ưu tiên thi Lần 2 nếu có)
CREATE TABLE KET_QUA_HOC_TAP (
    ma_phieu VARCHAR(30) NOT NULL,
    ma_sv VARCHAR(20) NOT NULL,
    diem_tbc_kt DECIMAL(3,1) NULL CHECK (diem_tbc_kt BETWEEN 0.0 AND 10.0),
    dieu_kien_du_thi BOOLEAN NOT NULL DEFAULT FALSE,
    diem_tong_ket_10 DECIMAL(3,1) NULL CHECK (diem_tong_ket_10 BETWEEN 0.0 AND 10.0),
    diem_chu ENUM('A', 'B', 'C', 'D', 'F') NULL,
    diem_thang_4 DECIMAL(2,1) NULL CHECK (diem_thang_4 IN (4.0, 3.0, 2.0, 1.0, 0.0)),
    ghi_chu VARCHAR(255) NULL,
    PRIMARY KEY (ma_phieu, ma_sv),
    FOREIGN KEY (ma_phieu) REFERENCES PHIEU_KET_QUA_HOC_TAP(ma_phieu) ON DELETE RESTRICT,
    FOREIGN KEY (ma_sv) REFERENCES SINH_VIEN(ma_sv) ON DELETE RESTRICT
);

-- 8b. Đầu điểm: dữ liệu NHẬP TAY, mỗi lần chấm là một dòng
--     loai_diem: TX (hệ số 1), DK (hệ số 2), THI_L1, THI_L2
--     lan_kiem_tra: số thứ tự đầu điểm trong cùng loại (TX-1, TX-2, DK-1..DK-4; thi luôn = 1),
--                   dùng để xếp đúng cột khi xuất BM/01, BM/02, BM/03
CREATE TABLE DAU_DIEM (
    ma_dau_diem INT AUTO_INCREMENT PRIMARY KEY,
    ma_phieu VARCHAR(30) NOT NULL,
    ma_sv VARCHAR(20) NOT NULL,
    ma_nha_giao VARCHAR(20) NOT NULL,
    loai_diem ENUM('TX', 'DK', 'THI_L1', 'THI_L2') NOT NULL,
    lan_kiem_tra INT NOT NULL DEFAULT 1 CHECK (lan_kiem_tra >= 1),
    diem_so DECIMAL(3,1) NOT NULL CHECK (diem_so BETWEEN 0.0 AND 10.0),
    ngay_cham DATE NOT NULL DEFAULT (CURRENT_DATE),
    UNIQUE KEY uq_dau_diem (ma_phieu, ma_sv, loai_diem, lan_kiem_tra),
    FOREIGN KEY (ma_phieu) REFERENCES PHIEU_KET_QUA_HOC_TAP(ma_phieu) ON DELETE RESTRICT,
    FOREIGN KEY (ma_sv) REFERENCES SINH_VIEN(ma_sv) ON DELETE RESTRICT,
    FOREIGN KEY (ma_nha_giao) REFERENCES NHA_GIAO(ma_nha_giao) ON DELETE RESTRICT
);
-- 9. Bảng mới Đợt lặp 3: Nhật ký thao tác hệ thống (AUDIT_LOGS - truy vết toàn bộ Bước 1..10)
CREATE TABLE AUDIT_LOGS (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    ma_phieu VARCHAR(30) NOT NULL,
    ten_dang_nhap VARCHAR(50) NOT NULL,
    vai_tro ENUM(
        'Nhà giáo giảng dạy',
        'Nhà giáo chấm thi',
        'Khoa chuyên môn',
        'Phòng ĐT&NCKH'
    ) NOT NULL,
    buoc_quy_trinh VARCHAR(60) NOT NULL,
    hanh_dong VARCHAR(150) NOT NULL,
    trang_thai_truoc VARCHAR(40) NULL,
    trang_thai_sau VARCHAR(40) NULL,
    thoi_gian DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ghi_chu TEXT NULL,
    FOREIGN KEY (ma_phieu) REFERENCES PHIEU_KET_QUA_HOC_TAP(ma_phieu) ON DELETE RESTRICT,
    FOREIGN KEY (ten_dang_nhap) REFERENCES TAI_KHOAN(ten_dang_nhap) ON DELETE RESTRICT
);

-- 10. Bảng mới Đợt lặp 3: Lưu trữ hồ sơ điểm BM/03 (Bước 10 - lưu tối thiểu 10 năm)
CREATE TABLE LUU_TRU_HO_SO (
    ma_ho_so VARCHAR(30) PRIMARY KEY,
    ma_phieu VARCHAR(30) NOT NULL,
    dinh_dang ENUM('Excel', 'PDF') NOT NULL,
    ten_file VARCHAR(200) NOT NULL,
    nguoi_xuat VARCHAR(50) NOT NULL,
    vai_tro_xuat ENUM(
        'Nhà giáo giảng dạy',
        'Khoa chuyên môn',
        'Phòng ĐT&NCKH'
    ) NOT NULL,
    ngay_xuat DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    thoi_han_luu_nam INT NOT NULL DEFAULT 10 CHECK (thoi_han_luu_nam >= 10),
    ghi_chu VARCHAR(255) NULL,
    FOREIGN KEY (ma_phieu) REFERENCES PHIEU_KET_QUA_HOC_TAP(ma_phieu) ON DELETE RESTRICT,
    FOREIGN KEY (nguoi_xuat) REFERENCES TAI_KHOAN(ten_dang_nhap) ON DELETE RESTRICT
);

-- ============================================================================
-- PHẦN C: VIEW THỐNG KÊ % BM/03 & TRIGGER KHÓA SỔ VĨNH VIỄN (AC-10)
-- ============================================================================

CREATE VIEW v_thong_ke_xep_loai_bm03 AS
SELECT
    ma_phieu,
    COUNT(*) AS tong_so_sv,
    SUM(CASE WHEN diem_chu = 'A' THEN 1 ELSE 0 END) AS sl_A,
    ROUND(SUM(CASE WHEN diem_chu = 'A' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS ty_le_A,
    SUM(CASE WHEN diem_chu = 'B' THEN 1 ELSE 0 END) AS sl_B,
    ROUND(SUM(CASE WHEN diem_chu = 'B' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS ty_le_B,
    SUM(CASE WHEN diem_chu = 'C' THEN 1 ELSE 0 END) AS sl_C,
    ROUND(SUM(CASE WHEN diem_chu = 'C' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS ty_le_C,
    SUM(CASE WHEN diem_chu = 'D' THEN 1 ELSE 0 END) AS sl_D,
    ROUND(SUM(CASE WHEN diem_chu = 'D' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS ty_le_D,
    SUM(CASE WHEN diem_chu = 'F' THEN 1 ELSE 0 END) AS sl_F,
    ROUND(SUM(CASE WHEN diem_chu = 'F' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS ty_le_F
FROM KET_QUA_HOC_TAP
GROUP BY ma_phieu;

-- Bảng chốt kiểm soát (được các Trigger bên dưới dùng để chặn thao tác sau Bước 7 và chặn thi chui)
CREATE TABLE KHOA_SO_GUARD (
    id INT PRIMARY KEY,
    trang_thai_hop_le BOOLEAN NOT NULL,
    CONSTRAINT chk_chan_thao_tac_phieu_da_khoa_so CHECK (trang_thai_hop_le = TRUE)
);

-- Trigger khóa sổ 1-2: chặn sửa/xóa ĐẦU ĐIỂM (DAU_DIEM) khi phiếu đã khóa sổ (is_locked = TRUE)
CREATE TRIGGER trg_chan_sua_dau_diem_da_khoa
BEFORE UPDATE ON DAU_DIEM
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM PHIEU_KET_QUA_HOC_TAP
WHERE ma_phieu = OLD.ma_phieu AND is_locked = TRUE;

CREATE TRIGGER trg_chan_xoa_dau_diem_da_khoa
BEFORE DELETE ON DAU_DIEM
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM PHIEU_KET_QUA_HOC_TAP
WHERE ma_phieu = OLD.ma_phieu AND is_locked = TRUE;

-- Trigger khóa sổ 3-4: chặn sửa/xóa KẾT QUẢ HỌC TẬP (KET_QUA_HOC_TAP) khi phiếu đã khóa sổ
CREATE TRIGGER trg_chan_sua_ket_qua_da_khoa
BEFORE UPDATE ON KET_QUA_HOC_TAP
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM PHIEU_KET_QUA_HOC_TAP
WHERE ma_phieu = OLD.ma_phieu AND is_locked = TRUE;

CREATE TRIGGER trg_chan_xoa_ket_qua_da_khoa
BEFORE DELETE ON KET_QUA_HOC_TAP
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM PHIEU_KET_QUA_HOC_TAP
WHERE ma_phieu = OLD.ma_phieu AND is_locked = TRUE;

-- Trigger khóa sổ 5: chặn sửa/mở khóa ngược trạng thái trên PHIEU_KET_QUA_HOC_TAP sau khi đã chốt sổ
CREATE TRIGGER trg_chan_mo_khoa_phieu
BEFORE UPDATE ON PHIEU_KET_QUA_HOC_TAP
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM DUAL
WHERE OLD.is_locked = TRUE;

-- Trigger khóa sổ 6-7: chặn THÊM đầu điểm / kết quả mới vào phiếu đã khóa sổ
CREATE TRIGGER trg_chan_them_dau_diem_da_khoa
BEFORE INSERT ON DAU_DIEM
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM PHIEU_KET_QUA_HOC_TAP
WHERE ma_phieu = NEW.ma_phieu AND is_locked = TRUE;

CREATE TRIGGER trg_chan_them_ket_qua_da_khoa
BEFORE INSERT ON KET_QUA_HOC_TAP
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM PHIEU_KET_QUA_HOC_TAP
WHERE ma_phieu = NEW.ma_phieu AND is_locked = TRUE;

-- Trigger khóa sổ 8: chặn XÓA chính phiếu đã khóa sổ (lưu trữ tối thiểu 10 năm)
CREATE TRIGGER trg_chan_xoa_phieu_da_khoa
BEFORE DELETE ON PHIEU_KET_QUA_HOC_TAP
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM DUAL
WHERE OLD.is_locked = TRUE;

-- Trigger chống thi chui (AC-05): không ghi đầu điểm thi cho sinh viên không đủ điều kiện dự thi.
-- (Trước đây là CHECK chk_chong_thi_chui trong một bảng; sau khi tách DAU_DIEM / KET_QUA_HOC_TAP
--  điều kiện liên quan 2 bảng nên phải dùng trigger. Cần có dòng KET_QUA_HOC_TAP trước khi nhập điểm thi.)
CREATE TRIGGER trg_chong_thi_chui_them
BEFORE INSERT ON DAU_DIEM
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM KET_QUA_HOC_TAP
WHERE ma_phieu = NEW.ma_phieu AND ma_sv = NEW.ma_sv
  AND dieu_kien_du_thi = FALSE AND NEW.loai_diem IN ('THI_L1', 'THI_L2');

CREATE TRIGGER trg_chong_thi_chui_sua
BEFORE UPDATE ON DAU_DIEM
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM KET_QUA_HOC_TAP
WHERE ma_phieu = NEW.ma_phieu AND ma_sv = NEW.ma_sv
  AND dieu_kien_du_thi = FALSE AND NEW.loai_diem IN ('THI_L1', 'THI_L2');
