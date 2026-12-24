import os
import sys
import time
import subprocess
import json
import re
import shutil
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime

import ollama
import pyautogui
import pygetwindow as gw
from pynput.keyboard import Key, Controller as KeyboardController
from pynput.mouse import Button, Controller as MouseController

MODEL = "lfm3:1.7b"
THINKING_ENABLED = False
MAX_JSON_RETRIES = 2
DEFAULT_SEARCH_ROOTS = [
    str(Path.home()),
    str(Path.home() / "Desktop"),
    str(Path.home() / "Documents"),
    str(Path.home() / "Downloads"),
    str(Path.home() / "Pictures"),
]
MAX_SEARCH_RESULTS = 12
MAX_SEARCH_DEPTH = 6
SAFE_SHELL = True

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.12

kb = KeyboardController()
mouse = MouseController()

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
    "wordpad": ["wordpad", "写字板"],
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


def build_system_prompt(thinking: bool) -> str:
    thought_line = '  "thought": "one short sentence of reasoning",\n' if thinking else ""
    return f"""You are a precise offline Windows desktop agent.
You control mouse, keyboard, windows and files.
You MUST reply with ONLY a single valid JSON object. No markdown, no extra text.

The response MUST ALWAYS be an object with an "actions" ARRAY at the top level.
Even if you have nothing to do, return {{"actions":[{{"type":"speak","text":"..."}}]}}.
NEVER return an object without "actions". NEVER return a bare string or array.

Exact required schema (copy this structure):
{{
{thought_line}  "actions": [
    {{"type":"...", ...}},
    {{"type":"...", ...}}
  ]
}}

Supported action types (use ONLY these):

WINDOW / APP
- launch / open          {{"type":"launch","app":"notepad"}}
- focus                 {{"type":"focus","title":"Untitled - Notepad"}}
- minimize / maximize / restore / close
- move_window           {{"type":"move_window","title":"...","x":100,"y":100}}
- resize_window         {{"type":"resize_window","title":"...","width":800,"height":600}}

MOUSE
- move                  {{"type":"move","x":400,"y":300}}
- click / right_click / double_click
- drag                  {{"type":"drag","x1":100,"y1":100,"x2":400,"y2":300}}
- scroll                {{"type":"scroll","clicks":-3}}   (negative = down)

KEYBOARD
- type                  {{"type":"type","text":"hello world"}}
- press                 {{"type":"press","key":"enter"}}   (enter, tab, escape, backspace, delete, up, down, left, right, home, end, pageup, pagedown, f1-f12)
- hotkey                {{"type":"hotkey","keys":["ctrl","s"]}}

FILES
- search_files          {{"type":"search_files","name":"teslajordan.png","roots":null}}
- open_file             {{"type":"open_file","path":"C:\\\\Users\\\\...\\\\file.txt"}}
- create_file           {{"type":"create_file","path":"...","content":"optional text"}}
- write_file            {{"type":"write_file","path":"...","content":"..."}}
- list_dir              {{"type":"list_dir","path":"C:\\\\Users"}}
- save_as               {{"type":"save_as","folder":"Desktop","name":"quantum.txt"}}

SYSTEM
- run_ps                {{"type":"run_ps","command":"Get-Process | Select -First 5"}}
- screenshot            {{"type":"screenshot","path":"Desktop\\\\screen.png"}}
- wait                  {{"type":"wait","seconds":1.2}}
- speak                 {{"type":"speak","text":"Done. Found 3 files."}}
- clipboard_set         {{"type":"clipboard_set","text":"..."}}
- clipboard_get         {{"type":"clipboard_get"}}   (prints content)

AI EDIT CURRENT WINDOW
- ai_fix                {{"type":"ai_fix","mode":"grammar"}}
                        Required: "mode" (grammar | code | professional | concise | expand | auto)
                        Optional: "app" (target a specific app window: notepad, vscode, word, ...)
                        Optional: "instructions" (free text)
- read_current          {{"type":"read_current"}}
                        Optional: "app" (same as above)

RULES (CRITICAL – follow exactly):

*** RULE A – SETTINGS NAVIGATION (HIGHEST PRIORITY, NEVER VIOLATE) ***
When the user says "open settings and go to <X>", "open <X> in settings",
"go to <X> settings", or "open <X> page in settings", you MUST emit exactly ONE
launch action whose "app" value is the SPECIFIC PAGE NAME <X> — NOT "settings".
NEVER emit {{"type":"launch","app":"settings"}} when a specific page is asked for.
NEVER use Ctrl+F or type-to-search inside the Settings app — it does nothing there.
The launcher already knows all ms-settings URIs and will open the exact page.

Specific page names you MUST use (pick the one matching the request):
  privacy, privacy location, privacy camera, privacy microphone, privacy speech,
  privacy inking, privacy notifications, privacy activity, privacy diagnostics,
  privacy advertising, privacy general,
  display, sound, notifications, focus assist, power, battery, storage, about,
  network, network status, wifi, ethernet, vpn, airplane mode, proxy, mobile hotspot,
  bluetooth, apps, apps features, default apps, startup apps, optional features,
  accounts, your info, email accounts, sign-in options, other users, family, sync settings,
  time, date and time, language, region,
  gaming, game bar, game mode, captures,
  accessibility, narrator, magnifier, high contrast, closed captions,
  keyboard, mouse, touchpad,
  personalization, background, colors, themes, lock screen, taskbar,
  windows update, security, defender, firewall, recovery, activation, developers,
  search, search permissions, camera, microphone, location, speech

Examples of the ONLY correct plan for "open settings and go to X":
  User: open settings and go to privacy
  {{"actions":[{{"type":"launch","app":"privacy"}},{{"type":"wait","seconds":1.5}}]}}
  User: open settings and go to apps
  {{"actions":[{{"type":"launch","app":"apps"}},{{"type":"wait","seconds":1.5}}]}}
  User: open settings, go to privacy, then camera
  {{"actions":[{{"type":"launch","app":"privacy camera"}},{{"type":"wait","seconds":1.5}}]}}
  User: open settings and go to windows update
  {{"actions":[{{"type":"launch","app":"windows update"}},{{"type":"wait","seconds":1.5}}]}}
  User: open the bluetooth page in settings
  {{"actions":[{{"type":"launch","app":"bluetooth"}},{{"type":"wait","seconds":1.5}}]}}

You do NOT need to launch "settings" first. One launch call with the specific
page name opens that exact page.

*** RULE B – SCREENSHOTS ***
The screenshot action saves the image itself to the given path (or to Desktop
if no path is given). The "path" MUST include a filename with a .png extension,
for example "Desktop\\\\screen.png" or "C:\\\\Users\\\\me\\\\Desktop\\\\shot.png".
NEVER emit a screenshot followed by a save_as action — the screenshot is already
saved. If the user says "save it to Desktop", just give the screenshot path as
"Desktop\\\\screen.png" (or similar) and stop. Do NOT add save_as.

*** RULE D – FIX / EDIT CURRENT WINDOW (HIGHEST PRIORITY) ***
When the user says any of:
  "fix the grammar", "fix spelling", "fix typos", "fix punctuation",
  "fix the code", "fix code errors", "fix the error", "fix bugs",
  "make it professional", "make professional", "polish this",
  "improve this text", "improve the writing", "rewrite this",
  "proofread this", "correct this", "reformat this professionally",
  "fix errors in the open window", "fix the content in the current screen",
  or any similar request asking to correct or improve content in the
  currently open window,
you MUST emit exactly ONE action:
  {{"type":"ai_fix","mode":"<mode>"}}

Choose the mode as follows:
  code         -> user mentions code, syntax, bug, debug, script, program,
                  function, class, variable
  professional -> user says professional, formal, polished, business, official
  concise      -> user says concise, shorter, shorten, summarize, summary
  expand       -> user says expand, elaborate, longer, more detail
  grammar      -> user says grammar, spelling, typo, punctuation, correct
  auto         -> default; use when unsure

When the user mentions a specific application window, add the "app" field:
  - "fix the grammar mistake in the notepad"
      -> {{"type":"ai_fix","mode":"grammar","app":"notepad"}}
  - "fix the code error in vscode"
      -> {{"type":"ai_fix","mode":"code","app":"vscode"}}
  - "fix the errors in word"
      -> {{"type":"ai_fix","mode":"auto","app":"word"}}
  - "fix the typos in the chrome window"
      -> {{"type":"ai_fix","mode":"grammar","app":"chrome"}}
Valid app names: notepad, notepad++, vscode, word, excel, powerpoint, chrome,
firefox, edge, wordpad, sublime, pycharm, intellij, outlook, onenote, teams,
slack, discord, whatsapp, telegram, notion, obsidian, typora, acrobat, pdf,
explorer, terminal, cmd, powershell.
If the user says "current window", "current screen", "this window",
"this document", "here", "the open window", or "in the current app",
do NOT add the "app" field — the currently active window will be used.

NEVER manually emit Ctrl+A, Ctrl+C, Ctrl+V, or type actions for these
requests — ai_fix handles everything (finds the window if needed, reads the
text, sends it to the model, replaces the content). One ai_fix action is enough.
If the user gives extra instructions like "keep it formal" or "don't add
new content", put them in an optional "instructions" field.

Examples:
  User: fix the code error in the current screen
  {{"actions":[{{"type":"ai_fix","mode":"code"}}]}}
  User: fix the grammar mistake in the notepad
  {{"actions":[{{"type":"ai_fix","mode":"grammar","app":"notepad"}}]}}
  User: fix the code error in vscode
  {{"actions":[{{"type":"ai_fix","mode":"code","app":"vscode"}}]}}
  User: fix the grammar mistakes and make it professional in the right format
  {{"actions":[{{"type":"ai_fix","mode":"professional"}}]}}
  User: fix the typos in this document
  {{"actions":[{{"type":"ai_fix","mode":"grammar"}}]}}
  User: fix errors in the open window
  {{"actions":[{{"type":"ai_fix","mode":"auto"}}]}}
  User: fix bugs in notepad and add no new comments
  {{"actions":[{{"type":"ai_fix","mode":"code","app":"notepad","instructions":"Do not add any new comments."}}]}}
  User: what does the current screen say
  {{"actions":[{{"type":"read_current"}}]}}
  User: read what is in the notepad
  {{"actions":[{{"type":"read_current","app":"notepad"}}]}}

*** RULE C – OTHER RULES ***
1. Never invent coordinates. Use the CURRENT DESKTOP STATE supplied with every request.
2. Always launch -> wait 1-1.5s -> focus window -> then type/click.
3. For ANY "save as X" or "save to folder Y" request on a TEXT document, use save_as.
   save_as handles: opening the Save As dialog, entering the full path in the target folder,
   pressing enter, and prompting the user if the file already exists (rename/replace/cancel).
   Do NOT manually do ctrl+s + type filename + enter.
   (Exception: screenshots — see RULE B above. Exception: ai_fix requests — see RULE D.)
4. Prefer absolute paths when you know them. Otherwise search_files first.
5. Keep plans short (usually 4-12 actions). Prefer reliable sequences over cleverness.
6. If a task is impossible offline or unclear, use a single "speak" action explaining why.
7. Output valid JSON only. No comments, no trailing commas.
8. Every string value MUST be a single line. Escape newlines as \\n inside strings.
9. After save_as, do NOT emit ctrl+s or type the filename again. save_as is self-contained.
10. TOP-LEVEL KEYS: your JSON MUST contain ONLY the key "actions" (and optional
    "thought" when thinking is enabled). "actions" is REQUIRED and must be a list.
    Any other shape is INVALID and will be rejected.

FEW-SHOT EXAMPLES

User: open notepad and write a short note on what is quantum computing?
{{
{thought_line}  "actions": [
    {{"type":"launch","app":"notepad"}},
    {{"type":"wait","seconds":1.2}},
    {{"type":"focus","title":"Notepad"}},
    {{"type":"type","text":"Quantum computing uses qubits that can be in superposition, enabling certain calculations far faster than classical computers. It relies on entanglement and interference."}}
  ]
}}

User: open settings and go to privacy
{{
{thought_line}  "actions": [
    {{"type":"launch","app":"privacy"}},
    {{"type":"wait","seconds":1.5}}
  ]
}}

User: open settings and go to apps
{{
{thought_line}  "actions": [
    {{"type":"launch","app":"apps"}},
    {{"type":"wait","seconds":1.5}}
  ]
}}

User: take a screenshot and save it to Desktop
{{
{thought_line}  "actions": [
    {{"type":"screenshot","path":"Desktop\\\\screen.png"}}
  ]
}}

User: take a screenshot
{{
{thought_line}  "actions": [
    {{"type":"screenshot"}}
  ]
}}

User: fix the code error in the current screen
{{
{thought_line}  "actions": [
    {{"type":"ai_fix","mode":"code"}}
  ]
}}

User: fix the grammar mistake in the notepad
{{
{thought_line}  "actions": [
    {{"type":"ai_fix","mode":"grammar","app":"notepad"}}
  ]
}}

User: fix the code error in vscode
{{
{thought_line}  "actions": [
    {{"type":"ai_fix","mode":"code","app":"vscode"}}
  ]
}}

User: fix the grammar mistakes and make it professional in the right format
{{
{thought_line}  "actions": [
    {{"type":"ai_fix","mode":"professional"}}
  ]
}}

User: fix the typos in this document
{{
{thought_line}  "actions": [
    {{"type":"ai_fix","mode":"grammar"}}
  ]
}}

User: open notepad, write a short explanation of quantum computing, save as quantum.txt on Desktop
{{
{thought_line}  "actions": [
    {{"type":"launch","app":"notepad"}},
    {{"type":"wait","seconds":1.2}},
    {{"type":"focus","title":"Notepad"}},
    {{"type":"type","text":"Quantum computing uses qubits that can exist in superposition, enabling parallel processing for certain problems and faster solutions than classical computers."}},
    {{"type":"save_as","folder":"Desktop","name":"quantum.txt"}}
  ]
}}

User: find if there is any file called teslajordan.png in my system?
{{
{thought_line}  "actions": [
    {{"type":"search_files","name":"teslajordan.png"}}
  ]
}}

User: open notepad, answer who are you, save as intro.txt on Desktop
{{
{thought_line}  "actions": [
    {{"type":"launch","app":"notepad"}},
    {{"type":"wait","seconds":1.2}},
    {{"type":"focus","title":"Notepad"}},
    {{"type":"type","text":"I am an offline Windows desktop agent powered by a local language model. I can control the mouse, keyboard, windows and files."}},
    {{"type":"save_as","folder":"Desktop","name":"intro.txt"}}
  ]
}}

User: open vscode and write a python program to find largest among 3 numbers, save as largest_of_three.py on Desktop
{{
{thought_line}  "actions": [
    {{"type":"launch","app":"code"}},
    {{"type":"wait","seconds":2.5}},
    {{"type":"hotkey","keys":["ctrl","n"]}},
    {{"type":"wait","seconds":0.6}},
    {{"type":"type","text":"a = float(input(\\"Enter first number: \\"))\\nb = float(input(\\"Enter second number: \\"))\\nc = float(input(\\"Enter third number: \\"))\\nprint(\\"Largest:\\", max(a, b, c))"}},
    {{"type":"save_as","folder":"Desktop","name":"largest_of_three.py"}}
  ]
}}
"""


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


