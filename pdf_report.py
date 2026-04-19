"""
ChurchBook PDF 보고서 생성 모듈
주간, 월간, 연간, 개인별 보고서를 PDF로 생성한다.
"""

import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
)


def _register_korean_font():
    """한글 폰트를 등록한다. Malgun Gothic (맑은 고딕)을 사용한다."""
    font_paths = [
        r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\malgunbd.ttf",
    ]
    registered = False
    for path in font_paths:
        if os.path.exists(path):
            if "malgunbd" in path:
                pdfmetrics.registerFont(TTFont("MalgunBold", path))
            else:
                pdfmetrics.registerFont(TTFont("Malgun", path))
                registered = True
    if not registered:
        # 맑은 고딕이 없으면 다른 한글 폰트 시도
        fallbacks = [
            (r"C:\Windows\Fonts\gulim.ttc", "Gulim"),
            (r"C:\Windows\Fonts\batang.ttc", "Batang"),
        ]
        for path, name in fallbacks:
            if os.path.exists(path):
                pdfmetrics.registerFont(TTFont("Malgun", path))
                pdfmetrics.registerFont(TTFont("MalgunBold", path))
                registered = True
                break

    if not registered:
        raise RuntimeError("한글 폰트를 찾을 수 없습니다. Windows 환경에서 실행해 주세요.")


_register_korean_font()


# 스타일 정의
def _get_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        "KorTitle", fontName="MalgunBold", fontSize=18, alignment=1,
        spaceAfter=6, leading=24
    ))
    styles.add(ParagraphStyle(
        "KorSubtitle", fontName="Malgun", fontSize=11, alignment=1,
        spaceAfter=12, textColor=colors.grey, leading=14
    ))
    styles.add(ParagraphStyle(
        "KorHeading", fontName="MalgunBold", fontSize=13, spaceBefore=14,
        spaceAfter=6, leading=18
    ))
    styles.add(ParagraphStyle(
        "KorBody", fontName="Malgun", fontSize=9, leading=12
    ))
    styles.add(ParagraphStyle(
        "KorFooter", fontName="Malgun", fontSize=8, alignment=2,
        textColor=colors.grey, leading=10
    ))
    styles.add(ParagraphStyle(
        "KorRight", fontName="Malgun", fontSize=9, alignment=2, leading=12
    ))
    return styles


def _format_amount(amount):
    return f"{int(amount):,}"


