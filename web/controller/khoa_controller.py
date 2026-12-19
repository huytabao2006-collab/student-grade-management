"""Khoa chuyên môn: Bước 5, ký duyệt hoặc trả lại phiếu."""
import datetime as dt

from flask import Blueprint, g

from controller.chung import can_trang_thai, lay_ma_phieu, tai_phieu, than_yeu_cau, thanh_cong, yeu_cau
from dao import diem_dao, nhat_ky_dao, phieu_dao
from nghiep_vu import may_trang_thai as tt
from nghiep_vu.loi import loi_400

bp = Blueprint("khoa", __name__, url_prefix="/api/v1/khoa-chuyen-mon")


@bp.put("/phe-duyet")
@yeu_cau(tt.KHOA)
def phe_duyet():
    d = than_yeu_cau()
    p = tai_phieu(lay_ma_phieu(d), de_sua=True)
    if not isinstance(d.get("xac_nhan"), bool):
        raise loi_400("ERR_DU_LIEU", "Trường xac_nhan phải là true (ký duyệt) hoặc false (trả lại).")
    y_kien = str(d.get("y_kien_khoa_duyet") or "").strip()[:2000]
    can_trang_thai(p, tt.DA_GHEP)
    if not (p["da_tong_hop_mon"] and p["da_xac_nhan_gvg"]):
        raise loi_400("ERR_CHUA_XAC_NHAN_GVG", "Phiếu chưa được Nhà giáo giảng dạy tổng hợp và ký xác nhận.")

    if d["xac_nhan"]:
        nay = dt.date.today()
        phieu_dao.cap_nhat(g.cur, p["ma_phieu"], trang_thai=tt.KHOA_DUYET, ma_khoa_duyet=g.nguoi["ma"], ngay_khoa_duyet=nay,
                           y_kien_khoa_duyet=y_kien or "Đồng ý phê duyệt.")
        nhat_ky_dao.ghi(g.cur, p["ma_phieu"], g.nguoi, tt.BUOC[5], "Ký duyệt phiếu kết quả học tập", tt.DA_GHEP, tt.KHOA_DUYET, y_kien or None)
        return thanh_cong("Khoa chuyên môn đã ký duyệt điểm Môn học thành công.", ma_phieu=p["ma_phieu"],
                          ma_khoa_duyet=g.nguoi["ma"], trang_thai=tt.KHOA_DUYET, ngay_khoa_duyet=nay)

    if not y_kien:
        raise loi_400("ERR_EMPTY_REJECT_REASON", "Vui lòng nhập rõ lý do trả lại phiếu để Nhà giáo giảng dạy và Nhà giáo chấm thi rà soát.")
    phieu_dao.cap_nhat(g.cur, p["ma_phieu"], trang_thai=tt.DA_XET, da_tong_hop_mon=False, da_xac_nhan_gvg=False,
                       ngay_gvg_xac_nhan=None, y_kien_khoa_duyet=y_kien)
    diem_dao.xoa_tong_ket(g.cur, p["ma_phieu"])
    nhat_ky_dao.ghi(g.cur, p["ma_phieu"], g.nguoi, tt.BUOC[5], "Trả lại phiếu yêu cầu rà soát", tt.DA_GHEP, tt.DA_XET, y_kien)
    return thanh_cong("Khoa chuyên môn đã trả lại phiếu yêu cầu Nhà giáo giảng dạy và Nhà giáo chấm thi rà soát lại.",
                      ma_phieu=p["ma_phieu"], trang_thai=tt.DA_XET, da_tong_hop_mon=False, da_xac_nhan_gvg=False, y_kien_khoa_duyet=y_kien)
