from __future__ import annotations

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _section, color, pause
from .crypto_engine import _safe_equal, hamming_distance, similarity_score
from .input_helpers import _ask, _ask_yesno, decode_value
from .render_engine import _identity_block, _print_side_by_side
from .report_writer import _save_report
from .spinner import _progress_bar

# ═══════════════════════════════════════════════════════════════
# ACTION 1 — COMPARE HASHES
# ═══════════════════════════════════════════════════════════════


def action_hashes():
    show_banner()
    _section("COMPARE HASHES")
    _info("Timing-safe comparison of two cryptographic hash values.")
    _info("Accepts hex, base64, or raw text.")
    print()

    a_raw = _ask("Hash A (hex / base64 / text)")
    b_raw = _ask("Hash B (hex / base64 / text)")

    if not a_raw or not b_raw:
        _err("Both inputs are required.")
        pause(); return

    kind_a, a = decode_value(a_raw)
    kind_b, b = decode_value(b_raw)

    match   = _safe_equal(a, b)
    hamming = hamming_distance(a, b)
    sim     = similarity_score(a, b)

    print()
    print(SEP2)
    _section("COMPARISON RESULT")
    _identity_block(match)
    print()

    _hit("Read as",           f"A: {kind_a}   B: {kind_b}")
    _hit("Length A",          f"{len(a)} bytes  ({len(a)*8} bits)")
    _hit("Length B",          f"{len(b)} bytes  ({len(b)*8} bits)")
    _hit("Timing-safe equal", color("YES ✔", C.GREEN + C.BOLD) if match
                               else color("NO  ✘", C.RED + C.BOLD))
    _hit("Hamming distance",  f"{hamming} bits differ",
         C.GREEN if hamming == 0 else C.RED)
    _hit("Similarity",        _progress_bar(sim, 30,
         C.GREEN if sim == 100 else C.ORANGE))

    if len(a) == len(b):
        _section("HEX — SIDE BY SIDE")
        _print_side_by_side("A", a.hex(), "B", b.hex(), width=64)

    if not match and len(a) == len(b):
        _section("BIT-LEVEL DIFF  (first 16 changed bytes)")
        changed = [(i, a[i], b[i]) for i in range(min(len(a), len(b)))
                   if a[i] != b[i]]
        for i, ba, bb in changed[:16]:
            xor  = ba ^ bb
            bits = bin(xor).count("1")
            col  = C.YELLOW if bits <= 2 else C.RED
            print(
                f"  {color(f'byte {i:04d}', C.DIM)}"
                f"  A={color(f'{ba:02x}', C.RED)}"
                f"  B={color(f'{bb:02x}', C.ORANGE)}"
                f"  XOR={color(f'{xor:02x}', C.YELLOW)}"
                f"  {color(f'{bits} bit(s) differ', col)}"
            )
        if len(changed) > 16:
            print(color(f"\n  … {len(changed)-16} more differing bytes", C.DIM))

    print()
    print(SEP2)

    if _ask_yesno("Save report?", "n"):
        _save_report("hash", {
            "read_as":          f"A: {kind_a}, B: {kind_b}",
            "hash_a":           a.hex(),
            "hash_b":           b.hex(),
            "length_a":         len(a),
            "length_b":         len(b),
            "identical":        match,
            "hamming_distance": hamming,
            "similarity_pct":   round(sim, 4),
        })

    pause()
