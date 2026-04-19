"""
Generate a properly formatted, sales-ready Excel workbook
from the pain point analyzer output.

Usage:
    py generate_sales_excel.py kannur_real_sales.csv kannur_real_reviews.csv -o kannur_sales_report.xlsx
"""

import csv
import argparse
from collections import defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


# ---- Color palette ----
WHITE = "FFFFFF"
DARK_BG = "1B2A4A"
HEADER_BG = "2D4A7A"
HIGH_BG = "FFE0E0"      # light red
MEDIUM_BG = "FFF3CD"     # light yellow
LOW_BG = "D4EDDA"        # light green
NEUTRAL_BG = "F8F9FA"    # light gray
ACCENT_GREEN = "28A745"
ACCENT_RED = "DC3545"
ACCENT_ORANGE = "FD7E14"
BORDER_COLOR = "DEE2E6"

thin_border = Border(
    left=Side(style='thin', color=BORDER_COLOR),
    right=Side(style='thin', color=BORDER_COLOR),
    top=Side(style='thin', color=BORDER_COLOR),
    bottom=Side(style='thin', color=BORDER_COLOR),
)


def style_header(ws, row, num_cols):
    """Apply dark header style to a row."""
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = Font(bold=True, color=WHITE, size=11, name="Calibri")
        cell.fill = PatternFill(start_color=HEADER_BG, end_color=HEADER_BG, fill_type="solid")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin_border


def style_data_cell(cell, wrap=False, align="left"):
    """Apply standard data cell styling."""
    cell.font = Font(size=10, name="Calibri")
    cell.alignment = Alignment(horizontal=align, vertical="top", wrap_text=wrap)
    cell.border = thin_border


def get_priority_fill(score):
    """Return fill color based on priority score."""
    if score > 60:
        return PatternFill(start_color=HIGH_BG, end_color=HIGH_BG, fill_type="solid")
    elif score >= 30:
        return PatternFill(start_color=MEDIUM_BG, end_color=MEDIUM_BG, fill_type="solid")
    else:
        return PatternFill(start_color=LOW_BG, end_color=LOW_BG, fill_type="solid")


def create_sales_sheet(wb, sales_data):
    """Create the main Sales Sheet tab."""
    ws = wb.active
    ws.title = "Sales Sheet"

    # -- Headers --
    headers = [
        "Rank", "Business Name", "Phone", "Has Website", "Website",
        "Business Age", "Neg Reviews", "Avg Rating",
        "Detected Issues", "Priority Score",
        "Pitch Line", "Recommended Solution"
    ]
    col_widths = [6, 30, 16, 12, 30, 14, 12, 11, 30, 13, 45, 40]

    style_header(ws, 1, len(headers))
    for col, h in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=h)
        ws.column_dimensions[get_column_letter(col)].width = col_widths[col - 1]

    # -- Data rows --
    for i, row_data in enumerate(sales_data, 1):
        r = i + 1
        score = int(row_data.get('priority_score', 0))
        fill = get_priority_fill(score)

        values = [
            i,
            row_data.get('business_name', ''),
            row_data.get('phone', ''),
            row_data.get('has_website', ''),
            row_data.get('website', ''),
            row_data.get('business_age', ''),
            int(row_data.get('total_negative_reviews', 0)),
            row_data.get('avg_rating', ''),
            row_data.get('detected_issues', ''),
            score,
            row_data.get('pitch_line', ''),
            row_data.get('recommended_solution', ''),
        ]

        for col, val in enumerate(values, 1):
            cell = ws.cell(row=r, column=col, value=val)
            style_data_cell(cell, wrap=(col in (9, 11, 12)), align="center" if col in (1, 4, 6, 7, 8, 10) else "left")
            cell.fill = fill

        # Bold the score
        ws.cell(row=r, column=10).font = Font(bold=True, size=11, name="Calibri")

        # Color the has_website cell
        website_cell = ws.cell(row=r, column=4)
        if row_data.get('has_website') == 'no':
            website_cell.font = Font(bold=True, color=ACCENT_RED, size=10, name="Calibri")
        else:
            website_cell.font = Font(bold=True, color=ACCENT_GREEN, size=10, name="Calibri")

    # Freeze header row
    ws.freeze_panes = "A2"
    # Auto-filter
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(sales_data)+1}"

    ws.sheet_properties.tabColor = "2D4A7A"


