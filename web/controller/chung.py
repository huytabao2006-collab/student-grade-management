"""Phần dùng chung của tầng Controller: xác thực JWT, phân quyền RBAC, tải phiếu và kiểm tra phạm vi phân công."""
import datetime as dt
import hashlib
from functools import wraps

import jwt
from flask import g, jsonify, request

import cau_hinh
from dao import ket_noi, phieu_dao, tai_khoan_dao
from nghiep_vu import may_trang_thai as tt
from nghiep_vu.loi import LoiNghiepVu, loi_400, loi_403, loi_404, loi_khoa_so


def thanh_cong(message, **them):
    return jsonify(success=True, message=message, **them)


def than_yeu_cau():
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        raise loi_400("ERR_DU_LIEU", "Nội dung gửi lên phải là một đối tượng JSON.")
    return d


def lay_ma_phieu(d):
    ma = d.get("ma_phieu")
    if not isinstance(ma, str) or not ma.strip():
        raise loi_400("ERR_DU_LIEU", "Thiếu mã phiếu (ma_phieu).")
    return ma.strip()


def _dau_mat_khau(tk):
    """Gắn vào token để đổi mật khẩu xong thì mọi phiên đăng nhập cũ hết hiệu lực."""
    return hashlib.sha256(tk["mat_khau_bam"].encode()).hexdigest()[:16]


def cap_token(tk):
    bay_gio = dt.datetime.now(dt.timezone.utc)
    return jwt.encode({"sub": tk["ten_dang_nhap"], "mk": _dau_mat_khau(tk), "iat": bay_gio, "exp": bay_gio + dt.timedelta(hours=cau_hinh.THOI_HAN_TOKEN_GIO)},
                      cau_hinh.doc()["khoa_jwt"], algorithm="HS256")


def yeu_cau(*vai_tro, tu_choi=None, ma_tu_choi="ERR_FORBIDDEN_ROLE"):
    """Bắt buộc đăng nhập và đúng vai trò. Mở một giao dịch CSDL (g.cur) cho cả yêu cầu."""
    def boc(ham):
        @wraps(ham)
        def chay(*a, **k):
            dau = request.headers.get("Authorization", "")
            try:
                if not dau.startswith("Bearer "):
                    raise jwt.InvalidTokenError
                nd = jwt.decode(dau[7:], cau_hinh.doc()["khoa_jwt"], algorithms=["HS256"],
                                 options={"require": ["exp", "sub", "mk"]})
                ten = nd["sub"]
            except jwt.InvalidTokenError:
                raise LoiNghiepVu(401, "ERR_UNAUTHORIZED", "Bạn chưa đăng nhập hoặc phiên đăng nhập đã hết hạn.")
            with ket_noi.giao_dich() as cur:
                tk = tai_khoan_dao.tim(cur, ten)   # đọc lại mỗi lần để khóa tài khoản có hiệu lực ngay
                if not tk or not tk["trang_thai"]:
                    raise LoiNghiepVu(401, "ERR_UNAUTHORIZED", "Tài khoản không còn hiệu lực.")
                if nd["mk"] != _dau_mat_khau(tk):
                    raise LoiNghiepVu(401, "ERR_UNAUTHORIZED", "Mật khẩu đã được đổi. Vui lòng đăng nhập lại.")
                hs = tai_khoan_dao.ho_so_tac_nhan(cur, ten)
                g.cur = cur
                g.nguoi = {"ten_dang_nhap": ten, "vai_tro": tk["vai_tro"], "ma": hs["ma"], "ten": hs["ten"], "don_vi": hs["don_vi"]}
                if vai_tro and tk["vai_tro"] not in vai_tro:
                    raise loi_403(tu_choi or f"Truy cập bị từ chối! Chức năng này chỉ dành cho {', '.join(vai_tro)}.", ma_tu_choi)
                return ham(*a, **k)
        return chay
    return boc


def lan_thi_duoc_cham(phieu):
    return [c["lan_thi"] for c in phieu_dao.phan_cong_cham(g.cur, phieu["ma_phan_cong"]) if c["ma_nha_giao"] == g.nguoi["ma"]]


def trong_pham_vi(phieu):
    vt, ma = g.nguoi["vai_tro"], g.nguoi["ma"]
    if vt == tt.GVG:
        return phieu["ma_gvg"] == ma
    if vt == tt.GVCT:
        return bool(lan_thi_duoc_cham(phieu))
    if vt == tt.KHOA:
        return phieu["ma_khoa"] == ma
    return vt == tt.PDT


def tai_phieu(ma_phieu, de_sua=False):
    """Tải phiếu, kiểm tra tồn tại (404), đúng phân công (403) và chưa khóa sổ nếu định sửa (409)."""
    p = phieu_dao.tim(g.cur, ma_phieu, khoa_dong=de_sua)
    if not p:
        raise loi_404(f"Không tìm thấy phiếu điểm {ma_phieu}.")
    if not trong_pham_vi(p):
        raise loi_403(f"Truy cập bị từ chối! Phiếu {ma_phieu} không thuộc phạm vi phân công của bạn.")
    if de_sua and p["is_locked"]:
        raise loi_khoa_so(ma_phieu)
    return p


def can_trang_thai(p, *cho_phep, ma="ERR_SAI_TRANG_THAI", tin=None):
    if p["trang_thai"] not in cho_phep:
        raise loi_400(ma, tin or f"Phiếu {p['ma_phieu']} đang ở trạng thái {p['trang_thai']}, không thực hiện được thao tác này.")
