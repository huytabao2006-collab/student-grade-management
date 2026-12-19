-- ============================================================================
-- HỆ THỐNG QUẢN LÝ ĐIỂM HỌC TẬP - TRƯỜNG CAO ĐẲNG CÔNG NGHIỆP THÁI NGUYÊN
-- KỊCH BẢN CSDL ĐỢT LẶP 2 (BƯỚC 1, 2, 4, 5 - MySQL 8.0+)
-- Mô hình dữ liệu 14 bảng nghiệp vụ + bảng chốt KHOA_SO_GUARD (tập con của schema_final.sql, bỏ phần Đợt lặp 3):
--   NHA_GIAO (cha) -> NHA_GIAO_GIANG_DAY, NHA_GIAO_CHAM_THI (con); PHAN_CONG_CHAM_THI;
--   DAU_DIEM (điểm nhập tay, mỗi lần chấm một dòng) tách khỏi KET_QUA_HOC_TAP (điểm tự tính).
-- Đợt lặp 3 (Bước 6, 7, 10: khóa sổ, AUDIT_LOGS, LUU_TRU_HO_SO) xem schema_final.sql.
-- Tác nhân chuẩn: Nhà giáo giảng dạy | Nhà giáo chấm thi | Khoa chuyên môn | Phòng ĐT&NCKH
-- Thực thể quản lý: Sinh viên (KHÔNG có tài khoản đăng nhập), Môn học, Lớp học
-- ============================================================================

-- [LƯU Ý KHI CHẠY ONLINE TRÊN DB-FIDDLE.COM (MySQL v8.0)]:
-- Bỏ 3 dòng DROP/CREATE/USE DATABASE bên dưới, chỉ copy từ phần PHẦN A trở xuống
-- dán vào ô bên trái (Schema SQL).

DROP DATABASE IF EXISTS quan_ly_diem_cdcn_iter2;
CREATE DATABASE quan_ly_diem_cdcn_iter2
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE quan_ly_diem_cdcn_iter2;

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
-- PHẦN B: NHÓM NGHIỆP VỤ ĐIỂM (BƯỚC 1, 2, 4, 5)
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

