#!/usr/bin/env python3
"""Generate ready-to-use Vietnamese Office templates (.docx, .xlsx, .pptx) authored by QuoccQuann."""
import pathlib
import zipfile
from datetime import datetime, timezone


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def core_xml(title: str, author: str) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>{esc(title)}</dc:title>
  <dc:creator>{esc(author)}</dc:creator>
  <cp:lastModifiedBy>{esc(author)}</cp:lastModifiedBy>
  <dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>
</cp:coreProperties>"""


def write_zip(path: pathlib.Path, files: dict[str, str]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, content in files.items():
            zf.writestr(name, content.encode("utf-8"))


def make_docx(path: pathlib.Path, title: str, author: str, paragraphs: list[tuple[str, bool, int]]):
    body = []
    for text, bold, size_pt in paragraphs:
        rpr = f'<w:rPr>{"<w:b/>" if bold else ""}<w:sz w:val="{size_pt * 2}"/><w:rFonts w:ascii="Segoe UI" w:hAnsi="Segoe UI"/></w:rPr>'
        body.append(f'<w:p><w:r>{rpr}<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>')
    write_zip(path, {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>',
        "docProps/core.xml": core_xml(title, author),
        "word/document.xml": f'<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>{"".join(body)}<w:sectPr/></w:body></w:document>',
    })


def make_xlsx(path: pathlib.Path, title: str, author: str, rows: list[list]):
    row_xml = []
    for r_idx, row in enumerate(rows, 1):
        cells = []
        for c_idx, cell in enumerate(row):
            col = chr(65 + c_idx)
            ref = f"{col}{r_idx}"
            # Support tuple (formula, cached_val, is_str) or plain string
            if isinstance(cell, tuple):
                formula, cached, is_str = cell
                t_attr = ' t="str"' if is_str else ""
                v_xml = f"<v>{esc(str(cached))}</v>" if cached is not None else ""
                cells.append(f'<c r="{ref}"{t_attr}><f>{esc(formula[1:] if formula.startswith("=") else formula)}</f>{v_xml}</c>')
            elif isinstance(cell, str) and cell.startswith("="):
                cells.append(f'<c r="{ref}"><f>{esc(cell[1:])}</f></c>')
            elif isinstance(cell, str) and cell.replace(".", "", 1).isdigit():
                cells.append(f'<c r="{ref}"><v>{cell}</v></c>')
            elif cell:
                cells.append(f'<c r="{ref}" t="inlineStr"><is><t>{esc(str(cell))}</t></is></c>')
        row_xml.append(f'<row r="{r_idx}">{"".join(cells)}</row>')
    write_zip(path, {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>',
        "docProps/core.xml": core_xml(title, author),
        "xl/_rels/workbook.xml.rels": '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>',
        "xl/workbook.xml": '<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="SoDiem" sheetId="1" r:id="rId1"/></sheets><calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>',
        "xl/worksheets/sheet1.xml": f'<?xml version="1.0" encoding="UTF-8"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>{"".join(row_xml)}</sheetData></worksheet>',
    })


def make_pptx(path: pathlib.Path, title: str, author: str):
    slide1 = f"""<?xml version="1.0" encoding="UTF-8"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:spTree>
    <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>
    <p:sp><p:nvSpPr><p:cNvPr id="2" name="Title"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>
      <p:spPr><a:xfrm><a:off x="914400" y="2100000"/><a:ext cx="10363200" cy="1200000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>
      <p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:pPr algn="ctr"/><a:r><a:rPr sz="4200" b="1"><a:solidFill><a:srgbClr val="185ABD"/></a:solidFill></a:rPr><a:t>{esc(title)}</a:t></a:r></a:p></p:txBody>
    </p:sp>
    <p:sp><p:nvSpPr><p:cNvPr id="3" name="Sub"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>
      <p:spPr><a:xfrm><a:off x="914400" y="3400000"/><a:ext cx="10363200" cy="800000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>
      <p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:pPr algn="ctr"/><a:r><a:rPr sz="2200"><a:solidFill><a:srgbClr val="475569"/></a:solidFill></a:rPr><a:t>Trình bày bởi {esc(author)} • WXOffice v2.0</a:t></a:r></a:p></p:txBody>
    </p:sp>
  </p:spTree></p:cSld>
