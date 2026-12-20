"""Truy cập PHIEU_KET_QUA_HOC_TAP, phân công và danh mục liên quan."""
COT = """
    pc.ma_phan_cong, pc.ma_nha_giao AS ma_gvg, ng.ho_va_ten AS ten_gvg, pc.hoc_ky, pc.nam_hoc,
    m.ma_mon, m.ten_mon, m.so_tin_chi, m.hinh_thuc, m.ma_khoa, k.ten_khoa,
    k.ho_va_ten_nguoi_duyet AS ten_nguoi_duyet, k.chuc_vu_nguoi_duyet,
    l.ma_lop, l.ten_lop, l.nien_khoa, kl.ten_khoa AS ten_khoa_cua_lop,
    CASE WHEN p.trang_thai IS NULL OR p.trang_thai='Khoi_tao'
         THEN (SELECT COUNT(*) FROM SINH_VIEN s WHERE s.ma_lop=l.ma_lop AND s.trang_thai_hoc_tap='Đang học')
         ELSE (SELECT COUNT(*) FROM KET_QUA_HOC_TAP kq WHERE kq.ma_phieu=p.ma_phieu) END AS si_so,
    p.ma_phieu, p.lan_thi, p.hinh_thuc_thi, p.trang_thai, p.ngay_lap, p.da_tong_hop_mon, p.da_xac_nhan_gvg,
    p.ngay_gvg_xac_nhan, p.ma_khoa_duyet, p.ngay_khoa_duyet, p.y_kien_khoa_duyet, p.ngay_gui_phong_dtnckh,
    p.ma_chuyen_vien_tong_hop, p.ngay_tong_hop, p.is_locked, pdt.ho_va_ten AS ten_chuyen_vien
"""
NGUON = """
    FROM PHAN_CONG_GIANG_DAY pc
    JOIN NHA_GIAO ng ON ng.ma_nha_giao=pc.ma_nha_giao
    JOIN MON_HOC m ON m.ma_mon=pc.ma_mon
    JOIN KHOA_CHUYEN_MON k ON k.ma_khoa=m.ma_khoa
    JOIN LOP_HOC l ON l.ma_lop=pc.ma_lop
    JOIN KHOA_CHUYEN_MON kl ON kl.ma_khoa=l.ma_khoa
    LEFT JOIN PHIEU_KET_QUA_HOC_TAP p ON p.ma_phan_cong=pc.ma_phan_cong
    LEFT JOIN PHONG_DT_NCKH pdt ON pdt.ma_chuyen_vien=p.ma_chuyen_vien_tong_hop
"""


def _hoan_thien(p):
    if p and p["ma_phieu"]:
        for c in ("da_tong_hop_mon", "da_xac_nhan_gvg", "is_locked"):
            p[c] = bool(p[c])
        # Phiếu đang chờ rà soát: Khoa đã ghi ý kiến nhưng chưa có ngày ký duyệt
        p["bi_tra_lai"] = p["trang_thai"] in ("Da_xet_dieu_kien", "Da_ghep_diem_thi") and bool(p["y_kien_khoa_duyet"])
    return p


def danh_sach(cur, dieu_kien, tham_so):
    cur.execute(f"SELECT {COT} {NGUON} WHERE {dieu_kien} ORDER BY pc.nam_hoc DESC, pc.hoc_ky DESC, m.ten_mon, l.ma_lop", tham_so)
    return [_hoan_thien(p) for p in cur.fetchall()]


def tim(cur, ma_phieu, khoa_dong=False):
    if khoa_dong:   # tránh hai người cùng đổi trạng thái một phiếu
        cur.execute("SELECT ma_phieu FROM PHIEU_KET_QUA_HOC_TAP WHERE ma_phieu=%s FOR UPDATE", (ma_phieu,))
        if not cur.fetchone():
            return None
    cur.execute(f"SELECT {COT} {NGUON} WHERE p.ma_phieu=%s", (ma_phieu,))
    return _hoan_thien(cur.fetchone())


def tim_phan_cong(cur, ma_phan_cong):
    cur.execute(f"SELECT {COT} {NGUON} WHERE pc.ma_phan_cong=%s", (ma_phan_cong,))
    return _hoan_thien(cur.fetchone())


def tao(cur, ma_phieu, ma_phan_cong, hinh_thuc_thi):
    cur.execute("INSERT INTO PHIEU_KET_QUA_HOC_TAP (ma_phieu, ma_phan_cong, lan_thi, hinh_thuc_thi) VALUES (%s,%s,1,%s)",
                (ma_phieu, ma_phan_cong, hinh_thuc_thi))


def phan_cong_cham(cur, ma_phan_cong):
    """[(lan_thi, ma_nha_giao, ho_va_ten)] của các Nhà giáo chấm thi được phân công."""
    cur.execute("""SELECT c.lan_thi, c.ma_nha_giao, n.ho_va_ten FROM PHAN_CONG_CHAM_THI c
                   JOIN NHA_GIAO n ON n.ma_nha_giao=c.ma_nha_giao WHERE c.ma_phan_cong=%s
                   ORDER BY c.lan_thi, c.ma_nha_giao""", (ma_phan_cong,))
    return cur.fetchall()


def cap_nhat(cur, ma_phieu, **cot):
    dat = ", ".join(f"{c}=%s" for c in cot)   # tên cột do mã nguồn truyền vào, không lấy từ người dùng
    cur.execute(f"UPDATE PHIEU_KET_QUA_HOC_TAP SET {dat} WHERE ma_phieu=%s", (*cot.values(), ma_phieu))