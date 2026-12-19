"""Máy trạng thái của Phiếu kết quả học tập (BM/03) và tên các bước theo quy trình gốc."""
KHOI_TAO = "Khoi_tao"
DA_XET = "Da_xet_dieu_kien"
DA_GHEP = "Da_ghep_diem_thi"
KHOA_DUYET = "Khoa_da_duyet"
DA_GUI = "Da_gui_Phong_DTNCKH"
DA_TONG_HOP = "Da_tong_hop"
THU_TU = [KHOI_TAO, DA_XET, DA_GHEP, KHOA_DUYET, DA_GUI, DA_TONG_HOP]

GVG, GVCT, KHOA, PDT = "Nhà giáo giảng dạy", "Nhà giáo chấm thi", "Khoa chuyên môn", "Phòng ĐT&NCKH"

BUOC = {
    1: "Bước 1: Nhập điểm thường xuyên, định kỳ",
    2: "Bước 2: Xét điều kiện thi",
    4: "Bước 4: Tổng hợp kết quả học tập Môn học",
    5: "Bước 5: Ký duyệt điểm Môn học",
    6: "Bước 6: Nhập điểm Môn học",
    7: "Bước 7: Tổng hợp điểm",
    10: "Bước 10: Lưu trữ",
}


def viec_tiep_theo(p):
    """Ai phải làm gì tiếp theo với phiếu này: (vai trò, việc)."""
    tt = p["trang_thai"]
    if tt == KHOI_TAO:
        return GVG, "Nhập điểm TX, ĐK và xét điều kiện thi"
    if tt == DA_XET:
        return GVCT, "Rà soát lại điểm thi" if p["bi_tra_lai"] else "Ghép điểm thi kết thúc"
    if tt == DA_GHEP:
        if not p["da_tong_hop_mon"]:
            return GVG, "Tổng hợp kết quả Môn học"
        return (KHOA, "Ký duyệt điểm Môn học") if p["da_xac_nhan_gvg"] else (GVG, "Ký xác nhận, gửi Khoa")
    if tt == KHOA_DUYET:
        return GVG, "Bàn giao phiếu bản gốc"
    if tt == DA_GUI:
        return PDT, "Đối soát và khóa sổ"
    return None, "Đã khóa sổ"