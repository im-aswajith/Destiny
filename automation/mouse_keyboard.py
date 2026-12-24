"""
Mouse, keyboard controllers and text typing helpers.
"""
import time

import pyautogui
from pynput.keyboard import Key, Controller as KeyboardController
from pynput.mouse import Button, Controller as MouseController

from config import PYAUTOGUI_FAILSAFE, PYAUTOGUI_PAUSE
from automation.clipboard import clipboard_set

# Apply safety settings once
pyautogui.FAILSAFE = PYAUTOGUI_FAILSAFE
pyautogui.PAUSE = PYAUTOGUI_PAUSE

kb = KeyboardController()
mouse = MouseController()


def type_text(text: str):
    if not text:
        return
    try:
        text.encode("ascii")
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if line:
                pyautogui.write(line, interval=0.03)
            if i < len(lines) - 1:
                pyautogui.press("enter")
    except UnicodeEncodeError:
        clipboard_set(text)
        time.sleep(0.15)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.15)
