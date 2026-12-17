#!/usr/bin/env python3
"""
Generator Workbook Excel (.xlsx) dengan Rumus Live (Bukan Hardcoded)
untuk SPK Pemilihan Provider Internet Rumah (Topik 12 — Siregar & Wulandari, 2021).

Menghasilkan 2 file terpisah di folder excel/:
1. excel/01_Perhitungan_AHP_Saaty.xlsx
   - Sheet 1: 1_Kriteria_&_Saaty (5 Kriteria, Skala Saaty 1-9, Tabel RI n=1..10)
   - Sheet 2: 2_AHP_Baseline (Matriks 5x5 + resiprokal otomatis, Normalisasi, Bobot w, WS, CV, Lambda Maks, CI, RI VLOOKUP, CR <= 0.10)
   - Sheet 3: 3_Uji_Tidak_Konsisten (Uji matriks tidak konsisten CR = 1.7631 > 0.10 + Sandbox uji)

2. excel/02_Perhitungan_SAW_dan_Uji.xlsx
   - Sheet 1: 1_Bobot_&_Data_X (Bobot AHP w, Kategori Cost/Benefit, 50 Data Alternatif X, MIN/MAX/Pembagi)
   - Sheet 2: 2_Normalisasi_R_&_Ranking (50 Baris Normalisasi R otomatis Cost/Benefit, Vi SUMPRODUCT, RANK, Top 10 INDEX/MATCH)
   - Sheet 3: 3_Uji_WhatIf (Simulasi Promo A31 -> Rank #2 ke #1 dengan recalculation 50 baris)
   - Sheet 4: 4_Uji_Sensitivity_Spearman (4 Skenario Bobot, Rank Reversal, Spearman's Rho 50 baris)
   - Sheet 5: 5_Uji_Goal_Seeking (Goal Seeking C1 Harga Rp 181.300 & C3 Kecepatan 50.2 Mbps + Verifikasi langsung)
"""

from __future__ import annotations

import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.database import DEFAULT_CSV_PATH, load_csv_file  # noqa: E402
from backend.madm_engine import (  # noqa: E402
    CRITERIA,
    DEFAULT_AHP_MATRIX,
    SAATY_RI,
    calculate_ahp,
)

REPO_ROOT = ROOT_DIR.parent
EXCEL_DIR = REPO_ROOT / "excel"
AHP_XLSX_PATH = EXCEL_DIR / "01_Perhitungan_AHP_Saaty.xlsx"
SAW_XLSX_PATH = EXCEL_DIR / "02_Perhitungan_SAW_dan_Uji.xlsx"

# Palette Editorial Riset (Forest Pine & Warm Paper)
PINE_DARK = "14231F"
PINE_MAIN = "1E5245"
PINE_SOFT = "E6F0EC"
PAPER_SUB = "EFECE4"
INPUT_BG = "FFF8DC"
OK_BG = "E6F0EC"
OK_TEXT = "163E34"
ERR_BG = "FEF2F2"
ERR_TEXT = "991B1B"
WARN_BG = "FEF3C7"
WARN_TEXT = "78350F"
BORDER_HEX = "C9C4B8"
INK_DARK = "161E1B"
INK_MUTED = "44524C"

FONT_NAME = "Calibri"

THIN_SIDE = Side(style="thin", color=BORDER_HEX)
MED_PINE = Side(style="medium", color=PINE_MAIN)
BORDER_CELL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
BORDER_TOTAL = Border(left=THIN_SIDE, right=THIN_SIDE, top=MED_PINE, bottom=MED_PINE)

FILL_TITLE = PatternFill("solid", fgColor=PINE_DARK)
FILL_SECTION = PatternFill("solid", fgColor=PINE_MAIN)
FILL_HEADER = PatternFill("solid", fgColor=PINE_SOFT)
FILL_SUBTLE = PatternFill("solid", fgColor=PAPER_SUB)
FILL_INPUT = PatternFill("solid", fgColor=INPUT_BG)
FILL_OK = PatternFill("solid", fgColor=OK_BG)
FILL_ERR = PatternFill("solid", fgColor=ERR_BG)
FILL_WARN = PatternFill("solid", fgColor=WARN_BG)
FILL_ZEBRA = PatternFill("solid", fgColor="FAF9F6")

FONT_TITLE = Font(name=FONT_NAME, size=14, bold=True, color="FFFFFF")
FONT_SUBTITLE = Font(name=FONT_NAME, size=10, italic=True, color="E6F0EC")
FONT_SECTION = Font(name=FONT_NAME, size=11, bold=True, color="FFFFFF")
FONT_HEADER = Font(name=FONT_NAME, size=10, bold=True, color=INK_DARK)
FONT_BODY = Font(name=FONT_NAME, size=10, bold=False, color=INK_DARK)
FONT_BOLD = Font(name=FONT_NAME, size=10, bold=True, color=INK_DARK)
FONT_MUTED = Font(name=FONT_NAME, size=9, italic=True, color=INK_MUTED)
FONT_OK = Font(name=FONT_NAME, size=10, bold=True, color=OK_TEXT)
FONT_ERR = Font(name=FONT_NAME, size=10, bold=True, color=ERR_TEXT)
FONT_WARN = Font(name=FONT_NAME, size=10, bold=True, color=WARN_TEXT)

ALIGN_LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
ALIGN_CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
ALIGN_RIGHT = Alignment(horizontal="right", vertical="center", wrap_text=True)


def style_banner(ws, max_col: int, title: str, subtitle: str) -> None:
    end_col = get_column_letter(max_col)
    ws.merge_cells(f"A1:{end_col}1")
    ws.merge_cells(f"A2:{end_col}2")
    ws["A1"] = title
    ws["A1"].font = FONT_TITLE
    ws["A1"].fill = FILL_TITLE
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws["A2"] = subtitle
    ws["A2"].font = FONT_SUBTITLE
    ws["A2"].fill = FILL_TITLE
    ws["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20
    ws.row_dimensions[3].height = 10


def style_section_bar(ws, row: int, max_col: int, text: str) -> None:
    end_col = get_column_letter(max_col)
    ws.merge_cells(f"A{row}:{end_col}{row}")
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = FONT_SECTION
    cell.fill = FILL_SECTION
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row].height = 22


def set_widths(ws, widths: dict[int, float]) -> None:
    for col_idx, width in widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width


def configure_sheet_print(ws, landscape: bool = True, freeze_cell: str = "A5") -> None:
    ws.views.sheetView[0].showGridLines = True
    if freeze_cell:
        ws.freeze_panes = freeze_cell
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE if landscape else ws.ORIENTATION_PORTRAIT
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0


# ==============================================================================
# WORKBOOK 1: AHP + SKALA SAATY + UJI KONSISTENSI
# ==============================================================================

