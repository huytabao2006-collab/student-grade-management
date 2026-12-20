"""Kiểm thử tự động 24 test case TC-01..TC-24 của báo cáo và các trường hợp bổ sung, chạy qua REST API thật trên MySQL thật.
Dùng CSDL riêng quan_ly_diem_kiem_thu, không đụng dữ liệu chính. Chạy: kiem_thu.bat"""
import io
import os
import shutil
import sys
import time
import unittest
from decimal import Decimal
from pathlib import Path

os.environ["QLD_CSDL"] = "quan_ly_diem_kiem_thu"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import openpyxl
import pymysql

import cau_hinh
import cong_cu
from app import tao_app
from controller import auth_controller
from csdl.du_lieu_mau import MAT_KHAU_MAU
from dao.ket_noi import mo_ket_noi
from nghiep_vu import quy_tac_diem as qt

P, LOP = "PKQ-WEB-01", "C22-CNTT1"
GD, CT = "/api/v1/nha-giao-giang-day", "/api/v1/nha-giao-cham-thi/ghep-diem-thi"
KHOA, PDT = "/api/v1/khoa-chuyen-mon/phe-duyet", "/api/v1/phong-dtnckh/tong-hop-diem-len-phan-mem"
THI = {"20210001": 9.5, "20210003": 8.0, "20210004": 6.0, "20210005": 4.5, "20210006": 3.0, "20210007": 9.0, "20210008": 0.0}


