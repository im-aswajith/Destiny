#!/usr/bin/env python3
"""
Offline Terminal Desktop Agent for Windows 10/11
Model: lfm3:1.7b-q4_K_M (via Ollama)
"""

import os
import sys
import time
import subprocess
import json
import re
from typing import Optional, List, Dict

import ollama
import pyautogui
import pygetwindow as gw
from pynput.keyboard import Key, Controller as KeyboardController
from pynput.mouse import Button, Controller as MouseController

# =====================================================================
#  USER CONFIG
# =====================================================================
MODEL = "lfm3:1.7b"

# Master toggle for AI reasoning/thought output.
#   True  -> model is asked for a "thought" field + native `think=True` is sent
#   False -> no thought field in JSON, native `think=False` is sent
# You can also toggle this at runtime with:  :think on / :think off
THINKING_ENABLED = False
# =====================================================================

# Safety
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.15

kb = KeyboardController()
mouse = MouseController()


# ---------------------------------------------------------------------------
# System prompt builder -- conditionally includes the "thought" field
# ---------------------------------------------------------------------------
def build_system_prompt(thinking: bool) -> str:
    thought_line = '  "thought": "short reasoning",\n' if thinking else ''
    return f"""You are a Windows desktop agent running offline.
You control the mouse, keyboard and windows.
Reply ONLY with a JSON object in this exact format (no markdown, no extra text):

{{
{thought_line}  "actions": [
    {{"type": "launch", "app": "settings"}},
    {{"type": "click", "x": 500, "y": 300}},
    {{"type": "type", "text": "hello"}},
    {{"type": "hotkey", "keys": ["ctrl", "c"]}},
    {{"type": "minimize", "title": "Chrome"}},
    {{"type": "close", "title": "Notepad"}},
    {{"type": "move", "x": 100, "y": 200}},
    {{"type": "scroll", "clicks": -3}},
    {{"type": "wait", "seconds": 1.5}},
    {{"type": "speak", "text": "Done"}}
  ]
}}

Supported action types:
- launch / open
- click / right_click / double_click
- move
- type
- hotkey
- minimize / maximize / restore / close / focus
- scroll
- wait
- speak (just print message)

Never invent actions outside this list. Always output valid JSON.
"""


# ---------------------------------------------------------------------------
# UWP URI map (highest priority -- these are NOT .exe files, they need URIs)
# Reference: https://learn.microsoft.com/en-us/windows/apps/develop/launch/launch-settings
# ---------------------------------------------------------------------------
UWP_URI_MAP = {
    "settings": "ms-settings:",
    "设置": "ms-settings:",
    "windows settings": "ms-settings:",
    "store": "ms-windows-store:",
    "microsoft store": "ms-windows-store:",
    "商店": "ms-windows-store:",
    "camera": "microsoft.windows.camera:",
    "photos": "ms-photos:",
    "clock": "ms-clock:",
    "calendar": "outlookcal:",
    "mail": "mailto:",
    "maps": "bingmaps:",
}


def call_ai(user_input: str) -> Dict:
    """Query Ollama. Respects the global THINKING_ENABLED toggle."""

    messages = [
        {"role": "system", "content": build_system_prompt(THINKING_ENABLED)},
        {"role": "user", "content": user_input},
    ]

    # Build kwargs, conditionally adding the native `think` parameter.
    # Note: ollama-python >= 0.4.0 supports `think=True/False`.
    # Older versions or non-reasoning models will raise -> we retry without it.
    kwargs = {
        "model": MODEL,
        "messages": messages,
        "options": {"temperature": 0.1},
    }
    if THINKING_ENABLED:
        kwargs["think"] = True
    else:
        kwargs["think"] = False

    try:
        response = ollama.chat(**kwargs)
    except Exception:
        # Fallback: this model / ollama version doesn't support `think=`
        kwargs.pop("think", None)
        response = ollama.chat(**kwargs)

    message = response.get("message", {})

    # Native reasoning models (deepseek-r1, qwen3, …) put their chain-of-thought
    # in message["thinking"]. Print it only when thinking is enabled.
    if THINKING_ENABLED:
        native_thinking = (message.get("thinking") or "").strip()
        if native_thinking:
            print("💭 Thinking:", native_thinking)

    content = (message.get("content") or "").strip()

    # Extract JSON even if model wraps it
    match = re.search(r'\{.*\}', content, re.DOTALL)
    if not match:
        raise ValueError(f"Model did not return JSON:\n{content}")
    return json.loads(match.group(0))


