"""Công cụ vận hành: python cong_cu.py <cai-dat | chay | dung | nap-lai | sao-luu | phuc-hoi TỆP>"""
import datetime as dt
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

import cau_hinh as ch
from dao.ket_noi import mo_ket_noi

LUOC_DO = Path(__file__).parent / "csdl" / "luoc_do.sql"
SAO_LUU = ch.GOC / "sao_luu"
AN_CUA_SO = subprocess.CREATE_NO_WINDOW

# Tài khoản ứng dụng chỉ có đúng quyền cần dùng: nhật ký và hồ sơ lưu trữ chỉ được thêm, không sửa, không xóa
QUYEN = {"PHIEU_KET_QUA_HOC_TAP": "INSERT, UPDATE", "KET_QUA_HOC_TAP": "INSERT, UPDATE", "DAU_DIEM": "INSERT, UPDATE, DELETE",
         "AUDIT_LOGS": "INSERT", "LUU_TRU_HO_SO": "INSERT", "TAI_KHOAN": "UPDATE (mat_khau_bam)",
         "SINH_VIEN": "INSERT, UPDATE (ho_dem, ten_sv, ngay_sinh, trang_thai_hoc_tap)", "LOP_HOC": "UPDATE (si_so)"}


def cong_mo(cong):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", cong)) == 0


def ket_noi_quan_tri(database=None):
    return mo_ket_noi("root", ch.doc()["mat_khau_root"], database, autocommit=True)


