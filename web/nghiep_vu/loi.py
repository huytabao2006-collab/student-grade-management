"""Lỗi nghiệp vụ, mang theo mã HTTP và error_code đúng như tài liệu đặc tả API."""


class LoiNghiepVu(Exception):
    def __init__(self, http, error_code, message, **them):
        super().__init__(message)
        self.http, self.error_code, self.message, self.them = http, error_code, message, them


def loi_400(ma, tin, **them):
    return LoiNghiepVu(400, ma, tin, **them)


def loi_403(tin, ma="ERR_FORBIDDEN_ROLE"):
    return LoiNghiepVu(403, ma, tin)


def loi_404(tin, ma="ERR_NOT_FOUND"):
    return LoiNghiepVu(404, ma, tin)


def loi_khoa_so(ma_phieu):
    return LoiNghiepVu(
        409, "ERR_SHEET_LOCKED",
        f"Từ chối thao tác! Phiếu điểm {ma_phieu} đã khóa sổ vĩnh viễn (Da_tong_hop), không thể chỉnh sửa.",
        trigger_guard="chk_chan_thao_tac_phieu_da_khoa_so")