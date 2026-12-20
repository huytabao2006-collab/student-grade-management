"""Hệ thống quản lý điểm học tập - Trường Cao đẳng Công nghiệp Thái Nguyên.
Kiến trúc 3 tầng: View (view/) -> Controller (controller/, REST /api/v1) -> DAO (dao/) -> MySQL."""
import datetime as dt
import logging
from decimal import Decimal

import pymysql
from flask import Flask, jsonify, request
from flask.json.provider import DefaultJSONProvider
from werkzeug.exceptions import HTTPException

import cau_hinh
from controller import (auth_controller, cham_thi_controller, giang_day_controller, ho_so_controller, khoa_controller,
                        phieu_controller, phong_controller, sinh_vien_controller)
from nghiep_vu.loi import LoiNghiepVu


def _json_mac_dinh(o):
    if isinstance(o, Decimal):
        return float(o)
    if isinstance(o, dt.datetime):
        return o.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(o, dt.date):
        return o.isoformat()
    raise TypeError(f"Không chuyển được {type(o).__name__} sang JSON")


class JSONTiengViet(DefaultJSONProvider):
    ensure_ascii = False
    sort_keys = False
    default = staticmethod(_json_mac_dinh)


def loi_json(http, ma, tin, **them):
    return jsonify(success=False, error_code=ma, message=tin, **them), http


def tao_app():
    app = Flask(__name__, static_folder="view", static_url_path="/view")
    app.json = JSONTiengViet(app)
    app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
    for m in (auth_controller, phieu_controller, giang_day_controller, cham_thi_controller, khoa_controller, phong_controller, ho_so_controller,
              sinh_vien_controller):
        app.register_blueprint(m.bp)

    @app.get("/")
    def trang_chu():
        return app.send_static_file("index.html")

    @app.errorhandler(LoiNghiepVu)
    def loi_nghiep_vu(e):
        return loi_json(e.http, e.error_code, e.message, **e.them)

    @app.errorhandler(pymysql.MySQLError)
    def loi_csdl(e):
        ma, tin = (e.args + (0, ""))[:2]
        if ma == 3819 and "chk_chan_thao_tac_phieu_da_khoa_so" in str(tin):   # trigger khóa sổ / chống thi chui
            return loi_json(409, "ERR_SHEET_LOCKED", "Từ chối thao tác! CSDL chặn thay đổi trên phiếu điểm đã khóa sổ.",
                            trigger_guard="chk_chan_thao_tac_phieu_da_khoa_so")
        logging.exception("Lỗi CSDL")
        if ma in (2003, 2006, 2013):
            return loi_json(503, "ERR_CSDL", "Không kết nối được cơ sở dữ liệu. Vui lòng thử lại sau.")
        if ma in (1062, 1205, 1213):
            return loi_json(409, "ERR_XUNG_DOT", "Có người khác đang thao tác trên phiếu này. Vui lòng tải lại trang.")
        return loi_json(500, "ERR_INTERNAL", "Máy chủ gặp lỗi khi xử lý dữ liệu.")

    @app.errorhandler(HTTPException)
    def loi_http(e):
        tin = {404: "Không tìm thấy địa chỉ yêu cầu.", 405: "Phương thức HTTP không được hỗ trợ ở địa chỉ này."}
        return loi_json(e.code, f"ERR_HTTP_{e.code}", tin.get(e.code, e.description))

    @app.errorhandler(Exception)
    def loi_khac(e):
        logging.exception("Lỗi máy chủ")
        return loi_json(500, "ERR_INTERNAL", "Máy chủ gặp lỗi. Vui lòng thử lại.")

    @app.after_request
    def tieu_de_bao_mat(r):
        r.headers["Content-Security-Policy"] = ("default-src 'self'; img-src 'self' data:; "
                                                "frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        r.headers["X-Content-Type-Options"] = "nosniff"
        r.headers["Cache-Control"] = "no-store" if request.path.startswith("/api/") else "no-cache"
        return r

    return app


if __name__ == "__main__":
    from waitress import serve
    logging.basicConfig(level=logging.WARNING)
    cau_hinh.doc()
    print(f"Hệ thống đang chạy tại http://localhost:{cau_hinh.CONG_WEB} (đóng cửa sổ này để dừng)", flush=True)
    serve(tao_app(), host="127.0.0.1", port=cau_hinh.CONG_WEB, threads=8)
