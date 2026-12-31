from __future__ import annotations

from datetime import datetime
import json
import sys

from .config import TOOL, VERSION
from .crypto_engine import Difference, _hash_all, _safe_equal
from .input_helpers import load_file
from .report_writer import _save_page, _save_report

# ═══════════════════════════════════════════════════════════════
# ACTION 7 — DIFF STREAM / STDIN
# ═══════════════════════════════════════════════════════════════


def action_diff_cli(path_a: str, path_b: str,
                    fmt: str = "text", save: bool = False, html: str = "") -> int:
    """
    Non-interactive CLI diff.  Returns 0 if identical, 1 if different, 2 on errors.
    Used when called with --cli flag.
    """
    try:
        data_a = load_file(path_a)
        data_b = load_file(path_b)
    except OSError as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        return 2

    match    = _safe_equal(data_a, data_b)
    d        = Difference(data_a, data_b)
    hamming  = d.bits
    sim      = d.similarity
    hashes_a = _hash_all(data_a)
    hashes_b = _hash_all(data_b)

    if fmt == "json":
        result = {
            "tool":              TOOL,
            "version":           VERSION,
            "timestamp":         datetime.now().isoformat(),
            "file_a":            str(path_a),
            "file_b":            str(path_b),
            "identical":         match,
            "size_a":            len(data_a),
            "size_b":            len(data_b),
            "bytes_different":   d.changed,
            "hamming_bits":      hamming,
            "similarity_pct":    round(sim, 4),
            "hashes_a":          hashes_a,
            "hashes_b":          hashes_b,
            "first_diff_offsets": [x[0] for x in d.first[:20]],
        }
        print(json.dumps(result, indent=2))
    else:
        status = "IDENTICAL" if match else "DIFFERENT"
        print(f"ODiff {VERSION}  |  {path_a}  vs  {path_b}")
        print(f"Result      : {status}")
        print(f"Size A      : {len(data_a):,} bytes")
        print(f"Size B      : {len(data_b):,} bytes")
        print(f"Bytes diff  : {d.changed:,}")
        print(f"Hamming     : {hamming:,} bits")
        print(f"Similarity  : {sim:.2f}%")
        for algo in ("SHA-256", "MD5"):
            ha, hb = hashes_a[algo], hashes_b[algo]
            eq = "=" if ha == hb else "≠"
            print(f"{algo:<10}  {ha}  {eq}  {hb}")

    if save or html:
        facts = {
            "file_a":            str(path_a),
            "file_b":            str(path_b),
            "identical":         match,
            "size_a":            len(data_a),
            "size_b":            len(data_b),
            "bytes_different":   d.changed,
            "hamming_bits":      hamming,
            "similarity_pct":    round(sim, 4),
            "hashes_a":          hashes_a,
            "hashes_b":          hashes_b,
            "first_changed":     [x[:3] for x in d.first[:500]],
        }
        if save and _save_report("cli", facts) is None or html and not _save_page("cli", facts, html):
            return 2

    return 0 if match else 1