class HeThong(unittest.TestCase):
    """Các test chạy nối tiếp theo tên, đi hết vòng đời một phiếu như ngoài thực tế."""

    @classmethod
    def setUpClass(cls):
        cong_cu.bat_mysql()
        cong_cu.tao_csdl(cau_hinh.ten_csdl())
        cls.c = tao_app().test_client()
        cls.tk = {}
        for ten in ("gvg_an", "gvg_lan", "gvct_dung", "gvct_hoa", "khoa_cntt", "khoa_cokhi", "pdt_admin"):
            r = cls.c.post("/api/v1/auth/login", json={"ten_dang_nhap": ten, "mat_khau": MAT_KHAU_MAU})
            cls.tk[ten] = r.json["token"]

    def goi(self, ten, pt, url, http=200, **json):
        r = self.c.open(url, method=pt, json=json or None, headers={"Authorization": f"Bearer {self.tk[ten]}"} if ten else {})
        self.assertEqual(r.status_code, http, r.data[:400].decode(errors='replace'))
        return r.json if r.is_json else r

    def phieu(self, ten="gvg_an", ma=P):
        return self.goi(ten, "GET", f"/api/v1/phieu/{ma}")

    def sv(self, ma_sv):
        return next(s for s in self.phieu()["sinh_vien"] if s["ma_sv"] == ma_sv)

    def nhap(self, *ds, http=200):
        return self.goi("gvg_an", "PUT", f"{GD}/diem-thuong-xuyen-dinh-ky", http, ma_phieu=P,
                        danh_sach_dau_diem=[{"ma_sv": s, "loai_diem": l, "lan_kiem_tra": n, "diem_so": d} for s, l, n, d in ds])

    def ghep(self, diem, http=200, ten="gvct_dung"):
        return self.goi(ten, "PUT", CT, http, ma_phieu=P, danh_sach_dau_diem_thi=[
            {"ma_sv": s, "loai_diem": l, "lan_kiem_tra": 1, "diem_so": d, **({"ghi_chu": g[0]} if g else {})} for s, l, d, *g in diem])

    def sql(self, lenh, quan_tri=True):
        kn = cong_cu.ket_noi_quan_tri(cau_hinh.ten_csdl()) if quan_tri else mo_ket_noi(database=cau_hinh.ten_csdl(), autocommit=True)
        try:
            with kn.cursor() as cur:
                cur.execute(lenh)
                return cur.fetchall()
        finally:
            kn.close()

    def sql_bi_chan(self, lenh, rang_buoc):
        with self.assertRaises(pymysql.MySQLError) as e:
            self.sql(lenh)
        self.assertIn(rang_buoc, str(e.exception))

    # ---------- Đăng nhập, phân quyền ----------
    def test_00_dang_nhap_sai(self):
        self.goi(None, "POST", "/api/v1/auth/login", 401, ten_dang_nhap="gvg_an", mat_khau="sai")
        self.goi(None, "POST", "/api/v1/auth/login", 401, ten_dang_nhap="khong_co", mat_khau="x")
        self.goi(None, "POST", "/api/v1/auth/login", 400, ten_dang_nhap="gvg_an")
        self.goi(None, "GET", "/api/v1/phieu", 401)
        r = self.c.get("/api/v1/phieu", headers={"Authorization": "Bearer " + self.tk["gvg_an"][:-3] + "abc"})
        self.assertEqual(r.status_code, 401)
        auth_controller._lan_sai.clear()
        for _ in range(5):
            self.goi(None, "POST", "/api/v1/auth/login", 401, ten_dang_nhap="gvg_lan", mat_khau="sai")
        self.goi(None, "POST", "/api/v1/auth/login", 429, ten_dang_nhap="gvg_lan", mat_khau=MAT_KHAU_MAU)
        auth_controller._lan_sai.clear()

    def test_00b_mat_khau_duoc_bam(self):
        for d in self.sql("SELECT mat_khau_bam FROM TAI_KHOAN"):
            self.assertTrue(d["mat_khau_bam"].startswith("$2b$"))

    def test_01_TC01_quyen_nha_giao_giang_day(self):
        d = self.phieu()
        self.assertEqual((d["phieu"]["trang_thai"], d["phieu"]["ma_lop"], len(d["sinh_vien"])), ("Khoi_tao", LOP, 8))
        self.assertTrue(d["quyen"]["nhap_qua_trinh"])
        self.assertEqual(d["quyen"]["nhap_thi"], [])

    def test_01b_chi_thay_phieu_duoc_phan_cong(self):
        thay = lambda t: {p["ma_phieu"] for p in self.goi(t, "GET", "/api/v1/phieu")["danh_sach"]}
        self.assertEqual(thay("gvg_an"), {P, "PKQ-CSDL-01", "PKQ-TIN-01", None})
        self.assertEqual(thay("gvg_lan"), {"PKQ-VKT-01"})
        self.assertEqual(thay("gvct_hoa"), {"PKQ-VKT-01"})
        self.assertEqual(thay("khoa_cokhi"), {"PKQ-VKT-01"})
        self.assertEqual(len(thay("pdt_admin")), 4)
        for ten in ("gvg_lan", "gvct_hoa", "khoa_cokhi"):
            self.goi(ten, "GET", f"/api/v1/phieu/{P}", 403)
        self.goi("gvg_an", "GET", "/api/v1/phieu/KHONG-CO", 404)

    # ---------- Bước 1 ----------
    def test_02_TC02_nhap_diem_hop_le(self):
        self.nhap(("20210003", "TX", 1, 8.0), ("20210003", "DK", 1, 7.0))
        self.assertEqual(self.sv("20210003")["tx"], [8.0, None])

    def test_03_TC03_diem_ngoai_doan(self):
        for x in (11.5, -1.0, 10.1, 7.25):
            self.assertEqual(self.nhap(("20210001", "TX", 1, 1.0), ("20210003", "TX", 1, x), http=400)["error_code"], "ERR_DIEM_NGOAI_DOAN")
        self.assertEqual(self.sv("20210001")["tx"][0], 9.0, "một dòng sai thì không dòng nào được ghi")

    def test_04_TC04_khong_phai_so(self):
        for x in ("abc", "", "nan", True, [1]):
            self.nhap(("20210003", "TX", 1, x), http=400)

    def test_04b_cau_truc_sai(self):
        self.nhap(("99999999", "TX", 1, 5), http=404)
        self.nhap(("20210003", "THI_L1", 1, 5), http=400)
        self.nhap(("20210003", "TX", 3, 5), http=400)
        self.nhap(("20210003", "DK", 5, 5), http=400)
        self.nhap(("20210003", "TX", 1, 5), ("20210003", "TX", 1, 6), http=400)

    def test_04c_xoa_dau_diem(self):
        self.nhap(("20210003", "TX", 2, 3))
        self.nhap(("20210003", "TX", 2, None))
        self.assertEqual(self.sv("20210003")["tx"], [8.0, None])

    def test_04d_hai_nguoi_cung_sua_mot_o(self):
        gui = lambda moi, cu, http=200: self.goi("gvg_an", "PUT", f"{GD}/diem-thuong-xuyen-dinh-ky", http, ma_phieu=P, danh_sach_dau_diem=[
            {"ma_sv": "20210003", "loai_diem": "TX", "lan_kiem_tra": 2, "diem_so": moi, "diem_cu": cu}])
        gui(4.0, None)
        self.assertEqual(gui(6.0, None, 409)["error_code"], "ERR_XUNG_DOT")   # người thứ hai còn thấy ô trống
        self.assertEqual(gui(None, 5.0, 409)["error_code"], "ERR_XUNG_DOT")
        self.assertEqual(self.sv("20210003")["tx"][1], 4.0)
        gui(4.0, None)     # nhập trùng đúng giá trị đang có thì không coi là xung đột
        gui(None, 4.0)

    def test_05_TC05_tinh_tbc(self):
        bat_dau = time.perf_counter()
        self.assertEqual(self.sv("20210003")["tbc"], 7.3)
        self.assertLess(time.perf_counter() - bat_dau, 0.5)

    # ---------- Bước 2 ----------
    def test_06_thieu_diem_thi_khong_xet(self):
        r = self.goi("gvg_an", "POST", f"{GD}/xet-dieu-kien-thi", 400, ma_phieu=P)
        self.assertEqual((r["error_code"], r["danh_sach_thieu"]), ("ERR_THIEU_DIEM", ["20210008"]))
        self.nhap(("20210008", "TX", 1, 5.5), ("20210008", "DK", 1, 6.0))

    def test_07_TC06_TC07_nguong_du_thi(self):
        r = self.goi("gvg_an", "POST", f"{GD}/xet-dieu-kien-thi", ma_phieu=P, chi_xem_truoc=True)
        kq = {s["ma_sv"]: (s["tbc"], s["dat"]) for s in r["danh_sach"]}
        self.assertEqual(kq["20210005"], (5.0, True))
        self.assertEqual(kq["20210002"], (3.3, False))
        self.assertEqual((r["so_luong_dat"], r["so_luong_khong_dat"]), (7, 1))
        self.assertEqual(self.phieu()["phieu"]["trang_thai"], "Khoi_tao", "xem trước không được chốt")

    def test_08_TC08_chot_danh_sach(self):
        self.ghep([("20210001", "THI_L1", 9.5)], 400)   # chưa chốt thì chưa ghép điểm thi được
        self.assertEqual(self.goi("gvg_an", "POST", f"{GD}/xet-dieu-kien-thi", ma_phieu=P)["trang_thai"], "Da_xet_dieu_kien")
        self.assertFalse(self.phieu()["quyen"]["nhap_qua_trinh"])
        self.nhap(("20210003", "TX", 1, 9.0), http=400)
        r = self.goi("gvct_dung", "GET", f"/api/v1/ho-so/danh-sach-du-thi-excel?ma_phieu={P}")
        ma = [o.value for o in openpyxl.load_workbook(io.BytesIO(r.data)).active["B"] if str(o.value).startswith("2021")]
        self.assertEqual(len(ma), 7)
        self.assertNotIn("20210002", ma)

    # ---------- Bước 4 ----------
    def test_10_TC10_chan_thi_chui(self):
        r = self.ghep([("20210001", "THI_L1", 9.5), ("20210002", "THI_L1", 8.0)], 400)
        self.assertEqual(r["error_code"], "ERR_CAM_THI")
        self.assertIsNone(self.sv("20210001")["thi1"], "hủy toàn bộ giao dịch")
        self.sql_bi_chan(f"INSERT INTO DAU_DIEM (ma_phieu, ma_sv, ma_nha_giao, loai_diem, diem_so) VALUES ('{P}','20210002','GVCT01','THI_L1',8)",
                         "chk_chan_thao_tac_phieu_da_khoa_so")

    def test_11_TC09_ghep_diem_thi(self):
        self.ghep([("20210006", "THI_L2", 7.5)], 400)   # chưa có Lần 1
        thieu = {k: v for k, v in THI.items() if k != "20210008"}
        self.assertEqual(self.ghep([(s, "THI_L1", d) for s, d in thieu.items()])["trang_thai"], "Da_ghep_diem_thi")
        r = self.goi("gvg_an", "POST", f"{GD}/tong-hop-ket-qua-hoc-tap", 400, ma_phieu=P)
        self.assertEqual(r["danh_sach_thieu"], ["20210008"])
        r = self.ghep([("20210008", "THI_L1", 0.0, "Vắng thi"), ("20210006", "THI_L2", 7.5)])
        self.assertEqual((r["so_sv_da_ghep"], r["so_dau_diem"]), (7, 8))
        self.assertEqual((self.sv("20210008")["ghi_chu"], self.sv("20210006")["ghi_chu"]), ("Vắng thi", "Thi lại Lần 2"))
        d = self.sql(f"SELECT ma_nha_giao FROM DAU_DIEM WHERE ma_phieu='{P}' AND loai_diem LIKE 'THI%'")
        self.assertEqual({x["ma_nha_giao"] for x in d}, {"GVCT01"})

    def test_12_TC18_chua_duyet_khong_ban_giao(self):
        self.assertEqual(self.goi("gvg_an", "POST", f"{GD}/gui-phieu-ve-phong-dtnckh", 400, ma_phieu=P)["error_code"], "ERR_CHUA_KHOA_DUYET")
        self.sql_bi_chan(f"UPDATE PHIEU_KET_QUA_HOC_TAP SET trang_thai='Da_gui_Phong_DTNCKH' WHERE ma_phieu='{P}'", "chk_dieu_kien_gui_phong")
        self.goi("gvg_an", "POST", f"{GD}/xac-nhan-gui-khoa", 400, ma_phieu=P)   # chưa tổng hợp
        self.goi("khoa_cntt", "PUT", KHOA, 400, ma_phieu=P, xac_nhan=True)
        self.goi("gvg_an", "GET", f"/api/v1/ho-so/xuat-pdf?ma_phieu={P}", 400)

    def test_13_TC11_TC12_TC13_tong_hop(self):
        bat_dau = time.perf_counter()
        r = self.goi("gvg_an", "POST", f"{GD}/tong-hop-ket-qua-hoc-tap", ma_phieu=P)
        self.assertLess(time.perf_counter() - bat_dau, 0.5)
        kq = {s["ma_sv"]: (s["diem_tong_ket_10"], s["diem_chu"], s["diem_thang_4"]) for s in r["danh_sach_ket_qua"]}
        self.assertEqual(kq, {"20210001": (9.3, "A", 4.0), "20210002": (None, "F", 0.0), "20210003": (7.7, "B", 3.0), "20210004": (6.1, "C", 2.0),
                              "20210005": (4.7, "D", 1.0), "20210006": (6.9, "C", 2.0), "20210007": (8.5, "A", 4.0), "20210008": (2.3, "F", 0.0)})
        tk = r["thong_ke_xep_loai"]
        self.assertEqual([(tk[f"loai_{c}"]["so_luong"], tk[f"loai_{c}"]["ty_le"]) for c in "ABCDF"],
                         [(2, "25.0%"), (1, "12.5%"), (2, "25.0%"), (1, "12.5%"), (2, "25.0%")])
        self.ghep([("20210001", "THI_L1", 1.0)], 400)   # đã tổng hợp thì không sửa điểm thi

    # ---------- Bước 5 ----------
    def test_14_TC15_tra_lai(self):
        self.goi("gvg_an", "POST", f"{GD}/xac-nhan-gui-khoa", ma_phieu=P)
        for ly_do in ("", "   "):
            self.assertEqual(self.goi("khoa_cntt", "PUT", KHOA, 400, ma_phieu=P, xac_nhan=False, y_kien_khoa_duyet=ly_do)["error_code"], "ERR_EMPTY_REJECT_REASON")
        self.goi("khoa_cntt", "PUT", KHOA, ma_phieu=P, xac_nhan=False, y_kien_khoa_duyet="Kiểm tra lại điểm thi Lần 2 của 20210006.")
        p = self.phieu()
        self.assertEqual((p["phieu"]["trang_thai"], p["phieu"]["bi_tra_lai"], p["phieu"]["da_tong_hop_mon"]), ("Da_xet_dieu_kien", True, False))
        self.assertIsNone(self.sv("20210001")["tong_ket"])
        self.ghep([("20210006", "THI_L2", 7.5)])
        self.goi("gvg_an", "POST", f"{GD}/tong-hop-ket-qua-hoc-tap", ma_phieu=P)
        self.goi("gvg_an", "POST", f"{GD}/xac-nhan-gui-khoa", ma_phieu=P)

    def test_15_TC16_sai_vai_tro(self):
        self.ghep([("20210001", "THI_L1", 9.5)], 403, ten="gvg_an")
        self.goi("gvg_an", "PUT", KHOA, 403, ma_phieu=P, xac_nhan=True)
        self.goi("khoa_cokhi", "PUT", KHOA, 403, ma_phieu=P, xac_nhan=True)   # sai Khoa phụ trách
        self.goi("gvct_dung", "PUT", f"{GD}/diem-thuong-xuyen-dinh-ky", 403, ma_phieu=P, danh_sach_dau_diem=[])

    def test_16_TC14_ky_duyet(self):
        self.goi("khoa_cntt", "PUT", KHOA, ma_phieu=P, xac_nhan=True, y_kien_khoa_duyet="Đồng ý phê duyệt.")
        p = self.phieu("khoa_cntt")["phieu"]
        self.assertEqual((p["trang_thai"], p["ma_khoa_duyet"], p["bi_tra_lai"]), ("Khoa_da_duyet", "KCNTT", False))
        self.assertIsNotNone(p["ngay_khoa_duyet"])
        self.goi("pdt_admin", "POST", PDT, 400, ma_phieu=P, xac_nhan_khoa_so=True)   # chưa bàn giao Bước 6

    # ---------- Bước 6, 7 ----------
    def test_17_TC17_ban_giao(self):
        self.goi("gvg_lan", "POST", f"{GD}/gui-phieu-ve-phong-dtnckh", 403, ma_phieu=P)
        r = self.goi("gvg_an", "POST", f"{GD}/gui-phieu-ve-phong-dtnckh", ma_phieu=P, ghi_chu_ban_giao="Đã nộp bản gốc.")
        self.assertEqual(r["trang_thai_sau"], "Da_gui_Phong_DTNCKH")
        nk = self.goi("gvct_dung", "GET", f"/api/v1/nhat-ky/phieu/{P}")["nhat_ky"][0]
        self.assertEqual((nk["log_id"], nk["buoc_quy_trinh"]), (r["audit_log_id"], "Bước 6: Nhập điểm Môn học"))

    def test_18_TC21_sai_vai_tro_khoa_so(self):
        for ten in ("gvg_an", "khoa_cntt", "gvct_dung"):
            self.goi(ten, "POST", PDT, 403, ma_phieu=P, xac_nhan_khoa_so=True)

    def test_19_TC19_khoa_so(self):
        self.goi("pdt_admin", "POST", PDT, 400, ma_phieu=P)   # thiếu xác nhận
        self.goi("pdt_admin", "POST", PDT, ma_phieu=P, xac_nhan_khoa_so=True)
        p = self.phieu("pdt_admin")["phieu"]
        self.assertEqual((p["trang_thai"], p["is_locked"], p["ma_chuyen_vien_tong_hop"]), ("Da_tong_hop", True, "PDT01"))

    def test_20_TC20_chan_sua_sau_khoa_so(self):
        self.nhap(("20210001", "TX", 1, 10), http=409)
        self.ghep([("20210001", "THI_L1", 10)], 409)
        self.goi("khoa_cntt", "PUT", KHOA, 409, ma_phieu=P, xac_nhan=False, y_kien_khoa_duyet="x")
        self.assertEqual(self.goi("pdt_admin", "POST", PDT, 409, ma_phieu=P, xac_nhan_khoa_so=True)["error_code"], "ERR_SHEET_LOCKED")
        chan = "chk_chan_thao_tac_phieu_da_khoa_so"   # kể cả tài khoản quản trị CSDL cũng bị trigger chặn
        self.sql_bi_chan(f"UPDATE DAU_DIEM SET diem_so=10 WHERE ma_phieu='{P}'", chan)
        self.sql_bi_chan(f"DELETE FROM DAU_DIEM WHERE ma_phieu='{P}'", chan)
        self.sql_bi_chan(f"INSERT INTO DAU_DIEM (ma_phieu, ma_sv, ma_nha_giao, loai_diem, lan_kiem_tra, diem_so) VALUES ('{P}','20210001','GVG01','TX',2,10)", chan)
        self.sql_bi_chan(f"UPDATE KET_QUA_HOC_TAP SET diem_chu='A' WHERE ma_phieu='{P}'", chan)
        self.sql_bi_chan(f"DELETE FROM KET_QUA_HOC_TAP WHERE ma_phieu='{P}'", chan)
        self.sql_bi_chan(f"UPDATE PHIEU_KET_QUA_HOC_TAP SET is_locked=FALSE WHERE ma_phieu='{P}'", chan)
        self.sql_bi_chan(f"DELETE FROM PHIEU_KET_QUA_HOC_TAP WHERE ma_phieu='{P}'", chan)

    # ---------- Bước 10 ----------
    def test_22_TC22_xuat_excel(self):
        r = self.goi("pdt_admin", "GET", f"/api/v1/ho-so/xuat-excel?ma_phieu={P}")
        self.assertIn(f"BM03_{P}_{LOP}.xlsx", r.headers["Content-Disposition"])
        self.assertEqual(r.headers["X-Ma-Ho-So"], "HS-BM03-001")
        ws = openpyxl.load_workbook(io.BytesIO(r.data)).active
        o = [[c.value for c in h] for h in ws.iter_rows()]
        dau = next(i for i, h in enumerate(o) if h[0] == "TT")
        self.assertEqual([x for x in o[dau] if x], [
            "TT", "MSSV", "Họ và tên", "Điểm KT thường xuyên MH/MĐ", "Điểm KT định kỳ MH/MĐ", "Điểm TBC kiểm tra", "Điểm kiểm tra kết thúc MH/MĐ",
            "Điểm TK", "Điểm chữ", "Quy đổi sang điểm số", "Chữ ký SV", "Ghi chú"])
        giang = next(h for h in o if h[1] == "20210006")
        self.assertEqual(giang[7:12] + giang[13:], [6.0, 7.5, 6.9, "C", 2.0, "Thi lại Lần 2 (Lần 1: 3.0)"])
        self.assertIn("Loại A: 2 HS = 25.0%", [h[0] for h in o])

    def test_23_TC23_xuat_pdf(self):
        import pymupdf
        r = self.goi("pdt_admin", "GET", f"/api/v1/ho-so/xuat-pdf?ma_phieu={P}")
        chu = " ".join("".join(t.get_text() for t in pymupdf.open(stream=r.data)).split())
        for x in ("BM/QLĐ/ĐTNCKH/03", "PHIẾU GHI KẾT QUẢ HỌC TẬP", "Đặng Minh Hải", "Loại F: 2 HS = 25.0%", "TRƯỞNG KHOA", "GIÁO VIÊN GIẢNG", "khóa sổ ngày"):
            self.assertIn(x, chu)
        hs = self.phieu("pdt_admin")["ho_so"]
        self.assertEqual([(h["ma_ho_so"], h["dinh_dang"], h["thoi_han_luu_nam"]) for h in hs], [("HS-BM03-002", "PDF", 10), ("HS-BM03-001", "Excel", 10)])
        self.assertEqual(self.goi("khoa_cntt", "GET", "/api/v1/ho-so/tai-lai/HS-BM03-002").data, r.data)
        self.goi("khoa_cokhi", "GET", "/api/v1/ho-so/tai-lai/HS-BM03-002", 403)

    def test_24_TC24_nha_giao_cham_thi_khong_xuat(self):
        for d in ("excel", "pdf"):
            self.assertEqual(self.goi("gvct_dung", "GET", f"/api/v1/ho-so/xuat-{d}?ma_phieu={P}", 403)["error_code"], "ERR_FORBIDDEN_ARCHIVE")
        self.assertFalse(self.phieu("gvct_dung")["quyen"]["xuat_bm03"])
        self.goi("pdt_admin", "GET", f"/api/v1/ho-so/xuat-word?ma_phieu={P}", 400)
        self.goi("pdt_admin", "GET", "/api/v1/ho-so/xuat-pdf?ma_phieu=KHONG-CO", 404)

    def test_25_bm01_bm02(self):
        for bm in ("BM01", "BM02"):
            for d in ("excel", "pdf"):
                self.goi("gvg_an", "GET", f"/api/v1/ho-so/xuat-{d}?ma_phieu={P}&bieu_mau={bm}")
            self.goi("pdt_admin", "GET", f"/api/v1/ho-so/xuat-pdf?ma_phieu={P}&bieu_mau={bm}", 403)

    # ---------- Bổ sung ----------
    def test_30_lap_phieu_moi(self):
        self.goi("gvg_lan", "POST", f"{GD}/lap-phieu", 403, ma_phan_cong="PC-WEB2-HK1-2526")
        r = self.goi("gvg_an", "POST", f"{GD}/lap-phieu", ma_phan_cong="PC-WEB2-HK1-2526")
        self.assertEqual(len(self.phieu(ma=r["ma_phieu"])["sinh_vien"]), 10)
        self.assertEqual(self.goi("gvg_an", "POST", f"{GD}/lap-phieu", ma_phan_cong="PC-WEB2-HK1-2526")["ma_phieu"], r["ma_phieu"])

    def test_31_tai_khoan_ung_dung_it_quyen(self):
        for lenh in ("DELETE FROM AUDIT_LOGS", "UPDATE AUDIT_LOGS SET ghi_chu='x'", "DELETE FROM LUU_TRU_HO_SO", "UPDATE TAI_KHOAN SET trang_thai=0",
                     "DROP TRIGGER trg_chan_mo_khoa_phieu", "DELETE FROM PHIEU_KET_QUA_HOC_TAP"):
            with self.assertRaises(pymysql.MySQLError) as e:
                self.sql(lenh, quan_tri=False)
            self.assertIn(e.exception.args[0], (1142, 1143, 1227))

    def test_32_chen_ma_sql_va_cong_thuc(self):
        self.goi(None, "POST", "/api/v1/auth/login", 401, ten_dang_nhap="' OR 1=1 -- ", mat_khau="x")
        self.goi("pdt_admin", "GET", "/api/v1/phieu/x'%20OR%20'1'='1", 404)
        self.goi("gvg_an", "PUT", KHOA, 403)
        self.goi("khoa_cntt", "PUT", KHOA, 400, ma_phieu=["a"])

    def test_33_khoa_tai_khoan_co_hieu_luc_ngay(self):
        self.sql("UPDATE TAI_KHOAN SET trang_thai=FALSE WHERE ten_dang_nhap='gvct_hoa'")
        self.goi("gvct_hoa", "GET", "/api/v1/phieu", 401)
        self.sql("UPDATE TAI_KHOAN SET trang_thai=TRUE WHERE ten_dang_nhap='gvct_hoa'")

    def test_33b_doi_mat_khau(self):
        doi = lambda cu, moi, http=200: self.goi("gvct_hoa", "POST", "/api/v1/auth/doi-mat-khau", http, mat_khau_cu=cu, mat_khau_moi=moi)
        self.assertEqual(doi("sai", "MatKhauMoi2026", 400)["error_code"], "ERR_SAI_MAT_KHAU")
        for yeu in ("ngan1", "khongcoso", "12345678", "a1" * 40, None):
            doi(MAT_KHAU_MAU, yeu, 400)
        doi(MAT_KHAU_MAU, MAT_KHAU_MAU, 400)
        self.goi(None, "POST", "/api/v1/auth/doi-mat-khau", 401, mat_khau_cu="x", mat_khau_moi="y")
        moi = doi(MAT_KHAU_MAU, "MatKhauMoi2026")["token"]
        self.goi("gvct_hoa", "GET", "/api/v1/phieu", 401)   # phiên cũ hết hiệu lực
        self.tk["gvct_hoa"] = moi
        self.goi("gvct_hoa", "GET", "/api/v1/phieu")
        self.goi(None, "POST", "/api/v1/auth/login", 401, ten_dang_nhap="gvct_hoa", mat_khau=MAT_KHAU_MAU)
        self.goi(None, "POST", "/api/v1/auth/login", ten_dang_nhap="gvct_hoa", mat_khau="MatKhauMoi2026")
        self.goi("gvg_lan", "GET", "/api/v1/phieu")   # không ảnh hưởng người khác

    def test_34_hai_nguoi_cung_xuat_ho_so(self):
        from concurrent.futures import ThreadPoolExecutor
        app = self.c.application

        def xuat(_):
            r = app.test_client().get(f"/api/v1/ho-so/xuat-excel?ma_phieu={P}", headers={"Authorization": f"Bearer {self.tk['pdt_admin']}"})
            return r.status_code, r.headers.get("X-Ma-Ho-So")
        with ThreadPoolExecutor(6) as ex:
            kq = list(ex.map(xuat, range(6)))
        self.assertEqual({s for s, _ in kq}, {200})
        self.assertEqual(len({m for _, m in kq}), 6)

    def test_35_hai_nguoi_cung_khoa_so(self):
        from concurrent.futures import ThreadPoolExecutor
        app = self.c.application
        with ThreadPoolExecutor(4) as ex:
            kq = list(ex.map(lambda _: app.test_client().post(PDT, json={"ma_phieu": "PKQ-VKT-01", "xac_nhan_khoa_so": True},
                                                              headers={"Authorization": f"Bearer {self.tk['pdt_admin']}"}).status_code, range(4)))
        self.assertEqual(sorted(kq), [200, 409, 409, 409])

    def test_36_sao_luu_phuc_hoi(self):
        ten = cau_hinh.ten_csdl()
        truoc = self.sql("SELECT COUNT(*) n, SUM(diem_so) t FROM DAU_DIEM")
        kho = cau_hinh.KHO_HO_SO / ten
        doc_kho = lambda: {t.name: t.read_bytes() for t in kho.iterdir()}
        tep_truoc = doc_kho()
        tep = cong_cu.sao_luu(ten)
        self.sql("DELETE FROM LUU_TRU_HO_SO")
        (kho / "HS-BM03-001.xlsx").write_bytes(b"tep bi ghi de")
        cong_cu.phuc_hoi(tep, ten)
        self.assertEqual(doc_kho(), tep_truoc)   # tệp hồ sơ trở về đúng như lúc sao lưu
        self.assertEqual(self.sql("SELECT COUNT(*) n, SUM(diem_so) t FROM DAU_DIEM"), truoc)
        self.assertEqual(self.sql("SELECT COUNT(*) n FROM LUU_TRU_HO_SO")[0]["n"], 8)
        self.assertEqual(len(self.sql("SHOW TRIGGERS")), 10)
        self.nhap(("20210001", "TX", 1, 10), http=409)
        cong_cu.cat_kho(ten)   # nạp lại dữ liệu thì kho cũ được cất riêng, không mất tệp
        self.assertFalse(kho.exists())
        self.assertTrue(any((d / "HS-BM03-001.xlsx").exists() for d in cau_hinh.KHO_HO_SO.glob(f"{ten}_cu_*")))
        for d in cau_hinh.KHO_HO_SO.glob(f"{ten}_cu_*"):
            shutil.rmtree(d)
        for t in cong_cu.SAO_LUU.glob(f"{ten}_*"):
            t.unlink()

    def test_37_quan_ly_sinh_vien(self):
        url, moi = "/api/v1/sinh-vien", "PKQ-WEB2-HK1-2526"   # phiếu còn ở Bước 1 (lập ở test_30)
        ho_so = {"ho_dem": "  Lê   Văn ", "ten_sv": "Mới", "ngay_sinh": "2004-05-06"}
        them = lambda ma, lop, http=200, ten="pdt_admin", **k: self.goi(ten, "POST", url, http, **{**ho_so, "ma_sv": ma, "ma_lop": lop, **k})
        dem = lambda ma: (len((d := self.phieu("pdt_admin", ma))["sinh_vien"]), d["phieu"]["si_so"])
        for ten in ("gvg_an", "gvct_dung", "khoa_cntt"):
            self.goi(ten, "GET", url, 403)
            them("20219999", "C22-CNTT2", 403, ten)
        self.assertEqual(them("20210101", "C22-CNTT1", 409)["error_code"], "ERR_TRUNG_MA_SV")
        them("2021 1", "C22-CNTT2", 400)
        them("20219999", "KHONG-CO", 404)
        them("20219999", "C22-CNTT2", 400, ten_sv=" ")
        them("20219999", "C22-CNTT2", 400, ngay_sinh="31/12/2004")

        truoc = {m: dem(m) for m in (P, "PKQ-CSDL-01", moi)}
        them("20219998", "C22-CNTT1")
        them("20219999", "C22-CNTT2")
        self.assertEqual(dem(P), truoc[P])                          # phiếu đã khóa sổ
        self.assertEqual(dem("PKQ-CSDL-01"), truoc["PKQ-CSDL-01"])  # phiếu đã chốt danh sách
        self.assertEqual(dem(moi), (truoc[moi][0] + 1, truoc[moi][1] + 1))
        self.assertEqual(self.sql("SELECT si_so FROM LOP_HOC WHERE ma_lop='C22-CNTT2'")[0]["si_so"], 11)

        sv = self.goi("pdt_admin", "GET", url + "?ma_lop=C22-CNTT2")["sinh_vien"][-1]
        self.assertEqual((sv["ma_sv"], sv["ho_dem"], sv["ngay_sinh"]), ("20219999", "Lê Văn", "2004-05-06"))
        sua = lambda ma, tt, http=200: self.goi("pdt_admin", "PUT", f"{url}/{ma}", http, **ho_so, trang_thai_hoc_tap=tt)
        sua("20219999", "Nghỉ", 400)
        sua("99999999", "Thôi học", 404)
        sua("20219999", "Thôi học")
        self.assertEqual(dem(moi), truoc[moi])
        sua("20210101", "Thôi học")   # đã có trong phiếu chốt thì vẫn còn ở đó
        self.assertEqual(dem("PKQ-CSDL-01"), truoc["PKQ-CSDL-01"])
        for lenh in ("DELETE FROM SINH_VIEN", "UPDATE SINH_VIEN SET ma_lop='C22-CK1'", "DELETE FROM LOP_HOC"):
            with self.assertRaises(pymysql.MySQLError):
                self.sql(lenh, quan_tri=False)


class QuyTac(unittest.TestCase):
    def test_lam_tron_va_quy_doi(self):
        D = Decimal
        self.assertEqual(qt.tinh_tbc([D("5")], [D("4.9")]), D("4.9"))          # 4,933
        self.assertEqual(qt.tinh_tbc([D("4.9")], [D("5")]), D("5.0"))          # 4,967
        self.assertEqual(qt.tinh_tbc([D("6"), D("8")], [D("8")]), D("7.7"))
        self.assertEqual(qt.lam_tron_1(qt.Fraction(845, 100)), D("8.5"))       # nửa thì làm tròn lên
        self.assertIsNone(qt.tinh_tbc([], [D("5")]))
        for tk, chu in (("8.5", "A"), ("8.4", "B"), ("7.0", "B"), ("6.9", "C"), ("5.5", "C"), ("5.4", "D"), ("4.0", "D"), ("3.9", "F"), ("0", "F")):
            self.assertEqual(qt.quy_doi(D(tk))[0], chu)


if __name__ == "__main__":
    unittest.main(verbosity=2)
