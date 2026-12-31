from __future__ import annotations

from collections import Counter
from typing import Dict, List, Optional, Tuple
import hashlib
import hmac
import json
import math

# ═══════════════════════════════════════════════════════════════
# CORE CRYPTOGRAPHIC / ANALYSIS ENGINE
# ═══════════════════════════════════════════════════════════════


class Difference:
    """What differs between two byte strings, worked out in blocks: equal
    blocks cost next to nothing, whatever the size."""

    def __init__(self, a: bytes, b: bytes, keep: int = 4096):
        self.length  = max(len(a), len(b))
        self.changed = 0                        # bytes, the longer part included
        self.bits    = 0
        # (offset, byte of A, byte of B, False); None = behind the end
        self.first: List[Tuple[int, Optional[int], Optional[int], bool]] = []
        common = min(len(a), len(b))
        for at in range(0, common, 65536):
            x, y = a[at:min(at + 65536, common)], b[at:min(at + 65536, common)]
            if x == y:
                continue
            xor = (int.from_bytes(x, "big") ^ int.from_bytes(y, "big")).to_bytes(len(x), "big")
            self.changed += len(x) - xor.count(0)
            self.bits    += bin(int.from_bytes(xor, "big")).count("1")
            if len(self.first) < keep:
                self.first += [(at + i, x[i], y[i], False) for i, v in enumerate(xor) if v][:keep - len(self.first)]
        rest = self.length - common
        self.changed += rest
        self.bits    += rest * 8
        for i in range(common, min(self.length, common + keep - len(self.first))):
            self.first.append((i, a[i] if i < len(a) else None, b[i] if i < len(b) else None, False))
        if self.length == 0:
            self.similarity = 100.0
        else:
            # never rounded up to 100 % while something differs
            exact = (self.length - self.changed) / self.length * 100.0
            self.similarity = 100.0 if not self.changed else min(math.floor(exact * 10000) / 10000, 99.9)

def hamming_distance(a: bytes, b: bytes) -> int:
    """Differing bits, the longer part included."""
    return Difference(a, b, 0).bits

def similarity_score(a: bytes, b: bytes) -> float:
    """Equal bytes at equal places, in percent of the longer input."""
    return Difference(a, b, 0).similarity

def byte_diff(a: bytes, b: bytes) -> List[Tuple[int, Optional[int], Optional[int], bool]]:
    """Every byte: (offset, byte of A, byte of B, equal). For short inputs."""
    return [(i, a[i] if i < len(a) else None, b[i] if i < len(b) else None, i < len(a) and i < len(b) and a[i] == b[i])
            for i in range(max(len(a), len(b)))]

EDIT_CAP = 1024                                 # bytes of each input the edit distance looks at

def levenshtein_distance(a: bytes, b: bytes, cap: int = EDIT_CAP) -> int:
    """
    Byte-level Levenshtein edit distance.
    Capped at `cap` bytes to keep it fast.
    """
    a, b = a[:cap], b[:cap]
    if a == b:
        return 0
    la, lb = len(a), len(b)
    if la == 0:
        return lb
    if lb == 0:
        return la
    prev = list(range(lb + 1))
    for i, ca in enumerate(a):
        curr = [i + 1] + [0] * lb
        for j, cb in enumerate(b):
            curr[j + 1] = min(
                prev[j + 1] + 1,
                curr[j] + 1,
                prev[j] + (0 if ca == cb else 1)
            )
        prev = curr
    return prev[lb]


def edits_text(edits: int, a: bytes, b: bytes) -> str:
    """The distance with a word about how far it looked."""
    note = f"  (first {EDIT_CAP} bytes only)" if max(len(a), len(b)) > EDIT_CAP else ""
    return f"{edits:,} edits{note}"

def entropy(data: bytes) -> float:
    """Shannon entropy in bits per byte."""
    if not data:
        return 0.0
    n = len(data)
    return -sum(c / n * math.log2(c / n) for c in Counter(data).values()) + 0.0

def byte_frequency(data: bytes) -> Dict[int, int]:
    return dict(Counter(data))

def _hash_all(data: bytes) -> Dict[str, str]:
    """Compute all standard hashes for data."""
    algos = {
        "MD5":      hashlib.md5,
        "SHA-1":    hashlib.sha1,
        "SHA-224":  hashlib.sha224,
        "SHA-256":  hashlib.sha256,
        "SHA-384":  hashlib.sha384,
        "SHA-512":  hashlib.sha512,
        "SHA3-256": hashlib.sha3_256,
        "SHA3-512": hashlib.sha3_512,
        "BLAKE2b":  lambda d: hashlib.blake2b(d),
        "BLAKE2s":  lambda d: hashlib.blake2s(d),
    }
    results = {}
    for name, fn in algos.items():
        try:
            results[name] = fn(data).hexdigest()
        except Exception:
            results[name] = "—"
    return results


def _safe_equal(a: bytes, b: bytes) -> bool:
    """Constant-time comparison (immune to timing attacks)."""
    return hmac.compare_digest(
        a if a else b"",
        b if b else b""
    )


def _detect_type(data: bytes) -> str:
    """Heuristic content-type detection."""
    if not data:
        return "empty"
    try:
        data.decode("utf-8")
        text = True
    except UnicodeDecodeError:
        text = False
    if data.startswith(b"-----BEGIN"):
        return "PEM/Certificate"
    if data[:4] in (b"\x7fELF", b"MZ\x90\x00"):
        return "Binary Executable"
    if data[:4] == b"\x89PNG":
        return "PNG Image"
    if data[:2] in (b"\xff\xd8", b"BM"):
        return "JPEG/BMP Image"
    if data[:4] == b"PK\x03\x04":
        return "ZIP/JAR Archive"
    if data[:4] == b"%PDF":
        return "PDF Document"
    if text:
        if b"<html" in data[:512].lower():
            return "HTML"
        if data.lstrip()[:1] in (b"{", b"["):
            try:
                json.loads(data)
                return "JSON"
            except ValueError:
                pass
        return "UTF-8 Text"
    return "Binary Data"
