"""Tra cứu phiếu: danh sách theo phân công, chi tiết bảng điểm, nhật ký."""
from flask import Blueprint, g

from controller.chung import lan_thi_duoc_cham, tai_phieu, thanh_cong, yeu_cau
from dao import diem_dao, nhat_ky_dao, phieu_dao
from nghiep_vu import may_trang_thai as tt
from nghiep_vu import quy_tac_diem as qt

bp = Blueprint("phieu", __name__, url_prefix="/api/v1")


def bang_diem(p):
    """Từng dòng sinh viên của phiếu, đủ để hiển thị và để in BM/01, BM/02, BM/03."""
    dd, kq = diem_dao.dau_diem(g.cur, p["ma_phieu"]), diem_dao.ket_qua(g.cur, p["ma_phieu"])
    ds = []
    for sv in diem_dao.sinh_vien_cua_phieu(g.cur, p["ma_phieu"], p["ma_lop"]):
        ma, k = sv["ma_sv"], kq.get(sv["ma_sv"])
        tx = [dd.get((ma, qt.TX, i)) for i in range(1, qt.SO_LAN_TOI_DA[qt.TX] + 1)]
        dk = [dd.get((ma, qt.DK, i)) for i in range(1, qt.SO_LAN_TOI_DA[qt.DK] + 1)]
        ds.append({**sv, "tx": tx, "dk": dk, "thi1": dd.get((ma, qt.THI_L1, 1)), "thi2": dd.get((ma, qt.THI_L2, 1)),
                   "tbc": k["diem_tbc_kt"] if k else qt.tinh_tbc([x for x in tx if x is not None], [x for x in dk if x is not None]),
                   "dat": k["dieu_kien_du_thi"] if k else None,
                   "tong_ket": k and k["diem_tong_ket_10"], "diem_chu": k and k["diem_chu"],
                   "thang_4": k and k["diem_thang_4"], "ghi_chu": (k and k["ghi_chu"]) or ""})
    return ds


def quyen_thao_tac(p):
    """Những việc người đang đăng nhập được làm với phiếu lúc này. Máy chủ vẫn kiểm tra lại ở từng endpoint."""
    vt, t, mo = g.nguoi["vai_tro"], p["trang_thai"], not p["is_locked"]
    ghep = t == tt.DA_GHEP
    return {
        "nhap_qua_trinh": mo and vt == tt.GVG and t == tt.KHOI_TAO,
        "nhap_thi": lan_thi_duoc_cham(p) if mo and vt == tt.GVCT and (t == tt.DA_XET or ghep and not p["da_tong_hop_mon"]) else [],
        "tong_hop": mo and vt == tt.GVG and ghep and not p["da_xac_nhan_gvg"],
        "xac_nhan": mo and vt == tt.GVG and ghep and p["da_tong_hop_mon"] and not p["da_xac_nhan_gvg"],
        "duyet": mo and vt == tt.KHOA and ghep and p["da_xac_nhan_gvg"],
        "ban_giao": mo and vt == tt.GVG and t == tt.KHOA_DUYET,
        "khoa_so": mo and vt == tt.PDT and t == tt.DA_GUI,
        "xuat_bm03": vt != tt.GVCT and tt.THU_TU.index(t) >= tt.THU_TU.index(tt.KHOA_DUYET),
        "xuat_so_tay": vt == tt.GVG,
        "xuat_du_thi": vt != tt.KHOA and t != tt.KHOI_TAO,
    }


@bp.get("/phieu")
@yeu_cau()
def danh_sach():
    vt, ma = g.nguoi["vai_tro"], g.nguoi["ma"]
    if vt == tt.GVG:
        dk, ts = "pc.ma_nha_giao=%s", (ma,)   # gồm cả phân công chưa lập phiếu
    elif vt == tt.GVCT:
        dk, ts = ("p.ma_phieu IS NOT NULL AND EXISTS (SELECT 1 FROM PHAN_CONG_CHAM_THI c "
                  "WHERE c.ma_phan_cong=pc.ma_phan_cong AND c.ma_nha_giao=%s)"), (ma,)
    elif vt == tt.KHOA:
        dk, ts = "p.ma_phieu IS NOT NULL AND m.ma_khoa=%s", (ma,)
    else:
        dk, ts = "p.ma_phieu IS NOT NULL", ()
    ds = phieu_dao.danh_sach(g.cur, dk, ts)
    for p in ds:
        ai, viec = tt.viec_tiep_theo(p) if p["ma_phieu"] else (tt.GVG, "Lập phiếu, vào điểm quá trình")
        p["viec_tiep_theo"], p["nguoi_lam_tiep"], p["den_luot_toi"] = viec, ai, ai == vt
    return thanh_cong("Danh sách phiếu theo phân công.", danh_sach=ds)


@bp.get("/phieu/<ma_phieu>")
@yeu_cau()
def chi_tiet(ma_phieu):
    p = tai_phieu(ma_phieu)
    ai, viec = tt.viec_tiep_theo(p)
    return thanh_cong("Chi tiết phiếu kết quả học tập.", phieu=p, sinh_vien=bang_diem(p), quyen=quyen_thao_tac(p),
                      cham_thi=phieu_dao.phan_cong_cham(g.cur, p["ma_phan_cong"]),
                      thong_ke=diem_dao.thong_ke(g.cur, ma_phieu) if p["da_tong_hop_mon"] else None,
                      ho_so=nhat_ky_dao.ho_so_cua_phieu(g.cur, ma_phieu), nhat_ky=nhat_ky_dao.cua_phieu(g.cur, ma_phieu),
                      nguoi_lam_tiep=ai, viec_tiep_theo=viec)


@bp.get("/nhat-ky/phieu/<ma_phieu>")
@yeu_cau()
def nhat_ky(ma_phieu):
    tai_phieu(ma_phieu)
    return thanh_cong("Nhật ký thao tác của phiếu.", ma_phieu=ma_phieu, nhat_ky=nhat_ky_dao.cua_phieu(g.cur, ma_phieu))