def launch_app(name: str) -> bool:
    """
    Reliably launch an application by name on Windows 10/11.

    Strategy order:
      1. Known UWP URI protocol (settings, store, etc.) -- fast, no console flash.
      2. Direct os.startfile() -- works for .exe names in PATH or full paths.
      3. Win+R run dialog -- universal fallback using Windows search.
    """
    name_clean = name.strip().lower()
    if not name_clean:
        return False

    # --- Strategy 1: UWP URI protocol ---
    if name_clean in UWP_URI_MAP:
        uri = UWP_URI_MAP[name_clean]
        try:
            os.startfile(uri)
            time.sleep(0.6)
            return True
        except Exception:
            try:
                subprocess.run(f'start "" "{uri}"', shell=True, check=True)
                time.sleep(0.6)
                return True
            except Exception:
                pass

    # --- Strategy 2: Direct executable / startfile ---
    exe_aliases = {
        "notepad": "notepad.exe",
        "记事本": "notepad.exe",
        "calc": "calc.exe",
        "calculator": "calc.exe",
        "计算器": "calc.exe",
        "explorer": "explorer.exe",
        "cmd": "cmd.exe",
        "命令提示符": "cmd.exe",
        "powershell": "powershell.exe",
        "paint": "mspaint.exe",
        "画图": "mspaint.exe",
        "mspaint": "mspaint.exe",
        "edge": "msedge.exe",
        "chrome": "chrome.exe",
        "firefox": "firefox.exe",
        "word": "winword.exe",
        "excel": "excel.exe",
        "powerpoint": "powerpnt.exe",
        "code": "code.cmd",
        "vscode": "code.cmd",
        "taskmgr": "taskmgr.exe",
        "任务管理器": "taskmgr.exe",
        "control": "control.exe",
        "控制面板": "control.exe",
    }
    target = exe_aliases.get(name_clean, name_clean)

    try:
        os.startfile(target)
        time.sleep(0.9)
        return True
    except OSError:
        pass

    # --- Strategy 3: Win+R run dialog (universal fallback) ---
    print(f"[*] Trying to launch '{name}' via Win+R ...")
    try:
        pyautogui.hotkey("win", "r")
        time.sleep(0.6)
        pyautogui.write(name, interval=0.05)
        time.sleep(0.3)
        pyautogui.press("enter")
        time.sleep(1.0)
        return True
    except Exception as e:
        print(f"[!] Win+R launch failed: {e}")

    print(f"[!] Could not launch '{name}'")
    return False


def find_window(title_part: str):
    title_part = title_part.lower()
    for w in gw.getAllWindows():
        if title_part in w.title.lower() and w.visible:
            return w
    return None


def execute_actions(actions: List[Dict]):
    for act in actions:
        t = act.get("type", "").lower()

        try:
            if t in ("launch", "open"):
                launch_app(act.get("app", ""))

            elif t == "click":
                x, y = int(act["x"]), int(act["y"])
                pyautogui.click(x, y)

            elif t == "right_click":
                pyautogui.rightClick(int(act["x"]), int(act["y"]))

            elif t == "double_click":
                pyautogui.doubleClick(int(act["x"]), int(act["y"]))

            elif t == "move":
                pyautogui.moveTo(int(act["x"]), int(act["y"]), duration=0.3)

            elif t == "type":
                text = act.get("text", "")
                pyautogui.write(text, interval=0.04)

            elif t == "hotkey":
                keys = act.get("keys", [])
                pyautogui.hotkey(*keys)

            elif t in ("minimize", "maximize", "restore", "close", "focus"):
                win = find_window(act.get("title", ""))
                if not win:
                    print(f"[!] Window not found: {act.get('title')}")
                    continue
                if t == "minimize":
                    win.minimize()
                elif t == "maximize":
                    win.maximize()
                elif t == "restore":
                    win.restore()
                elif t == "close":
                    win.close()
                elif t == "focus":
                    win.activate()

            elif t == "scroll":
                pyautogui.scroll(int(act.get("clicks", -3)))

            elif t == "wait":
                time.sleep(float(act.get("seconds", 1)))

            elif t == "speak":
                print(f"→ {act.get('text', '')}")

            else:
                print(f"[!] Unknown action: {t}")

        except Exception as e:
            print(f"[!] Action failed ({t}): {e}")


def _handle_runtime_command(user: str) -> bool:
    """
    Handle built-in :commands. Returns True if input was consumed.
    """
    global THINKING_ENABLED

    low = user.strip().lower()
    if low in (":think", "/think"):
        print(f"Thinking is currently {'ON' if THINKING_ENABLED else 'OFF'}.")
        return True
    if low in (":think on", "/think on"):
        THINKING_ENABLED = True
        print("Thinking ON.")
        return True
    if low in (":think off", "/think off"):
        THINKING_ENABLED = False
        print("Thinking OFF.")
        return True
    return False


def main():
    print("=" * 60)
    print(f"  Offline Desktop Agent  |  model: {MODEL}")
    print(f"  Thinking: {'ON' if THINKING_ENABLED else 'OFF'}"
          f"   (toggle with :think on / :think off)")
    print("  Type natural language or commands (exit / quit to stop)")
    print("=" * 60)

    while True:
        try:
            user = input("\nagent> ").strip()
            if not user:
                continue
            if user.lower() in ("exit", "quit", "q"):
                print("Bye.")
                break

            # Built-in runtime commands (:think ...)
            if _handle_runtime_command(user):
                continue

            print("… thinking …")
            plan = call_ai(user)

            # Only show the JSON's "thought" field when thinking is enabled
            if THINKING_ENABLED and plan.get("thought"):
                print("Thought:", plan["thought"])

            actions = plan.get("actions", [])
            if not actions:
                print("No actions returned.")
                continue

            print(f"Executing {len(actions)} action(s)…")
            execute_actions(actions)
            print("Done.")

        except KeyboardInterrupt:
            print("\nInterrupted.")
            break
        except Exception as e:
            print(f"[Error] {e}")


if __name__ == "__main__":
    main()
