from __future__ import annotations

import argparse

from .config import DEV, SITE, VERSION

# ═══════════════════════════════════════════════════════════════
# CLI ARGUMENT PARSER
# ═══════════════════════════════════════════════════════════════


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="odiff",
        description=f"ODiff {VERSION} — Crypto Diff & Comparison Tool  |  {SITE}",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  odiff.py                            interactive TUI
  odiff.py --cli file_a file_b        plain-text diff summary
  odiff.py --cli file_a file_b --json JSON output
  odiff.py --cli file_a file_b --save auto-save JSON report
  odiff.py --no-color --cli a b       disable colour output
"""
    )
    p.add_argument("--cli",      nargs=2, metavar=("FILE_A", "FILE_B"),
                   help="Non-interactive CLI mode: compare two files")
    p.add_argument("--json",     action="store_true",
                   help="Output result as JSON (CLI mode only)")
    p.add_argument("--save",     action="store_true",
                   help="Save JSON report automatically")
    p.add_argument("--no-color", action="store_true",
                   help="Disable ANSI colour output")
    p.add_argument("--version",  action="version",
                   version=f"ODiff {VERSION}  —  {DEV}  ·  {SITE}")
    return p
