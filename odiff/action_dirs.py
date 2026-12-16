from __future__ import annotations

from pathlib import Path
from typing import Dict
import hashlib

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _section, color, pause
from .input_helpers import _ask, _ask_yesno
from .report_writer import _save_report
from .spinner import Spinner

# ═══════════════════════════════════════════════════════════════
# ACTION 7 — COMPARE DIRECTORIES  (recursive)
# ═══════════════════════════════════════════════════════════════


def _index_dir(root: Path) -> Dict[str, str]:
    """Map relative path -> SHA-256 for every file under root."""
    index: Dict[str, str] = {}
    for f in sorted(root.rglob("*")):
        if f.is_file():
            try:
                index[str(f.relative_to(root))] = hashlib.sha256(f.read_bytes()).hexdigest()
            except OSError:
                pass
    return index


def action_dirs():
    show_banner()
    _section("COMPARE DIRECTORIES  (recursive)")
    _info("SHA-256 every file in two folders and report")
    _info("identical / changed / added / removed files.")
    print()

    dir_a = _ask("Directory A path")
    dir_b = _ask("Directory B path")
    pa, pb = Path(dir_a), Path(dir_b)
    if not pa.is_dir() or not pb.is_dir():
        _err("Both paths must be existing directories.")
        pause(); return

    sp = Spinner("Indexing directories")
    sp.tick(); ia = _index_dir(pa)
    sp.tick(); ib = _index_dir(pb)
    sp.done("Indexed")

    set_a, set_b = set(ia), set(ib)
    only_a  = sorted(set_a - set_b)
    only_b  = sorted(set_b - set_a)
    common  = sorted(set_a & set_b)
    changed = [f for f in common if ia[f] != ib[f]]
    same    = [f for f in common if ia[f] == ib[f]]

    print()
    print(SEP2)
    _section("SUMMARY")
    _hit("Files in A",  f"{len(ia):,}")
    _hit("Files in B",  f"{len(ib):,}")
    _hit("Identical",   f"{len(same):,}", C.GREEN)
    _hit("Changed",     f"{len(changed):,}", C.GREEN if not changed else C.RED)
    _hit("Only in A",   f"{len(only_a):,}", C.GREEN if not only_a else C.ORANGE)
    _hit("Only in B",   f"{len(only_b):,}", C.GREEN if not only_b else C.ORANGE)

    if not (changed or only_a or only_b):
        print()
        _ok("Directories are identical.")

    if changed:
        _section(f"CHANGED  (showing first {min(len(changed),100)})")
        for f in changed[:100]:
            print(f"  {color('~', C.RED)}  {color(f, C.WHITE)}")
    if only_a:
        _section(f"ONLY IN A — removed in B  (first {min(len(only_a),100)})")
        for f in only_a[:100]:
            print(f"  {color('-', C.ORANGE)}  {color(f, C.WHITE)}")
    if only_b:
        _section(f"ONLY IN B — added in B  (first {min(len(only_b),100)})")
        for f in only_b[:100]:
            print(f"  {color('+', C.GREEN)}  {color(f, C.WHITE)}")

    print()
    print(SEP2)
    if _ask_yesno("Save report?", "n"):
        _save_report("dirs", {
            "dir_a":     str(pa),
            "dir_b":     str(pb),
            "files_a":   len(ia),
            "files_b":   len(ib),
            "identical": len(same),
            "changed":   changed,
            "only_a":    only_a,
            "only_b":    only_b,
        })
    pause()
