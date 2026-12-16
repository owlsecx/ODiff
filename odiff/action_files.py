from __future__ import annotations

from datetime import datetime
from pathlib import Path

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _section, _warn, pause
from .config import MAX_INLINE
from .crypto_engine import _detect_type, _hash_all, _safe_equal, byte_diff, entropy, hamming_distance, levenshtein_distance, similarity_score
from .input_helpers import _ask, _ask_yesno
from .render_engine import _entropy_bar, _hex_dump, _identity_block, _print_byte_diff_table, _print_hash_table
from .report_writer import _save_report
from .spinner import Spinner, _progress_bar

# ═══════════════════════════════════════════════════════════════
# ACTION 2 — COMPARE FILES
# ═══════════════════════════════════════════════════════════════


def action_files():
    show_banner()
    _section("COMPARE FILES")
    _info("Full byte-level file comparison with hash verification.")
    _info("Supports any binary or text file.")
    print()

    path_a = _ask("File A path")
    path_b = _ask("File B path")

    sp = Spinner("Loading files")
    for p, lbl in [(path_a, "A"), (path_b, "B")]:
        sp.tick()
        if not Path(p).exists():
            sp.fail(f"File {lbl} not found: {p}")
            pause(); return

    try:
        sp.tick()
        data_a = Path(path_a).read_bytes()
        sp.tick()
        data_b = Path(path_b).read_bytes()
        sp.done("Files loaded")
    except OSError as e:
        sp.fail(str(e))
        _err(str(e)); pause(); return

    # Warn on huge files
    if len(data_a) > MAX_INLINE or len(data_b) > MAX_INLINE:
        _warn("Large files detected — byte diff display limited to first 512 bytes.")

    sp2 = Spinner("Computing analysis")
    sp2.tick()
    match    = _safe_equal(data_a, data_b)
    sp2.tick()
    hamming  = hamming_distance(data_a, data_b)
    sim      = similarity_score(data_a, data_b)
    sp2.tick()
    lev      = levenshtein_distance(data_a, data_b)
    ent_a    = entropy(data_a)
    ent_b    = entropy(data_b)
    sp2.tick()
    diff     = byte_diff(data_a, data_b)
    changed  = [d for d in diff if not d[3]]
    sp2.tick()
    hashes_a = _hash_all(data_a)
    hashes_b = _hash_all(data_b)
    type_a   = _detect_type(data_a)
    type_b   = _detect_type(data_b)
    sp2.done("Analysis complete")

    print()
    print(SEP2)
    _section("FILE OVERVIEW")
    _hit("File A",        f"{Path(path_a).name}  ({len(data_a):,} bytes)")
    _hit("File B",        f"{Path(path_b).name}  ({len(data_b):,} bytes)")
    _hit("Type A",        type_a)
    _hit("Type B",        type_b)
    _hit("Modified A",    datetime.fromtimestamp(
                              Path(path_a).stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"))
    _hit("Modified B",    datetime.fromtimestamp(
                              Path(path_b).stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"))

    print()
    _identity_block(match)
    print()

    _hit("Bytes different",    f"{len(changed):,}  /  {max(len(data_a), len(data_b)):,}",
         C.GREEN if not changed else C.RED)
    _hit("Hamming distance",   f"{hamming:,} bits",
         C.GREEN if hamming == 0 else C.RED)
    _hit("Edit distance",      f"{lev:,} edits  (cap 1024 bytes)",
         C.GREEN if lev == 0 else C.ORANGE)
    _hit("Similarity",         _progress_bar(sim, 30,
         C.GREEN if sim == 100 else C.ORANGE))
    _hit("Entropy A",          _entropy_bar(ent_a))
    _hit("Entropy B",          _entropy_bar(ent_b))

    _section("HASH TABLE")
    all_match = _print_hash_table(hashes_a, hashes_b)
    print()
    if all_match:
        _ok("All hashes match — files are identical.")
    else:
        _warn("Hash mismatches detected.")

    if changed:
        _section(f"FIRST CHANGED BYTES  (showing first {min(len(changed), 64)})")
        _print_byte_diff_table(changed[:64], 64)

    _section("HEX DUMP — FILE A  (first 128 bytes)")
    _hex_dump(data_a, 128)

    if data_a[:128] != data_b[:128]:
        _section("HEX DUMP — FILE B  (first 128 bytes)")
        _hex_dump(data_b, 128)

    print()
    print(SEP2)

    if _ask_yesno("Save report?", "y"):
        _save_report("files", {
            "file_a":              str(path_a),
            "file_b":              str(path_b),
            "size_a":              len(data_a),
            "size_b":              len(data_b),
            "type_a":              type_a,
            "type_b":              type_b,
            "identical":           match,
            "bytes_different":     len(changed),
            "hamming_bits":        hamming,
            "edit_distance":       lev,
            "similarity_pct":      round(sim, 4),
            "entropy_a":           round(ent_a, 4),
            "entropy_b":           round(ent_b, 4),
            "hashes_a":            hashes_a,
            "hashes_b":            hashes_b,
            "first_diff_offsets":  [d[0] for d in changed[:50]],
        })

    pause()
