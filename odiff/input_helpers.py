from __future__ import annotations

from pathlib import Path
from typing import Tuple
import base64

from .colour_design_system import C, _err, _ok, _section, color

# ═══════════════════════════════════════════════════════════════
# INPUT HELPERS
# ═══════════════════════════════════════════════════════════════


def _ask(prompt: str, default: str = "") -> str:
    suffix = color(f" [{default}]", C.DIM) if default else ""
    raw = input(
        color(f"  [»] {prompt}", C.CYAN) +
        suffix +
        color(": ", C.CYAN)
    ).strip()
    return raw if raw else default


def _ask_yesno(prompt: str, default: str = "n") -> bool:
    ans = _ask(prompt + " (y/n)", default).lower()
    return ans in ("y", "yes", "1", "true")


def load_file(path: str) -> bytes:
    """Content of a regular file; raises OSError with the reason otherwise."""
    p = Path(path.strip("'\"")).expanduser()
    if p.exists() and not p.is_file():
        raise OSError(f"not a regular file: {p}")
    return p.read_bytes()

def is_file(text: str) -> bool:
    """Is this pasted text the path of a file? (it may be far too long for one)"""
    try:
        return bool(text) and Path(text.strip("'\"")).expanduser().is_file()
    except (OSError, ValueError, RuntimeError):
        return False

def decode_value(s: str) -> Tuple[str, bytes]:
    """(how it was read, bytes): hex with or without separators, base64, text."""
    s = s.strip()
    clean = s.replace(":", "").replace(" ", "").replace("-", "")
    if clean and len(clean) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in clean):
        return "hex", bytes.fromhex(clean)
    body = s.rstrip("=")
    if len(body) >= 16 and len(body) % 4 != 1:  # a shorter one may just as well be a word
        try:
            decoded = base64.b64decode(body + "=" * (-len(body) % 4), validate=True)
            if base64.b64encode(decoded).decode().rstrip("=") == body:
                return "base64", decoded
        except ValueError:
            pass
    return "text", s.encode("utf-8", "surrogateescape")

def _read_value(label: str, allow_empty: bool = False) -> bytes:
    """
    Interactive value reader.  Returns bytes.
    Formats: text / hex / base64 / binary file / text file / stdin pipe.
    """
    _section(f"INPUT — {label.upper()}")
    print(f"  {color('[1]', C.GREEN)} Text string")
    print(f"  {color('[2]', C.GREEN)} Hex bytes  (e.g. deadbeef or de:ad:be:ef)")
    print(f"  {color('[3]', C.GREEN)} Base64")
    print(f"  {color('[4]', C.GREEN)} Binary file")
    print(f"  {color('[5]', C.GREEN)} Text file")
    print(f"  {color('[6]', C.GREEN)} PEM / certificate file")
    print()
    ic = _ask("Format", "1")

    if ic in ("4", "5", "6"):
        path = _ask("File path")
        try:
            data = load_file(path)              # as it is: a changed line end is a difference
        except OSError as e:
            _err(str(e))
            return b""
        _ok(f"Loaded {len(data):,} bytes from {Path(path).name}")
        return data

    elif ic == "2":
        raw = _ask("Hex value")
        cleaned = raw.strip().replace(" ", "").replace(":", "").replace("-", "")
        try:
            return bytes.fromhex(cleaned)
        except ValueError as e:
            _err(f"Invalid hex: {e}")
            return b""

    elif ic == "3":
        raw = _ask("Base64 value")
        try:
            body = "".join(raw.split()).rstrip("=")
            return base64.b64decode(body + "=" * (-len(body) % 4), validate=True)
        except ValueError as e:
            _err(f"Invalid base64: {e}")
            return b""

    else:  # text
        raw = _ask("Text value")
        return raw.encode("utf-8", "surrogateescape")
