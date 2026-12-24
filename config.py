"""
Global configuration, constants and shared settings for the offline Windows desktop agent.
"""
from pathlib import Path

# ---------------------------------------------------------------------------
# Model & runtime
# ---------------------------------------------------------------------------
MODEL = "lfm3:1.7b"
THINKING_ENABLED = False
MAX_JSON_RETRIES = 2
SAFE_SHELL = True

# ---------------------------------------------------------------------------
# File search defaults
# ---------------------------------------------------------------------------
DEFAULT_SEARCH_ROOTS = [
    str(Path.home()),
    str(Path.home() / "Desktop"),
    str(Path.home() / "Documents"),
    str(Path.home() / "Downloads"),
    str(Path.home() / "Pictures"),
]
MAX_SEARCH_RESULTS = 12
MAX_SEARCH_DEPTH = 6

# ---------------------------------------------------------------------------
# pyautogui safety (applied once at import time in mouse_keyboard)
# ---------------------------------------------------------------------------
PYAUTOGUI_FAILSAFE = True
PYAUTOGUI_PAUSE = 0.12

# ---------------------------------------------------------------------------
# Application window title patterns
# ---------------------------------------------------------------------------
APP_WINDOW_TITLES = {
    "notepad": ["notepad", "记事本"],
    "记事本": ["notepad", "记事本"],
    "notepad++": ["notepad++"],
    "vscode": ["visual studio code", "vscode"],
    "vs code": ["visual studio code", "vscode"],
    "visual studio code": ["visual studio code", "vscode"],
    "word": ["microsoft word", "winword", " - word"],
    "microsoft word": ["microsoft word", "winword", " - word"],
    "ms word": ["microsoft word", "winword", " - word"],
    "excel": ["microsoft excel", " - excel"],
    "microsoft excel": ["microsoft excel", " - excel"],
    "powerpoint": ["microsoft powerpoint", " - powerpoint"],
    "microsoft powerpoint": ["microsoft powerpoint", " - powerpoint"],
    "chrome": ["google chrome", " - chrome"],
    "google chrome": ["google chrome", " - chrome"],
    "firefox": ["mozilla firefox", " - firefox"],
    "mozilla firefox": ["mozilla firefox", " - firefox"],
    "edge": ["microsoft edge", " - edge"],
    "microsoft edge": ["microsoft edge", " - edge"],
    "wordpad": ["wordpad", "写字板"],
    "写字板": ["wordpad", "写字板"],
    "sublime": ["sublime text"],
    "sublime text": ["sublime text"],
    "atom": [" - atom"],
    "pycharm": ["pycharm"],
    "intellij": ["intellij"],
    "outlook": ["outlook"],
    "onenote": ["onenote"],
    "teams": ["microsoft teams", " - teams"],
    "slack": ["slack"],
    "discord": ["discord"],
    "whatsapp": ["whatsapp"],
    "telegram": ["telegram"],
    "notion": ["notion"],
    "obsidian": ["obsidian"],
    "typora": ["typora"],
    "acrobat": ["adobe acrobat", "acrobat"],
    "pdf": ["adobe acrobat", "acrobat", ".pdf"],
    "pdf editor": ["adobe acrobat", "acrobat", ".pdf"],
    "pdf reader": ["adobe acrobat", "acrobat", ".pdf"],
    "explorer": ["file explorer"],
    "file explorer": ["file explorer"],
    "terminal": ["windows terminal", "wt.exe"],
    "windows terminal": ["windows terminal", "wt.exe"],
    "cmd": ["cmd.exe", "命令提示符"],
    "powershell": ["windows powershell", "powershell"],
}

UNAMBIGUOUS_APPS = {
    "notepad", "记事本", "notepad++",
    "vscode", "vs code", "visual studio code",
    "wordpad", "写字板", "sublime", "sublime text", "pycharm", "intellij",
    "chrome", "google chrome", "firefox", "mozilla firefox",
    "microsoft edge", "edge",
    "outlook", "onenote", "teams", "slack", "discord",
    "whatsapp", "telegram", "notion", "obsidian", "typora",
    "acrobat", "adobe acrobat", "pdf editor", "pdf reader",
    "file explorer",
}