def create_reviews_sheet(wb, reviews_data):
    """Create the Reviews Detail tab showing all reviews grouped by business."""
    ws = wb.create_sheet("Reviews Detail")

    headers = [
        "#", "Business Name", "Rating", "Reviewer", "Date",
        "Review Text", "Owner Reply"
    ]
    col_widths = [5, 30, 8, 20, 14, 70, 40]

    style_header(ws, 1, len(headers))
    for col, h in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=h)
        ws.column_dimensions[get_column_letter(col)].width = col_widths[col - 1]

    row_num = 2
    for idx, review in enumerate(reviews_data, 1):
        values = [
            idx,
            review.get('business_name', ''),
            int(review.get('review_rating', 0)),
            review.get('reviewer_name', ''),
            review.get('review_date', ''),
            review.get('review_text', '').replace('\n', ' ').replace('\r', ' ').strip(),
            review.get('owner_reply', '').replace('\n', ' ').replace('\r', ' ').strip(),
        ]

        for col, val in enumerate(values, 1):
            cell = ws.cell(row=row_num, column=col, value=val)
            style_data_cell(cell, wrap=(col in (6, 7)), align="center" if col in (1, 3) else "left")

        # Color rating cell
        rating = int(review.get('review_rating', 0))
        rating_cell = ws.cell(row=row_num, column=3)
        if rating == 1:
            rating_cell.fill = PatternFill(start_color="FFCCCC", end_color="FFCCCC", fill_type="solid")
            rating_cell.font = Font(bold=True, color=ACCENT_RED, size=10, name="Calibri")
        elif rating == 2:
            rating_cell.fill = PatternFill(start_color="FFE0CC", end_color="FFE0CC", fill_type="solid")
            rating_cell.font = Font(bold=True, color=ACCENT_ORANGE, size=10, name="Calibri")
        elif rating == 3:
            rating_cell.fill = PatternFill(start_color=MEDIUM_BG, end_color=MEDIUM_BG, fill_type="solid")
            rating_cell.font = Font(bold=True, size=10, name="Calibri")

        # Alternate row shading
        if idx % 2 == 0:
            for col in (1, 2, 4, 5):
                ws.cell(row=row_num, column=col).fill = PatternFill(
                    start_color=NEUTRAL_BG, end_color=NEUTRAL_BG, fill_type="solid"
                )

        row_num += 1

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{row_num - 1}"
    ws.sheet_properties.tabColor = "DC3545"


