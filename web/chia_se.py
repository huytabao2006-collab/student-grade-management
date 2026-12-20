"""Mở web cho máy khác qua link tạm (Cloudflare Tunnel) kèm mã QR. Chạy bằng chia_se_link.bat [mật khẩu demo mới].
Web vẫn chỉ nghe 127.0.0.1; cloudflared trên máy này nối ra Cloudflare rồi chuyển yêu cầu về."""
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import urllib.request

import bcrypt
import segno

import cau_hinh as ch
import cong_cu
from csdl.du_lieu_mau import MAT_KHAU_MAU

CLOUDFLARED = ch.GOC / "cloudflared.exe"
NGUON = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"
TRANG_QR = ch.GOC / "link_qr.html"


def dat_mat_khau_demo(moi=None):
    """Mật khẩu mẫu được công khai trên GitHub nên phải đổi trước khi mở ra Internet.
    Chỉ đổi tài khoản còn dùng mật khẩu mẫu hoặc mật khẩu demo cũ; mật khẩu người dùng tự đổi thì giữ nguyên."""
    cau_hinh = ch.doc()
    cu = cau_hinh.get("mat_khau_demo")
    if moi and (len(moi) < 8 or len(moi.encode()) > 72 or moi == MAT_KHAU_MAU
                or not any(c.isalpha() for c in moi) or not any(c.isdigit() for c in moi)):
        raise SystemExit("Mật khẩu demo phải từ 8 ký tự, gồm cả chữ và số, và khác mật khẩu mẫu.")
    demo = moi or cu or f"cdcn{secrets.randbelow(10 ** 6):06d}"
    kn = cong_cu.ket_noi_quan_tri(ch.CSDL_CHINH)
    with kn.cursor() as cur:
        cur.execute("SELECT ten_dang_nhap, mat_khau_bam FROM TAI_KHOAN")
        can_doi = [d["ten_dang_nhap"] for d in cur.fetchall()
                   if any(m and m != demo and bcrypt.checkpw(m.encode(), d["mat_khau_bam"].encode()) for m in (MAT_KHAU_MAU, cu))]
        if can_doi:
            print("Đã sao lưu trước khi đổi mật khẩu:", cong_cu.sao_luu())
        for ten in can_doi:
            cur.execute("UPDATE TAI_KHOAN SET mat_khau_bam=%s WHERE ten_dang_nhap=%s",
                        (bcrypt.hashpw(demo.encode(), bcrypt.gensalt(10)).decode(), ten))
    kn.close()
    if demo != cu:
        ch.TEP_CAU_HINH.write_text(json.dumps({**cau_hinh, "mat_khau_demo": demo}, indent=2), encoding="utf-8")
    return demo


def tai_cloudflared():
    if CLOUDFLARED.exists():
        return
    print("Tải cloudflared (chỉ lần đầu)...")
    tam = CLOUDFLARED.with_suffix(".tam")
    urllib.request.urlretrieve(NGUON, tam)
    tam.replace(CLOUDFLARED)


def chay_web():
    from waitress import serve

    from app import tao_app
    threading.Thread(target=serve, args=(tao_app(),), kwargs={"host": "127.0.0.1", "port": ch.CONG_WEB, "threads": 8}, daemon=True).start()
    threading.Thread(target=cong_cu._sao_luu_dinh_ky, daemon=True).start()


def ghi_trang_qr(link):
    qr = segno.make(link, error="m").svg_inline(scale=12, border=4)
    TRANG_QR.write_text(f'<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><title>Mã QR vào web quản lý điểm</title>'
                        f'<body style="font-family:Segoe UI,sans-serif;text-align:center"><h2>Quét để vào Hệ thống quản lý điểm</h2>'
                        f'{qr}<p style="font-size:22px"><a href="{link}">{link}</a></p>', encoding="utf-8")


def chia_se():
    ch.doc()
    if cong_cu.cong_mo(ch.CONG_WEB):
        raise SystemExit("Web đang chạy ở cửa sổ khác. Hãy đóng cửa sổ chay_web.bat rồi chạy lại.")
    cong_cu.bat_mysql()
    with cong_cu.ket_noi_quan_tri().cursor() as cur:
        cong_cu.cap_quyen(cur, ch.CSDL_CHINH)
    demo = dat_mat_khau_demo(next((a for a in sys.argv[1:] if not a.startswith("--")), None))
    tai_cloudflared()
    chay_web()
    print("Đang xin link từ Cloudflare...", flush=True)
    duong_ham = subprocess.Popen([str(CLOUDFLARED), "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{ch.CONG_WEB}"],
                                 cwd=ch.GOC, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                 encoding="utf-8", errors="replace")
    link, da_bao = None, False
    try:
        with (ch.GOC / "cloudflared.log").open("w", encoding="utf-8") as nhat_ky:
            for dong in duong_ham.stderr:
                nhat_ky.write(dong)
                nhat_ky.flush()
                thay = re.search(r"https://(?!api\.)[a-z0-9-]+\.trycloudflare\.com", dong)
                link = link or (thay and thay[0])
                if link and not da_bao and "Registered tunnel connection" in dong:
                    da_bao = True
                    ghi_trang_qr(link)
                    print(f"\n  Link:      {link}\n  Mật khẩu:  {demo}  (đăng nhập trên máy này cũng dùng mật khẩu này)\n"
                          f"  Mã QR:     {TRANG_QR}\n\nĐóng cửa sổ này để dừng web và hủy link.", flush=True)
                    if "--khong-mo-trinh-duyet" not in sys.argv:
                        os.startfile(TRANG_QR)
    finally:
        duong_ham.terminate()
    raise SystemExit(f"Mất đường nối tới Cloudflare. Kiểm tra Internet rồi chạy lại; chi tiết trong {ch.GOC / 'cloudflared.log'}")


if __name__ == "__main__":
    try:
        chia_se()
    except KeyboardInterrupt:
        pass
