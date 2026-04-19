"""
ChurchBook - 교회 재정 관리 프로그램
메인 애플리케이션 진입점
"""

import sys
import os
import tkinter as tk
from tkinter import ttk

# EXE 빌드 시 경로 처리
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, BASE_DIR)

from data_manager import DataManager
from frames.dashboard import DashboardFrame
from frames.income import IncomeFrame
from frames.expense import ExpenseFrame
from frames.history import HistoryFrame
from frames.members import MembersFrame
from frames.reports import ReportsFrame
from frames.settings import SettingsFrame


class ChurchBookApp:
    # 사이드바 색상
    SIDEBAR_BG = "#2C3E50"
    SIDEBAR_BTN = "#34495E"
    SIDEBAR_BTN_ACTIVE = "#1ABC9C"
    SIDEBAR_TEXT = "#ECF0F1"

    MENU_ITEMS = [
        ("대시보드", "dashboard"),
        ("수입 입력", "income"),
        ("지출 입력", "expense"),
        ("내역 조회", "history"),
        ("교인 관리", "members"),
        ("보고서", "reports"),
        ("설정", "settings"),
    ]

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ChurchBook - 교회 재정 관리")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)

        # 아이콘 설정 (있는 경우)
        icon_path = os.path.join(BASE_DIR, "icon.ico")
        if os.path.exists(icon_path):
            self.root.iconbitmap(icon_path)

        # 데이터 매니저
        self.dm = DataManager(BASE_DIR)

        # 스타일 설정
        self._setup_styles()

        # UI 구성
        self._build_sidebar()
        self._build_content()

        # 초기 화면
        self.show_frame("dashboard")

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        # 기본 폰트
        default_font = ("맑은 고딕", 10)
        style.configure(".", font=default_font)
        style.configure("TLabel", font=default_font)
        style.configure("TButton", font=default_font, padding=5)
        style.configure("TEntry", font=default_font)
        style.configure("TCombobox", font=default_font)
        style.configure("TLabelframe.Label", font=("맑은 고딕", 10, "bold"))

        # Treeview 스타일
        style.configure("Treeview", font=("맑은 고딕", 9), rowheight=26)
        style.configure("Treeview.Heading", font=("맑은 고딕", 9, "bold"))

        # Accent 버튼 스타일
        style.configure("Accent.TButton", font=("맑은 고딕", 11, "bold"))

    def _build_sidebar(self):
        self.sidebar = tk.Frame(self.root, bg=self.SIDEBAR_BG, width=180)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # 타이틀
        title_frame = tk.Frame(self.sidebar, bg=self.SIDEBAR_BG)
        title_frame.pack(fill="x", pady=(20, 5))
        tk.Label(title_frame, text="ChurchBook",
                 bg=self.SIDEBAR_BG, fg="white",
                 font=("맑은 고딕", 15, "bold")).pack()

        # 교회명
        settings = self.dm.get_settings()
        self.church_label = tk.Label(
            title_frame, text=settings.get("church_name", ""),
            bg=self.SIDEBAR_BG, fg="#BDC3C7",
            font=("맑은 고딕", 9)
        )
        self.church_label.pack(pady=(2, 0))

        tk.Frame(self.sidebar, bg="#1ABC9C", height=2).pack(fill="x", padx=15, pady=15)

        # 메뉴 버튼
        self.menu_buttons = {}
        for text, name in self.MENU_ITEMS:
            btn = tk.Button(
                self.sidebar, text=f"  {text}",
                bg=self.SIDEBAR_BTN, fg=self.SIDEBAR_TEXT,
                font=("맑은 고딕", 11), relief="flat",
                anchor="w", padx=20, pady=8,
                activebackground=self.SIDEBAR_BTN_ACTIVE,
                activeforeground="white",
                cursor="hand2",
                command=lambda n=name: self.show_frame(n),
            )
            btn.pack(fill="x", padx=10, pady=2)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=self.SIDEBAR_BTN_ACTIVE))
            btn.bind("<Leave>", lambda e, b=btn, n=name: b.config(
                bg=self.SIDEBAR_BTN_ACTIVE if n == self._current_frame else self.SIDEBAR_BTN
            ))
            self.menu_buttons[name] = btn

        self._current_frame = None

    def _build_content(self):
        self.content = ttk.Frame(self.root)
        self.content.pack(side="right", fill="both", expand=True)

        self.frames = {
            "dashboard": DashboardFrame(self.content, self.dm),
            "income": IncomeFrame(self.content, self.dm),
            "expense": ExpenseFrame(self.content, self.dm),
            "history": HistoryFrame(self.content, self.dm),
            "members": MembersFrame(self.content, self.dm),
            "reports": ReportsFrame(self.content, self.dm),
            "settings": SettingsFrame(self.content, self.dm),
        }

    def show_frame(self, name):
        # 기존 프레임 숨기기
        for frame in self.frames.values():
            frame.pack_forget()

        # 사이드바 버튼 상태 갱신
        for btn_name, btn in self.menu_buttons.items():
            if btn_name == name:
                btn.config(bg=self.SIDEBAR_BTN_ACTIVE)
            else:
                btn.config(bg=self.SIDEBAR_BTN)

        self._current_frame = name

        # 프레임 표시 및 데이터 갱신
        frame = self.frames[name]
        frame.pack(fill="both", expand=True)
        frame.refresh()

        # 교회명 갱신
        settings = self.dm.get_settings()
        self.church_label.config(text=settings.get("church_name", ""))

    def run(self):
        self.root.mainloop()


def main():
    app = ChurchBookApp()
    app.run()


if __name__ == "__main__":
    main()
