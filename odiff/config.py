from __future__ import annotations

from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# IDENTITY & CONFIG
# ═══════════════════════════════════════════════════════════════


TOOL       = "ODiff"
VERSION    = "v1.0"
DEV        = "khaled.s.haddad"
SITE       = "owlsec.org"
YEAR       = "2026"
OUTPUT_DIR = Path("odiff_output")
MAX_INLINE = 512 * 1024   # 512 KB — warn on larger binary display