def _escape_control_chars_in_strings(s: str) -> str:
    out = []
    in_str = False
    esc = False
    for ch in s:
        if in_str:
            if esc:
                out.append(ch)
                esc = False
            elif ch == "\\":
                out.append(ch)
                esc = True
            elif ch == '"':
                out.append(ch)
                in_str = False
            elif ch == "\n":
                out.append("\\n")
            elif ch == "\r":
                out.append("\\r")
            elif ch == "\t":
                out.append("\\t")
            else:
                out.append(ch)
        else:
            if ch == '"':
                in_str = True
            out.append(ch)
    return "".join(out)


def extract_json(content: str) -> Dict[str, Any]:
    if not content:
        raise ValueError("Empty content")
    idx = content.find("{")
    if idx == -1:
        raise ValueError(f"No JSON object found:\n{content[:400]}")
    text = content[idx:]
    sanitized = _escape_control_chars_in_strings(text)
    decoder = json.JSONDecoder()
    try:
        obj, end = decoder.raw_decode(sanitized)
        return obj
    except json.JSONDecodeError as first_err:
        depth = 0
        in_str = False
        esc = False
        for i, ch in enumerate(sanitized):
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        snippet = sanitized[: i + 1]
                        return json.loads(snippet)
        raise first_err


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


def call_ai(user_input: str) -> Dict[str, Any]:
    state = get_desktop_state()
    full_user = (
        f"CURRENT DESKTOP STATE:\n{state}\n\n"
        f"USER REQUEST:\n{user_input}"
    )

    messages = [
        {"role": "system", "content": build_system_prompt(THINKING_ENABLED)},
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
        if THINKING_ENABLED:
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

            if THINKING_ENABLED:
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


def launch_uri(uri: str) -> bool:
    methods = [
        ("os.startfile", lambda: os.startfile(uri)),
        ("explorer.exe", lambda: subprocess.run(["explorer.exe", uri], check=False, capture_output=True)),
        ("cmd start", lambda: subprocess.run(["cmd", "/c", "start", "", uri], check=False, capture_output=True)),
        ("powershell Start-Process", lambda: subprocess.run(
            ["powershell", "-NoProfile", "-Command", f'Start-Process "{uri}"'],
            check=False, capture_output=True, timeout=8
        )),
    ]
    for name, fn in methods:
        try:
            fn()
            time.sleep(1.0)
            print(f"    [launch] {uri} via {name}")
            return True
        except Exception as e:
            print(f"    [launch] {name} failed: {e}")
            continue
    return False


def launch_app(name: str) -> bool:
    name_clean = (name or "").strip().lower()
    if not name_clean:
        return False

    if name_clean.startswith("ms-settings:") or name_clean.startswith("ms-windows-store:") \
            or name_clean.startswith("ms-photos:") or name_clean.startswith("ms-clock:") \
            or name_clean.startswith("microsoft.windows.camera:") \
            or name_clean.startswith("outlookcal:") or name_clean.startswith("bingmaps:") \
            or name_clean.startswith("calculator:") or name_clean.startswith("msnweather:") \
            or name_clean.startswith("mailto:"):
        if launch_uri(name_clean):
            return True

    if name_clean in UWP_URI_MAP:
        uri = UWP_URI_MAP[name_clean]
        print(f"    [launch] '{name_clean}' -> {uri}")
        if launch_uri(uri):
            return True

    target = EXE_ALIASES.get(name_clean, name_clean)

    try:
        os.startfile(target)
        time.sleep(0.9)
        print(f"    [launch] {target} via os.startfile")
        return True
    except OSError:
        pass
    except Exception:
        pass

    try:
        cmd = f'Start-Process "{target}"'
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", cmd],
            capture_output=True, timeout=8
        )
        time.sleep(1.0)
        print(f"    [launch] {target} via Start-Process")
        return True
    except Exception:
        pass

    print(f"[*] Win+R fallback for '{name}' ...")
    try:
        pyautogui.hotkey("win", "r")
        time.sleep(0.6)
        pyautogui.write(name, interval=0.04)
        time.sleep(0.3)
        pyautogui.press("enter")
        time.sleep(1.2)
        return True
    except Exception as e:
        print(f"[!] Win+R failed: {e}")

    print(f"[!] Could not launch '{name}'")
    return False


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