# ---------------------------------------------------------------------------
# AI fix / edit modes
# ---------------------------------------------------------------------------
FIX_MODE_PROMPTS = {
    "grammar": (
        "You are a careful copy editor. Fix every spelling, grammar, and "
        "punctuation mistake in the text provided by the user. Improve "
        "clarity and readability where it is obviously needed. Do NOT change "
        "the meaning, do NOT add new content, do NOT remove content. "
        "Preserve the original formatting (line breaks, indentation, paragraphs). "
        "Return ONLY the corrected text. Do not include explanations, comments, "
        "markdown fences, or quotes. If nothing needs fixing, return the text unchanged."
    ),
    "professional": (
        "You are a professional editor. Rewrite the user's text in a clear, "
        "professional, formal tone suitable for business or official documents. "
        "Fix all spelling, grammar, and punctuation mistakes. Improve sentence "
        "structure for flow and clarity. Preserve the original meaning and key "
        "facts. Preserve approximate formatting (paragraphs, lists). "
        "Return ONLY the rewritten text. Do not include explanations, comments, "
        "markdown fences, or quotes."
    ),
    "code": (
        "You are an expert programmer. Fix all syntax errors, typos, and obvious "
        "logic bugs in the code provided by the user. Preserve the original "
        "programming language, style, structure, and functionality. Do not "
        "refactor unnecessarily, do not add features, and do not add comments or "
        "explanations. Return ONLY the corrected code. Do not include explanations, "
        "comments, markdown fences, or quotes. If the code is already correct, "
        "return it unchanged."
    ),
    "concise": (
        "You are a skilled editor. Rewrite the user's text to be more concise "
        "while preserving the meaning. Fix all spelling, grammar, and punctuation "
        "mistakes. Remove redundant words and phrases. Keep it short and clear. "
        "Return ONLY the result. Do not include explanations, comments, "
        "markdown fences, or quotes."
    ),
    "expand": (
        "You are a skilled writer. Expand the user's text to be more detailed "
        "and thorough while preserving the meaning and tone. Fix all spelling, "
        "grammar, and punctuation mistakes. Return ONLY the result. Do not include "
        "explanations, comments, markdown fences, or quotes."
    ),
    "auto": (
        "You are a careful editor. Fix any spelling, grammar, or punctuation "
        "mistakes in the user's text. If the text is code, also fix syntax errors "
        "and obvious logic bugs. If the text seems informal, keep it informal. "
        "If it is formal, keep it formal. Preserve the original meaning, language "
        "(e.g. Python, JavaScript, English, Chinese), and approximate formatting. "
        "Return ONLY the corrected text. Do not include explanations, comments, "
        "markdown fences, or quotes."
    ),
}

