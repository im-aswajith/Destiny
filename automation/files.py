"""
File search, create, write, list and Save-As dialog handling.
"""
import os
import time
from pathlib import Path
from typing import Dict, Any, List, Optional

import pyautogui
import pygetwindow as gw

from config import (
    DEFAULT_SEARCH_ROOTS,
    MAX_SEARCH_RESULTS,
    MAX_SEARCH_DEPTH,
)
from automation.mouse_keyboard import type_text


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
