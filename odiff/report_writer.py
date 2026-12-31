from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional
import json
import sys

from .colour_design_system import _err
from .config import DEV, OUTPUT_DIR, SITE, TOOL, VERSION
from .page import report_page
# REPORT WRITER

def _payload(data: dict) -> dict:
    return {
        "tool":      TOOL,
        "version":   VERSION,
        "developer": DEV,
        "website":   SITE,
        "timestamp": datetime.now().isoformat(),
        **data,
    }

def _save_page(name: str, data: dict, path: str) -> bool:
    try:
        Path(path).expanduser().write_text(report_page(name, _payload(data)), encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"[ERROR] page not saved: {e}", file=sys.stderr)
        return False
    print(f"  [✔]  Page saved → {path}", file=sys.stderr)
    return True

def _save_report(name: str, data: dict) -> Optional[Path]:
    """JSON and HTML side by side; None when they cannot be written."""
    base, n = f"odiff_{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}", 1
    stem = base
    while (OUTPUT_DIR / f"{stem}.json").exists():
        n += 1
        stem = f"{base}_{n}"
    out = OUTPUT_DIR / f"{stem}.json"
    try:
        OUTPUT_DIR.mkdir(exist_ok=True)
        out.write_text(json.dumps(_payload(data), indent=2, default=str), encoding="utf-8")
        out.with_suffix(".html").write_text(report_page(name, _payload(data)), encoding="utf-8", errors="replace")
    except OSError as e:
        _err(f"Report not saved: {e}")
        return None
    # not on standard output: that may be the JSON result
    print(f"  [✔]  Report saved → {out} (and .html)", file=sys.stderr)
    return out
