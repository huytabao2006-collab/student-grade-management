"""Dựng tệp PDF A4 dọc từ lưới ô của bieu_mau.mau. Dùng phông Times New Roman có sẵn của Windows."""
import io
import os
from html import escape
from pathlib import Path

from reportlab.lib.colors import HexColor, black
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Table

_PHONG = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
for _ten, _tep in (("TNR", "times.ttf"), ("TNR-B", "timesbd.ttf"), ("TNR-I", "timesi.ttf"), ("TNR-BI", "timesbi.ttf")):
    pdfmetrics.registerFont(TTFont(_ten, str(_PHONG / _tep)))
pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I", boldItalic="TNR-BI")

LE = 22


def _doan(chu, kieu="", co=12):
    noi = f"<b>{escape(chu[0])}:</b> {escape(chu[1])}" if isinstance(chu, tuple) else escape(str(chu)).replace("\n", "<br/>")
    if "b" in kieu:
        noi = f"<b>{noi}</b>"
    if "i" in kieu:
        noi = f"<i>{noi}</i>"
    return Paragraph(noi, ParagraphStyle(
        "o", fontName="TNR", fontSize=co, leading=co * 1.18, textColor=HexColor("#C00000") if "đ" in kieu else black,
        alignment=TA_CENTER if "c" in kieu else TA_RIGHT if "r" in kieu else TA_LEFT))


def _luoi(khoi, rong):
    if not khoi:
        return []
    bang, kieu = [], [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 1), ("RIGHTPADDING", (0, 0), (-1, -1), 1),
                      ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]
    for r, (_, cac_o) in enumerate(khoi):
        hang = [""] * len(rong)
        for c1, c2, chu, k in cac_o:
            hang[c1] = _doan(chu, k, 17 if "T" in k else 11.5)
            kieu.append(("SPAN", (c1, r), (c2, r)))
        bang.append(hang)
    return [Table(bang, colWidths=rong, rowHeights=[cao for cao, _ in khoi], style=kieu)]


def xuat(m):
    ty_le = (A4[0] - 2 * LE) / sum(m["rong"])
    rong = [r * ty_le for r in m["rong"]]
    n = m["so_dong_tieu_de"]
    bang = [[""] * len(rong) for _ in range(n)]
    kieu = [("GRID", (0, 0), (-1, -1), 0.5, black), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    for r, c, rs, cs, chu, k in m["tieu_de_bang"]:
        bang[r][c] = _doan(chu, k + "c", 8.8)
        kieu.append(("SPAN", (c, r), (c + cs - 1, r + rs - 1)))
    for d in m["dong"]:
        bang.append([_doan(v, "" if c in m["cot_trai"] else "c", 10) for c, v in enumerate(d)])
    ra = io.BytesIO()
    SimpleDocTemplate(ra, pagesize=A4, leftMargin=LE, rightMargin=LE, topMargin=24, bottomMargin=24, title=m["ten_trang"],
                      author="Trường Cao đẳng Công nghiệp Thái Nguyên").build(
        [*_luoi(m["dau"], rong), Table(bang, colWidths=rong, repeatRows=n, style=kieu), KeepTogether(_luoi(m["chan"], rong))])
    return ra.getvalue()
