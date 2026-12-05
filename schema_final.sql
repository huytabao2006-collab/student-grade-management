-- ============================================================================
-- HỆ THỐNG QUẢN LÝ ĐIỂM HỌC TẬP - TRƯỜNG CAO ĐẲNG CÔNG NGHIỆP THÁI NGUYÊN
-- KỊCH BẢN CSDL HOÀN CHỈNH ĐỢT LẶP 3 (FINAL SCHEMA: ĐỦ 7 BƯỚC 1, 2, 4, 5, 6, 7, 10 - MySQL 8.0+)
-- Tác nhân chuẩn: Nhà giáo giảng dạy | Nhà giáo chấm thi | Khoa chuyên môn | Phòng ĐT&NCKH
-- Thực thể quản lý: Sinh viên (KHÔNG có tài khoản đăng nhập), Môn học, Lớp học
-- ============================================================================

-- [LƯU Ý KHI CHẠY ONLINE TRÊN DB-FIDDLE.COM (MySQL v8.0)]:
-- Bỏ 3 dòng DROP/CREATE/USE DATABASE bên dưới, chỉ copy từ phần PHẦN A trở xuống
-- dán vào ô bên trái (Schema SQL).

DROP DATABASE IF EXISTS quan_ly_diem_cdcn_final;
CREATE DATABASE quan_ly_diem_cdcn_final
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE quan_ly_diem_cdcn_final;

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

-- 2a. Hồ sơ tác nhân: Nhà giáo giảng dạy (Liên kết 1-1 với TAI_KHOAN)
CREATE TABLE NHA_GIAO_GIANG_DAY (
    ma_nha_giao VARCHAR(20) PRIMARY KEY,
    ten_dang_nhap VARCHAR(50) NOT NULL UNIQUE,
    ho_va_ten VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    hoc_ham_hoc_vi VARCHAR(50) NULL,
    bo_mon VARCHAR(100) NOT NULL,
    FOREIGN KEY (ten_dang_nhap) REFERENCES TAI_KHOAN(ten_dang_nhap) ON DELETE RESTRICT
);

-- 2b. Hồ sơ tác nhân: Nhà giáo chấm thi (Liên kết 1-1 với TAI_KHOAN)
CREATE TABLE NHA_GIAO_CHAM_THI (
    ma_nha_giao_cham VARCHAR(20) PRIMARY KEY,
    ten_dang_nhap VARCHAR(50) NOT NULL UNIQUE,
    ho_va_ten VARCHAR(100) NOT NULL,
    phong_cham_tap_trung VARCHAR(100) NOT NULL DEFAULT 'Phòng ĐT&NCKH',
    FOREIGN KEY (ten_dang_nhap) REFERENCES TAI_KHOAN(ten_dang_nhap) ON DELETE RESTRICT
);

-- 2c. Hồ sơ tác nhân: Khoa chuyên môn (Liên kết 1-1 với TAI_KHOAN)
CREATE TABLE KHOA_CHUYEN_MON (
    ma_khoa VARCHAR(20) PRIMARY KEY,
    ten_dang_nhap VARCHAR(50) NOT NULL UNIQUE,
    ten_khoa VARCHAR(150) NOT NULL,
    ho_va_ten_nguoi_duyet VARCHAR(100) NOT NULL,
    chuc_vu_nguoi_duyet VARCHAR(100) NOT NULL,
    FOREIGN KEY (ten_dang_nhap) REFERENCES TAI_KHOAN(ten_dang_nhap) ON DELETE RESTRICT
);

-- 2d. Hồ sơ tác nhân: Phòng ĐT&NCKH (Liên kết 1-1 với TAI_KHOAN)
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
    ma_nha_giao_cham VARCHAR(20) NULL,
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
    FOREIGN KEY (ma_nha_giao_cham) REFERENCES NHA_GIAO_CHAM_THI(ma_nha_giao_cham) ON DELETE RESTRICT,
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

