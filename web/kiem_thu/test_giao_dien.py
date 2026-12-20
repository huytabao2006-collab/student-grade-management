"""Kiểm thử giao diện bằng trình duyệt Edge thật: đi hết 7 bước bằng 4 vai trò như người dùng.
Cần thêm: pip install playwright (dùng Edge có sẵn của Windows). Chạy: python test_giao_dien.py [THƯ MỤC LƯU ẢNH]"""
import os
import sys
import threading
from pathlib import Path

os.environ["QLD_CSDL"] = "quan_ly_diem_kiem_thu"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

import cau_hinh
import cong_cu
from app import tao_app
from csdl.du_lieu_mau import MAT_KHAU_MAU

ANH = Path(sys.argv[1]) if len(sys.argv) > 1 else None
P = "PKQ-WEB-01"

cong_cu.bat_mysql()
cong_cu.tao_csdl(cau_hinh.ten_csdl())
may_chu = make_server("127.0.0.1", 0, tao_app(), threaded=True)
threading.Thread(target=may_chu.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{may_chu.server_port}"

with sync_playwright() as pw:
    edge = pw.chromium.launch(channel="msedge")
    t = edge.new_page(viewport={"width": 1440, "height": 1000})
    loi_js = []
    t.on("pageerror", lambda e: loi_js.append(str(e)))
    t.on("console", lambda m: loi_js.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)

    def chup(ten):
        if ANH:
            t.screenshot(path=ANH / f"{ten}.png", full_page=True)

    def vao(ten, mo=True):
        if t.locator("#nut-dang-xuat").is_visible():
            t.click("#nut-dang-xuat")
        t.fill("#ten-dang-nhap", ten)
        t.fill("#mat-khau", MAT_KHAU_MAU)
        t.click("#man-dang-nhap button")
        t.wait_for_selector("#man-danh-sach:not(.hidden)")
        if mo:
            t.click(f'[data-viec=mo][data-ma="{P}"]')
            t.wait_for_selector("#man-phieu:not(.hidden)")

    def bam(viec, dong_y=None):
        t.click(f"[data-viec={viec}]")
        if dong_y is not None:
            t.click("#ht-dong-y" if dong_y else "#hop-thoai button[value=huy]")

    bao = lambda chu: expect(t.locator("#thong-bao")).to_contain_text(chu)
    o = lambda i, loai, j=0: t.locator(f'input[data-i="{i}"][data-loai="{loai}"][data-j="{j}"]')
    tt = lambda chu: expect(t.locator(".fsm-step[aria-current]")).to_contain_text(chu)

    t.goto(URL)
    t.fill("#ten-dang-nhap", "gvg_an")
    t.fill("#mat-khau", "sai")
    t.click("#man-dang-nhap button")
    bao("không đúng")
    chup("01_dang_nhap")

    vao("gvct_dung")
    expect(t.locator("#ly-do-khoa")).to_contain_text("chưa chốt danh sách dự thi")
    chup("02b_ly_do_khoa")
    vao("khoa_cntt")
    expect(t.locator("#ly-do-khoa")).to_contain_text("Chưa ký duyệt được")
    vao("gvg_lan", mo=False)
    t.click("#nut-doi-mat-khau")
    t.fill("#mk-cu", MAT_KHAU_MAU)
    t.fill("#mk-moi", "MatKhauMoi2026")
    t.fill("#mk-lai", "khac")
    t.click("#form-mat-khau [type=submit]")
    expect(t.locator("#mk-loi")).to_contain_text("không giống nhau")
    chup("02c_doi_mat_khau")
    t.fill("#mk-lai", "MatKhauMoi2026")
    t.click("#form-mat-khau [type=submit]")
    bao("Đổi mật khẩu thành công")
    t.click("[data-viec=mo]")   # phiên hiện tại vẫn dùng tiếp được
    t.wait_for_selector("#man-phieu:not(.hidden)")

    # Bước 1
    vao("gvg_an", mo=False)
    chup("02_danh_sach")
    t.click(f'[data-viec=mo][data-ma="{P}"]')
    o(2, "TX").fill("11.5")
    bao("Điểm không hợp lệ")
    expect(t.locator("[data-viec=luu-diem]")).to_be_disabled()
    chup("03_loi_nhap_diem")
    o(2, "TX").fill("abc")
    expect(o(2, "TX")).to_have_class("score-input loi")
    o(2, "TX").fill("8")
    o(2, "TX").press("Enter")
    expect(o(3, "TX")).to_be_focused()
    expect(o(2, "TX")).to_have_value("8.0")
    expect(t.locator("#thong-bao")).to_be_hidden()
    expect(t.locator("#man-phieu tbody tr").nth(2).locator(".o-tbc")).to_have_text("7.3")
    expect(t.locator("#man-phieu tbody tr").nth(1).locator(".badge-fail")).to_be_visible()

    # mất mạng thì báo lỗi và giữ điểm đang nhập
    t.route("**/api/v1/**", lambda r: r.abort())
    bam("luu-diem")
    bao("Không thể kết nối đến máy chủ! Dữ liệu chưa được lưu")
    expect(o(2, "TX")).to_have_value("8.0")
    t.unroute("**/api/v1/**")

    # hết phiên khi đang gõ: điểm không mất, đăng nhập lại thì lưu tiếp
    o(3, "TX", 1).fill("9")
    t.evaluate("token = 'het-han'")
    bam("luu-diem")
    t.click("#dnl-huy")
    bao("Điểm vừa gõ vẫn còn trên màn hình")
    expect(o(3, "TX", 1)).to_have_value("9.0")
    bam("luu-diem")
    t.fill("#dnl-mat-khau", "sai")
    t.click("#form-dang-nhap-lai [type=submit]")
    expect(t.locator("#dnl-loi")).to_contain_text("không đúng")
    t.fill("#dnl-mat-khau", MAT_KHAU_MAU)
    chup("03b_dang_nhap_lai")
    t.click("#form-dang-nhap-lai [type=submit]")
    xong = t.locator("#thong-bao.alert-ok")   # chờ thông báo hiện thật, không đọc chữ cũ đang ẩn
    expect(xong).to_be_visible()
    expect(o(3, "TX", 1)).to_have_value("9.0")
    o(3, "TX", 1).fill("")   # trả lại như cũ để số liệu các bước sau không đổi
    bam("luu-diem")
    expect(xong).to_be_visible()

    # Bước 2
    bam("xet-thi")
    bao("Còn 1 sinh viên")
    expect(o(7, "TX")).to_have_class("score-input thieu")
    chup("04_thieu_diem")
    o(7, "TX").fill("5,5")
    o(7, "TX").press("Tab")
    expect(o(7, "TX")).to_have_value("5.5")
    o(7, "DK").fill("6")
    bam("ve-danh-sach", False)   # còn điểm chưa lưu: chọn Hủy thì ở lại
    expect(o(7, "DK")).to_have_value("6.0")
    bam("xet-thi")
    bao("7 Đạt, 1 Không đạt")
    chup("05_xet_dieu_kien")
    bam("chot", True)
    bao("Chốt danh sách điều kiện dự thi thành công")
    expect(o(0, "TX")).to_be_disabled()
    tt("Da_xet_dieu_kien")

    # Bước 4
    vao("gvct_dung")
    expect(t.locator("#man-phieu tbody tr").nth(1).locator("input.banned").first).to_be_disabled()
    for i, d in {0: "9.5", 2: "8", 3: "6", 4: "4.5", 5: "3", 6: "9", 7: "0"}.items():
        o(i, "THI_L1").fill(d)
    o(5, "THI_L2").fill("7.5")
    t.locator('input[data-i="7"][data-loai="ghi_chu"]').fill("Vắng thi")
    chup("06_ghep_diem_thi")
    bam("ghep")
    bao("ghép điểm thi kết thúc Môn học thành công")
    vao("gvg_an")
    bam("tong-hop")
    bao("Tổng hợp kết quả học tập Môn học hoàn tất")
    expect(t.locator(".stat-card").first).to_contain_text("25.0%")
    chup("07_tong_hop")
    bam("xac-nhan", True)
    bao("chuyển lên Khoa chuyên môn")

    # Bước 5
    vao("khoa_cntt")
    bam("tra-lai")
    bao("Vui lòng nhập rõ lý do")
    t.fill("#y-kien", "Kiểm tra lại <b>điểm thi</b> Lần 2 của 20210006.")
    chup("08_khoa_ky_duyet")
    bam("tra-lai")
    bao("đã trả lại phiếu")
    vao("gvct_dung")
    expect(t.locator(".alert-warn")).to_contain_text("<b>điểm thi</b>")
    chup("09_bi_tra_lai")
    bam("ghep")
    vao("gvg_an")
    bam("tong-hop")
    bao("hoàn tất")
    bam("xac-nhan", True)
    bao("chuyển lên Khoa")
    vao("khoa_cntt")
    bam("duyet", True)
    bao("đã ký duyệt điểm Môn học thành công")

    # Bước 6, 7, 10
    vao("gvg_an")
    chup("10_ban_giao")
    bam("ban-giao", True)
    bao("đã xác nhận bàn giao")
    vao("pdt_admin")
    bam("khoa-so", False)
    tt("Da_gui_Phong_DTNCKH")
    bam("khoa-so", True)
    bao("khóa sổ vĩnh viễn thành công")
    expect(t.locator(".locked-banner")).to_contain_text("ĐÃ KHÓA SỔ VĨNH VIỄN")
    for d, duoi in (("excel", "xlsx"), ("pdf", "pdf")):
        with t.expect_download() as tai:
            t.click(f"[data-ma=xuat-{d}]:not([data-bm])")
        assert tai.value.suggested_filename == f"BM03_{P}_C22-CNTT1.{duoi}", tai.value.suggested_filename
        bao(f".{duoi} và lưu vào hồ sơ HS-BM03-")   # chờ đúng thông báo của định dạng này
    bam("thu-sua")
    bao("409: Từ chối thao tác")
    chup("11_khoa_so")
    vao("gvct_dung")
    expect(t.locator("[data-ma=xuat-pdf]")).to_have_count(0)
    bam("thu-sua")
    bao("409")

    # tải lại trang vẫn giữ phiên; đăng xuất thì hết phiên
    t.reload()
    t.wait_for_selector("#man-danh-sach:not(.hidden)")
    t.click("#nut-dang-xuat")
    t.reload()
    expect(t.locator("#man-dang-nhap")).to_be_visible()
    vao("pdt_admin", mo=False)
    chup("12_danh_sach_phong")

    # Phòng ĐT&NCKH quản lý sinh viên
    bam("sinh-vien")
    t.wait_for_selector("#man-sinh-vien:not(.hidden)")
    t.select_option("#chon-lop", "C22-CNTT2")
    expect(t.locator("#man-sinh-vien tbody tr")).to_have_count(10)
    bam("sv-them")
    for o_nhap, gia_tri in (("ma", "20210101"), ("ho-dem", "Lê Văn"), ("ten", "Mới"), ("ngay-sinh", "2004-05-06")):
        t.fill(f"#sv-{o_nhap}", gia_tri)
    t.click("#form-sinh-vien [type=submit]")
    expect(t.locator("#sv-loi")).to_contain_text("đã có ở lớp C22-CNTT2")
    t.fill("#sv-ma", "20210111")
    t.click("#form-sinh-vien [type=submit]")
    bao("Đã thêm sinh viên Lê Văn Mới")
    expect(t.locator("#man-sinh-vien tbody tr")).to_have_count(11)
    t.click('[data-viec=sv-sua][data-ma="20210111"]')
    expect(t.locator("#sv-ten")).to_have_value("Mới")
    t.select_option("#sv-trang-thai", "Thôi học")
    chup("13_sua_sinh_vien")
    t.click("#form-sinh-vien [type=submit]")
    expect(t.locator('#man-sinh-vien tr[data-sv="20210111"]')).to_contain_text("Thôi học")
    chup("14_quan_ly_sinh_vien")
    bam("ve-danh-sach")
    expect(t.locator("#man-danh-sach")).to_be_visible()
    assert not loi_js, loi_js
    edge.close()
may_chu.shutdown()
print("Giao diện: đạt, đi hết 7 bước.")
