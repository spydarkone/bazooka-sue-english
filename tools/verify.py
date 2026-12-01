"""Verify a patched CODE build.

Usage:
    python verify.py <patched_CODE> [original_CODE]

Checks:
  * the block table parses,
  * every block CRC matches its code bytes,
  * the file size equals the original,
  * no translation-table key is left untranslated (when master.tsv is found).
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from patch_code import parse_blocks, crc32_bue, iter_strings, load_table


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    patched = sys.argv[1]
    b = open(patched, "rb").read()

    orig = sys.argv[2] if len(sys.argv) > 2 else None
    if orig is None:
        for cand in ("CODE.orig", os.path.join(os.path.dirname(patched), "CODE.orig"),
                     os.path.join(os.path.dirname(HERE), "CODE.orig")):
            if os.path.exists(cand):
                orig = cand
                break

    blocks = parse_blocks(b)
    bad = [n or "<unnamed>" for h, s, n in blocks
           if crc32_bue(b[h + 32:h + 32 + s]) != struct.unpack_from("<I", b, h + 18)[0]]
    print("blocks:", len(blocks))
    print("crc bad:", bad if bad else "none")

    if orig:
        o = open(orig, "rb").read()
        print("original:", orig, len(o))
        print("patched :", patched, len(b))
        print("same size:", len(b) == len(o))
    else:
        print("original: not found (size check skipped)")

    # Count strings and look for untranslated table keys.
    total = 0
    uniq = set()
    for h, s, n in blocks:
        for _, raw in iter_strings(b, h + 32, h + 32 + s):
            total += 1
            uniq.add(bytes(raw))

    table_path = os.path.join(os.path.dirname(patched), "master.tsv")
    if not os.path.exists(table_path):
        table_path = os.path.join(os.path.dirname(HERE), "build", "master.tsv")
    if os.path.exists(table_path):
        tbl = {k: v for k, v in load_table(table_path).items()
               if k.decode("cp437") != v}
        left = uniq & set(tbl)
        print("strings:", total, "unique:", len(uniq))
        print("untranslated table keys still present:", len(left))
        for k in sorted(left)[:10]:
            print("   ", k.decode("cp437", "replace"))
    else:
        print("strings:", total, "unique:", len(uniq))
    return 0


if __name__ == "__main__":
    sys.exit(main())
