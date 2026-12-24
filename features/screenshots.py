"""
Screenshot capture helpers.
"""
from pathlib import Path
from typing import Optional

import pyautogui

from ai.corrections import _resolve_screenshot_path


def take_screenshot(path: Optional[str] = None) -> Path:
    """
    Capture the full screen and save it.
    Returns the Path where the image was written.
    """
    resolved = _resolve_screenshot_path(path)
    Path(resolved).parent.mkdir(parents=True, exist_ok=True)
    img = pyautogui.screenshot()
    img.save(str(resolved))
    print(f"    Screenshot saved: {resolved}")
    return resolved
