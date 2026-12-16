from __future__ import annotations

from pathlib import Path
from typing import Tuple
import base64
import difflib
import itertools

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _section, color, pause
from .crypto_engine import _safe_equal, hamming_distance, levenshtein_distance, similarity_score
from .input_helpers import _ask, _ask_yesno
from .render_engine import _identity_block
from .report_writer import _save_report
from .spinner import _progress_bar

# ═══════════════════════════════════════════════════════════════
# ACTION 3 — COMPARE TEXT / KEYS
# ═══════════════════════════════════════════════════════════════


def action_text():
    show_banner()
    _section("COMPARE TEXT / KEYS")
    _info("Side-by-side text comparison: unified diff, char diff, similarity.")
    _info("Auto-detects hex / base64 / plain text / file paths.")
    print()

    a_raw = _ask("Value A  (text / hex / b64 / file path)")
    b_raw = _ask("Value B  (text / hex / b64 / file path)")

    def _smart_read(s: str) -> Tuple[str, bytes]:
        s = s.strip()
        if Path(s).exists():
            try:
                raw = Path(s).read_bytes()
                try:
                    return raw.decode("utf-8"), raw
                except UnicodeDecodeError:
                    return raw.hex(), raw
            except OSError:
                pass
        # Hex
        clean = s.replace(":", "").replace(" ", "").replace("-", "")
        if all(c in "0123456789abcdefABCDEF" for c in clean) and len(clean) % 2 == 0 and clean:
            try:
                b = bytes.fromhex(clean)
                try:
                    return b.decode("utf-8"), b
                except UnicodeDecodeError:
                    return b.hex(), b
            except ValueError:
                pass
        # Base64
        try:
            b = base64.b64decode(s + "==")
            if base64.b64encode(b).decode().rstrip("=") == s.rstrip("="):
                try:
                    return b.decode("utf-8"), b
                except UnicodeDecodeError:
                    return b.hex(), b
        except Exception:
            pass
        return s, s.encode("utf-8")

    text_a, bytes_a = _smart_read(a_raw)
    text_b, bytes_b = _smart_read(b_raw)

    if not text_a and not text_b:
        _err("Both inputs are empty.")
        pause(); return

    match   = _safe_equal(bytes_a, bytes_b)
    sim     = similarity_score(bytes_a, bytes_b)
    hamming = hamming_distance(bytes_a, bytes_b)
    lev     = levenshtein_distance(bytes_a, bytes_b)

    diff_lines = list(difflib.unified_diff(
        text_a.splitlines(keepends=True),
        text_b.splitlines(keepends=True),
        fromfile="A", tofile="B", lineterm=""
    ))

    print()
    print(SEP2)
    _section("COMPARISON RESULT")
    _identity_block(match)
    print()

    _hit("Identical",       color("YES ✔", C.GREEN + C.BOLD) if match
                             else color("NO  ✘", C.RED + C.BOLD))
    _hit("Length A",        f"{len(bytes_a)} bytes")
    _hit("Length B",        f"{len(bytes_b)} bytes")
    _hit("Hamming",         f"{hamming} bits differ",
         C.GREEN if hamming == 0 else C.RED)
    _hit("Edit distance",   f"{lev} edits",
         C.GREEN if lev == 0 else C.ORANGE)
    _hit("Similarity",      _progress_bar(sim, 30,
         C.GREEN if sim == 100 else C.ORANGE))

    if diff_lines:
        _section(f"UNIFIED DIFF  ({len(diff_lines)} lines)")
        for line in diff_lines[:80]:
            if line.startswith("+++") or line.startswith("---"):
                print(f"  {color(line, C.DIM)}")
            elif line.startswith("@@"):
                print(f"  {color(line, C.CYAN)}")
            elif line.startswith("+"):
                print(f"  {color(line, C.GREEN)}")
            elif line.startswith("-"):
                print(f"  {color(line, C.RED)}")
            else:
                print(f"  {color(line, C.DIM)}")
        if len(diff_lines) > 80:
            print(color(f"\n  … {len(diff_lines)-80} more diff lines", C.DIM))
    else:
        _ok("No textual differences detected.")

    # Char-level diff for short inputs
    if len(text_a) <= 160 and len(text_b) <= 160 and not match:
        _section("CHARACTER-LEVEL DIFF")
        max_len = max(len(text_a), len(text_b))
        row_a   = ""
        row_b   = ""
        for ca, cb in itertools.zip_longest(text_a, text_b, fillvalue=" "):
            if ca == cb:
                row_a += color(ca, C.DIM)
                row_b += color(cb, C.DIM)
            else:
                row_a += color(ca, C.RED + C.BOLD)
                row_b += color(cb, C.GREEN + C.BOLD)
        print(f"  A: {row_a}")
        print(f"  B: {row_b}")

    # Word-level diff if multiline
    words_a = text_a.split()
    words_b = text_b.split()
    if not match and len(words_a) > 1 and len(words_b) > 1:
        _section("WORD-LEVEL DIFF  (opcodes)")
        matcher = difflib.SequenceMatcher(None, words_a, words_b)
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "equal":
                continue
            a_words = " ".join(words_a[i1:i2])
            b_words = " ".join(words_b[j1:j2])
            if tag == "replace":
                print(f"  {color('REPLACE', C.ORANGE)}  "
                      f"{color(a_words, C.RED)} → {color(b_words, C.GREEN)}")
            elif tag == "delete":
                print(f"  {color('DELETE', C.RED)}   {color(a_words, C.RED)}")
            elif tag == "insert":
                print(f"  {color('INSERT', C.GREEN)}   {color(b_words, C.GREEN)}")

    print()
    print(SEP2)

    if _ask_yesno("Save report?", "n"):
        _save_report("text", {
            "length_a":        len(bytes_a),
            "length_b":        len(bytes_b),
            "identical":       match,
            "hamming_bits":    hamming,
            "edit_distance":   lev,
            "similarity_pct":  round(sim, 4),
            "diff_lines":      len(diff_lines),
        })

    pause()
