import tkinter as tk

import winsound

WORK_MIN = 25
SHORT_BREAK_MIN = 5
LONG_BREAK_MIN = 15
CYCLES_BEFORE_LONG_BREAK = 4

BG = "#1e1e2e"
SURFACE = "#313244"
TEXT = "#cdd6f4"
SUBTEXT = "#a6adc8"
ACCENT_WORK = "#f38ba8"
ACCENT_SHORT = "#a6e3a1"
ACCENT_LONG = "#89b4fa"
BTN_BG = "#45475a"
BTN_ACTIVE = "#585b70"


class PomodoroApp:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Pomodoro Timer")
        self.window.configure(bg=BG)
        self.window.resizable(False, False)

        self._mode = "work"
        self._remaining = WORK_MIN * 60
        self._total = WORK_MIN * 60
        self._running = False
        self._after_id = None
        self._completed = 0

        self._build_ui()
        self._center_window(380, 500)
        self._update_display()

    def _center_window(self, w, h):
        sw = self.window.winfo_screenwidth()
        sh = self.window.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.window.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        # Title
        title = tk.Label(
            self.window, text="Pomodoro Timer", font=("Segoe UI", 16, "bold"),
            bg=BG, fg=TEXT
        )
        title.pack(pady=(24, 12))

        # Canvas for progress ring + timer text
        self.canvas = tk.Canvas(
            self.window, width=220, height=220,
            bg=BG, highlightthickness=0
        )
        self.canvas.pack(pady=(0, 8))

        # Mode label
        self.mode_label = tk.Label(
            self.window, text="WORK", font=("Segoe UI", 11, "bold"),
            bg=BG, fg=ACCENT_WORK
        )
        self.mode_label.pack()

        # Buttons
        btn_frame = tk.Frame(self.window, bg=BG)
        btn_frame.pack(pady=(16, 12))

        self.start_btn = tk.Button(
            btn_frame, text="Start", font=("Segoe UI", 10),
            bg=BTN_BG, fg=TEXT, activebackground=BTN_ACTIVE, activeforeground=TEXT,
            relief="flat", padx=18, pady=6, cursor="hand2",
            command=self._start
        )
        self.start_btn.pack(side="left", padx=4)

        self.pause_btn = tk.Button(
            btn_frame, text="Pause", font=("Segoe UI", 10),
            bg=BTN_BG, fg=TEXT, activebackground=BTN_ACTIVE, activeforeground=TEXT,
            relief="flat", padx=18, pady=6, cursor="hand2",
            command=self._pause, state="disabled"
        )
        self.pause_btn.pack(side="left", padx=4)

        self.reset_btn = tk.Button(
            btn_frame, text="Reset", font=("Segoe UI", 10),
            bg=BTN_BG, fg=TEXT, activebackground=BTN_ACTIVE, activeforeground=TEXT,
            relief="flat", padx=18, pady=6, cursor="hand2",
            command=self._reset
        )
        self.reset_btn.pack(side="left", padx=4)

        # Session counter
        self.counter_label = tk.Label(
            self.window, text="Completed: 0", font=("Segoe UI", 10),
            bg=BG, fg=SUBTEXT
        )
        self.counter_label.pack(pady=(4, 8))

        # Always on top
        self.top_var = tk.BooleanVar(value=False)
        top_cb = tk.Checkbutton(
            self.window, text="Always on Top", variable=self.top_var,
            bg=BG, fg=SUBTEXT, selectcolor=SURFACE,
            activebackground=BG, activeforeground=TEXT,
            font=("Segoe UI", 9),
            command=self._toggle_top
        )
        top_cb.pack(pady=(0, 12))

        # Cycle indicator dots
        self.dots_frame = tk.Frame(self.window, bg=BG)
        self.dots_frame.pack()
        self.dot_labels = []
        for i in range(CYCLES_BEFORE_LONG_BREAK):
            dot = tk.Label(
                self.dots_frame, text="●", font=("Segoe UI", 10),
                bg=BG, fg=SUBTEXT
            )
            dot.pack(side="left", padx=3)
            self.dot_labels.append(dot)

    def _start(self):
        self._running = True
        self.start_btn.config(state="disabled")
        self.pause_btn.config(state="normal")
        self._tick()

    def _pause(self):
        self._running = False
        if self._after_id:
            self.window.after_cancel(self._after_id)
            self._after_id = None
        self.start_btn.config(state="normal", text="Resume")
        self.pause_btn.config(state="disabled")

    def _reset(self):
        self._running = False
        if self._after_id:
            self.window.after_cancel(self._after_id)
            self._after_id = None
        self._remaining = self._total
        self.start_btn.config(state="normal", text="Start")
        self.pause_btn.config(state="disabled")
        self._update_display()

    def _tick(self):
        if not self._running:
            return
        self._remaining -= 1
        self._update_display()

        if self._remaining <= 0:
            self._running = False
            self._on_finish()
            return

        self._after_id = self.window.after(1000, self._tick)

    def _on_finish(self):
        winsound.MessageBeep(0xFFFFFFFF)

        if self._mode == "work":
            self._completed += 1
            self._update_dots()
            if self._completed % CYCLES_BEFORE_LONG_BREAK == 0:
                self._mode = "long_break"
                self._remaining = LONG_BREAK_MIN * 60
                self._total = LONG_BREAK_MIN * 60
                self.mode_label.config(text="LONG BREAK", fg=ACCENT_LONG)
            else:
                self._mode = "short_break"
                self._remaining = SHORT_BREAK_MIN * 60
                self._total = SHORT_BREAK_MIN * 60
                self.mode_label.config(text="SHORT BREAK", fg=ACCENT_SHORT)
        elif self._mode == "short_break":
            self._mode = "work"
            self._remaining = WORK_MIN * 60
            self._total = WORK_MIN * 60
            self.mode_label.config(text="WORK", fg=ACCENT_WORK)
        elif self._mode == "long_break":
            self._mode = "work"
            self._remaining = WORK_MIN * 60
            self._total = WORK_MIN * 60
            self.mode_label.config(text="WORK", fg=ACCENT_WORK)

        self.counter_label.config(text=f"Completed: {self._completed}")
        self.start_btn.config(state="normal", text="Start")
        self.pause_btn.config(state="disabled")
        self._update_display()
        self._flash_window()

    def _flash_window(self):
        try:
            self.window.attributes("-topmost", True)
            self.window.update()
            self.window.after(200, lambda: self._restore_top())
        except Exception:
            pass

    def _restore_top(self):
        if not self.top_var.get():
            self.window.attributes("-topmost", False)

    def _toggle_top(self):
        self.window.attributes("-topmost", self.top_var.get())

    def _update_display(self):
        self.canvas.delete("all")
        mins = self._remaining // 60
        secs = self._remaining % 60
        ratio = self._remaining / self._total

        cx, cy, r = 110, 110, 90

        # Background ring
        self.canvas.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            outline=SURFACE, width=12
        )

        # Progress arc (clockwise from top)
        if ratio > 0:
            angle = ratio * 360
            color = ACCENT_WORK if self._mode == "work" else (
                ACCENT_SHORT if self._mode == "short_break" else ACCENT_LONG
            )
            self.canvas.create_arc(
                cx - r, cy - r, cx + r, cy + r,
                start=90, extent=-angle,
                outline=color, width=12, style="arc"
            )

        # Timer text
        self.canvas.create_text(
            cx, cy, text=f"{mins:02d}:{secs:02d}",
            font=("Segoe UI", 36, "bold"), fill=TEXT
        )

    def _update_dots(self):
        cycle = self._completed % CYCLES_BEFORE_LONG_BREAK
        for i, dot in enumerate(self.dot_labels):
            if i < cycle:
                dot.config(fg=ACCENT_WORK)
            else:
                dot.config(fg=SUBTEXT)

    def run(self):
        self.window.mainloop()


if __name__ == "__main__":
    PomodoroApp().run()