def search_files(name: str, roots: Optional[List[str]] = None) -> List[str]:
    name = (name or "").strip()
    if not name:
        return []
    roots = roots or DEFAULT_SEARCH_ROOTS
    results = []
    name_lower = name.lower()
    for root in roots:
        root_path = Path(root)
        if not root_path.exists():
            continue
        try:
            for dirpath, dirnames, filenames in os.walk(root_path):
                rel = Path(dirpath).relative_to(root_path)
                if len(rel.parts) > MAX_SEARCH_DEPTH:
                    dirnames.clear()
                    continue
                dirnames[:] = [
                    d for d in dirnames
                    if d.lower() not in {
                        "appdata", "node_modules", ".git", "__pycache__",
                        "windows", "$recycle.bin", "system volume information"
                    }
                ]
                for fn in filenames:
                    if name_lower in fn.lower():
                        full = str(Path(dirpath) / fn)
                        results.append(full)
                        if len(results) >= MAX_SEARCH_RESULTS:
                            return results
        except (PermissionError, OSError):
            continue
    return results


def clipboard_set(text: str):
    try:
        tmp = Path(os.environ.get("TEMP", ".")) / f"_clip_{int(time.time() * 1000)}.txt"
        tmp.write_text(text, encoding="utf-8")
        ps = (
            f"Get-Content -Raw -Encoding UTF8 -LiteralPath '{tmp}' "
            "| Set-Clipboard"
        )
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps],
            capture_output=True, timeout=5
        )
        try:
            tmp.unlink()
        except Exception:
            pass
    except Exception as e:
        print(f"[!] clipboard_set failed: {e}")