def _build_income_table(incomes, styles):
    """수입 내역 테이블을 생성한다."""
    header = ["날짜", "교인명", "항목", "금액", "메모"]
    data = [header]

    for item in incomes:
        data.append([
            item["date"],
            item.get("member_name", "") or "무기명",
            item["category"],
            _format_amount(item["amount"]),
            item.get("memo", ""),
        ])

    if not incomes:
        data.append(["", "", "내역 없음", "", ""])

    col_widths = [55, 60, 60, 65, None]
    page_w = A4[0] - 40 * mm
    remaining = page_w - sum(w for w in col_widths if w)
    col_widths = [w if w else remaining for w in col_widths]

    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "MalgunBold"),
        ("FONTNAME", (0, 1), (-1, -1), "Malgun"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (3, 0), (3, -1), "RIGHT"),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F9FA")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def _build_expense_table(expenses, styles):
    """지출 내역 테이블을 생성한다."""
    header = ["날짜", "항목", "적요", "금액", "메모"]
    data = [header]

    for item in expenses:
        data.append([
            item["date"],
            item["category"],
            item.get("description", ""),
            _format_amount(item["amount"]),
            item.get("memo", ""),
        ])

    if not expenses:
        data.append(["", "", "내역 없음", "", ""])

    col_widths = [55, 55, None, 65, 60]
    page_w = A4[0] - 40 * mm
    remaining = page_w - sum(w for w in col_widths if w)
    col_widths = [w if w else remaining for w in col_widths]

    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "MalgunBold"),
        ("FONTNAME", (0, 1), (-1, -1), "Malgun"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (3, 0), (3, -1), "RIGHT"),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F9FA")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def _build_summary_table(balance_info, styles, show_carry_over=True):
    """결산 요약 테이블을 생성한다."""
    income_summary = balance_info["income_summary"]
    expense_summary = balance_info["expense_summary"]

    data = [
        ["구분", "항목", "금액"],
    ]

    if show_carry_over:
        data.append(["전기이월", "", _format_amount(balance_info["carry_over"])])

    # 수입 항목
    for cat, amt in income_summary.items():
        if cat == "합계":
            continue
        if amt > 0:
            data.append(["수입", cat, _format_amount(amt)])
    data.append(["수입 합계", "", _format_amount(balance_info["total_income"])])

    # 지출 항목
    for cat, amt in expense_summary.items():
        if cat == "합계":
            continue
        if amt > 0:
            data.append(["지출", cat, _format_amount(amt)])
    data.append(["지출 합계", "", _format_amount(balance_info["total_expense"])])

    # 잔액
    if show_carry_over:
        data.append(["잔액", "(전기이월 + 수입 - 지출)", _format_amount(balance_info["balance"])])
    else:
        weekly_balance = balance_info["total_income"] - balance_info["total_expense"]
        data.append(["잔액", "(수입 - 지출)", _format_amount(weekly_balance)])

    col_widths = [80, None, 90]
    page_w = A4[0] - 40 * mm
    remaining = page_w - sum(w for w in col_widths if w)
    col_widths = [w if w else remaining for w in col_widths]

    table = Table(data, colWidths=col_widths, repeatRows=1)

    style_commands = [
        ("FONTNAME", (0, 0), (-1, 0), "MalgunBold"),
        ("FONTNAME", (0, 1), (-1, -1), "Malgun"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (2, 0), (2, -1), "RIGHT"),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        # 수입합계, 지출합계, 잔액 행 강조
        ("FONTNAME", (0, -1), (-1, -1), "MalgunBold"),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#D5F5E3")),
    ]

    # 전기이월, 수입합계, 지출합계 행 찾아서 강조
    for i, row in enumerate(data):
        if row[0] == "전기이월":
            style_commands.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#EBF5FB")))
            style_commands.append(("FONTNAME", (0, i), (-1, i), "MalgunBold"))
        elif row[0] == "수입 합계":
            style_commands.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#EBF5FB")))
            style_commands.append(("FONTNAME", (0, i), (-1, i), "MalgunBold"))
        elif row[0] == "지출 합계":
            style_commands.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#FDEDEC")))
            style_commands.append(("FONTNAME", (0, i), (-1, i), "MalgunBold"))

    table.setStyle(TableStyle(style_commands))
    return table


