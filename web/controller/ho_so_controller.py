"""Bước 10: xuất và lưu trữ hồ sơ BM/03. Kèm BM/01, BM/02 (sổ điểm của Nhà giáo giảng dạy) và danh sách dự thi (FR-03)."""
import io

from flask import Blueprint, g, request, send_file

import cau_hinh
from bieu_mau import mau, xuat_excel, xuat_pdf
from controller.chung import can_trang_thai, tai_phieu, yeu_cau
from controller.phieu_controller import bang_diem
from dao import diem_dao, nhat_ky_dao, phieu_dao
from nghiep_vu import may_trang_thai as tt
from nghiep_vu.loi import loi_400, loi_403, loi_404

bp = Blueprint("ho_so", __name__, url_prefix="/api/v1/ho-so")
DINH_DANG = {
    "excel": ("Excel", "xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", xuat_excel.xuat),
    "pdf": ("PDF", "pdf", "application/pdf", xuat_pdf.xuat),
}


def _tra_tep(noi_dung, ten_file, mime, **metadata):
    r = send_file(io.BytesIO(noi_dung), mimetype=mime, as_attachment=True, download_name=ten_file)
    for k, v in metadata.items():
        r.headers["X-" + k.replace("_", "-")] = str(v)
    return r


def _tham_so(dinh_dang):
    if dinh_dang not in DINH_DANG:
        raise loi_400("ERR_DINH_DANG", "Định dạng xuất phải là excel hoặc pdf.")
    ma = request.args.get("ma_phieu", "").strip()
    if not ma:
        raise loi_400("ERR_DU_LIEU", "Thiếu mã phiếu (ma_phieu).")
    return ma, DINH_DANG[dinh_dang]


def _duong_dan_kho(ma_ho_so, duoi):
    return cau_hinh.KHO_HO_SO / cau_hinh.ten_csdl() / f"{ma_ho_so}.{duoi}"


@bp.get("/xuat-<dinh_dang>")
@yeu_cau(tt.GVG, tt.KHOA, tt.PDT, ma_tu_choi="ERR_FORBIDDEN_ARCHIVE",
         tu_choi="Truy cập bị từ chối! Nhà giáo chấm thi không có quyền xuất và lưu trữ hồ sơ điểm BM/03.")
def xuat(dinh_dang):
    ma_phieu, (ten_dd, duoi, mime, ham) = _tham_so(dinh_dang)
    bm = request.args.get("bieu_mau", "BM03").upper()
    if bm not in ("BM01", "BM02", "BM03"):
        raise loi_400("ERR_BIEU_MAU", "Biểu mẫu phải là BM01, BM02 hoặc BM03.")
    p = tai_phieu(ma_phieu)
    ten_file = f"{bm}_{ma_phieu}_{p['ma_lop']}.{duoi}"
    if bm != "BM03":   # sổ điểm của Nhà giáo giảng dạy, không phải hồ sơ lưu trữ Bước 10
        if g.nguoi["vai_tro"] != tt.GVG:
            raise loi_403(f"Truy cập bị từ chối! {bm} là sổ điểm của Nhà giáo giảng dạy.")
        return _tra_tep(ham(getattr(mau, bm.lower())(p, bang_diem(p))), ten_file, mime)
    can_trang_thai(p, tt.KHOA_DUYET, tt.DA_GUI, tt.DA_TONG_HOP, ma="ERR_CHUA_KHOA_DUYET",
                   tin="Chỉ xuất được hồ sơ BM/03 khi phiếu đã được Khoa chuyên môn ký duyệt.")
    cham = phieu_dao.phan_cong_cham(g.cur, p["ma_phan_cong"])
    noi_dung = ham(mau.bm03(p, bang_diem(p), diem_dao.thong_ke(g.cur, ma_phieu), cham))
    nhat_ky_dao.ghi(g.cur, ma_phieu, g.nguoi, tt.BUOC[10], f"Xuất hồ sơ {ten_dd} BM/03", p["trang_thai"], p["trang_thai"], ten_file)

    def luu_tep(ma_ho_so):
        tep = _duong_dan_kho(ma_ho_so, duoi)
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_bytes(noi_dung)

    ma_hs = nhat_ky_dao.them_ho_so(g.cur, ma_phieu, ten_dd, ten_file, g.nguoi, luu_tep)
    return _tra_tep(noi_dung, ten_file, mime, Ma_Ho_So=ma_hs, Thoi_Han_Luu_Nam=10)


@bp.get("/tai-lai/<ma_ho_so>")
@yeu_cau(tt.GVG, tt.KHOA, tt.PDT, ma_tu_choi="ERR_FORBIDDEN_ARCHIVE",
         tu_choi="Truy cập bị từ chối! Nhà giáo chấm thi không có quyền tải hồ sơ lưu trữ.")
def tai_lai(ma_ho_so):
    """Tải lại đúng tệp đã lưu trong kho hồ sơ số hóa."""
    hs = nhat_ky_dao.tim_ho_so(g.cur, ma_ho_so)
    if not hs:
        raise loi_404(f"Không tìm thấy hồ sơ {ma_ho_so}.")
    tai_phieu(hs["ma_phieu"])
    _, duoi, mime, _ = DINH_DANG[hs["dinh_dang"].lower()]
    tep = _duong_dan_kho(hs["ma_ho_so"], duoi)
    if not tep.exists():
        raise loi_404(f"Tệp của hồ sơ {ma_ho_so} không có trong kho lưu trữ.")
    return _tra_tep(tep.read_bytes(), hs["ten_file"], mime)


@bp.get("/danh-sach-du-thi-<dinh_dang>")
@yeu_cau(tt.GVG, tt.GVCT, tt.PDT)
def danh_sach_du_thi(dinh_dang):
    ma_phieu, (_, duoi, mime, ham) = _tham_so(dinh_dang)
    p = tai_phieu(ma_phieu)
    if p["trang_thai"] == tt.KHOI_TAO:
        raise loi_400("ERR_SAI_TRANG_THAI", "Chưa chốt danh sách dự thi (Bước 2).")
    noi_dung = ham(mau.danh_sach_du_thi(p, [s for s in bang_diem(p) if s["dat"]]))
    return _tra_tep(noi_dung, f"DS_du_thi_{ma_phieu}_{p['ma_lop']}.{duoi}", mime)
