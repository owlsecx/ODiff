from __future__ import annotations

from pathlib import Path
import base64

from .colour_design_system import C, _err, _ok, _section, color

# ═══════════════════════════════════════════════════════════════
# INPUT HELPERS
# ═══════════════════════════════════════════════════════════════


def _ask(prompt: str, default: str = "") -> str:
    suffix = color(f" [{default}]", C.DIM) if default else ""
    try:
        raw = input(
            color(f"  [»] {prompt}", C.CYAN) +
            suffix +
            color(": ", C.CYAN)
        ).strip()
    except (EOFError, KeyboardInterrupt):
        raise KeyboardInterrupt
    return raw if raw else default


def _ask_yesno(prompt: str, default: str = "n") -> bool:
    ans = _ask(prompt + " (y/n)", default).lower()
    return ans in ("y", "yes", "1", "true")


def _parse_auto(s: str) -> bytes:
    """
    Auto-detect format: hex → base64 → utf-8.
    Handles space/colon separated hex (e.g. "aa:bb:cc").
    """
    s = s.strip()
    # Hex (with optional separators)
    clean_hex = s.replace(":", "").replace(" ", "").replace("-", "")
    if all(c in "0123456789abcdefABCDEF" for c in clean_hex) and len(clean_hex) % 2 == 0 and clean_hex:
        try:
            return bytes.fromhex(clean_hex)
        except ValueError:
            pass
    # Base64
    try:
        decoded = base64.b64decode(s + "==")  # pad gracefully
        if base64.b64encode(decoded).decode().rstrip("=") == s.rstrip("="):
            return decoded
    except Exception:
        pass
    return s.encode("utf-8")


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
        p    = Path(path)
        if not p.exists():
            _err(f"File not found: {path}")
            return b""
        try:
            if ic == "4":
                data = p.read_bytes()
                _ok(f"Loaded {len(data):,} bytes from {p.name}")
                return data
            else:
                data = p.read_text(encoding="utf-8", errors="replace").encode("utf-8")
                _ok(f"Loaded {len(data):,} bytes from {p.name}")
                return data
        except OSError as e:
            _err(str(e))
            return b""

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
            return base64.b64decode(raw.strip() + "==")
        except Exception as e:
            _err(f"Invalid base64: {e}")
            return b""

    else:  # text
        raw = _ask("Text value")
        return raw.encode("utf-8")