-- 7. Phiếu kết quả học tập (Biểu mẫu BM/QLĐ/ĐTNCKH/03 - 4 trạng thái đến Bước 5)
CREATE TABLE PHIEU_KET_QUA_HOC_TAP (
    ma_phieu VARCHAR(30) PRIMARY KEY,
    ma_phan_cong VARCHAR(30) NOT NULL,
    lan_thi INT NOT NULL DEFAULT 1 CHECK (lan_thi IN (1, 2)),
    hinh_thuc_thi VARCHAR(50) NOT NULL,
    trang_thai ENUM(
        'Khoi_tao',
        'Da_xet_dieu_kien',
        'Da_ghep_diem_thi',
        'Khoa_da_duyet'
    ) NOT NULL DEFAULT 'Khoi_tao',
    ngay_lap DATE NOT NULL DEFAULT (CURRENT_DATE),

    -- Mở rộng Đợt lặp 2 (Bước 4 & Bước 5)
    da_tong_hop_mon BOOLEAN NOT NULL DEFAULT FALSE,
    da_xac_nhan_gvg BOOLEAN NOT NULL DEFAULT FALSE,
    ngay_gvg_xac_nhan DATE NULL,
    ma_khoa_duyet VARCHAR(20) NULL,
    ngay_khoa_duyet DATE NULL,
    y_kien_khoa_duyet TEXT NULL,


    UNIQUE KEY uq_phieu_theo_lan_thi (ma_phan_cong, lan_thi),
    FOREIGN KEY (ma_phan_cong) REFERENCES PHAN_CONG_GIANG_DAY(ma_phan_cong) ON DELETE RESTRICT,
    FOREIGN KEY (ma_khoa_duyet) REFERENCES KHOA_CHUYEN_MON(ma_khoa) ON DELETE RESTRICT,

    -- Ràng buộc Bước 5: Chỉ chuyển Khoa_da_duyet khi đã tổng hợp & Nhà giáo giảng dạy đã xác nhận
    CONSTRAINT chk_dieu_kien_khoa_duyet CHECK (
        trang_thai <> 'Khoa_da_duyet'
        OR (da_tong_hop_mon = TRUE AND da_xac_nhan_gvg = TRUE AND ngay_khoa_duyet IS NOT NULL)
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
-- ============================================================================
-- PHẦN C: VIEW THỐNG KÊ % BM/03 & TRIGGER CHỐNG THI CHUI (AC-05)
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

-- Bảng chốt kiểm soát (được các Trigger bên dưới dùng để chặn thi chui)
CREATE TABLE KHOA_SO_GUARD (
    id INT PRIMARY KEY,
    trang_thai_hop_le BOOLEAN NOT NULL,
    CONSTRAINT chk_chan_thao_tac_phieu_da_khoa_so CHECK (trang_thai_hop_le = TRUE)
);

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
-- ============================================================================
-- PHẦN D: DỮ LIỆU MẪU KIỂM THỬ ĐẾN BƯỚC 5 (8 SINH VIÊN LỚP C22-CNTT1)
-- ============================================================================

-- 1. Tài khoản 4 tác nhân chuẩn
INSERT INTO TAI_KHOAN (ten_dang_nhap, mat_khau_bam, vai_tro, trang_thai) VALUES
('gvg_an',    '$2b$10$hashed_password_gvg01',  'Nhà giáo giảng dạy', TRUE),
('gvct_dung', '$2b$10$hashed_password_gvct01', 'Nhà giáo chấm thi',  TRUE),
('khoa_cntt', '$2b$10$hashed_password_kcm01',  'Khoa chuyên môn',    TRUE),
('pdt_admin', '$2b$10$hashed_password_pdt01',  'Phòng ĐT&NCKH',      TRUE);

-- 2. Hồ sơ 4 tác nhân cán bộ (Nhà giáo: bảng cha NHA_GIAO + 2 bảng con)
INSERT INTO NHA_GIAO (ma_nha_giao, ten_dang_nhap, ho_va_ten, email, bo_mon) VALUES
('GVG01',  'gvg_an',    'Nguyễn Văn An',  'an.nguyen@cdcn.edu.vn',  'Bộ môn Công nghệ thông tin'),
('GVCT01', 'gvct_dung', 'Phạm Minh Dũng', 'dung.pham@cdcn.edu.vn', 'Bộ môn Công nghệ thông tin');

INSERT INTO NHA_GIAO_GIANG_DAY VALUES
('GVG01', 'Thạc sĩ');

INSERT INTO NHA_GIAO_CHAM_THI VALUES
('GVCT01', 'Phòng ĐT&NCKH');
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

-- 5b. Phân công chấm thi (Lần 1 và Lần 2 do Nhà giáo chấm thi GVCT01 phụ trách)
INSERT INTO PHAN_CONG_CHAM_THI VALUES
('PCC-WEB-HK1-2526-L1', 1, 'PC-WEB-HK1-2526', 'GVCT01'),
('PCC-WEB-HK1-2526-L2', 2, 'PC-WEB-HK1-2526', 'GVCT01');

-- 6. Phiếu kết quả học tập BM/03 (trạng thái cuối Bước 5: Khoa_da_duyet)
INSERT INTO PHIEU_KET_QUA_HOC_TAP (
    ma_phieu, ma_phan_cong, lan_thi, hinh_thuc_thi, trang_thai,
    da_tong_hop_mon, da_xac_nhan_gvg, ngay_gvg_xac_nhan,
    ma_khoa_duyet, ngay_khoa_duyet, y_kien_khoa_duyet
) VALUES (
    'PKQ-WEB-01', 'PC-WEB-HK1-2526', 1, 'Thực hành', 'Khoa_da_duyet',
    TRUE, TRUE, '2026-12-02',
    'KCNTT', '2026-12-02', 'Đồng ý phê duyệt, bảng điểm đảm bảo đúng quy chế đào tạo.'
);

-- 7a. Kết quả học tập 8 Sinh viên (dữ liệu tự tính; phải có trước khi nhập điểm thi để trigger chống thi chui kiểm tra)
INSERT INTO KET_QUA_HOC_TAP (
    ma_phieu, ma_sv, diem_tbc_kt, dieu_kien_du_thi, diem_tong_ket_10, diem_chu, diem_thang_4, ghi_chu
) VALUES
('PKQ-WEB-01', '20210001', 9.0, TRUE,  9.3,  'A', 4.0, NULL),
('PKQ-WEB-01', '20210002', 3.3, FALSE, NULL, 'F', 0.0, 'Cấm thi'),
('PKQ-WEB-01', '20210003', 7.3, TRUE,  7.7,  'B', 3.0, NULL),
('PKQ-WEB-01', '20210004', 6.3, TRUE,  6.1,  'C', 2.0, NULL),
('PKQ-WEB-01', '20210005', 5.0, TRUE,  4.7,  'D', 1.0, 'Đạt ngưỡng biên TBC = 5.0'),
('PKQ-WEB-01', '20210006', 6.0, TRUE,  6.9,  'C', 2.0, 'Thi lại Lần 2'),
('PKQ-WEB-01', '20210007', 7.7, TRUE,  8.5,  'A', 4.0, 'Đạt ngưỡng biên A = 8.5'),
('PKQ-WEB-01', '20210008', 5.8, TRUE,  2.3,  'F', 0.0, 'Vắng thi');

-- 7b. Đầu điểm (mỗi lần chấm một dòng). TX, DK: Nhà giáo giảng dạy GVG01; điểm thi: Nhà giáo chấm thi GVCT01.
--     Sinh viên 20210007 có 2 đầu điểm TX (6.0 và 8.0, trung bình 7.0); 20210004 có 2 đầu điểm DK (6.0 và 7.0, trung bình 6.5).
INSERT INTO DAU_DIEM (ma_phieu, ma_sv, ma_nha_giao, loai_diem, lan_kiem_tra, diem_so, ngay_cham) VALUES
('PKQ-WEB-01', '20210001', 'GVG01', 'TX', 1, 9.0, '2026-11-10'),
('PKQ-WEB-01', '20210001', 'GVG01', 'DK', 1, 9.0, '2026-11-20'),
('PKQ-WEB-01', '20210002', 'GVG01', 'TX', 1, 4.0, '2026-11-10'),
('PKQ-WEB-01', '20210002', 'GVG01', 'DK', 1, 3.0, '2026-11-20'),
('PKQ-WEB-01', '20210003', 'GVG01', 'TX', 1, 8.0, '2026-11-10'),
('PKQ-WEB-01', '20210003', 'GVG01', 'DK', 1, 7.0, '2026-11-20'),
('PKQ-WEB-01', '20210004', 'GVG01', 'TX', 1, 6.0, '2026-11-10'),
('PKQ-WEB-01', '20210004', 'GVG01', 'DK', 1, 6.0, '2026-11-20'),
('PKQ-WEB-01', '20210004', 'GVG01', 'DK', 2, 7.0, '2026-11-25'),
('PKQ-WEB-01', '20210005', 'GVG01', 'TX', 1, 5.0, '2026-11-10'),
('PKQ-WEB-01', '20210005', 'GVG01', 'DK', 1, 5.0, '2026-11-20'),
('PKQ-WEB-01', '20210006', 'GVG01', 'TX', 1, 6.0, '2026-11-10'),
('PKQ-WEB-01', '20210006', 'GVG01', 'DK', 1, 6.0, '2026-11-20'),
('PKQ-WEB-01', '20210007', 'GVG01', 'TX', 1, 6.0, '2026-11-10'),
('PKQ-WEB-01', '20210007', 'GVG01', 'TX', 2, 8.0, '2026-11-15'),
('PKQ-WEB-01', '20210007', 'GVG01', 'DK', 1, 8.0, '2026-11-20'),
('PKQ-WEB-01', '20210008', 'GVG01', 'TX', 1, 5.5, '2026-11-10'),
('PKQ-WEB-01', '20210008', 'GVG01', 'DK', 1, 6.0, '2026-11-20');

INSERT INTO DAU_DIEM (ma_phieu, ma_sv, ma_nha_giao, loai_diem, lan_kiem_tra, diem_so, ngay_cham) VALUES
('PKQ-WEB-01', '20210001', 'GVCT01', 'THI_L1', 1, 9.5, '2026-12-01'),
('PKQ-WEB-01', '20210003', 'GVCT01', 'THI_L1', 1, 8.0, '2026-12-01'),
('PKQ-WEB-01', '20210004', 'GVCT01', 'THI_L1', 1, 6.0, '2026-12-01'),
('PKQ-WEB-01', '20210005', 'GVCT01', 'THI_L1', 1, 4.5, '2026-12-01'),
('PKQ-WEB-01', '20210006', 'GVCT01', 'THI_L1', 1, 3.0, '2026-12-01'),
('PKQ-WEB-01', '20210006', 'GVCT01', 'THI_L2', 1, 7.5, '2026-12-01'),
('PKQ-WEB-01', '20210007', 'GVCT01', 'THI_L1', 1, 9.0, '2026-12-01'),
('PKQ-WEB-01', '20210008', 'GVCT01', 'THI_L1', 1, 0.0, '2026-12-01');
