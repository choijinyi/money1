"""설정 화면"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import shutil
import os
from datetime import date
from data_manager import DataManager


class SettingsFrame(ttk.Frame):
    def __init__(self, parent, dm: DataManager):
        super().__init__(parent)
        self.dm = dm
        self._build_ui()

    def _build_ui(self):
        ttk.Label(self, text="설정", font=("맑은 고딕", 18, "bold")).pack(
            anchor="w", padx=20, pady=(20, 10)
        )

        # 교회 정보
        info_frame = ttk.LabelFrame(self, text="교회 정보")
        info_frame.pack(fill="x", padx=20, pady=5)

        ttk.Label(info_frame, text="교회명:").grid(row=0, column=0, padx=10, pady=8, sticky="e")
        self.church_name_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.church_name_var, width=30).grid(
            row=0, column=1, padx=10, pady=8, sticky="w"
        )

        ttk.Label(info_frame, text="담임목사:").grid(row=1, column=0, padx=10, pady=8, sticky="e")
        self.pastor_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.pastor_var, width=20).grid(
            row=1, column=1, padx=10, pady=8, sticky="w"
        )

        ttk.Label(info_frame, text="재정담당:").grid(row=2, column=0, padx=10, pady=8, sticky="e")
        self.treasurer_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.treasurer_var, width=20).grid(
            row=2, column=1, padx=10, pady=8, sticky="w"
        )

        # 전기이월
        carry_frame = ttk.LabelFrame(self, text="전기이월 설정")
        carry_frame.pack(fill="x", padx=20, pady=5)

        ttk.Label(carry_frame, text="이월 기준일:").grid(row=0, column=0, padx=10, pady=8, sticky="e")
        cd_frame = ttk.Frame(carry_frame)
        cd_frame.grid(row=0, column=1, padx=10, pady=8, sticky="w")
        self.carry_year = tk.StringVar()
        self.carry_month = tk.StringVar()
        self.carry_day = tk.StringVar()
        ttk.Combobox(cd_frame, textvariable=self.carry_year,
                     values=[str(y) for y in range(2020, 2035)], width=6, state="readonly").pack(side="left")
        ttk.Label(cd_frame, text="년").pack(side="left", padx=(2, 5))
        ttk.Combobox(cd_frame, textvariable=self.carry_month,
                     values=[str(m) for m in range(1, 13)], width=4, state="readonly").pack(side="left")
        ttk.Label(cd_frame, text="월").pack(side="left", padx=(2, 5))
        ttk.Combobox(cd_frame, textvariable=self.carry_day,
                     values=[str(d) for d in range(1, 32)], width=4, state="readonly").pack(side="left")
        ttk.Label(cd_frame, text="일").pack(side="left", padx=(2, 0))

        ttk.Label(carry_frame, text="이월 잔액:").grid(row=1, column=0, padx=10, pady=8, sticky="e")
        carry_amt_frame = ttk.Frame(carry_frame)
        carry_amt_frame.grid(row=1, column=1, padx=10, pady=8, sticky="w")
        self.carry_amount_var = tk.StringVar()
        ttk.Entry(carry_amt_frame, textvariable=self.carry_amount_var, width=15).pack(side="left")
        ttk.Label(carry_amt_frame, text="원").pack(side="left", padx=5)
        ttk.Label(carry_frame, text="(이월 기준일 시점의 이전 잔액을 입력하세요)",
                  foreground="gray").grid(row=2, column=0, columnspan=2, padx=10, pady=(0, 5))

        # 저장 버튼
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=15)
        ttk.Button(btn_frame, text="설정 저장", command=self._save).pack(side="left", padx=10)

        # 데이터 관리
        data_frame = ttk.LabelFrame(self, text="데이터 관리")
        data_frame.pack(fill="x", padx=20, pady=5)

        btn_row = ttk.Frame(data_frame)
        btn_row.pack(pady=10)
        ttk.Button(btn_row, text="데이터 백업", command=self._backup).pack(side="left", padx=10)
        ttk.Button(btn_row, text="데이터 복원", command=self._restore).pack(side="left", padx=10)

        self.backup_label = ttk.Label(data_frame, text="", foreground="gray")
        self.backup_label.pack(pady=(0, 10))

    def _save(self):
        try:
            carry_y = int(self.carry_year.get())
            carry_m = int(self.carry_month.get())
            carry_d = int(self.carry_day.get())
            carry_date = f"{carry_y:04d}-{carry_m:02d}-{carry_d:02d}"
        except (ValueError, TypeError):
            messagebox.showerror("오류", "올바른 이월 기준일을 입력해 주세요.")
            return

        try:
            carry_amt = int(self.carry_amount_var.get().replace(",", "").replace(" ", "") or "0")
        except ValueError:
            messagebox.showerror("오류", "올바른 이월 잔액을 입력해 주세요.")
            return

        self.dm.save_settings(
            church_name=self.church_name_var.get().strip() or "○○교회",
            pastor_name=self.pastor_var.get().strip(),
            treasurer_name=self.treasurer_var.get().strip(),
            carry_over=carry_amt,
            carry_over_date=carry_date,
        )
        messagebox.showinfo("완료", "설정이 저장되었습니다.")

    def _backup(self):
        dest = filedialog.askdirectory(title="백업 폴더 선택")
        if not dest:
            return
        try:
            backup_dir = os.path.join(dest, f"churchbook_backup_{date.today().isoformat()}")
            shutil.copytree(self.dm.data_dir, backup_dir)
            self.backup_label.config(text=f"백업 완료: {backup_dir}", foreground="green")
            messagebox.showinfo("완료", f"데이터가 백업되었습니다.\n{backup_dir}")
        except Exception as e:
            messagebox.showerror("오류", f"백업 중 오류가 발생했습니다:\n{str(e)}")

    def _restore(self):
        src = filedialog.askdirectory(title="복원할 백업 폴더 선택")
        if not src:
            return
        # 필수 파일 확인
        required = ["members.json", "income.json", "expense.json", "settings.json"]
        for f in required:
            if not os.path.exists(os.path.join(src, f)):
                messagebox.showerror("오류", f"유효한 백업 폴더가 아닙니다.\n({f} 파일이 없습니다)")
                return

        if not messagebox.askyesno("확인",
                                   "현재 데이터를 선택한 백업으로 교체합니다.\n계속하시겠습니까?"):
            return

        try:
            for f in required:
                shutil.copy2(os.path.join(src, f), os.path.join(self.dm.data_dir, f))
            self.backup_label.config(text="복원 완료", foreground="green")
            messagebox.showinfo("완료", "데이터가 복원되었습니다.\n프로그램을 다시 시작해 주세요.")
        except Exception as e:
            messagebox.showerror("오류", f"복원 중 오류가 발생했습니다:\n{str(e)}")

    def refresh(self):
        settings = self.dm.get_settings()
        self.church_name_var.set(settings.get("church_name", ""))
        self.pastor_var.set(settings.get("pastor_name", ""))
        self.treasurer_var.set(settings.get("treasurer_name", ""))

        carry_date = settings.get("carry_over_date", "2026-01-01")
        parts = carry_date.split("-")
        if len(parts) == 3:
            self.carry_year.set(parts[0])
            self.carry_month.set(str(int(parts[1])))
            self.carry_day.set(str(int(parts[2])))

        self.carry_amount_var.set(str(settings.get("carry_over", 0)))
