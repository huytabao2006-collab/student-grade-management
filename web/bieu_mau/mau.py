"""Nội dung các biểu mẫu BM/QLĐ/ĐTNCKH/01, 02, 03 theo đúng từng cột của tệp quy trình gốc.
Mỗi biểu mẫu là một lưới ô dùng chung cho cả bản Excel và bản PDF, nên hai bản luôn giống nhau.

Ô: (cột đầu, cột cuối, nội dung, kiểu). Nội dung là chuỗi hoặc cặp (nhãn in đậm, giá trị).
Kiểu: b đậm, i nghiêng, c giữa, r phải, đ chữ đỏ, T tiêu đề lớn."""
import datetime as dt

from nghiep_vu import quy_tac_diem as qt


def so(x):
    return "" if x is None else f"{x:.1f}"


def _phieu(ten_tep, rong, dau, tieu_de_bang, dong, chan, cot_trai, lap_dong_dau):
    return {"ten_trang": ten_tep, "rong": rong, "dau": dau, "tieu_de_bang": tieu_de_bang, "dong": dong,
            "chan": chan, "cot_trai": cot_trai, "so_dong_tieu_de": lap_dong_dau}


def _lop_khoa(p):
    return f"{p['ma_lop']}, khóa {p['nien_khoa'].removeprefix('K')}"


def bm01(p, ds):
    """BM/01: Kết quả học tập Môn học/Mô đun. TX, ĐK in điểm trung bình của từng loại."""
    tb = lambda xs: so(qt.lam_tron_1(qt.trung_binh(v))) if (v := [x for x in xs if x is not None]) else ""
    dong = [[i, s["ho_va_ten"], tb(s["tx"]), tb(s["dk"]), so(s["tbc"]), so(s["thi1"]), so(s["thi2"]), so(s["tong_ket"]),
             s["diem_chu"] or "", so(s["thang_4"]), s["ghi_chu"]] for i, s in enumerate(ds, 1)]
    # (dòng, cột, số dòng gộp, số cột gộp, chữ, kiểu)
    td = [(0, 0, 3, 1, "Số TT", "b"), (0, 1, 3, 1, "Họ và tên học sinh/sinh viên", "b"),
          (0, 2, 2, 1, "Điểm KT thường xuyên MH/MĐ", "b"), (0, 3, 2, 1, "Điểm KT định kỳ MH/MĐ", "b"), (0, 4, 2, 1, "Điểm TBC kiểm tra", "b"),
          (0, 5, 1, 2, "Điểm kiểm tra kết thúc MH/MĐ", "b"), (1, 5, 1, 1, "Lần 1", "b"), (1, 6, 1, 1, "Lần 2", "b"),
          (0, 7, 2, 1, "Điểm KT", "b"), (0, 8, 3, 1, "Điểm chữ", "b"), (0, 9, 2, 1, "Quy đổi sang điểm số", "b"), (0, 10, 3, 1, "Ghi chú", "b"),
          (2, 2, 1, 1, "Hệ số 1", "i"), (2, 3, 1, 1, "Hệ số 2", "i"), (2, 4, 1, 1, "Hệ số 0,4", "i"), (2, 5, 1, 2, "Hệ số 0,6", "i"),
          (2, 7, 1, 1, "Thang điểm 10", ""), (2, 9, 1, 1, "Thang điểm 4", "")]
    return _phieu("BM01", [26, 128, 50, 46, 44, 36, 36, 42, 36, 44, 62], [
        (18, [(6, 10, "BM/QLĐ/ĐTNCKH/01", "rđ")]),
        (24, [(0, 10, f"KẾT QUẢ HỌC TẬP MÔN HỌC/MÔ ĐUN: {p['ten_mon']}", "bc")]),
        (24, [(0, 10, f"LỚP: {p['ma_lop']}", "bc")]),
    ], td, dong, [(14, []), (18, [(6, 10, "Giáo viên giảng", "bc")]), (46, []), (18, [(6, 10, p["ten_gvg"], "c")])], (1, 10), 3)


