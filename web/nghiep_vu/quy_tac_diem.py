"""Quy tắc tính điểm (FR-01 đến FR-06). Tính bằng phân số để làm tròn chính xác, không dùng số thực."""
from decimal import Decimal, InvalidOperation
from fractions import Fraction

TX, DK, THI_L1, THI_L2 = "TX", "DK", "THI_L1", "THI_L2"
SO_LAN_TOI_DA = {TX: 2, DK: 4, THI_L1: 1, THI_L2: 1}   # đúng số cột của BM/02 gốc
NGUONG_DU_THI = Decimal("5.0")


def lam_tron_1(x):
    """Làm tròn số học (nửa lên) đến 1 chữ số thập phân."""
    x = Fraction(x) * 10
    return Decimal((2 * x.numerator + x.denominator) // (2 * x.denominator)) / 10


def doc_diem(gia_tri):
    """Trả về Decimal trong [0.0, 10.0] với tối đa 1 chữ số thập phân; None nếu không hợp lệ."""
    if isinstance(gia_tri, bool) or gia_tri is None:
        return None
    try:
        d = Decimal(str(gia_tri).strip())
    except InvalidOperation:
        return None
    if not d.is_finite() or not 0 <= d <= 10 or d != d.quantize(Decimal("0.1")):
        return None
    return d.quantize(Decimal("0.1"))


def trung_binh(ds):
    return sum(map(Fraction, ds)) / len(ds) if ds else None


def tinh_tbc(ds_tx, ds_dk):
    """TBC kiểm tra = (TX_tb + 2·ĐK_tb) / 3. None khi còn thiếu điểm TX hoặc ĐK."""
    tx, dk = trung_binh(ds_tx), trung_binh(ds_dk)
    return None if tx is None or dk is None else lam_tron_1((tx + 2 * dk) / 3)


def du_dieu_kien(tbc):
    return tbc >= NGUONG_DU_THI


def diem_thi_ap_dung(lan1, lan2):
    return lan2 if lan2 is not None else lan1


def tinh_tong_ket(tbc, thi):
    return lam_tron_1(Fraction(tbc) * Fraction(4, 10) + Fraction(thi) * Fraction(6, 10))


def quy_doi(tk):
    """Điểm chữ và thang 4 theo quy chế."""
    for nguong, chu, t4 in (("8.5", "A", "4.0"), ("7.0", "B", "3.0"), ("5.5", "C", "2.0"), ("4.0", "D", "1.0")):
        if tk >= Decimal(nguong):
            return chu, Decimal(t4)
    return "F", Decimal("0.0")


def xep_loai(tbc, dat, lan1, lan2):
    """Trả về (tổng kết, điểm chữ, thang 4). Sinh viên cấm thi: không có tổng kết, loại F."""
    if not dat:
        return None, "F", Decimal("0.0")
    tk = tinh_tong_ket(tbc, diem_thi_ap_dung(lan1, lan2))
    return (tk, *quy_doi(tk))