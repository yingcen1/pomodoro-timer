"""番茄时钟主程序"""

import tkinter as tk
import sys
import os
from enum import Enum
from tkinter import messagebox


# ====================== 计时器逻辑 ======================

class Phase(Enum):
    WORK = "work"
    SHORT_BREAK = "short_break"
    LONG_BREAK = "long_break"


class PomodoroTimer:
    DEFAULT_WORK = 25
    DEFAULT_SHORT = 5
    DEFAULT_LONG = 15

    def __init__(self):
        self.work_duration = self.DEFAULT_WORK
        self.short_break = self.DEFAULT_SHORT
        self.long_break = self.DEFAULT_LONG
        self.reset()

    @property
    def is_running(self):
        return self._state == "running"

    @property
    def is_idle(self):
        return self._state == "idle"

    @property
    def is_paused(self):
        return self._state == "paused"

    @property
    def remaining_seconds(self):
        return self._remaining

    def format_time(self):
        return f"{self._remaining // 60:02d}:{self._remaining % 60:02d}"

    def phase_name(self):
        return {"work": "专注时间", "short_break": "短暂休息", "long_break": "长休息"}[self._phase]

    def select_phase(self, phase: Phase):
        self._state = "idle"
        self._phase = phase.value
        self._remaining = {"work": self.work_duration, "short_break": self.short_break, "long_break": self.long_break}[phase.value] * 60

    def start(self):
        if self._state != "running":
            self._state = "running"

    def pause(self):
        if self._state == "running":
            self._state = "paused"

    def tick(self):
        if self._state != "running":
            return False
        if self._remaining > 0:
            self._remaining -= 1
            return True
        self._state = "idle"
        if self._phase == "work":
            self._completed += 1
        self._next()
        return False

    def _next(self):
        if self._phase == "work":
            self.select_phase(Phase.LONG_BREAK if self._completed % 4 == 0 else Phase.SHORT_BREAK)
        else:
            self.select_phase(Phase.WORK)

    def reset(self):
        self._state = "idle"
        self._phase = "work"
        self._remaining = self.work_duration * 60
        self._completed = 0


# ====================== 界面 ======================

C = {
    "work": "#FF6B6B",
    "short_break": "#4ECDC4",
    "long_break": "#45B7D1",
    "text": "#F8F9FA",
    "muted": "#6C757D",
    "bg": "#1A1A2E",
    "btn": "#0F3460",
    "accent": "#E94560",
}


class App:
    W = 320
    H = 420

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("番茄时钟")
        self.root.geometry(f"{self.W}x{self.H}")
        self.root.resizable(False, False)
        self.root.configure(bg=C["bg"])

        self.t = PomodoroTimer()
        self.color = C["work"]
        self.total = 25 * 60

        self._build()
        self._refresh()

    def _build(self):
        # 模式按钮
        top = tk.Frame(self.root, bg=C["bg"])
        top.pack(pady=15)

        tk.Label(top, text="MODE", font=("Segoe UI", 8), bg=C["bg"], fg=C["muted"]).pack()

        row = tk.Frame(top, bg=C["bg"])
        row.pack(pady=5)

        for label, phase, color in [
            ("专注", Phase.WORK, C["work"]),
            ("短休息", Phase.SHORT_BREAK, C["short_break"]),
            ("长休息", Phase.LONG_BREAK, C["long_break"]),
        ]:
            btn = tk.Button(row, text=label, font=("Segoe UI", 10), width=8, height=1,
                           bg=color, fg=C["text"], relief=tk.FLAT, cursor="hand2",
                           command=lambda p=phase: self._pick(p))
            btn.pack(side=tk.LEFT, padx=4)

        # 画布
        self.cv = tk.Canvas(self.root, width=220, height=220, bg=C["bg"], highlightthickness=0)
        self.cv.pack(pady=10)

        # 按钮
        ctrl = tk.Frame(self.root, bg=C["bg"])
        ctrl.pack(pady=15)

        self.btn_start = tk.Button(ctrl, text="▶ START", font=("Segoe UI", 11, "bold"),
                                   width=10, height=2, bg=C["btn"], fg=C["text"],
                                   activebackground=C["btn"], activeforeground=C["text"],
                                   relief=tk.FLAT, cursor="hand2", command=self._click_start)
        self.btn_start.pack(side=tk.LEFT, padx=6)

        self.btn_reset = tk.Button(ctrl, text="↺ RESET", font=("Segoe UI", 11, "bold"),
                                   width=10, height=2, bg=C["btn"], fg=C["text"],
                                   activebackground=C["btn"], activeforeground=C["text"],
                                   relief=tk.FLAT, cursor="hand2", command=self._click_reset)
        self.btn_reset.pack(side=tk.LEFT, padx=6)

    def _pick(self, phase):
        self.t.select_phase(phase)
        self.color = C[phase.value]
        self.total = {
            Phase.WORK: self.t.work_duration,
            Phase.SHORT_BREAK: self.t.short_break,
            Phase.LONG_BREAK: self.t.long_break,
        }[phase] * 60
        self._refresh()
        self.btn_start.config(text="▶ START", bg=C["btn"])

    def _click_start(self):
        if self.t.is_idle:
            self.t.start()
            self.btn_start.config(text="⏸ PAUSE", bg=C["accent"])
            self._loop()
        elif self.t.is_running:
            self.t.pause()
            self.btn_start.config(text="▶ CONTINUE", bg=C["btn"])
        else:
            self.t.start()
            self.btn_start.config(text="⏸ PAUSE", bg=C["accent"])
            self._loop()

    def _click_reset(self):
        self.t.reset()
        self._pick(Phase.WORK)

    def _loop(self):
        if self.t.is_running:
            self.t.tick()
            self._refresh()
            if self.t.is_running:
                self.root.after(1000, self._loop)
            else:
                self.btn_start.config(text="▶ START", bg=C["btn"])
                self.root.bell()

    def _refresh(self):
        self.cv.delete("all")
        cx, cy, r = 110, 110, 80

        # 外圈
        self.cv.create_oval(cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5, outline="#2A2A4A", width=3)

        # 进度
        ratio = self.t.remaining_seconds / self.total
        if ratio > 0:
            self.cv.create_oval(cx - r, cy - r, cx + r, cy + r, outline="#1A1A3A", width=6)
            self.cv.create_arc(cx - r, cy - r, cx + r, cy + r, start=90, extent=-360 * ratio,
                              outline=self.color, width=4, style=tk.ARC)

        # 时间
        self.cv.create_text(cx, cy, text=self.t.format_time(),
                           font=("Consolas", 28, "bold"), fill=C["text"], anchor=tk.CENTER)

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self._quit)
        self.root.mainloop()

    def _quit(self):
        if messagebox.askokcancel("退出", "确定要退出吗？"):
            self.root.destroy()
            sys.exit(0)


if __name__ == "__main__":
    App().run()