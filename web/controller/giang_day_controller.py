"""Nhà giáo giảng dạy: Bước 1, 2, 4 (tổng hợp), 5 (ký xác nhận), 6 (bàn giao)."""
import datetime as dt

from flask import Blueprint, g

from controller.chung import can_trang_thai, lay_ma_phieu, tai_phieu, than_yeu_cau, thanh_cong, yeu_cau
from controller.doc_dau_diem import doc_danh_sach
from dao import diem_dao, nhat_ky_dao, phieu_dao
from nghiep_vu import may_trang_thai as tt
from nghiep_vu import quy_tac_diem as qt
from nghiep_vu.loi import loi_400, loi_403, loi_404

bp = Blueprint("giang_day", __name__, url_prefix="/api/v1/nha-giao-giang-day")


@bp.post("/lap-phieu")
@yeu_cau(tt.GVG)
def lap_phieu():
    """Bước 1: mở phiếu cho một phân công giảng dạy ("Vào điểm quá trình")."""
    ma_pc = than_yeu_cau().get("ma_phan_cong")
    p = phieu_dao.tim_phan_cong(g.cur, ma_pc) if isinstance(ma_pc, str) else None
    if not p:
        raise loi_404("Không tìm thấy phân công giảng dạy.")
    if p["ma_gvg"] != g.nguoi["ma"]:
        raise loi_403("Truy cập bị từ chối! Bạn không được phân công giảng dạy Lớp/Môn học này.")
    if p["ma_phieu"]:
        return thanh_cong("Phiếu đã có sẵn.", ma_phieu=p["ma_phieu"])
    ma_phieu = ("PKQ-" + ma_pc.removeprefix("PC-"))[:30]
    phieu_dao.tao(g.cur, ma_phieu, ma_pc, p["hinh_thuc"])
    nhat_ky_dao.ghi(g.cur, ma_phieu, g.nguoi, tt.BUOC[1], "Lập phiếu kết quả học tập", None, tt.KHOI_TAO)
    return thanh_cong("Đã lập phiếu kết quả học tập.", ma_phieu=ma_phieu)


@bp.put("/diem-thuong-xuyen-dinh-ky")
@yeu_cau(tt.GVG)
def nhap_diem():
    d = than_yeu_cau()
    p = tai_phieu(lay_ma_phieu(d), de_sua=True)
    can_trang_thai(p, tt.KHOI_TAO, ma="ERR_PHIEU_DA_NOP", tin="Phiếu điểm đã được nộp/khóa sổ, không thể chỉnh sửa.")
    cu, moi, _ = doc_danh_sach(p, d.get("danh_sach_dau_diem"), (qt.TX, qt.DK))
    doi = diem_dao.ghi_dau_diem(g.cur, p["ma_phieu"], g.nguoi["ma"], cu, moi)
    if doi:
        nhat_ky_dao.ghi(g.cur, p["ma_phieu"], g.nguoi, tt.BUOC[1], "Lưu điểm thường xuyên, định kỳ",
                        tt.KHOI_TAO, tt.KHOI_TAO, f"{doi} đầu điểm thay đổi")
    return thanh_cong("Cập nhật điểm kiểm tra thường xuyên và định kỳ thành công.", ma_phieu=p["ma_phieu"],
                      so_sv=len({k[0] for k in moi}), so_dau_diem=len(moi), so_thay_doi=doi)


