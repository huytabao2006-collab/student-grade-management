"""Nhật ký AUDIT_LOGS và lịch sử lưu trữ LUU_TRU_HO_SO."""


def ghi(cur, ma_phieu, nguoi, buoc, hanh_dong, truoc, sau, ghi_chu=None):
    cur.execute("""INSERT INTO AUDIT_LOGS (ma_phieu, ten_dang_nhap, vai_tro, buoc_quy_trinh, hanh_dong, trang_thai_truoc, trang_thai_sau, ghi_chu)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                (ma_phieu, nguoi["ten_dang_nhap"], nguoi["vai_tro"], buoc, hanh_dong, truoc, sau, ghi_chu))
    return cur.lastrowid


def cua_phieu(cur, ma_phieu):
    cur.execute("""SELECT log_id, ten_dang_nhap, vai_tro, buoc_quy_trinh, hanh_dong, trang_thai_truoc, trang_thai_sau, thoi_gian, ghi_chu
                   FROM AUDIT_LOGS WHERE ma_phieu=%s ORDER BY log_id DESC""", (ma_phieu,))
    return cur.fetchall()


def them_ho_so(cur, ma_phieu, dinh_dang, ten_file, nguoi, luu_tep):
    """Cấp mã hồ sơ, ghi bản ghi và lưu tệp vào kho; chỉ commit khi tệp đã lưu được."""
    cur.execute("SELECT GET_LOCK('qldiem_ma_ho_so', 10)")   # cấp mã hồ sơ lần lượt
    try:
        cur.execute("SELECT COALESCE(MAX(CAST(SUBSTRING(ma_ho_so, 9) AS UNSIGNED)), 0) + 1 AS so FROM LUU_TRU_HO_SO")
        ma = f"HS-BM03-{int(cur.fetchone()['so']):03d}"
        cur.execute("""INSERT INTO LUU_TRU_HO_SO (ma_ho_so, ma_phieu, dinh_dang, ten_file, nguoi_xuat, vai_tro_xuat, thoi_han_luu_nam)
                       VALUES (%s,%s,%s,%s,%s,%s,10)""", (ma, ma_phieu, dinh_dang, ten_file, nguoi["ten_dang_nhap"], nguoi["vai_tro"]))
        luu_tep(ma)
        cur.connection.commit()
    finally:
        cur.execute("SELECT RELEASE_LOCK('qldiem_ma_ho_so')")
    return ma


def ho_so_cua_phieu(cur, ma_phieu):
    cur.execute("""SELECT ma_ho_so, dinh_dang, ten_file, nguoi_xuat, vai_tro_xuat, ngay_xuat, thoi_han_luu_nam
                   FROM LUU_TRU_HO_SO WHERE ma_phieu=%s ORDER BY ngay_xuat DESC, ma_ho_so DESC""", (ma_phieu,))
    return cur.fetchall()


def tim_ho_so(cur, ma_ho_so):
    cur.execute("SELECT * FROM LUU_TRU_HO_SO WHERE ma_ho_so=%s", (ma_ho_so,))
    return cur.fetchone()