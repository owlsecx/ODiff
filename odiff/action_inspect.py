from __future__ import annotations

import base64

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _plain, _section, color, pause
from .crypto_engine import _detect_type, _hash_all, byte_frequency, entropy
from .input_helpers import _ask_yesno, _read_value
from .render_engine import _entropy_bar, _hex_dump
from .report_writer import _save_report
from .spinner import Spinner, _progress_bar

# ═══════════════════════════════════════════════════════════════
# ACTION 6 — SINGLE-VALUE INSPECT
# ═══════════════════════════════════════════════════════════════


def action_inspect():
    """
    Detailed forensic inspection of a single value:
    all hashes, entropy, type detection, frequency, hex dump.
    """
    show_banner()
    _section("SINGLE VALUE INSPECT")
    _info("Full cryptographic profile of one input.")
    print()

    data = _read_value("Value to inspect")
    if not data:
        _err("Empty input."); pause(); return

    sp = Spinner("Computing profile")
    sp.tick()
    hashes  = _hash_all(data)
    sp.tick()
    ent     = entropy(data)
    freq    = byte_frequency(data)
    sp.tick()
    dtype   = _detect_type(data)
    sp.done("Done")

    print()
    print(SEP2)
    _section("PROFILE")
    _hit("Size",          f"{len(data):,} bytes  ({len(data)*8:,} bits)")
    _hit("Detected type", dtype)
    _hit("Entropy",       _entropy_bar(ent))
    _hit("Unique bytes",  f"{len(set(data))}/256")

    # Interpret entropy
    if ent < 1.0:
        _info("Entropy very low → likely constant / padding data.")
    elif ent < 4.0:
        _info("Entropy low → structured text or sparse binary.")
    elif ent < 6.5:
        _info("Entropy moderate → compressed, encrypted, or mixed data.")
    elif ent < 7.5:
        _info("Entropy high → likely compressed data.")
    else:
        _info("Entropy very high → likely encrypted or random data.")

    _section("ALL HASH DIGESTS")
    for algo, digest in hashes.items():
        print(f"  {color(algo, C.CYAN):<12}  {color(digest, C.WHITE)}")

    _section("BASE ENCODINGS")
    if len(data) <= 256:
        print(f"  {color('HEX', C.DIM):<12}  {color(data.hex(), C.WHITE)}")
        print(f"  {color('BASE64', C.DIM):<12}  {color(base64.b64encode(data).decode(), C.WHITE)}")
        try:
            txt = data.decode("utf-8")
            print(f"  {color('UTF-8', C.DIM):<12}  {color(_plain(txt[:120]), C.WHITE)}")
        except UnicodeDecodeError:
            _info("Not valid UTF-8 text.")
    else:
        _info("Data > 256 bytes — base encodings omitted.")

    _section("TOP-10 BYTE FREQUENCY")
    top = sorted(freq.items(), key=lambda x: -x[1])[:10]
    for bval, cnt in top:
        pct = cnt / len(data) * 100
        ch  = chr(bval) if 0x20 <= bval < 0x7F else "."
        bar = _progress_bar(pct, 20, C.BLUE)
        print(f"  0x{bval:02x}  {color(ch, C.WHITE)}  ×{cnt:<6}  {bar}")

    _section("HEX DUMP  (first 256 bytes)")
    _hex_dump(data, 256)

    print()
    print(SEP2)

    if _ask_yesno("Save report?", "n"):
        _save_report("inspect", {
            "size":         len(data),
            "type":         dtype,
            "entropy":      round(ent, 4),
            "unique_bytes": len(set(data)),
            "hashes":       hashes,
            "base64":       base64.b64encode(data).decode() if len(data) <= 256 else "…",
        })

    pause()
