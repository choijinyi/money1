"""보고서 생성 화면"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import subprocess
from datetime import date
from data_manager import DataManager


class ReportsFrame(ttk.Frame):
    def __init__(self, parent, dm: DataManager):
        super().__init__(parent)
        self.dm = dm
        self._build_ui()

    def _build_ui(self):
        ttk.Label(self, text="보고서 생성", font=("맑은 고딕", 18, "bold")).pack(
            anchor="w", padx=20, pady=(20, 10)
        )

        # 보고서 유형 선택
        type_frame = ttk.LabelFrame(self, text="보고서 유형")
        type_frame.pack(fill="x", padx=20, pady=5)

        self.report_type = tk.StringVar(value="weekly")
        types = [
            ("주간 보고서", "weekly"),
            ("월간 보고서", "monthly"),
            ("연간 보고서", "annual"),
            ("개인별 보고서", "member"),
        ]
        for i, (text, val) in enumerate(types):
            ttk.Radiobutton(type_frame, text=text, variable=self.report_type,
                            value=val, command=self._on_type_change).grid(
                row=0, column=i, padx=15, pady=10
            )

        # 조건 입력
        self.options_frame = ttk.LabelFrame(self, text="보고서 조건")
        self.options_frame.pack(fill="x", padx=20, pady=5)

        # 주간: 날짜 선택 (해당 주 자동 계산)
        self.weekly_frame = ttk.Frame(self.options_frame)
        ttk.Label(self.weekly_frame, text="기준 날짜:").grid(row=0, column=0, padx=10, pady=8, sticky="e")
        wk_date_frame = ttk.Frame(self.weekly_frame)
        wk_date_frame.grid(row=0, column=1, padx=10, pady=8, sticky="w")
        today = date.today()
        self.wk_year = tk.StringVar(value=str(today.year))
        self.wk_month = tk.StringVar(value=str(today.month))
        self.wk_day = tk.StringVar(value=str(today.day))
        ttk.Combobox(wk_date_frame, textvariable=self.wk_year,
                     values=[str(y) for y in range(2020, 2035)], width=6, state="readonly").pack(side="left")
        ttk.Label(wk_date_frame, text="년").pack(side="left", padx=(2, 5))
        ttk.Combobox(wk_date_frame, textvariable=self.wk_month,
                     values=[str(m) for m in range(1, 13)], width=4, state="readonly").pack(side="left")
        ttk.Label(wk_date_frame, text="월").pack(side="left", padx=(2, 5))
        ttk.Combobox(wk_date_frame, textvariable=self.wk_day,
                     values=[str(d) for d in range(1, 32)], width=4, state="readonly").pack(side="left")
        ttk.Label(wk_date_frame, text="일").pack(side="left", padx=(2, 0))
        ttk.Label(self.weekly_frame, text="(선택한 날짜가 포함된 주의 보고서를 생성합니다)",
                  foreground="gray").grid(row=1, column=0, columnspan=2, padx=10, pady=(0, 5))

        # 월간: 연/월 선택
        self.monthly_frame = ttk.Frame(self.options_frame)
        ttk.Label(self.monthly_frame, text="연월:").grid(row=0, column=0, padx=10, pady=8, sticky="e")
        mo_frame = ttk.Frame(self.monthly_frame)
        mo_frame.grid(row=0, column=1, padx=10, pady=8, sticky="w")
        self.mo_year = tk.StringVar(value=str(today.year))
        self.mo_month = tk.StringVar(value=str(today.month))
        ttk.Combobox(mo_frame, textvariable=self.mo_year,
                     values=[str(y) for y in range(2020, 2035)], width=6, state="readonly").pack(side="left")
        ttk.Label(mo_frame, text="년").pack(side="left", padx=(2, 5))
        ttk.Combobox(mo_frame, textvariable=self.mo_month,
                     values=[str(m) for m in range(1, 13)], width=4, state="readonly").pack(side="left")
        ttk.Label(mo_frame, text="월").pack(side="left", padx=(2, 0))

        # 연간: 연도 선택
        self.annual_frame = ttk.Frame(self.options_frame)
        ttk.Label(self.annual_frame, text="연도:").grid(row=0, column=0, padx=10, pady=8, sticky="e")
        self.an_year = tk.StringVar(value=str(today.year))
        ttk.Combobox(self.annual_frame, textvariable=self.an_year,
                     values=[str(y) for y in range(2020, 2035)], width=6, state="readonly").grid(
            row=0, column=1, padx=10, pady=8, sticky="w"
        )

        # 개인별: 교인 선택 + 연도
        self.member_frame = ttk.Frame(self.options_frame)
        ttk.Label(self.member_frame, text="교인:").grid(row=0, column=0, padx=10, pady=8, sticky="e")
        self.mem_var = tk.StringVar()
        self.mem_combo = ttk.Combobox(self.member_frame, textvariable=self.mem_var, width=25)
        self.mem_combo.grid(row=0, column=1, padx=10, pady=8, sticky="w")
        ttk.Label(self.member_frame, text="연도:").grid(row=1, column=0, padx=10, pady=8, sticky="e")
        self.mem_year = tk.StringVar(value=str(today.year))
        ttk.Combobox(self.member_frame, textvariable=self.mem_year,
                     values=[str(y) for y in range(2020, 2035)], width=6, state="readonly").grid(
            row=1, column=1, padx=10, pady=8, sticky="w"
        )

        # 초기 표시
        self._on_type_change()

        # 생성 버튼
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=15)
        ttk.Button(btn_frame, text="PDF 보고서 생성", command=self._generate,
                   style="Accent.TButton").pack(side="left", padx=10)
        ttk.Button(btn_frame, text="보고서 폴더 열기", command=self._open_reports_folder).pack(
            side="left", padx=10
        )

        # 상태 표시
        self.status_label = ttk.Label(self, text="", font=("맑은 고딕", 10))
        self.status_label.pack(pady=5)

        # 최근 생성 보고서 목록
        recent_frame = ttk.LabelFrame(self, text="생성된 보고서 파일")
        recent_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.files_tree = ttk.Treeview(recent_frame, columns=("filename",), show="headings", height=6)
        self.files_tree.heading("filename", text="파일명")
        self.files_tree.column("filename", width=400)
        self.files_tree.pack(fill="both", expand=True, padx=5, pady=5)
        self.files_tree.bind("<Double-1>", self._open_selected_file)

    def _on_type_change(self):
        # 모든 옵션 프레임 숨기기
        for frame in (self.weekly_frame, self.monthly_frame, self.annual_frame, self.member_frame):
            frame.pack_forget()

        t = self.report_type.get()
        if t == "weekly":
            self.weekly_frame.pack(fill="x", padx=5, pady=5)
        elif t == "monthly":
            self.monthly_frame.pack(fill="x", padx=5, pady=5)
        elif t == "annual":
            self.annual_frame.pack(fill="x", padx=5, pady=5)
        elif t == "member":
            self.member_frame.pack(fill="x", padx=5, pady=5)
            self._load_member_list()

    def _load_member_list(self):
        members = self.dm.get_members()
        self.mem_combo["values"] = [f"{m['name']} ({m['id']})" for m in members]

    def _generate(self):
        from pdf_report import (
            generate_weekly_report, generate_monthly_report,
            generate_annual_report, generate_member_report
        )

        t = self.report_type.get()
        try:
            if t == "weekly":
                y = int(self.wk_year.get())
                m = int(self.wk_month.get())
                d = int(self.wk_day.get())
                target = f"{y:04d}-{m:02d}-{d:02d}"
                path = generate_weekly_report(self.dm, target)

            elif t == "monthly":
                y = int(self.mo_year.get())
                m = int(self.mo_month.get())
                path = generate_monthly_report(self.dm, y, m)

            elif t == "annual":
                y = int(self.an_year.get())
                path = generate_annual_report(self.dm, y)

            elif t == "member":
                val = self.mem_var.get()
                if not val:
                    messagebox.showerror("오류", "교인을 선택해 주세요.")
                    return
                # "홍길동 (M0001)" 에서 ID 추출
                if "(" in val and val.endswith(")"):
                    member_id = val[val.rfind("(") + 1:val.rfind(")")]
                else:
                    messagebox.showerror("오류", "교인을 목록에서 선택해 주세요.")
                    return
                y = int(self.mem_year.get())
                path = generate_member_report(self.dm, member_id, y)

            self.status_label.config(text=f"보고서가 생성되었습니다: {os.path.basename(path)}",
                                     foreground="green")
            self._load_file_list()

            if messagebox.askyesno("완료", "보고서가 생성되었습니다.\nPDF 파일을 열어보시겠습니까?"):
                os.startfile(path)

        except Exception as e:
            self.status_label.config(text=f"오류: {str(e)}", foreground="red")
            messagebox.showerror("오류", f"보고서 생성 중 오류가 발생했습니다:\n{str(e)}")

    def _open_reports_folder(self):
        reports_dir = self.dm.reports_dir
        if os.path.exists(reports_dir):
            os.startfile(reports_dir)

    def _open_selected_file(self, event=None):
        sel = self.files_tree.selection()
        if not sel:
            return
        filename = self.files_tree.item(sel[0])["values"][0]
        filepath = os.path.join(self.dm.reports_dir, filename)
        if os.path.exists(filepath):
            os.startfile(filepath)

    def _load_file_list(self):
        self.files_tree.delete(*self.files_tree.get_children())
        reports_dir = self.dm.reports_dir
        if os.path.exists(reports_dir):
            files = sorted(
                [f for f in os.listdir(reports_dir) if f.endswith(".pdf")],
                reverse=True
            )
            for f in files:
                self.files_tree.insert("", "end", values=(f,))

    def refresh(self):
        self._load_file_list()
        if self.report_type.get() == "member":
            self._load_member_list()