# ---------------------------------------------------------------------------
# Windows Settings (UWP) URI map
# ---------------------------------------------------------------------------
UWP_URI_MAP = {
    "settings": "ms-settings:",
    "windows settings": "ms-settings:",
    "设置": "ms-settings:",

    "privacy": "ms-settings:privacy",
    "privacy settings": "ms-settings:privacy",
    "隐私": "ms-settings:privacy",
    "privacy general": "ms-settings:privacy-general",
    "general privacy": "ms-settings:privacy-general",
    "privacy location": "ms-settings:privacy-location",
    "location": "ms-settings:privacy-location",
    "location privacy": "ms-settings:privacy-location",
    "privacy camera": "ms-settings:privacy-webcam",
    "camera privacy": "ms-settings:privacy-webcam",
    "webcam": "ms-settings:privacy-webcam",
    "privacy microphone": "ms-settings:privacy-microphone",
    "microphone": "ms-settings:privacy-microphone",
    "microphone privacy": "ms-settings:privacy-microphone",
    "privacy speech": "ms-settings:privacy-speech",
    "speech": "ms-settings:privacy-speech",
    "privacy inking": "ms-settings:privacy-inking",
    "inking": "ms-settings:privacy-inking",
    "privacy notifications": "ms-settings:privacy-notifications",
    "privacy activity": "ms-settings:privacy-activityhistory",
    "activity history": "ms-settings:privacy-activityhistory",
    "privacy diagnostics": "ms-settings:privacy-feedback",
    "diagnostics": "ms-settings:privacy-feedback",
    "privacy advertising": "ms-settings:privacy-advertisingid",
    "advertising id": "ms-settings:privacy-advertisingid",
    "privacy general permissions": "ms-settings:privacy-general",

    "display": "ms-settings:display",
    "sound": "ms-settings:sound",
    "notifications": "ms-settings:notifications",
    "focus assist": "ms-settings:quiethours",
    "power": "ms-settings:powersleep",
    "power sleep": "ms-settings:powersleep",
    "sleep": "ms-settings:powersleep",
    "battery": "ms-settings:batterysaver",
    "storage": "ms-settings:storagesense",
    "tablet": "ms-settings:tabletmode",
    "multitasking": "ms-settings:multitasking",
    "projecting": "ms-settings:project",
    "project": "ms-settings:project",
    "clipboard": "ms-settings:clipboard",
    "remote desktop": "ms-settings:remotedesktop",
    "about": "ms-settings:about",

    "network": "ms-settings:network",
    "network status": "ms-settings:network-status",
    "wifi": "ms-settings:network-wifi",
    "wi-fi": "ms-settings:network-wifi",
    "ethernet": "ms-settings:network-ethernet",
    "vpn": "ms-settings:network-vpn",
    "airplane mode": "ms-settings:network-airplanemode",
    "proxy": "ms-settings:network-proxy",
    "dial-up": "ms-settings:network-dialup",
    "mobile hotspot": "ms-settings:network-mobilehotspot",
    "bluetooth": "ms-settings:bluetooth",
    "bluetooth and devices": "ms-settings:bluetooth",

    "apps": "ms-settings:appsfeatures",
    "apps features": "ms-settings:appsfeatures",
    "apps & features": "ms-settings:appsfeatures",
    "installed apps": "ms-settings:appsfeatures",
    "default apps": "ms-settings:defaultapps",
    "startup apps": "ms-settings:startupapps",
    "optional features": "ms-settings:optionalfeatures",

    "accounts": "ms-settings:yourinfo",
    "your info": "ms-settings:yourinfo",
    "your info accounts": "ms-settings:yourinfo",
    "email accounts": "ms-settings:emailandaccounts",
    "email & accounts": "ms-settings:emailandaccounts",
    "sign-in options": "ms-settings:signinoptions",
    "sign in options": "ms-settings:signinoptions",
    "other users": "ms-settings:otherusers",
    "family": "ms-settings:family-group",
    "sync settings": "ms-settings:sync",
    "work access": "ms-settings:workplace",

    "time": "ms-settings:dateandtime",
    "date and time": "ms-settings:dateandtime",
    "date & time": "ms-settings:dateandtime",
    "language": "ms-settings:regionlanguage",
    "region": "ms-settings:regionlanguage",
    "region language": "ms-settings:regionlanguage",

    "gaming": "ms-settings:gaming-gamebar",
    "game bar": "ms-settings:gaming-gamebar",
    "game mode": "ms-settings:gaming-gamemode",
    "captures": "ms-settings:gaming-gamedvr",

    "accessibility": "ms-settings:easeofaccess",
    "ease of access": "ms-settings:easeofaccess",
    "narrator": "ms-settings:easeofaccess-narrator",
    "magnifier": "ms-settings:easeofaccess-magnifier",
    "high contrast": "ms-settings:easeofaccess-highcontrast",
    "closed captions": "ms-settings:easeofaccess-closedcaption",

    "keyboard": "ms-settings:typing",
    "typing": "ms-settings:typing",
    "mouse": "ms-settings:mousetouchpad",
    "touchpad": "ms-settings:mousetouchpad",
    "mouse and touchpad": "ms-settings:mousetouchpad",

    "personalization": "ms-settings:personalization",
    "background": "ms-settings:personalization-background",
    "colors": "ms-settings:personalization-colors",
    "themes": "ms-settings:themes",
    "lock screen": "ms-settings:lockscreen",
    "taskbar": "ms-settings:taskbar",
    "start": "ms-settings:personalization-start",

    "update": "ms-settings:windowsupdate",
    "windows update": "ms-settings:windowsupdate",
    "security": "ms-settings:windowsdefender",
    "windows security": "ms-settings:windowsdefender",
    "defender": "ms-settings:windowsdefender",
    "firewall": "ms-settings:windowsdefender",
    "recovery": "ms-settings:recovery",
    "activation": "ms-settings:activation",
    "find my device": "ms-settings:findmydevice",
    "developers": "ms-settings:developers",
    "for developers": "ms-settings:developers",

    "search": "ms-settings:search",
    "search permissions": "ms-settings:search-permissions",
    "search windows": "ms-settings:search",

    "store": "ms-windows-store:",
    "microsoft store": "ms-windows-store:",
    "商店": "ms-windows-store:",
    "camera": "microsoft.windows.camera:",
    "photos": "ms-photos:",
    "clock": "ms-clock:",
    "calendar": "outlookcal:",
    "mail": "mailto:",
    "maps": "bingmaps:",
    "calculator": "calculator:",
    "calc": "calculator:",
    "weather": "msnweather:",
}

