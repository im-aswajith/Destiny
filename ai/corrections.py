"""
Post-processing corrections for AI-generated action plans
(settings navigation, screenshots, ai_fix).
"""
import re
from pathlib import Path
from typing import Any, Dict, Optional

from config import (
    APP_WINDOW_TITLES,
    SETTINGS_PAGE_KEYWORDS,
    UNAMBIGUOUS_APPS,
)


def _fix_settings_plan(plan: Dict[str, Any], user_input: str) -> Dict[str, Any]:
    if not user_input or not isinstance(plan, dict):
        return plan
    actions = plan.get("actions")
    if not isinstance(actions, list):
        return plan

    low = user_input.lower()
    if "settings" not in low and "设置" not in low:
        return plan

    matches = []
    for kw, page in SETTINGS_PAGE_KEYWORDS.items():
        if kw in low:
            matches.append((len(kw), page))
    if not matches:
        return plan
    matches.sort(reverse=True)
    matched_page = matches[0][1]

    if matched_page in ("settings", "windows settings"):
        return plan

    has_ctrl_f = False
    for act in actions:
        if isinstance(act, dict) and (act.get("type") or "").lower() == "hotkey":
            keys = [k.lower() for k in (act.get("keys") or [])]
            if "ctrl" in keys and "f" in keys:
                has_ctrl_f = True
                break

    if has_ctrl_f:
        print(f"    [fix] ctrl+f pattern detected -> replacing with launch {matched_page}")
        plan["actions"] = [
            {"type": "launch", "app": matched_page},
            {"type": "wait", "seconds": 1.5},
        ]
        return plan

    for act in actions:
        if isinstance(act, dict) and (act.get("type") or "").lower() in ("launch", "open"):
            app = (act.get("app") or "").strip().lower()
            if app in ("settings", "windows settings", "设置"):
                print(f"    [fix] launch 'settings' -> launch '{matched_page}'")
                act["app"] = matched_page
                break

    return plan


def _resolve_screenshot_path(p: Optional[str]) -> Path:
    """Used by both corrections and the screenshot feature."""
    import time
    default_name = f"screen_{int(time.time())}.png"
    if p is None or not str(p).strip():
        return Path.home() / "Desktop" / default_name
    s = str(p).strip()
    low = s.lower().rstrip("\\/")
    folder_map = {
        "desktop": Path.home() / "Desktop",
        "桌面": Path.home() / "Desktop",
        "documents": Path.home() / "Documents",
        "文档": Path.home() / "Documents",
        "downloads": Path.home() / "Downloads",
        "下载": Path.home() / "Downloads",
        "pictures": Path.home() / "Pictures",
        "图片": Path.home() / "Pictures",
    }
    if low in folder_map:
        return folder_map[low] / default_name
    try:
        pp = Path(s)
    except Exception:
        return Path.home() / "Desktop" / default_name
    if s.endswith("/") or s.endswith("\\"):
        return pp / default_name
    if not pp.suffix:
        return pp / default_name
    return pp


def _fix_screenshot_plan(plan: Dict[str, Any], user_input: str) -> Dict[str, Any]:
    if not isinstance(plan, dict):
        return plan
    actions = plan.get("actions")
    if not isinstance(actions, list):
        return plan

    shot_indices = [
        i for i, a in enumerate(actions)
        if isinstance(a, dict) and (a.get("type") or "").lower() == "screenshot"
    ]
    if not shot_indices:
        return plan

    low = (user_input or "").lower()
    folder = None
    if "desktop" in low or "桌面" in low:
        folder = Path.home() / "Desktop"
    elif "documents" in low or "文档" in low:
        folder = Path.home() / "Documents"
    elif "downloads" in low or "下载" in low:
        folder = Path.home() / "Downloads"
    elif "pictures" in low or "图片" in low:
        folder = Path.home() / "Pictures"

    import time
    for i in shot_indices:
        shot = actions[i]
        p = (shot.get("path") or "").strip()
        needs_name = (not p) or (not Path(p).suffix)
        if needs_name:
            ts_name = f"screen_{int(time.time())}.png"
            if folder is not None:
                shot["path"] = str(folder / ts_name)
            elif p:
                try:
                    shot["path"] = str(Path(p) / ts_name)
                except Exception:
                    shot["path"] = str(Path.home() / "Desktop" / ts_name)
            else:
                shot["path"] = str(Path.home() / "Desktop" / ts_name)

    new_actions = []
    first_shot = min(shot_indices)
    for i, a in enumerate(actions):
        if isinstance(a, dict) and (a.get("type") or "").lower() == "save_as" and i > first_shot:
            nm = (a.get("name") or a.get("filename") or "").strip()
            if not nm:
                print("    [fix] dropping save_as with missing name after screenshot")
                continue
        new_actions.append(a)

    plan["actions"] = new_actions
    return plan


