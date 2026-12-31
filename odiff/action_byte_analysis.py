from __future__ import annotations

import itertools

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _section, _warn, color, pause
from .crypto_engine import Difference, _detect_type, byte_diff, byte_frequency, edits_text, entropy, levenshtein_distance
from .input_helpers import _ask_yesno, _read_value
from .render_engine import _entropy_bar, _print_bit_heatmap, _print_byte_diff_table
from .report_writer import _save_report
from .spinner import Spinner, _progress_bar

# ═══════════════════════════════════════════════════════════════
# ACTION 5 — DEEP BYTE ANALYSIS
# ═══════════════════════════════════════════════════════════════


def action_byte_analysis():
    show_banner()
    _section("DEEP BYTE ANALYSIS")
    _info("XOR result, Hamming distance, byte frequency,")
    _info("Shannon entropy, and per-byte bit heatmap.")
    print()

    a_data = _read_value("Value A")
    if not a_data:
        _err("Empty input A."); pause(); return

    b_data = _read_value("Value B")
    if not b_data:
        _err("Empty input B."); pause(); return

    sp = Spinner("Analysing")
    sp.tick()
    n = min(len(a_data), len(b_data))
    xor_result = (int.from_bytes(a_data[:n], "big") ^ int.from_bytes(b_data[:n], "big")).to_bytes(n, "big")
    sp.tick()
    d          = Difference(a_data, b_data)
    changed    = d.first
    diff       = byte_diff(a_data[:64], b_data[:64])
    sp.tick()
    hamming    = d.bits
    sim        = d.similarity
    lev        = levenshtein_distance(a_data, b_data)
    sp.tick()
    ent_a      = entropy(a_data)
    ent_b      = entropy(b_data)
    freq_a     = byte_frequency(a_data)
    freq_b     = byte_frequency(b_data)
    type_a     = _detect_type(a_data)
    type_b     = _detect_type(b_data)
    sp.done("Analysis complete")

    print()
    print(SEP2)
    _section("STATISTICS")
    _hit("Length A",          f"{len(a_data):,} bytes")
    _hit("Length B",          f"{len(b_data):,} bytes")
    _hit("Type A",            type_a)
    _hit("Type B",            type_b)
    _hit("Bytes differ",      f"{d.changed:,}",
         C.GREEN if not changed else C.RED)
    _hit("Hamming distance",  f"{hamming:,} bits",
         C.GREEN if hamming == 0 else C.RED)
    _hit("Edit distance",     edits_text(lev, a_data, b_data),
         C.GREEN if lev == 0 else C.ORANGE)
    _hit("Similarity",        _progress_bar(sim, 30,
         C.GREEN if sim == 100 else C.ORANGE))
    _hit("Entropy A",         _entropy_bar(ent_a))
    _hit("Entropy B",         _entropy_bar(ent_b))

    # Unique bytes in each
    uniq_a = set(a_data)
    uniq_b = set(b_data)
    shared  = uniq_a & uniq_b
    _hit("Unique byte values A",  f"{len(uniq_a)}/256")
    _hit("Unique byte values B",  f"{len(uniq_b)}/256")
    _hit("Shared byte values",    f"{len(shared)}/256")

    # Top-5 bytes
    _section("TOP-5 BYTE VALUES")
    top_a = sorted(freq_a.items(), key=lambda x: -x[1])[:5]
    top_b = sorted(freq_b.items(), key=lambda x: -x[1])[:5]
    print(f"  {'A':^30}  {'B':^30}")
    print(color("  " + "─" * 62, C.DIM))
    for (ba, fa), (bb, fb) in itertools.zip_longest(top_a, top_b, fillvalue=(0, 0)):
        left  = f"  0x{ba:02x} ({chr(ba) if 0x20<=ba<0x7F else '.'})  ×{fa:,}"
        right = f"  0x{bb:02x} ({chr(bb) if 0x20<=bb<0x7F else '.'})  ×{fb:,}"
        print(color(f"  {left:<30}  {right:<30}", C.WHITE))

    # XOR result
    _section("XOR RESULT  (A ⊕ B)")
    if xor_result:
        non_zero = len(xor_result) - xor_result.count(0)
        xor_hex  = xor_result.hex()
        print(f"  {color(xor_hex[:80], C.YELLOW)}")
        if len(xor_hex) > 80:
            print(color(f"  … ({len(xor_hex)//2} bytes total)", C.DIM))
        _hit("Non-zero XOR bytes", f"{non_zero:,}",
             C.GREEN if non_zero == 0 else C.RED)
        if len(a_data) != len(b_data):
            _warn(f"Lengths differ — XOR only over the first {len(xor_result):,} bytes.")
        elif non_zero == 0:
            _ok("XOR = 0x00…00  — values are bitwise identical.")
        xor_ent = entropy(xor_result)
        _hit("XOR entropy", _entropy_bar(xor_ent))
    else:
        _warn("Nothing to compare.")

    # Byte diff table
    if changed:
        limit = min(d.changed, 128)
        _section(f"BYTE DIFF TABLE  (first {limit} changed bytes)")
        _print_byte_diff_table(changed, limit)

    # Bit heatmap (capped at 64 bytes)
    if len(a_data) <= 128 and len(b_data) <= 128:
        _section("BIT-CHANGE HEATMAP  (per byte)")
        _print_bit_heatmap(diff, 64)
    else:
        _section("BIT-CHANGE HEATMAP  (first 64 bytes)")
        _print_bit_heatmap(diff, 64)

    print()
    print(SEP2)

    if _ask_yesno("Save report?", "n"):
        _save_report("byte_analysis", {
            "size_a":           len(a_data),
            "size_b":           len(b_data),
            "type_a":           type_a,
            "type_b":           type_b,
            "bytes_different":  d.changed,
            "first_changed":    [x[:3] for x in changed[:500]],
            "hamming_bits":     hamming,
            "edit_distance":    lev,
            "similarity_pct":   round(sim, 4),
            "entropy_a":        round(ent_a, 4),
            "entropy_b":        round(ent_b, 4),
            "xor_hex":          xor_result[:4096].hex(),
            "xor_non_zero":     len(xor_result) - xor_result.count(0),
            "unique_bytes_a":   len(uniq_a),
            "unique_bytes_b":   len(uniq_b),
            "shared_bytes":     len(shared),
            "diff_offsets":     [x[0] for x in changed[:100]],
        })

    pause()
