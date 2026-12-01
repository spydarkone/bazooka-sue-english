#!/usr/bin/env python3
"""Dump one script block's strings for translation work.

Output: index, offset, slot bytes, separator opcodes before the string, text.
"""
import sys

import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from patch_code import parse_blocks, iter_strings


def main(src, script, out):
    buf = open(src, "rb").read()
    allb = parse_blocks(buf)
    # Accept either a block name or a numeric block index (avoids shell
    # encoding trouble with names like KÜCHE).
    if script.isdigit():
        i = int(script)
        if not (0 <= i < len(allb)):
            print(f"index out of range (0..{len(allb) - 1})")
            return 1
        blocks = [allb[i]]
    else:
        blocks = [b for b in allb if b[2] == script]
    if not blocks:
        print("script not found")
        return 1
    hdr, size, name = blocks[0]
    start, end = hdr + 32, hdr + 32 + size
    items = list(iter_strings(buf, start, end))

    lines = []
    prev_end = start
    for idx, (off, raw) in enumerate(items):
        gap = buf[prev_end:off - 1]
        gaptxt = gap.hex(" ") if len(gap) <= 12 else gap[:6].hex(" ") + ".."
        lines.append(f"{idx:3} {off:6x} slot={len(raw):2} gap=[{gaptxt}] |{bytes(raw).decode('cp437')}|")
        prev_end = off + len(raw) + 1

    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# {name}  header={hex(hdr)} size={size} strings={len(items)}\n")
        f.write("\n".join(lines) + "\n")
    print(f"{name}: {len(items)} strings -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3]))
