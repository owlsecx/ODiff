from __future__ import annotations

from .banner import show_banner
from .colour_design_system import C, color, pause

# ═══════════════════════════════════════════════════════════════
# HELP
# ═══════════════════════════════════════════════════════════════


HELP_TEXT = """
  ╔══════════════════════════════════════════════════════════════════════╗
  ║                      ODiff 2.0.0  —  HELP                            ║
  ╠══════════════════════════════════════════════════════════════════════╣
  ║                                                                      ║
  ║  ┌─ PURPOSE                                                          ║
  ║  │  ODiff compares cryptographic values side by side:               ║
  ║  │  hashes, keys, binary files, text, certs.                        ║
  ║  │  Highlights differences at byte / bit / character level.         ║
  ║                                                                      ║
  ║  ┌─ MODULES                                                          ║
  ║  │  1  Compare Hashes       timing-safe hash diff                   ║
  ║  │  2  Compare Files        byte diff + full hash table             ║
  ║  │  3  Compare Text / Keys  unified diff + char diff                ║
  ║  │  4  Multi-Hash Compare   10 algorithms, both inputs              ║
  ║  │  5  Deep Byte Analysis   XOR, Hamming, heatmap, entropy          ║
  ║  │  6  Single Value Inspect full profile: hashes, entropy, dump     ║
  ║  │  7  Compare Directories  recursive folder diff (SHA-256)        ║
  ║                                                                      ║
  ║  ┌─ KEY METRICS                                                      ║
  ║  │  Identical         constant-time byte comparison                 ║
  ║  │  Hamming dist.     bits that differ between A and B              ║
  ║  │  Edit distance     byte-level Levenshtein (capped 1024)          ║
  ║  │  Similarity %      matching bytes / max length                   ║
  ║  │  XOR (A⊕B)         non-zero means values differ                  ║
  ║  │  Shannon entropy   bits/byte; 8.0 = perfectly random             ║
  ║                                                                      ║
  ║  ┌─ INPUT FORMATS                                                    ║
  ║  │  Plain text  ·  Hex (with / without separators)                  ║
  ║  │  Base64  ·  Binary file  ·  Text file  ·  PEM cert               ║
  ║                                                                      ║
  ║  ┌─ CLI MODE                                                         ║
  ║  │  ODiff --cli file_a file_b [--json] [--save] [--html FILE]        ║
  ║  │  Exit code 0 identical, 1 different, 2 error.                     ║
  ║  │  --no-color  --version  --help                                    ║
  ║                                                                      ║
  ║  ┌─ OUTPUT                                                           ║
  ║  │  Reports saved to:  odiff_output/  (JSON + HTML)                 ║
  ╚══════════════════════════════════════════════════════════════════════╝
"""


def show_help():
    show_banner()
    print(color(HELP_TEXT, C.CYAN))
    pause()
