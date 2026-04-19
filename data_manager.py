"""
ChurchBook 데이터 관리 모듈
교인, 수입, 지출, 설정 데이터의 CRUD 작업을 처리한다.
"""

import json
import os
from datetime import datetime, date, timedelta


class DataManager:
    INCOME_CATEGORIES = ["십일조", "주일헌금", "감사헌금", "건축헌금", "선교헌금", "기타수입"]
    EXPENSE_CATEGORIES = ["사례비", "은행이자", "행정비", "기타"]

    def __init__(self, base_path=None):
        if base_path is None:
            base_path = os.path.dirname(os.path.abspath(__file__))
        self.base_path = base_path
        self.data_dir = os.path.join(base_path, "data")
        self.reports_dir = os.path.join(base_path, "reports")
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)

        self.members_file = os.path.join(self.data_dir, "members.json")
        self.income_file = os.path.join(self.data_dir, "income.json")
        self.expense_file = os.path.join(self.data_dir, "expense.json")
        self.settings_file = os.path.join(self.data_dir, "settings.json")

        self._init_files()

    def _init_files(self):
        defaults = {
            self.members_file: [],
            self.income_file: [],
            self.expense_file: [],
            self.settings_file: {
                "church_name": "○○교회",
                "pastor_name": "",
                "treasurer_name": "",
                "carry_over": 0,
                "carry_over_date": "2026-01-01",
            },
        }
        for filepath, default in defaults.items():
            if not os.path.exists(filepath):
                self._save(filepath, default)

    def _load(self, filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self, filepath, data):
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _next_id(self, prefix, items):
        nums = []
        for item in items:
            id_str = item.get("id", "")
            if id_str.startswith(prefix):
                try:
                    nums.append(int(id_str[len(prefix):]))
                except ValueError:
                    pass
        next_num = max(nums, default=0) + 1
        return f"{prefix}{next_num:04d}"

    # ─── 교인 관리 ──────────────────────────────────────────

    def add_member(self, name, phone=""):
        members = self._load(self.members_file)
        member = {
            "id": self._next_id("M", members),
            "name": name,
            "phone": phone,
            "registered_date": date.today().isoformat(),
            "active": True,
        }
        members.append(member)
        self._save(self.members_file, members)
        return member

    def update_member(self, member_id, **kwargs):
        members = self._load(self.members_file)
        for m in members:
            if m["id"] == member_id:
                m.update(kwargs)
                self._save(self.members_file, members)
                return m
        return None

    def delete_member(self, member_id):
        members = self._load(self.members_file)
        members = [m for m in members if m["id"] != member_id]
        self._save(self.members_file, members)

    def get_member(self, member_id):
        members = self._load(self.members_file)
        for m in members:
            if m["id"] == member_id:
                return m
        return None

    def get_members(self, active_only=True):
        members = self._load(self.members_file)
        if active_only:
            members = [m for m in members if m.get("active", True)]
        return sorted(members, key=lambda x: x["name"])

    def search_members(self, query):
        members = self.get_members(active_only=True)
        query = query.strip().lower()
        return [m for m in members if query in m["name"].lower()]

    # ─── 수입 관리 ──────────────────────────────────────────

    def add_income(self, date_str, category, amount, member_id=None, member_name=None, memo=""):
        incomes = self._load(self.income_file)
        income = {
            "id": self._next_id("I", incomes),
            "date": date_str,
            "category": category,
            "amount": int(amount),
            "member_id": member_id,
            "member_name": member_name or "",
            "memo": memo,
            "created_at": datetime.now().isoformat(),
        }
        incomes.append(income)
        self._save(self.income_file, incomes)
        return income

    def update_income(self, income_id, **kwargs):
        incomes = self._load(self.income_file)
        for item in incomes:
            if item["id"] == income_id:
                if "amount" in kwargs:
                    kwargs["amount"] = int(kwargs["amount"])
                item.update(kwargs)
                self._save(self.income_file, incomes)
                return item
        return None

    def delete_income(self, income_id):
        incomes = self._load(self.income_file)
        incomes = [i for i in incomes if i["id"] != income_id]
        self._save(self.income_file, incomes)

    def get_incomes(self, start_date=None, end_date=None, member_id=None, category=None):
        incomes = self._load(self.income_file)
        result = []
        for item in incomes:
            if start_date and item["date"] < start_date:
                continue
            if end_date and item["date"] > end_date:
                continue
            if member_id and item.get("member_id") != member_id:
                continue
            if category and item["category"] != category:
                continue
            result.append(item)
        return sorted(result, key=lambda x: (x["date"], x["id"]))

    def get_income_summary(self, start_date, end_date):
        incomes = self.get_incomes(start_date=start_date, end_date=end_date)
        summary = {}
        for cat in self.INCOME_CATEGORIES:
            summary[cat] = 0
        for item in incomes:
            cat = item["category"]
            summary[cat] = summary.get(cat, 0) + item["amount"]
        summary["합계"] = sum(summary.values())
        return summary

    # ─── 지출 관리 ──────────────────────────────────────────

    def add_expense(self, date_str, category, amount, description="", memo=""):
        expenses = self._load(self.expense_file)
        expense = {
            "id": self._next_id("E", expenses),
            "date": date_str,
            "category": category,
            "amount": int(amount),
            "description": description,
            "memo": memo,
            "created_at": datetime.now().isoformat(),
        }
        expenses.append(expense)
        self._save(self.expense_file, expenses)
        return expense

    def update_expense(self, expense_id, **kwargs):
        expenses = self._load(self.expense_file)
        for item in expenses:
            if item["id"] == expense_id:
                if "amount" in kwargs:
                    kwargs["amount"] = int(kwargs["amount"])
                item.update(kwargs)
                self._save(self.expense_file, expenses)
                return item
        return None

    def delete_expense(self, expense_id):
        expenses = self._load(self.expense_file)
        expenses = [e for e in expenses if e["id"] != expense_id]
        self._save(self.expense_file, expenses)

    def get_expenses(self, start_date=None, end_date=None, category=None):
        expenses = self._load(self.expense_file)
        result = []
        for item in expenses:
            if start_date and item["date"] < start_date:
                continue
            if end_date and item["date"] > end_date:
                continue
            if category and item["category"] != category:
                continue
            result.append(item)
        return sorted(result, key=lambda x: (x["date"], x["id"]))

    def get_expense_summary(self, start_date, end_date):
        expenses = self.get_expenses(start_date=start_date, end_date=end_date)
        summary = {}
        for cat in self.EXPENSE_CATEGORIES:
            summary[cat] = 0
        for item in expenses:
            cat = item["category"]
            summary[cat] = summary.get(cat, 0) + item["amount"]
        summary["합계"] = sum(summary.values())
        return summary

    # ─── 설정 ───────────────────────────────────────────────

    def get_settings(self):
        return self._load(self.settings_file)

    def save_settings(self, **kwargs):
        settings = self.get_settings()
        settings.update(kwargs)
        self._save(self.settings_file, settings)
        return settings

    # ─── 전기이월 계산 ──────────────────────────────────────

    def get_carry_over(self, as_of_date=None):
        """전기이월 잔액을 계산한다.
        설정의 carry_over(초기값)에 carry_over_date 이전의 모든 수입-지출을 합산한다.
        as_of_date가 주어지면 해당 날짜 이전까지의 누적 잔액을 반환한다.
        """
        settings = self.get_settings()
        base_carry = settings.get("carry_over", 0)
        carry_date = settings.get("carry_over_date", "2026-01-01")

        if as_of_date is None:
            as_of_date = carry_date

        # carry_over_date부터 as_of_date 전일까지의 수입/지출 합산
        incomes = self.get_incomes(start_date=carry_date, end_date=as_of_date)
        expenses = self.get_expenses(start_date=carry_date, end_date=as_of_date)

        total_income = sum(i["amount"] for i in incomes)
        total_expense = sum(e["amount"] for e in expenses)

        return base_carry + total_income - total_expense

    def get_balance_for_period(self, start_date, end_date):
        """특정 기간의 결산 정보를 반환한다."""
        # 전기이월: start_date 전날까지의 누적 잔액
        prev_day = (datetime.strptime(start_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
        carry_over = self.get_carry_over(prev_day)

        income_summary = self.get_income_summary(start_date, end_date)
        expense_summary = self.get_expense_summary(start_date, end_date)

        total_income = income_summary.get("합계", 0)
        total_expense = expense_summary.get("합계", 0)
        balance = carry_over + total_income - total_expense

        return {
            "carry_over": carry_over,
            "income_summary": income_summary,
            "expense_summary": expense_summary,
            "total_income": total_income,
            "total_expense": total_expense,
            "balance": balance,
        }

    # ─── 유틸리티 ───────────────────────────────────────────

    @staticmethod
    def get_week_range(target_date):
        """주어진 날짜가 포함된 주의 시작일(월)과 종료일(일)을 반환한다."""
        if isinstance(target_date, str):
            target_date = datetime.strptime(target_date, "%Y-%m-%d").date()
        weekday = target_date.weekday()  # 0=월 6=일
        start = target_date - timedelta(days=weekday)
        end = start + timedelta(days=6)
        return start.isoformat(), end.isoformat()

    @staticmethod
    def get_month_range(year, month):
        """특정 연월의 시작일과 종료일을 반환한다."""
        start = date(year, month, 1)
        if month == 12:
            end = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            end = date(year, month + 1, 1) - timedelta(days=1)
        return start.isoformat(), end.isoformat()

    @staticmethod
    def get_year_range(year):
        """특정 연도의 시작일과 종료일을 반환한다."""
        return f"{year}-01-01", f"{year}-12-31"

    @staticmethod
    def format_currency(amount):
        """금액을 한국 원화 형식으로 포맷한다."""
        return f"{int(amount):,}원"
