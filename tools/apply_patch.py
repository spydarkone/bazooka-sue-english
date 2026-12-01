#!/usr/bin/env python3
"""Apply a BSUEP1 patch to an original Bazooka Sue CODE file.

Usage:
    python tools/apply_patch.py <original_CODE> <patch_file> <out_CODE>

Example:
    python tools/apply_patch.py CODE.orig patch/CODE.patch CODE

The original file is never modified; the patched copy is written to <out_CODE>.
Both the input and the output are verified by SHA-256.
"""
import hashlib
import struct
import sys
import zlib

MAGIC = b"BSUEP1\n"


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 1
    src, patch_path, dst = sys.argv[1], sys.argv[2], sys.argv[3]

    orig = bytearray(open(src, "rb").read())
    data = open(patch_path, "rb").read()
    if not data.startswith(MAGIC):
        raise SystemExit("not a BSUEP1 patch file")

    off = len(MAGIC)
    orig_size, new_size, comp_len = struct.unpack_from("<III", data, off)
    off += 12
    want_orig = data[off:off + 32]
    off += 32
    want_new = data[off:off + 32]
    off += 32
    comp = data[off:off + comp_len]

    got_orig = hashlib.sha256(bytes(orig)).digest()
    if len(orig) != orig_size or got_orig != want_orig:
        raise SystemExit(
            "this patch does not match your CODE file\n"
            f"  expected size {orig_size}, sha256 {want_orig.hex()}\n"
            f"  got      size {len(orig)}, sha256 {got_orig.hex()}\n"
            "Use the original, unmodified German CODE from the CD."
        )

    stream = zlib.decompress(comp)
    (count,) = struct.unpack_from("<I", stream, 0)
    p = 4
    for _ in range(count):
        start, length = struct.unpack_from("<II", stream, p)
        p += 8
        orig[start:start + length] = stream[p:p + length]
        p += length

    out = bytes(orig)
    if len(out) != new_size:
        raise SystemExit(f"bad output size: {len(out)} != {new_size}")
    got_new = hashlib.sha256(out).digest()
    if got_new != want_new:
        raise SystemExit("patched output checksum mismatch")

    with open(dst, "wb") as f:
        f.write(out)
    print(f"wrote {dst} ({len(out)} bytes)")
    print(f"sha256: {got_new.hex()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