def _build_period_totals_table(label, balance_info, styles):
    """기간별 총계 요약 테이블을 생성한다. (월 총계, 연 총계용)"""
    data = [
        ["구분", "전기이월", "수입합계", "지출합계", "잔액"],
        [
            label,
            _format_amount(balance_info["carry_over"]),
            _format_amount(balance_info["total_income"]),
            _format_amount(balance_info["total_expense"]),
            _format_amount(balance_info["balance"]),
        ],
    ]

    col_widths = [70, None, None, None, None]
    page_w = A4[0] - 40 * mm
    remaining = page_w - sum(w for w in col_widths if w)
    each = remaining / sum(1 for w in col_widths if w is None)
    col_widths = [w if w else each for w in col_widths]

    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "MalgunBold"),
        ("FONTNAME", (0, 1), (-1, -1), "MalgunBold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 1), (0, 1), colors.HexColor("#EBF5FB")),
        ("BACKGROUND", (-1, 1), (-1, 1), colors.HexColor("#D5F5E3")),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def generate_weekly_report(dm, target_date, output_path=None):
    """주간 보고서를 생성한다."""
    start_date, end_date = dm.get_week_range(target_date)
    settings = dm.get_settings()
    styles = _get_styles()

    if output_path is None:
        filename = f"주간보고서_{start_date}_{end_date}.pdf"
        output_path = os.path.join(dm.reports_dir, filename)

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=15 * mm, bottomMargin=15 * mm,
    )

    elements = []

    # 헤더
    elements.append(Paragraph(settings["church_name"], styles["KorTitle"]))
    elements.append(Paragraph(
        f"주간 재정 보고서 ({start_date} ~ {end_date})", styles["KorSubtitle"]
    ))
    elements.append(Spacer(1, 6))

    # 수입 내역
    elements.append(Paragraph("■ 수입 내역", styles["KorHeading"]))
    incomes = dm.get_incomes(start_date=start_date, end_date=end_date)
    elements.append(_build_income_table(incomes, styles))
    elements.append(Spacer(1, 10))

    # 지출 내역
    elements.append(Paragraph("■ 지출 내역", styles["KorHeading"]))
    expenses = dm.get_expenses(start_date=start_date, end_date=end_date)
    elements.append(_build_expense_table(expenses, styles))
    elements.append(Spacer(1, 10))

    # 주차 결산
    elements.append(Paragraph("■ 주차 결산", styles["KorHeading"]))
    balance_info = dm.get_balance_for_period(start_date, end_date)
    elements.append(_build_summary_table(balance_info, styles, show_carry_over=False))
    elements.append(Spacer(1, 14))

    # 월/연 기간 계산
    sd = datetime.strptime(start_date, "%Y-%m-%d").date()
    year = sd.year
    month = sd.month
    month_start, month_end = dm.get_month_range(year, month)
    year_start, year_end = dm.get_year_range(year)

    # 해당월 총계
    elements.append(Paragraph(f"■ {month}월 총계", styles["KorHeading"]))
    month_balance = dm.get_balance_for_period(month_start, month_end)
    elements.append(_build_period_totals_table(f"{year}년 {month}월", month_balance, styles))
    elements.append(Spacer(1, 10))

    # 해당년 총계
    elements.append(Paragraph(f"■ {year}년 총계", styles["KorHeading"]))
    year_balance = dm.get_balance_for_period(year_start, year_end)
    elements.append(_build_period_totals_table(f"{year}년", year_balance, styles))
    elements.append(Spacer(1, 16))

    # 푸터
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
    elements.append(Spacer(1, 4))
    footer_text = f"작성일: {datetime.now().strftime('%Y-%m-%d')}"
    if settings.get("treasurer_name"):
        footer_text += f"  |  담당: {settings['treasurer_name']}"
    elements.append(Paragraph(footer_text, styles["KorFooter"]))

    doc.build(elements)
    return output_path


def generate_monthly_report(dm, year, month, output_path=None):
    """월간 보고서를 생성한다."""
    start_date, end_date = dm.get_month_range(year, month)
    settings = dm.get_settings()
    styles = _get_styles()

    if output_path is None:
        filename = f"월간보고서_{year}년{month:02d}월.pdf"
        output_path = os.path.join(dm.reports_dir, filename)

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=15 * mm, bottomMargin=15 * mm,
    )

    elements = []

    # 헤더
    elements.append(Paragraph(settings["church_name"], styles["KorTitle"]))
    elements.append(Paragraph(
        f"월간 재정 보고서 ({year}년 {month}월)", styles["KorSubtitle"]
    ))
    elements.append(Spacer(1, 6))

    # 수입 내역
    elements.append(Paragraph("■ 수입 내역", styles["KorHeading"]))
    incomes = dm.get_incomes(start_date=start_date, end_date=end_date)
    elements.append(_build_income_table(incomes, styles))
    elements.append(Spacer(1, 10))

    # 지출 내역
    elements.append(Paragraph("■ 지출 내역", styles["KorHeading"]))
    expenses = dm.get_expenses(start_date=start_date, end_date=end_date)
    elements.append(_build_expense_table(expenses, styles))
    elements.append(Spacer(1, 10))

    # 결산
    elements.append(Paragraph("■ 결산", styles["KorHeading"]))
    balance_info = dm.get_balance_for_period(start_date, end_date)
    elements.append(_build_summary_table(balance_info, styles))
    elements.append(Spacer(1, 16))

    # 푸터
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
    elements.append(Spacer(1, 4))
    footer_text = f"작성일: {datetime.now().strftime('%Y-%m-%d')}"
    if settings.get("treasurer_name"):
        footer_text += f"  |  담당: {settings['treasurer_name']}"
    elements.append(Paragraph(footer_text, styles["KorFooter"]))

    doc.build(elements)
    return output_path


