from __future__ import annotations

import sys

from .colour_design_system import C, color

# ═══════════════════════════════════════════════════════════════
# PROGRESS / SPINNER
# ═══════════════════════════════════════════════════════════════


class Spinner:
    FRAMES = ["⠋","⠙","⠸","⠴","⠦","⠇"]

    def __init__(self, msg: str = "Processing"):
        self._msg   = msg
        self._idx   = 0
        self._active = False

    def tick(self):
        if not sys.stdout.isatty():
            return
        frame = color(self.FRAMES[self._idx % len(self.FRAMES)], C.CYAN)
        sys.stdout.write(f"\r  {frame}  {self._msg}  ")
        sys.stdout.flush()
        self._idx += 1

    def done(self, msg: str = ""):
        if not sys.stdout.isatty():
            return
        sys.stdout.write(f"\r  {color('✔', C.GREEN)}  "
                         f"{msg or self._msg}\n")
        sys.stdout.flush()

    def fail(self, msg: str = ""):
        if not sys.stdout.isatty():
            return
        sys.stdout.write(f"\r  {color('✘', C.RED)}  "
                         f"{msg or self._msg}\n")
        sys.stdout.flush()


def _progress_bar(pct: float, width: int = 32,
                  col: str = C.GREEN) -> str:
    filled = int(pct / 100 * width)
    bar    = color("█" * filled, col) + color("░" * (width - filled), C.DIM)
    return f"[{bar}] {pct:.1f}%"
