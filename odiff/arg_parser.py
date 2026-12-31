from __future__ import annotations

import argparse

from .config import DEV, SITE, VERSION

# ═══════════════════════════════════════════════════════════════
# CLI ARGUMENT PARSER
# ═══════════════════════════════════════════════════════════════


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="ODiff",
        description=f"ODiff {VERSION} — Crypto Diff & Comparison Tool  |  {SITE}",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  ODiff                            interactive TUI
  ODiff --cli file_a file_b        plain-text diff summary
  ODiff --cli file_a file_b --json JSON output
  ODiff --cli file_a file_b --save auto-save JSON report
  ODiff --no-color --cli a b       disable colour output
"""
    )
    p.add_argument("--cli",      nargs=2, metavar=("FILE_A", "FILE_B"),
                   help="Non-interactive CLI mode: compare two files")
    p.add_argument("--json",     action="store_true",
                   help="Output result as JSON (CLI mode only)")
    p.add_argument("--save",     action="store_true",
                   help="Save a JSON and an HTML report in odiff_output/ (CLI mode only)")
    p.add_argument("--html",     metavar="FILE",
                   help="Also write the result as one self-contained page (CLI mode only)")
    p.add_argument("--no-color", action="store_true",
                   help="Disable ANSI colour output")
    p.add_argument("--version",  action="version",
                   version=f"ODiff {VERSION}  —  {DEV}  ·  {SITE}")
    return p
