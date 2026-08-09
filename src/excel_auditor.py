"""
GE Aerospace Pune MMF - Excel Audit Report Exporter
Generates multi-tab formatted Excel audit reports comparing raw vs processed data.
"""

import os
import io
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows

def generate_excel_audit_report(df_reconciled, df_exceptions, kpis):
    output = io.BytesIO()
    wb = Workbook()

    # Define Styles
    header_fill = PatternFill(start_color="002060", end_color="002060", fill_type="solid") # GE Blue
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    title_font = Font(name="Calibri", size=16, bold=True, color="002060")
    kpi_title_font = Font(name="Calibri", size=10, bold=True, color="595959")
    kpi_val_font = Font(name="Calibri", size=14, bold=True, color="000000")
    
    thin_border = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )

    # Sheet 1: Executive KPI & Reconciliation Summary
    ws_summary = wb.active
    ws_summary.title = "Reconciliation Summary"
    ws_summary.views.sheetView[0].showGridLines = True

    ws_summary["A1"] = "GE AEROSPACE PUNE MMF - WORKFORCE RECONCILIATION AUDIT"
    ws_summary["A1"].font = title_font

    # KPI Block
    kpi_labels = [
        ("Total Records", kpis["total_records"]),
        ("Total Badge Hours", f"{kpis['total_badge_hours']} hrs"),
        ("Total Vouched Hours", f"{kpis['total_vouched_hours']} hrs"),
        ("Total Vouchering %", f"{kpis['overall_vouchering_pct']}%"),
        ("Direct Vouchering %", f"{kpis['direct_vouchering_pct']}%"),
        ("Untracked Hours", f"{kpis['untracked_hours']} hrs"),
    ]

    for col_idx, (label, val) in enumerate(kpi_labels, start=1):
        cell_lbl = ws_summary.cell(row=3, column=col_idx, value=label)
        cell_lbl.font = kpi_title_font
        cell_lbl.alignment = Alignment(horizontal="center")
        
        cell_val = ws_summary.cell(row=4, column=col_idx, value=val)
        cell_val.font = kpi_val_font
        cell_val.alignment = Alignment(horizontal="center")
        cell_val.fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
        cell_val.border = thin_border

    # Data Table Header starting at Row 7
    start_row = 7
    for r_idx, row in enumerate(dataframe_to_rows(df_reconciled, index=False, header=True), start=start_row):
        for c_idx, val in enumerate(row, start=1):
            cell = ws_summary.cell(row=r_idx, column=c_idx, value=val)
            cell.border = thin_border
            if r_idx == start_row:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.font = Font(name="Calibri", size=10)

    # Sheet 2: Operational Compliance Exceptions
    ws_exc = wb.create_sheet(title="Exceptions & Alerts")
    ws_exc.views.sheetView[0].showGridLines = True

    ws_exc["A1"] = "REAL-TIME WORKFORCE COMPLIANCE EXCEPTIONS LOG"
    ws_exc["A1"].font = title_font

    start_row_exc = 3
    for r_idx, row in enumerate(dataframe_to_rows(df_exceptions, index=False, header=True), start=start_row_exc):
        for c_idx, val in enumerate(row, start=1):
            cell = ws_exc.cell(row=r_idx, column=c_idx, value=val)
            cell.border = thin_border
            if r_idx == start_row_exc:
                cell.fill = PatternFill(start_color="C00000", end_color="C00000", fill_type="solid") # Alert Red
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center")
            else:
                cell.font = Font(name="Calibri", size=10)

    # Adjust column widths automatically
    for ws in [ws_summary, ws_exc]:
        for col in ws.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = col[0].column_letter
            ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

    wb.save(output)
    output.seek(0)
    return output.getvalue()
