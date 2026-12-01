#!/usr/bin/env python3
"""Bazooka Sue (Black Box Engine) script translator.

CODE is a sequence of blocks:
    +0   u32  code size
    +4   u32  id (0x2237_0001 seen)
    +8   u8   0x01
    +9   u8   'S'
    +10  8s   script name
    +18  u32  CRC-32 (poly 0xEDB88320, init 0, no final xor) of the code bytes
    +32  ...  code (bytecode containing 0x28-prefixed, NUL-terminated strings)

Strings are replaced in place and padded with spaces so that every internal
offset stays valid; the per-block CRC is recomputed afterwards.

Usage:
    python patch_code.py <in_CODE> <out_CODE> [table.json] [-v]
table.json maps original CP437 strings to replacements, e.g.
    {"Ein armer Minderbemittelter mit einer": "A poor simpleton with a"}
"""
import json
import struct
import sys

POLY = 0xEDB88320


def make_table():
    tab = []
    for n in range(256):
        c = n
        for _ in range(8):
            c = (c >> 1) ^ POLY if c & 1 else c >> 1
        tab.append(c)
    return tab


TAB = make_table()


def crc32_bue(data):
    r = 0
    for b in data:
        r = TAB[(r ^ b) & 0xFF] ^ (r >> 8)
    return r & 0xFFFFFFFF


def parse_blocks(buf):
    """Yield (header_off, size, name) for each valid script block."""
    out = []
    off = 0
    n = len(buf)
    while off + 32 <= n:
        size = struct.unpack_from("<I", buf, off)[0]
        ok = (buf[off + 8] == 0x01 and buf[off + 9] == 0x53)
        name = buf[off + 10:off + 18]
        # Names are CP437 (e.g. K\x81CHE = KÜCHE), so allow high bytes.
        ok = ok and all(c >= 0x20 and c != 0x7F for c in name)
        if ok and off + 32 + size <= n:
            out.append((off, size, name.decode("cp437").rstrip()))
            off += 32 + size
        else:
            off += 1
    return out


def iter_strings(buf, start, end):
    """Yield (off, raw) for 0x28-prefixed strings inside [start,end)."""
    i = start
    while i < end:
        if buf[i] == 0x28:
            k = buf.find(b"\x00", i + 1, end)
            if k > 0:
                raw = buf[i + 1:k]
                if 1 <= len(raw) <= 100 and all(c >= 0x20 for c in raw):
                    yield i + 1, raw
                    i = k + 1
                    continue
        i += 1


def load_table(path):
    """Load a translation table: .json {"de": "en"} or .tsv with de<TAB>en columns."""
    if path.lower().endswith(".json"):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {k.encode("cp437"): v for k, v in data.items() if v.strip()}
    table = {}
    with open(path, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if not line or line.startswith("count\t") or line.startswith("offset\t"):
                continue
            if line.rstrip() == "de\ten":
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            de, en = parts[0], parts[1]
            if de and en.strip():
                # {{NUL}} ends the current SET_TEXT string and starts a new one
                # (NUL terminator + 0x28 SET_TEXT opcode) inside the same slot.
                table[de.encode("cp437")] = en.replace("{{NUL}}", "\x00\x28")
    return table


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    src, dst = sys.argv[1], sys.argv[2]
    table = {}
    if len(sys.argv) > 3 and not sys.argv[3].startswith("-"):
        table = load_table(sys.argv[3])
    verbose = "-v" in sys.argv

    buf = bytearray(open(src, "rb").read())
    blocks = parse_blocks(buf)
    print(f"blocks: {len(blocks)}")

    bad = [b for b in blocks if crc32_bue(bytes(buf[b[0] + 32:b[0] + 32 + b[1]])) !=
           struct.unpack_from("<I", buf, b[0] + 18)[0]]
    print(f"crc mismatches before patch: {len(bad)}")
    for b in bad:
        print("   ", b[2] or "<unnamed>", hex(b[0]), "size", b[1])

    replaced = 0
    too_long = []
    missing = set(table)
    for hdr, size, name in blocks:
        start, end = hdr + 32, hdr + 32 + size
        dirty = False
        for soff, raw in list(iter_strings(buf, start, end)):
            raw = bytes(raw)
            if raw not in table:
                continue
            missing.discard(raw)
            new = table[raw].encode("cp437")
            if len(new) > len(raw):
                too_long.append((name, raw, table[raw], len(raw), len(new)))
                continue
            buf[soff:soff + len(raw)] = new + b" " * (len(raw) - len(new))
            replaced += 1
            dirty = True
        if dirty:
            struct.pack_into("<I", buf, hdr + 18, crc32_bue(bytes(buf[start:end])))

    open(dst, "wb").write(bytes(buf))
    print(f"strings replaced: {replaced}")
    if missing:
        print("not found in script:", len(missing))
        for m in sorted(missing)[:20]:
            print("   ", m)
    if too_long:
        print("TOO LONG (needs re-splitting):", len(too_long))
        for t in too_long[:20]:
            print("   ", t)
    print(f"wrote {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
