"""Kết nối MySQL. Mỗi yêu cầu HTTP là một giao dịch: thành công thì commit, có lỗi thì rollback toàn bộ."""
from contextlib import contextmanager

import pymysql
from pymysql.cursors import DictCursor

import cau_hinh


def mo_ket_noi(user=None, password=None, database=None, autocommit=False):
    ch = cau_hinh.doc()
    return pymysql.connect(
        host="127.0.0.1", port=cau_hinh.CONG_MYSQL, charset="utf8mb4", cursorclass=DictCursor,
        user=user or cau_hinh.TAI_KHOAN_UNG_DUNG, password=ch["mat_khau_app"] if password is None else password,
        database=database, autocommit=autocommit, connect_timeout=5,
        # đọc được dữ liệu mới nhất sau khi chờ khóa dòng của người khác
        init_command="SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED")


@contextmanager
def giao_dich():
    kn = mo_ket_noi(database=cau_hinh.ten_csdl())
    try:
        with kn.cursor() as cur:
            yield cur
        kn.commit()
    except BaseException:
        kn.rollback()
        raise
    finally:
        kn.close()