</p:sld>"""
    write_zip(path, {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/><Override PartName="/ppt/slides/slide1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>',
        "docProps/core.xml": core_xml(title, author),
        "ppt/_rels/presentation.xml.rels": '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide1.xml"/></Relationships>',
        "ppt/presentation.xml": '<?xml version="1.0" encoding="UTF-8"?><p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst><p:sldSz cx="12192000" cy="6858000"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>',
        "ppt/slides/slide1.xml": slide1,
    })


def generate_all(out_dir: pathlib.Path, author: str = "QuoccQuann"):
    make_docx(out_dir / "CV_Xin_Viec_Chuyen_Nghiep.docx", "CV Xin Việc Chuyên Nghiệp", author, [
        ("HỌ VÀ TÊN ỨNG VIÊN", True, 20),
        ("Vị trí ứng tuyển: Chuyên viên / Kỹ sư phần mềm", False, 12),
        ("Điện thoại: 0773.xxx.xxx  |  Email: email@domain.com  |  Địa chỉ: TP. Hồ Chí Minh", False, 11),
        ("1. MỤC TIÊU NGHỀ NGHIỆP", True, 13),
        ("Áp dụng kinh nghiệm chuyên môn để mang lại giá trị thiết thực cho doanh nghiệp và phát triển bản thân bền vững.", False, 11),
        ("2. KINH NGHIỆM LÀM VIỆC", True, 13),
        ("• Công ty ABC (2024 – Nay) — Phụ trách triển khai dự án & tối ưu quy trình làm việc.", False, 11),
        ("3. HỌC VẤN & KỸ NĂNG", True, 13),
        ("• Đại học XYZ — Chuyên ngành Công nghệ thông tin / Quản trị kinh doanh.", False, 11),
    ])
    make_docx(out_dir / "Hop_Dong_Mau_VN.docx", "Hợp Đồng Dịch Vụ Mẫu", author, [
        ("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", True, 13),
        ("Độc lập – Tự do – Hạnh phúc", True, 12),
        ("HỢP ĐỒNG CUNG CẤP DỊCH VỤ", True, 16),
        ("Hôm nay, ngày ... tháng ... năm 2026, chúng tôi gồm:", False, 11),
        ("BÊN A (Bên thuê dịch vụ): ..........................................................", True, 11),
        ("BÊN B (Bên cung cấp): ...............................................................", True, 11),
        ("Điều 1. Nội dung công việc & Giá trị hợp đồng", True, 12),
        ("Tổng giá trị: 15.500.000 VNĐ (Bằng chữ: Mười lăm triệu năm trăm nghìn đồng).", False, 11),
        ("ĐẠI DIỆN BÊN A                                                        ĐẠI DIỆN BÊN B", True, 11),
    ])
    make_xlsx(out_dir / "Bang_Chi_Tieu_Thong_Minh.xlsx", "Bảng Chi Tiêu Thông Minh", author, [
        ["Hạng mục", "Số lượng", "Đơn giá (VNĐ)", "Thành tiền", "Đánh giá"],
        ["Ăn uống", "30", "50000", "=B2*C2", '=IF(D2>1000000,"Cao","Ổn")'],
        ["Di chuyển", "20", "30000", "=B3*C3", '=IF(D3>1000000,"Cao","Ổn")'],
        ["Internet & Điện nước", "1", "850000", "=B4*C4", '=IF(D4>1000000,"Cao","Ổn")'],
        ["Tổng cộng", "=SUM(B2:B4)", "", "=SUM(D2:D4)", ""],
        ["Trung bình", "", "", "=AVERAGE(D2:D4)", ""],
    ])
    make_pptx(out_dir / "Slide_Thuyet_Trinh_WXOffice.pptx", "BÀI THUYẾT TRÌNH CHUYÊN NGHIỆP", author)
    def dtb_formula(r: int):
        # Chuẩn Thông tư 22/2021/TT-BGDĐT: tự động tính đúng theo số cột TX thực tế (C..F x1) + GK (G x2) + CK (H x3)
        return f'=IF(COUNT(C{r}:H{r})=0,"",ROUND((SUM(C{r}:F{r})+IF(ISNUMBER(G{r}),G{r}*2,0)+IF(ISNUMBER(H{r}),H{r}*3,0))/(COUNT(C{r}:F{r})+IF(ISNUMBER(G{r}),2,0)+IF(ISNUMBER(H{r}),3,0)),1))'

    def rank_formula(r: int):
        return f'=IF(I{r}="","",IF(I{r}>=8,"Giỏi",IF(I{r}>=6.5,"Khá",IF(I{r}>=5,"Đạt","Chưa đạt"))))'

    make_xlsx(out_dir / "So_Diem_Xep_Loai_Hoc_Sinh.xlsx", "Sổ Điểm & Xếp Loại Học Sinh (TT22)", author, [
        ["STT", "Họ và tên học sinh", "TX1 (x1)", "TX2 (x1)", "TX3 (x1)", "TX4 (x1)", "Giữa kỳ (x2)", "Cuối kỳ (x3)", "ĐTB Môn", "Xếp loại"],
        ["1", "Nguyễn Minh Anh", "8.5", "9.0", "8.0", "", "8.0", "9.0", (dtb_formula(2), 8.6, False), (rank_formula(2), "Giỏi", True)],
        ["2", "Trần Quốc Bảo", "7.0", "7.5", "", "", "7.5", "7.0", (dtb_formula(3), 7.2, False), (rank_formula(3), "Khá", True)],
        ["3", "Lê Hoàng Nam", "6.0", "5.5", "", "", "5.5", "6.0", (dtb_formula(4), 5.8, False), (rank_formula(4), "Đạt", True)],
        ["", "Trung bình lớp", "", "", "", "", ("=ROUND(AVERAGE(G2:G4),1)", 7.0, False), ("=ROUND(AVERAGE(H2:H4),1)", 7.3, False), ("=ROUND(AVERAGE(I2:I4),1)", 7.2, False), ""],
    ])
    make_docx(out_dir / "Giao_An_Chuan_5512.docx", "Kế Hoạch Bài Dạy Chuẩn CV 5512", author, [
        ("KẾ HOẠCH BÀI DẠY (CÔNG VĂN 5512/BGDĐT)", True, 16),
        ("Trường: ............................  |  Môn: ............  |  Lớp: ......", False, 12),
        ("TÊN BÀI HỌC: ...............................................................", True, 13),
        ("I. MỤC TIÊU", True, 13),
        ("1. Kiến thức: ...............................................................", False, 12),
        ("2. Năng lực: Năng lực chung và năng lực đặc thù môn học.", False, 12),
        ("3. Phẩm chất: Chăm chỉ, trung thực, trách nhiệm.", False, 12),
        ("II. THIẾT BỊ DẠY HỌC VÀ HỌC LIỆU", True, 13),
        ("- Giáo viên: Kế hoạch bài dạy, máy chiếu, phiếu học tập.", False, 12),
        ("- Học sinh: Sách giáo khoa, vở ghi, dụng cụ học tập.", False, 12),
        ("III. TIẾN TRÌNH DẠY HỌC", True, 13),
        ("Hoạt động 1: Khởi động (5 phút)", True, 12),
        ("Hoạt động 2: Hình thành kiến thức mới (20 phút)", True, 12),
        ("Hoạt động 3: Luyện tập (12 phút)", True, 12),
        ("Hoạt động 4: Vận dụng (8 phút)", True, 12),
    ])
    print(f"Generated 6 Vietnamese & Teacher templates in {out_dir}")


if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent.parent
    generate_all(root / "templates", "QuoccQuann")
