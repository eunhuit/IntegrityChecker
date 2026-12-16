"""파일 무결성 검사기 GUI. 검사 로직은 같은 폴더의 integrity.py를 사용한다."""
import ctypes
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, font, ttk

import integrity

TITLE = "파일 무결성 검사기"
CREDIT = "madeby.eunhuit"
# EXE로 실행하면 묶인 파일이 sys._MEIPASS 폴더에 풀린다.
ICON = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "icon.ico"
WARN, GOOD, BAD = "#b45309", "#15803d", "#b91c1c"


def run_in_background(widget, controls, work, on_wait, on_done, on_error):
    """창이 멈추지 않도록 work를 별도 스레드에서 실행하고, 끝날 때까지 controls를 비활성화한다."""
    outcome = {}

    def target():
        try:
            outcome["value"] = work()
        except Exception as e:
            outcome["error"] = e

    def poll():
        if thread.is_alive():
            on_wait()
            widget.after(100, poll)
            return
        for control in controls:
            control.state(["!disabled"])
        if "error" in outcome:
            on_error(outcome["error"])
        else:
            on_done(outcome["value"])

    for control in controls:
        control.state(["disabled"])
    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    poll()


class MainFrame(ttk.Frame):
    """파일 하나의 해시값을 구하고, 직접 입력한 해시값과 비교하는 화면."""

    def __init__(self, parent):
        super().__init__(parent, padding=14)
        self.file = tk.StringVar()
        self.hash = tk.StringVar()
        self.algorithm = tk.StringVar(value=integrity.DEFAULT_ALGORITHM)
        self.columnconfigure(1, weight=1)

        ttk.Label(self, text="검사할 파일").grid(row=0, column=0, sticky="w")
        file_entry = ttk.Entry(self, textvariable=self.file)
        file_entry.grid(row=0, column=1, sticky="ew", padx=8)
        pick = ttk.Button(self, text="찾아보기", command=self.pick_file)
        pick.grid(row=0, column=2)

        ttk.Label(self, text="해시값").grid(row=1, column=0, sticky="w", pady=(8, 0))
        hash_entry = ttk.Entry(self, textvariable=self.hash, width=66, font="TkFixedFont")
        hash_entry.grid(row=1, column=1, sticky="ew", padx=8, pady=(8, 0))
        copy = ttk.Button(self, text="복사", command=self.copy)
        copy.grid(row=1, column=2, pady=(8, 0))
        ttk.Label(self, text="비교할 해시값을 붙여 넣고 [검사]를 누르세요. 16진수와 Base64 형식을 모두 지원합니다.",
                  foreground="#6b7280").grid(row=2, column=1, sticky="w", padx=8)

        ttk.Label(self, text="해시 방식").grid(row=3, column=0, sticky="w", pady=8)
        choices = ttk.Frame(self)
        choices.grid(row=3, column=1, sticky="w", padx=8)
        radios = [ttk.Radiobutton(choices, text=label, value=key, variable=self.algorithm)
                  for key, label in integrity.ALGORITHMS.items()]
        for radio in radios:
            radio.pack(side="left", padx=(0, 14))
        ttk.Label(choices, text="(검사할 때는 해시값 길이로 자동 판별)", foreground="#6b7280").pack(side="left")

        actions = ttk.Frame(self)
        actions.grid(row=4, column=0, columnspan=3, sticky="w", pady=(4, 10))
        check = ttk.Button(actions, text="검사", command=self.check)
        create = ttk.Button(actions, text="해시값 구하기", command=self.create)
        check.pack(side="left")
        create.pack(side="left", padx=8)
        self.status = ttk.Label(self, justify="left")
        self.status.grid(row=5, column=0, columnspan=3, sticky="nw")
        self.rowconfigure(5, minsize=2 * font.nametofont("TkDefaultFont").metrics("linespace") + 4)
        ttk.Label(self, text=CREDIT, foreground="#6b7280").grid(row=6, column=0, columnspan=3, sticky="e")
        self.controls = [file_entry, pick, hash_entry, copy, check, create, *radios]

        # 입력이 바뀌면 이전 검사 결과가 남아 있지 않게 지운다.
        for variable in (self.file, self.hash):
            variable.trace_add("write", lambda *_: self.show(""))

    def show(self, message, color=""):
        self.status.configure(text=message, foreground=color)

    def pick_file(self):
        if path := filedialog.askopenfilename(title="검사할 파일"):
            self.file.set(path)

    def copy(self):
        self.clipboard_clear()
        self.clipboard_append(self.hash.get())

    def create(self):
        algorithm = self.algorithm.get()

        def done(value):
            self.hash.set(value)
            self.show(f"{integrity.ALGORITHMS[algorithm]} 해시값을 구했습니다.")

        self.run(algorithm, done)

    def check(self):
        try:
            algorithm, expected = integrity.parse_hash(self.hash.get())
        except ValueError as e:
            self.show(str(e), WARN)
            return
        self.algorithm.set(algorithm)
        label = integrity.ALGORITHMS[algorithm]

        def done(actual):
            if actual == expected:
                self.show(f"일치: 파일이 입력한 해시값과 같습니다. ({label})", GOOD)
            else:
                self.show(f"불일치: 파일이 입력한 해시값과 다릅니다. ({label})\n실제 값: {actual}", BAD)

        self.run(algorithm, done)

    def run(self, algorithm, done):
        path = self.file.get().strip()
        if not path:
            self.show("검사할 파일을 선택하세요.", WARN)
            return
        run_in_background(
            self, self.controls, lambda: integrity.hash_file(path, algorithm),
            on_wait=lambda: self.show("계산 중..."), on_done=done,
            on_error=lambda e: self.show(f"파일을 읽을 수 없습니다: {e}", BAD))


if __name__ == "__main__":
    if sys.platform == "win32":
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    window = tk.Tk()
    window.title(TITLE)
    window.iconbitmap(default=str(ICON))
    MainFrame(window).pack(fill="both", expand=True)
    window.update_idletasks()
    window.minsize(window.winfo_reqwidth(), window.winfo_reqheight())
    window.mainloop()
