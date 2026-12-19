from pathlib import Path


import pandas as pd
from openpyxl import load_workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

import analyze

OUT = Path("Output/sales_report.xlsx")
HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT= Font(bold=True, color = "FFFFFF")

def style_sheet(ws)-> None:
    for cell in ws[1]:
        cell.fill, cell.font = HEADER_FILL, HEADER_FONT
        cell.alignment = Alignment(horizontal="center")
    for col in ws.columns:
        width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(width + 3, 40)
    ws.freeze_panes = "A2"



def main() -> None:
    df = analyze.load()
    res = analyze.main()
    OUT.parent.mkdir(exist_ok = True)

    with pd.ExcelWriter(OUT, engine= "openpyxl") as xw:
        df.to_excel(xw, sheet_name="Data", index=False)
        for name in ["monthly", "by_category", "by_product", "by_region",
                     "by_channel", "forecast"]:
            res[name].to_excel(xw, sheet_name = name.title().replace("_", " "),
                               index=False)
    wb = load_workbook(OUT)
    for ws in wb.worksheets:
        style_sheet(ws)

        #---- live formulas on the Data sheet(SUMIF-driven KPI sheet)---
        kpi = wb.create_sheet("KPIs", 0)
        last = len(df)
        col = {name: get_column_letter(i+1) for i, name in enumerate(df.columns)}
        rev, qty, reg = col["revenue"], col["quantity"], col["region"]
        oid = col["order_id"]
        kpi["A1"], kpi["B1"] = "KPI", "Value"
        for c in ("A1", "B1"):
            kpi[c].fill, kpi[c].font = HEADER_FILL, HEADER_FONT
        rows = [
            ("Total revenue", f"=SUM(Data!{rev}{last})"),
            ("Orders", f"=COUNTA(Data!{oid}2:{oid}{last})"),
            ("Average order value", "B2/B3"),
            ("Total units", f"=SUM(Data!{qty}2:{qty}{last})"),
        ]
        for i, (label, formula) in enumerate(rows, start=2):
            kpi[f"A{i}"], kpi[f"B{i}"] = label, formula
        kpi["B2"].number_format = kpi["B4"].number_format = "#.##0.00"

        #Region lookup driven by a dropdown-style input cell
        kpi["D1"], kpi["E1"] = "Pick a region", "Nairobi"
        kpi.column_dimensions["A"].width = 24
        kpi.column_dimensions["B"].width = 16
        kpi.column_dimensions["D"].width = 22
        kpi.column_dimensions["E"].width = 16

        #---native Excel charts
        ws_m = wb["Monthly"]
        line = LineChart()
        line.title, line.height, line.width = "Monthly revenue", 8, 18
        line.add_data(Reference(ws_m, min_col=2, min_row=1, max_row=ws_m.max_row),
                      titles_from_data = True)
        line.set_categories(Reference(ws_m, min_col=1, min_row=2, max_row=ws_m.max_row))
        ws_m.add_chart(line, "H2")

        ws_p = wb["By Product"]
        bars = BarChart()
        bars.title, bars.height, bars.width = "Revenue by product", 8, 18
        bars.add_data(Reference(ws_p, min_col=2, min_row=1,  max_row=ws_p.max_row),
                      titles_from_data=True)
        bars.set_categories(Reference(ws_p, min_col=1, min_row=2, max_row=ws_p.max_row))
        ws_p.add_chart(bars, "H2")

        wb.save(OUT)
        print(f"Saved {OUT}")


if __name__ == "__main__":
    main()















