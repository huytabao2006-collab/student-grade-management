"""Dữ liệu mẫu để chạy thử và demo. Người và điểm trong tệp này đều là dữ liệu giả định.
Phiếu PKQ-WEB-01 giống bộ dữ liệu trong báo cáo, để ở Bước 1 và còn thiếu điểm một sinh viên; các phiếu khác nằm ở những bước sau."""
import bcrypt

from nghiep_vu import may_trang_thai as tt
from nghiep_vu import quy_tac_diem as qt

MAT_KHAU_MAU = "MatKhauBaoMat@123"

TAI_KHOAN = [("gvg_an", tt.GVG), ("gvg_lan", tt.GVG), ("gvct_dung", tt.GVCT), ("gvct_hoa", tt.GVCT),
             ("khoa_cntt", tt.KHOA), ("khoa_cokhi", tt.KHOA), ("pdt_admin", tt.PDT)]
NHA_GIAO = [("GVG01", "gvg_an", "Nguyễn Văn An", "an.nguyen@example.edu.vn", "Bộ môn Công nghệ thông tin"),
            ("GVG02", "gvg_lan", "Đỗ Thị Lan", "lan.do@example.edu.vn", "Bộ môn Cơ khí"),
            ("GVCT01", "gvct_dung", "Phạm Minh Dũng", "dung.pham@example.edu.vn", "Bộ môn Công nghệ thông tin"),
            ("GVCT02", "gvct_hoa", "Ngô Thị Hoa", "hoa.ngo@example.edu.vn", "Bộ môn Cơ khí")]
KHOA = [("KCNTT", "khoa_cntt", "Khoa Công nghệ thông tin", "Trần Văn Khoa", "Trưởng Khoa chuyên môn"),
        ("KCK", "khoa_cokhi", "Khoa Cơ khí", "Vũ Đức Thành", "Trưởng Khoa chuyên môn")]
MON = [("MH01", "Lập trình Web", 3, "Thực hành", "KCNTT"), ("MH02", "Cơ sở dữ liệu", 3, "Lý thuyết", "KCNTT"),
       ("MH03", "Tin học cơ sở", 2, "Thực hành", "KCNTT"), ("MH04", "Vẽ kỹ thuật", 2, "Lý thuyết", "KCK")]
LOP = {
    "C22-CNTT1": ("Công nghệ thông tin 1", "KCNTT", 20210001, ["Nguyễn Văn An", "Trần Thị Bình", "Lê Văn Cường", "Phạm Thị Dung",
                                                              "Hoàng Văn Em", "Vũ Thị Giang", "Đặng Minh Hải", "Bùi Quốc Khánh"]),
    "C22-CNTT2": ("Công nghệ thông tin 2", "KCNTT", 20210101, ["Đỗ Văn Lâm", "Nguyễn Thị Mai", "Trịnh Quang Nam", "Lý Thị Oanh", "Phan Văn Phúc",
                                                              "Hồ Thị Quyên", "Ngô Văn Sơn", "Dương Thị Thảo", "Tô Văn Uy", "Mai Thị Vân"]),
    "C22-CK1": ("Cơ khí chế tạo 1", "KCK", 20210201, ["Cao Văn Bách", "Đinh Thị Cúc", "Hà Văn Đạt", "Kiều Văn Hùng", "La Thị Kim", "Nông Văn Long"]),
}
# mã phân công: (nhà giáo, môn, lớp, học kỳ, năm học, người chấm)
PHAN_CONG = {
    "PC-WEB-HK1-2526": ("GVG01", "MH01", "C22-CNTT1", 1, "2025-2026", "GVCT01"),
    "PC-WEB2-HK1-2526": ("GVG01", "MH01", "C22-CNTT2", 1, "2025-2026", "GVCT01"),
    "PC-CSDL-HK1-2526": ("GVG01", "MH02", "C22-CNTT2", 1, "2025-2026", "GVCT01"),
    "PC-TIN-HK2-2425": ("GVG01", "MH03", "C22-CNTT1", 2, "2024-2025", "GVCT01"),
    "PC-VKT-HK1-2526": ("GVG02", "MH04", "C22-CK1", 1, "2025-2026", "GVCT02"),
}
# Điểm từng sinh viên: (các điểm TX, các điểm ĐK, thi Lần 1, thi Lần 2, ghi chú)
PHIEU = [
    ("PKQ-WEB-01", "PC-WEB-HK1-2526", tt.KHOI_TAO, "2026-11-20", [
        ("9.0", "9.0"), ("4.0", "3.0"), ("8.0", "7.0"), ("6.0", "6.0 7.0"), ("5.0", "5.0"), ("6.0", "6.0"), ("6.0 8.0", "8.0"), ("", "")]),
    ("PKQ-CSDL-01", "PC-CSDL-HK1-2526", tt.DA_GHEP, "2026-11-28", [
        ("8.0 7.5", "7.0 8.0", "8.0"), ("9.0", "8.5 9.0", "9.0"), ("6.0", "5.5", "6.5"), ("7.0", "6.5 7.0", "7.5"), ("4.0", "4.5"),
        ("5.5", "6.0", "3.0", "6.0", "Thi lại Lần 2"), ("8.5", "8.0", "8.5"), ("6.5", "7.0", "5.0"), ("5.0", "5.5", "4.0"), ("7.5", "7.0", "7.0")]),
    ("PKQ-TIN-01", "PC-TIN-HK2-2425", tt.DA_TONG_HOP, "2025-06-10", [
        ("9.0", "9.0", "9.5"), ("4.0", "3.0"), ("8.0", "7.0", "8.0"), ("6.0", "6.0 7.0", "6.0"), ("5.0", "5.0", "4.5"),
        ("6.0", "6.0", "3.0", "7.5", "Thi lại Lần 2"), ("6.0 8.0", "8.0", "9.0"), ("5.5", "6.0", "0.0", None, "Vắng thi")]),
    ("PKQ-VKT-01", "PC-VKT-HK1-2526", tt.DA_GUI, "2026-12-01", [
        ("7.0", "7.5", "7.0"), ("8.0", "8.0 8.5", "9.0"), ("5.0", "6.0", "5.5"), ("6.5", "6.0", "7.0"), ("9.0", "8.0", "8.0"), ("5.5", "5.0", "6.0")]),
]