def _build_ahp_sheet(
    ws,
    title: str,
    subtitle: str,
    matrix: list[list[float]],
    note_banner: str,
    is_inconsistent_demo: bool = False,
) -> None:
    style_banner(ws, 10, title, subtitle)

    # Catatan instruksi sel kuning
    ws.merge_cells("A4:J4")
    c_note = ws["A4"]
    c_note.value = note_banner
    c_note.font = FONT_WARN if is_inconsistent_demo else FONT_OK
    c_note.fill = FILL_WARN if is_inconsistent_demo else FILL_OK
    c_note.alignment = ALIGN_LEFT
    c_note.border = BORDER_CELL
    ws.row_dimensions[4].height = 24

    # LANGKAH 1: Matriks Pairwise 5x5
    style_section_bar(ws, 6, 10, "LANGKAH 1: MATRIKS PERBANDINGAN BERPASANGAN (PAIRWISE COMPARISON 5x5)")

    headers_m = ["Kode", "Kriteria", "C1 (Harga)", "C2 (Area)", "C3 (Kecepatan)", "C4 (TV Kabel)", "C5 (Registrasi)", "Keterangan Input"]
    for idx, h in enumerate(headers_m, start=1):
        c = ws.cell(row=7, column=idx, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL
    ws.merge_cells("H7:J7")
    for col in (8, 9, 10):
        ws.cell(row=7, column=col).border = BORDER_CELL
        ws.cell(row=7, column=col).fill = FILL_HEADER
    ws.row_dimensions[7].height = 24

    for i, crit in enumerate(CRITERIA):
        r = 8 + i
        ws.row_dimensions[r].height = 21
        c_code = ws.cell(row=r, column=1, value=crit["code"])
        c_code.font = FONT_BOLD
        c_code.fill = FILL_SUBTLE
        c_code.alignment = ALIGN_CENTER
        c_code.border = BORDER_CELL

        c_name = ws.cell(row=r, column=2, value=crit["name"])
        c_name.font = FONT_BODY
        c_name.alignment = ALIGN_LEFT
        c_name.border = BORDER_CELL

        for j in range(5):
            col = 3 + j
            cell = ws.cell(row=r, column=col)
            if i == j:
                cell.value = 1
                cell.fill = FILL_SUBTLE
                cell.font = FONT_BOLD
            elif j > i:
                cell.value = round(float(matrix[i][j]), 5)
                cell.fill = FILL_INPUT
                cell.font = FONT_BOLD
            else:
                # Rumus resiprokal otomatis a_ji = 1 / a_ij
                mirror_col = get_column_letter(3 + i)
                mirror_row = 8 + j
                cell.value = f"=1/{mirror_col}{mirror_row}"
                cell.font = FONT_BODY
            cell.number_format = "0.00000"
            cell.alignment = ALIGN_RIGHT
            cell.border = BORDER_CELL

        ws.merge_cells(start_row=r, start_column=8, end_row=r, end_column=10)
        desc = (
            "Diagonal utama = 1; sel kuning = input segitiga atas; bawah = rumus =1/a_ij"
            if i == 0
            else f"Kategori: {crit['category']} ({crit['unit']})"
        )
        c_desc = ws.cell(row=r, column=8, value=desc)
        c_desc.font = FONT_MUTED
        c_desc.alignment = ALIGN_LEFT
        for col in (8, 9, 10):
            ws.cell(row=r, column=col).border = BORDER_CELL

    # Baris 13: Jumlah Kolom
    r_sum = 13
    ws.row_dimensions[r_sum].height = 22
    ws.merge_cells(f"A{r_sum}:B{r_sum}")
    c_lbl = ws.cell(row=r_sum, column=1, value="Jumlah Kolom (SUM)")
    c_lbl.font = FONT_BOLD
    c_lbl.fill = FILL_HEADER
    c_lbl.alignment = ALIGN_CENTER
    ws.cell(row=r_sum, column=1).border = BORDER_TOTAL
    ws.cell(row=r_sum, column=2).border = BORDER_TOTAL
    ws.cell(row=r_sum, column=2).fill = FILL_HEADER

    for j in range(5):
        col = 3 + j
        col_let = get_column_letter(col)
        c = ws.cell(row=r_sum, column=col, value=f"=SUM({col_let}8:{col_let}12)")
        c.font = FONT_BOLD
        c.fill = FILL_HEADER
        c.number_format = "0.00000"
        c.alignment = ALIGN_RIGHT
        c.border = BORDER_TOTAL

    ws.merge_cells(f"H{r_sum}:J{r_sum}")
    c_sdesc = ws.cell(row=r_sum, column=8, value="Rumus: =SUM(kolom C..G baris 8:12)")
    c_sdesc.font = FONT_MUTED
    c_sdesc.alignment = ALIGN_LEFT
    for col in (8, 9, 10):
        ws.cell(row=r_sum, column=col).border = BORDER_TOTAL
        ws.cell(row=r_sum, column=col).fill = FILL_HEADER

    # LANGKAH 2: Matriks Normalisasi & Bobot Prioritas (w)
    style_section_bar(ws, 15, 10, "LANGKAH 2: MATRIKS NORMALISASI KOLOM & BOBOT PRIORITAS (w)")
    headers_n = [
        "Kode", "Kriteria", "C1 Norm", "C2 Norm", "C3 Norm", "C4 Norm", "C5 Norm",
        "Jumlah Baris", "Bobot Prioritas (w)", "Bobot (%)",
    ]
    ws.row_dimensions[16].height = 24
    for idx, h in enumerate(headers_n, start=1):
        c = ws.cell(row=16, column=idx, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL

    for i, crit in enumerate(CRITERIA):
        r = 17 + i
        src_r = 8 + i
        ws.row_dimensions[r].height = 21

        c1 = ws.cell(row=r, column=1, value=f"=A{src_r}")
        c1.font = FONT_BOLD
        c1.fill = FILL_SUBTLE
        c1.alignment = ALIGN_CENTER
        c1.border = BORDER_CELL

        c2 = ws.cell(row=r, column=2, value=f"=B{src_r}")
        c2.font = FONT_BODY
        c2.alignment = ALIGN_LEFT
        c2.border = BORDER_CELL

        for j in range(5):
            col = 3 + j
            col_let = get_column_letter(col)
            c = ws.cell(row=r, column=col, value=f"={col_let}{src_r}/{col_let}$13")
            c.font = FONT_BODY
            c.number_format = "0.00000"
            c.alignment = ALIGN_RIGHT
            c.border = BORDER_CELL

        c_rsum = ws.cell(row=r, column=8, value=f"=SUM(C{r}:G{r})")
        c_rsum.font = FONT_BODY
        c_rsum.number_format = "0.00000"
        c_rsum.alignment = ALIGN_RIGHT
        c_rsum.border = BORDER_CELL

        c_w = ws.cell(row=r, column=9, value=f"=AVERAGE(C{r}:G{r})")
        c_w.font = FONT_OK if not is_inconsistent_demo else FONT_BOLD
        c_w.fill = FILL_OK if not is_inconsistent_demo else FILL_SUBTLE
        c_w.number_format = "0.00000"
        c_w.alignment = ALIGN_RIGHT
        c_w.border = BORDER_CELL

        c_pct = ws.cell(row=r, column=10, value=f"=I{r}")
        c_pct.font = FONT_BOLD
        c_pct.number_format = "0.00%"
        c_pct.alignment = ALIGN_RIGHT
        c_pct.border = BORDER_CELL

    # Baris 22: Total Normalisasi
    r_ntot = 22
    ws.row_dimensions[r_ntot].height = 22
    ws.merge_cells(f"A{r_ntot}:B{r_ntot}")
    c_nt = ws.cell(row=r_ntot, column=1, value="Total (Wajib = 1,00000)")
    c_nt.font = FONT_BOLD
    c_nt.fill = FILL_HEADER
    c_nt.alignment = ALIGN_CENTER
    ws.cell(row=r_ntot, column=1).border = BORDER_TOTAL
    ws.cell(row=r_ntot, column=2).border = BORDER_TOTAL
    ws.cell(row=r_ntot, column=2).fill = FILL_HEADER

    for col in range(3, 11):
        col_let = get_column_letter(col)
        c = ws.cell(row=r_ntot, column=col, value=f"=SUM({col_let}17:{col_let}21)")
        c.font = FONT_BOLD
        c.fill = FILL_HEADER
        c.number_format = "0.00%" if col == 10 else "0.00000"
        c.alignment = ALIGN_RIGHT
        c.border = BORDER_TOTAL

    # LANGKAH 3: Uji Konsistensi (WS, CV, Lambda Maks, CI, RI, CR)
    style_section_bar(ws, 24, 10, "LANGKAH 3: UJI KONSISTENSI AHP (WEIGHTED SUM, CONSISTENCY VECTOR, LAMBDA MAKS, CI, RI, CR)")

    # Subtabel kiri (A25:F30): WS & CV per kriteria
    headers_c = ["Kode", "Kriteria", "Bobot (w)", "Weighted Sum (WS = A*w)", "Consistency Vector (CV = WS/w)", "Rumus CV"]
    ws.row_dimensions[25].height = 24
    for idx, h in enumerate(headers_c, start=1):
        c = ws.cell(row=25, column=idx, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL

    # Subtabel kanan (H25:J31): Ringkasan Parameter Uji Konsistensi
    ws.cell(row=25, column=8, value="Parameter Uji").font = FONT_HEADER
    ws.cell(row=25, column=8).fill = FILL_HEADER
    ws.cell(row=25, column=8).alignment = ALIGN_CENTER
    ws.cell(row=25, column=8).border = BORDER_CELL

    ws.cell(row=25, column=9, value="Nilai").font = FONT_HEADER
    ws.cell(row=25, column=9).fill = FILL_HEADER
    ws.cell(row=25, column=9).alignment = ALIGN_CENTER
    ws.cell(row=25, column=9).border = BORDER_CELL

    ws.cell(row=25, column=10, value="Rumus / Acuan").font = FONT_HEADER
    ws.cell(row=25, column=10).fill = FILL_HEADER
    ws.cell(row=25, column=10).alignment = ALIGN_CENTER
    ws.cell(row=25, column=10).border = BORDER_CELL

    for i in range(5):
        r = 26 + i
        mat_r = 8 + i
        w_r = 17 + i
        ws.row_dimensions[r].height = 21

        c1 = ws.cell(row=r, column=1, value=f"=A{mat_r}")
        c1.font = FONT_BOLD
        c1.fill = FILL_SUBTLE
        c1.alignment = ALIGN_CENTER
        c1.border = BORDER_CELL

        c2 = ws.cell(row=r, column=2, value=f"=B{mat_r}")
        c2.font = FONT_BODY
        c2.alignment = ALIGN_LEFT
        c2.border = BORDER_CELL

        c3 = ws.cell(row=r, column=3, value=f"=I{w_r}")
        c3.font = FONT_BODY
        c3.number_format = "0.00000"
        c3.alignment = ALIGN_RIGHT
        c3.border = BORDER_CELL

        # Explicit dot-product A_row * w (universal Excel / Calc / ONLYOFFICE)
        ws_formula = (
            f"=C{mat_r}*$I$17+D{mat_r}*$I$18+E{mat_r}*$I$19+F{mat_r}*$I$20+G{mat_r}*$I$21"
        )
        c4 = ws.cell(row=r, column=4, value=ws_formula)
        c4.font = FONT_BODY
        c4.number_format = "0.00000"
        c4.alignment = ALIGN_RIGHT
        c4.border = BORDER_CELL

        c5 = ws.cell(row=r, column=5, value=f"=D{r}/C{r}")
        c5.font = FONT_BOLD
        c5.number_format = "0.00000"
        c5.alignment = ALIGN_RIGHT
        c5.border = BORDER_CELL

        c6 = ws.cell(row=r, column=6, value=f"WS_{i+1} / w_{i+1}")
        c6.font = FONT_MUTED
        c6.alignment = ALIGN_CENTER
        c6.border = BORDER_CELL

    # Baris 31 kiri: Rata-rata CV (= Lambda Maks)
    ws.row_dimensions[31].height = 22
    ws.merge_cells("A31:D31")
    c_avg_lbl = ws.cell(row=31, column=1, value="Rata-rata Consistency Vector (Lambda Maks)")
    c_avg_lbl.font = FONT_BOLD
    c_avg_lbl.fill = FILL_HEADER
    c_avg_lbl.alignment = ALIGN_RIGHT
    for col in range(1, 5):
        ws.cell(row=31, column=col).border = BORDER_TOTAL
        ws.cell(row=31, column=col).fill = FILL_HEADER

    c_avg_val = ws.cell(row=31, column=5, value="=AVERAGE(E26:E30)")
    c_avg_val.font = FONT_BOLD
    c_avg_val.fill = FILL_HEADER
    c_avg_val.number_format = "0.0000"
    c_avg_val.alignment = ALIGN_RIGHT
    c_avg_val.border = BORDER_TOTAL

    c_avg_note = ws.cell(row=31, column=6, value="Rumus: AVERAGE(E26:E30)")
    c_avg_note.font = FONT_MUTED
    c_avg_note.fill = FILL_HEADER
    c_avg_note.alignment = ALIGN_CENTER
    c_avg_note.border = BORDER_TOTAL

    # Parameter Uji Konsistensi (Kanan: H26:J31)
    params = [
        ("Jumlah Kriteria (n)", "=COUNTA(A8:A12)", "0", "Ordo matriks 5x5"),
        ("Lambda Maks (λ_maks)", "=AVERAGE(E26:E30)", "0.0000", "Rata-rata CV"),
        ("Consistency Index (CI)", "=(I27-I26)/(I26-1)", "0.0000", "(λ_maks - n) / (n - 1)"),
        ("Random Index (RI)", "=VLOOKUP(I26,'1_Kriteria_&_Saaty'!$B$26:$C$35,2,FALSE)", "0.00", "Tabel RI Saaty (n=5)"),
        ("Consistency Ratio (CR)", "=I28/I29", "0.0000", "CI / RI (Batas <= 0,10)"),
        (
            "Status Konsistensi",
            '=IF(I30<=0.1,"KONSISTEN (SAH)","TIDAK KONSISTEN (DITOLAK)")',
            "@",
            "Aturan keras Saaty",
        ),
    ]
    for idx, (label, formula, num_fmt, note) in enumerate(params):
        r = 26 + idx
        c_p = ws.cell(row=r, column=8, value=label)
        c_p.font = FONT_BOLD if idx >= 4 else FONT_BODY
        c_p.alignment = ALIGN_LEFT
        c_p.border = BORDER_CELL

        c_v = ws.cell(row=r, column=9, value=formula)
        c_v.number_format = num_fmt
        c_v.alignment = ALIGN_CENTER if idx == 5 else ALIGN_RIGHT
        c_v.border = BORDER_CELL
        if idx in (4, 5):
            c_v.font = FONT_ERR if is_inconsistent_demo else FONT_OK
            c_v.fill = FILL_ERR if is_inconsistent_demo else FILL_OK
        else:
            c_v.font = FONT_BOLD

        c_n = ws.cell(row=r, column=10, value=note)
        c_n.font = FONT_MUTED
        c_n.alignment = ALIGN_LEFT
        c_n.border = BORDER_CELL

    set_widths(
        ws,
        {1: 9, 2: 24, 3: 15, 4: 18, 5: 20, 6: 18, 7: 16, 8: 22, 9: 22, 10: 24},
    )
    configure_sheet_print(ws, landscape=True, freeze_cell="A8")


def generate_ahp_workbook() -> None:
    wb = Workbook()

    # Sheet 1: Kriteria & Skala Saaty + Tabel RI
    ws1 = wb.active
    ws1.title = "1_Kriteria_&_Saaty"
    style_banner(
        ws1,
        5,
        "MODUL 1: KRITERIA PENILAIAN, SKALA SAATY & RANDOM INDEX (AHP)",
        "SPK Pemilihan Provider Internet Rumah (Topik 12) | Referensi: Siregar & Wulandari (2021), JIKI Vol. 2 No. 2",
    )

    style_section_bar(ws1, 4, 5, "A. DAFTAR 5 KRITERIA TERKUNCI (SIREGAR & WULANDARI, 2021)")
    for idx, h in enumerate(["Kode", "Nama Kriteria", "Kategori", "Satuan / Skala", "Arah Optimasi"], start=1):
        c = ws1.cell(row=5, column=idx, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL
    ws1.row_dimensions[5].height = 22

    for i, crit in enumerate(CRITERIA):
        r = 6 + i
        ws1.row_dimensions[r].height = 21
        arah = "Semakin kecil semakin baik (min/x)" if crit["category"] == "Cost" else "Semakin besar semakin baik (x/max)"
        vals = [crit["code"], crit["name"], crit["category"], crit["unit"], arah]
        for col, v in enumerate(vals, start=1):
            c = ws1.cell(row=r, column=col, value=v)
            c.font = FONT_BOLD if col in (1, 3) else FONT_BODY
            c.alignment = ALIGN_CENTER if col in (1, 3) else ALIGN_LEFT
            if col == 3:
                c.fill = FILL_WARN if v == "Cost" else FILL_OK
                c.font = FONT_WARN if v == "Cost" else FONT_OK
            c.border = BORDER_CELL

    # Tabel B: Skala Saaty 1-9
    style_section_bar(ws1, 12, 5, "B. SKALA PERBANDINGAN BERPASANGAN SAATY (1 SAMPAI 9)")
    ws1.row_dimensions[13].height = 22
    for idx, h in enumerate(["Skala", "Tingkat Kepentingan", "Penjelasan Praktis"], start=1):
        c = ws1.cell(row=13, column=idx, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL
    ws1.merge_cells("C13:E13")
    for col in (3, 4, 5):
        ws1.cell(row=13, column=col).border = BORDER_CELL
        ws1.cell(row=13, column=col).fill = FILL_HEADER

    saaty_rows = [
        (1, "Sama penting", "Kedua kriteria berkontribusi sama besar terhadap tujuan keputusan."),
        (2, "Nilai antara (1 dan 3)", "Kompromi antara sama penting dan sedikit lebih penting."),
        (3, "Sedikit lebih penting", "Pengalaman dan pertimbangan sedikit memihak satu kriteria."),
        (4, "Nilai antara (3 dan 5)", "Kompromi antara sedikit lebih penting dan lebih penting."),
        (5, "Lebih penting", "Pengalaman dan pertimbangan kuat memihak satu kriteria."),
        (6, "Nilai antara (5 dan 7)", "Kompromi antara lebih penting dan sangat penting."),
        (7, "Sangat penting", "Satu kriteria jauh lebih dominan dibanding kriteria pasangannya."),
        (8, "Nilai antara (7 dan 9)", "Kompromi antara sangat penting dan mutlak lebih penting."),
        (9, "Mutlak lebih penting", "Bukti keunggulan satu kriteria berada pada tingkat tertinggi."),
    ]
    for i, (scale, label, desc) in enumerate(saaty_rows):
        r = 14 + i
        ws1.row_dimensions[r].height = 20
        c1 = ws1.cell(row=r, column=1, value=scale)
        c1.font = FONT_BOLD
        c1.alignment = ALIGN_CENTER
        c1.fill = FILL_SUBTLE
        c1.border = BORDER_CELL

        c2 = ws1.cell(row=r, column=2, value=label)
        c2.font = FONT_BOLD
        c2.alignment = ALIGN_LEFT
        c2.border = BORDER_CELL

        ws1.merge_cells(f"C{r}:E{r}")
        c3 = ws1.cell(row=r, column=3, value=desc)
        c3.font = FONT_BODY
        c3.alignment = ALIGN_LEFT
        for col in (3, 4, 5):
            ws1.cell(row=r, column=col).border = BORDER_CELL

    # Tabel C: Random Index (RI) Saaty (B26:C35 jadi target VLOOKUP)
    style_section_bar(ws1, 24, 5, "C. TABEL RANDOM INDEX (RI) SAATY UNTUK UJI KONSISTENSI (ACUAN VLOOKUP)")
    ws1.row_dimensions[25].height = 22
    for idx, h in enumerate(["No", "Ordo Matriks (n)", "Random Index (RI)", "Status Pemakaian di Proyek"], start=1):
        c = ws1.cell(row=25, column=idx, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL
    ws1.merge_cells("D25:E25")
    for col in (4, 5):
        ws1.cell(row=25, column=col).border = BORDER_CELL
        ws1.cell(row=25, column=col).fill = FILL_HEADER

    for idx, n in enumerate(range(1, 11)):
        r = 26 + idx
        ws1.row_dimensions[r].height = 20
        is_n5 = n == 5
        vals = [idx + 1, n, SAATY_RI[n], "AKTIF DIPAKAI (5 Kriteria, RI = 1,12)" if is_n5 else "Referensi standar Saaty"]
        c1 = ws1.cell(row=r, column=1, value=vals[0])
        c1.alignment = ALIGN_CENTER
        c1.font = FONT_BODY
        c1.border = BORDER_CELL

        c2 = ws1.cell(row=r, column=2, value=vals[1])
        c2.alignment = ALIGN_CENTER
        c2.font = FONT_OK if is_n5 else FONT_BOLD
        if is_n5:
            c2.fill = FILL_OK
        c2.border = BORDER_CELL

        c3 = ws1.cell(row=r, column=3, value=vals[2])
        c3.alignment = ALIGN_RIGHT
        c3.number_format = "0.00"
        c3.font = FONT_OK if is_n5 else FONT_BODY
        if is_n5:
            c3.fill = FILL_OK
        c3.border = BORDER_CELL

        ws1.merge_cells(f"D{r}:E{r}")
        c4 = ws1.cell(row=r, column=4, value=vals[3])
        c4.alignment = ALIGN_LEFT
        c4.font = FONT_OK if is_n5 else FONT_MUTED
        for col in (4, 5):
            ws1.cell(row=r, column=col).border = BORDER_CELL
            if is_n5:
                ws1.cell(row=r, column=col).fill = FILL_OK

    set_widths(ws1, {1: 10, 2: 26, 3: 18, 4: 28, 5: 36})
    configure_sheet_print(ws1, landscape=True, freeze_cell="A6")

    # Sheet 2: AHP Baseline (Siregar & Wulandari, 2021)
    ws2 = wb.create_sheet("2_AHP_Baseline")
    _build_ahp_sheet(
        ws2,
        "PERHITUNGAN AHP BASELINE (TABEL 2 SIREGAR & WULANDARI, 2021)",
        "Seluruh angka dihitung otomatis memakai rumus Excel (resiprokal, normalisasi, bobot w, WS, CV, Lambda Maks, CI, RI, CR).",
        DEFAULT_AHP_MATRIX,
        "PETUNJUK: Sel berwarna kuning (segitiga atas matriks) dapat diubah untuk simulasi. Segitiga bawah otomatis menghitung 1/a_ij dan CR otomatis terhitung.",
        is_inconsistent_demo=False,
    )

    # Sheet 3: Uji Matriks Tidak Konsisten (CR > 0.10)
    ws3 = wb.create_sheet("3_Uji_Tidak_Konsisten")
    bad_matrix = [
        [1.0, 7.0, 0.2, 5.0, 3.0],
        [1.0 / 7.0, 1.0, 9.0, 1.0 / 3.0, 5.0],
        [5.0, 1.0 / 9.0, 1.0, 7.0, 0.2],
        [0.2, 3.0, 1.0 / 7.0, 1.0, 9.0],
        [1.0 / 3.0, 0.2, 5.0, 1.0 / 9.0, 1.0],
    ]
    _build_ahp_sheet(
        ws3,
        "UJI PENOLAKAN MATRIKS AHP TIDAK KONSISTEN (CR > 0,10)",
        "Simulasi kontradiksi transitivitas (misal C1 >> C2, C2 >> C3, tetapi C3 >> C1) yang memicu penolakan otomatis.",
        bad_matrix,
        "HASIL UJI: Matriks ini sengaja dibuat bertabrakan logikanya -> CR = 1,7631 > 0,10 sehingga status otomatis TIDAK KONSISTEN (DITOLAK).",
        is_inconsistent_demo=True,
    )

    EXCEL_DIR.mkdir(parents=True, exist_ok=True)
    wb.save(str(AHP_XLSX_PATH))


# ==============================================================================
# WORKBOOK 2: SAW (50 ALTERNATIF) + PENGUJIAN DECISION ANALYSIS
# ==============================================================================

def generate_saw_workbook() -> None:
    alts = load_csv_file(DEFAULT_CSV_PATH)
    ahp_res = calculate_ahp(DEFAULT_AHP_MATRIX)
    weights = ahp_res["weights"]
    n_alt = len(alts)  # 50

    wb = Workbook()

    # ------------------------------------------------------------------
    # SHEET 1: 1_Bobot_&_Data_X
    # ------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "1_Bobot_&_Data_X"
    style_banner(
        ws1,
        10,
        "MODUL 2: BOBOT PRIORITAS AHP & MATRIKS KEPUTUSAN (X) 50 PAKET ISP",
        "SPK Pemilihan Provider Internet Rumah (Topik 12) | Sumber Data: data/isp_alternatives.csv (50 Alternatif, 10 Provider)",
    )

    style_section_bar(ws1, 4, 10, "A. PARAMETER BOBOT PRIORITAS AHP & KATEGORI KRITERIA (DARI MODUL AHP)")
    hdr_w = ["", "", "", "Parameter", "C1 Harga/Bln", "C2 Area", "C3 Kecepatan", "C4 TV Kabel", "C5 Registrasi", "Total / Cek"]
    ws1.row_dimensions[5].height = 22
    for col, h in enumerate(hdr_w, start=1):
        c = ws1.cell(row=5, column=col, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL

    # Row 6: Kategori (E6:I6)
    ws1.row_dimensions[6].height = 20
    ws1.merge_cells("A6:D6")
    c_k = ws1.cell(row=6, column=1, value="Kategori Kriteria (Cost / Benefit)")
    c_k.font = FONT_BOLD
    c_k.alignment = ALIGN_RIGHT
    for col in range(1, 5):
        ws1.cell(row=6, column=col).border = BORDER_CELL
        ws1.cell(row=6, column=col).fill = FILL_SUBTLE
    for j, crit in enumerate(CRITERIA):
        c = ws1.cell(row=6, column=5 + j, value=crit["category"])
        c.alignment = ALIGN_CENTER
        c.font = FONT_WARN if crit["category"] == "Cost" else FONT_OK
        c.fill = FILL_WARN if crit["category"] == "Cost" else FILL_OK
        c.border = BORDER_CELL
    c_kc = ws1.cell(row=6, column=10, value="2 Cost, 3 Benefit")
    c_kc.font = FONT_MUTED
    c_kc.alignment = ALIGN_CENTER
    c_kc.border = BORDER_CELL

    # Row 7: Bobot Prioritas w (E7:I7)
    ws1.row_dimensions[7].height = 21
    ws1.merge_cells("A7:D7")
    c_wl = ws1.cell(row=7, column=1, value="Bobot Prioritas AHP (w)")
    c_wl.font = FONT_BOLD
    c_wl.alignment = ALIGN_RIGHT
    for col in range(1, 5):
        ws1.cell(row=7, column=col).border = BORDER_CELL
        ws1.cell(row=7, column=col).fill = FILL_SUBTLE
    for j, w_val in enumerate(weights):
        c = ws1.cell(row=7, column=5 + j, value=round(w_val, 8))
        c.font = FONT_BOLD
        c.fill = FILL_INPUT
        c.number_format = "0.00000"
        c.alignment = ALIGN_RIGHT
        c.border = BORDER_CELL
    c_wsum = ws1.cell(row=7, column=10, value="=SUM(E7:I7)")
    c_wsum.font = FONT_OK
    c_wsum.fill = FILL_OK
    c_wsum.number_format = "0.00000"
    c_wsum.alignment = ALIGN_RIGHT
    c_wsum.border = BORDER_CELL

    # Row 8: Persentase bobot
    ws1.row_dimensions[8].height = 20
    ws1.merge_cells("A8:D8")
    c_pl = ws1.cell(row=8, column=1, value="Bobot dalam Persentase (%)")
    c_pl.font = FONT_MUTED
    c_pl.alignment = ALIGN_RIGHT
    for col in range(1, 5):
        ws1.cell(row=8, column=col).border = BORDER_CELL
    for j in range(5):
        col_let = get_column_letter(5 + j)
        c = ws1.cell(row=8, column=5 + j, value=f"={col_let}7")
        c.font = FONT_BODY
        c.number_format = "0.00%"
        c.alignment = ALIGN_RIGHT
        c.border = BORDER_CELL
    c_psum = ws1.cell(row=8, column=10, value="=SUM(E8:I8)")
    c_psum.font = FONT_BOLD
    c_psum.number_format = "0.00%"
    c_psum.alignment = ALIGN_RIGHT
    c_psum.border = BORDER_CELL

    # Tabel B: Matriks Keputusan X (Row 12..61)
    style_section_bar(ws1, 10, 10, "B. MATRIKS KEPUTUSAN (X) - 50 ALTERNATIF PAKET PROVIDER INTERNET RUMAH")
    hdr_x = [
        "No", "Kode", "Nama Paket Alternatif", "Provider",
        "C1 Harga/Bln (Rp)", "C2 Area (1-100)", "C3 Kecepatan (Mbps)",
        "C4 TV Kabel (1-100)", "C5 Registrasi (Rp)", "Catatan",
    ]
    ws1.row_dimensions[11].height = 24
    for col, h in enumerate(hdr_x, start=1):
        c = ws1.cell(row=11, column=col, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL

    x_start = 12
    x_end = x_start + n_alt - 1  # 61
    for idx, a in enumerate(alts):
        r = x_start + idx
        ws1.row_dimensions[r].height = 19
        row_fill = FILL_ZEBRA if idx % 2 == 1 else None
        vals = [
            idx + 1,
            a["kode"],
            a["nama_alternatif"],
            a["provider"],
            a["c1_harga_bulanan"],
            a["c2_area"],
            a["c3_kecepatan"],
            a["c4_tv_kabel"],
            a["c5_biaya_registrasi"],
            "Valid (> 0)",
        ]
        fmts = ["0", "@", "@", "@", "#,##0", "0", "0", "0", "#,##0", "@"]
        aligns = [
            ALIGN_CENTER, ALIGN_CENTER, ALIGN_LEFT, ALIGN_LEFT,
            ALIGN_RIGHT, ALIGN_RIGHT, ALIGN_RIGHT, ALIGN_RIGHT, ALIGN_RIGHT, ALIGN_CENTER,
        ]
        for col, (v, nf, al) in enumerate(zip(vals, fmts, aligns), start=1):
            c = ws1.cell(row=r, column=col, value=v)
            c.font = FONT_BOLD if col == 2 else (FONT_MUTED if col == 10 else FONT_BODY)
            c.number_format = nf
            c.alignment = al
            if row_fill:
                c.fill = row_fill
            c.border = BORDER_CELL

    # Baris 62: MIN, Baris 63: MAX, Baris 64: Pembagi SAW
    r_min, r_max, r_div = x_end + 1, x_end + 2, x_end + 3  # 62, 63, 64
    summary_defs = [
        (r_min, "Nilai Minimum (MIN)", lambda cl: f"=MIN({cl}{x_start}:{cl}{x_end})", FILL_SUBTLE, "Dipakai untuk Cost"),
        (r_max, "Nilai Maksimum (MAX)", lambda cl: f"=MAX({cl}{x_start}:{cl}{x_end})", FILL_SUBTLE, "Dipakai untuk Benefit"),
        (r_div, "Nilai Pembagi SAW (Otomatis)", lambda cl: f'=IF({cl}$6="Cost",{cl}{r_min},{cl}{r_max})', FILL_HEADER, "IF Cost->MIN else MAX"),
    ]
    for r, label, fn, fill, note in summary_defs:
        ws1.row_dimensions[r].height = 21
        ws1.merge_cells(f"A{r}:D{r}")
        c_l = ws1.cell(row=r, column=1, value=label)
        c_l.font = FONT_BOLD
        c_l.alignment = ALIGN_RIGHT
        for col in range(1, 5):
            ws1.cell(row=r, column=col).fill = fill
            ws1.cell(row=r, column=col).border = BORDER_TOTAL if r == r_div else BORDER_CELL
        for j in range(5):
            col = 5 + j
            cl = get_column_letter(col)
            c = ws1.cell(row=r, column=col, value=fn(cl))
            c.font = FONT_BOLD
            c.fill = fill
            c.number_format = "#,##0" if j in (0, 4) else "0"
            c.alignment = ALIGN_RIGHT
            c.border = BORDER_TOTAL if r == r_div else BORDER_CELL
        c_n = ws1.cell(row=r, column=10, value=note)
        c_n.font = FONT_MUTED
        c_n.fill = fill
        c_n.alignment = ALIGN_CENTER
        c_n.border = BORDER_TOTAL if r == r_div else BORDER_CELL

    set_widths(ws1, {1: 6, 2: 9, 3: 32, 4: 15, 5: 17, 6: 14, 7: 18, 8: 16, 9: 17, 10: 19})
    configure_sheet_print(ws1, landscape=True, freeze_cell="E12")

    # ------------------------------------------------------------------
    # SHEET 2: 2_Normalisasi_R_&_Ranking
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("2_Normalisasi_R_&_Ranking")
    style_banner(
        ws2,
        11,
        "PERHITUNGAN SAW: MATRIKS TERNORMALISASI (R), SKOR PREFERENSI (Vi) & PERINGKAT",
        "Rumus Cost: r_ij = MIN(x_j)/x_ij | Rumus Benefit: r_ij = x_ij/MAX(x_j) | Skor Akhir: V_i = SUMPRODUCT(r_i, w)",
    )

    style_section_bar(ws2, 4, 11, "A. REFERENSI KATEGORI & BOBOT AHP AKTIF (TERHUBUNG KE SHEET 1)")
    ws2.row_dimensions[5].height = 20
    ws2.merge_cells("A5:D5")
    ws2["A5"] = "Kategori Kriteria"
    ws2["A5"].font = FONT_BOLD
    ws2["A5"].alignment = ALIGN_RIGHT
    for col in range(1, 5):
        ws2.cell(row=5, column=col).fill = FILL_SUBTLE
        ws2.cell(row=5, column=col).border = BORDER_CELL
    for j in range(5):
        cl = get_column_letter(5 + j)
        c = ws2.cell(row=5, column=5 + j, value=f"='1_Bobot_&_Data_X'!{cl}6")
        c.alignment = ALIGN_CENTER
        c.font = FONT_WARN if CRITERIA[j]["category"] == "Cost" else FONT_OK
        c.fill = FILL_WARN if CRITERIA[j]["category"] == "Cost" else FILL_OK
        c.border = BORDER_CELL
    ws2.merge_cells("J5:K5")
    ws2["J5"] = "Metode: SAW"
    ws2["J5"].font = FONT_BOLD
    ws2["J5"].alignment = ALIGN_CENTER
    for col in (10, 11):
        ws2.cell(row=5, column=col).fill = FILL_SUBTLE
        ws2.cell(row=5, column=col).border = BORDER_CELL

    ws2.row_dimensions[6].height = 21
    ws2.merge_cells("A6:D6")
    ws2["A6"] = "Bobot Prioritas AHP (w)"
    ws2["A6"].font = FONT_BOLD
    ws2["A6"].alignment = ALIGN_RIGHT
    for col in range(1, 5):
        ws2.cell(row=6, column=col).fill = FILL_SUBTLE
        ws2.cell(row=6, column=col).border = BORDER_CELL
    for j in range(5):
        cl = get_column_letter(5 + j)
        c = ws2.cell(row=6, column=5 + j, value=f"='1_Bobot_&_Data_X'!{cl}7")
        c.font = FONT_BOLD
        c.fill = FILL_OK
        c.number_format = "0.00000"
        c.alignment = ALIGN_RIGHT
        c.border = BORDER_CELL
    c_wt = ws2.cell(row=6, column=10, value="=SUM(E6:I6)")
    c_wt.font = FONT_OK
    c_wt.fill = FILL_OK
    c_wt.number_format = "0.00000"
    c_wt.alignment = ALIGN_RIGHT
    c_wt.border = BORDER_CELL
    c_wn = ws2.cell(row=6, column=11, value="Cek = 1")
    c_wn.font = FONT_MUTED
    c_wn.alignment = ALIGN_CENTER
    c_wn.border = BORDER_CELL

    # Tabel Matriks R & Vi (Baris 9..58)
    style_section_bar(ws2, 7, 11, "B. MATRIKS TERNORMALISASI (R), SKOR PREFERENSI (Vi) & PERINGKAT 50 ALTERNATIF")
    hdr_r = [
        "No", "Kode", "Nama Paket Alternatif", "Provider",
        "r_i1 (C1 Cost)", "r_i2 (C2 Ben)", "r_i3 (C3 Ben)", "r_i4 (C4 Ben)", "r_i5 (C5 Cost)",
        "Skor Vi (SUMPRODUCT)", "Peringkat",
    ]
    ws2.row_dimensions[8].height = 24
    for col, h in enumerate(hdr_r, start=1):
        c = ws2.cell(row=8, column=col, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL

    r_start = 9
    r_end = r_start + n_alt - 1  # 58
    for idx in range(n_alt):
        r = r_start + idx
        xr = x_start + idx
        ws2.row_dimensions[r].height = 19
        row_fill = FILL_ZEBRA if idx % 2 == 1 else None

        ws2.cell(row=r, column=1, value=idx + 1).alignment = ALIGN_CENTER
        ws2.cell(row=r, column=2, value=f"='1_Bobot_&_Data_X'!B{xr}").alignment = ALIGN_CENTER
        ws2.cell(row=r, column=3, value=f"='1_Bobot_&_Data_X'!C{xr}").alignment = ALIGN_LEFT
        ws2.cell(row=r, column=4, value=f"='1_Bobot_&_Data_X'!D{xr}").alignment = ALIGN_LEFT

        for j in range(5):
            col = 5 + j
            cl = get_column_letter(col)
            formula_r = (
                f'=IF({cl}$5="Cost",\'1_Bobot_&_Data_X\'!{cl}${r_min}/\'1_Bobot_&_Data_X\'!{cl}{xr},'
                f'\'1_Bobot_&_Data_X\'!{cl}{xr}/\'1_Bobot_&_Data_X\'!{cl}${r_max})'
            )
            c = ws2.cell(row=r, column=col, value=formula_r)
            c.number_format = "0.0000"
            c.alignment = ALIGN_RIGHT

        c_v = ws2.cell(row=r, column=10, value=f"=SUMPRODUCT(E{r}:I{r},$E$6:$I$6)")
        c_v.number_format = "0.0000"
        c_v.alignment = ALIGN_RIGHT

        c_rk = ws2.cell(row=r, column=11, value=f"=RANK(J{r},$J${r_start}:$J${r_end})")
        c_rk.number_format = "0"
        c_rk.alignment = ALIGN_CENTER

        for col in range(1, 12):
            cell = ws2.cell(row=r, column=col)
            cell.font = FONT_BOLD if col in (2, 10, 11) else FONT_BODY
            if row_fill:
                cell.fill = row_fill
            cell.border = BORDER_CELL

    # Ringkasan Top 10 Otomatis (Baris 60..71)
    style_section_bar(ws2, 60, 11, "C. RINGKASAN TOP 10 REKOMENDASI TERBAIK (OTOMATIS VIA INDEX / MATCH)")
    hdr_top = ["Rank", "Kode", "Nama Paket Alternatif", "Provider", "Harga/Bln (Rp)", "Area", "Kecepatan (Mbps)", "TV Kabel", "Registrasi (Rp)", "Skor Vi", "Status"]
    ws2.row_dimensions[61].height = 24
    for col, h in enumerate(hdr_top, start=1):
        c = ws2.cell(row=61, column=col, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL

    for rk in range(1, 11):
        r = 61 + rk
        ws2.row_dimensions[r].height = 20
        m_expr = f"MATCH(A{r},$K${r_start}:$K${r_end},0)"
        ws2.cell(row=r, column=1, value=rk).alignment = ALIGN_CENTER
        ws2.cell(row=r, column=2, value=f"=INDEX($B${r_start}:$B${r_end},{m_expr})").alignment = ALIGN_CENTER
        ws2.cell(row=r, column=3, value=f"=INDEX($C${r_start}:$C${r_end},{m_expr})").alignment = ALIGN_LEFT
        ws2.cell(row=r, column=4, value=f"=INDEX($D${r_start}:$D${r_end},{m_expr})").alignment = ALIGN_LEFT
        ws2.cell(row=r, column=5, value=f"=INDEX('1_Bobot_&_Data_X'!$E${x_start}:$E${x_end},{m_expr})").number_format = "#,##0"
        ws2.cell(row=r, column=6, value=f"=INDEX('1_Bobot_&_Data_X'!$F${x_start}:$F${x_end},{m_expr})").number_format = "0"
        ws2.cell(row=r, column=7, value=f"=INDEX('1_Bobot_&_Data_X'!$G${x_start}:$G${x_end},{m_expr})").number_format = "0"
        ws2.cell(row=r, column=8, value=f"=INDEX('1_Bobot_&_Data_X'!$H${x_start}:$H${x_end},{m_expr})").number_format = "0"
        ws2.cell(row=r, column=9, value=f"=INDEX('1_Bobot_&_Data_X'!$I${x_start}:$I${x_end},{m_expr})").number_format = "#,##0"
        ws2.cell(row=r, column=10, value=f"=INDEX($J${r_start}:$J${r_end},{m_expr})").number_format = "0.0000"
        ws2.cell(row=r, column=11, value="REKOMENDASI #1" if rk == 1 else (f"Runner-Up #{rk}" if rk <= 3 else "Top 10")).alignment = ALIGN_CENTER

        for col in range(1, 12):
            c = ws2.cell(row=r, column=col)
            if col in (5, 6, 7, 8, 9, 10):
                c.alignment = ALIGN_RIGHT
            c.font = FONT_OK if rk == 1 else (FONT_BOLD if col in (1, 2, 10) else FONT_BODY)
            if rk == 1:
                c.fill = FILL_OK
            c.border = BORDER_CELL

    set_widths(ws2, {1: 6, 2: 9, 3: 32, 4: 14, 5: 14, 6: 13, 7: 15, 8: 13, 9: 14, 10: 18, 11: 15})
    configure_sheet_print(ws2, landscape=True, freeze_cell="E9")

    # ------------------------------------------------------------------
    # SHEET 3: 3_Uji_WhatIf
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("3_Uji_WhatIf")
    style_banner(
        ws3,
        12,
        "UJI 1: WHAT-IF ANALYSIS (SIMULASI PROMO PAKET A31 ICONNET 20 MBPS)",
        "Mengubah input kriteria paket target (sel kuning) dan menghitung ulang MIN/MAX, Normalisasi R, Vi, dan Peringkat 50 paket secara live.",
    )

    style_section_bar(ws3, 4, 12, "A. PANEL INPUT SIMULASI WHAT-IF & RINGKASAN DAMPAK PERINGKAT")
    # Kiri (A5:D9): Input What-If
    inp_rows = [
        ("Target Kode Alternatif", "A31", "@", "Runner-Up Baseline (ICONNET 20 Mbps)"),
        ("Harga Bulanan Baru (C1)", 197000, "#,##0", "Promo diskon 10% dari Rp 219.000"),
        ("Biaya Registrasi Baru (C5)", 50000, "#,##0", "Promo pasang dari Rp 250.000"),
        ("Kecepatan Baru (C3, opsional)", 20, "0", "Tetap 20 Mbps (ubah jika ingin simulasi upgrade)"),
    ]
    for i, (lbl, val, nf, note) in enumerate(inp_rows):
        r = 5 + i
        ws3.row_dimensions[r].height = 21
        ws3.merge_cells(f"A{r}:B{r}")
        c1 = ws3.cell(row=r, column=1, value=lbl)
        c1.font = FONT_BOLD
        c1.fill = FILL_SUBTLE
        c1.alignment = ALIGN_LEFT
        ws3.cell(row=r, column=1).border = BORDER_CELL
        ws3.cell(row=r, column=2).border = BORDER_CELL
        ws3.cell(row=r, column=2).fill = FILL_SUBTLE

        c2 = ws3.cell(row=r, column=3, value=val)
        c2.font = FONT_BOLD
        c2.fill = FILL_INPUT
        c2.number_format = nf
        c2.alignment = ALIGN_RIGHT if nf != "@" else ALIGN_CENTER
        c2.border = BORDER_CELL

        ws3.merge_cells(f"D{r}:F{r}")
        c3 = ws3.cell(row=r, column=4, value=note)
        c3.font = FONT_MUTED
        c3.alignment = ALIGN_LEFT
        for col in (4, 5, 6):
            ws3.cell(row=r, column=col).border = BORDER_CELL

    # Kanan (H5:L9): Ringkasan Before vs After
    wi_start = 13
    wi_end = wi_start + n_alt - 1  # 62
    wi_min = wi_end + 1  # 63
    wi_max = wi_end + 2  # 64

    res_rows = [
        (
            "Skor Vi Baseline (Sebelum)",
            f"=INDEX('2_Normalisasi_R_&_Ranking'!$J${r_start}:$J${r_end},MATCH($C$5,'2_Normalisasi_R_&_Ranking'!$B${r_start}:$B${r_end},0))",
            "0.0000",
        ),
        (
            "Peringkat Baseline (Sebelum)",
            f"=INDEX('2_Normalisasi_R_&_Ranking'!$K${r_start}:$K${r_end},MATCH($C$5,'2_Normalisasi_R_&_Ranking'!$B${r_start}:$B${r_end},0))",
            "0",
        ),
        (
            "Skor Vi What-If (Sesudah)",
            f"=INDEX($K${wi_start}:$K${wi_end},MATCH($C$5,$B${wi_start}:$B${wi_end},0))",
            "0.0000",
        ),
        (
            "Peringkat What-If (Sesudah)",
            f"=INDEX($L${wi_start}:$L${wi_end},MATCH($C$5,$B${wi_start}:$B${wi_end},0))",
            "0",
        ),
    ]
    for i, (lbl, formula, nf) in enumerate(res_rows):
        r = 5 + i
        ws3.merge_cells(f"H{r}:J{r}")
        c_l = ws3.cell(row=r, column=8, value=lbl)
        c_l.font = FONT_BOLD
        c_l.fill = FILL_SUBTLE
        c_l.alignment = ALIGN_LEFT
        for col in (8, 9, 10):
            ws3.cell(row=r, column=col).border = BORDER_CELL
            ws3.cell(row=r, column=col).fill = FILL_SUBTLE

        ws3.merge_cells(f"K{r}:L{r}")
        c_v = ws3.cell(row=r, column=11, value=formula)
        c_v.font = FONT_OK if i >= 2 else FONT_BOLD
        c_v.fill = FILL_OK if i >= 2 else FILL_HEADER
        c_v.number_format = nf
        c_v.alignment = ALIGN_RIGHT
        for col in (11, 12):
            ws3.cell(row=r, column=col).border = BORDER_CELL
            ws3.cell(row=r, column=col).fill = FILL_OK if i >= 2 else FILL_HEADER

    # Row 9: Kesimpulan What-If
    ws3.row_dimensions[9].height = 22
    ws3.merge_cells("A9:G9")
    ws3["A9"] = "Catatan: Harga promo Rp 197.000 menjadi MIN(C1) baru sehingga seluruh rasio r_i1 paket lain ikut dihitung ulang otomatis."
    ws3["A9"].font = FONT_MUTED
    ws3["A9"].alignment = ALIGN_LEFT
    ws3.merge_cells("H9:L9")
    ws3["H9"] = '=IF(K8<K6,"BERHASIL NAIK PERINGKAT (Delta Vi = "&TEXT(K7-K5,"+0.0000;-0.0000")&")","PERINGKAT TETAP / TURUN")'
    ws3["H9"].font = FONT_OK
    ws3["H9"].fill = FILL_OK
    ws3["H9"].alignment = ALIGN_CENTER
    for col in range(8, 13):
        ws3.cell(row=9, column=col).border = BORDER_CELL
        ws3.cell(row=9, column=col).fill = FILL_OK

    # Tabel 50 Alternatif What-If (Baris 13..62)
    style_section_bar(ws3, 11, 12, "B. PERHITUNGAN ULANG 50 ALTERNATIF PADA SKENARIO WHAT-IF")
    hdr_wi = [
        "No", "Kode", "Nama Paket", "C1 Baru", "C2", "C3 Baru", "C4", "C5 Baru",
        "r_i1 Baru", "r_i5 Baru", "Skor Vi Baru", "Rank Baru",
    ]
    ws3.row_dimensions[12].height = 24
    for col, h in enumerate(hdr_wi, start=1):
        c = ws3.cell(row=12, column=col, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL

    for idx in range(n_alt):
        r = wi_start + idx
        xr = x_start + idx
        ws3.row_dimensions[r].height = 19
        is_a31 = alts[idx]["kode"] == "A31"
        row_fill = FILL_OK if is_a31 else (FILL_ZEBRA if idx % 2 == 1 else None)

        ws3.cell(row=r, column=1, value=idx + 1).alignment = ALIGN_CENTER
        ws3.cell(row=r, column=2, value=f"='1_Bobot_&_Data_X'!B{xr}").alignment = ALIGN_CENTER
        ws3.cell(row=r, column=3, value=f"='1_Bobot_&_Data_X'!C{xr}").alignment = ALIGN_LEFT
        ws3.cell(row=r, column=4, value=f"=IF(B{r}=$C$5,$C$6,'1_Bobot_&_Data_X'!E{xr})").number_format = "#,##0"
        ws3.cell(row=r, column=5, value=f"='1_Bobot_&_Data_X'!F{xr}").number_format = "0"
        ws3.cell(row=r, column=6, value=f"=IF(B{r}=$C$5,$C$8,'1_Bobot_&_Data_X'!G{xr})").number_format = "0"
        ws3.cell(row=r, column=7, value=f"='1_Bobot_&_Data_X'!H{xr}").number_format = "0"
        ws3.cell(row=r, column=8, value=f"=IF(B{r}=$C$5,$C$7,'1_Bobot_&_Data_X'!I{xr})").number_format = "#,##0"
        ws3.cell(row=r, column=9, value=f"=D${wi_min}/D{r}").number_format = "0.0000"
        ws3.cell(row=r, column=10, value=f"=H${wi_min}/H{r}").number_format = "0.0000"
        # Skor Vi penuh dengan 5 kriteria terhitung ulang terhadap MIN/MAX baru!
        vi_wi = (
            f"='1_Bobot_&_Data_X'!$E$7*(D${wi_min}/D{r})"
            f"+'1_Bobot_&_Data_X'!$F$7*(E{r}/E${wi_max})"
            f"+'1_Bobot_&_Data_X'!$G$7*(F{r}/F${wi_max})"
            f"+'1_Bobot_&_Data_X'!$H$7*(G{r}/G${wi_max})"
            f"+'1_Bobot_&_Data_X'!$I$7*(H${wi_min}/H{r})"
        )
        ws3.cell(row=r, column=11, value=vi_wi).number_format = "0.0000"
        ws3.cell(row=r, column=12, value=f"=RANK(K{r},$K${wi_start}:$K${wi_end})").number_format = "0"

        for col in range(1, 13):
            c = ws3.cell(row=r, column=col)
            if col in range(4, 12):
                c.alignment = ALIGN_RIGHT
            elif col == 12:
                c.alignment = ALIGN_CENTER
            c.font = FONT_OK if is_a31 else (FONT_BOLD if col in (2, 11, 12) else FONT_BODY)
            if row_fill:
                c.fill = row_fill
            c.border = BORDER_CELL

    # Baris MIN & MAX What-If (63, 64)
    for r, lbl, fn in [
        (wi_min, "MIN Baru (What-If)", "MIN"),
        (wi_max, "MAX Baru (What-If)", "MAX"),
    ]:
        ws3.row_dimensions[r].height = 21
        ws3.merge_cells(f"A{r}:C{r}")
        ws3.cell(row=r, column=1, value=lbl).font = FONT_BOLD
        ws3.cell(row=r, column=1).alignment = ALIGN_RIGHT
        for col in range(1, 4):
            ws3.cell(row=r, column=col).fill = FILL_HEADER
            ws3.cell(row=r, column=col).border = BORDER_TOTAL
        for col in range(4, 9):
            cl = get_column_letter(col)
            c = ws3.cell(row=r, column=col, value=f"={fn}({cl}{wi_start}:{cl}{wi_end})")
            c.font = FONT_BOLD
            c.fill = FILL_HEADER
            c.number_format = "#,##0" if col in (4, 8) else "0"
            c.alignment = ALIGN_RIGHT
            c.border = BORDER_TOTAL
        for col in range(9, 13):
            ws3.cell(row=r, column=col, value="-").alignment = ALIGN_CENTER
            ws3.cell(row=r, column=col).fill = FILL_HEADER
            ws3.cell(row=r, column=col).border = BORDER_TOTAL

    set_widths(ws3, {1: 6, 2: 9, 3: 30, 4: 13, 5: 8, 6: 10, 7: 8, 8: 13, 9: 11, 10: 11, 11: 14, 12: 11})
    configure_sheet_print(ws3, landscape=True, freeze_cell="D13")

    # ------------------------------------------------------------------
    # SHEET 4: 4_Uji_Sensitivity_Spearman
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("4_Uji_Sensitivity_Spearman")
    style_banner(
        ws4,
        14,
        "UJI 2: SENSITIVITY & SCENARIO ANALYSIS (RANK REVERSAL & SPEARMAN'S RHO)",
        "Menguji stabilitas ranking 50 paket pada 4 skenario bobot. Rumus Spearman: ρ = 1 - (6 * Σd_i^2) / (n * (n^2 - 1))",
    )

    style_section_bar(ws4, 4, 14, "A. MATRIKS BOBOT 4 SKENARIO & RINGKASAN SPEARMAN'S RHO (OTOMATIS)")
    hdr_s = [
        "Kode", "Nama Skenario", "w1 Harga", "w2 Area", "w3 Speed", "w4 TV", "w5 Reg",
        "Total w", "Pemenang #1", "Skor #1", "Rank Reversal?", "Σ d_i^2", "Spearman ρ", "Interpretasi",
    ]
    ws4.row_dimensions[5].height = 24
    for col, h in enumerate(hdr_s, start=1):
        c = ws4.cell(row=5, column=col, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL

    sens_start = 13
    sens_end = sens_start + n_alt - 1  # 62
    sens_sum = sens_end + 1  # 63

    # Kolom pada Tabel B (Baris 13..62):
    # A=No, B=Kode, C=Nama, D=V_S1, E=Rank_S1, F=V_S2, G=Rank_S2, H=d2_S2,
    # I=V_S3, J=Rank_S3, K=d2_S3, L=V_S4, M=Rank_S4, N=d2_S4
    scen_meta = [
        ("S1", "Baseline AHP (Siregar & Wulandari, 2021)", None, "D", "E", None),
        ("S2", "Hemat Biaya / Mahasiswa", [0.52, 0.15, 0.12, 0.03, 0.18], "F", "G", "H"),
        ("S3", "Kecepatan Tinggi / WFH", [0.18, 0.22, 0.48, 0.05, 0.07], "I", "J", "K"),
        ("S4", "Jangkauan Luas & TV Keluarga", [0.20, 0.25, 0.20, 0.30, 0.05], "L", "M", "N"),
    ]

    for idx, (scode, sname, sw, vcol, rcol, dcol) in enumerate(scen_meta):
        r = 6 + idx
        ws4.row_dimensions[r].height = 28 if idx == 0 else 22
        ws4.cell(row=r, column=1, value=scode).alignment = ALIGN_CENTER
        ws4.cell(row=r, column=2, value=sname).alignment = ALIGN_LEFT

        for j in range(5):
            col = 3 + j
            if sw is None:
                src_cl = get_column_letter(5 + j)
                c = ws4.cell(row=r, column=col, value=f"='1_Bobot_&_Data_X'!{src_cl}7")
                c.fill = FILL_SUBTLE
            else:
                c = ws4.cell(row=r, column=col, value=sw[j])
                c.fill = FILL_INPUT
            c.number_format = "0.0000" if sw is None else "0.00"
            c.alignment = ALIGN_RIGHT

        c_sum = ws4.cell(row=r, column=8, value=f"=SUM(C{r}:G{r})")
        c_sum.number_format = "0.0000"
        c_sum.alignment = ALIGN_RIGHT

        c_top = ws4.cell(row=r, column=9, value=f'=INDEX($B${sens_start}:$B${sens_end},MATCH(1,${rcol}${sens_start}:${rcol}${sens_end},0))')
        c_top.alignment = ALIGN_CENTER

        c_topv = ws4.cell(row=r, column=10, value=f"=MAX(${vcol}${sens_start}:${vcol}${sens_end})")
        c_topv.number_format = "0.0000"
        c_topv.alignment = ALIGN_RIGHT

        c_rev = ws4.cell(row=r, column=11, value="Baseline" if idx == 0 else f'=IF(I{r}<>$I$6,"YA (REVERSAL)","TIDAK")')
        c_rev.alignment = ALIGN_CENTER

        c_d2 = ws4.cell(row=r, column=12, value=0 if dcol is None else f"={dcol}{sens_sum}")
        c_d2.number_format = "#,##0"
        c_d2.alignment = ALIGN_RIGHT

        c_rho = ws4.cell(row=r, column=13, value=f"=1-(6*L{r})/(50*(50^2-1))")
        c_rho.number_format = "0.0000"
        c_rho.alignment = ALIGN_RIGHT

        c_int = ws4.cell(
            row=r,
            column=14,
            value='=IF(M' + str(r) + '>=0.8,"Sangat Stabil",IF(M' + str(r) + '>=0.5,"Sensitif Sedang","Sangat Sensitif"))',
        )
        c_int.alignment = ALIGN_CENTER

        for col in range(1, 15):
            cell = ws4.cell(row=r, column=col)
            cell.font = FONT_BOLD if col in (1, 9, 10, 11, 13) else FONT_BODY
            if col == 11 and idx in (1, 3):
                cell.fill = FILL_WARN
                cell.font = FONT_WARN
            elif col == 13:
                cell.fill = FILL_OK if idx == 0 else FILL_SUBTLE
            cell.border = BORDER_CELL

    # Tabel B: 50 Baris Skor, Rank & d^2
    style_section_bar(ws4, 11, 14, "B. PERHITUNGAN SKOR Vi, RANK, DAN SELISIH KUADRAT (d_i^2) UNTUK 50 ALTERNATIF")
    hdr_sb = [
        "No", "Kode", "Nama Paket",
        "Vi S1 (Base)", "Rank S1",
        "Vi S2 (Hemat)", "Rank S2", "d^2 S2",
        "Vi S3 (WFH)", "Rank S3", "d^2 S3",
        "Vi S4 (TV)", "Rank S4", "d^2 S4",
    ]
    ws4.row_dimensions[12].height = 24
    for col, h in enumerate(hdr_sb, start=1):
        c = ws4.cell(row=12, column=col, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL

    for idx in range(n_alt):
        r = sens_start + idx
        rr = r_start + idx
        ws4.row_dimensions[r].height = 19
        row_fill = FILL_ZEBRA if idx % 2 == 1 else None

        ws4.cell(row=r, column=1, value=idx + 1).alignment = ALIGN_CENTER
        ws4.cell(row=r, column=2, value=f"='2_Normalisasi_R_&_Ranking'!B{rr}").alignment = ALIGN_CENTER
        ws4.cell(row=r, column=3, value=f"='2_Normalisasi_R_&_Ranking'!C{rr}").alignment = ALIGN_LEFT

        # S1
        ws4.cell(row=r, column=4, value=f"=SUMPRODUCT('2_Normalisasi_R_&_Ranking'!$E{rr}:$I{rr},$C$6:$G$6)").number_format = "0.0000"
        ws4.cell(row=r, column=5, value=f"=RANK(D{r},$D${sens_start}:$D${sens_end})").number_format = "0"
        # S2
        ws4.cell(row=r, column=6, value=f"=SUMPRODUCT('2_Normalisasi_R_&_Ranking'!$E{rr}:$I{rr},$C$7:$G$7)").number_format = "0.0000"
        ws4.cell(row=r, column=7, value=f"=RANK(F{r},$F${sens_start}:$F${sens_end})").number_format = "0"
        ws4.cell(row=r, column=8, value=f"=(E{r}-G{r})^2").number_format = "#,##0"
        # S3
        ws4.cell(row=r, column=9, value=f"=SUMPRODUCT('2_Normalisasi_R_&_Ranking'!$E{rr}:$I{rr},$C$8:$G$8)").number_format = "0.0000"
        ws4.cell(row=r, column=10, value=f"=RANK(I{r},$I${sens_start}:$I${sens_end})").number_format = "0"
        ws4.cell(row=r, column=11, value=f"=(E{r}-J{r})^2").number_format = "#,##0"
        # S4
        ws4.cell(row=r, column=12, value=f"=SUMPRODUCT('2_Normalisasi_R_&_Ranking'!$E{rr}:$I{rr},$C$9:$G$9)").number_format = "0.0000"
        ws4.cell(row=r, column=13, value=f"=RANK(L{r},$L${sens_start}:$L${sens_end})").number_format = "0"
        ws4.cell(row=r, column=14, value=f"=(E{r}-M{r})^2").number_format = "#,##0"

        for col in range(1, 15):
            c = ws4.cell(row=r, column=col)
            if col in (4, 6, 8, 9, 11, 12, 14):
                c.alignment = ALIGN_RIGHT
            elif col in (5, 7, 10, 13):
                c.alignment = ALIGN_CENTER
            c.font = FONT_BOLD if col in (2, 5, 7, 10, 13) else FONT_BODY
            if row_fill:
                c.fill = row_fill
            c.border = BORDER_CELL

    # Baris Total Σ d^2 (Baris 63)
    ws4.row_dimensions[sens_sum].height = 22
    ws4.merge_cells(f"A{sens_sum}:G{sens_sum}")
    ws4.cell(row=sens_sum, column=1, value="TOTAL Σ d_i^2 (Masuk ke Rumus Spearman ρ di atas)").font = FONT_BOLD
    ws4.cell(row=sens_sum, column=1).alignment = ALIGN_RIGHT
    for col in range(1, 15):
        ws4.cell(row=sens_sum, column=col).fill = FILL_HEADER
        ws4.cell(row=sens_sum, column=col).border = BORDER_TOTAL
    for col in (8, 11, 14):
        cl = get_column_letter(col)
        c = ws4.cell(row=sens_sum, column=col, value=f"=SUM({cl}{sens_start}:{cl}{sens_end})")
        c.font = FONT_BOLD
        c.number_format = "#,##0"
        c.alignment = ALIGN_RIGHT

    set_widths(
        ws4,
        {1: 6, 2: 34, 3: 34, 4: 11, 5: 9, 6: 12, 7: 9, 8: 10, 9: 12, 10: 10, 11: 15, 12: 11, 13: 11, 14: 16},
    )
    configure_sheet_print(ws4, landscape=True, freeze_cell="D13")

    # ------------------------------------------------------------------
    # SHEET 5: 5_Uji_Goal_Seeking
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("5_Uji_Goal_Seeking")
    style_banner(
        ws5,
        7,
        "UJI 3: GOAL SEEKING ANALYSIS (TARGET NILAI AGAR #2 A31 MENYALIP #1 A50)",
        "Menghitung mundur nilai minimal perubahan kriteria (C1 Harga Bulanan & C3 Kecepatan) beserta verifikasi substitusi langsung.",
    )

    # KASUS A: Goal Seeking C1 Harga Bulanan (Cost - Rezim 2 Pemecah Minimum)
    style_section_bar(ws5, 4, 7, "A. KASUS 1: GOAL SEEKING C1 HARGA BULANAN (COST) - A31 MENYALIP A50")
    for idx, h in enumerate(["Komponen Perhitungan", "Nilai", "Rumus / Penjelasan"], start=1):
        c = ws5.cell(row=5, column=idx, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL
    ws5.merge_cells("C5:G5")
    for col in range(3, 8):
        ws5.cell(row=5, column=col).border = BORDER_CELL
        ws5.cell(row=5, column=col).fill = FILL_HEADER
    ws5.row_dimensions[5].height = 22

    # Helper match expressions
    m_a31_x = f"MATCH(\"A31\",'1_Bobot_&_Data_X'!$B${x_start}:$B${x_end},0)"
    m_a50_x = f"MATCH(\"A50\",'1_Bobot_&_Data_X'!$B${x_start}:$B${x_end},0)"
    m_a31_r = f"MATCH(\"A31\",'2_Normalisasi_R_&_Ranking'!$B${r_start}:$B${r_end},0)"
    m_a50_r = f"MATCH(\"A50\",'2_Normalisasi_R_&_Ranking'!$B${r_start}:$B${r_end},0)"

    gs_c1_rows = [
        ("Harga Awal A31 (x_A31,1)", f"=INDEX('1_Bobot_&_Data_X'!$E${x_start}:$E${x_end},{m_a31_x})", "#,##0", "A31 sudah merupakan harga termurah (MIN C1 = Rp 219.000)"),
        ("Harga Awal A50 (x_A50,1)", f"=INDEX('1_Bobot_&_Data_X'!$E${x_start}:$E${x_end},{m_a50_x})", "#,##0", "Tarif bulanan pemenang saat ini (Indosat HiFi 300 Mbps)"),
        ("Bobot Kriteria C1 (w1)", "='1_Bobot_&_Data_X'!E7", "0.00000", "Bobot prioritas Harga Bulanan dari AHP"),
        ("Win Margin Target (ε)", 0.0001, "0.0000", "Selisih skor minimal agar A31 unggul tipis di atas A50"),
        ("Skor Non-C1 A31 (S_A31)", f"=INDEX('2_Normalisasi_R_&_Ranking'!$J${r_start}:$J${r_end},{m_a31_r})-(B8*INDEX('2_Normalisasi_R_&_Ranking'!$E${r_start}:$E${r_end},{m_a31_r}))", "0.0000", "Kontribusi C2..C5 milik A31 (tidak berubah saat C1 turun)"),
        ("Skor Non-C1 A50 (S_A50)", f"=INDEX('2_Normalisasi_R_&_Ranking'!$J${r_start}:$J${r_end},{m_a50_r})-(B8*INDEX('2_Normalisasi_R_&_Ranking'!$E${r_start}:$E${r_end},{m_a50_r}))", "0.0000", "Kontribusi C2..C5 milik A50 (tidak berubah saat C1 turun)"),
        ("Target Rasio r_A50,1 Maksimum", "=1-((B11-B10)+B9)/B8", "0.0000", "Karena A31 tetap jadi MIN baru (r_A31,1 = 1), r_A50,1 harus turun ke batas ini"),
        ("Harga Target Eksak A31 (Rp)", "=B12*B7", "#,##0.00", "x* = r_A50,1_target * x_A50,1"),
        ("Harga Rekomendasi Aman (Kelipatan Rp 100)", "=INT(B13/100)*100", "#,##0", "Dibulatkan ke bawah agar pasti menyalip A50 (Rp 181.300)"),
        ("VERIFIKASI: Skor Baru V_A31 (saat C1 = B14)", "=B10+B8*1", "0.0000", "r_A31,1 = 181.300 / 181.300 = 1,0000"),
        ("VERIFIKASI: Skor Baru V_A50 (saat C1 A31 = B14)", "=B11+B8*(B14/B7)", "0.0000", "r_A50,1 turun menjadi 181.300 / 579.000 = 0,3131"),
        ("Status Verifikasi Goal Seeking C1", '=IF(B15>B16,"BERHASIL MENYALIP (V_A31 > V_A50)","BELUM MENYALIP")', "@", "A31 unggul +0,0001 atas A50 -> Terbukti Sah!"),
    ]
    for idx, (lbl, formula, nf, desc) in enumerate(gs_c1_rows):
        r = 6 + idx
        ws5.row_dimensions[r].height = 21
        is_key = idx in (8, 11)
        c1 = ws5.cell(row=r, column=1, value=lbl)
        c1.font = FONT_OK if is_key else FONT_BOLD
        c1.fill = FILL_OK if is_key else FILL_SUBTLE
        c1.alignment = ALIGN_LEFT
        c1.border = BORDER_CELL

        c2 = ws5.cell(row=r, column=2, value=formula)
        c2.font = FONT_OK if is_key else FONT_BOLD
        c2.fill = FILL_OK if is_key else (FILL_INPUT if idx == 3 else FILL_HEADER)
        c2.number_format = nf
        c2.alignment = ALIGN_CENTER if nf == "@" else ALIGN_RIGHT
        c2.border = BORDER_CELL

        ws5.merge_cells(f"C{r}:G{r}")
        c3 = ws5.cell(row=r, column=3, value=desc)
        c3.font = FONT_OK if is_key else FONT_MUTED
        c3.alignment = ALIGN_LEFT
        for col in range(3, 8):
            ws5.cell(row=r, column=col).border = BORDER_CELL
            if is_key:
                ws5.cell(row=r, column=col).fill = FILL_OK

    # KASUS B: Goal Seeking C3 Kecepatan (Benefit - Rezim 1 di bawah MAX 300 Mbps)
    style_section_bar(ws5, 19, 7, "B. KASUS 2: GOAL SEEKING C3 KECEPATAN INTERNET (BENEFIT) - A31 MENYALIP A50")
    ws5.row_dimensions[20].height = 22
    for idx, h in enumerate(["Komponen Perhitungan", "Nilai", "Rumus / Penjelasan"], start=1):
        c = ws5.cell(row=20, column=idx, value=h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = ALIGN_CENTER
        c.border = BORDER_CELL
    ws5.merge_cells("C20:G20")
    for col in range(3, 8):
        ws5.cell(row=20, column=col).border = BORDER_CELL
        ws5.cell(row=20, column=col).fill = FILL_HEADER

    gs_c3_rows = [
        ("Kecepatan Awal A31 (x_A31,3)", f"=INDEX('1_Bobot_&_Data_X'!$G${x_start}:$G${x_end},{m_a31_x})", "0.0", "Kecepatan paket ICONNET 20 Mbps saat ini"),
        ("Kecepatan Maksimum Dataset (MAX C3)", f"='1_Bobot_&_Data_X'!G{r_max}", "0.0", "Batas maksimum kecepatan (300 Mbps)"),
        ("Bobot Kriteria C3 (w3)", "='1_Bobot_&_Data_X'!G7", "0.00000", "Bobot prioritas Kecepatan Internet dari AHP"),
        ("Skor Awal V_A31 (Baseline)", f"=INDEX('2_Normalisasi_R_&_Ranking'!$J${r_start}:$J${r_end},{m_a31_r})", "0.0000", "Skor preferensi runner-up A31"),
        ("Skor Awal V_A50 (Baseline)", f"=INDEX('2_Normalisasi_R_&_Ranking'!$J${r_start}:$J${r_end},{m_a50_r})", "0.0000", "Skor preferensi pemenang A50"),
        ("Tambahan Skor Dibutuhkan (ΔV + ε)", "=B25-B24+B9", "0.0000", "Selisih skor yang harus ditutup melalui kenaikan C3"),
        ("Target Rasio r_A31,3 Baru", "=(B21/B22)+(B26/B23)", "0.0000", "r_baru = r_awal + (ΔV + ε) / w3"),
        ("Kecepatan Target Eksak (Mbps)", "=B27*B22", "0.00", "x* = r_baru * MAX(C3)"),
        ("Kecepatan Rekomendasi Aman (Mbps)", "=ROUNDUP(B28,1)", "0.0", "Dibulatkan ke atas 1 desimal (50,2 Mbps)"),
        ("VERIFIKASI: Skor Baru V_A31 (saat C3 = B29)", "=B24+B23*((B29-B21)/B22)", "0.0000", "Skor A31 naik menjadi 0,6979"),
        ("VERIFIKASI: Skor V_A50 (Tetap)", "=B25", "0.0000", "MAX(C3) tidak berubah (50,2 <= 300 Mbps), sehingga V_A50 tetap 0,6977"),
        ("Status Verifikasi Goal Seeking C3", '=IF(B30>B31,"BERHASIL MENYALIP (V_A31 > V_A50)","BELUM MENYALIP")', "@", "A31 unggul +0,0002 atas A50 -> Terbukti Sah!"),
    ]
    for idx, (lbl, formula, nf, desc) in enumerate(gs_c3_rows):
        r = 21 + idx
        ws5.row_dimensions[r].height = 21
        is_key = idx in (8, 11)
        c1 = ws5.cell(row=r, column=1, value=lbl)
        c1.font = FONT_OK if is_key else FONT_BOLD
        c1.fill = FILL_OK if is_key else FILL_SUBTLE
        c1.alignment = ALIGN_LEFT
        c1.border = BORDER_CELL

        c2 = ws5.cell(row=r, column=2, value=formula)
        c2.font = FONT_OK if is_key else FONT_BOLD
        c2.fill = FILL_OK if is_key else FILL_HEADER
        c2.number_format = nf
        c2.alignment = ALIGN_CENTER if nf == "@" else ALIGN_RIGHT
        c2.border = BORDER_CELL

        ws5.merge_cells(f"C{r}:G{r}")
        c3 = ws5.cell(row=r, column=3, value=desc)
        c3.font = FONT_OK if is_key else FONT_MUTED
        c3.alignment = ALIGN_LEFT
        for col in range(3, 8):
            ws5.cell(row=r, column=col).border = BORDER_CELL
            if is_key:
                ws5.cell(row=r, column=col).fill = FILL_OK

    set_widths(ws5, {1: 44, 2: 34, 3: 16, 4: 16, 5: 16, 6: 16, 7: 16})
    configure_sheet_print(ws5, landscape=True, freeze_cell="A6")

    EXCEL_DIR.mkdir(parents=True, exist_ok=True)
    wb.save(str(SAW_XLSX_PATH))


def main() -> None:
    generate_ahp_workbook()
    generate_saw_workbook()
    print(f"Generated: {AHP_XLSX_PATH}")
    print(f"Generated: {SAW_XLSX_PATH}")


if __name__ == "__main__":
    main()
