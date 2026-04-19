"""교인 관리 화면"""

import tkinter as tk
from tkinter import ttk, messagebox
from data_manager import DataManager


class MembersFrame(ttk.Frame):
    def __init__(self, parent, dm: DataManager):
        super().__init__(parent)
        self.dm = dm
        self._editing_id = None
        self._build_ui()

    def _build_ui(self):
        ttk.Label(self, text="교인 관리", font=("맑은 고딕", 18, "bold")).pack(
            anchor="w", padx=20, pady=(20, 10)
        )

        top = ttk.Frame(self)
        top.pack(fill="x", padx=20, pady=5)

        # 입력 폼
        form = ttk.LabelFrame(top, text="교인 정보")
        form.pack(side="left", fill="both", expand=True, padx=(0, 10))

        ttk.Label(form, text="이름:").grid(row=0, column=0, padx=10, pady=8, sticky="e")
        self.name_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.name_var, width=20).grid(
            row=0, column=1, padx=10, pady=8, sticky="w"
        )

        ttk.Label(form, text="연락처:").grid(row=1, column=0, padx=10, pady=8, sticky="e")
        self.phone_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.phone_var, width=20).grid(
            row=1, column=1, padx=10, pady=8, sticky="w"
        )

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=10)
        self.save_btn = ttk.Button(btn_frame, text="등록", command=self._save)
        self.save_btn.pack(side="left", padx=5)
        ttk.Button(btn_frame, text="초기화", command=self._clear).pack(side="left", padx=5)
        self.cancel_btn = ttk.Button(btn_frame, text="수정 취소", command=self._cancel_edit)
        self.cancel_btn.pack(side="left", padx=5)
        self.cancel_btn.pack_forget()

        # 검색
        search_frame = ttk.LabelFrame(top, text="검색")
        search_frame.pack(side="left", fill="both")

        ttk.Label(search_frame, text="이름:").grid(row=0, column=0, padx=10, pady=8, sticky="e")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=15)
        search_entry.grid(row=0, column=1, padx=10, pady=8, sticky="w")
        search_entry.bind("<KeyRelease>", lambda e: self._load_members())
        ttk.Button(search_frame, text="검색", command=self._load_members).grid(
            row=1, column=0, columnspan=2, pady=8
        )

        # 교인 목록
        list_frame = ttk.LabelFrame(self, text="교인 목록")
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)

        btn_row = ttk.Frame(list_frame)
        btn_row.pack(fill="x", padx=5, pady=5)
        ttk.Button(btn_row, text="수정", command=self._edit_selected).pack(side="left", padx=5)
        ttk.Button(btn_row, text="삭제", command=self._delete_selected).pack(side="left", padx=5)
        ttk.Button(btn_row, text="헌금 내역", command=self._show_member_history).pack(side="left", padx=5)

        cols = ("id", "name", "phone", "registered_date")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=12)
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="이름")
        self.tree.heading("phone", text="연락처")
        self.tree.heading("registered_date", text="등록일")
        self.tree.column("id", width=70)
        self.tree.column("name", width=100)
        self.tree.column("phone", width=120)
        self.tree.column("registered_date", width=100)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(5, 0), pady=5)
        scrollbar.pack(side="right", fill="y", padx=(0, 5), pady=5)

        # 헌금 내역 (하단)
        self.history_frame = ttk.LabelFrame(self, text="개인 헌금 내역")
        self.history_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        hist_cols = ("date", "category", "amount", "memo")
        self.hist_tree = ttk.Treeview(self.history_frame, columns=hist_cols, show="headings", height=5)
        self.hist_tree.heading("date", text="날짜")
        self.hist_tree.heading("category", text="항목")
        self.hist_tree.heading("amount", text="금액")
        self.hist_tree.heading("memo", text="메모")
        self.hist_tree.column("date", width=85)
        self.hist_tree.column("category", width=80)
        self.hist_tree.column("amount", width=90, anchor="e")
        self.hist_tree.column("memo", width=150)
        self.hist_tree.pack(fill="both", expand=True, padx=5, pady=5)

        self.hist_total_label = ttk.Label(self.history_frame, text="",
                                          font=("맑은 고딕", 10, "bold"))
        self.hist_total_label.pack(anchor="e", padx=10, pady=5)

    def _save(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("오류", "이름을 입력해 주세요.")
            return
        phone = self.phone_var.get().strip()

        if self._editing_id:
            self.dm.update_member(self._editing_id, name=name, phone=phone)
            messagebox.showinfo("완료", "교인 정보가 수정되었습니다.")
            self._cancel_edit()
        else:
            self.dm.add_member(name, phone)
            messagebox.showinfo("완료", "교인이 등록되었습니다.")

        self._clear()
        self._load_members()

    def _clear(self):
        self.name_var.set("")
        self.phone_var.set("")

    def _cancel_edit(self):
        self._editing_id = None
        self.save_btn.config(text="등록")
        self.cancel_btn.pack_forget()
        self._clear()

    def _edit_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("알림", "수정할 교인을 선택해 주세요.")
            return
        values = self.tree.item(sel[0])["values"]
        member_id = values[0]
        member = self.dm.get_member(member_id)
        if not member:
            return

        self._editing_id = member_id
        self.name_var.set(member["name"])
        self.phone_var.set(member.get("phone", ""))
        self.save_btn.config(text="수정 저장")
        self.cancel_btn.pack(side="left", padx=5)

    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("알림", "삭제할 교인을 선택해 주세요.")
            return
        if not messagebox.askyesno("확인", "선택한 교인을 삭제하시겠습니까?"):
            return
        member_id = self.tree.item(sel[0])["values"][0]
        self.dm.delete_member(member_id)
        self._load_members()

    def _show_member_history(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("알림", "교인을 선택해 주세요.")
            return
        member_id = self.tree.item(sel[0])["values"][0]
        member_name = self.tree.item(sel[0])["values"][1]

        self.hist_tree.delete(*self.hist_tree.get_children())
        incomes = self.dm.get_incomes(member_id=member_id)
        total = 0
        for item in incomes:
            self.hist_tree.insert("", "end", values=(
                item["date"],
                item["category"],
                f"{item['amount']:,}",
                item.get("memo", ""),
            ))
            total += item["amount"]

        self.history_frame.config(text=f"개인 헌금 내역 - {member_name}")
        self.hist_total_label.config(text=f"총 헌금액: {total:,}원")

    def _load_members(self):
        self.tree.delete(*self.tree.get_children())
        query = self.search_var.get().strip()
        if query:
            members = self.dm.search_members(query)
        else:
            members = self.dm.get_members()
        for m in members:
            self.tree.insert("", "end", values=(
                m["id"],
                m["name"],
                m.get("phone", ""),
                m.get("registered_date", ""),
            ))

    def refresh(self):
        self._load_members()
