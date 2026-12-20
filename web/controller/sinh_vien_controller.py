"""Phòng ĐT&NCKH quản lý sinh viên: chức năng hỗ trợ thêm vào web, nằm ngoài 7 bước của quy trình."""
import datetime as dt
import re

from flask import Blueprint, g, request

from controller.chung import than_yeu_cau, thanh_cong, yeu_cau
from dao import sinh_vien_dao
from nghiep_vu import may_trang_thai as tt
from nghiep_vu.loi import LoiNghiepVu, loi_400, loi_404

bp = Blueprint("sinh_vien", __name__, url_prefix="/api/v1/sinh-vien")

TRANG_THAI = ("Đang học", "Tạm hoãn", "Thôi học")
TU_CHOI = "Truy cập bị từ chối! Chỉ Phòng ĐT&NCKH mới được quản lý sinh viên."


def _chu(d, khoa, nhan, toi_da):
    v = d.get(khoa)
    v = " ".join(v.split()) if isinstance(v, str) else ""
    if not v or len(v) > toi_da or not v.isprintable():
        raise loi_400("ERR_DU_LIEU", f"{nhan} không được để trống và dài tối đa {toi_da} ký tự.")
    return v


def _ngay_sinh(d):
    try:
        ngay = dt.date.fromisoformat(d.get("ngay_sinh"))
    except (TypeError, ValueError):
        raise loi_400("ERR_NGAY_SINH", "Ngày sinh không hợp lệ.")
    if not 1940 <= ngay.year <= dt.date.today().year - 14:
        raise loi_400("ERR_NGAY_SINH", "Ngày sinh không hợp lệ: sinh viên phải từ 14 tuổi trở lên, sinh từ năm 1940.")
    return ngay


def _ho_ten(d):
    return _chu(d, "ho_dem", "Họ đệm", 70), _chu(d, "ten_sv", "Tên", 30), _ngay_sinh(d)


@bp.get("")
@yeu_cau(tt.PDT, tu_choi=TU_CHOI)
def danh_sach():
    lop = sinh_vien_dao.danh_sach_lop(g.cur)
    ma_lop = request.args.get("ma_lop") or (lop[0]["ma_lop"] if lop else "")
    return thanh_cong("Danh sách sinh viên của lớp.", lop=lop, ma_lop=ma_lop, sinh_vien=sinh_vien_dao.cua_lop(g.cur, ma_lop))


@bp.post("")
@yeu_cau(tt.PDT, tu_choi=TU_CHOI)
def them():
    d = than_yeu_cau()
    ma_sv = d.get("ma_sv").strip() if isinstance(d.get("ma_sv"), str) else ""
    if not re.fullmatch(r"[A-Za-z0-9]{1,20}", ma_sv):
        raise loi_400("ERR_MA_SV", "Mã sinh viên chỉ gồm chữ không dấu và số, tối đa 20 ký tự.")
    ho_dem, ten_sv, ngay_sinh = _ho_ten(d)
    ma_lop = d.get("ma_lop")
    if not isinstance(ma_lop, str) or not sinh_vien_dao.co_lop(g.cur, ma_lop):
        raise loi_404("Không tìm thấy lớp học.")
    cu = sinh_vien_dao.tim(g.cur, ma_sv)
    if cu:
        raise LoiNghiepVu(409, "ERR_TRUNG_MA_SV", f"Mã sinh viên {cu['ma_sv']} đã có ở lớp {cu['ma_lop']}.")
    sinh_vien_dao.them(g.cur, ma_sv, ho_dem, ten_sv, ngay_sinh, ma_lop)
    return thanh_cong(f"Đã thêm sinh viên {ho_dem} {ten_sv} ({ma_sv}) vào lớp {ma_lop}.", ma_sv=ma_sv)


@bp.put("/<ma_sv>")
@yeu_cau(tt.PDT, tu_choi=TU_CHOI)
def sua(ma_sv):
    d = than_yeu_cau()
    ho_dem, ten_sv, ngay_sinh = _ho_ten(d)
    trang_thai = d.get("trang_thai_hoc_tap")
    if trang_thai not in TRANG_THAI:
        raise loi_400("ERR_DU_LIEU", "Trạng thái học tập không hợp lệ.")
    if not sinh_vien_dao.tim(g.cur, ma_sv):
        raise loi_404(f"Không tìm thấy sinh viên {ma_sv}.")
    sinh_vien_dao.sua(g.cur, ma_sv, ho_dem, ten_sv, ngay_sinh, trang_thai)
    return thanh_cong(f"Đã cập nhật sinh viên {ho_dem} {ten_sv} ({ma_sv}).", ma_sv=ma_sv)
