# -*- coding: utf-8 -*-
"""
엑셀 재정자료 파일들을 ChurchBook 데이터로 임포트하는 스크립트
"""

import os
import sys
import glob
import openpyxl
from data_manager import DataManager


# 엑셀 시트명 → 수입 카테고리 매핑
SHEET_TO_CATEGORY = {
    "십일조": "십일조",
    "감사헌금": "감사헌금",
    "건축헌금": "건축헌금",
    "선교헌금": "선교헌금",
    "주일헌금": "주일헌금",
    "기타": "기타수입",
    "비전헌금": "기타수입",
}

# 개인 헌금 시트 (이름 + 금액)
INDIVIDUAL_SHEETS = ["십일조", "감사헌금", "건축헌금", "선교헌금"]

# 지출 적요 → 카테고리 매핑 키워드
EXPENSE_KEYWORDS = {
    "사례비": ["사례", "반주"],
    "은행이자": ["이자"],
    "행정비": ["공과금", "비품", "주차", "스텐다드", "물"],
}


def classify_expense(description):
    """지출 적요를 카테고리로 분류한다."""
    desc = description.strip().lower() if description else ""
    for category, keywords in EXPENSE_KEYWORDS.items():
        for kw in keywords:
            if kw in desc:
                return category
    return "기타"


def extract_date_from_filename(filename):
    """파일명에서 날짜를 추출한다. (재정자료-2026-01-04.xlsx → 2026-01-04)"""
    base = os.path.basename(filename).replace(".xlsx", "")
    parts = base.split("-")
    if len(parts) >= 4:
        return f"{parts[1]}-{parts[2]}-{parts[3]}"
    return None


def read_individual_sheet(ws):
    """개인 헌금 시트에서 (이름, 금액) 리스트를 추출한다."""
    entries = []
    for row in ws.iter_rows(min_row=3, max_row=ws.max_row, values_only=False):
        vals = {cell.column: cell.value for cell in row}
        name = vals.get(3)  # C열 = 이름
        amount = vals.get(4)  # D열 = 금액

        if not amount or not isinstance(amount, (int, float)) or amount <= 0:
            continue

        # 합계 행 건너뛰기
        a_val = vals.get(1)
        if a_val and isinstance(a_val, str) and "합" in a_val:
            continue

        # 이름이 없는 행 건너뛰기 (합계 수식 행)
        if not name or (isinstance(name, str) and name.strip() == ""):
            continue

        name = str(name).strip()
        entries.append((name, int(amount)))

    return entries


def read_total_sheet(ws):
    """합계만 있는 시트에서 총액을 추출한다."""
    total = 0
    for row in ws.iter_rows(min_row=3, max_row=ws.max_row, values_only=False):
        vals = {cell.column: cell.value for cell in row}
        amount = vals.get(4)  # D열
        a_val = vals.get(1)

        # 합계 행 건너뛰기
        if a_val and isinstance(a_val, str) and "합" in a_val:
            continue

        if amount and isinstance(amount, (int, float)) and amount > 0:
            name = vals.get(3)
            # "주일헌금" 같은 항목명은 이름이 아님
            if name and isinstance(name, str) and name.strip() in ("주일헌금",):
                total += int(amount)
            elif name is None:
                continue  # 소계 행 무시
            else:
                total += int(amount)

    return total


def read_expense_sheet(ws):
    """대차자료(지출) 시트에서 (적요, 금액) 리스트를 추출한다."""
    entries = []
    for row in ws.iter_rows(min_row=3, max_row=ws.max_row, values_only=False):
        vals = {cell.column: cell.value for cell in row}
        desc = vals.get(3)   # C열 = 적요
        amount = vals.get(4)  # D열 = 금액

        if not amount or not isinstance(amount, (int, float)) or amount <= 0:
            continue
        if not desc or not isinstance(desc, str):
            continue

        desc = desc.strip()
        if desc:
            entries.append((desc, int(amount)))

    return entries


def read_summary_sheet(ws):
    """전체현황 시트에서 항목별 금액을 읽는다. {항목명: 금액}"""
    summary = {}
    for row in ws.iter_rows(min_row=1, max_row=20, values_only=False):
        vals = {cell.column: cell.value for cell in row}
        label = vals.get(1)  # A열 = 항목명
        amount = vals.get(2)  # B열 = 금액
        if label and isinstance(label, str):
            label = label.strip().replace(" ", "")
            if amount and isinstance(amount, (int, float)):
                summary[label] = int(amount)
            else:
                summary[label] = 0
    return summary


