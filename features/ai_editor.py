"""
AI-powered grammar / code / style correction of the currently active window.
"""
import time
from typing import Dict, Any, Optional

import ollama
import pyautogui

import config
from config import MODEL, FIX_MODE_PROMPTS, APP_WINDOW_TITLES, EXE_ALIASES
from automation.clipboard import clipboard_set, clipboard_get
from automation.windows import safe_activate, active_window_title, is_terminal_window
from automation.applications import launch_app


def _llm_fix(text: str, mode: str, extra: str = "") -> str:
    sys_prompt = FIX_MODE_PROMPTS.get(mode, FIX_MODE_PROMPTS["auto"])
    if extra:
        sys_prompt = sys_prompt + " Additional instructions: " + extra
    messages = [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": text},
    ]
    kwargs = {
        "model": MODEL,
        "messages": messages,
        "options": {"temperature": 0.1, "num_predict": 4096},
    }
    if config.THINKING_ENABLED:
        kwargs["think"] = True
    response = None
    try:
        response = ollama.chat(**kwargs)
    except Exception:
        kwargs.pop("think", None)
        response = ollama.chat(**kwargs)
    content = ((response.get("message") or {}).get("content") or "").strip()
    if content.startswith("```"):
        lines = content.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        content = "\n".join(lines)
    return content


def _capture_active_text() -> str:
    try:
        pyautogui.hotkey("ctrl", "a")
        time.sleep(0.25)
        pyautogui.hotkey("ctrl", "c")
        time.sleep(0.6)
        return clipboard_get()
    except Exception:
        return ""


def _activate_app_window(app_key: str) -> bool:
    candidates = APP_WINDOW_TITLES.get(app_key)
    if not candidates:
        exe = EXE_ALIASES.get(app_key, "")
        if exe:
            base = exe.replace(".exe", "").replace(".cmd", "")
            candidates = [base, app_key]
        else:
            candidates = [app_key]

    def find_matching():
        try:
            import pygetwindow as gw
            for w in gw.getAllWindows():
                if not w.visible:
                    continue
                t = (w.title or "").strip().lower()
                if not t:
                    continue
                for cand in candidates:
                    if cand and cand in t:
                        return w
        except Exception:
            pass
        return None

    win = find_matching()
    if win:
        if safe_activate(win):
            print(f"    [ai_fix] activated: {win.title}")
            time.sleep(0.3)
            return True

    print(f"    [ai_fix] '{app_key}' window not found; trying to launch...")
    if launch_app(app_key):
        time.sleep(1.5)
        win = find_matching()
        if win:
            if safe_activate(win):
                print(f"    [ai_fix] launched and activated: {win.title}")
                time.sleep(0.3)
                return True

    return False


def do_ai_fix(act: Dict[str, Any]):
    mode = (act.get("mode") or "auto").lower().strip()
    if mode not in FIX_MODE_PROMPTS:
        mode = "auto"
    extra = str(act.get("instructions") or "").strip()
    app_key = (act.get("app") or "").strip().lower()

    if app_key:
        if not _activate_app_window(app_key):
            print(f"    [!] ai_fix: could not find or launch '{app_key}'")
            return

    prev_clip = clipboard_get()
    print(f"    [ai_fix] mode={mode}" + (f" app={app_key}" if app_key else ""))
    try:
        original = _capture_active_text()
        if not original or not original.strip():
            print("    [!] ai_fix: no text captured from active window")
            return
        if len(original) > 8000:
            print(f"    [!] ai_fix: content too long ({len(original)} chars); refusing")
            return
        print(f"    [ai_fix] captured {len(original)} chars from active window")
        fixed = _llm_fix(original, mode, extra)
        if not fixed or not fixed.strip():
            print("    [!] ai_fix: model returned empty; aborting")
            return
        if fixed.strip() == original.strip():
            print("    [ai_fix] no changes needed; content left untouched")
            return
        print(f"    [ai_fix] {len(fixed)} chars corrected")
        if is_terminal_window():
            print("    [!] ai_fix: active window looks like a terminal; "
                  "NOT pasting to avoid executing commands")
            print("    [ai_fix] corrected text (not pasted):")
            for line in fixed.splitlines()[:40]:
                print(f"      {line}")
            return
        clipboard_set(fixed)
        time.sleep(0.2)
        pyautogui.hotkey("ctrl", "a")
        time.sleep(0.25)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.5)
        print("    [ai_fix] replaced content in active window")
    except Exception as e:
        print(f"    [!] ai_fix failed: {e}")
    finally:
        time.sleep(0.3)
        try:
            if prev_clip != "":
                clipboard_set(prev_clip)
        except Exception:
            pass


def do_read_current(act: Dict[str, Any]):
    app_key = (act.get("app") or "").strip().lower()
    if app_key:
        if not _activate_app_window(app_key):
            print(f"    [!] read_current: could not find or launch '{app_key}'")
            return

    prev_clip = clipboard_get()
    try:
        text = _capture_active_text()
        title = active_window_title()
        if text:
            lines = text.splitlines()
            print(f"    [read_current] active window: {title or '(unknown)'}")
            print(f"    [read_current] {len(text)} chars, {len(lines)} lines:")
            for line in lines[:30]:
                print(f"      {line}")
            if len(lines) > 30:
                print(f"      ... ({len(lines) - 30} more lines)")
        else:
            print("    [read_current] no text found in active window")
    except Exception as e:
        print(f"    [!] read_current failed: {e}")
    finally:
        time.sleep(0.2)
        try:
            if prev_clip != "":
                clipboard_set(prev_clip)
        except Exception:
            pass
