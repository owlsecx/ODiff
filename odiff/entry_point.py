from __future__ import annotations

import sys

from .action_diff_cli import action_diff_cli
from .arg_parser import _build_parser
from .colour_design_system import C, clear, color
from .config import DEV, SITE
from .interrupt import single_interrupt
from .main_menu import main_menu

# ═══════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════


def main():
    parser = _build_parser()
    args   = parser.parse_args()

    if (args.json or args.save or args.html) and not args.cli:
        parser.error("--json, --save and --html belong to --cli FILE_A FILE_B")

    if args.cli:
        fmt = "json" if args.json else "text"
        rc  = action_diff_cli(args.cli[0], args.cli[1],
                              fmt=fmt, save=args.save, html=args.html or "")
        sys.exit(rc)

    single_interrupt()
    try:
        main_menu()
    except KeyboardInterrupt:
        clear()
        print(color(
            f"\n  [!] ODiff interrupted.  {DEV}  ·  {SITE}\n",
            C.YELLOW
        ))
        sys.exit(130)
    except EOFError:
        print(color(f"\n\n  [✔] ODiff closed.  {DEV}  ·  {SITE}\n", C.CYAN))
        sys.exit(0)
