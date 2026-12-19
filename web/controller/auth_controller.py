"""Đăng nhập bằng bảng TAI_KHOAN, cấp JWT."""
import threading
import time

import bcrypt
from flask import Blueprint, g

from controller.chung import cap_token, than_yeu_cau, thanh_cong, yeu_cau
from dao import ket_noi, tai_khoan_dao
from nghiep_vu.loi import LoiNghiepVu, loi_400

bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")

SO_LAN_SAI_TOI_DA, THOI_GIAN_KHOA = 5, 300
BAM_GIA = bcrypt.hashpw(b"khong-co-tai-khoan", bcrypt.gensalt(10))   # thời gian trả lời như nhau khi sai tên đăng nhập
_lan_sai, _khoa = {}, threading.Lock()


def _dang_bi_khoa(ten):
    """Nhập sai 5 lần thì tạm khóa 5 phút kể từ lần sai cuối."""
    nay = time.monotonic()
    with _khoa:
        for k in [k for k, (_, luc) in _lan_sai.items() if nay - luc >= THOI_GIAN_KHOA]:
            _lan_sai.pop(k)
        return _lan_sai.get(ten, (0, 0))[0] >= SO_LAN_SAI_TOI_DA


def _ghi_lan_sai(ten):
    with _khoa:
        _lan_sai[ten] = (_lan_sai.get(ten, (0, 0))[0] + 1, time.monotonic())


@bp.post("/doi-mat-khau")
@yeu_cau()
def doi_mat_khau():
    d, ten = than_yeu_cau(), g.nguoi["ten_dang_nhap"]
    cu, moi = d.get("mat_khau_cu"), d.get("mat_khau_moi")
    if not isinstance(cu, str) or not isinstance(moi, str):
        raise loi_400("ERR_DU_LIEU", "Vui lòng nhập mật khẩu hiện tại và mật khẩu mới.")
    if _dang_bi_khoa(ten.lower()):
        raise LoiNghiepVu(429, "ERR_TAM_KHOA", "Bạn đã nhập sai quá 5 lần. Vui lòng thử lại sau 5 phút.")
    if not bcrypt.checkpw(cu.encode()[:72], tai_khoan_dao.tim(g.cur, ten)["mat_khau_bam"].encode()):
        _ghi_lan_sai(ten.lower())
        raise loi_400("ERR_SAI_MAT_KHAU", "Mật khẩu hiện tại không đúng.")
    if len(moi) < 8 or len(moi.encode()) > 72 or not any(c.isalpha() for c in moi) or not any(c.isdigit() for c in moi):
        raise loi_400("ERR_MAT_KHAU_YEU", "Mật khẩu mới phải có từ 8 ký tự (tối đa 72 byte), gồm cả chữ và số.")
    if moi == cu:
        raise loi_400("ERR_MAT_KHAU_TRUNG", "Mật khẩu mới phải khác mật khẩu hiện tại.")
    tai_khoan_dao.doi_mat_khau(g.cur, ten, bcrypt.hashpw(moi.encode(), bcrypt.gensalt(10)).decode())
    return thanh_cong("Đổi mật khẩu thành công.", token=cap_token(tai_khoan_dao.tim(g.cur, ten)))


@bp.post("/login")
def dang_nhap():
    d = than_yeu_cau()
    ten, mk = d.get("ten_dang_nhap"), d.get("mat_khau")
    if not isinstance(ten, str) or not isinstance(mk, str) or not ten.strip() or not mk or len(ten) > 50:
        raise loi_400("ERR_DU_LIEU", "Vui lòng nhập tên đăng nhập và mật khẩu.")
    ten = ten.strip().lower()
    if _dang_bi_khoa(ten):
        raise LoiNghiepVu(429, "ERR_TAM_KHOA", "Bạn đã nhập sai quá 5 lần. Vui lòng thử lại sau 5 phút.")
    with ket_noi.giao_dich() as cur:
        tk = tai_khoan_dao.tim(cur, ten)
        dung = bcrypt.checkpw(mk.encode()[:72], tk["mat_khau_bam"].encode() if tk else BAM_GIA)
        if not (tk and dung and tk["trang_thai"]):
            _ghi_lan_sai(ten)
            raise LoiNghiepVu(401, "ERR_SAI_DANG_NHAP", "Tên đăng nhập hoặc mật khẩu không đúng.")
        hs = tai_khoan_dao.ho_so_tac_nhan(cur, tk["ten_dang_nhap"])
    with _khoa:
        _lan_sai.pop(ten, None)
    return thanh_cong("Đăng nhập thành công.", token=cap_token(tk), user={
        "ten_dang_nhap": tk["ten_dang_nhap"], "ma_dinh_danh": hs["ma"], "ho_va_ten": hs["ten"],
        "vai_tro": tk["vai_tro"], "don_vi": hs["don_vi"]})
