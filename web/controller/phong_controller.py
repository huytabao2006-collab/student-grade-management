"""Phòng ĐT&NCKH: Bước 7, tổng hợp điểm và khóa sổ vĩnh viễn."""
import datetime as dt

from flask import Blueprint, g

from controller.chung import can_trang_thai, lay_ma_phieu, tai_phieu, than_yeu_cau, thanh_cong, yeu_cau
from dao import nhat_ky_dao, phieu_dao
from nghiep_vu import may_trang_thai as tt
from nghiep_vu.loi import loi_400

bp = Blueprint("phong", __name__, url_prefix="/api/v1/phong-dtnckh")


@bp.post("/tong-hop-diem-len-phan-mem")
@yeu_cau(tt.PDT, tu_choi="Truy cập bị từ chối! Chỉ Phòng ĐT&NCKH mới có quyền tổng hợp điểm và khóa sổ vĩnh viễn.")
def khoa_so():
    d = than_yeu_cau()
    p = tai_phieu(lay_ma_phieu(d), de_sua=True)
    can_trang_thai(p, tt.DA_GUI, ma="ERR_CHUA_BAN_GIAO_B6",
                   tin="Phiếu điểm chưa được Nhà giáo giảng dạy xác nhận bàn giao ở Bước 6 (Da_gui_Phong_DTNCKH).")
    if d.get("xac_nhan_khoa_so") is not True:
        raise loi_400("ERR_CHUA_XAC_NHAN", "Cần xác nhận khóa sổ (xac_nhan_khoa_so = true).")
    nay = dt.date.today()
    phieu_dao.cap_nhat(g.cur, p["ma_phieu"], trang_thai=tt.DA_TONG_HOP, ma_chuyen_vien_tong_hop=g.nguoi["ma"],
                       ngay_tong_hop=nay, is_locked=True)
    log = nhat_ky_dao.ghi(g.cur, p["ma_phieu"], g.nguoi, tt.BUOC[7], "Đối soát, tổng hợp điểm và khóa sổ vĩnh viễn", tt.DA_GUI, tt.DA_TONG_HOP)
    return thanh_cong("Phòng ĐT&NCKH đã đối soát, tổng hợp điểm và khóa sổ vĩnh viễn thành công.", ma_phieu=p["ma_phieu"],
                      ma_chuyen_vien_tong_hop=g.nguoi["ma"], trang_thai=tt.DA_TONG_HOP, ngay_tong_hop=nay,
                      is_locked=True, read_only=True, audit_log_id=log)
