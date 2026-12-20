"""Truy cập DAU_DIEM (điểm nhập tay), KET_QUA_HOC_TAP (điểm tự tính) và view thống kê."""


def sinh_vien_cua_phieu(cur, ma_phieu, ma_lop):
    """Phiếu còn ở Bước 1: sinh viên đang học của lớp. Đã chốt danh sách: đúng những sinh viên lúc chốt,
    người thêm vào lớp sau đó không xuất hiện, người thôi học sau đó vẫn còn."""
    cur.execute("""SELECT ma_sv, CONCAT(ho_dem,' ',ten_sv) AS ho_va_ten FROM SINH_VIEN s
                   WHERE EXISTS (SELECT 1 FROM KET_QUA_HOC_TAP k WHERE k.ma_phieu=%s AND k.ma_sv=s.ma_sv)
                      OR (ma_lop=%s AND trang_thai_hoc_tap='Đang học'
                          AND EXISTS (SELECT 1 FROM PHIEU_KET_QUA_HOC_TAP p WHERE p.ma_phieu=%s AND p.trang_thai='Khoi_tao'))
                   ORDER BY ma_sv""", (ma_phieu, ma_lop, ma_phieu))
    return cur.fetchall()


def dau_diem(cur, ma_phieu):
    """{(ma_sv, loai_diem, lan_kiem_tra): diem_so}"""
    cur.execute("SELECT ma_sv, loai_diem, lan_kiem_tra, diem_so FROM DAU_DIEM WHERE ma_phieu=%s", (ma_phieu,))
    return {(d["ma_sv"], d["loai_diem"], d["lan_kiem_tra"]): d["diem_so"] for d in cur.fetchall()}


def ghi_dau_diem(cur, ma_phieu, ma_nha_giao, cu, moi):
    """Chỉ ghi phần thay đổi giữa hai bộ {khóa: điểm}. Trả về số dòng đã thay đổi."""
    doi = 0
    for khoa in cu.keys() - moi.keys():
        cur.execute("DELETE FROM DAU_DIEM WHERE ma_phieu=%s AND ma_sv=%s AND loai_diem=%s AND lan_kiem_tra=%s", (ma_phieu, *khoa))
        doi += 1
    for khoa, diem in moi.items():
        if khoa not in cu:
            cur.execute("""INSERT INTO DAU_DIEM (ma_phieu, ma_sv, loai_diem, lan_kiem_tra, ma_nha_giao, diem_so)
                           VALUES (%s,%s,%s,%s,%s,%s)""", (ma_phieu, *khoa, ma_nha_giao, diem))
        elif cu[khoa] != diem:
            cur.execute("""UPDATE DAU_DIEM SET diem_so=%s, ma_nha_giao=%s, ngay_cham=CURRENT_DATE
                           WHERE ma_phieu=%s AND ma_sv=%s AND loai_diem=%s AND lan_kiem_tra=%s""", (diem, ma_nha_giao, ma_phieu, *khoa))
        else:
            continue
        doi += 1
    return doi


def ket_qua(cur, ma_phieu):
    cur.execute("SELECT * FROM KET_QUA_HOC_TAP WHERE ma_phieu=%s", (ma_phieu,))
    kq = {d["ma_sv"]: d for d in cur.fetchall()}
    for d in kq.values():
        d["dieu_kien_du_thi"] = bool(d["dieu_kien_du_thi"])
    return kq


def ghi_xet_thi(cur, ma_phieu, ma_sv, tbc, dat, ghi_chu):
    cur.execute("""INSERT INTO KET_QUA_HOC_TAP (ma_phieu, ma_sv, diem_tbc_kt, dieu_kien_du_thi, ghi_chu) VALUES (%s,%s,%s,%s,%s)
                   ON DUPLICATE KEY UPDATE diem_tbc_kt=VALUES(diem_tbc_kt), dieu_kien_du_thi=VALUES(dieu_kien_du_thi), ghi_chu=VALUES(ghi_chu)""",
                (ma_phieu, ma_sv, tbc, dat, ghi_chu))


def ghi_chu(cur, ma_phieu, ma_sv, noi_dung):
    cur.execute("UPDATE KET_QUA_HOC_TAP SET ghi_chu=%s WHERE ma_phieu=%s AND ma_sv=%s", (noi_dung, ma_phieu, ma_sv))


def ghi_tong_ket(cur, ma_phieu, ma_sv, tk, chu, t4):
    cur.execute("UPDATE KET_QUA_HOC_TAP SET diem_tong_ket_10=%s, diem_chu=%s, diem_thang_4=%s WHERE ma_phieu=%s AND ma_sv=%s",
                (tk, chu, t4, ma_phieu, ma_sv))


def xoa_tong_ket(cur, ma_phieu):
    cur.execute("UPDATE KET_QUA_HOC_TAP SET diem_tong_ket_10=NULL, diem_chu=NULL, diem_thang_4=NULL WHERE ma_phieu=%s", (ma_phieu,))


def thong_ke(cur, ma_phieu):
    """Đọc view v_thong_ke_xep_loai_bm03."""
    cur.execute("SELECT * FROM v_thong_ke_xep_loai_bm03 WHERE ma_phieu=%s", (ma_phieu,))
    v = cur.fetchone()
    return v and {"tong_so_sv": v["tong_so_sv"], **{
        f"loai_{c}": {"so_luong": int(v[f"sl_{c}"]), "ty_le": f'{v[f"ty_le_{c}"]}%'} for c in "ABCDF"}}