from __future__ import annotations

import ctypes
import os
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .database import Database, UsageRow

user32 = ctypes.windll.user32 if os.name == "nt" else None
kernel32 = ctypes.windll.kernel32 if os.name == "nt" else None
psapi = ctypes.windll.psapi if os.name == "nt" else None


@dataclass
class WindowState:
    app_name: str
    window_title: str
    is_idle: bool


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]


class UsageTracker:
    def __init__(self, db: Database, on_tick: Callable[[WindowState], None] | None = None) -> None:
        self.db = db
        self.on_tick = on_tick
        self.poll_interval = 1.0
        self.idle_threshold_sec = 60
        self._running = False
        self._thread: threading.Thread | None = None
        self._current_state: WindowState | None = None
        self._state_start = time.time()

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if not self._running:
            return
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
        self._flush_current_state()

    def _run_loop(self) -> None:
        while self._running:
            state = self._read_window_state()
            if self._current_state is None:
                self._current_state = state
                self._state_start = time.time()
            elif (
                state.app_name != self._current_state.app_name
                or state.window_title != self._current_state.window_title
                or state.is_idle != self._current_state.is_idle
            ):
                self._flush_current_state()
                self._current_state = state
                self._state_start = time.time()

            if self.on_tick:
                self.on_tick(state)
            time.sleep(self.poll_interval)

    def _flush_current_state(self) -> None:
        if self._current_state is None:
            return
        end_ts = time.time()
        duration = max(0.0, end_ts - self._state_start)
        if duration >= 1.0:
            row = UsageRow(
                app_name=self._current_state.app_name,
                window_title=self._current_state.window_title,
                start_ts=self._state_start,
                end_ts=end_ts,
                duration_sec=duration,
                is_idle=1 if self._current_state.is_idle else 0,
            )
            self.db.insert_usage(row)
        self._state_start = end_ts

    def _read_window_state(self) -> WindowState:
        if os.name != "nt":
            return WindowState("Unsupported OS", "Foreground tracking is Windows-only", False)

        is_idle = self._get_idle_seconds() >= self.idle_threshold_sec
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return WindowState("Unknown", "No active window", is_idle)

        title_buffer = ctypes.create_unicode_buffer(512)
        user32.GetWindowTextW(hwnd, title_buffer, 512)
        title = title_buffer.value.strip() or "Untitled Window"

        pid = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        process_name = self._process_name_from_pid(pid.value) or "Unknown App"

        return WindowState(process_name, title, is_idle)

    def _get_idle_seconds(self) -> float:
        info = LASTINPUTINFO()
        info.cbSize = ctypes.sizeof(LASTINPUTINFO)
        if not user32.GetLastInputInfo(ctypes.byref(info)):
            return 0.0
        millis = kernel32.GetTickCount() - info.dwTime
        return millis / 1000.0

    def _process_name_from_pid(self, pid: int) -> str:
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        PROCESS_VM_READ = 0x0010
        h_process = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_VM_READ, False, pid)
        if not h_process:
            return "Unknown App"
        try:
            exe_buffer = ctypes.create_unicode_buffer(260)
            if ctypes.windll.psapi.GetModuleBaseNameW(h_process, None, exe_buffer, 260):
                name = exe_buffer.value
                return Path(name).stem or name
            return "Unknown App"
        finally:
            kernel32.CloseHandle(h_process)