-- 8. Sổ điểm chi tiết (Lưới 11 cột chuẩn BM/01, BM/02, BM/03)
CREATE TABLE SO_DIEM_CHI_TIET (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ma_phieu VARCHAR(30) NOT NULL,
    ma_sv VARCHAR(20) NOT NULL,

    -- Nhóm cột Đợt lặp 1 (Bước 1 & Bước 2)
    diem_tx DECIMAL(3,1) NULL CHECK (diem_tx BETWEEN 0.0 AND 10.0),
    diem_dk DECIMAL(3,1) NULL CHECK (diem_dk BETWEEN 0.0 AND 10.0),
    diem_tbc_kt DECIMAL(3,1) NULL CHECK (diem_tbc_kt BETWEEN 0.0 AND 10.0),
    dieu_kien_du_thi BOOLEAN NOT NULL DEFAULT FALSE,

    -- Nhóm cột Đợt lặp 2 (Bước 4: Tổng hợp kết quả học tập Môn học)
    diem_thi_lan_1 DECIMAL(3,1) NULL CHECK (diem_thi_lan_1 BETWEEN 0.0 AND 10.0),
    diem_thi_lan_2 DECIMAL(3,1) NULL CHECK (diem_thi_lan_2 BETWEEN 0.0 AND 10.0),
    diem_tong_ket_10 DECIMAL(3,1) NULL CHECK (diem_tong_ket_10 BETWEEN 0.0 AND 10.0),
    diem_chu ENUM('A', 'B', 'C', 'D', 'F') NULL,
    diem_thang_4 DECIMAL(2,1) NULL CHECK (diem_thang_4 IN (4.0, 3.0, 2.0, 1.0, 0.0)),
    ghi_chu VARCHAR(255) NULL,

    UNIQUE KEY uq_dong_diem_sv (ma_phieu, ma_sv),
    FOREIGN KEY (ma_phieu) REFERENCES PHIEU_KET_QUA_HOC_TAP(ma_phieu) ON DELETE RESTRICT,
    FOREIGN KEY (ma_sv) REFERENCES SINH_VIEN(ma_sv) ON DELETE RESTRICT,

    -- Ràng buộc chống thi chui (AC-05): Sinh viên không đủ điều kiện dự thi không được có điểm thi
    CONSTRAINT chk_chong_thi_chui CHECK (
        dieu_kien_du_thi = TRUE OR (diem_thi_lan_1 IS NULL AND diem_thi_lan_2 IS NULL)
    )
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
FROM SO_DIEM_CHI_TIET
GROUP BY ma_phieu;

-- Bảng chốt kiểm soát khóa sổ (được 3 Trigger bên dưới dùng để chặn mọi thao tác sau Bước 7)
CREATE TABLE KHOA_SO_GUARD (
    id INT PRIMARY KEY,
    trang_thai_hop_le BOOLEAN NOT NULL,
    CONSTRAINT chk_chan_thao_tac_phieu_da_khoa_so CHECK (trang_thai_hop_le = TRUE)
);

-- Trigger 1: Chặn sửa điểm trong SO_DIEM_CHI_TIET khi phiếu đã khóa sổ (is_locked = TRUE)
CREATE TRIGGER trg_chan_sua_so_diem_da_khoa
BEFORE UPDATE ON SO_DIEM_CHI_TIET
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM PHIEU_KET_QUA_HOC_TAP
WHERE ma_phieu = OLD.ma_phieu AND is_locked = TRUE;

-- Trigger 2: Chặn xóa dòng điểm trong SO_DIEM_CHI_TIET khi phiếu đã khóa sổ
CREATE TRIGGER trg_chan_xoa_so_diem_da_khoa
BEFORE DELETE ON SO_DIEM_CHI_TIET
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM PHIEU_KET_QUA_HOC_TAP
WHERE ma_phieu = OLD.ma_phieu AND is_locked = TRUE;

-- Trigger 3: Chặn sửa/mở khóa ngược trạng thái trên PHIEU_KET_QUA_HOC_TAP sau khi đã chốt sổ
CREATE TRIGGER trg_chan_mo_khoa_phieu
BEFORE UPDATE ON PHIEU_KET_QUA_HOC_TAP
FOR EACH ROW
INSERT INTO KHOA_SO_GUARD (id, trang_thai_hop_le)
SELECT 1, FALSE
FROM DUAL
WHERE OLD.is_locked = TRUE;

-- ============================================================================
-- PHẦN D: DỮ LIỆU MẪU KIỂM THỬ KHÉP KÍN 7 BƯỚC (8 SINH VIÊN LỚP C22-CNTT1)
-- ============================================================================

-- 1. Tài khoản 4 tác nhân chuẩn
INSERT INTO TAI_KHOAN (ten_dang_nhap, mat_khau_bam, vai_tro, trang_thai) VALUES
('gvg_an',    '$2b$10$hashed_password_gvg01',  'Nhà giáo giảng dạy', TRUE),
('gvct_dung', '$2b$10$hashed_password_gvct01', 'Nhà giáo chấm thi',  TRUE),
('khoa_cntt', '$2b$10$hashed_password_kcm01',  'Khoa chuyên môn',    TRUE),
('pdt_admin', '$2b$10$hashed_password_pdt01',  'Phòng ĐT&NCKH',      TRUE);

-- 2. Hồ sơ 4 tác nhân cán bộ
INSERT INTO NHA_GIAO_GIANG_DAY VALUES
('GVG01', 'gvg_an', 'Nguyễn Văn An', 'an.nguyen@cdcn.edu.vn', 'Thạc sĩ', 'Bộ môn Công nghệ thông tin');

INSERT INTO NHA_GIAO_CHAM_THI VALUES
('GVCT01', 'gvct_dung', 'Phạm Minh Dũng', 'Phòng ĐT&NCKH');

INSERT INTO KHOA_CHUYEN_MON VALUES
('KCNTT', 'khoa_cntt', 'Khoa Công nghệ thông tin', 'Trần Văn Khoa', 'Trưởng Khoa chuyên môn');

INSERT INTO PHONG_DT_NCKH VALUES
('PDT01', 'pdt_admin', 'Lê Thị Hương', 'Chuyên viên quản lý điểm');

-- 3. Lớp học & Môn học
INSERT INTO LOP_HOC VALUES
('C22-CNTT1', 'Công nghệ thông tin 1', 'K2022-2025', 'KCNTT', 8);

INSERT INTO MON_HOC VALUES
('MH01', 'Lập trình Web', 3, 'Thực hành', 0.4, 0.6, 'KCNTT');

-- 4. 8 Sinh viên lớp C22-CNTT1 (Đối tượng quản lý - Không có tài khoản)
INSERT INTO SINH_VIEN VALUES
('20210001', 'Nguyễn Văn',  'An',    '2004-05-12', 'Đang học', 'C22-CNTT1'),
('20210002', 'Trần Thị',    'Bình',  '2004-08-20', 'Đang học', 'C22-CNTT1'),
('20210003', 'Lê Văn',      'Cường', '2004-11-03', 'Đang học', 'C22-CNTT1'),
('20210004', 'Phạm Thị',    'Dung',  '2004-02-14', 'Đang học', 'C22-CNTT1'),
('20210005', 'Hoàng Văn',   'Em',    '2004-09-25', 'Đang học', 'C22-CNTT1'),
('20210006', 'Vũ Thị',      'Giang', '2004-04-18', 'Đang học', 'C22-CNTT1'),
('20210007', 'Đặng Minh',   'Hải',   '2004-07-09', 'Đang học', 'C22-CNTT1'),
('20210008', 'Bùi Quốc',    'Khánh', '2004-12-01', 'Đang học', 'C22-CNTT1');

-- 5. Phân công giảng dạy (3 ngôi)
INSERT INTO PHAN_CONG_GIANG_DAY VALUES
('PC-WEB-HK1-2526', 'GVG01', 'MH01', 'C22-CNTT1', 1, '2025-2026');

-- 6. Phiếu kết quả học tập BM/03 (Bắt đầu từ cuối Bước 5 -> chạy tiếp Bước 6 & Bước 7)
INSERT INTO PHIEU_KET_QUA_HOC_TAP (
    ma_phieu, ma_phan_cong, lan_thi, hinh_thuc_thi, trang_thai,
    ma_nha_giao_cham, da_tong_hop_mon, da_xac_nhan_gvg, ngay_gvg_xac_nhan,
    ma_khoa_duyet, ngay_khoa_duyet, y_kien_khoa_duyet
) VALUES (
    'PKQ-WEB-01', 'PC-WEB-HK1-2526', 1, 'Thực hành', 'Khoa_da_duyet',
    'GVCT01', TRUE, TRUE, '2026-12-02',
    'KCNTT', '2026-12-02', 'Đồng ý phê duyệt, bảng điểm đảm bảo đúng quy chế đào tạo.'
);

-- 7. Sổ điểm chi tiết 8 Sinh viên (Đồng bộ 100% với Đợt lặp 2)
INSERT INTO SO_DIEM_CHI_TIET (
    ma_phieu, ma_sv, diem_tx, diem_dk, diem_tbc_kt, dieu_kien_du_thi,
    diem_thi_lan_1, diem_thi_lan_2, diem_tong_ket_10, diem_chu, diem_thang_4, ghi_chu
) VALUES
('PKQ-WEB-01', '20210001', 9.0, 9.0, 9.0, TRUE,  9.5, NULL, 9.3,  'A', 4.0, NULL),
('PKQ-WEB-01', '20210002', 4.0, 3.0, 3.3, FALSE, NULL, NULL, NULL, 'F', 0.0, 'Cấm thi'),
('PKQ-WEB-01', '20210003', 8.0, 7.0, 7.3, TRUE,  8.0, NULL, 7.7,  'B', 3.0, NULL),
('PKQ-WEB-01', '20210004', 6.0, 6.5, 6.3, TRUE,  6.0, NULL, 6.1,  'C', 2.0, NULL),
('PKQ-WEB-01', '20210005', 5.0, 5.0, 5.0, TRUE,  4.5, NULL, 4.7,  'D', 1.0, 'Đạt ngưỡng biên TBC = 5.0'),
('PKQ-WEB-01', '20210006', 6.0, 6.0, 6.0, TRUE,  3.0, 7.5,  6.9,  'C', 2.0, 'Thi lại Lần 2'),
('PKQ-WEB-01', '20210007', 7.0, 8.0, 7.7, TRUE,  9.0, NULL, 8.5,  'A', 4.0, 'Đạt ngưỡng biên A = 8.5'),
('PKQ-WEB-01', '20210008', 5.5, 6.0, 5.8, TRUE,  0.0, NULL, 2.3,  'F', 0.0, 'Vắng thi');

-- 8. Mô phỏng Bước 6: Nhà giáo giảng dạy xác nhận bàn giao bản gốc về Phòng ĐT&NCKH
UPDATE PHIEU_KET_QUA_HOC_TAP
SET trang_thai = 'Da_gui_Phong_DTNCKH',
    ngay_gui_phong_dtnckh = '2026-12-05'
WHERE ma_phieu = 'PKQ-WEB-01';

-- 9. Mô phỏng Bước 7: Phòng ĐT&NCKH đối soát, chốt tổng hợp điểm & khóa sổ vĩnh viễn
UPDATE PHIEU_KET_QUA_HOC_TAP
SET trang_thai = 'Da_tong_hop',
    ma_chuyen_vien_tong_hop = 'PDT01',
    ngay_tong_hop = '2026-12-05',
    is_locked = TRUE
WHERE ma_phieu = 'PKQ-WEB-01';

-- 10. Ghi nhận Nhật ký thao tác (AUDIT_LOGS) từ Bước 5 -> Bước 10
INSERT INTO AUDIT_LOGS (
    ma_phieu, ten_dang_nhap, vai_tro, buoc_quy_trinh, hanh_dong,
    trang_thai_truoc, trang_thai_sau, thoi_gian, ghi_chu
) VALUES
('PKQ-WEB-01', 'khoa_cntt', 'Khoa chuyên môn',    'Bước 5: Ký duyệt điểm Môn học', 'Ký duyệt phiếu kết quả học tập',          'Da_ghep_diem_thi',    'Khoa_da_duyet',       '2026-12-02 15:30:00', 'Đảm bảo đúng quy chế đào tạo.'),
('PKQ-WEB-01', 'gvg_an',    'Nhà giáo giảng dạy', 'Bước 6: Nhập điểm Môn học',     'Xác nhận bàn giao bản gốc về Phòng ĐT&NCKH', 'Khoa_da_duyet',       'Da_gui_Phong_DTNCKH', '2026-12-05 09:00:00', 'Đã nộp phiếu bản gốc có đủ chữ ký.'),
('PKQ-WEB-01', 'pdt_admin', 'Phòng ĐT&NCKH',      'Bước 7: Tổng hợp điểm',         'Đối soát, tổng hợp điểm & khóa sổ vĩnh viễn', 'Da_gui_Phong_DTNCKH', 'Da_tong_hop',         '2026-12-05 10:15:00', 'Bật is_locked = TRUE (Read-only).'),
('PKQ-WEB-01', 'pdt_admin', 'Phòng ĐT&NCKH',      'Bước 10: Lưu trữ',              'Xuất hồ sơ lưu trữ BM/03 (Excel & PDF)',   'Da_tong_hop',         'Da_tong_hop',         '2026-12-05 10:20:00', 'Lưu trữ hồ sơ gốc tối thiểu 10 năm.');

-- 11. Ghi nhận Hồ sơ lưu trữ BM/03 (LUU_TRU_HO_SO - Bước 10)
INSERT INTO LUU_TRU_HO_SO (
    ma_ho_so, ma_phieu, dinh_dang, ten_file, nguoi_xuat, vai_tro_xuat, ngay_xuat, thoi_han_luu_nam, ghi_chu
) VALUES
('HS-BM03-001', 'PKQ-WEB-01', 'Excel', 'BM03_PKQ-WEB-01_C22-CNTT1.xlsx', 'pdt_admin', 'Phòng ĐT&NCKH', '2026-12-05 10:20:00', 10, 'Bản lưu bảng tính gốc toàn trường'),
('HS-BM03-002', 'PKQ-WEB-01', 'PDF',   'BM03_PKQ-WEB-01_C22-CNTT1.pdf',  'pdt_admin', 'Phòng ĐT&NCKH', '2026-12-05 10:21:00', 10, 'Bản lưu PDF ký duyệt tối thiểu 10 năm'),
('HS-BM03-003', 'PKQ-WEB-01', 'PDF',   'BM03_PKQ-WEB-01_KhoaCNTT.pdf',   'khoa_cntt', 'Khoa chuyên môn', '2026-12-05 11:00:00', 10, 'Bản sao lưu trữ tại Khoa chuyên môn');
