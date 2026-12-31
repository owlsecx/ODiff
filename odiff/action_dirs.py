from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple
import hashlib
import os

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _plain, _section, _warn, color, pause
from .input_helpers import _ask, _ask_yesno
from .report_writer import _save_report
from .spinner import Spinner

# ═══════════════════════════════════════════════════════════════
# ACTION 7 — COMPARE DIRECTORIES  (recursive)
# ═══════════════════════════════════════════════════════════════


def _index_dir(root: Path) -> Tuple[Dict[str, str], List[str]]:
    """(relative path -> SHA-256 of every file, what cannot be read)"""
    index: Dict[str, str] = {}
    problems: List[str] = []
    for folder, dirs, files in os.walk(root, onerror=lambda e: problems.append(f"{e.filename}: {e.strerror}")):
        dirs.sort()
        for name in sorted(files + [d for d in dirs if os.path.islink(os.path.join(folder, d))]):
            path = Path(folder) / name
            rel  = str(path.relative_to(root))
            try:
                if path.is_symlink():           # the link itself, not what it points to
                    index[rel] = "link to " + os.readlink(path)
                    continue
                if not path.is_file():
                    index[rel] = "special file"
                    continue
                h = hashlib.sha256()
                with open(path, "rb") as fh:
                    for block in iter(lambda: fh.read(1 << 20), b""):
                        h.update(block)
                index[rel] = h.hexdigest()
            except OSError as e:
                problems.append(f"{rel}: {e.strerror or e}")
    return index, problems

def action_dirs():
    show_banner()
    _section("COMPARE DIRECTORIES  (recursive)")
    _info("SHA-256 every file in two folders and report")
    _info("identical / changed / added / removed files.")
    print()

    dir_a = _ask("Directory A path")
    dir_b = _ask("Directory B path")
    pa, pb = (Path(d.strip("'\"")).expanduser() for d in (dir_a, dir_b))
    if not dir_a or not dir_b or not pa.is_dir() or not pb.is_dir():
        _err("Both paths must be existing directories.")
        pause(); return

    sp = Spinner("Indexing directories")
    sp.tick(); ia, bad_a = _index_dir(pa)
    sp.tick(); ib, bad_b = _index_dir(pb)
    sp.done("Indexed")

    # a file that one side cannot read is neither equal nor missing
    unknown = [f"A: {p}" for p in bad_a] + [f"B: {p}" for p in bad_b]
    skip = {p.split(": ")[0] for p in bad_a + bad_b}
    set_a, set_b = set(ia) - skip, set(ib) - skip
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

    if unknown:
        _hit("Not readable", f"{len(unknown):,}", C.RED)
        for p in unknown[:20]:
            print(f"  {color('?', C.RED)}  {color(_plain(p), C.WHITE)}")
    if not (changed or only_a or only_b):
        print()
        if unknown:
            _warn("No difference found, but not everything could be read.")
        else:
            _ok("Directories are identical.")

    if changed:
        _section(f"CHANGED  (showing first {min(len(changed),100)})")
        for f in changed[:100]:
            print(f"  {color('~', C.RED)}  {color(_plain(f), C.WHITE)}")
    if only_a:
        _section(f"ONLY IN A — removed in B  (first {min(len(only_a),100)})")
        for f in only_a[:100]:
            print(f"  {color('-', C.ORANGE)}  {color(_plain(f), C.WHITE)}")
    if only_b:
        _section(f"ONLY IN B — added in B  (first {min(len(only_b),100)})")
        for f in only_b[:100]:
            print(f"  {color('+', C.GREEN)}  {color(_plain(f), C.WHITE)}")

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
            "not_readable": unknown,
        })
    pause()