@bp.post("/xet-dieu-kien-thi")
@yeu_cau(tt.GVG)
def xet_dieu_kien():
    """Bước 2. Gửi "chi_xem_truoc": true để chỉ tính và xem trước, chưa chốt danh sách."""
    d = than_yeu_cau()
    p = tai_phieu(lay_ma_phieu(d), de_sua=True)
    can_trang_thai(p, tt.KHOI_TAO, tin="Danh sách dự thi của phiếu này đã được chốt.")
    dd, ds, thieu = diem_dao.dau_diem(g.cur, p["ma_phieu"]), [], []
    for sv in diem_dao.sinh_vien_cua_phieu(g.cur, p["ma_phieu"], p["ma_lop"]):
        tx, dk = ([v for (ma, loai, _), v in dd.items() if ma == sv["ma_sv"] and loai == l] for l in (qt.TX, qt.DK))
        tbc = qt.tinh_tbc(tx, dk)
        if tbc is None:
            thieu.append(sv["ma_sv"])
        else:
            ds.append({**sv, "tbc": tbc, "dat": qt.du_dieu_kien(tbc)})
    if thieu:
        raise loi_400("ERR_THIEU_DIEM", f"Chưa thể xét thi! Còn {len(thieu)} sinh viên chưa có đủ điểm TX hoặc ĐK.", danh_sach_thieu=thieu)
    if not ds:
        raise loi_400("ERR_LOP_TRONG", "Lớp chưa có sinh viên.")
    dat = sum(s["dat"] for s in ds)
    ket = {"ma_phieu": p["ma_phieu"], "tong_so_sv": len(ds), "so_luong_dat": dat, "so_luong_khong_dat": len(ds) - dat, "danh_sach": ds}
    if d.get("chi_xem_truoc") is True:
        return thanh_cong("Đã tính TBC và xét điều kiện thi (chưa chốt).", trang_thai=tt.KHOI_TAO, **ket)
    for s in ds:
        diem_dao.ghi_xet_thi(g.cur, p["ma_phieu"], s["ma_sv"], s["tbc"], s["dat"], None if s["dat"] else "Cấm thi")
    phieu_dao.cap_nhat(g.cur, p["ma_phieu"], trang_thai=tt.DA_XET)
    nhat_ky_dao.ghi(g.cur, p["ma_phieu"], g.nguoi, tt.BUOC[2], "Chốt danh sách dự thi", tt.KHOI_TAO, tt.DA_XET,
                    f"{dat} Đạt, {len(ds) - dat} Không đạt")
    return thanh_cong("Chốt danh sách điều kiện dự thi thành công!", trang_thai=tt.DA_XET, **ket)


@bp.post("/tong-hop-ket-qua-hoc-tap")
@yeu_cau(tt.GVG)
def tong_hop():
    """Bước 4: tính điểm tổng kết, điểm chữ, thang 4 và thống kê xếp loại."""
    p = tai_phieu(lay_ma_phieu(than_yeu_cau()), de_sua=True)
    can_trang_thai(p, tt.DA_GHEP, tin="Phiếu chưa được ghép điểm thi kết thúc hoặc đã được Khoa chuyên môn ký duyệt.")
    if p["da_xac_nhan_gvg"]:
        raise loi_400("ERR_SAI_TRANG_THAI", "Phiếu đã ký xác nhận và gửi Khoa chuyên môn, không tổng hợp lại được.")
    dd, kq = diem_dao.dau_diem(g.cur, p["ma_phieu"]), diem_dao.ket_qua(g.cur, p["ma_phieu"])
    thi = {ma: (dd.get((ma, qt.THI_L1, 1)), dd.get((ma, qt.THI_L2, 1))) for ma in kq}
    thieu = [ma for ma, k in kq.items() if k["dieu_kien_du_thi"] and qt.diem_thi_ap_dung(*thi[ma]) is None]
    if thieu:
        raise loi_400("ERR_THIEU_DIEM_THI",
                      f"Còn {len(thieu)} Sinh viên đủ điều kiện nhưng chưa có điểm thi. Nhà giáo chấm thi cần nhập đủ (vắng thi ghi 0.0).",
                      danh_sach_thieu=thieu)
    ds = []
    for ma, k in sorted(kq.items()):
        tk, chu, t4 = qt.xep_loai(k["diem_tbc_kt"], k["dieu_kien_du_thi"], *thi[ma])
        diem_dao.ghi_tong_ket(g.cur, p["ma_phieu"], ma, tk, chu, t4)
        ds.append({"ma_sv": ma, "tbc": k["diem_tbc_kt"], "diem_thi_ap_dung": qt.diem_thi_ap_dung(*thi[ma]), "diem_tong_ket_10": tk,
                   "diem_chu": chu, "diem_thang_4": t4, "ghi_chu": k["ghi_chu"]})
    phieu_dao.cap_nhat(g.cur, p["ma_phieu"], da_tong_hop_mon=True)
    nhat_ky_dao.ghi(g.cur, p["ma_phieu"], g.nguoi, tt.BUOC[4], "Tổng hợp kết quả, xếp loại A–F", tt.DA_GHEP, tt.DA_GHEP)
    return thanh_cong("Tổng hợp kết quả học tập Môn học hoàn tất.", ma_phieu=p["ma_phieu"], da_tong_hop_mon=True,
                      thong_ke_xep_loai=diem_dao.thong_ke(g.cur, p["ma_phieu"]), danh_sach_ket_qua=ds)


