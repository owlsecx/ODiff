from __future__ import annotations

import sys
import time

from .action_byte_analysis import action_byte_analysis
from .action_dirs import action_dirs
from .action_files import action_files
from .action_hashes import action_hashes
from .action_inspect import action_inspect
from .action_multi_hash import action_multi_hash
from .action_text import action_text
from .banner import show_banner
from .colour_design_system import C, SEP, _warn, clear, color
from .config import DEV, SITE
from .help_screen import show_help

# ═══════════════════════════════════════════════════════════════
# MAIN MENU
# ═══════════════════════════════════════════════════════════════


MENU_ITEMS = [
    ("1", "Compare Hashes",       "timing-safe hash comparison",         action_hashes),
    ("2", "Compare Files",        "byte diff + full hash table",         action_files),
    ("3", "Compare Text / Keys",  "unified diff + char-level",           action_text),
    ("4", "Multi-Hash Compare",   "10 algorithms for both inputs",       action_multi_hash),
    ("5", "Deep Byte Analysis",   "XOR · Hamming · entropy · heatmap",   action_byte_analysis),
    ("6", "Inspect Single Value", "hashes · entropy · frequency · dump", action_inspect),
    ("7", "Compare Directories",  "recursive folder diff (SHA-256)",     action_dirs),
]


def main_menu():
    while True:
        show_banner()
        print(color("  Spot the difference — at every level.", C.DIM))
        print()

        for key, name, desc, _ in MENU_ITEMS:
            k_c = color(f"[{key}]", C.BLUE + C.BOLD)
            n_c = color(name, C.WHITE)
            d_c = color(f"─ {desc}", C.DIM)
            print(f"  {k_c}  {n_c:<28} {d_c}")

        print()
        print(f"  {color('[H]', C.YELLOW)}  {color('Help', C.YELLOW)}"
              f"                           "
              f"{color('[X]', C.RED)}  {color('Exit', C.RED)}")
        print()
        print(SEP)

        try:
            choice = input(color("  [»] Select: ", C.CYAN)).strip().upper()
        except (EOFError, KeyboardInterrupt):
            choice = "X"

        action_map = {k: fn for k, _, _, fn in MENU_ITEMS}

        if choice in action_map:
            try:
                action_map[choice]()
            except KeyboardInterrupt:
                _warn("Action cancelled.")
                time.sleep(0.4)
        elif choice == "H":
            show_help()
        elif choice in ("X", "Q", "0"):
            clear()
            print(color(
                f"\n  [✔] ODiff closed.  {DEV}  ·  {SITE}\n",
                C.CYAN
            ))
            sys.exit(0)
        else:
            _warn("Invalid selection — use 1-7, H, or X.")
            time.sleep(0.5)
