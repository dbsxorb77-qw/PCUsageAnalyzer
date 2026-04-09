from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

from .analyzer import summarize_today, sec_to_hm, export_today_csv
from .charts import save_summary_chart
from .database import Database
from .tracker import UsageTracker, WindowState


class Dashboard(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title('PC Usage Analyzer')
        self.geometry('980x640')
        self.minsize(900, 560)
        self.configure(bg='#f4f7fb')

        self.db = Database()
        self.tracker = UsageTracker(self.db, on_tick=self._on_tracker_tick)
        self.status_var = tk.StringVar(value='Ready')
        self.current_window_var = tk.StringVar(value='No tracking yet')
        self.today_var = tk.StringVar(value='0h 0m')
        self.idle_var = tk.StringVar(value='0h 0m')
        self.productive_var = tk.StringVar(value='0h 0m')

        self._build_ui()
        self.refresh_summary()
        self.protocol('WM_DELETE_WINDOW', self.on_close)

    def _build_ui(self) -> None:
        outer = ttk.Frame(self, padding=16)
        outer.pack(fill='both', expand=True)

        title = ttk.Label(outer, text='PC Usage Analyzer', font=('Segoe UI', 20, 'bold'))
        title.pack(anchor='w')
        subtitle = ttk.Label(outer, text='Windows foreground app / window title / idle-time based usage summary')
        subtitle.pack(anchor='w', pady=(4, 14))

        cards = ttk.Frame(outer)
        cards.pack(fill='x')
        for txt, var in [('Today total', self.today_var), ('Idle time', self.idle_var), ('Estimated productive', self.productive_var)]:
            card = ttk.Frame(cards, padding=14)
            card.pack(side='left', fill='x', expand=True, padx=6)
            ttk.Label(card, text=txt, font=('Segoe UI', 10, 'bold')).pack(anchor='w')
            ttk.Label(card, textvariable=var, font=('Segoe UI', 18)).pack(anchor='w', pady=(8, 0))

        controls = ttk.Frame(outer)
        controls.pack(fill='x', pady=14)
        ttk.Button(controls, text='Start tracking', command=self.start_tracking).pack(side='left')
        ttk.Button(controls, text='Stop tracking', command=self.stop_tracking).pack(side='left', padx=8)
        ttk.Button(controls, text='Refresh summary', command=self.refresh_summary).pack(side='left')
        ttk.Button(controls, text='Export CSV', command=self.export_csv).pack(side='left', padx=8)
        ttk.Button(controls, text='Save chart', command=self.save_chart).pack(side='left')

        ttk.Label(outer, text='Current foreground window', font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(8, 2))
        ttk.Label(outer, textvariable=self.current_window_var, wraplength=860).pack(anchor='w', pady=(0, 10))

        body = ttk.Frame(outer)
        body.pack(fill='both', expand=True)

        left = ttk.Frame(body)
        left.pack(side='left', fill='both', expand=True)
        ttk.Label(left, text='Top apps today', font=('Segoe UI', 11, 'bold')).pack(anchor='w')
        self.tree = ttk.Treeview(left, columns=('app', 'time'), show='headings', height=16)
        self.tree.heading('app', text='App')
        self.tree.heading('time', text='Time')
        self.tree.column('app', width=280)
        self.tree.column('time', width=120, anchor='center')
        self.tree.pack(fill='both', expand=True, pady=(8, 0))

        right = ttk.Frame(body, padding=(14, 0, 0, 0))
        right.pack(side='left', fill='both', expand=True)
        ttk.Label(right, text='How it works', font=('Segoe UI', 11, 'bold')).pack(anchor='w')
        info = (
            '• Foreground window is sampled every 1 second\n'
            '• If there is no user input for 60 seconds, the segment is labeled idle\n'
            '• Data is saved to SQLite at ~/.pc_usage_analyzer/usage.db\n'
            '• Best suited for personal time tracking and productivity pattern review\n\n'
            'Limitations\n'
            '• Windows-only foreground API\n'
            '• Browser tab detail is not captured\n'
            '• Productivity score is an estimate, not a strict truth'
        )
        ttk.Label(right, text=info, justify='left').pack(anchor='w', pady=(8, 12))
        ttk.Label(right, textvariable=self.status_var, foreground='#1f5fbf').pack(anchor='w')

    def _on_tracker_tick(self, state: WindowState) -> None:
        text = f"{state.app_name} | {state.window_title}"
        if state.is_idle:
            text += ' [IDLE]'
        self.after(0, lambda: self.current_window_var.set(text))

    def start_tracking(self) -> None:
        self.tracker.start()
        self.status_var.set('Tracking started')

    def stop_tracking(self) -> None:
        self.tracker.stop()
        self.status_var.set('Tracking stopped')
        self.refresh_summary()

    def refresh_summary(self) -> None:
        summary = summarize_today(self.db)
        self.today_var.set(sec_to_hm(summary.total_sec))
        self.idle_var.set(sec_to_hm(summary.idle_sec))
        self.productive_var.set(sec_to_hm(summary.productive_sec))
        for item in self.tree.get_children():
            self.tree.delete(item)
        for app_name, sec in summary.by_app:
            self.tree.insert('', 'end', values=(app_name, sec_to_hm(sec)))
        self.status_var.set('Summary refreshed')

    def export_csv(self) -> None:
        out = Path.cwd() / 'exports' / 'today_usage.csv'
        export_today_csv(self.db, out)
        messagebox.showinfo('Export complete', f'CSV saved to:\n{out}')
        self.status_var.set(f'CSV exported: {out}')

    def save_chart(self) -> None:
        out = Path.cwd() / 'exports' / 'today_summary.png'
        save_summary_chart(summarize_today(self.db), out)
        messagebox.showinfo('Chart saved', f'Chart saved to:\n{out}')
        self.status_var.set(f'Chart saved: {out}')

    def on_close(self) -> None:
        self.tracker.stop()
        self.destroy()


def main() -> None:
    app = Dashboard()
    app.mainloop()
