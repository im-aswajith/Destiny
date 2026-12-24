"""
Ollama requests and high-level action planning.
"""
import time
from typing import Any, Dict

import ollama
import pyautogui
import pygetwindow as gw

import config
from config import MODEL, MAX_JSON_RETRIES
from ai.prompts import build_system_prompt
from ai.json_parser import extract_json
from ai.corrections import (
    _fix_settings_plan,
    _fix_screenshot_plan,
    _fix_ai_fix_plan,
)


def get_desktop_state() -> str:
    try:
        w, h = pyautogui.size()
        mx, my = pyautogui.position()
    except Exception:
        w = h = mx = my = 0

    windows = []
    try:
        for win in gw.getAllWindows():
            try:
                if win.visible and (win.title or "").strip():
                    windows.append(
                        f'  - "{win.title}"  ({win.left},{win.top} {win.width}x{win.height})'
                    )
            except Exception:
                continue
    except Exception:
        pass

    windows_txt = "\n".join(windows[:18]) if windows else "  (none detected)"
    return (
        f"Screen: {w}x{h}\n"
        f"Mouse: ({mx},{my})\n"
        f"Visible windows:\n{windows_txt}"
    )


def call_ai(user_input: str) -> Dict[str, Any]:
    state = get_desktop_state()
    full_user = (
        f"CURRENT DESKTOP STATE:\n{state}\n\n"
        f"USER REQUEST:\n{user_input}"
    )

    thinking = config.THINKING_ENABLED
    messages = [
        {"role": "system", "content": build_system_prompt(thinking)},
        {"role": "user", "content": full_user},
    ]

    base_kwargs = {
        "model": MODEL,
        "options": {
            "temperature": 0.05,
            "num_predict": 2048,
        },
    }

    last_err = None
    for attempt in range(MAX_JSON_RETRIES + 1):
        kwargs = dict(base_kwargs)
        kwargs["messages"] = list(messages)
        if thinking:
            kwargs["think"] = True
        else:
            kwargs["think"] = False

        response = None
        try:
            try:
                response = ollama.chat(**kwargs)
            except Exception:
                kwargs.pop("think", None)
                response = ollama.chat(**kwargs)

            message = response.get("message", {}) or {}

            if thinking:
                native = (message.get("thinking") or "").strip()
                if native:
                    print("Thinking:", native[:800])

            content = (message.get("content") or "").strip()
            plan = extract_json(content)
            if not isinstance(plan, dict) or "actions" not in plan:
                raise ValueError("JSON missing 'actions' key")
            plan = _fix_settings_plan(plan, user_input)
            plan = _fix_screenshot_plan(plan, user_input)
            plan = _fix_ai_fix_plan(plan, user_input)
            return plan

        except Exception as e:
            last_err = e
            print(f"[!] JSON parse attempt {attempt + 1} failed: {e}")
            bad = ""
            if response is not None:
                try:
                    bad = (response.get("message", {}) or {}).get("content", "") or ""
                except Exception:
                    bad = ""
            if bad:
                messages.append({"role": "assistant", "content": bad})
                messages.append({
                    "role": "user",
                    "content": (
                        f"Your previous reply was invalid ({e}). "
                        "Reply again with ONLY a single valid JSON object matching the schema. "
                        "The top-level object MUST contain an 'actions' ARRAY. "
                        "No markdown, no extra text. Every string must be on one line; "
                        "escape newlines as \\n inside strings. "
                        "REMINDER: for settings navigation, use launch with the SPECIFIC page name "
                        "(e.g. 'privacy', 'apps', 'bluetooth'), NEVER 'settings'. "
                        "For screenshots, give path ending in .png and NEVER follow with save_as. "
                        "For fix/grammar/rewrite requests, emit ai_fix with the right mode "
                        "and an 'app' field if the user mentioned a specific application."
                    ),
                })
            time.sleep(0.3)

    raise ValueError(f"Model failed to produce valid JSON after retries: {last_err}")
