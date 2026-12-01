#!/usr/bin/env python3
"""Extract every 0x28-prefixed string from Bazooka Sue's CODE into TSV files."""
import struct
import sys
from collections import Counter, OrderedDict

import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from patch_code import parse_blocks, iter_strings


def main(src, out_all, out_uniq):
    buf = open(src, "rb").read()
    rows = []
    for hdr, size, name in parse_blocks(buf):
        start, end = hdr + 32, hdr + 32 + size
        for off, raw in iter_strings(buf, start, end):
            rows.append((off, name, bytes(raw)))

    with open(out_all, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write("offset\tscript\tlen\tde\n")
        for off, name, raw in rows:
            f.write(f"{off}\t{name}\t{len(raw)}\t{raw.decode('cp437')}\n")

    uniq = OrderedDict()
    for off, name, raw in rows:
        uniq.setdefault(raw, []).append((off, name))
    with open(out_uniq, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write("count\tlen\tde\ten\n")
        for raw, occ in sorted(uniq.items(), key=lambda kv: -len(kv[1])):
            f.write(f"{len(occ)}\t{len(raw)}\t{raw.decode('cp437')}\t\n")

    print(f"occurrences: {len(rows)}  unique: {len(uniq)}")
    print(f"total bytes of text: {sum(len(r[2]) for r in rows)}")
    print(f"wrote {out_all} and {out_uniq}")
    longest = max(rows, key=lambda r: len(r[2]))
    print("longest string:", len(longest[2]), longest[2].decode("cp437")[:80])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
