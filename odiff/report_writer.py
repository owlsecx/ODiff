from __future__ import annotations

from datetime import datetime
from pathlib import Path
import json

from .colour_design_system import _ok
from .config import DEV, OUTPUT_DIR, SITE, TOOL, VERSION

# ═══════════════════════════════════════════════════════════════
# REPORT WRITER
# ═══════════════════════════════════════════════════════════════


def _save_report(name: str, data: dict) -> Path:
    OUTPUT_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out   = OUTPUT_DIR / f"odiff_{name}_{stamp}.json"
    payload = {
        "tool":      TOOL,
        "version":   VERSION,
        "developer": DEV,
        "website":   SITE,
        "timestamp": datetime.now().isoformat(),
        **data,
    }
    out.write_text(json.dumps(payload, indent=2, default=str),
                   encoding="utf-8")
    _ok(f"Report saved → {out}")
    return out
