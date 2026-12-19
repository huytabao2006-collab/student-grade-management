def tim(cur, ten_dang_nhap):
    cur.execute("SELECT ten_dang_nhap, mat_khau_bam, vai_tro, trang_thai FROM TAI_KHOAN WHERE ten_dang_nhap=%s", (ten_dang_nhap,))
    return cur.fetchone()


def ho_so_tac_nhan(cur, ten_dang_nhap):
    """Mã định danh và họ tên của cán bộ đứng sau tài khoản."""
    cur.execute("""
        SELECT ma_nha_giao AS ma, ho_va_ten AS ten, bo_mon AS don_vi FROM NHA_GIAO WHERE ten_dang_nhap=%s
        UNION ALL SELECT ma_khoa, ho_va_ten_nguoi_duyet, ten_khoa FROM KHOA_CHUYEN_MON WHERE ten_dang_nhap=%s
        UNION ALL SELECT ma_chuyen_vien, ho_va_ten, 'Phòng ĐT&NCKH' FROM PHONG_DT_NCKH WHERE ten_dang_nhap=%s
        """, (ten_dang_nhap,) * 3)
    return cur.fetchone()

def doi_mat_khau(cur, ten_dang_nhap, mat_khau_bam):
    cur.execute("UPDATE TAI_KHOAN SET mat_khau_bam=%s WHERE ten_dang_nhap=%s", (mat_khau_bam, ten_dang_nhap))
