from __future__ import annotations

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _section, _warn, color, pause
from .crypto_engine import _hash_all, _safe_equal, entropy, similarity_score
from .input_helpers import _ask_yesno, _read_value
from .render_engine import _entropy_bar
from .report_writer import _save_report
from .spinner import Spinner, _progress_bar

# ═══════════════════════════════════════════════════════════════
# ACTION 4 — MULTI-HASH COMPARE
# ═══════════════════════════════════════════════════════════════


def action_multi_hash():
    show_banner()
    _section("MULTI-HASH COMPARISON")
    _info("Compute 10 hash algorithms for two inputs and compare every digest.")
    print()

    a_data = _read_value("Input A")
    if not a_data:
        _err("Input A is empty."); pause(); return

    b_data = _read_value("Input B")
    if not b_data:
        _err("Input B is empty."); pause(); return

    sp = Spinner("Computing hashes")
    sp.tick()
    hashes_a = _hash_all(a_data)
    sp.tick()
    hashes_b = _hash_all(b_data)
    sp.tick()
    match_raw = _safe_equal(a_data, b_data)
    sim       = similarity_score(a_data, b_data)
    ent_a     = entropy(a_data)
    ent_b     = entropy(b_data)
    sp.done("Done")

    print()
    print(SEP2)
    _section("MULTI-HASH TABLE")
    _hit("Size A",          f"{len(a_data):,} bytes")
    _hit("Size B",          f"{len(b_data):,} bytes")
    _hit("Raw data",        color("IDENTICAL", C.GREEN + C.BOLD) if match_raw
                             else color("DIFFERENT", C.RED + C.BOLD))
    _hit("Byte similarity", _progress_bar(sim, 30,
         C.GREEN if sim == 100 else C.ORANGE))
    _hit("Entropy A",       _entropy_bar(ent_a))
    _hit("Entropy B",       _entropy_bar(ent_b))
    print()

    results   = []
    all_same  = True
    for algo in hashes_a:
        ha    = hashes_a[algo]
        hb    = hashes_b.get(algo, "—")
        same  = (ha == hb)
        if not same:
            all_same = False
        icon  = color("=", C.GREEN) if same else color("≠", C.RED)
        col_a = C.GREEN if same else C.RED
        col_b = C.GREEN if same else C.ORANGE
        # Truncate for wide display
        print(
            f"  {color(algo, C.WHITE):<12}"
            f"  {color(ha[:40], col_a)}"
            f"  {icon}"
            f"  {color(hb[:40], col_b)}"
        )
        results.append({
            "algorithm": algo,
            "hash_a":    ha,
            "hash_b":    hb,
            "match":     same,
        })

    print()
    if all_same:
        _ok("All 10 hashes match — data is identical.")
    else:
        mismatch_count = sum(1 for r in results if not r["match"])
        _warn(f"{mismatch_count} hash algorithm(s) show mismatches — data differs.")

    print()
    print(SEP2)

    if _ask_yesno("Save report?", "n"):
        _save_report("multihash", {
            "size_a":          len(a_data),
            "size_b":          len(b_data),
            "identical":       match_raw,
            "similarity_pct":  round(sim, 4),
            "entropy_a":       round(ent_a, 4),
            "entropy_b":       round(ent_b, 4),
            "hashes":          results,
        })

    pause()