def import_all(dm: DataManager, directory: str):
    """디렉토리의 모든 재정자료 엑셀 파일을 임포트한다."""
    files = sorted(glob.glob(os.path.join(directory, "재정자료-*.xlsx")))

    if not files:
        print("임포트할 재정자료 파일이 없습니다.")
        return

    print(f"발견된 파일: {len(files)}개")
    print("-" * 60)

    # 1단계: 모든 파일에서 교인 이름 수집 (전체현황 기준으로 유효한 시트만)
    all_names = set()
    for filepath in files:
        wb = openpyxl.load_workbook(filepath, data_only=True)
        summary = read_summary_sheet(wb["전체현황"]) if "전체현황" in wb.sheetnames else {}
        for sheet_name in INDIVIDUAL_SHEETS:
            # 전체현황에서 해당 항목의 금액이 0이면 건너뛰기
            if summary.get(sheet_name, 0) == 0:
                continue
            if sheet_name in wb.sheetnames:
                entries = read_individual_sheet(wb[sheet_name])
                for name, _ in entries:
                    if name and name not in ("무명", "무기명", ""):
                        all_names.add(name)
        wb.close()

    # 2단계: 교인 등록
    print(f"\n[교인 등록] {len(all_names)}명")
    member_map = {}  # 이름 → member_id
    for name in sorted(all_names):
        member = dm.add_member(name)
        member_map[name] = member["id"]
        print(f"  등록: {name} → {member['id']}")

    # 3단계: 각 파일에서 수입/지출 임포트
    total_income_count = 0
    total_expense_count = 0

    for filepath in files:
        filename = os.path.basename(filepath)
        date_str = extract_date_from_filename(filepath)
        if not date_str:
            print(f"\n[건너뜀] {filename} - 날짜 추출 실패")
            continue

        print(f"\n[임포트] {filename} (날짜: {date_str})")
        wb = openpyxl.load_workbook(filepath, data_only=True)

        # 전체현황에서 유효한 항목 확인
        summary = read_summary_sheet(wb["전체현황"]) if "전체현황" in wb.sheetnames else {}

        # 수입: 개인 헌금 시트
        for sheet_name in INDIVIDUAL_SHEETS:
            if sheet_name not in wb.sheetnames:
                continue
            # 전체현황에서 해당 항목이 0이면 건너뛰기 (템플릿 잔여 데이터)
            if summary.get(sheet_name, 0) == 0:
                continue
            category = SHEET_TO_CATEGORY[sheet_name]
            entries = read_individual_sheet(wb[sheet_name])

            for name, amount in entries:
                if name in ("무명", "무기명", ""):
                    mid, mname = None, None
                else:
                    mid = member_map.get(name)
                    mname = name

                dm.add_income(date_str, category, amount, mid, mname)
                total_income_count += 1

            if entries:
                total = sum(a for _, a in entries)
                print(f"  {category}: {len(entries)}건, {total:,}원")

        # 수입: 주일헌금 (합계만)
        if "주일헌금" in wb.sheetnames:
            ws = wb["주일헌금"]
            # 전체현황에서 주일헌금 금액 읽기
            total_amt = 0
            summary_ws = wb["전체현황"]
            for row in summary_ws.iter_rows(min_row=1, max_row=20, values_only=False):
                vals = {cell.column: cell.value for cell in row}
                if vals.get(1) and isinstance(vals.get(1), str) and "주일헌금" in vals.get(1, ""):
                    amt = vals.get(2)
                    if amt and isinstance(amt, (int, float)):
                        total_amt = int(amt)
                        break

            if total_amt > 0:
                dm.add_income(date_str, "주일헌금", total_amt, None, None)
                total_income_count += 1
                print(f"  주일헌금: {total_amt:,}원")

        # 수입: 기타, 비전헌금
        for sheet_name in ("기타", "비전헌금"):
            if sheet_name not in wb.sheetnames:
                continue
            category = SHEET_TO_CATEGORY[sheet_name]
            entries = read_individual_sheet(wb[sheet_name])
            for name, amount in entries:
                mid = member_map.get(name) if name else None
                mname = name if name else None
                dm.add_income(date_str, category, amount, mid, mname)
                total_income_count += 1
            if entries:
                total = sum(a for _, a in entries)
                print(f"  {category} ({sheet_name}): {len(entries)}건, {total:,}원")

        # 지출: 대차자료
        if "대차자료" in wb.sheetnames:
            expenses = read_expense_sheet(wb["대차자료"])
            for desc, amount in expenses:
                category = classify_expense(desc)
                dm.add_expense(date_str, category, amount, desc)
                total_expense_count += 1
                print(f"  지출[{category}]: {desc} = {amount:,}원")

        wb.close()

    print("\n" + "=" * 60)
    print(f"임포트 완료!")
    print(f"  교인: {len(member_map)}명")
    print(f"  수입: {total_income_count}건")
    print(f"  지출: {total_expense_count}건")
    print("=" * 60)


if __name__ == "__main__":
    # 기존 데이터 초기화
    dm = DataManager()

    # 기존 데이터 파일 삭제 후 재생성
    import json
    for f in [dm.members_file, dm.income_file, dm.expense_file]:
        with open(f, "w", encoding="utf-8") as fp:
            json.dump([], fp)
    print("기존 데이터 초기화 완료\n")

    import_all(dm, os.path.dirname(os.path.abspath(__file__)))
