from __future__ import annotations

from typing import Any
import os
import sys

# ═══════════════════════════════════════════════════════════════
# TERMINAL / COLOR SYSTEM
# ═══════════════════════════════════════════════════════════════


class C:
    """ANSI color codes — auto-disabled when not a TTY."""
    _ENABLED = sys.stdout.isatty() and not os.environ.get("NO_COLOR") and "--no-color" not in sys.argv

    RED     = "\033[91m"   if _ENABLED else ""
    GREEN   = "\033[92m"   if _ENABLED else ""
    YELLOW  = "\033[93m"   if _ENABLED else ""
    CYAN    = "\033[96m"   if _ENABLED else ""
    WHITE   = "\033[97m"   if _ENABLED else ""
    BOLD    = "\033[1m"    if _ENABLED else ""
    RESET   = "\033[0m"    if _ENABLED else ""
    MAGENTA = "\033[95m"   if _ENABLED else ""
    BLUE    = "\033[94m"   if _ENABLED else ""
    DIM     = "\033[2m"    if _ENABLED else ""
    ORANGE  = "\033[38;5;208m" if _ENABLED else ""
    BLINK   = "\033[5m"    if _ENABLED else ""
    UNDER   = "\033[4m"    if _ENABLED else ""

    @classmethod
    def disable(cls):
        for attr in ["RED","GREEN","YELLOW","CYAN","WHITE","BOLD",
                     "RESET","MAGENTA","BLUE","DIM","ORANGE","BLINK","UNDER"]:
            setattr(cls, attr, "")


def color(text: Any, *codes: str) -> str:
    prefix = "".join(codes)
    return f"{prefix}{text}{C.RESET}" if prefix else str(text)


def clear():
    if sys.stdout.isatty():
        print("\033[H\033[2J\033[3J", end="", flush=True)


def pause():
    input(color("\n  [↩] Press Enter to return to menu…", C.YELLOW))


# ─── Separators ──────────────────────────────────────────────────────────────

SEP  = color("─" * 68, C.CYAN)
SEP2 = color("═" * 68, C.BLUE)
SEP3 = color("·" * 68, C.DIM)


# ─── Print helpers ───────────────────────────────────────────────────────────

def _ok(msg: str):
    print(f"  {color('[✔]', C.GREEN)}  {msg}")

def _warn(msg: str):
    print(f"  {color('[!]', C.ORANGE)}  {msg}")

def _err(msg: str):
    print(f"  {color('[✘]', C.RED)}  {msg}")

def _info(msg: str):
    print(f"  {color('[*]', C.CYAN)}  {msg}")

def _step(msg: str):
    print(f"  {color('[→]', C.BLUE)}  {msg}")

def _plain(text: Any) -> str:
    """Compared text may hold characters that would change the terminal."""
    return "".join(ch if ch.isprintable() or ch == "\n" else "·" for ch in str(text))

def _hit(label: str, value: Any, col: str = C.WHITE):
    label_str = color(f"  {label:<28}", C.DIM)
    val_str   = color(str(value), col)
    print(f"{label_str}{val_str}")

def _section(title: str):
    print()
    print(color(f"  ┌─ {title}", C.YELLOW + C.BOLD))
    print()

def _raw_print(line: str):
    """Print with embedded ANSI already included."""
    print(line)
