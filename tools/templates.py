"""Our own armor trim templates, one for each set in the crates.

Built the way the game's smithing templates are: a tilted slab of one stone in
six tones, with a diamond rune carved across its face. Run this to redraw the
icons under static/.
"""
from pathlib import Path
from PIL import Image
import armor

OUT = Path(__file__).resolve().parent / "static/assets/guild/textures/item/trim"

# The slab, A darkest to F lightest.
SLAB = [
    "......EED.......",
    ".....EEFEED.....",
    ".....EFEFFEDB...",
    "....DFFEEEEEDBB.",
    "....DEEEEEEDDCCA",
    "...CEDEEFEEEECCA",
    "...CDDEEDEEECCBA",
    "..CDEDEDDEEEBBA.",
    "..CEDDDEDDECBBA.",
    ".CDCEEDDDEDBBA..",
    ".CCDDDDEDDCBBA..",
    ".CDDDDDDDDBBA...",
    ".ACDDDDCDCBBA...",
    "..AACDDCCBBA....",
    "....AACDCBBA....",
    "......AAAAA.....",
]

# Each set's stone, the same six steps from shadow to lit face.
STONE = {
    "grove": ["1b2416", "2c3a22", "3d4f2c", "4f6537", "668044", "7f9a58"],
    "eclipse": ["1c1630", "2a2246", "393058", "4a406c", "5e5484", "776d9c"],
    "ember": ["3a1410", "551d14", "742a18", "8f3a20", "ac4d2a", "c56a40"],
    "glacier": ["2c4766", "3f6189", "567ca6", "6f98bd", "8bb2d2", "abcce4"],
    "jade": ["123a30", "1b5242", "246b54", "318568", "449f7e", "63b896"],
    "eye": ["3a1d4c", "552a6a", "70398a", "8a4ca4", "a465bc", "bd85d0"],
    "cinder": ["1a1416", "2a2023", "3b2d30", "4d3a3d", "624a4c", "7c6160"],
    "icebound": ["4a6f78", "668f98", "84adb4", "a0c5ca", "bcdadd", "d8eef0"],
}

# Diamond rune colours, bright at the top of the slab and deeper below.
RUNE = ["83f8f8", "4bc9c9", "209ab8"]
DEEP = ["f4ffff", "209ab8", "077995"]   # for the pale slabs, where cyan washes out

RUNES = {
    # Briar stitch: a winding vine with a leaf on each side.
    "grove": ["....#.", "...#..", "##.#..", ".##...", "...#..", "...##.", "..#.##", ".#...."],
    # Lunar crest: a crescent beside a star.
    "eclipse": ["..##..", ".##...", "##....", "##..#.", "##.###", "##..#.", ".##...", "..##.."],
    # Magma veins: a forking crack.
    "ember": ["....#.", "...#..", "..##..", ".#..#.", "###..#", "..#...", ".#....", "#....."],
    # Frost peaks.
    "glacier": ["......", "...#..", "..#.#.", ".##.#.", ".#.#.#", "#..#.#", "#....#", "######"],
    # Jade thorns: three spikes on a bar.
    "jade": ["..#...", "..#...", "#.#.#.", "#.#.#.", "#.#.#.", ".###..", "..#...", ".###.."],
    # Amethyst eye.
    "eye": ["......", "..##..", ".#..#.", "#.##.#", "#.##.#", ".#..#.", "..##..", "......"],
    # Cinder guard: a flame.
    "cinder": ["...#..", "..#...", "..##..", ".###.#", "##.###", "#...##", "##..##", ".####."],
    # Icebound: a snowflake.
    "icebound": ["..#...", "#.#.#.", ".###..", "##.##.", ".###..", "#.#.#.", "..#...", "......"],
}


def rgba(colour):
    return tuple(bytes.fromhex(colour)) + (255,)


def blend(a, b, t):
    return "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}" for i in (0, 2, 4))


# The later sets take their stone and rune from the armour they unlock.
GLOWS = {}
for entry in armor.SETS[len(RUNES):]:
    dark, base, light, glow = entry["tones"]
    STONE[entry["name"]] = [dark, blend(dark, base, .34), blend(dark, base, .67), base,
                            blend(base, light, .3), blend(base, light, .6)]
    GLOWS[entry["name"]] = [glow, glow, light]
    RUNES[entry["name"]] = ["......"] + [row.replace("+", "#") for row in entry["emblem"]] + ["......"]


def draw(name):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(SLAB):
        for x, c in enumerate(row):
            if c != ".":
                im.putpixel((x, y), rgba(STONE[name]["ABCDEF".index(c)]))
    colours = GLOWS.get(name) or (DEEP if name == "icebound" else RUNE)
    for r, row in enumerate(RUNES[name]):
        for c, mark in enumerate(row):
            if mark == "#":
                # The rune leans with the slab.
                tone = 0 if r < 3 else 1 if r < 6 else 2
                if (r + c) % 4 == 3:
                    tone = min(2, tone + 1)
                im.putpixel((6 + c - r // 3, 4 + r), rgba(colours[tone]))
    return im


if __name__ == "__main__":
    for name in RUNES:
        draw(name).save(OUT / f"{name}.png")
    print("drew", len(RUNES))
