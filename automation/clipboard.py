"""
Clipboard get / set via PowerShell (reliable Unicode support on Windows).
"""
import os
import subprocess
import time
from pathlib import Path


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