def bm02(p, ds):
    """BM/02: Bảng ghi điểm, 2 ô điểm thường xuyên và 4 ô điểm định kỳ."""
    dong = [[i, s["ho_va_ten"], *map(so, s["tx"]), *map(so, s["dk"]), so(s["thi1"]), so(s["thi2"]), so(s["tong_ket"]), s["ghi_chu"]]
            for i, s in enumerate(ds, 1)]
    td = [(0, 0, 3, 1, "TT", "b"), (0, 1, 3, 1, "Họ và tên\nhọc sinh/sinh viên", "b"), (0, 2, 1, 8, "Điểm môn học/mô đun", "b"),
          (1, 2, 2, 2, "Điểm kiểm tra thường xuyên", "b"), (1, 4, 2, 4, "Điểm kiểm tra định kỳ", "b"), (1, 8, 1, 2, "Điểm thi kết thúc", "b"),
          (2, 8, 1, 1, "Lần 1", "bi"), (2, 9, 1, 1, "Lần 2", "bi"), (0, 10, 3, 1, "Điểm tổng kết", "b"), (0, 11, 3, 1, "Ghi chú", "b")]
    return _phieu("BM02", [26, 140, 34, 34, 34, 34, 34, 34, 36, 36, 44, 66], [
        (18, [(7, 11, "BM/QLĐ/ĐTNCKH/02", "rđ")]),
        (24, [(0, 11, "BẢNG GHI ĐIỂM", "bc")]),
        (20, [(0, 11, ("Môn học/mô-đun", f"{p['ten_mon']}   (Lớp {p['ma_lop']})"), "c")]),
    ], td, dong, [], (1, 11), 3)