def _phieu(cur, ma, ma_pc, trang_thai, ngay, diem):
    gvg, mon, lop, *_, gvct = PHAN_CONG[ma_pc]
    buoc = tt.THU_TU.index(trang_thai)
    cur.execute("INSERT INTO PHIEU_KET_QUA_HOC_TAP (ma_phieu, ma_phan_cong, lan_thi, hinh_thuc_thi, ngay_lap) VALUES (%s,%s,1,%s,COALESCE(%s,CURRENT_DATE))",
                (ma, ma_pc, next(m[3] for m in MON if m[0] == mon), ngay))

    def them(sv, nguoi, loai, lan, d):
        cur.execute("INSERT INTO DAU_DIEM (ma_phieu, ma_sv, ma_nha_giao, loai_diem, lan_kiem_tra, diem_so, ngay_cham) VALUES (%s,%s,%s,%s,%s,%s,COALESCE(%s,CURRENT_DATE))",
                    (ma, sv, nguoi, loai, lan, d, ngay))

    def ghi_log(ten, vai, b, hd, truoc, sau, gio):
        cur.execute("""INSERT INTO AUDIT_LOGS (ma_phieu, ten_dang_nhap, vai_tro, buoc_quy_trinh, hanh_dong, trang_thai_truoc, trang_thai_sau, thoi_gian)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,CONCAT(COALESCE(%s,CURRENT_DATE),' ',%s))""", (ma, ten, vai, tt.BUOC[b], hd, truoc, sau, ngay, gio))

    ten = {n[0]: n[1] for n in NHA_GIAO}
    khoa = next(k for k in KHOA if k[0] == next(m[4] for m in MON if m[0] == mon))
    ghi_log(ten[gvg], tt.GVG, 1, "Lập phiếu kết quả học tập", None, tt.KHOI_TAO, "08:00:00")
    for i, d in enumerate(diem):
        sv = str(LOP[lop][2] + i)
        tx, dk = d[0].split(), d[1].split()
        thi1, thi2, ghi_chu = (list(d[2:]) + [None] * 3)[:3]
        for loai, xs in ((qt.TX, tx), (qt.DK, dk)):
            for lan, x in enumerate(xs, 1):
                them(sv, gvg, loai, lan, x)
        if buoc == 0:
            continue
        tbc = qt.tinh_tbc([qt.doc_diem(x) for x in tx], [qt.doc_diem(x) for x in dk])
        dat = qt.du_dieu_kien(tbc)
        tk, chu, t4 = qt.xep_loai(tbc, dat, qt.doc_diem(thi1), qt.doc_diem(thi2))
        cur.execute("INSERT INTO KET_QUA_HOC_TAP VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", (ma, sv, tbc, dat, tk, chu, t4, ghi_chu if dat else "Cấm thi"))
        for loai, x in ((qt.THI_L1, thi1), (qt.THI_L2, thi2)):
            if x is not None:
                them(sv, gvct, loai, 1, x)
    if buoc == 0:
        return
    ghi_log(ten[gvg], tt.GVG, 2, "Chốt danh sách dự thi", tt.KHOI_TAO, tt.DA_XET, "08:30:00")
    ghi_log(ten[gvct], tt.GVCT, 4, "Ghép điểm thi kết thúc", tt.DA_XET, tt.DA_GHEP, "09:00:00")
    ghi_log(ten[gvg], tt.GVG, 4, "Tổng hợp kết quả, xếp loại A–F", tt.DA_GHEP, tt.DA_GHEP, "09:30:00")
    ghi_log(ten[gvg], tt.GVG, 5, "Nhà giáo giảng dạy ký xác nhận, gửi Khoa chuyên môn", tt.DA_GHEP, tt.DA_GHEP, "09:40:00")
    cot = {"trang_thai": trang_thai, "da_tong_hop_mon": True, "da_xac_nhan_gvg": True, "ngay_gvg_xac_nhan": ngay}
    if buoc >= 3:
        cot |= {"ma_khoa_duyet": khoa[0], "ngay_khoa_duyet": ngay, "y_kien_khoa_duyet": "Đồng ý phê duyệt."}
        ghi_log(khoa[1], tt.KHOA, 5, "Ký duyệt phiếu kết quả học tập", tt.DA_GHEP, tt.KHOA_DUYET, "14:00:00")
    if buoc >= 4:
        cot |= {"ngay_gui_phong_dtnckh": ngay}
        ghi_log(ten[gvg], tt.GVG, 6, "Xác nhận bàn giao bản gốc về Phòng ĐT&NCKH", tt.KHOA_DUYET, tt.DA_GUI, "15:00:00")
    if buoc >= 5:
        cot |= {"ma_chuyen_vien_tong_hop": "PDT01", "ngay_tong_hop": ngay, "is_locked": True}
        ghi_log("pdt_admin", tt.PDT, 7, "Đối soát, tổng hợp điểm và khóa sổ vĩnh viễn", tt.DA_GUI, tt.DA_TONG_HOP, "16:00:00")
    cur.execute(f"UPDATE PHIEU_KET_QUA_HOC_TAP SET {', '.join(c + '=%s' for c in cot)} WHERE ma_phieu=%s", (*cot.values(), ma))


