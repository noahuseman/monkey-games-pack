"""Scenery behind the button menus.

A dialog cannot be given a background, but its banner is text, and a glyph in
it may hang far below its own line. The buttons are drawn after it, so they
sit on top. The scene is built from 22 pixel strips, one for each row of
buttons, so it can be made as long as the menu is.

Font guild:backdrop, one block of 256 code points for each scene:
  +0, +1            top strip, left and right halves
  +16+2n, +17+2n    middle strip n rows down
  +128+2n, +129+2n  bottom strip n rows down
MenuTheme.backdrop puts them together.
"""
import io, json, random
from PIL import Image, ImageDraw

HALF, TALL, ROWS = 170, 22, 30
# How far above the banner's line the scene starts.
ASCENT = 16

OUTLINE = (16, 12, 10, 255)


def rgb(colour, by=0):
    return tuple(max(0, min(255, v + by)) for v in bytes.fromhex(colour)) + (255,)


def cell(d, x, y, colour):
    d.rectangle((x, y, x + 1, y + 1), fill=colour)


def speckle(d, box, colour, rng, spread=(-14, -6, 0, 0, 0, 8)):
    x0, y0, x1, y1 = box
    for y in range(y0, y1, 2):
        for x in range(x0, x1, 2):
            cell(d, x, y, rgb(colour, rng.choice(spread)))


# Every scene is a wall between two posts, with its own head and foot.

