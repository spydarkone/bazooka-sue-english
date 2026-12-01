#!/usr/bin/env python3
"""Generate tr_18.tsv: English for the two blocks the old parser skipped
(KÜCHE block 50, HÜTTE block 70).

Keys are taken from CODE.orig itself so they match exactly (umlauts, quotes).
Every English line is asserted to fit its original byte slot.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from patch_code import parse_blocks, iter_strings

SRC = os.path.join(HERE, "..", "build", "CODE.orig")
OUT = os.path.join(HERE, "..", "build", "tr_18.tsv")

KUCHE = {
    32: "The Eskimos' favorite thing...",
    33: ".....also called a fridge.",
    34: ".....with stinking contents too.",
    35: "A cupboard in Gelsenkirchener style",
    36: "Baroque.",
    37: "...or rather: brutal oak.",
    38: "A little pot, all alone....",
    39: "...and fully insulated.",
    40: "Hence the name thermos jug.",
    41: "A mobile kitchen chair....",
    42: "....also called a kitchen lift.",
    43: "Apparently not in service.",
    44: "Grandma's old stove.",
    45: "Seems to still work.",
    46: "Maybe this helps against your",
    47: "isolation.",
    48: "A bit of mouse food.",
    49: "Probably too smelly even for the mice",
    50: "too.",
    51: "Could still be used as a weapon",
    52: "someday.",
    53: "...a discount stamp book...",
    56: "That's where discounts go......",
    57: "but never postage stamps.",
    58: "I collect both.....",
    59: "Looks like a cup.",
    60: "It is a cup too....",
    61: "......useful for all those people who",
    62: "missing a few cups in the cupboard.",
    63: "A book for those who like cooking.",
    64: "A recipe like this isn't found every",
    65: "day.",
    66: "Bat paste a la Bruth.",
    67: "Finest toad slime, plant poison",
    68: "and dino eggs...",
    # Slot is 43 bytes but the recipe window only fits ~42 characters, and the
    # engine counts the padding spaces. Split into two SET_TEXT calls (0x28):
    # 17 + (NUL + 0x28) + 24 == 43 bytes, so no offsets shift.
    69: ".....refined with{{NUL}}a touch of beer nitrite-",
    70: "carbonate and a dash{{NUL}}of shampoo.        ",
    71: "Stir it all up vigorously",
    72: "and boil it once briefly.",
    73: "I HATE BATS!!!!!",
    74: "I always say....",
    75: "I am the best cook in the whole land.",
    76: "Someone hasn't done dishes in ages.",
    77: "Pretty, useless things of copper.",
    78: "Better keep your fingers",
    79: "off it.",
    80: "A gas stove.",
    81: "But no gas hookup.",
}

HUTTE = {
    32: "A fireplace where I can find nothing fiery",
    33: "to discover.",
    34: "A part for sawing trees.",
    35: "Even seems to still work!",
    36: "Hey, I feel like Leatherface...",
    37: "A firecracker.",
    38: "I used to light a fire under my",
    39: "teachers' behinds with stuff like this",
    40: "at school.",
    41: "The next New Year can come...",
    42: "Nice...",
    43: "empty crates.",
    44: "Just looking at them won't make them",
    45: "fuller....",
    46: "Always wanted to play furniture mover.",
    47: "If a path is blocked...",
    48: "...this gives you smashing success.",
    49: "This is also called a pickaxe.",
    50: "How nice....",
    51: "something for my destructive potential!",
    52: "A pedestal.",
    53: "Hm, you could put something on it...",
    54: "I should have been an interior decorator.",
    55: "A plinth...",
    56: "Hey, I've seen something like this here",
    57: "...",
    58: "What a shine in this little hut...",
    59: "A pedestal.",
    60: "Can you put something on it?",
    61: "And now?",
    62: "The beam of light lands right here.",
    63: "I wonder what the beam of light means,",
    64: "hm?",
    65: "I feel like I'm in a Treasure",
    66: "Island.",
    67: "Well.....",
    68: "...a crate with a fortune -",
    69: "THE LEGACY OF FREDERIC BRUTH!!!!",
    70: "Hey, where's the fanfare????",
}


def main():
    buf = open(SRC, "rb").read()
    blocks = parse_blocks(buf)
    rows = []
    problems = []
    for bi, mapping in ((50, KUCHE), (70, HUTTE)):
        h, s, name = blocks[bi]
        items = list(iter_strings(buf, h + 32, h + 32 + s))
        for idx, (off, raw) in enumerate(items):
            if idx not in mapping:
                continue
            de = bytes(raw).decode("cp437")
            en = mapping[idx]
            db = len(de.encode("cp437"))
            eb = len(en.replace("{{NUL}}", "\x00\x28").encode("cp437"))
            if eb > db:
                problems.append((bi, idx, db, eb, de, en))
            rows.append((de, en))

    # report duplicates (same German key twice) that disagree
    seen = {}
    for de, en in rows:
        if de in seen and seen[de] != en:
            problems.append(("dup", de, seen[de], en))
        seen[de] = en

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        for de, en in rows:
            f.write(de + "\t" + en + "\n")

    print(f"wrote {len(rows)} rows -> {OUT}")
    print(f"unique keys: {len(seen)}")
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  ", p)
        return 1
    print("all lines fit their slots")
    return 0


if __name__ == "__main__":
    sys.exit(main())
