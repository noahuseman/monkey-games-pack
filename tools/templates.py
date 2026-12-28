"""Our own armor trim templates, one for each set in the crates.

A carved tablet like the game's smithing templates, with a frame in the set's
colour and its own emblem. Run this to redraw the icons under static/.
"""
from pathlib import Path
from PIL import Image

OUT = Path(__file__).resolve().parent / "static/assets/guild/textures/item/trim"

# The tablet. o outline, h lit edge, f face, s shaded edge, k corner stud,
# e lip of the carving, everything inside it is the emblem's ground.
TABLET = [
    "................",
    "....oooooooo....",
    "...ohhhhhhhho...",
    "..ohkffffffkso..",
    "..ohfeeeeeefso..",
    "..ohe......eso..",
    "..ohe......eso..",
    "..ohe......eso..",
    "..ohe......eso..",
    "..ohe......eso..",
    "..ohe......eso..",
    "..ohfeeeeeefso..",
    "..ohkffffffkso..",
    "...osssssssso...",
    "....oooooooo....",
    "................",
]

# Six by six, set into the carving. 1 bright, 2 mid, 3 spark, . ground.
SETS = {
    # Briar stitch: a vine stitched back and forth, with its thorns.
    "grove": ("3f8a48", "aad074", "e8d48a",
              ["1..11.", ".1211.", "..23..", ".32...", "1121..", ".1..3."]),
    # Lunar crest: a crescent and a star.
    "eclipse": ("6a4a9c", "cdb4f0", "fff2b0",
                [".112..", "112...", "12..3.", "12....", "112...", ".112.."]),
    # Magma veins: a crack running hot.
    "ember": ("a8361a", "f0962e", "ffe27a",
              ["...12.", "..13..", ".1311.", "..3..1", ".13.12", "12..2."]),
    # Frost peaks: two mountains under snow.
    "glacier": ("3a6aa8", "6cd0e4", "f4fbff",
                ["......", "..3...", ".313..", ".1113.", "121131", "222222"]),
    # Jade thorns: spikes around a heart.
    "jade": ("0c7a62", "52e0ac", "d8ffe8",
             ["..11..", "1.11.1", "1.33.1", "12..21", ".1221.", "..22.."]),
    # Amethyst eye.
    "eye": ("7a2c96", "dc74e8", "fff0c8",
            ["......", ".1111.", "123321", "123321", ".1111.", "......"]),
    # Cinder guard: a shield with a coal in it.
    "cinder": ("8a2228", "e0642c", "ffd070",
               ["111111", "122221", "123321", "123321", ".1221.", "..11.."]),
    # Icebound: a snowflake.
    "icebound": ("1f7f8e", "a4ecf0", "ffffff",
                 ["1.11.1", ".1331.", "133331", "133331", ".1331.", "1.11.1"]),
}


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def draw(name):
    base, bright, spark, emblem = SETS[name]
    base, bright, spark = (tuple(bytes.fromhex(c)) for c in (base, bright, spark))
    black, white = (16, 14, 22), (255, 255, 255)
    stone = mix((96, 92, 104), base, .55)
    tones = {"o": mix(base, black, .72), "h": mix(stone, white, .38), "f": stone,
             "s": mix(stone, black, .38), "k": bright, "e": mix(stone, black, .6),
             "1": bright, "2": base, "3": spark}
    ground = mix(base, black, .8)
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(TABLET):
        for x, c in enumerate(row):
            if c == ".":
                if not (4 < y < 11 and 4 < x < 11):
                    continue
                mark = emblem[y - 5][x - 5]
                colour = ground if mark == "." else tones[mark]
            else:
                colour = tones[c]
            im.putpixel((x, y), colour + (255,))
    return im


if __name__ == "__main__":
    for name in SETS:
        draw(name).save(OUT / f"{name}.png")
    print("drew", len(SETS))