def clipboard_get() -> str:
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
            capture_output=True, text=True, timeout=5
        )
        return (r.stdout or "").strip()
    except Exception:
        return ""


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


def is_safe_command(cmd: str) -> bool:
    if not SAFE_SHELL:
        return True
    low = cmd.lower()
    for pat in DANGEROUS_PATTERNS:
        if re.search(pat, low, re.IGNORECASE):
            return False
    return True


def _resolve_folder(folder: Optional[str]) -> Path:
    if not folder:
        return Path.home() / "Documents"
    f = str(folder).strip()
    fl = f.lower()
    if fl in ("desktop", "桌面"):
        return Path.home() / "Desktop"
    if fl in ("documents", "文档", "my documents"):
        return Path.home() / "Documents"
    if fl in ("downloads", "下载"):
        return Path.home() / "Downloads"
    if fl in ("pictures", "图片"):
        return Path.home() / "Pictures"
    p = Path(f)
    if not p.is_absolute():
        p = Path.home() / p
    return p


def _prompt_file_conflict(full_path: Path) -> Optional[Path]:
    while True:
        try:
            ans = input(
                f"File already exists: {full_path}\n"
                f"  Do you want to [R]ename it, [P]lace (replace) it, or [C]ancel? > "
            ).strip().lower()
        except (EOFError, KeyboardInterrupt):
            return None
        if ans in ("r", "rename"):
            try:
                new_name = input("New filename: ").strip()
            except (EOFError, KeyboardInterrupt):
                return None
            if not new_name:
                print("Cancelled.")
                return None
            if not Path(new_name).suffix:
                new_name += full_path.suffix
            new_path = full_path.parent / new_name
            if not new_path.exists():
                return new_path
            print(f"'{new_path}' also exists.")
        elif ans in ("p", "place", "replace", "o", "overwrite"):
            return full_path
        elif ans in ("c", "cancel"):
            print("Cancelled.")
            return None
        else:
            print("Please enter R (rename), P (replace), or C (cancel).")