def bat_mysql():
    if cong_mo(ch.CONG_MYSQL):
        return
    subprocess.Popen([str(ch.MYSQL_BIN / "mysqld.exe"), "--no-defaults", f"--basedir={ch.MYSQL_BIN.parent}", f"--datadir={ch.MYSQL_DATA}",
                      f"--port={ch.CONG_MYSQL}", "--bind-address=127.0.0.1", "--mysqlx=OFF", "--skip-log-bin", "--no-monitor",
                      f"--log-error={ch.GOC / 'mysql.log'}", "--character-set-server=utf8mb4", "--collation-server=utf8mb4_unicode_ci"],
                     cwd=ch.GOC,   # MySQL không chạy được từ thư mục có dấu tiếng Việt
                     creationflags=AN_CUA_SO | subprocess.CREATE_NEW_PROCESS_GROUP, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(120):
        if cong_mo(ch.CONG_MYSQL):
            return
        time.sleep(0.5)
    raise SystemExit(f"MySQL không khởi động được. Xem {ch.GOC / 'mysql.log'}")


def tat_mysql():
    if cong_mo(ch.CONG_MYSQL):
        kn = ket_noi_quan_tri()
        kn.cursor().execute("SHUTDOWN")


def tao_csdl(ten):
    """Tạo mới hoàn toàn CSDL: lược đồ 16 bảng, view, trigger, dữ liệu mẫu và quyền của tài khoản ứng dụng."""
    from csdl import du_lieu_mau
    kn = ket_noi_quan_tri()
    with kn.cursor() as cur:
        cur.execute(f"DROP DATABASE IF EXISTS {ten}")
        cur.execute(f"CREATE DATABASE {ten} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        kn.select_db(ten)
        sql = re.sub(r"--[^\n]*", "", LUOC_DO.read_text(encoding="utf-8"))
        for lenh in filter(str.strip, sql.split(";")):
            cur.execute(lenh)
        cur.execute("START TRANSACTION")
        demo = ch.doc().get("mat_khau_demo") if ten == ch.CSDL_CHINH else None   # đã chia sẻ link thì giữ mật khẩu demo
        du_lieu_mau.nap(cur, demo or du_lieu_mau.MAT_KHAU_MAU)
        cur.execute("COMMIT")
        cap_quyen(cur, ten)
    kn.close()


def cap_quyen(cur, ten):
    nguoi = f"'{ch.TAI_KHOAN_UNG_DUNG}'@'localhost'"
    cur.execute(f"GRANT SELECT ON {ten}.* TO {nguoi}")
    for bang, quyen in QUYEN.items():
        cur.execute(f"GRANT {quyen} ON {ten}.{bang} TO {nguoi}")


def cai_dat():
    ch.GOC.mkdir(parents=True, exist_ok=True)
    if not (ch.MYSQL_DATA / "mysql.ibd").exists():
        print("Khởi tạo MySQL...")
        subprocess.run([str(ch.MYSQL_BIN / "mysqld.exe"), "--no-defaults", "--initialize-insecure", f"--basedir={ch.MYSQL_BIN.parent}",
                        f"--datadir={ch.MYSQL_DATA}"], check=True, creationflags=AN_CUA_SO)
    if not ch.TEP_CAU_HINH.exists():
        bi_mat = {k: secrets.token_urlsafe(32) for k in ("mat_khau_root", "mat_khau_app", "khoa_jwt")}
        bat_mysql()
        kn = mo_ket_noi_lan_dau()
        with kn.cursor() as cur:
            cur.execute(f"CREATE USER IF NOT EXISTS '{ch.TAI_KHOAN_UNG_DUNG}'@'localhost' IDENTIFIED BY %s", (bi_mat["mat_khau_app"],))
            cur.execute(f"ALTER USER '{ch.TAI_KHOAN_UNG_DUNG}'@'localhost' IDENTIFIED BY %s", (bi_mat["mat_khau_app"],))
            cur.execute("ALTER USER 'root'@'localhost' IDENTIFIED BY %s", (bi_mat["mat_khau_root"],))
        kn.close()
        ch.TEP_CAU_HINH.write_text(json.dumps(bi_mat, indent=2), encoding="utf-8")
    bat_mysql()
    with ket_noi_quan_tri().cursor() as cur:
        cur.execute("SHOW DATABASES LIKE %s", (ch.CSDL_CHINH,))
        co_roi = cur.fetchone()
    if not co_roi:
        print("Tạo CSDL và nạp dữ liệu mẫu...")
        tao_csdl(ch.CSDL_CHINH)
    print("Cài đặt xong. Chạy web bằng chay_web.bat")


def mo_ket_noi_lan_dau():
    import pymysql
    return pymysql.connect(host="127.0.0.1", port=ch.CONG_MYSQL, user="root", password="", charset="utf8mb4", autocommit=True)


def sao_luu(ten=ch.CSDL_CHINH):
    SAO_LUU.mkdir(exist_ok=True)
    tep = SAO_LUU / f"{ten}_{dt.datetime.now():%Y%m%d_%H%M%S_%f}.sql"
    tam = tep.with_suffix(".tam")
    subprocess.run([str(ch.MYSQL_BIN / "mysqldump.exe"), "--no-defaults", "-uroot", "-h127.0.0.1", f"-P{ch.CONG_MYSQL}", "--single-transaction",
                    "--triggers", "--default-character-set=utf8mb4", f"--result-file={tam}", ten],
                   check=True, env={**os.environ, "MYSQL_PWD": ch.doc()["mat_khau_root"]}, creationflags=AN_CUA_SO)
    kho = ch.KHO_HO_SO / ten
    if kho.exists():   # tệp BM/03 đã lưu đi cùng bản sao lưu, cùng tên, đuôi .zip
        shutil.make_archive(str(tep.with_suffix("")), "zip", kho)
    tam.replace(tep)
    return tep


def cat_kho(ten):
    """Mã hồ sơ đếm lại theo CSDL, nên trước khi thay CSDL phải cất kho tệp cũ để không bị ghi đè."""
    kho = ch.KHO_HO_SO / ten
    if kho.exists():
        kho.rename(ch.KHO_HO_SO / f"{ten}_cu_{dt.datetime.now():%Y%m%d_%H%M%S_%f}")


def nap_lai(ten=ch.CSDL_CHINH):
    tep = sao_luu(ten)
    cat_kho(ten)
    tao_csdl(ten)
    return tep


def phuc_hoi(tep, ten=ch.CSDL_CHINH):
    """Phục hồi từ bản sao lưu. Bản hiện tại được sao lưu trước khi ghi đè."""
    tep = Path(tep).resolve(strict=True)
    kn = ket_noi_quan_tri()
    with kn.cursor() as cur:
        cur.execute("SHOW DATABASES LIKE %s", (ten,))
        if cur.fetchone():
            print("Đã sao lưu bản hiện tại:", sao_luu(ten))
        cur.execute(f"DROP DATABASE IF EXISTS {ten}")
        cur.execute(f"CREATE DATABASE {ten} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        with tep.open("rb") as f:
            subprocess.run([str(ch.MYSQL_BIN / "mysql.exe"), "--no-defaults", "-uroot", "-h127.0.0.1", f"-P{ch.CONG_MYSQL}",
                            "--default-character-set=utf8mb4", ten], stdin=f, check=True,
                           env={**os.environ, "MYSQL_PWD": ch.doc()["mat_khau_root"]}, creationflags=AN_CUA_SO)
        cap_quyen(cur, ten)
    kn.close()
    goi = tep.with_suffix(".zip")
    if goi.exists():
        cat_kho(ten)
        shutil.unpack_archive(goi, ch.KHO_HO_SO / ten)
    else:
        print("Bản sao lưu này không kèm tệp hồ sơ, kho hồ sơ được giữ nguyên.")


def _sao_luu_dinh_ky():
    """SR-03: mỗi 24 giờ sao lưu một lần khi hệ thống đang chạy."""
    while True:
        cu = sorted(SAO_LUU.glob(f"{ch.CSDL_CHINH}_*.sql"), key=lambda t: t.stat().st_mtime)
        if not cu or time.time() - cu[-1].stat().st_mtime > 86400:
            try:
                sao_luu()
            except Exception as e:
                print("Sao lưu định kỳ không thành công:", e)
        time.sleep(3600)


def chay():
    import runpy
    ch.doc()
    if cong_mo(ch.CONG_WEB):
        print("Web đang chạy sẵn.")
        webbrowser.open(f"http://localhost:{ch.CONG_WEB}")
        return
    bat_mysql()
    with ket_noi_quan_tri().cursor() as cur:
        cap_quyen(cur, ch.CSDL_CHINH)   # máy cài từ bản cũ cũng nhận đủ quyền mới
    threading.Thread(target=_sao_luu_dinh_ky, daemon=True).start()
    if "--khong-mo-trinh-duyet" not in sys.argv:
        threading.Timer(1.5, webbrowser.open, (f"http://localhost:{ch.CONG_WEB}",)).start()
    runpy.run_path(str(Path(__file__).with_name("app.py")), run_name="__main__")


if __name__ == "__main__":
    viec = sys.argv[1] if len(sys.argv) > 1 else ""
    if viec == "cai-dat":
        cai_dat()
    elif viec == "chay":
        chay()
    elif viec == "dung":
        tat_mysql()
        print("Đã dừng MySQL.")
    elif viec == "nap-lai":
        bat_mysql()
        print("Đã sao lưu bản hiện tại:", nap_lai())
        print("Đã nạp lại dữ liệu mẫu ban đầu.")
    elif viec == "sao-luu":
        bat_mysql()
        print("Đã sao lưu:", sao_luu())
    elif viec == "phuc-hoi" and len(sys.argv) == 3:
        bat_mysql()
        phuc_hoi(sys.argv[2])
        print("Đã phục hồi dữ liệu.")
    else:
        raise SystemExit(__doc__)