def wall(d, style, colour, rng, y0, y1):
    for y in range(y0, y1, 2):
        for x in range(12, 328, 2):
            tone = rng.choice([-7, 0, 0, 0, 7])
            if style == "planks":
                board = y // 12
                tone += -34 if y % 12 == 10 or (x + board * 46) % 92 == 0 else (board % 2) * 9
            elif style == "bricks":
                course = y // 10
                tone += -30 if y % 10 == 8 or (x + course * 16) % 32 == 0 else 0
            elif style == "stripes":
                tone += 26 if (x - 12) // 22 % 2 else 0
            elif style == "waves":
                tone += 30 if (x // 2 + (y // 8) * 5) % 14 < 4 and y % 8 == 4 else 0
            elif style == "felt":
                tone = 7 if (x // 2 + y // 2) % 2 else -5
            elif style == "leaves":
                tone = rng.choice([-30, -14, 0, 0, 14, 24])
            elif style == "paper":
                tone = rng.choice([0, 0, 0, -10, 4])
            elif style == "marble":
                tone += 20 if (x + y * 2) % 58 < 4 else 0
            elif style == "stars":
                tone = 90 if rng.random() < .012 else tone
            cell(d, x, y, rgb(colour, tone))


def posts(d, style, colour, trim, rng, y0, y1):
    for left in (2, 326):
        for y in range(y0, y1, 2):
            for x in range(left, left + 12, 2):
                edge = x == left or x == left + 10
                shade = rng.choice([-12, 0, 0, 14])
                if style == "bamboo" and y % 16 == 14:
                    shade = -40
                if style == "column" and x in (left + 4, left + 8):
                    shade = -30
                cell(d, x, y, OUTLINE if edge else rgb(colour, shade))
        for y in range(y0, y1, 2):
            if style == "vine":
                x = left + 2 + 2 * ((y // 4) % 3)
                cell(d, x, y, rgb(trim, rng.choice([-20, 0, 16])))
                if rng.random() < .4:
                    cell(d, x + 2, y, rgb(trim, rng.choice([0, 24])))
            elif style in ("iron", "column") and y % 22 in (10, 12):
                for x in range(left + 2, left + 10, 2):
                    cell(d, x, y, rgb(trim))
            elif style == "flag" and y % 22 < 14:
                for x in range(left + 2, left + 10, 2):
                    if y % 22 < 10 or x in (left + 2, left + 8):
                        cell(d, x, y, rgb(trim, rng.choice([-10, 0, 8])))


def head(d, kind, a, b, rng):
    if kind == "canopy":
        for x in range(0, HALF * 2, 2):
            high = rng.choice([0, 2, 2, 4, 6])
            low = 16 + rng.choice([-2, 0, 0, 2, 4, 6 if x % 26 == 0 else 0])
            for y in range(high, min(low, TALL), 2):
                rim = y == high or y >= low - 2
                cell(d, x, y, rgb(a, -30) if rim else rgb(a, rng.choice([-18, 0, 0, 18, 30])))
        for x in (38, 106, 232, 300):
            for dx, dy in ((4, 12), (2, 14), (0, 16), (2, 16)):
                cell(d, x + dx, dy, rgb(b))
        return
    # A beam across the top, then whatever hangs from it.
    for x in range(2, 338, 2):
        for y in range(2, 12, 2):
            cell(d, x, y, OUTLINE if y in (2, 10) or x in (2, 336) else rgb(a, rng.choice([-12, 0, 0, 12])))
    if kind == "crenels":
        for x in range(2, 338, 28):
            d.rectangle((x, 0, x + 13, 3), fill=rgb(a, 14), outline=OUTLINE)
    elif kind == "awning":
        for x in range(2, 338, 2):
            stripe = b if (x - 2) // 24 % 2 else a
            drop = 14 + (4, 6, 8, 8, 6, 4)[(x - 2) % 24 // 4]
            for y in range(4, min(drop, TALL), 2):
                cell(d, x, y, rgb(stripe, -24 if y >= drop - 2 else 0))
    else:
        for x in range(20, 324, 30):
            if kind == "lanterns":
                cell(d, x + 2, 12, OUTLINE)
                d.rectangle((x, 14, x + 5, 19), fill=rgb(b), outline=OUTLINE)
            elif kind == "pennants":
                d.polygon([(x - 4, 12), (x + 8, 12), (x + 2, 21)], fill=rgb(b if x % 60 < 30 else a, 30),
                          outline=OUTLINE)
            elif kind == "studs":
                d.rectangle((x, 4, x + 3, 7), fill=rgb(b))
            elif kind == "papers":
                d.rectangle((x - 2, 12, x + 9, 20), fill=rgb("e9dcb4"), outline=OUTLINE)
                cell(d, x + 3, 12, rgb(b))
            elif kind == "medals":
                d.line((x + 2, 12, x + 2, 14), fill=rgb("d8453a"), width=2)
                d.ellipse((x - 1, 14, x + 6, 21), fill=rgb(b), outline=OUTLINE)


def foot(d, colour, top, rng):
    for x in range(0, HALF * 2, 2):
        for y in range(10, 20, 2):
            moss = y <= 10 + rng.choice([0, 2, 2, 4])
            cell(d, x, y, rgb(top if moss else colour, rng.choice([-16, 0, 0, 12])))
        cell(d, x, 8, OUTLINE)
        cell(d, x, 20, OUTLINE)


def scene(wall_style, wall_colour, post_style, post_colour, trim, top, top_colour, top_trim, base, base_top):
    def draw(part):
        rng = random.Random(f"{wall_style}{wall_colour}{part}")
        im = Image.new("RGBA", (HALF * 2, TALL), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        y0 = 10 if part == "top" else 0
        y1 = 10 if part == "bottom" else TALL
        wall(d, wall_style, wall_colour, rng, y0, y1)
        posts(d, post_style, post_colour, trim, rng, y0, y1)
        if part == "top":
            head(d, top, top_colour, top_trim, rng)
        if part == "bottom":
            foot(d, base, base_top, rng)
        return im
    return draw


# MenuTheme.backdrop picks a scene by number: keep its list in step with this one.
SCENES = [
    # 0 treehouse: the club
    scene("planks", "6b4a2a", "vine", "4a3420", "4c8a34", "canopy", "4c8a34", "ffd83d", "4a3420", "5b8f3a"),
    # 1 nursery: pets and emotes
    scene("leaves", "3f7a2e", "bamboo", "b9a94a", "4c8a34", "canopy", "5ba33e", "ff9ac4", "6b4a2a", "7ab648"),
    # 2 graveyard: ghost duels
    scene("stars", "1d2440", "iron", "4a4f5e", "8a90a0", "lanterns", "4a4f5e", "7ef0d8", "2a2a34", "5a6b62"),
    # 3 notice board: bounties and events
    scene("planks", "8a6436", "iron", "55565e", "c9a23a", "papers", "6b4a2a", "d8453a", "4a3420", "8a6436"),
    # 4 case file: nemesis and fight reports
    scene("paper", "6e2a2a", "iron", "3a2a2a", "d8453a", "studs", "8c3a34", "e9dcb4", "2a1818", "6e2a2a"),
    # 5 card table: bets and roulette
    scene("felt", "1f5a3a", "column", "6b4420", "d8b23a", "studs", "6b4420", "ffd83d", "4a2c14", "d8b23a"),
    # 6 castle: clans
    scene("bricks", "5e6068", "flag", "6b6e78", "a83a32", "crenels", "7a7d86", "a83a32", "3c3f46", "7a7d86"),
    # 7 velvet hall: titles, weekly kit and recap
    scene("felt", "2a2a5e", "column", "c9a23a", "fff0b0", "medals", "3a3a72", "ffd83d", "1c1c40", "c9a23a"),
    # 8 market stall: shops, quests and purchases
    scene("planks", "7a5530", "vine", "5a3c22", "c9a23a", "awning", "a83a32", "e9dcb4", "4a3420", "a8804c"),
    # 9 dock: the pond
    scene("waves", "1f5f86", "bamboo", "6b4a2a", "c9a23a", "lanterns", "6b4a2a", "ffcf64", "4a3420", "a8804c"),
    # 10 forge: kits, editors and practice
    scene("bricks", "46383a", "iron", "55565e", "ff8a1e", "lanterns", "55565e", "ff8a1e", "2a1c18", "e8641e"),
    # 11 trophy hall: leaderboards, stats and profiles
    scene("marble", "3a3f55", "column", "d9d4c4", "c9a23a", "medals", "c9a23a", "ffd83d", "6b6555", "d9d4c4"),
    # 12 fairground: minigames
    scene("stripes", "7a2a5a", "column", "e9e4d8", "d8453a", "pennants", "d8453a", "ffd83d", "4a2038", "e8a02c"),
    # 13 night sky: anything else
    scene("stars", "23304f", "vine", "3a4260", "4c8a34", "studs", "3a4260", "ffd83d", "1c2236", "4a5a86"),
]

def build(files):
    providers = [{"type": "space", "advances": {
        **{chr(0xF000 + bit): 1 << bit for bit in range(9)},
        **{chr(0xF010 + bit): -(1 << bit) for bit in range(9)}}}]
    for index, scene in enumerate(SCENES):
        base = 0xE000 + index * 256
        for part, start in (("top", 0), ("mid", 16), ("bottom", 128)):
            im = scene(part)
            for side, name in enumerate(("left", "right")):
                half = im.crop((side * HALF, 0, (side + 1) * HALF, TALL))
                # Holds the glyph to its full width.
                if half.getpixel((HALF - 1, 0))[3] == 0:
                    half.putpixel((HALF - 1, 0), (0, 0, 0, 1))
                out = io.BytesIO()
                half.save(out, "PNG")
                path = f"font/scene_{index}_{part}_{name}.png"
                files["assets/guild/textures/" + path] = out.getvalue()
                for row in ([0] if part == "top" else range(1, ROWS)):
                    code = base + (side if part == "top" else start + 2 * row + side)
                    providers.append(dict(type="bitmap", file="guild:" + path, height=TALL,
                                          ascent=ASCENT - TALL * row, chars=[chr(code)]))
    files["assets/guild/font/backdrop.json"] = json.dumps(dict(providers=providers)).encode()
