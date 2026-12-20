"""Danh mục lớp và SINH_VIEN. Không có lệnh xóa: sinh viên nghỉ thì đổi trạng thái học tập."""


def danh_sach_lop(cur):
    cur.execute("""SELECT l.ma_lop, l.ten_lop, l.nien_khoa, k.ten_khoa,
                          (SELECT COUNT(*) FROM SINH_VIEN s WHERE s.ma_lop=l.ma_lop AND s.trang_thai_hoc_tap='Đang học') AS dang_hoc
                   FROM LOP_HOC l JOIN KHOA_CHUYEN_MON k ON k.ma_khoa=l.ma_khoa ORDER BY l.ma_lop""")
    return cur.fetchall()


def cua_lop(cur, ma_lop):
    cur.execute("SELECT ma_sv, ho_dem, ten_sv, ngay_sinh, trang_thai_hoc_tap, ma_lop FROM SINH_VIEN WHERE ma_lop=%s ORDER BY ma_sv", (ma_lop,))
    return cur.fetchall()


def tim(cur, ma_sv):
    cur.execute("SELECT ma_sv, ma_lop FROM SINH_VIEN WHERE ma_sv=%s", (ma_sv,))
    return cur.fetchone()


def co_lop(cur, ma_lop):
    cur.execute("SELECT ma_lop FROM LOP_HOC WHERE ma_lop=%s", (ma_lop,))
    return cur.fetchone() is not None


def them(cur, ma_sv, ho_dem, ten_sv, ngay_sinh, ma_lop):
    cur.execute("INSERT INTO SINH_VIEN (ma_sv, ho_dem, ten_sv, ngay_sinh, ma_lop) VALUES (%s,%s,%s,%s,%s)",
                (ma_sv, ho_dem, ten_sv, ngay_sinh, ma_lop))
    cur.execute("UPDATE LOP_HOC SET si_so=(SELECT COUNT(*) FROM SINH_VIEN WHERE ma_lop=%s) WHERE ma_lop=%s", (ma_lop, ma_lop))


def sua(cur, ma_sv, ho_dem, ten_sv, ngay_sinh, trang_thai):
    cur.execute("UPDATE SINH_VIEN SET ho_dem=%s, ten_sv=%s, ngay_sinh=%s, trang_thai_hoc_tap=%s WHERE ma_sv=%s",
                (ho_dem, ten_sv, ngay_sinh, trang_thai, ma_sv))