def nap(cur, mat_khau=MAT_KHAU_MAU):
    for ten, vai in TAI_KHOAN:
        bam = bcrypt.hashpw(mat_khau.encode(), bcrypt.gensalt(10)).decode()
        cur.execute("INSERT INTO TAI_KHOAN (ten_dang_nhap, mat_khau_bam, vai_tro) VALUES (%s,%s,%s)", (ten, bam, vai))
    for n in NHA_GIAO:
        cur.execute("INSERT INTO NHA_GIAO VALUES (%s,%s,%s,%s,%s)", n)
        if n[0].startswith("GVG"):
            cur.execute("INSERT INTO NHA_GIAO_GIANG_DAY VALUES (%s,'Thạc sĩ')", (n[0],))
        else:
            cur.execute("INSERT INTO NHA_GIAO_CHAM_THI (ma_nha_giao) VALUES (%s)", (n[0],))
    cur.executemany("INSERT INTO KHOA_CHUYEN_MON VALUES (%s,%s,%s,%s,%s)", KHOA)
    cur.execute("INSERT INTO PHONG_DT_NCKH VALUES ('PDT01','pdt_admin','Lê Thị Hương','Chuyên viên quản lý điểm')")
    cur.executemany("INSERT INTO MON_HOC (ma_mon, ten_mon, so_tin_chi, hinh_thuc, ma_khoa) VALUES (%s,%s,%s,%s,%s)", MON)
    for ma, (ten, khoa, so_dau, ds) in LOP.items():
        cur.execute("INSERT INTO LOP_HOC VALUES (%s,%s,'K2022-2025',%s,%s)", (ma, ten, khoa, len(ds)))
        for i, ho_ten in enumerate(ds):
            ho_dem, ten_sv = ho_ten.rsplit(" ", 1)
            cur.execute("INSERT INTO SINH_VIEN (ma_sv, ho_dem, ten_sv, ngay_sinh, ma_lop) VALUES (%s,%s,%s,%s,%s)",
                        (str(so_dau + i), ho_dem, ten_sv, f"2004-{i % 12 + 1:02d}-{i * 2 + 3:02d}", ma))
    for ma, (gvg, mon, lop, hk, nam, gvct) in PHAN_CONG.items():
        cur.execute("INSERT INTO PHAN_CONG_GIANG_DAY VALUES (%s,%s,%s,%s,%s,%s)", (ma, gvg, mon, lop, hk, nam))
        for lan in (1, 2):
            cur.execute("INSERT INTO PHAN_CONG_CHAM_THI VALUES (%s,%s,%s,%s)", (f"PCC{ma[2:]}-L{lan}", lan, ma, gvct))
    for p in PHIEU:
        _phieu(cur, *p)
