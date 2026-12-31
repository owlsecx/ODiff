from __future__ import annotations

from .colour_design_system import C, _section, color

# ═══════════════════════════════════════════════════════════════
# DISPLAY / RENDER ENGINE
# ═══════════════════════════════════════════════════════════════


def _hex_dump(data: bytes, limit: int = 256,
              label: str = "", offset_base: int = 0) -> None:
    """
    Classic hex dump: offset | hex bytes | ASCII repr
    16 bytes per row.
    """
    if label:
        _section(label)
    data = data[:limit]
    for row in range(0, len(data), 16):
        chunk  = data[row:row + 16]
        offset = color(f"  {row + offset_base:08x}", C.DIM)
        hex_part = " ".join(f"{b:02x}" for b in chunk)
        hex_part = f"{hex_part:<47}"
        asc_part = "".join(chr(b) if 0x20 <= b < 0x7F else "." for b in chunk)
        print(f"{offset}  {color(hex_part, C.CYAN)}  {color(asc_part, C.GREEN)}")


def _print_byte_diff_table(diff: list, max_show: int = 64) -> None:
    """
    The changed bytes at their real offsets, 16 places per row; a dot stands
    for a byte that is equal in both.
    """
    print(
        color(f"  {'OFFSET':<10}", C.DIM) +
        color(f"{'— VALUE A —':^47}", C.RED) +
        color(f"  {'— VALUE B —':^47}", C.ORANGE)
    )
    print(color("  " + "─" * 106, C.DIM))

    rows: dict = {}
    for off, ba, bb, _match in diff[:max_show]:
        rows.setdefault(off // 16 * 16, {})[off % 16] = (ba, bb)
    for start, cells in rows.items():
        sides = []
        for side, tone in ((0, C.RED), (1, C.ORANGE)):
            row = []
            for i in range(16):
                value = cells[i][side] if i in cells else None
                row.append(color("··" if i not in cells else "--" if value is None else f"{value:02x}", C.DIM if i not in cells else tone))
            sides.append(" ".join(row))
        print(f"  {color(f'0x{start:06x}', C.DIM)}  {sides[0]}  {sides[1]}")

def _print_side_by_side(label_a: str, val_a: str,
                         label_b: str, val_b: str,
                         width: int = 32) -> None:
    match = (val_a == val_b)
    icon  = color("=", C.GREEN) if match else color("≠", C.RED)
    la    = color(f"{label_a}", C.DIM)
    for i in range(0, max(len(val_a), len(val_b), 1), width):
        va = color(val_a[i:i + width].ljust(width), C.WHITE if match else C.RED)
        vb = color(val_b[i:i + width], C.CYAN if match else C.ORANGE)
        print(f"  {la if i == 0 else ' '}  {va}  {icon if i == 0 else ' '}  {vb}")


def _print_hash_table(hashes_a: dict, hashes_b: dict) -> None:
    """Side-by-side hash comparison table."""
    print(
        f"  {color('ALGO', C.DIM):<12}"
        f"  {color('A  (hex digest)', C.WHITE):<70}"
        f"  {color('≡', C.DIM):<3}"
        f"  {color('B  (hex digest)', C.WHITE)}"
    )
    print(color("  " + "─" * 140, C.DIM))
    all_match = True
    for algo in hashes_a:
        ha   = hashes_a[algo]
        hb   = hashes_b.get(algo, "—")
        same = (ha == hb)
        if not same:
            all_match = False
        icon  = color("=", C.GREEN) if same else color("≠", C.RED)
        col_a = C.GREEN if same else C.RED
        col_b = C.GREEN if same else C.ORANGE
        # Show full 64-char SHA-512 in two lines for readability
        if len(ha) > 48:
            print(
                f"  {color(algo, C.WHITE):<12}"
                f"  {color(ha[:48], col_a)}"
                f"  {icon}"
                f"  {color(hb[:48], col_b)}"
            )
            print(
                f"  {'':12}  {color(ha[48:], col_a)}"
                f"     {color(hb[48:], col_b)}"
            )
        else:
            print(
                f"  {color(algo, C.WHITE):<12}"
                f"  {color(ha, col_a):<52}"
                f"  {icon}"
                f"  {color(hb, col_b)}"
            )
    return all_match


def _identity_block(match: bool) -> None:
    if match:
        bar = color("  ████████████████████████████  ", C.GREEN)
        msg = color("  ✔  IDENTICAL", C.GREEN + C.BOLD)
    else:
        bar = color("  ████████████████████████████  ", C.RED)
        msg = color("  ✘  DIFFERENT", C.RED + C.BOLD)
    print(bar)
    print(msg)
    print(bar)


def _entropy_bar(ent: float, width: int = 32) -> str:
    pct    = ent / 8.0 * 100
    filled = int(pct / 100 * width)
    col    = (C.GREEN if ent < 4 else
              C.YELLOW if ent < 6.5 else
              C.ORANGE if ent < 7.5 else C.RED)
    bar    = color("█" * filled, col) + color("░" * (width - filled), C.DIM)
    return f"[{bar}]  {ent:.3f} bits/byte"


def _print_bit_heatmap(diff: list, limit: int = 64) -> None:
    """Per-byte XOR bit-change heatmap."""
    print()
    for i, (_, ba, bb, match) in enumerate(diff[:limit]):
        ba = ba if ba is not None else 0
        bb = bb if bb is not None else 0
        xor_byte = ba ^ bb
        bits     = bin(xor_byte).count("1")
        col      = (C.GREEN  if bits == 0 else
                    C.YELLOW if bits <= 2  else
                    C.ORANGE if bits <= 5  else C.RED)
        filled   = color("█" * bits, col)
        empty    = color("░" * (8 - bits), C.DIM)
        print(
            f"  {color(f'[{i:04d}]', C.DIM)}"
            f"  {color(f'A={ba:02x}', C.DIM)}"
            f"  {color(f'B={bb:02x}', C.DIM)}"
            f"  [{filled}{empty}]"
            f"  {color(f'{bits}/8 bits', col)}"
            f"  {color(f'XOR={xor_byte:02x}', C.DIM)}"
        )