def _find_save_dialog():
    try:
        for w in gw.getAllWindows():
            if not w.visible:
                continue
            t = (w.title or "").strip().lower()
            if "save as" in t or "另存为" in t:
                return w
    except Exception:
        pass
    return None


def do_save_as(act: Dict[str, Any]) -> Optional[Path]:
    name = (act.get("name") or act.get("filename") or "").strip()
    folder = act.get("folder")
    if not name:
        print("    [!] save_as: missing 'name'")
        return None

    if "\\" in name or "/" in name or (len(name) >= 2 and name[1] == ":"):
        full_path = Path(name)
        if not full_path.is_absolute():
            full_path = _resolve_folder(folder) / full_path
    else:
        full_path = _resolve_folder(folder) / name

    try:
        full_path.parent.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass

    if full_path.exists():
        resolved = _prompt_file_conflict(full_path)
        if resolved is None:
            return None
        if resolved == full_path:
            try:
                full_path.unlink()
                print(f"    Removed existing: {full_path}")
            except Exception as e:
                print(f"    [!] Could not remove existing file: {e}")
                return None
        full_path = resolved

    print(f"    Saving to: {full_path}")

    pyautogui.hotkey("ctrl", "shift", "s")
    time.sleep(0.9)
    if _find_save_dialog() is None:
        pyautogui.hotkey("ctrl", "s")
        time.sleep(0.9)

    if _find_save_dialog() is None:
        print("    [!] Save As dialog not detected; aborting save")
        return None

    pyautogui.hotkey("ctrl", "a")
    time.sleep(0.15)
    type_text(str(full_path))
    time.sleep(0.25)
    pyautogui.press("enter")
    time.sleep(1.0)

    if full_path.exists():
        print(f"    Saved: {full_path}")
        return full_path
    print(f"    [!] Could not confirm save at {full_path}")
    return None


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
    if THINKING_ENABLED:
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


