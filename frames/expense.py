"""지출 입력 화면"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from data_manager import DataManager


class ExpenseFrame(ttk.Frame):
    def __init__(self, parent, dm: DataManager):
        super().__init__(parent)
        self.dm = dm
        self._editing_id = None
        self._build_ui()

    def _build_ui(self):
        ttk.Label(self, text="지출 입력", font=("맑은 고딕", 18, "bold")).pack(
            anchor="w", padx=20, pady=(20, 10)
        )

        # 입력 폼
        form = ttk.LabelFrame(self, text="지출 정보 입력")
        form.pack(fill="x", padx=20, pady=5)

        row = 0
        # 날짜
        ttk.Label(form, text="날짜:").grid(row=row, column=0, padx=10, pady=8, sticky="e")
        date_frame = ttk.Frame(form)
        date_frame.grid(row=row, column=1, padx=10, pady=8, sticky="w")
        today = date.today()
        self.year_var = tk.StringVar(value=str(today.year))
        self.month_var = tk.StringVar(value=str(today.month))
        self.day_var = tk.StringVar(value=str(today.day))
        ttk.Combobox(date_frame, textvariable=self.year_var, values=[str(y) for y in range(2020, 2035)],
                     width=6, state="readonly").pack(side="left")
        ttk.Label(date_frame, text="년").pack(side="left", padx=(2, 5))
        ttk.Combobox(date_frame, textvariable=self.month_var, values=[str(m) for m in range(1, 13)],
                     width=4, state="readonly").pack(side="left")
        ttk.Label(date_frame, text="월").pack(side="left", padx=(2, 5))
        ttk.Combobox(date_frame, textvariable=self.day_var, values=[str(d) for d in range(1, 32)],
                     width=4, state="readonly").pack(side="left")
        ttk.Label(date_frame, text="일").pack(side="left", padx=(2, 0))

        row += 1
        # 항목
        ttk.Label(form, text="항목:").grid(row=row, column=0, padx=10, pady=8, sticky="e")
        self.category_var = tk.StringVar()
        cat_combo = ttk.Combobox(form, textvariable=self.category_var,
                                 values=DataManager.EXPENSE_CATEGORIES, width=20, state="readonly")
        cat_combo.grid(row=row, column=1, padx=10, pady=8, sticky="w")
        cat_combo.current(0)

        row += 1
        # 금액
        ttk.Label(form, text="금액:").grid(row=row, column=0, padx=10, pady=8, sticky="e")
        amount_frame = ttk.Frame(form)
        amount_frame.grid(row=row, column=1, padx=10, pady=8, sticky="w")
        self.amount_var = tk.StringVar()
        ttk.Entry(amount_frame, textvariable=self.amount_var, width=15).pack(side="left")
        ttk.Label(amount_frame, text="원").pack(side="left", padx=5)

        row += 1
        # 적요
        ttk.Label(form, text="적요:").grid(row=row, column=0, padx=10, pady=8, sticky="e")
        self.desc_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.desc_var, width=40).grid(
            row=row, column=1, padx=10, pady=8, sticky="w"
        )

        row += 1
        # 메모
        ttk.Label(form, text="메모:").grid(row=row, column=0, padx=10, pady=8, sticky="e")
        self.memo_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.memo_var, width=40).grid(
            row=row, column=1, padx=10, pady=8, sticky="w"
        )

        row += 1
        # 버튼
        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=15)
        self.save_btn = ttk.Button(btn_frame, text="저장", command=self._save)
        self.save_btn.pack(side="left", padx=5)
        ttk.Button(btn_frame, text="초기화", command=self._clear).pack(side="left", padx=5)
        self.cancel_btn = ttk.Button(btn_frame, text="수정 취소", command=self._cancel_edit)
        self.cancel_btn.pack(side="left", padx=5)
        self.cancel_btn.pack_forget()

        # 최근 지출 목록
        list_frame = ttk.LabelFrame(self, text="지출 내역 (최근)")
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)

        btn_row = ttk.Frame(list_frame)
        btn_row.pack(fill="x", padx=5, pady=5)
        ttk.Button(btn_row, text="수정", command=self._edit_selected).pack(side="left", padx=5)
        ttk.Button(btn_row, text="삭제", command=self._delete_selected).pack(side="left", padx=5)

        cols = ("id", "date", "category", "description", "amount", "memo")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=8)
        self.tree.heading("id", text="ID")
        self.tree.heading("date", text="날짜")
        self.tree.heading("category", text="항목")
        self.tree.heading("description", text="적요")
        self.tree.heading("amount", text="금액")
        self.tree.heading("memo", text="메모")
        self.tree.column("id", width=70)
        self.tree.column("date", width=85)
        self.tree.column("category", width=70)
        self.tree.column("description", width=120)
        self.tree.column("amount", width=90, anchor="e")
        self.tree.column("memo", width=120)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(5, 0), pady=5)
        scrollbar.pack(side="right", fill="y", padx=(0, 5), pady=5)

    def _get_date_str(self):
        try:
            y = int(self.year_var.get())
            m = int(self.month_var.get())
            d = int(self.day_var.get())
            return f"{y:04d}-{m:02d}-{d:02d}"
        except (ValueError, TypeError):
            return None

    def _save(self):
        date_str = self._get_date_str()
        if not date_str:
            messagebox.showerror("오류", "올바른 날짜를 입력해 주세요.")
            return

        category = self.category_var.get()
        if not category:
            messagebox.showerror("오류", "항목을 선택해 주세요.")
            return

        try:
            amount = int(self.amount_var.get().replace(",", "").replace(" ", ""))
            if amount <= 0:
                raise ValueError
        except (ValueError, TypeError):
            messagebox.showerror("오류", "올바른 금액을 입력해 주세요.")
            return

        description = self.desc_var.get().strip()
        memo = self.memo_var.get().strip()

        if self._editing_id:
            self.dm.update_expense(
                self._editing_id,
                date=date_str, category=category, amount=amount,
                description=description, memo=memo
            )
            messagebox.showinfo("완료", "지출 내역이 수정되었습니다.")
            self._cancel_edit()
        else:
            self.dm.add_expense(date_str, category, amount, description, memo)
            messagebox.showinfo("완료", "지출 내역이 저장되었습니다.")

        self._clear()
        self.refresh()

    def _clear(self):
        today = date.today()
        self.year_var.set(str(today.year))
        self.month_var.set(str(today.month))
        self.day_var.set(str(today.day))
        self.category_var.set(DataManager.EXPENSE_CATEGORIES[0])
        self.amount_var.set("")
        self.desc_var.set("")
        self.memo_var.set("")

    def _cancel_edit(self):
        self._editing_id = None
        self.save_btn.config(text="저장")
        self.cancel_btn.pack_forget()
        self._clear()

    def _edit_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("알림", "수정할 항목을 선택해 주세요.")
            return
        values = self.tree.item(sel[0])["values"]
        expense_id = values[0]

        expenses = self.dm.get_expenses()
        item = None
        for e in expenses:
            if e["id"] == expense_id:
                item = e
                break
        if not item:
            return

        self._editing_id = expense_id
        parts = item["date"].split("-")
        self.year_var.set(parts[0])
        self.month_var.set(str(int(parts[1])))
        self.day_var.set(str(int(parts[2])))
        self.category_var.set(item["category"])
        self.amount_var.set(str(item["amount"]))
        self.desc_var.set(item.get("description", ""))
        self.memo_var.set(item.get("memo", ""))

        self.save_btn.config(text="수정 저장")
        self.cancel_btn.pack(side="left", padx=5)

    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("알림", "삭제할 항목을 선택해 주세요.")
            return
        if not messagebox.askyesno("확인", "선택한 항목을 삭제하시겠습니까?"):
            return
        expense_id = self.tree.item(sel[0])["values"][0]
        self.dm.delete_expense(expense_id)
        self.refresh()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        expenses = self.dm.get_expenses()
        for item in reversed(expenses[-50:]):
            self.tree.insert("", "end", values=(
                item["id"],
                item["date"],
                item["category"],
                item.get("description", ""),
                f"{item['amount']:,}",
                item.get("memo", ""),
            ))
