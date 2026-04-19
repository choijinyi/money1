"""수입 입력 화면 - 항목별 일괄 입력"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from data_manager import DataManager


class IncomeFrame(ttk.Frame):
    def __init__(self, parent, dm: DataManager):
        super().__init__(parent)
        self.dm = dm
        self._input_rows = []
        self._editing_id = None
        self._build_ui()

    def _build_ui(self):
        ttk.Label(self, text="수입 입력", font=("맑은 고딕", 18, "bold")).pack(
            anchor="w", padx=20, pady=(20, 10)
        )

        # ── 상단: 날짜 + 항목 선택 ──
        top_form = ttk.LabelFrame(self, text="헌금 정보")
        top_form.pack(fill="x", padx=20, pady=5)

        top_inner = ttk.Frame(top_form)
        top_inner.pack(fill="x", padx=10, pady=8)

        # 날짜
        ttk.Label(top_inner, text="날짜:").pack(side="left", padx=(0, 5))
        today = date.today()
        self.year_var = tk.StringVar(value=str(today.year))
        self.month_var = tk.StringVar(value=str(today.month))
        self.day_var = tk.StringVar(value=str(today.day))
        ttk.Combobox(top_inner, textvariable=self.year_var,
                     values=[str(y) for y in range(2020, 2035)], width=6, state="readonly").pack(side="left")
        ttk.Label(top_inner, text="년").pack(side="left", padx=(2, 5))
        ttk.Combobox(top_inner, textvariable=self.month_var,
                     values=[str(m) for m in range(1, 13)], width=4, state="readonly").pack(side="left")
        ttk.Label(top_inner, text="월").pack(side="left", padx=(2, 5))
        ttk.Combobox(top_inner, textvariable=self.day_var,
                     values=[str(d) for d in range(1, 32)], width=4, state="readonly").pack(side="left")
        ttk.Label(top_inner, text="일").pack(side="left", padx=(2, 15))

        # 항목
        ttk.Label(top_inner, text="항목:").pack(side="left", padx=(0, 5))
        self.category_var = tk.StringVar()
        cat_combo = ttk.Combobox(top_inner, textvariable=self.category_var,
                                 values=DataManager.INCOME_CATEGORIES, width=12, state="readonly")
        cat_combo.pack(side="left")
        cat_combo.current(0)

        # ── 중간: 일괄 입력 행 영역 ──
        rows_frame = ttk.LabelFrame(self, text="입력 목록 (교인별 금액 입력)")
        rows_frame.pack(fill="x", padx=20, pady=5)

        # 헤더
        header = ttk.Frame(rows_frame)
        header.pack(fill="x", padx=5, pady=(5, 0))
        ttk.Label(header, text="교인명", width=20, anchor="center",
                  font=("맑은 고딕", 9, "bold")).pack(side="left", padx=(25, 5))
        ttk.Label(header, text="금액", width=12, anchor="center",
                  font=("맑은 고딕", 9, "bold")).pack(side="left", padx=5)
        ttk.Label(header, text="메모", width=15, anchor="center",
                  font=("맑은 고딕", 9, "bold")).pack(side="left", padx=5)
        ttk.Label(header, text="무기명", width=6, anchor="center",
                  font=("맑은 고딕", 9, "bold")).pack(side="left", padx=5)

        # 스크롤 가능한 입력 행 컨테이너
        self._rows_canvas = tk.Canvas(rows_frame, height=180, highlightthickness=0)
        rows_scrollbar = ttk.Scrollbar(rows_frame, orient="vertical", command=self._rows_canvas.yview)
        self._rows_inner = ttk.Frame(self._rows_canvas)

        self._rows_inner.bind("<Configure>",
                              lambda e: self._rows_canvas.configure(scrollregion=self._rows_canvas.bbox("all")))
        self._rows_canvas.create_window((0, 0), window=self._rows_inner, anchor="nw")
        self._rows_canvas.configure(yscrollcommand=rows_scrollbar.set)

        self._rows_canvas.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        rows_scrollbar.pack(side="right", fill="y", padx=(0, 5), pady=5)

        # 마우스 휠 스크롤
        self._rows_canvas.bind("<MouseWheel>",
                               lambda e: self._rows_canvas.yview_scroll(-1 * (e.delta // 120), "units"))

        # 행 추가 버튼 + 일괄 저장 버튼
        btn_frame = ttk.Frame(rows_frame)
        btn_frame.pack(fill="x", padx=5, pady=(0, 8))
        ttk.Button(btn_frame, text="+ 행 추가", command=self._add_row).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="일괄 저장", command=self._save_all,
                   style="Accent.TButton").pack(side="right", padx=10)
        ttk.Button(btn_frame, text="초기화", command=self._clear_rows).pack(side="right", padx=5)

        # 초기 빈 행 5개
        for _ in range(5):
            self._add_row()

        # ── 하단: 기존 수입 내역 + 수정/삭제 ──
        list_frame = ttk.LabelFrame(self, text="수입 내역 (최근)")
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)

        btn_row = ttk.Frame(list_frame)
        btn_row.pack(fill="x", padx=5, pady=5)
        ttk.Button(btn_row, text="수정", command=self._edit_selected).pack(side="left", padx=5)
        ttk.Button(btn_row, text="삭제", command=self._delete_selected).pack(side="left", padx=5)

        cols = ("id", "date", "name", "category", "amount", "memo")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=8)
        self.tree.heading("id", text="ID")
        self.tree.heading("date", text="날짜")
        self.tree.heading("name", text="교인명")
        self.tree.heading("category", text="항목")
        self.tree.heading("amount", text="금액")
        self.tree.heading("memo", text="메모")
        self.tree.column("id", width=70)
        self.tree.column("date", width=85)
        self.tree.column("name", width=70)
        self.tree.column("category", width=70)
        self.tree.column("amount", width=90, anchor="e")
        self.tree.column("memo", width=120)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(5, 0), pady=5)
        scrollbar.pack(side="right", fill="y", padx=(0, 5), pady=5)

    # ── 행 관리 ──────────────────────────────────────────

    def _add_row(self):
        """입력 행 하나를 추가한다."""
        row_frame = ttk.Frame(self._rows_inner)
        row_frame.pack(fill="x", pady=1)

        row_num = len(self._input_rows) + 1
        ttk.Label(row_frame, text=f"{row_num}", width=3, anchor="center").pack(side="left")

        # 교인 콤보
        member_var = tk.StringVar()
        member_combo = ttk.Combobox(row_frame, textvariable=member_var, width=18)
        member_combo.pack(side="left", padx=2)
        member_combo.bind("<KeyRelease>", lambda e, c=member_combo, v=member_var: self._on_row_member_search(c, v))

        # 금액
        amount_var = tk.StringVar()
        amount_entry = ttk.Entry(row_frame, textvariable=amount_var, width=12)
        amount_entry.pack(side="left", padx=2)

        # 메모
        memo_var = tk.StringVar()
        ttk.Entry(row_frame, textvariable=memo_var, width=15).pack(side="left", padx=2)

        # 무기명 체크
        anon_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(row_frame, variable=anon_var,
                        command=lambda cv=member_combo, av=anon_var, mv=member_var: self._toggle_row_anon(cv, av, mv)
                        ).pack(side="left", padx=(10, 2))

        # 삭제 버튼
        del_btn = ttk.Button(row_frame, text="X", width=3,
                             command=lambda: self._remove_row(row_data))
        del_btn.pack(side="left", padx=2)

        row_data = {
            "frame": row_frame,
            "member_var": member_var,
            "member_combo": member_combo,
            "amount_var": amount_var,
            "memo_var": memo_var,
            "anon_var": anon_var,
        }
        self._input_rows.append(row_data)

    def _remove_row(self, row_data):
        """입력 행 하나를 삭제한다."""
        if len(self._input_rows) <= 1:
            return
        row_data["frame"].destroy()
        self._input_rows.remove(row_data)
        self._renumber_rows()

    def _renumber_rows(self):
        """행 번호를 다시 매긴다."""
        for i, row in enumerate(self._input_rows):
            children = row["frame"].winfo_children()
            if children:
                children[0].config(text=f"{i + 1}")

    def _toggle_row_anon(self, combo, anon_var, member_var):
        if anon_var.get():
            combo.config(state="disabled")
            member_var.set("")
        else:
            combo.config(state="normal")

    def _on_row_member_search(self, combo, var):
        query = var.get()
        if len(query) >= 1:
            results = self.dm.search_members(query)
            names = [f"{m['name']} ({m['id']})" for m in results]
        else:
            members = self.dm.get_members()
            names = [f"{m['name']} ({m['id']})" for m in members]
        combo["values"] = names

    def _clear_rows(self):
        """모든 입력 행을 초기화한다."""
        for row in self._input_rows:
            row["frame"].destroy()
        self._input_rows.clear()
        for _ in range(5):
            self._add_row()

    # ── 날짜 / 교인 파싱 ─────────────────────────────────

    def _get_date_str(self):
        try:
            y = int(self.year_var.get())
            m = int(self.month_var.get())
            d = int(self.day_var.get())
            return f"{y:04d}-{m:02d}-{d:02d}"
        except (ValueError, TypeError):
            return None

    def _parse_member_value(self, val):
        """교인 콤보값에서 ID와 이름을 추출한다."""
        val = val.strip()
        if not val:
            return None, None
        if "(" in val and val.endswith(")"):
            name = val[:val.rfind("(")].strip()
            mid = val[val.rfind("(") + 1:val.rfind(")")]
            return mid, name
        results = self.dm.search_members(val)
        if results:
            return results[0]["id"], results[0]["name"]
        return None, val

    # ── 일괄 저장 ────────────────────────────────────────

    def _save_all(self):
        date_str = self._get_date_str()
        if not date_str:
            messagebox.showerror("오류", "올바른 날짜를 입력해 주세요.")
            return

        category = self.category_var.get()
        if not category:
            messagebox.showerror("오류", "항목을 선택해 주세요.")
            return

        # 입력된 행 수집
        entries = []
        for i, row in enumerate(self._input_rows):
            amount_str = row["amount_var"].get().replace(",", "").replace(" ", "")
            if not amount_str:
                continue
            try:
                amount = int(amount_str)
                if amount <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("오류", f"{i + 1}번 행: 올바른 금액을 입력해 주세요.")
                return

            is_anon = row["anon_var"].get()
            if is_anon:
                member_id, member_name = None, None
            else:
                member_id, member_name = self._parse_member_value(row["member_var"].get())

            memo = row["memo_var"].get().strip()
            entries.append((member_id, member_name, amount, memo))

        if not entries:
            messagebox.showwarning("알림", "입력된 내역이 없습니다.")
            return

        # 저장
        for member_id, member_name, amount, memo in entries:
            self.dm.add_income(date_str, category, amount, member_id, member_name, memo)

        messagebox.showinfo("완료", f"{len(entries)}건의 수입 내역이 저장되었습니다.")
        self._clear_rows()
        self.refresh()

    # ── 기존 내역 수정/삭제 ──────────────────────────────

    def _edit_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("알림", "수정할 항목을 선택해 주세요.")
            return
        values = self.tree.item(sel[0])["values"]
        income_id = values[0]

        incomes = self.dm.get_incomes()
        item = None
        for i in incomes:
            if i["id"] == income_id:
                item = i
                break
        if not item:
            return

        # 수정 다이얼로그
        self._open_edit_dialog(item)

    def _open_edit_dialog(self, item):
        """개별 수정용 팝업 다이얼로그를 연다."""
        dlg = tk.Toplevel(self)
        dlg.title("수입 내역 수정")
        dlg.geometry("400x300")
        dlg.resizable(False, False)
        dlg.grab_set()

        row = 0
        # 날짜
        ttk.Label(dlg, text="날짜:").grid(row=row, column=0, padx=10, pady=8, sticky="e")
        date_frame = ttk.Frame(dlg)
        date_frame.grid(row=row, column=1, padx=10, pady=8, sticky="w")
        parts = item["date"].split("-")
        e_year = tk.StringVar(value=parts[0])
        e_month = tk.StringVar(value=str(int(parts[1])))
        e_day = tk.StringVar(value=str(int(parts[2])))
        ttk.Combobox(date_frame, textvariable=e_year, values=[str(y) for y in range(2020, 2035)],
                     width=6, state="readonly").pack(side="left")
        ttk.Label(date_frame, text="년").pack(side="left", padx=(2, 5))
        ttk.Combobox(date_frame, textvariable=e_month, values=[str(m) for m in range(1, 13)],
                     width=4, state="readonly").pack(side="left")
        ttk.Label(date_frame, text="월").pack(side="left", padx=(2, 5))
        ttk.Combobox(date_frame, textvariable=e_day, values=[str(d) for d in range(1, 32)],
                     width=4, state="readonly").pack(side="left")
        ttk.Label(date_frame, text="일").pack(side="left", padx=(2, 0))

        row += 1
        # 교인
        ttk.Label(dlg, text="교인:").grid(row=row, column=0, padx=10, pady=8, sticky="e")
        e_member = tk.StringVar()
        e_member_combo = ttk.Combobox(dlg, textvariable=e_member, width=25)
        e_member_combo.grid(row=row, column=1, padx=10, pady=8, sticky="w")
        members = self.dm.get_members()
        e_member_combo["values"] = [f"{m['name']} ({m['id']})" for m in members]
        if item.get("member_id"):
            e_member.set(f"{item.get('member_name', '')} ({item['member_id']})")
        e_member_combo.bind("<KeyRelease>",
                            lambda e: self._on_row_member_search(e_member_combo, e_member))

        row += 1
        # 항목
        ttk.Label(dlg, text="항목:").grid(row=row, column=0, padx=10, pady=8, sticky="e")
        e_cat = tk.StringVar(value=item["category"])
        ttk.Combobox(dlg, textvariable=e_cat, values=DataManager.INCOME_CATEGORIES,
                     width=15, state="readonly").grid(row=row, column=1, padx=10, pady=8, sticky="w")

        row += 1
        # 금액
        ttk.Label(dlg, text="금액:").grid(row=row, column=0, padx=10, pady=8, sticky="e")
        e_amount = tk.StringVar(value=str(item["amount"]))
        ttk.Entry(dlg, textvariable=e_amount, width=15).grid(row=row, column=1, padx=10, pady=8, sticky="w")

        row += 1
        # 메모
        ttk.Label(dlg, text="메모:").grid(row=row, column=0, padx=10, pady=8, sticky="e")
        e_memo = tk.StringVar(value=item.get("memo", ""))
        ttk.Entry(dlg, textvariable=e_memo, width=30).grid(row=row, column=1, padx=10, pady=8, sticky="w")

        row += 1

        def do_save():
            try:
                y = int(e_year.get())
                m = int(e_month.get())
                d = int(e_day.get())
                new_date = f"{y:04d}-{m:02d}-{d:02d}"
            except (ValueError, TypeError):
                messagebox.showerror("오류", "올바른 날짜를 입력해 주세요.", parent=dlg)
                return

            try:
                amt = int(e_amount.get().replace(",", "").replace(" ", ""))
                if amt <= 0:
                    raise ValueError
            except (ValueError, TypeError):
                messagebox.showerror("오류", "올바른 금액을 입력해 주세요.", parent=dlg)
                return

            mid, mname = self._parse_member_value(e_member.get())
            self.dm.update_income(
                item["id"],
                date=new_date, category=e_cat.get(), amount=amt,
                member_id=mid, member_name=mname or "", memo=e_memo.get().strip()
            )
            messagebox.showinfo("완료", "수입 내역이 수정되었습니다.", parent=dlg)
            dlg.destroy()
            self.refresh()

        btn_f = ttk.Frame(dlg)
        btn_f.grid(row=row, column=0, columnspan=2, pady=10)
        ttk.Button(btn_f, text="수정 저장", command=do_save).pack(side="left", padx=10)
        ttk.Button(btn_f, text="취소", command=dlg.destroy).pack(side="left", padx=10)

    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("알림", "삭제할 항목을 선택해 주세요.")
            return
        if not messagebox.askyesno("확인", "선택한 항목을 삭제하시겠습니까?"):
            return
        income_id = self.tree.item(sel[0])["values"][0]
        self.dm.delete_income(income_id)
        self.refresh()

    # ── 화면 갱신 ────────────────────────────────────────

    def refresh(self):
        # 교인 목록 갱신 (입력 행 콤보에도 반영)
        members = self.dm.get_members()
        names = [f"{m['name']} ({m['id']})" for m in members]
        for row in self._input_rows:
            row["member_combo"]["values"] = names

        # 수입 내역 갱신 (최근 50건)
        self.tree.delete(*self.tree.get_children())
        incomes = self.dm.get_incomes()
        for item in reversed(incomes[-50:]):
            self.tree.insert("", "end", values=(
                item["id"],
                item["date"],
                item.get("member_name") or "무기명",
                item["category"],
                f"{item['amount']:,}",
                item.get("memo", ""),
            ))
