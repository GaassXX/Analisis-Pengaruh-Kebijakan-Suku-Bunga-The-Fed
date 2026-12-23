"""
Ekspor dataset_final_clean.csv dan tabel hasil analisis ke file Excel (.xlsx) rapi
tanpa memerlukan koneksi internet tambahan.
"""
import os
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
TAB = ROOT / "output" / "tables"


def col_letter(idx):
    letters = ""
    idx += 1
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        letters = chr(65 + rem) + letters
    return letters


def df_to_sheet_xml(df):
    rows_xml = []
    # Header row
    cells = []
    for c_idx, col_name in enumerate(df.columns):
        ref = f"{col_letter(c_idx)}1"
        val = escape(str(col_name))
        cells.append(f'<c r="{ref}" s="1" t="inlineStr"><is><t>{val}</t></is></c>')
    rows_xml.append(f'<row r="1">{"".join(cells)}</row>')

    # Data rows
    for r_idx, row in enumerate(df.itertuples(index=False), start=2):
        cells = []
        for c_idx, val in enumerate(row):
            ref = f"{col_letter(c_idx)}{r_idx}"
            if pd.isna(val):
                continue
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                cells.append(f'<c r="{ref}" s="2"><v>{val}</v></c>')
            else:
                sval = escape(str(val))
                cells.append(f'<c r="{ref}" t="inlineStr"><is><t>{sval}</t></is></c>')
        rows_xml.append(f'<row r="{r_idx}">{"".join(cells)}</row>')

    ncols = len(df.columns)
    cols_xml = "".join(
        f'<col min="{i+1}" max="{i+1}" width="18" customWidth="1"/>'
        for i in range(ncols)
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f"<cols>{cols_xml}</cols>"
        f'<sheetData>{"".join(rows_xml)}</sheetData>'
        "</worksheet>"
    )


def write_xlsx(filepath, sheets):
    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
    ]
    for i in range(1, len(sheets) + 1):
        content_types.append(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
    content_types.append("</Types>")

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )

    wb_sheets = []
    wb_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
    ]
    for i, (name, _) in enumerate(sheets, start=1):
        wb_sheets.append(f'<sheet name="{escape(name)}" sheetId="{i}" r:id="rId{i}"/>')
        wb_rels.append(
            f'<Relationship Id="rId{i}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            f'Target="worksheets/sheet{i}.xml"/>'
        )
    wb_rels.append(
        f'<Relationship Id="rId{len(sheets)+1}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
        'Target="styles.xml"/>'
    )
    wb_rels.append("</Relationships>")

    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<sheets>{"".join(wb_sheets)}</sheets>'
        "</workbook>"
    )

    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0.00"/></numFmts>'
        '<fonts count="2">'
        '<font><sz val="11"/><name val="Calibri"/></font>'
        '<font><b/><sz val="11"/><name val="Calibri"/></font>'
        "</fonts>"
        '<fills count="2">'
        '<fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill>'
        "</fills>"
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="3">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
        '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
        "</cellXfs>"
        "</styleSheet>"
    )

    with zipfile.ZipFile(filepath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "".join(content_types))
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", "".join(wb_rels))
        zf.writestr("xl/styles.xml", styles_xml)
        for i, (_, df_sheet) in enumerate(sheets, start=1):
            zf.writestr(f"xl/worksheets/sheet{i}.xml", df_to_sheet_xml(df_sheet))


def main():
    df = pd.read_csv(PROC / "dataset_final_clean.csv")
    df_clean = df.copy()
    for col in ["USD_IDR", "DXY", "US10Y", "Fed_Rate"]:
        df_clean[col] = df_clean[col].round(2)

    sheets = [("Dataset_Bersih", df_clean)]

    extra_files = [
        ("Statistik_Deskriptif", TAB / "00_statistik_deskriptif.csv", "Variabel"),
        ("Uji_Stasioneritas_ADF", TAB / "uji_stasioneritas_adf.csv", None),
        ("Uji_VIF", TAB / "vif.csv", None),
        ("Uji_Asumsi_Klasik", TAB / "ringkasan_asumsi_klasik.csv", None),
        ("Uji_Hipotesis_OLS", TAB / "ringkasan_uji_hipotesis.csv", None),
        ("Perbandingan_Model", TAB / "perbandingan_model.csv", "Model"),
    ]
    for sheet_name, path, rename_first in extra_files:
        if os.path.exists(path):
            d = pd.read_csv(path)
            if rename_first and d.columns[0].startswith("Unnamed"):
                d = d.rename(columns={d.columns[0]: rename_first})
            sheets.append((sheet_name, d))

    out_xlsx = PROC / "dataset_final_clean.xlsx"
    write_xlsx(out_xlsx, sheets)
    print(f"[OK] File Excel berhasil dibuat: {out_xlsx} ({len(sheets)} sheet)")


if __name__ == "__main__":
    main()