def _detect_fix_mode(low: str) -> str:
    if any(k in low for k in (
        "code", "syntax", "debug", "bug", "script", "program",
        "function", "class", "variable", "python", "javascript",
        "html", "css", "java", "c++", "c#", "rust", "golang",
    )):
        return "code"
    if any(k in low for k in ("professional", "formal", "polish", "business", "official")):
        return "professional"
    if any(k in low for k in ("concise", "shorter", "shorten", "summarize", "summary")):
        return "concise"
    if any(k in low for k in ("expand", "elaborate", "longer", "more detail", "detailed")):
        return "expand"
    if any(k in low for k in ("grammar", "spelling", "typo", "punctuation", "correct")):
        return "grammar"
    return "auto"


def _detect_target_app(low: str) -> Optional[str]:
    no_override_phrases = (
        "current screen", "current window", "active window",
        "current app", "in this window", "in this app",
        "in the current", "in this screen", "this window",
        "this document", "this text", "this note", "this file",
        "this tab", "this editor", "the open window",
        "the open document", "the active window", "here",
    )
    for phrase in no_override_phrases:
        if phrase in low:
            return None

    app_lookup = {}
    for key, titles in APP_WINDOW_TITLES.items():
        app_lookup[key] = key
        for t in titles:
            if t and len(t) >= 3:
                app_lookup[t] = key

    pattern = r'\b(?:in|on|from)\s+(?:the\s+)?((?:[a-z0-9._+-]+\s*){1,4})'
    for m in re.finditer(pattern, low):
        candidate = m.group(1).strip()
        if not candidate:
            continue
        for name in sorted(app_lookup.keys(), key=len, reverse=True):
            if len(name) >= 3 and name in candidate:
                return app_lookup[name]

    for name in sorted(UNAMBIGUOUS_APPS, key=len, reverse=True):
        if re.search(r'\b' + re.escape(name) + r'\b', low):
            return app_lookup.get(name, name)

    return None


def _fix_ai_fix_plan(plan: Dict[str, Any], user_input: str) -> Dict[str, Any]:
    if not user_input or not isinstance(plan, dict):
        return plan
    actions = plan.get("actions")
    if not isinstance(actions, list):
        return plan

    low = user_input.lower()

    verbs_nouns = [
        ("fix", ["grammar", "spelling", "typo", "punctuation", "error",
                 "errors", "code", "syntax", "bug", "bugs", "text",
                 "writing", "document", "paragraph", "sentence", "screen",
                 "window", "content", "mistake", "mistakes"]),
        ("make", ["professional", "formal", "polished", "concise"]),
        ("rewrite", []),
        ("proofread", []),
        ("polish", []),
        ("improve", ["text", "writing", "grammar", "message", "email",
                     "document", "sentence", "paragraph"]),
        ("correct", ["grammar", "spelling", "typo", "error", "text"]),
        ("reformat", []),
    ]
    triggered = False
    for verb, nouns in verbs_nouns:
        if verb in low:
            if not nouns or any(n in low for n in nouns):
                triggered = True
                break
    if not triggered:
        return plan

    mode = _detect_fix_mode(low)
    target_app = _detect_target_app(low)

    if any(isinstance(a, dict) and (a.get("type") or "").lower() == "ai_fix" for a in actions):
        for a in actions:
            if isinstance(a, dict) and (a.get("type") or "").lower() == "ai_fix":
                if not (a.get("mode") or "").strip():
                    a["mode"] = mode
                if target_app and not (a.get("app") or "").strip():
                    a["app"] = target_app
        return plan

    new_action = {"type": "ai_fix", "mode": mode}
    if target_app:
        new_action["app"] = target_app
    print(
        f"    [fix] replacing manual plan with ai_fix (mode={mode}"
        + (f", app={target_app}" if target_app else "")
        + ")"
    )
    plan["actions"] = [new_action]
    return plan