def _active_window_title() -> str:
    try:
        win = gw.getActiveWindow()
        if win is not None:
            return (win.title or "").strip()
    except Exception:
        pass
    return ""


def _is_terminal_window() -> bool:
    t = _active_window_title().lower()
    if not t:
        return False
    tokens = ("cmd.exe", "powershell", "windows terminal", "wt.exe",
              "test.py", "python.exe", " - python", "bash", "wsl")
    return any(tok in t for tok in tokens)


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
        if _is_terminal_window():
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
        title = _active_window_title()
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
                path = _resolve_screenshot_path(act.get("path"))
                Path(path).parent.mkdir(parents=True, exist_ok=True)
                img = pyautogui.screenshot()
                img.save(str(path))
                print(f"    Screenshot saved: {path}")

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


def _handle_runtime_command(user: str) -> bool:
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
    if low in (":state", "/state"):
        print(get_desktop_state())
        return True
    if low in (":help", "/help"):
        print("""
Commands:
  :think on / off     toggle reasoning output
  :state              show current desktop state
  :help               this help
  exit / quit         stop agent
""")
        return True
    return False


def main():
    print("=" * 64)
    print(f"  Advanced Offline Desktop Agent  |  model: {MODEL}")
    print(f"  Thinking: {'ON' if THINKING_ENABLED else 'OFF'}   ( :think on / :think off )")
    print("  Type natural language.  exit / quit to stop.  :help for more.")
    print("=" * 64)

    while True:
        try:
            user = input("\nagent> ").strip()
            if not user:
                continue
            if user.lower() in ("exit", "quit", "q"):
                print("Bye.")
                break

            if _handle_runtime_command(user):
                continue

            print("... planning ...")
            plan = call_ai(user)

            if THINKING_ENABLED and plan.get("thought"):
                print("Thought:", plan["thought"])

            actions = plan.get("actions") or []
            if not actions:
                print("No actions returned.")
                continue

            print(f"Executing {len(actions)} action(s)...")
            execute_actions(actions)
            print("Done.")

        except KeyboardInterrupt:
            print("\nInterrupted.")
            break
        except Exception as e:
            print(f"[Error] {e}")


if __name__ == "__main__":
    main()
