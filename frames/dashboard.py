"""대시보드 화면 - 요약 정보 및 최근 내역 표시"""

import tkinter as tk
from tkinter import ttk
from datetime import date, datetime
from data_manager import DataManager


class DashboardFrame(ttk.Frame):
    def __init__(self, parent, dm: DataManager):
        super().__init__(parent)
        self.dm = dm
        self._build_ui()

    def _build_ui(self):
        # 제목
        ttk.Label(self, text="대시보드", font=("맑은 고딕", 18, "bold")).pack(
            anchor="w", padx=20, pady=(20, 10)
        )

        # 요약 카드 영역
        cards_frame = ttk.Frame(self)
        cards_frame.pack(fill="x", padx=20, pady=10)
        cards_frame.columnconfigure((0, 1, 2, 3), weight=1)

        self.card_labels = {}
        card_defs = [
            ("이번 달 수입", "month_income", "#27AE60"),
            ("이번 달 지출", "month_expense", "#E74C3C"),
            ("이번 달 잔액", "month_balance", "#2980B9"),
            ("전체 잔액", "total_balance", "#8E44AD"),
        ]
        for col, (title, key, color) in enumerate(card_defs):
            card = ttk.LabelFrame(cards_frame, text=title)
            card.grid(row=0, column=col, padx=8, pady=5, sticky="nsew")
            lbl = ttk.Label(card, text="0원", font=("맑은 고딕", 16, "bold"))
            lbl.pack(padx=15, pady=(10, 15))
            self.card_labels[key] = lbl

        # 최근 수입/지출 내역 영역
        lists_frame = ttk.Frame(self)
        lists_frame.pack(fill="both", expand=True, padx=20, pady=10)
        lists_frame.columnconfigure((0, 1), weight=1)
        lists_frame.rowconfigure(0, weight=1)

        # 최근 수입
        inc_frame = ttk.LabelFrame(lists_frame, text="최근 수입 내역")
        inc_frame.grid(row=0, column=0, padx=(0, 5), pady=5, sticky="nsew")

        self.income_tree = ttk.Treeview(
            inc_frame, columns=("date", "name", "category", "amount"),
            show="headings", height=8
        )
        self.income_tree.heading("date", text="날짜")
        self.income_tree.heading("name", text="교인명")
        self.income_tree.heading("category", text="항목")
        self.income_tree.heading("amount", text="금액")
        self.income_tree.column("date", width=80)
        self.income_tree.column("name", width=60)
        self.income_tree.column("category", width=60)
        self.income_tree.column("amount", width=80, anchor="e")
        self.income_tree.pack(fill="both", expand=True, padx=5, pady=5)

        # 최근 지출
        exp_frame = ttk.LabelFrame(lists_frame, text="최근 지출 내역")
        exp_frame.grid(row=0, column=1, padx=(5, 0), pady=5, sticky="nsew")

        self.expense_tree = ttk.Treeview(
            exp_frame, columns=("date", "category", "desc", "amount"),
            show="headings", height=8
        )
        self.expense_tree.heading("date", text="날짜")
        self.expense_tree.heading("category", text="항목")
        self.expense_tree.heading("desc", text="적요")
        self.expense_tree.heading("amount", text="금액")
        self.expense_tree.column("date", width=80)
        self.expense_tree.column("category", width=60)
        self.expense_tree.column("desc", width=80)
        self.expense_tree.column("amount", width=80, anchor="e")
        self.expense_tree.pack(fill="both", expand=True, padx=5, pady=5)

    def refresh(self):
        """데이터를 다시 로드하여 화면을 갱신한다."""
        today = date.today()
        start, end = self.dm.get_month_range(today.year, today.month)

        # 월간 요약
        income_sum = self.dm.get_income_summary(start, end)
        expense_sum = self.dm.get_expense_summary(start, end)
        month_income = income_sum.get("합계", 0)
        month_expense = expense_sum.get("합계", 0)
        month_balance = month_income - month_expense

        # 전체 잔액 (오늘 기준)
        total_balance = self.dm.get_carry_over(today.isoformat())

        self.card_labels["month_income"].config(text=f"{month_income:,}원")
        self.card_labels["month_expense"].config(text=f"{month_expense:,}원")
        self.card_labels["month_balance"].config(text=f"{month_balance:,}원")
        self.card_labels["total_balance"].config(text=f"{total_balance:,}원")

        # 최근 수입 (최근 10건)
        self.income_tree.delete(*self.income_tree.get_children())
        incomes = self.dm.get_incomes()
        for item in reversed(incomes[-10:]):
            self.income_tree.insert("", "end", values=(
                item["date"],
                item.get("member_name") or "무기명",
                item["category"],
                f"{item['amount']:,}",
            ))

        # 최근 지출 (최근 10건)
        self.expense_tree.delete(*self.expense_tree.get_children())
        expenses = self.dm.get_expenses()
        for item in reversed(expenses[-10:]):
            self.expense_tree.insert("", "end", values=(
                item["date"],
                item["category"],
                item.get("description", ""),
                f"{item['amount']:,}",
            ))
