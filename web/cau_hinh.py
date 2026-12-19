"""Cấu hình: mọi mật khẩu và khóa bí mật nằm ngoài mã nguồn, trong %LOCALAPPDATA%/QLDiem/cau_hinh.json."""
import json
import os
from pathlib import Path

GOC = Path(os.environ.get("QLD_THU_MUC") or Path(os.environ["LOCALAPPDATA"]) / "QLDiem")
TEP_CAU_HINH = GOC / "cau_hinh.json"
KHO_HO_SO = GOC / "kho_ho_so"
MYSQL_BIN = GOC / "mysql" / "bin"
MYSQL_DATA = GOC / "du_lieu_mysql"

CONG_MYSQL = 3307
CONG_WEB = 8000
CSDL_CHINH = "quan_ly_diem_cdcn"
CSDL_KIEM_THU = "quan_ly_diem_kiem_thu"
TAI_KHOAN_UNG_DUNG = "qldiem_app"
THOI_HAN_TOKEN_GIO = 4


def doc():
    if not TEP_CAU_HINH.exists():
        raise SystemExit("Chưa cài đặt. Hãy chạy cai_dat.bat trước.")
    return json.loads(TEP_CAU_HINH.read_text(encoding="utf-8"))


def ten_csdl():
    return os.environ.get("QLD_CSDL", CSDL_CHINH)