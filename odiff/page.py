from __future__ import annotations

from typing import Any, Dict, List

from .config import DEV, SITE, TOOL, VERSION
from .htmlkit import html_chip, html_page, html_search, html_table, html_tiles

_TITLES = {"hash": "Two values", "files": "Two files", "cli": "Two files", "text": "Two texts", "multihash": "Ten digests",
           "byte_analysis": "Bytes in detail", "inspect": "One value", "dirs": "Two directories"}


def _digest_rows(d: Dict[str, Any]) -> List[List[Any]]:
    a, b = d.get("hashes_a"), d.get("hashes_b")
    if a and b:
        return [[(html_chip("equal" if a[k] == b.get(k) else "different", "low" if a[k] == b.get(k) else "high"), ""), k, a[k], b.get(k, "")] for k in a]
    if isinstance(d.get("hashes"), list):
        return [[(html_chip("equal" if h["match"] else "different", "low" if h["match"] else "high"), ""), h["algorithm"], h["hash_a"], h["hash_b"]] for h in d["hashes"]]
    return []


def report_page(name: str, d: Dict[str, Any]) -> str:
    """Any report as a self-contained page; every text is escaped."""
    same = d.get("identical")
    if name == "dirs":
        same = not (d["changed"] or d["only_a"] or d["only_b"] or d["not_readable"])
    tiles = []
    if same is not None:
        tiles.append(("Result", "IDENTICAL" if same else "DIFFERENT" if not d.get("not_readable") or d["changed"] or d["only_a"] or d["only_b"] else "NOT COMPLETE", ""))
    for key, label in (("similarity_pct", "Similarity %"), ("bytes_different", "Bytes different"), ("hamming_bits", "Bits different"), ("files_a", "Files in A"), ("files_b", "Files in B")):
        if key in d:
            tiles.append((label, str(d[key]), ""))
    body = html_tiles(tiles) if tiles else ""
    skip = {"tool", "version", "developer", "website", "timestamp", "hashes_a", "hashes_b", "hashes", "changed", "only_a", "only_b", "not_readable", "diff", "first_changed"}
    body += "<h2>Facts</h2>" + html_table(["Name", "Value"], [[k.replace("_", " "), v] for k, v in d.items() if k not in skip])
    digests = _digest_rows(d)
    if digests:
        body += "<h2>Digests</h2>" + html_table(["", "Algorithm", "A", "B"], digests)
    elif isinstance(d.get("hashes"), dict):
        body += "<h2>Digests</h2>" + html_table(["Algorithm", "Digest"], list(d["hashes"].items()))
    if d.get("first_changed"):
        body += "<h2>First changed bytes</h2>" + html_table(["Offset", "A", "B"], [[f"0x{o:x}", *("—" if v is None else f"{v:02x}" for v in (x, y))] for o, x, y in d["first_changed"]], True)
    if name == "dirs":
        rows = [["changed", f] for f in d["changed"]] + [["only in A", f] for f in d["only_a"]] + [["only in B", f] for f in d["only_b"]] + [["not readable", f] for f in d["not_readable"]]
        body += "<h2>Files that differ</h2>" + (html_search("Filter by name…") + html_table(["What", "File"], rows, True) if rows else "<p>none</p>")
    if d.get("diff"):
        body += "<h2>Lines that differ</h2>" + html_table(["Line"], [[line] for line in d["diff"]])
    return html_page(TOOL, VERSION, f"{DEV} · {SITE}", _TITLES.get(name, name), [("Time", d["timestamp"][:19].replace("T", " "))], body)
