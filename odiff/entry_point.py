from __future__ import annotations

import sys

from .action_diff_cli import action_diff_cli
from .arg_parser import _build_parser
from .colour_design_system import C, clear, color
from .config import DEV, SITE
from .main_menu import main_menu

# ═══════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════


def main():
    parser = _build_parser()
    args   = parser.parse_args()

    if args.no_color:
        C.disable()

    if args.cli:
        fmt = "json" if args.json else "text"
        rc  = action_diff_cli(args.cli[0], args.cli[1],
                              fmt=fmt, save=args.save)
        sys.exit(rc)

    try:
        main_menu()
    except KeyboardInterrupt:
        clear()
        print(color(
            f"\n  [!] ODiff interrupted.  {DEV}  ·  {SITE}\n",
            C.YELLOW
        ))
        sys.exit(0)
