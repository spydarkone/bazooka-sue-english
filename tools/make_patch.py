#!/usr/bin/env python3
"""Create a BSUEP1 binary patch (original German CODE -> translated CODE).

Usage:
    python tools/make_patch.py <original_CODE> <translated_CODE> <out.patch>

The patch is a small zlib-compressed list of differing byte runs. It does not
contain the original script; applying it requires the user's own original CODE.
"""
import hashlib
import struct
import sys
import zlib

MAGIC = b"BSUEP1\n"
GAP = 8  # merge changed runs separated by at most this many equal bytes


def build_patch(orig, new):
    if len(orig) != len(new):
        raise SystemExit(f"size mismatch: {len(orig)} != {len(new)}")
    a, b = orig, new
    hunks = []
    i, n = 0, len(a)
    while i < n:
        if a[i] == b[i]:
            i += 1
            continue
        start = i
        last = i
        j = i
        while j < n:
            if a[j] != b[j]:
                last = j
                j += 1
            elif j - last <= GAP:
                j += 1
            else:
                break
        end = last + 1
        hunks.append((start, end))
        i = end

    stream = struct.pack("<I", len(hunks))
    for s, e in hunks:
        stream += struct.pack("<II", s, e - s) + b[s:e]
    comp = zlib.compress(stream, 9)

    head = struct.pack("<III", len(a), len(b), len(comp))
    head += hashlib.sha256(a).digest() + hashlib.sha256(b).digest()
    return MAGIC + head + comp, hunks


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 1
    src, dst, out = sys.argv[1], sys.argv[2], sys.argv[3]
    orig = open(src, "rb").read()
    new = open(dst, "rb").read()
    patch, hunks = build_patch(orig, new)
    with open(out, "wb") as f:
        f.write(patch)
    print(f"hunks: {len(hunks)}")
    print(f"changed bytes: {sum(e - s for s, e in hunks)}")
    print(f"patch size: {len(patch)} bytes")
    print(f"original sha256: {hashlib.sha256(orig).hexdigest()}")
    print(f"patched  sha256: {hashlib.sha256(new).hexdigest()}")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
