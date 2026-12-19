"""Nhà giáo chấm thi: Bước 4, ghép điểm thi kết thúc Lần 1 / Lần 2."""
from flask import Blueprint, g

from controller.chung import can_trang_thai, lan_thi_duoc_cham, lay_ma_phieu, tai_phieu, than_yeu_cau, thanh_cong, yeu_cau
from controller.doc_dau_diem import doc_danh_sach
from dao import diem_dao, nhat_ky_dao, phieu_dao
from nghiep_vu import may_trang_thai as tt
from nghiep_vu import quy_tac_diem as qt
from nghiep_vu.loi import loi_400, loi_403

bp = Blueprint("cham_thi", __name__, url_prefix="/api/v1/nha-giao-cham-thi")
THI_LAI = "Thi lại Lần 2"


@bp.put("/ghep-diem-thi")
@yeu_cau(tt.GVCT, tu_choi="Truy cập bị từ chối! Chỉ Nhà giáo chấm thi được phân công mới có quyền ghép điểm thi kết thúc.")
def ghep_diem():
    d = than_yeu_cau()
    p = tai_phieu(lay_ma_phieu(d), de_sua=True)
    can_trang_thai(p, tt.DA_XET, tt.DA_GHEP,
                   tin="Phiếu chưa chốt danh sách dự thi hoặc đã được Khoa chuyên môn ký duyệt, không thể ghép điểm thi.")
    if p["da_tong_hop_mon"]:
        raise loi_400("ERR_SAI_TRANG_THAI", "Kết quả Môn học đã được tổng hợp, không thể sửa điểm thi.")
    cu, moi, ghi_chu = doc_danh_sach(p, d.get("danh_sach_dau_diem_thi"), (qt.THI_L1, qt.THI_L2))
    ten = {s["ma_sv"]: s["ho_va_ten"] for s in diem_dao.sinh_vien_cua_phieu(g.cur, p["ma_phieu"], p["ma_lop"])}
    kq, duoc_cham = diem_dao.ket_qua(g.cur, p["ma_phieu"]), lan_thi_duoc_cham(p)
    for khoa in sorted(moi.keys() | cu.keys()):
        if moi.get(khoa) == cu.get(khoa):
            continue
        ma, loai, _ = khoa
        k = kq.get(ma)
        if khoa in moi and not (k and k["dieu_kien_du_thi"]):
            ly_do = f"(TBC = {k['diem_tbc_kt']} < 5.0)" if k else "(chưa được xét điều kiện thi)"
            raise loi_400("ERR_CAM_THI", f"Từ chối ghép điểm! Sinh viên {ma} ({ten[ma]}) không đủ điều kiện dự thi {ly_do}.")
        if int(loai[-1]) not in duoc_cham:
            raise loi_403(f"Truy cập bị từ chối! Bạn không được phân công chấm thi Lần {loai[-1]}.")
    for ma, loai, _ in moi:
        if loai == qt.THI_L2 and (ma, qt.THI_L1, 1) not in moi:
            raise loi_400("ERR_THIEU_LAN_1", f"Sinh viên {ma} có điểm thi Lần 2 nhưng chưa có điểm thi Lần 1.")
    if not moi and any(k["dieu_kien_du_thi"] for k in kq.values()):
        raise loi_400("ERR_THIEU_DIEM_THI", "Chưa có điểm thi nào để ghép.")

    diem_dao.ghi_dau_diem(g.cur, p["ma_phieu"], g.nguoi["ma"], cu, moi)
    for ma, k in kq.items():
        if not k["dieu_kien_du_thi"]:
            continue   # giữ ghi chú "Cấm thi"
        cu_gc, co_l2 = k["ghi_chu"] or "", (ma, qt.THI_L2, 1) in moi
        gc = ghi_chu.get(ma, cu_gc)
        if co_l2 and not gc:
            gc = THI_LAI
        elif gc == THI_LAI and not co_l2:
            gc = ""
        if gc != cu_gc:
            diem_dao.ghi_chu(g.cur, p["ma_phieu"], ma, gc or None)
    phieu_dao.cap_nhat(g.cur, p["ma_phieu"], trang_thai=tt.DA_GHEP)
    so_sv = len({k[0] for k in moi})
    nhat_ky_dao.ghi(g.cur, p["ma_phieu"], g.nguoi, tt.BUOC[4], "Ghép điểm thi kết thúc", p["trang_thai"], tt.DA_GHEP,
                    f"{so_sv} sinh viên, {len(moi)} đầu điểm thi")
    return thanh_cong("Nhà giáo chấm thi ghép điểm thi kết thúc Môn học thành công.", ma_phieu=p["ma_phieu"],
                      so_sv_da_ghep=so_sv, so_dau_diem=len(moi), trang_thai=tt.DA_GHEP)
