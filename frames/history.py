"""내역 조회 화면 - 기간/항목별 수입·지출 필터링"""

import tkinter as tk
from tkinter import ttk
from datetime import date
from data_manager import DataManager


class HistoryFrame(ttk.Frame):
    def __init__(self, parent, dm: DataManager):
        super().__init__(parent)
        self.dm = dm
        self._build_ui()

    def _build_ui(self):
        ttk.Label(self, text="내역 조회", font=("맑은 고딕", 18, "bold")).pack(
            anchor="w", padx=20, pady=(20, 10)
        )

        # 필터 영역
        filter_frame = ttk.LabelFrame(self, text="조회 조건")
        filter_frame.pack(fill="x", padx=20, pady=5)

        # 기간 시작
        ttk.Label(filter_frame, text="시작일:").grid(row=0, column=0, padx=5, pady=8, sticky="e")
        start_frame = ttk.Frame(filter_frame)
        start_frame.grid(row=0, column=1, padx=5, pady=8, sticky="w")
        today = date.today()
        first = date(today.year, today.month, 1)
        self.start_year = tk.StringVar(value=str(first.year))
        self.start_month = tk.StringVar(value=str(first.month))
        self.start_day = tk.StringVar(value=str(first.day))
        ttk.Combobox(start_frame, textvariable=self.start_year, values=[str(y) for y in range(2020, 2035)],
                     width=6, state="readonly").pack(side="left")
        ttk.Label(start_frame, text="-").pack(side="left")
        ttk.Combobox(start_frame, textvariable=self.start_month, values=[str(m) for m in range(1, 13)],
                     width=4, state="readonly").pack(side="left")
        ttk.Label(start_frame, text="-").pack(side="left")
        ttk.Combobox(start_frame, textvariable=self.start_day, values=[str(d) for d in range(1, 32)],
                     width=4, state="readonly").pack(side="left")

        # 기간 종료
        ttk.Label(filter_frame, text="종료일:").grid(row=0, column=2, padx=5, pady=8, sticky="e")
        end_frame = ttk.Frame(filter_frame)
        end_frame.grid(row=0, column=3, padx=5, pady=8, sticky="w")
        self.end_year = tk.StringVar(value=str(today.year))
        self.end_month = tk.StringVar(value=str(today.month))
        self.end_day = tk.StringVar(value=str(today.day))
        ttk.Combobox(end_frame, textvariable=self.end_year, values=[str(y) for y in range(2020, 2035)],
                     width=6, state="readonly").pack(side="left")
        ttk.Label(end_frame, text="-").pack(side="left")
        ttk.Combobox(end_frame, textvariable=self.end_month, values=[str(m) for m in range(1, 13)],
                     width=4, state="readonly").pack(side="left")
        ttk.Label(end_frame, text="-").pack(side="left")
        ttk.Combobox(end_frame, textvariable=self.end_day, values=[str(d) for d in range(1, 32)],
                     width=4, state="readonly").pack(side="left")

        # 유형 및 항목
        ttk.Label(filter_frame, text="유형:").grid(row=1, column=0, padx=5, pady=8, sticky="e")
        self.type_var = tk.StringVar(value="전체")
        type_combo = ttk.Combobox(filter_frame, textvariable=self.type_var,
                                  values=["전체", "수입", "지출"], width=10, state="readonly")
        type_combo.grid(row=1, column=1, padx=5, pady=8, sticky="w")
        type_combo.bind("<<ComboboxSelected>>", self._on_type_change)

        ttk.Label(filter_frame, text="항목:").grid(row=1, column=2, padx=5, pady=8, sticky="e")
        self.cat_var = tk.StringVar(value="전체")
        self.cat_combo = ttk.Combobox(filter_frame, textvariable=self.cat_var, width=15, state="readonly")
        self.cat_combo.grid(row=1, column=3, padx=5, pady=8, sticky="w")
        self._update_category_list()

        ttk.Button(filter_frame, text="조회", command=self._search).grid(
            row=1, column=4, padx=15, pady=8
        )

        # 결과 영역
        result_frame = ttk.Frame(self)
        result_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # 수입 테이블
        self.income_label = ttk.Label(result_frame, text="수입 내역", font=("맑은 고딕", 11, "bold"))
        self.income_label.pack(anchor="w", pady=(5, 2))

        inc_cols = ("date", "name", "category", "amount", "memo")
        self.income_tree = ttk.Treeview(result_frame, columns=inc_cols, show="headings", height=6)
        self.income_tree.heading("date", text="날짜")
        self.income_tree.heading("name", text="교인명")
        self.income_tree.heading("category", text="항목")
        self.income_tree.heading("amount", text="금액")
        self.income_tree.heading("memo", text="메모")
        self.income_tree.column("date", width=85)
        self.income_tree.column("name", width=70)
        self.income_tree.column("category", width=70)
        self.income_tree.column("amount", width=90, anchor="e")
        self.income_tree.column("memo", width=150)
        self.income_tree.pack(fill="both", expand=True, pady=(0, 5))

        # 수입 합계
        self.income_total_label = ttk.Label(result_frame, text="수입 합계: 0원",
                                            font=("맑은 고딕", 10, "bold"))
        self.income_total_label.pack(anchor="e", padx=10)

        ttk.Separator(result_frame, orient="horizontal").pack(fill="x", pady=5)

        # 지출 테이블
        self.expense_label = ttk.Label(result_frame, text="지출 내역", font=("맑은 고딕", 11, "bold"))
        self.expense_label.pack(anchor="w", pady=(5, 2))

        exp_cols = ("date", "category", "description", "amount", "memo")
        self.expense_tree = ttk.Treeview(result_frame, columns=exp_cols, show="headings", height=6)
        self.expense_tree.heading("date", text="날짜")
        self.expense_tree.heading("category", text="항목")
        self.expense_tree.heading("description", text="적요")
        self.expense_tree.heading("amount", text="금액")
        self.expense_tree.heading("memo", text="메모")
        self.expense_tree.column("date", width=85)
        self.expense_tree.column("category", width=70)
        self.expense_tree.column("description", width=120)
        self.expense_tree.column("amount", width=90, anchor="e")
        self.expense_tree.column("memo", width=150)
        self.expense_tree.pack(fill="both", expand=True, pady=(0, 5))

        # 지출 합계
        self.expense_total_label = ttk.Label(result_frame, text="지출 합계: 0원",
                                             font=("맑은 고딕", 10, "bold"))
        self.expense_total_label.pack(anchor="e", padx=10)

    def _on_type_change(self, event=None):
        self._update_category_list()

    def _update_category_list(self):
        t = self.type_var.get()
        if t == "수입":
            cats = ["전체"] + DataManager.INCOME_CATEGORIES
        elif t == "지출":
            cats = ["전체"] + DataManager.EXPENSE_CATEGORIES
        else:
            cats = ["전체"]
        self.cat_combo["values"] = cats
        self.cat_var.set("전체")

    def _get_date(self, y_var, m_var, d_var):
        try:
            y = int(y_var.get())
            m = int(m_var.get())
            d = int(d_var.get())
            return f"{y:04d}-{m:02d}-{d:02d}"
        except (ValueError, TypeError):
            return None

    def _search(self):
        start = self._get_date(self.start_year, self.start_month, self.start_day)
        end = self._get_date(self.end_year, self.end_month, self.end_day)
        if not start or not end:
            return

        t = self.type_var.get()
        cat = self.cat_var.get()
        cat_filter = None if cat == "전체" else cat

        # 수입
        self.income_tree.delete(*self.income_tree.get_children())
        if t in ("전체", "수입"):
            incomes = self.dm.get_incomes(start_date=start, end_date=end, category=cat_filter)
            total = 0
            for item in incomes:
                self.income_tree.insert("", "end", values=(
                    item["date"],
                    item.get("member_name") or "무기명",
                    item["category"],
                    f"{item['amount']:,}",
                    item.get("memo", ""),
                ))
                total += item["amount"]
            self.income_total_label.config(text=f"수입 합계: {total:,}원")
        else:
            self.income_total_label.config(text="수입 합계: -")

        # 지출
        self.expense_tree.delete(*self.expense_tree.get_children())
        if t in ("전체", "지출"):
            expenses = self.dm.get_expenses(start_date=start, end_date=end, category=cat_filter)
            total = 0
            for item in expenses:
                self.expense_tree.insert("", "end", values=(
                    item["date"],
                    item["category"],
                    item.get("description", ""),
                    f"{item['amount']:,}",
                    item.get("memo", ""),
                ))
                total += item["amount"]
            self.expense_total_label.config(text=f"지출 합계: {total:,}원")
        else:
            self.expense_total_label.config(text="지출 합계: -")

    def refresh(self):
        self._search()