def create_summary_sheet(wb, sales_data, reviews_data):
    """Create the Summary Dashboard tab."""
    ws = wb.create_sheet("Summary")

    # -- Title --
    ws.merge_cells("A1:D1")
    title_cell = ws.cell(row=1, column=1, value="PAIN POINT ANALYSIS - SUMMARY DASHBOARD")
    title_cell.font = Font(bold=True, color=WHITE, size=14, name="Calibri")
    title_cell.fill = PatternFill(start_color=DARK_BG, end_color=DARK_BG, fill_type="solid")
    title_cell.alignment = Alignment(horizontal="center", vertical="center")

    ws.column_dimensions['A'].width = 28
    ws.column_dimensions['B'].width = 15
    ws.column_dimensions['C'].width = 5
    ws.column_dimensions['D'].width = 28
    ws.column_dimensions['E'].width = 15

    # -- Key Metrics --
    total = len(sales_data)
    with_reviews = sum(1 for r in sales_data if int(r.get('total_negative_reviews', 0)) > 0)
    no_website = sum(1 for r in sales_data if r.get('has_website') == 'no')
    high = sum(1 for r in sales_data if int(r.get('priority_score', 0)) > 60)
    medium = sum(1 for r in sales_data if 30 <= int(r.get('priority_score', 0)) <= 60)
    total_reviews = len(reviews_data)
    avg_score = sum(int(r.get('priority_score', 0)) for r in sales_data) / total if total else 0

    metrics = [
        ("Total Businesses", total),
        ("With Negative Reviews", with_reviews),
        ("Total Negative Reviews", total_reviews),
        ("Without Website", f"{no_website} ({no_website*100//total}%)"),
        ("Avg Priority Score", f"{avg_score:.1f}"),
        ("High Priority (>60)", high),
        ("Medium Priority (30-60)", medium),
    ]

    row = 3
    ws.cell(row=row, column=1, value="KEY METRICS").font = Font(bold=True, size=11, name="Calibri", color=HEADER_BG)
    row += 1
    for label, val in metrics:
        c1 = ws.cell(row=row, column=1, value=label)
        c2 = ws.cell(row=row, column=2, value=val)
        c1.font = Font(size=10, name="Calibri")
        c2.font = Font(bold=True, size=10, name="Calibri")
        c1.border = thin_border
        c2.border = thin_border
        c2.alignment = Alignment(horizontal="center")
        row += 1

    # -- Pain Point Breakdown --
    row += 1
    ws.cell(row=row, column=1, value="PAIN POINT BREAKDOWN").font = Font(bold=True, size=11, name="Calibri", color=HEADER_BG)
    row += 1

    # Count issues from sales data
    issue_counts = defaultdict(int)
    for r in sales_data:
        issues = r.get('detected_issues', '')
        if issues and issues != 'none':
            for issue in issues.split(', '):
                issue_counts[issue.strip()] += 1

    categories = ['digital_presence', 'execution', 'delivery_quality',
                   'communication', 'pricing_trust', 'professionalism']

    style_header(ws, row, 2)
    ws.cell(row=row, column=1, value="Category")
    ws.cell(row=row, column=2, value="Count")
    row += 1

    for cat in categories:
        count = issue_counts.get(cat, 0)
        c1 = ws.cell(row=row, column=1, value=cat.replace('_', ' ').title())
        c2 = ws.cell(row=row, column=2, value=count)
        c1.font = Font(size=10, name="Calibri")
        c2.font = Font(bold=True, size=10, name="Calibri")
        c1.border = thin_border
        c2.border = thin_border
        c2.alignment = Alignment(horizontal="center")

        # Color bar effect
        if count > 0:
            c2.fill = PatternFill(start_color="D6E9F8", end_color="D6E9F8", fill_type="solid")

        row += 1

    # -- Quick Win List (no website) --
    row += 1
    ws.cell(row=row, column=1, value="QUICK WINS - NO WEBSITE").font = Font(bold=True, size=11, name="Calibri", color=HEADER_BG)
    row += 1

    style_header(ws, row, 2)
    ws.cell(row=row, column=1, value="Business Name")
    ws.cell(row=row, column=2, value="Phone")
    row += 1

    no_web_list = [r for r in sales_data if r.get('has_website') == 'no' and r.get('phone', '').strip()]
    for biz in no_web_list[:15]:
        c1 = ws.cell(row=row, column=1, value=biz.get('business_name', ''))
        c2 = ws.cell(row=row, column=2, value=biz.get('phone', ''))
        c1.font = Font(size=10, name="Calibri")
        c2.font = Font(size=10, name="Calibri")
        c1.border = thin_border
        c2.border = thin_border
        row += 1

    ws.sheet_properties.tabColor = "28A745"


def main():
    parser = argparse.ArgumentParser(
        description='Generate a structured Excel report from pain point analysis data'
    )
    parser.add_argument('sales_csv', help='Sales CSV from pain_point_analyzer.py')
    parser.add_argument('reviews_csv', help='Reviews CSV from pain_point_scraper.py')
    parser.add_argument('-o', '--output', default='sales_report.xlsx', help='Output Excel file')

    args = parser.parse_args()

    # Load sales data
    sales_data = []
    with open(args.sales_csv, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            sales_data.append(row)

    # Sort by priority score descending
    sales_data.sort(key=lambda r: int(r.get('priority_score', 0)), reverse=True)

    # Load reviews data
    reviews_data = []
    with open(args.reviews_csv, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            reviews_data.append(row)

    # Sort reviews: group by business, then by rating ascending
    reviews_data.sort(key=lambda r: (r.get('business_name', ''), int(r.get('review_rating', 5))))

    print(f"\n   Loaded {len(sales_data)} businesses and {len(reviews_data)} reviews")

    # Create workbook
    wb = Workbook()

    create_sales_sheet(wb, sales_data)
    create_reviews_sheet(wb, reviews_data)
    create_summary_sheet(wb, sales_data, reviews_data)

    # Set row heights for readability
    for ws in wb.worksheets:
        ws.sheet_view.showGridLines = True
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            ws.row_dimensions[row[0].row].height = 30

    wb.save(args.output)
    print(f"   [OK] Saved: {args.output}")
    print(f"\n   3 sheets created:")
    print(f"   1. Sales Sheet   - Sorted by priority, color-coded, ready to call")
    print(f"   2. Reviews Detail - Every negative review with full text")
    print(f"   3. Summary        - Dashboard with metrics and pain point breakdown\n")


if __name__ == '__main__':
    main()
