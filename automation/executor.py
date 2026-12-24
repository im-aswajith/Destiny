"""
Execute a list of planned actions.
"""
import os
import re
import subprocess
import time
from pathlib import Path
from typing import List, Dict, Any

import pyautogui

from config import SAFE_SHELL, DANGEROUS_PATTERNS
from automation.applications import launch_app
from automation.windows import wait_for_window, safe_activate
from automation.mouse_keyboard import type_text
from automation.files import search_files, do_save_as
from automation.clipboard import clipboard_set, clipboard_get
from features.ai_editor import do_ai_fix, do_read_current
from features.screenshots import take_screenshot


def is_safe_command(cmd: str) -> bool:
    if not SAFE_SHELL:
        return True
    low = cmd.lower()
    for pat in DANGEROUS_PATTERNS:
        if re.search(pat, low, re.IGNORECASE):
            return False
    return True


def execute_actions(actions: List[Dict[str, Any]]):
    for i, act in enumerate(actions):
        t = (act.get("type") or "").lower().strip()
        print(f"  -> [{i + 1}/{len(actions)}] {t}")

        try:
            if t in ("launch", "open"):
                launch_app(act.get("app", ""))

            elif t == "focus":
                title = act.get("title", "")
                win = wait_for_window(title, timeout=6.0)
                if win:
                    safe_activate(win)
                else:
                    print(f"    [!] window not found: {title}")

            elif t in ("minimize", "maximize", "restore", "close"):
                title = act.get("title", "")
                win = wait_for_window(title, timeout=3.0)
                if not win:
                    print(f"    [!] window not found: {title}")
                    continue
                if t == "minimize":
                    win.minimize()
                elif t == "maximize":
                    win.maximize()
                elif t == "restore":
                    win.restore()
                elif t == "close":
                    win.close()

            elif t == "move_window":
                win = wait_for_window(act.get("title", ""), timeout=3.0)
                if win:
                    win.moveTo(int(act["x"]), int(act["y"]))

            elif t == "resize_window":
                win = wait_for_window(act.get("title", ""), timeout=3.0)
                if win:
                    win.resizeTo(int(act["width"]), int(act["height"]))

            elif t == "click":
                pyautogui.click(int(act["x"]), int(act["y"]))

            elif t == "right_click":
                pyautogui.rightClick(int(act["x"]), int(act["y"]))

            elif t == "double_click":
                pyautogui.doubleClick(int(act["x"]), int(act["y"]))

            elif t == "move":
                pyautogui.moveTo(int(act["x"]), int(act["y"]), duration=0.25)

            elif t == "drag":
                pyautogui.moveTo(int(act["x1"]), int(act["y1"]), duration=0.2)
                pyautogui.dragTo(
                    int(act["x2"]), int(act["y2"]),
                    duration=0.4, button="left"
                )

            elif t == "scroll":
                pyautogui.scroll(int(act.get("clicks", -3)))

            elif t == "type":
                type_text(act.get("text", ""))

            elif t == "press":
                key = (act.get("key") or "").lower()
                special = {
                    "enter": "enter", "return": "enter", "tab": "tab",
                    "escape": "esc", "esc": "esc", "backspace": "backspace",
                    "delete": "delete", "up": "up", "down": "down",
                    "left": "left", "right": "right", "home": "home",
                    "end": "end", "pageup": "pageup", "pagedown": "pagedown",
                    "space": "space",
                }
                if key in special:
                    pyautogui.press(special[key])
                else:
                    pyautogui.press(key)

            elif t == "hotkey":
                keys = act.get("keys") or []
                if keys:
                    pyautogui.hotkey(*[k.lower() for k in keys])

            elif t == "search_files":
                name = act.get("name", "")
                roots = act.get("roots")
                found = search_files(name, roots)
                if found:
                    print(f"    Found {len(found)} match(es):")
                    for p in found:
                        print(f"      - {p}")
                else:
                    print(f"    No files matching '{name}' under common user folders.")

            elif t == "open_file":
                path = act.get("path", "")
                if path and Path(path).exists():
                    os.startfile(path)
                    time.sleep(0.8)
                else:
                    print(f"    [!] file not found: {path}")

            elif t == "create_file":
                path = Path(act.get("path", ""))
                content = act.get("content", "")
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
                print(f"    Created: {path}")

            elif t == "write_file":
                path = Path(act.get("path", ""))
                content = act.get("content", "")
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
                print(f"    Wrote: {path}")

            elif t == "save_as":
                do_save_as(act)

            elif t == "ai_fix":
                do_ai_fix(act)

            elif t == "read_current":
                do_read_current(act)

            elif t == "list_dir":
                path = Path(act.get("path", "."))
                if path.is_dir():
                    items = sorted(path.iterdir())[:40]
                    for item in items:
                        kind = "DIR " if item.is_dir() else "FILE"
                        print(f"      {kind}  {item.name}")
                else:
                    print(f"    [!] not a directory: {path}")

            elif t == "run_ps":
                cmd = act.get("command", "")
                if not is_safe_command(cmd):
                    print("    [!] Blocked potentially dangerous command")
                    continue
                r = subprocess.run(
                    ["powershell", "-NoProfile", "-Command", cmd],
                    capture_output=True, text=True, timeout=30
                )
                out = (r.stdout or r.stderr or "").strip()
                if out:
                    print("    PS output:")
                    for line in out.splitlines()[:30]:
                        print(f"      {line}")

            elif t == "screenshot":
                take_screenshot(act.get("path"))

            elif t == "wait":
                time.sleep(float(act.get("seconds", 1.0)))

            elif t == "speak":
                print(f"-> {act.get('text', '')}")

            elif t == "clipboard_set":
                clipboard_set(act.get("text", ""))

            elif t == "clipboard_get":
                txt = clipboard_get()
                print(f"    Clipboard: {txt[:300]}")

            else:
                print(f"    [!] Unknown action type: {t}")

        except Exception as e:
            print(f"    [!] Action failed ({t}): {e}")
