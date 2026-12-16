from __future__ import annotations

from typing import Dict, List, Optional, Tuple
import hashlib
import hmac
import math

# ═══════════════════════════════════════════════════════════════
# CORE CRYPTOGRAPHIC / ANALYSIS ENGINE
# ═══════════════════════════════════════════════════════════════


def hamming_distance(a: bytes, b: bytes) -> int:
    """Count differing bits between two byte strings (including length diff)."""
    min_len = min(len(a), len(b))
    dist = sum(bin(x ^ y).count("1") for x, y in zip(a[:min_len], b[:min_len]))
    dist += abs(len(a) - len(b)) * 8
    return dist


def byte_diff(a: bytes, b: bytes) -> List[Tuple[int, Optional[int], Optional[int], bool]]:
    """
    Full byte-level diff.
    Returns list of (offset, byte_a, byte_b, is_match).
    None means the byte doesn't exist in that input.
    """
    max_len = max(len(a), len(b), 1)
    return [
        (i,
         a[i] if i < len(a) else None,
         b[i] if i < len(b) else None,
         (i < len(a) and i < len(b) and a[i] == b[i]))
        for i in range(max_len)
    ]


def similarity_score(a: bytes, b: bytes) -> float:
    """Byte-level Jaccard-style similarity percentage."""
    if not a and not b:
        return 100.0
    if not a or not b:
        return 0.0
    matches = sum(1 for x, y in zip(a, b) if x == y)
    return matches / max(len(a), len(b)) * 100.0


def levenshtein_distance(a: bytes, b: bytes, cap: int = 1024) -> int:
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


def entropy(data: bytes) -> float:
    """Shannon entropy in bits per byte."""
    if not data:
        return 0.0
    freq = [0] * 256
    for b in data:
        freq[b] += 1
    n    = len(data)
    ent  = 0.0
    for f in freq:
        if f:
            p    = f / n
            ent -= p * math.log2(p)
    return ent


def byte_frequency(data: bytes) -> Dict[int, int]:
    freq = {}
    for b in data:
        freq[b] = freq.get(b, 0) + 1
    return freq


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
        if b"{" in data[:256]:
            return "Possible JSON"
        return "UTF-8 Text"
    return "Binary Data"
