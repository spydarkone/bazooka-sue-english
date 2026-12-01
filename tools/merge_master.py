"""Merge the translation batches into master.tsv and report coverage.

Run from the `build/` directory:

    python ../tools/merge_master.py [original_CODE]

Reads `town1.tsv` + `tr_*.tsv`, applies `overrides.tsv` (shortened rewrites for
lines that would overflow their slot), writes `master.tsv`, and reports how many
unique German strings in the original script are covered.
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from patch_code import parse_blocks, iter_strings

files = ["town1.tsv"] + sorted(glob.glob("tr_*.tsv"))
table = {}
dups = 0
conflicts = []
for f in files:
    for line in open(f, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip():
            continue
        de, en = line.split("\t")
        if de in table:
            dups += 1
            if table[de] != en:
                conflicts.append((f, de, table[de], en))
            continue
        table[de] = en

ov = 0
if os.path.exists("overrides.tsv"):
    for line in open("overrides.tsv", encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip():
            continue
        de, en = line.split("\t")
        if de not in table:
            print("WARNING override for unknown key:", de)
        table[de] = en
        ov += 1
print("overrides applied:", ov)

with open("master.tsv", "w", encoding="utf-8", newline="\n") as f:
    for de, en in table.items():
        f.write(de + "\t" + en + "\n")

print("files:", len(files))
print("unique german keys:", len(table))
print("duplicate lines:", dups)
print("conflicts:", len(conflicts))
for c in conflicts[:20]:
    print("  ", c)

orig = sys.argv[1] if len(sys.argv) > 1 else "CODE.orig"
if not os.path.exists(orig):
    print("original script not found, coverage skipped:", orig)
    sys.exit(0)

buf = open(orig, "rb").read()
all_uniq = set()
for h, s, n in parse_blocks(buf):
    for off, raw in iter_strings(buf, h + 32, h + 32 + s):
        all_uniq.add(bytes(raw).decode("cp437"))
print("game unique strings:", len(all_uniq))
missing = sorted(set(table) - all_uniq)
covered = len(set(table) & all_uniq)
print("keys not present in game:", len(missing))
for m in missing[:40]:
    print("  MISSING |%s|" % m)
print("covered unique: %d / %d (%.1f%%)"
      % (covered, len(all_uniq), 100 * covered / len(all_uniq)))