def bm03(p, ds, thong_ke, cham_thi):
    """BM/03: Phiếu ghi kết quả học tập."""
    dong = []
    for i, s in enumerate(ds, 1):
        tx = [so(x) for x in s["tx"] if x is not None]
        dk = [so(x) for x in s["dk"] if x is not None] + [""] * 3
        # Bản gốc có 3 ô định kỳ: nếu có đầu điểm thứ 4 thì ghi chung vào ô cuối
        o_dk = [dk[0], dk[1], "; ".join(x for x in dk[2:] if x)]
        ghi_chu = s["ghi_chu"]
        if s["thi2"] is not None:   # chỉ có một cột điểm thi: in điểm được dùng để tính, điểm Lần 1 chuyển sang Ghi chú
            goc = "Thi lại Lần 2"
            ghi_chu = f"{goc} (Lần 1: {so(s['thi1'])})" + ("" if ghi_chu in ("", goc) else f"; {ghi_chu}")
        dong.append([i, s["ma_sv"], s["ho_va_ten"], "; ".join(tx), *o_dk, so(s["tbc"]), so(qt.diem_thi_ap_dung(s["thi1"], s["thi2"])),
                     so(s["tong_ket"]), s["diem_chu"] or "", so(s["thang_4"]), "", ghi_chu])
    td = [(0, 0, 2, 1, "TT", "b"), (0, 1, 2, 1, "MSSV", "b"), (0, 2, 2, 1, "Họ và tên", "b"),
          (0, 3, 1, 1, "Điểm KT thường xuyên MH/MĐ", "b"), (0, 4, 1, 3, "Điểm KT định kỳ MH/MĐ", "b"), (0, 7, 1, 1, "Điểm TBC kiểm tra", "b"),
          (0, 8, 1, 1, "Điểm kiểm tra kết thúc MH/MĐ", "b"), (0, 9, 1, 1, "Điểm TK", "b"), (0, 10, 2, 1, "Điểm chữ", "b"),
          (0, 11, 1, 1, "Quy đổi sang điểm số", "b"), (0, 12, 2, 1, "Chữ ký SV", "b"), (0, 13, 2, 1, "Ghi chú", "b"),
          (1, 3, 1, 1, "Hệ số 1", "i"), (1, 4, 1, 3, "Hệ số 2", "i"), (1, 7, 1, 1, "Hệ số 0,4", "i"), (1, 8, 1, 1, "Hệ số 0,6", "i"),
          (1, 9, 1, 1, "Thang điểm 10", ""), (1, 11, 1, 1, "Thang điểm 4", "")]
    cham = list(dict.fromkeys(c["ho_va_ten"] for c in cham_thi)) + ["", ""]
    dong_ky = lambda nhan, a, b: (21, [(0, 4, (nhan, f"1. {a}"), ""), (5, 7, "Ký tên:", ""), (8, 10, f"2. {b}", ""), (11, 13, "Ký tên:", "")])
    ngay = p["ngay_khoa_duyet"] or dt.date.today()
    loai = [f"Loại {c}: {thong_ke[f'loai_{c}']['so_luong']} HS = {thong_ke[f'loai_{c}']['ty_le']}" for c in "ABCDF"]
    chan = [
        (12, []),
        (17, [(0, 3, "% Xếp hạng theo điểm chữ", "b"), (9, 13, f"Ngày {ngay:%d} tháng {ngay:%m} năm {ngay:%Y}", "ci")]),
        (17, [(0, 3, loai[0], ""), (4, 8, "TRƯỞNG KHOA", "bc"), (9, 13, "GIÁO VIÊN GIẢNG", "bc")]),
        (17, [(0, 3, loai[1], ""), (4, 8, "(Ký, ghi rõ họ tên)", "ci"), (9, 13, "(Ký, ghi rõ họ tên)", "ci")]),
        (17, [(0, 3, loai[2], "")]), (17, [(0, 3, loai[3], "")]), (17, [(0, 3, loai[4], "")]),
        (20, [(0, 3, "Nơi gửi:", "b"), (4, 8, p["ten_nguoi_duyet"], "c"), (9, 13, p["ten_gvg"], "c")]),
    ]
    if p["is_locked"]:
        chan.append((24, [(0, 13, f"Phòng ĐT&NCKH đã tổng hợp và khóa sổ ngày {p['ngay_tong_hop']:%d/%m/%Y} ({p['ten_chuyen_vien']}).", "i")]))
    return _phieu("BM03", [20, 52, 90, 42, 23, 23, 23, 34, 42, 34, 30, 36, 40, 62], [
        (18, [(8, 13, "BM/QLĐ/ĐTNCKH/03", "rđ")]),
        (18, [(0, 4, "BỘ CÔNG THƯƠNG", "c")]),
        (18, [(0, 4, "TRƯỜNG CAO ĐẲNG", "bc"), (5, 13, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", "bc")]),
        (18, [(0, 4, "CÔNG NGHIỆP THÁI NGUYÊN", "bc"), (5, 13, "Độc lập - Tự do - Hạnh phúc", "bc")]),
        (8, []),
        (19, [(0, 13, ("KHOA", p["ten_khoa"].removeprefix("Khoa ")), "")]),
        (19, [(0, 13, ("LỚP, KHÓA", _lop_khoa(p)), "")]),
        (34, [(0, 13, "PHIẾU GHI KẾT QUẢ HỌC TẬP", "Tbc")]),
        (21, [(0, 6, ("Tên MH/MĐ", p["ten_mon"]), ""), (7, 9, ("Học kỳ", str(p["hoc_ky"])), ""), (10, 13, ("Năm học", p["nam_hoc"]), "")]),
        (21, [(0, 6, ("Mã MH", p["ma_mon"]), ""), (7, 13, ("Số tín chỉ", str(p["so_tin_chi"])), "")]),
        (21, [(0, 6, ("Hình thức thi kết thúc", p["hinh_thuc_thi"]), ""), (7, 13, ("Lần thi thứ", str(p["lan_thi"])), "")]),
        dong_ky("Giáo viên coi thi", "", ""), dong_ky("Giáo viên chấm thi", cham[0], cham[1]), (6, []),
    ], td, dong, chan, (2, 13), 2)


def danh_sach_du_thi(p, ds):
    """FR-03: danh sách sinh viên được dự thi (bản in làm việc, không phải biểu mẫu của quy trình gốc)."""
    dong = [[i, s["ma_sv"], s["ho_va_ten"], so(s["tbc"]), "", ""] for i, s in enumerate(ds, 1)]
    td = [(0, i, 1, 1, t, "b") for i, t in enumerate(("TT", "MSSV", "Họ và tên", "Điểm TBC kiểm tra", "Chữ ký SV", "Ghi chú"))]
    return _phieu("DS_du_thi", [30, 80, 180, 70, 90, 100], [
        (26, [(0, 5, "DANH SÁCH SINH VIÊN ĐƯỢC DỰ THI KẾT THÚC MÔN HỌC", "bc")]),
        (19, [(0, 2, ("Tên MH/MĐ", f"{p['ten_mon']} ({p['ma_mon']})"), ""), (3, 5, ("LỚP, KHÓA", _lop_khoa(p)), "")]),
        (19, [(0, 2, ("Học kỳ", f"{p['hoc_ky']}, năm học {p['nam_hoc']}"), ""), (3, 5, ("Giáo viên giảng", p["ten_gvg"]), "")]),
        (19, [(0, 5, ("Số sinh viên được dự thi", f"{len(ds)} / {p['si_so']}"), "")]), (6, []),
    ], td, dong, [], (2,), 1)
