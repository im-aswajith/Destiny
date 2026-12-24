"""
JSON extraction and sanitization from model responses.
"""
import json
from typing import Any, Dict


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