@bp.post("/xac-nhan-gui-khoa")
@yeu_cau(tt.GVG)
def xac_nhan():
    p = tai_phieu(lay_ma_phieu(than_yeu_cau()), de_sua=True)
    can_trang_thai(p, tt.DA_GHEP)
    if not p["da_tong_hop_mon"]:
        raise loi_400("ERR_CHUA_TONG_HOP", "Cần tổng hợp kết quả Môn học trước khi ký xác nhận gửi Khoa chuyên môn.")
    if p["da_xac_nhan_gvg"]:
        raise loi_400("ERR_SAI_TRANG_THAI", "Phiếu đã được ký xác nhận trước đó.")
    nay = dt.date.today()
    phieu_dao.cap_nhat(g.cur, p["ma_phieu"], da_xac_nhan_gvg=True, ngay_gvg_xac_nhan=nay)
    nhat_ky_dao.ghi(g.cur, p["ma_phieu"], g.nguoi, tt.BUOC[5], "Nhà giáo giảng dạy ký xác nhận, gửi Khoa chuyên môn", tt.DA_GHEP, tt.DA_GHEP)
    return thanh_cong("Nhà giáo giảng dạy đã ký xác nhận hoàn thiện Phiếu kết quả học tập và chuyển lên Khoa chuyên môn.",
                      ma_phieu=p["ma_phieu"], da_tong_hop_mon=True, da_xac_nhan_gvg=True, ngay_gvg_xac_nhan=nay)


@bp.post("/gui-phieu-ve-phong-dtnckh")
@yeu_cau(tt.GVG)
def ban_giao():
    """Bước 6: xác nhận đã nộp phiếu bản gốc có đủ chữ ký về Phòng ĐT&NCKH."""
    d = than_yeu_cau()
    p = tai_phieu(lay_ma_phieu(d), de_sua=True)
    if p["trang_thai"] == tt.DA_GUI:
        raise loi_400("ERR_SAI_TRANG_THAI", "Phiếu đã được bàn giao về Phòng ĐT&NCKH trước đó.")
    can_trang_thai(p, tt.KHOA_DUYET, ma="ERR_CHUA_KHOA_DUYET",
                   tin="Phiếu điểm chưa được Khoa chuyên môn ký duyệt (Khoa_da_duyet), không thể bàn giao về Phòng ĐT&NCKH.")
    nay = dt.date.today()
    phieu_dao.cap_nhat(g.cur, p["ma_phieu"], trang_thai=tt.DA_GUI, ngay_gui_phong_dtnckh=nay)
    log = nhat_ky_dao.ghi(g.cur, p["ma_phieu"], g.nguoi, tt.BUOC[6], "Xác nhận bàn giao bản gốc về Phòng ĐT&NCKH",
                          tt.KHOA_DUYET, tt.DA_GUI, str(d.get("ghi_chu_ban_giao") or "")[:1000] or None)
    return thanh_cong("Nhà giáo giảng dạy đã xác nhận bàn giao phiếu điểm bản gốc về Phòng ĐT&NCKH.", ma_phieu=p["ma_phieu"],
                      trang_thai_truoc=tt.KHOA_DUYET, trang_thai_sau=tt.DA_GUI, ngay_gui_phong_dtnckh=nay, audit_log_id=log)