def generate_annual_report(dm, year, output_path=None):
    """연간 보고서를 생성한다."""
    start_date, end_date = dm.get_year_range(year)
    settings = dm.get_settings()
    styles = _get_styles()

    if output_path is None:
        filename = f"연간보고서_{year}년.pdf"
        output_path = os.path.join(dm.reports_dir, filename)

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=15 * mm, bottomMargin=15 * mm,
    )

    elements = []

    # 헤더
    elements.append(Paragraph(settings["church_name"], styles["KorTitle"]))
    elements.append(Paragraph(
        f"연간 재정 보고서 ({year}년)", styles["KorSubtitle"]
    ))
    elements.append(Spacer(1, 6))

    # 월별 수입 요약 테이블
    elements.append(Paragraph("■ 월별 수입 요약", styles["KorHeading"]))
    from data_manager import DataManager
    cats = DataManager.INCOME_CATEGORIES
    header = ["월"] + cats + ["합계"]
    monthly_data = [header]
    grand_income = {cat: 0 for cat in cats}
    grand_income_total = 0

    for m in range(1, 13):
        ms, me = dm.get_month_range(year, m)
        s = dm.get_income_summary(ms, me)
        row = [f"{m}월"]
        row_total = 0
        for cat in cats:
            amt = s.get(cat, 0)
            grand_income[cat] += amt
            row_total += amt
            row.append(_format_amount(amt) if amt > 0 else "-")
        grand_income_total += row_total
        row.append(_format_amount(row_total))
        monthly_data.append(row)

    # 합계 행
    total_row = ["합계"]
    for cat in cats:
        total_row.append(_format_amount(grand_income[cat]))
    total_row.append(_format_amount(grand_income_total))
    monthly_data.append(total_row)

    n_cols = len(header)
    page_w = A4[0] - 40 * mm
    col_w = page_w / n_cols
    income_monthly_table = Table(monthly_data, colWidths=[col_w] * n_cols, repeatRows=1)
    income_monthly_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "MalgunBold"),
        ("FONTNAME", (0, 1), (-1, -1), "Malgun"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#F8F9FA")]),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#EBF5FB")),
        ("FONTNAME", (0, -1), (-1, -1), "MalgunBold"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]))
    elements.append(income_monthly_table)
    elements.append(Spacer(1, 12))

    # 월별 지출 요약 테이블
    elements.append(Paragraph("■ 월별 지출 요약", styles["KorHeading"]))
    exp_cats = DataManager.EXPENSE_CATEGORIES
    exp_header = ["월"] + exp_cats + ["합계"]
    exp_monthly_data = [exp_header]
    grand_expense = {cat: 0 for cat in exp_cats}
    grand_expense_total = 0

    for m in range(1, 13):
        ms, me = dm.get_month_range(year, m)
        s = dm.get_expense_summary(ms, me)
        row = [f"{m}월"]
        row_total = 0
        for cat in exp_cats:
            amt = s.get(cat, 0)
            grand_expense[cat] += amt
            row_total += amt
            row.append(_format_amount(amt) if amt > 0 else "-")
        grand_expense_total += row_total
        row.append(_format_amount(row_total))
        exp_monthly_data.append(row)

    total_row = ["합계"]
    for cat in exp_cats:
        total_row.append(_format_amount(grand_expense[cat]))
    total_row.append(_format_amount(grand_expense_total))
    exp_monthly_data.append(total_row)

    n_cols_e = len(exp_header)
    col_w_e = page_w / n_cols_e
    expense_monthly_table = Table(exp_monthly_data, colWidths=[col_w_e] * n_cols_e, repeatRows=1)
    expense_monthly_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "MalgunBold"),
        ("FONTNAME", (0, 1), (-1, -1), "Malgun"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#F8F9FA")]),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#FDEDEC")),
        ("FONTNAME", (0, -1), (-1, -1), "MalgunBold"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(expense_monthly_table)
    elements.append(Spacer(1, 12))

    # 연간 결산
    elements.append(Paragraph("■ 연간 결산", styles["KorHeading"]))
    balance_info = dm.get_balance_for_period(start_date, end_date)
    elements.append(_build_summary_table(balance_info, styles))
    elements.append(Spacer(1, 16))

    # 푸터
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
    elements.append(Spacer(1, 4))
    footer_text = f"작성일: {datetime.now().strftime('%Y-%m-%d')}"
    if settings.get("treasurer_name"):
        footer_text += f"  |  담당: {settings['treasurer_name']}"
    elements.append(Paragraph(footer_text, styles["KorFooter"]))

    doc.build(elements)
    return output_path


def generate_member_report(dm, member_id, year, output_path=None):
    """개인별 헌금 보고서를 생성한다."""
    member = dm.get_member(member_id)
    if not member:
        raise ValueError(f"교인 ID {member_id}을(를) 찾을 수 없습니다.")

    start_date, end_date = dm.get_year_range(year)
    settings = dm.get_settings()
    styles = _get_styles()

    if output_path is None:
        filename = f"개인보고서_{member['name']}_{year}년.pdf"
        output_path = os.path.join(dm.reports_dir, filename)

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=15 * mm, bottomMargin=15 * mm,
    )

    elements = []

    # 헤더
    elements.append(Paragraph(settings["church_name"], styles["KorTitle"]))
    elements.append(Paragraph(
        f"개인 헌금 보고서 - {member['name']} ({year}년)", styles["KorSubtitle"]
    ))
    elements.append(Spacer(1, 6))

    # 헌금 내역
    elements.append(Paragraph("■ 헌금 내역", styles["KorHeading"]))
    incomes = dm.get_incomes(start_date=start_date, end_date=end_date, member_id=member_id)

    header = ["날짜", "항목", "금액", "메모"]
    data = [header]
    for item in incomes:
        data.append([
            item["date"],
            item["category"],
            _format_amount(item["amount"]),
            item.get("memo", ""),
        ])

    if not incomes:
        data.append(["", "내역 없음", "", ""])

    col_widths = [70, 80, 80, None]
    page_w = A4[0] - 40 * mm
    remaining = page_w - sum(w for w in col_widths if w)
    col_widths = [w if w else remaining for w in col_widths]

    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "MalgunBold"),
        ("FONTNAME", (0, 1), (-1, -1), "Malgun"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (2, 0), (2, -1), "RIGHT"),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F9FA")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 12))

    # 항목별 합계
    elements.append(Paragraph("■ 항목별 합계", styles["KorHeading"]))
    from data_manager import DataManager
    cats = DataManager.INCOME_CATEGORIES
    summary_data = [["항목", "금액"]]
    grand_total = 0
    for cat in cats:
        total = sum(i["amount"] for i in incomes if i["category"] == cat)
        if total > 0:
            summary_data.append([cat, _format_amount(total)])
            grand_total += total
    summary_data.append(["합계", _format_amount(grand_total)])

    summary_table = Table(summary_data, colWidths=[120, 120], repeatRows=1)
    summary_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "MalgunBold"),
        ("FONTNAME", (0, 1), (-1, -1), "Malgun"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#D5F5E3")),
        ("FONTNAME", (0, -1), (-1, -1), "MalgunBold"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 16))

    # 푸터
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
    elements.append(Spacer(1, 4))
    footer_text = f"작성일: {datetime.now().strftime('%Y-%m-%d')}"
    if settings.get("treasurer_name"):
        footer_text += f"  |  담당: {settings['treasurer_name']}"
    elements.append(Paragraph(footer_text, styles["KorFooter"]))

    doc.build(elements)
    return output_path
