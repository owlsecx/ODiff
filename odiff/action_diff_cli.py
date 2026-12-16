from __future__ import annotations

from datetime import datetime
from pathlib import Path
import json
import sys

from .config import TOOL, VERSION
from .crypto_engine import _hash_all, _safe_equal, byte_diff, hamming_distance, similarity_score
from .report_writer import _save_report

# ═══════════════════════════════════════════════════════════════
# ACTION 7 — DIFF STREAM / STDIN
# ═══════════════════════════════════════════════════════════════


def action_diff_cli(path_a: str, path_b: str,
                    fmt: str = "text", save: bool = False) -> int:
    """
    Non-interactive CLI diff.  Returns 0 if identical, 1 if different.
    Used when called with --cli flag.
    """
    try:
        data_a = Path(path_a).read_bytes()
        data_b = Path(path_b).read_bytes()
    except OSError as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        return 2

    match    = _safe_equal(data_a, data_b)
    hamming  = hamming_distance(data_a, data_b)
    sim      = similarity_score(data_a, data_b)
    hashes_a = _hash_all(data_a)
    hashes_b = _hash_all(data_b)
    diff     = byte_diff(data_a, data_b)
    changed  = [d for d in diff if not d[3]]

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
            "bytes_different":   len(changed),
            "hamming_bits":      hamming,
            "similarity_pct":    round(sim, 4),
            "hashes_a":          hashes_a,
            "hashes_b":          hashes_b,
            "first_diff_offsets": [d[0] for d in changed[:20]],
        }
        print(json.dumps(result, indent=2))
    else:
        status = "IDENTICAL" if match else "DIFFERENT"
        print(f"ODiff {VERSION}  |  {path_a}  vs  {path_b}")
        print(f"Result      : {status}")
        print(f"Size A      : {len(data_a):,} bytes")
        print(f"Size B      : {len(data_b):,} bytes")
        print(f"Bytes diff  : {len(changed):,}")
        print(f"Hamming     : {hamming:,} bits")
        print(f"Similarity  : {sim:.2f}%")
        for algo in ("SHA-256", "MD5"):
            ha, hb = hashes_a[algo], hashes_b[algo]
            eq = "=" if ha == hb else "≠"
            print(f"{algo:<10}  {ha[:32]}  {eq}  {hb[:32]}")

    if save:
        _save_report("cli", {
            "file_a":            str(path_a),
            "file_b":            str(path_b),
            "identical":         match,
            "bytes_different":   len(changed),
            "hamming_bits":      hamming,
            "similarity_pct":    round(sim, 4),
            "hashes_a":          hashes_a,
            "hashes_b":          hashes_b,
        })

    return 0 if match else 1
