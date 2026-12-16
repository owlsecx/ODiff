from __future__ import annotations

from .colour_design_system import C, SEP, clear, color
from .config import DEV, SITE, TOOL, VERSION

# ═══════════════════════════════════════════════════════════════
# BANNER
# ═══════════════════════════════════════════════════════════════


BANNER_ART = r"""
  ██████╗ ██████╗ ██╗███████╗███████╗
 ██╔═══██╗██╔══██╗██║██╔════╝██╔════╝
 ██║   ██║██║  ██║██║█████╗  █████╗
 ██║   ██║██║  ██║██║██╔══╝  ██╔══╝
 ╚██████╔╝██████╔╝██║██║     ██║
  ╚═════╝ ╚═════╝ ╚═╝╚═╝     ╚═╝"""


def show_banner():
    clear()
    print(color(BANNER_ART, C.BLUE))
    print(
        color(f"  {TOOL}", C.BLUE + C.BOLD) +
        color(f"  —  Crypto Diff & Comparison Tool  ", C.WHITE) +
        color(VERSION, C.CYAN + C.BOLD)
    )
    print(
        color(f"  {DEV}", C.CYAN) +
        color("  ·  ", C.DIM) +
        color(SITE, C.CYAN)
    )
    print(SEP)
