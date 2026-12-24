"""
Launch applications, UWP settings pages and classic executables.
"""
import os
import subprocess
import time

import pyautogui

from config import UWP_URI_MAP, EXE_ALIASES


def launch_uri(uri: str) -> bool:
    methods = [
        ("os.startfile", lambda: os.startfile(uri)),
        ("explorer.exe", lambda: subprocess.run(
            ["explorer.exe", uri], check=False, capture_output=True
        )),
        ("cmd start", lambda: subprocess.run(
            ["cmd", "/c", "start", "", uri], check=False, capture_output=True
        )),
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

    if (name_clean.startswith("ms-settings:") or
            name_clean.startswith("ms-windows-store:") or
            name_clean.startswith("ms-photos:") or
            name_clean.startswith("ms-clock:") or
            name_clean.startswith("microsoft.windows.camera:") or
            name_clean.startswith("outlookcal:") or
            name_clean.startswith("bingmaps:") or
            name_clean.startswith("calculator:") or
            name_clean.startswith("msnweather:") or
            name_clean.startswith("mailto:")):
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
