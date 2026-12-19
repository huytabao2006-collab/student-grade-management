"""Dựng tệp Excel từ lưới ô của bieu_mau.mau."""
import io

from openpyxl import Workbook
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.styles import Alignment, Border, Font, Side
from openpyxl.utils import get_column_letter

PHONG, NET = "Times New Roman", Side(style="thin")
KHUNG = Border(left=NET, right=NET, top=NET, bottom=NET)


def _so_neu_duoc(v):
    """Điểm đơn lẻ ghi dạng số để dùng tiếp được trong Excel; chuỗi khác giữ nguyên."""
    try:
        return float(v) if isinstance(v, str) and "." in v else v
    except ValueError:
        return v


def xuat(m):
    wb = Workbook()
    ws = wb.active
    ws.title = m["ten_trang"]
    so_cot = len(m["rong"])
    for i, r in enumerate(m["rong"], 1):
        ws.column_dimensions[get_column_letter(i)].width = r / 4.6
    hang = 0

    def luoi(khoi):
        nonlocal hang
        for cao, cac_o in khoi:
            hang += 1
            ws.row_dimensions[hang].height = cao
            for c1, c2, chu, kieu in cac_o:
                co = 16 if "T" in kieu else 11
                o = ws.cell(hang, c1 + 1)
                o.font = Font(name=PHONG, size=co, bold="b" in kieu, italic="i" in kieu, color="C00000" if "đ" in kieu else "000000")
                if isinstance(chu, tuple):
                    o.value = CellRichText(TextBlock(InlineFont(rFont=PHONG, sz=co, b=True), chu[0] + ": "), TextBlock(InlineFont(rFont=PHONG, sz=co), chu[1] or " "))
                else:
                    o.value = chu
                    o.data_type = "s"   # không để Excel hiểu nội dung nhập tay thành công thức
                o.alignment = Alignment(horizontal="center" if "c" in kieu else "right" if "r" in kieu else "left", vertical="center")
                if c2 > c1:
                    ws.merge_cells(start_row=hang, start_column=c1 + 1, end_row=hang, end_column=c2 + 1)

    luoi(m["dau"])
    goc, n = hang + 1, m["so_dong_tieu_de"]
    for r in range(n):
        ws.row_dimensions[goc + r].height = {1: [36], 2: [78, 32], 3: [40, 40, 32]}[n][r]
        for c in range(so_cot):
            ws.cell(goc + r, c + 1).border = KHUNG
    for r, c, rs, cs, chu, kieu in m["tieu_de_bang"]:
        o = ws.cell(goc + r, c + 1, chu)
        o.font = Font(name=PHONG, size=10, bold="b" in kieu, italic="i" in kieu)
        o.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        if rs > 1 or cs > 1:
            ws.merge_cells(start_row=goc + r, start_column=c + 1, end_row=goc + r + rs - 1, end_column=c + cs)
    hang = goc + n - 1
    for dong in m["dong"]:
        hang += 1
        dai = max(len(str(dong[c])) / (m["rong"][c] / 5) for c in m["cot_trai"])
        ws.row_dimensions[hang].height = 20 if dai <= 1 else 15 * (int(dai) + 1)
        for c, v in enumerate(dong):
            v = _so_neu_duoc(v)
            o = ws.cell(hang, c + 1, v)
            if isinstance(v, str):
                o.data_type = "s"
            elif isinstance(v, float):
                o.number_format = "0.0"
            o.font, o.border = Font(name=PHONG, size=11), KHUNG
            o.alignment = Alignment(horizontal="left" if c in m["cot_trai"] else "center", vertical="center", wrap_text=True)
    luoi(m["chan"])

    ws.print_title_rows = f"{goc}:{goc + n - 1}"
    ws.page_setup.paperSize, ws.page_setup.orientation = ws.PAPERSIZE_A4, "portrait"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.page_margins.top = ws.page_margins.bottom = 0.5
    ws.sheet_view.showGridLines = False
    ra = io.BytesIO()
    wb.save(ra)
    return ra.getvalue()