# ---------------------------------------------------------------------------
# Classic executable aliases
# ---------------------------------------------------------------------------
EXE_ALIASES = {
    "notepad": "notepad.exe",
    "记事本": "notepad.exe",
    "calc": "calc.exe",
    "calculator": "calc.exe",
    "计算器": "calc.exe",
    "explorer": "explorer.exe",
    "file explorer": "explorer.exe",
    "cmd": "cmd.exe",
    "命令提示符": "cmd.exe",
    "powershell": "powershell.exe",
    "pwsh": "pwsh.exe",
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
    "visual studio code": "code.cmd",
    "taskmgr": "taskmgr.exe",
    "task manager": "taskmgr.exe",
    "任务管理器": "taskmgr.exe",
    "control": "control.exe",
    "控制面板": "control.exe",
    "snipping tool": "SnippingTool.exe",
    "terminal": "wt.exe",
    "windows terminal": "wt.exe",
}

# ---------------------------------------------------------------------------
# Settings page keyword → canonical page name (for plan correction)
# ---------------------------------------------------------------------------
SETTINGS_PAGE_KEYWORDS = {
    "privacy general": "privacy general",
    "privacy location": "privacy location",
    "location privacy": "privacy location",
    "privacy camera": "privacy camera",
    "camera privacy": "privacy camera",
    "privacy microphone": "privacy microphone",
    "microphone privacy": "privacy microphone",
    "privacy speech": "privacy speech",
    "speech privacy": "privacy speech",
    "privacy inking": "privacy inking",
    "inking privacy": "privacy inking",
    "privacy notifications": "privacy notifications",
    "privacy activity": "privacy activity",
    "activity history": "privacy activity",
    "privacy diagnostics": "privacy diagnostics",
    "privacy advertising": "privacy advertising",
    "advertising id": "privacy advertising",
    "privacy": "privacy",
    "隐私": "privacy",
    "windows update": "windows update",
    "windows security": "windows security",
    "installed apps": "installed apps",
    "apps features": "apps features",
    "apps & features": "apps features",
    "default apps": "default apps",
    "startup apps": "startup apps",
    "optional features": "optional features",
    "bluetooth and devices": "bluetooth",
    "bluetooth": "bluetooth",
    "wi-fi": "wifi",
    "wifi": "wifi",
    "ethernet": "ethernet",
    "airplane mode": "airplane mode",
    "mobile hotspot": "mobile hotspot",
    "vpn": "vpn",
    "proxy": "proxy",
    "network status": "network status",
    "network": "network",
    "focus assist": "focus assist",
    "power sleep": "power sleep",
    "power": "power",
    "battery": "battery",
    "storage": "storage",
    "multitasking": "multitasking",
    "remote desktop": "remote desktop",
    "clipboard": "clipboard",
    "display": "display",
    "sound": "sound",
    "notifications": "notifications",
    "about": "about",
    "accounts": "accounts",
    "your info": "your info",
    "email accounts": "email accounts",
    "email & accounts": "email accounts",
    "sign-in options": "sign-in options",
    "sign in options": "sign-in options",
    "other users": "other users",
    "family": "family",
    "sync settings": "sync settings",
    "work access": "work access",
    "date and time": "date and time",
    "date & time": "date and time",
    "time": "time",
    "region language": "region language",
    "language": "language",
    "region": "region",
    "gaming": "gaming",
    "game bar": "game bar",
    "game mode": "game mode",
    "captures": "captures",
    "accessibility": "accessibility",
    "ease of access": "accessibility",
    "narrator": "narrator",
    "magnifier": "magnifier",
    "high contrast": "high contrast",
    "closed captions": "closed captions",
    "keyboard": "keyboard",
    "typing": "keyboard",
    "touchpad": "touchpad",
    "mouse and touchpad": "mouse",
    "mouse": "mouse",
    "personalization": "personalization",
    "background": "background",
    "colors": "colors",
    "themes": "themes",
    "lock screen": "lock screen",
    "taskbar": "taskbar",
    "security": "security",
    "defender": "defender",
    "firewall": "firewall",
    "recovery": "recovery",
    "activation": "activation",
    "developers": "developers",
    "for developers": "developers",
    "search permissions": "search permissions",
    "search": "search",
    "camera": "camera privacy",
    "webcam": "camera privacy",
    "microphone": "microphone privacy",
    "location": "privacy location",
    "speech": "privacy speech",
    "apps": "apps",
}

# ---------------------------------------------------------------------------
# Dangerous PowerShell / shell patterns (blocked when SAFE_SHELL is True)
# ---------------------------------------------------------------------------
DANGEROUS_PATTERNS = [
    r"\bRemove-Item\b.*-Recurse",
    r"\bFormat-Volume\b",
    r"\bClear-Disk\b",
    r"\bStop-Computer\b",
    r"\bRestart-Computer\b",
    r"\bRemove-Computer\b",
    r"rm\s+-rf",
    r"del\s+/s",
    r"format\s+[a-z]:",
]
