"""Đọc và kiểm tra danh sách đầu điểm trong nội dung yêu cầu (NFR-02). Sai một dòng thì từ chối toàn bộ."""
from flask import g

from dao import diem_dao
from nghiep_vu import quy_tac_diem as qt
from nghiep_vu.loi import LoiNghiepVu, loi_400, loi_404


def doc_danh_sach(p, ds, loai_cho_phep):
    """Trả về (bộ điểm cũ, bộ điểm mới) của các loại cho phép, và {ma_sv: ghi_chu}.
    diem_so = null nghĩa là xóa đầu điểm đó; đầu điểm không được gửi lên thì giữ nguyên."""
    if not isinstance(ds, list) or len(ds) > 5000:
        raise loi_400("ERR_DU_LIEU", "Danh sách đầu điểm không hợp lệ.")
    lop = {s["ma_sv"] for s in diem_dao.sinh_vien_cua_phieu(g.cur, p["ma_phieu"], p["ma_lop"])}
    cu = {k: v for k, v in diem_dao.dau_diem(g.cur, p["ma_phieu"]).items() if k[1] in loai_cho_phep}
    moi, ghi_chu, da_gap = dict(cu), {}, set()
    for d in ds:
        if not isinstance(d, dict):
            raise loi_400("ERR_DU_LIEU", "Mỗi đầu điểm phải là một đối tượng JSON.")
        ma, loai, lan, diem = d.get("ma_sv"), d.get("loai_diem"), d.get("lan_kiem_tra", 1), d.get("diem_so")
        if not isinstance(ma, str) or ma not in lop:
            raise loi_404(f"Sinh viên {ma} không thuộc lớp {p['ma_lop']}.")
        if loai not in loai_cho_phep:
            raise loi_400("ERR_LOAI_DIEM", f"Loại điểm {loai} không hợp lệ ở bước này (chỉ nhận {', '.join(loai_cho_phep)}).")
        if type(lan) is not int or not 1 <= lan <= qt.SO_LAN_TOI_DA[loai]:
            raise loi_400("ERR_LAN_KIEM_TRA", f"Lần kiểm tra của loại {loai} phải từ 1 đến {qt.SO_LAN_TOI_DA[loai]}.")
        khoa = (ma, loai, lan)
        if khoa in da_gap:
            raise loi_400("ERR_TRUNG_DAU_DIEM", f"Đầu điểm {loai}-{lan} của sinh viên {ma} bị gửi trùng.")
        da_gap.add(khoa)
        if "diem_cu" in d:   # điểm người gửi nhìn thấy lúc mở phiếu; khác CSDL nghĩa là người khác vừa sửa
            thay = None if d["diem_cu"] is None else qt.doc_diem(d["diem_cu"])
            hien, se_ghi = cu.get(khoa), None if diem is None else qt.doc_diem(diem)
            if hien != thay and hien != se_ghi:
                raise LoiNghiepVu(409, "ERR_XUNG_DOT",
                                  f"Chưa lưu: điểm {loai}-{lan} của sinh viên {ma} vừa được người khác đổi thành "
                                  f"{'trống' if hien is None else hien}. Hãy mở lại phiếu để xem điểm mới rồi nhập lại.")
        if diem is None:
            moi.pop(khoa, None)
        else:
            so = qt.doc_diem(diem)
            if so is None:
                raise loi_400("ERR_DIEM_NGOAI_DOAN",
                              "Điểm không hợp lệ! Vui lòng nhập số thực từ 0.0 đến 10.0 (tối đa 1 chữ số thập phân).",
                              ma_sv=ma, loai_diem=loai, lan_kiem_tra=lan)
            moi[khoa] = so
        if isinstance(d.get("ghi_chu"), str):
            ghi_chu[ma] = d["ghi_chu"].strip()[:255]
    return cu, moi, ghi_chu
