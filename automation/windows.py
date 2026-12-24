"""
Window detection, activation and management helpers.
"""
import time

import pyautogui
import pygetwindow as gw


def find_window(title_part: str):
    if not title_part:
        return None
    title_part = title_part.lower()
    candidates = []
    try:
        windows = gw.getAllWindows()
    except Exception:
        return None
    for w in windows:
        try:
            if not w.visible:
                continue
            t = (w.title or "").strip()
            if not t:
                continue
            if title_part in t.lower():
                candidates.append(w)
        except Exception:
            continue
    if not candidates:
        return None
    candidates.sort(
        key=lambda w: (w.width or 0) * (w.height or 0),
        reverse=True
    )
    return candidates[0]


def wait_for_window(title_part: str, timeout: float = 6.0):
    if not title_part:
        return None
    deadline = time.time() + timeout
    while time.time() < deadline:
        win = find_window(title_part)
        if win:
            return win
        time.sleep(0.25)
    return None


def safe_activate(win) -> bool:
    try:
        if win.isMinimized:
            win.restore()
            time.sleep(0.15)
    except Exception:
        pass
    try:
        win.activate()
        time.sleep(0.2)
        return True
    except Exception:
        pass
    try:
        import ctypes
        hwnd = getattr(win, "_hWnd", None)
        if hwnd:
            ctypes.windll.user32.ShowWindow(hwnd, 9)
            ctypes.windll.user32.SetForegroundWindow(hwnd)
            time.sleep(0.2)
            return True
    except Exception:
        pass
    try:
        pyautogui.click(win.left + 80, win.top + 12)
        time.sleep(0.15)
        return True
    except Exception:
        return False


def active_window_title() -> str:
    try:
        win = gw.getActiveWindow()
        if win is not None:
            return (win.title or "").strip()
    except Exception:
        pass
    return ""


def is_terminal_window() -> bool:
    t = active_window_title().lower()
    if not t:
        return False
    tokens = ("cmd.exe", "powershell", "windows terminal", "wt.exe",
              "test.py", "python.exe", " - python", "bash", "wsl")
    return any(tok in t for tok in tokens)
