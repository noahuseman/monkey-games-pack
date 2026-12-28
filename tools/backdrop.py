"""Scenery behind the button menus.

A dialog cannot be given a background, but its banner is text, and a glyph in
it may hang far below its own line. The buttons are drawn after it, so they
sit on top. Every menu family gets an object of its own, with its own outline:
a crown round the banner, sides that repeat for as long as the menu is, and a
base with its own props.

Font guild:backdrop, one block of 256 code points for each scene:
  +0, +1            the crown (88 px), left and right halves
  +16+2n, +17+2n    a length of side (22 px) n strips down
  +128+2n, +129+2n  the base (66 px) n strips down
MenuTheme.backdrop puts them together and picks the scene by its number here.

Where things are, in pixels: the banner covers x 72-328, y 26-66 of the crown;
buttons sit inside x 49-351 and stop above y 36 of the base. Words are pale, so
whatever is behind them stays dark.
"""
import io, json, math, random
from PIL import Image, ImageDraw

HALF, TALL, ROWS = 200, 22, 30
W = HALF * 2
CROWN, BASE = 88, 66
ASCENT = 16
FIRST = 0x4000
PAD = 8
INK = (16, 12, 10, 255)


def rgb(colour, by=0):
    return tuple(max(0, min(255, v + by)) for v in bytes.fromhex(colour)) + (255,)


class Art:
    """A piece of one scene, with a margin so shapes can run off its ends."""

    def __init__(self, high, seed):
        self.high = high
        self.im = Image.new("RGBA", (W, high + PAD * 2), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.rng = random.Random(seed)

    def shape(self, draw, colour, grain="stone", rim=True, bevel=True):
        """A textured, outlined, bevelled shape snapped to 2px pixels."""
        w, h = self.im.size
        mask = Image.new("L", (w, h), 0)
        draw(ImageDraw.Draw(mask))
        mask = mask.resize((w // 2, h // 2), Image.NEAREST)
        on, (mw, mh) = mask.load(), mask.size
        inside = lambda x, y: 0 <= x < mw and 0 <= y < mh and on[x, y] > 0
        for y in range(mh):
            for x in range(mw):
                if not on[x, y]:
                    continue
                real = y - PAD // 2          # grain is the same in every strip
                if grain == "planks":
                    tone = -34 if real % 6 == 5 or (x + (real // 6) * 17) % 41 == 0 \
                        else (real // 6 % 2) * 9 + self.rng.choice([0, 0, -8, 8])
                elif grain == "bricks":
                    tone = -32 if real % 5 == 4 or (x + (real // 5) * 8) % 16 == 0 \
                        else self.rng.choice([-7, 0, 0, 7])
                elif grain == "wool":
                    tone = 6 if (x + real) % 2 else -5
                elif grain == "leaves":
                    tone = self.rng.choice([-32, -14, 0, 0, 14, 26])
                elif grain == "metal":
                    tone = 26 if (x + real) % 23 < 2 else self.rng.choice([-6, 0, 0, 0, 6])
                elif grain == "flat":
                    tone = 0
                else:
                    tone = self.rng.choice([0, 0, 0, 8, -8, -12])
                if rim and not all(inside(x + a, y + b) for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    fill = INK
                elif bevel and not (inside(x - 2, y) and inside(x, y - 2)):
                    fill = rgb(colour, tone + 40)
                elif bevel and not (inside(x + 2, y) and inside(x, y + 2)):
                    fill = rgb(colour, tone - 40)
                else:
                    fill = rgb(colour, tone)
                self.d.rectangle((x * 2, y * 2, x * 2 + 1, y * 2 + 1), fill=fill)

    # Coordinates below are those of the finished piece.
    def rect(self, x0, y0, x1, y1, colour, grain="stone", **kw):
        self.shape(lambda d: d.rectangle((x0, y0 + PAD, x1, y1 + PAD), fill=255), colour, grain, **kw)

    def poly(self, points, colour, grain="stone", **kw):
        self.shape(lambda d: d.polygon([(x, y + PAD) for x, y in points], fill=255), colour, grain, **kw)

    def oval(self, x0, y0, x1, y1, colour, grain="stone", **kw):
        self.shape(lambda d: d.ellipse((x0, y0 + PAD, x1, y1 + PAD), fill=255), colour, grain, **kw)

    def round(self, x0, y0, x1, y1, r, colour, grain="stone", **kw):
        self.shape(lambda d: d.rounded_rectangle((x0, y0 + PAD, x1, y1 + PAD), r, fill=255), colour, grain, **kw)

    def line(self, points, colour, wide=2):
        self.d.line([(x, y + PAD) for x, y in points], fill=rgb(colour), width=wide)

    def dot(self, x, y, colour, size=2):
        self.d.rectangle((x, y + PAD, x + size - 1, y + PAD + size - 1), fill=rgb(colour))

    def words(self, x, y, text, colour, size=2):
        for letter in text:
            for row, bits in enumerate(FONT.get(letter, FONT[" "])):
                for col, bit in enumerate(bits):
                    if bit == "#":
                        self.dot(x + col * size, y + row * size, colour, size)
            x += 4 * size

    def done(self):
        return self.im.crop((0, PAD, W, PAD + self.high))


FONT = {k: v.split("/") for k, v in {
    "1": ".#./##./.#./.#./###", "2": "##./..#/.#./#../###", "3": "##./..#/.#./..#/##.",
    "4": "#.#/#.#/###/..#/..#", "5": "###/#../##./..#/##.", "?": "##./..#/.#./.../.#.",
    "A": ".#./#.#/###/#.#/#.#", "D": "##./#.#/#.#/#.#/##.", "E": "###/#../##./#../###",
    "F": "###/#../##./#../#..", "G": ".##/#../#.#/#.#/.##", "I": "###/.#./.#./.#./###",
    "K": "#.#/#.#/##./#.#/#.#", "M": "#.#/###/###/#.#/#.#", "N": "##./#.#/#.#/#.#/#.#",
    "O": ".#./#.#/#.#/#.#/.#.", "P": "##./#.#/##./#../#..", "R": "##./#.#/##./#.#/#.#",
    "S": ".##/#../.#./..#/##.", "T": "###/.#./.#./.#./.#.", "W": "#.#/#.#/###/###/#.#", "Y": "#.#/#.#/.#./.#./.#.",
    " ": ".../.../.../.../...",
}.items()}


# ------------------------------------------------------------------ scenes
#
# Each is three functions: crown, side and base, drawing into an Art.

def panel(a, x0, x1, y0, y1, frame, fill, grain="stone", framing="planks", thick=10):
    """A framed board; let it run past the piece to join the next one."""
    a.rect(x0, y0, x1, y1, frame, framing)
    a.rect(x0 + thick, y0 + thick if y0 > -PAD else y0, x1 - thick,
           y1 - thick if y1 < a.high else y1, fill, grain, bevel=False)


def jagged(a, x0, x1, colour, grain, reach=6, step=11):
    """Sides that wander in and out, repeating every strip."""
    left, right = [], []
    for i, y in enumerate(range(-step, a.high + step * 2, step)):
        left.append((x0 + (reach if i % 2 else 0), y))
        right.append((x1 - (reach if i % 2 else 0), y))
    a.poly(left + right[::-1], colour, grain)


def post(a, x, y0, y1, colour, grain="metal", wide=10):
    a.rect(x, y0, x + wide, y1, colour, grain)


def medal(a, x, y, metal, number):
    a.line([(x + 2, y - 8), (x + 8, y + 2)], "c8402e", 4)
    a.line([(x + 16, y - 8), (x + 10, y + 2)], "2e62c8", 4)
    a.oval(x, y, x + 18, y + 18, metal, "metal")
    a.words(x + 7, y + 5, number, "2a1c10")


def dumbbell(a, x, y, colour="33363e", bar="9aa0ac"):
    a.rect(x + 8, y + 5, x + 24, y + 9, bar, "flat")
    for at in (x, x + 24):
        a.round(at, y, at + 8, y + 14, 3, colour)


# --- the club: a treehouse

def club_side(a):
    panel(a, 34, 366, -PAD, a.high + PAD, "4a3420", "5a3e24", "planks")
    for x in (18, 370):
        a.rect(x, -PAD, x + 12, a.high + PAD, "3c5a22", "leaves", rim=False)
        a.line([(x + 6, -4), (x + 6, a.high + 4)], "8a6436", 2)


def club_crown(a):
    a.rect(34, 30, 366, a.high + PAD, "4a3420", "planks")
    a.rect(44, 30, 356, a.high + PAD, "5a3e24", "planks", bevel=False)
    for x, y, r in ((0, 10, 44), (30, 0, 56), (84, 4, 40), (130, 0, 60), (196, 6, 46), (240, 0, 62),
                    (300, 2, 48), (336, 8, 58)):
        a.oval(x, y, x + r, y + r * 3 // 4, "3f7a2e", "leaves")
    for x, y in ((24, 28), (60, 16), (372, 30), (344, 18)):
        a.oval(x, y, x + 9, y + 9, "ffd83d")


def club_base(a):
    a.rect(34, -PAD, 366, 40, "4a3420", "planks")
    a.rect(44, -PAD, 356, 34, "5a3e24", "planks", bevel=False)
    a.rect(14, 40, 386, 48, "8a6436", "planks")
    for x in (52, 190, 330):
        a.poly([(x, 46), (x + 18, 46), (x + 28, 70), (x - 10, 70)], "4a3420", "planks")
    for x in (6, 26):
        a.line([(x, -4), (x - 2, 64)], "a8804c", 3)
    for y in range(4, 64, 10):
        a.line([(5, y), (25, y)], "a8804c", 3)
    for x in (360, 378):
        a.oval(x, 26, x + 22, 46, "3f7a2e", "leaves")


# --- shacks: a thatched hut on stilts

def hut_side(a):
    panel(a, 36, 364, -PAD, a.high + PAD, "6b4a2a", "46301c", "planks", "planks", 8)
    for x in (26, 364):
        post(a, x, -PAD, a.high + PAD, "8a6a3a", "planks")


def hut_crown(a):
    a.rect(36, 40, 364, a.high + PAD, "6b4a2a", "planks")
    a.rect(44, 40, 356, a.high + PAD, "46301c", "planks", bevel=False)
    a.poly([(200, 0), (398, 46), (370, 52), (200, 16), (30, 52), (2, 46)], "c9a23a", "leaves")
    a.poly([(200, 14), (372, 52), (28, 52)], "a8842a", "leaves", bevel=False)
    for x in range(30, 372, 14):
        a.line([(x, 50), (x - 2, 60)], "c9a23a", 2)


def hut_base(a):
    a.rect(36, -PAD, 364, 40, "6b4a2a", "planks")
    a.rect(44, -PAD, 356, 34, "46301c", "planks", bevel=False)
    a.rect(20, 38, 380, 46, "8a6a3a", "planks")
    for x in (34, 130, 260, 356):
        post(a, x, 44, 66 + PAD, "6b4a2a", "planks")
    a.rect(0, 58, 400, 66 + PAD, "2f6f8a", "wool", rim=False)


# --- rankings: the leaderboard on the gym wall

def rank_side(a):
    panel(a, 34, 366, -PAD, a.high + PAD, "80868f", "1f3a30", "stone", "metal", 8)
    for x in (10, 376):
        post(a, x, -PAD, a.high + PAD, "666c76", "metal", 12)
    for x in (22, 366):
        a.line([(x, 8), (x + 12, 8)], "9aa0ac", 4)
    a.line([(46, 4), (46, 16)], "9fb8ac", 2)
    a.line([(354, 8), (354, 20)], "9fb8ac", 2)


def rank_crown(a):
    a.rect(34, 22, 366, a.high + PAD, "80868f", "metal")
    a.rect(42, 30, 358, a.high + PAD, "1f3a30", "stone", bevel=False)
    for x in (10, 376):
        post(a, x, 14, a.high + PAD, "666c76", "metal", 12)
    # A loaded barbell racked across the top.
    a.rect(4, 9, 396, 14, "b8bec8", "metal")
    for x, high, colour in ((24, 22, "c8402e"), (38, 18, "2e62c8"), (50, 14, "e8c23a")):
        for at in (x, 400 - x - 10):
            a.round(at, 12 - high // 2, at + 10, 12 + high // 2, 3, colour, "metal")
    a.round(150, 4, 250, 24, 4, "2a2e36", "metal")
    a.words(164, 9, "RANKINGS", "ffd83d")
    medal(a, 46, 42, "e8c23a", "1")
    medal(a, 336, 42, "c8ced8", "2")


def rank_base(a):
    a.rect(34, -PAD, 366, 40, "80868f", "metal")
    a.rect(42, -PAD, 358, 32, "1f3a30", "stone", bevel=False)
    a.rect(60, 34, 340, 39, "6b4a2a", "planks")
    for x, colour in ((96, "f0f0e8"), (112, "ffd83d"), (128, "e86a5a")):
        a.rect(x, 31, x + 10, 34, colour, "flat", rim=False)
    for x in (10, 376):
        post(a, x, -PAD, 56, "666c76", "metal", 12)
    a.rect(0, 56, 400, 66 + PAD, "2c2e34", "wool")
    # Dumbbell rack to the left, kettlebells to the right.
    a.line([(26, 40), (20, 58)], "9aa0ac", 4)
    a.line([(78, 40), (84, 58)], "9aa0ac", 4)
    a.rect(16, 46, 88, 50, "9aa0ac", "metal")
    dumbbell(a, 20, 33)
    dumbbell(a, 54, 33, "c8402e")
    for x, size, colour in ((300, 22, "33363e"), (328, 18, "2e62c8"), (352, 26, "c8402e")):
        a.oval(x + 4, 56 - size - 6, x + size - 4, 56 - size + 8, "9aa0ac", "metal")
        a.oval(x, 58 - size, x + size, 58, colour, "metal")
    medal(a, 374, 36, "c87a3a", "3")


# --- a player card on a lanyard

def card_side(a):
    a.rect(26, -PAD, 374, a.high + PAD, "d8d4c8", "stone")
    a.rect(36, -PAD, 364, a.high + PAD, "252b40", "wool", bevel=False)


def card_crown(a):
    for dx in (-1, 1):
        a.poly([(200 + dx * 14, 20), (200 + dx * 4, 20), (200 + dx * 70, -8), (200 + dx * 88, -8)],
               "2e62c8", "wool")
    a.round(26, 18, 374, a.high + 30, 14, "d8d4c8")
    a.round(36, 26, 364, a.high + 30, 8, "252b40", "wool", bevel=False)
    a.round(178, 10, 222, 24, 5, "9aa0ac", "metal")
    a.rect(190, 16, 210, 19, "2a2e36", "flat")


def card_base(a):
    a.round(26, -30, 374, 52, 14, "d8d4c8")
    a.round(36, -30, 364, 38, 8, "252b40", "wool", bevel=False)
    x = 120
    for wide in (2, 4, 2, 6, 2, 2, 4, 2, 6, 4, 2, 2, 4, 6, 2, 4, 2, 2, 6, 2, 4, 2, 2, 4):
        a.rect(x, 39, x + wide - 1, 49, "16181f", "flat", rim=False, bevel=False)
        x += wide + 4
        if x > 270:
            break
    a.oval(44, 36, 64, 56, "e8c23a", "metal")
    a.oval(336, 36, 356, 56, "4cb848", "metal")


# --- races: a chequered gantry over the road

def chequers(a, x0, y0, x1, y1, size=8):
    a.rect(x0, y0, x1, y1, "e8e8e0", "flat")
    for row, y in enumerate(range(y0 + 2, y1 - 1, size)):
        for col, x in enumerate(range(x0 + 2, x1 - 1, size)):
            if (row + col) % 2:
                a.rect(x, y, min(x + size, x1) - 1, min(y + size, y1) - 1, "1a1a1e", "flat",
                       rim=False, bevel=False)


def gantry_side(a):
    a.rect(40, -PAD, 360, a.high + PAD, "34363e", "stone")
    for x in (14, 364):
        a.rect(x, -PAD, x + 22, a.high + PAD, "666c76", "metal")
        a.line([(x + 2, 0), (x + 20, 22)], "33363e", 3)
        a.line([(x + 20, 0), (x + 2, 22)], "33363e", 3)


def gantry_crown(a):
    a.rect(40, 24, 360, a.high + PAD, "34363e", "stone")
    for x in (14, 364):
        a.rect(x, 0, x + 22, a.high + PAD, "666c76", "metal")
    chequers(a, 2, 4, 398, 24, 8)
    for i, x in enumerate((44, 56, 334, 346)):
        a.oval(x, 34, x + 10, 44, ("e8402e", "e8c23a", "4cb848", "4cb848")[i])


def gantry_base(a):
    a.rect(40, -PAD, 360, 38, "34363e", "stone")
    for x in (14, 364):
        a.rect(x, -PAD, x + 22, 46, "666c76", "metal")
    a.rect(0, 46, 400, 66 + PAD, "26272c", "stone")
    chequers(a, 130, 46, 270, 62, 8)
    for x in (4, 374):
        for y in (38, 24):
            a.oval(x, y, x + 24, y + 16, "1a1a1e")
            a.oval(x + 7, y + 5, x + 17, y + 11, "55565e")


# --- pets: the monkey's house

def banana(a, x, y):
    a.poly([(x, y), (x + 5, y + 10), (x + 15, y + 14), (x + 20, y + 12), (x + 14, y + 20), (x + 3, y + 17),
            (x - 3, y + 6)], "f0d040", "flat")


def kennel_side(a):
    panel(a, 32, 368, -PAD, a.high + PAD, "a86a3a", "4a2e1c", "planks", "planks", 10)


def kennel_crown(a):
    a.rect(32, 34, 368, a.high + PAD, "a86a3a", "planks")
    a.rect(42, 34, 358, a.high + PAD, "4a2e1c", "planks", bevel=False)
    a.poly([(200, -2), (392, 38), (392, 50), (200, 14), (8, 50), (8, 38)], "c8402e", "bricks")
    a.poly([(200, 12), (364, 44), (36, 44)], "a86a3a", "planks", bevel=False)
    a.oval(186, 4, 214, 26, "2a1a10")
    banana(a, 14, 54)
    banana(a, 368, 60)


def kennel_base(a):
    a.rect(32, -PAD, 368, 46, "a86a3a", "planks")
    a.rect(42, -PAD, 358, 36, "4a2e1c", "planks", bevel=False)
    a.rect(0, 46, 400, 66 + PAD, "4c7a2e", "leaves")
    a.poly([(52, 46), (96, 46), (90, 60), (58, 60)], "2e62c8", "metal")
    banana(a, 62, 34)
    banana(a, 74, 36)
    for x in (318, 332, 346):
        banana(a, x, 32 + (x % 3) * 4)
    a.oval(184, 46, 216, 58, "e8e0d0")


# --- emotes: a theatre stage

def curtain(a, x, wide=44):
    a.rect(x, -PAD, x + wide, a.high + PAD, "8c2a34", "wool")
    for at in range(x + 8, x + wide - 4, 12):
        a.line([(at, -PAD), (at, a.high + PAD)], "641c24", 4)


def stage_side(a):
    a.rect(30, -PAD, 370, a.high + PAD, "2a1c30", "wool")
    curtain(a, 4)
    curtain(a, 352)


def stage_crown(a):
    a.rect(30, 24, 370, a.high + PAD, "2a1c30", "wool")
    curtain(a, 4)
    curtain(a, 352)
    for x in range(0, 400, 50):
        a.oval(x, 4, x + 50, 36, "8c2a34", "wool")
    a.rect(0, 0, 399, 20, "a83a44", "wool")
    a.rect(0, 17, 399, 21, "e8c23a", "metal")


def stage_base(a):
    a.rect(30, -PAD, 370, 40, "2a1c30", "wool")
    curtain(a, 4)
    curtain(a, 352)
    a.rect(0, 40, 399, 52, "8a5a2a", "planks")
    a.rect(0, 52, 399, 66 + PAD, "4a2c14", "planks")
    for x in range(36, 370, 46):
        a.poly([(x, 52), (x + 16, 52), (x + 12, 44), (x + 4, 44)], "33363e", "metal")
        a.rect(x + 4, 42, x + 12, 45, "fff0a0", "flat", rim=False)


# --- ghost duels: a great headstone

def grave_side(a):
    a.rect(34, -PAD, 366, a.high + PAD, "6a707c", "stone")
    a.rect(44, -PAD, 356, a.high + PAD, "2e323e", "stone", bevel=False)


def grave_crown(a):
    a.oval(34, 2, 366, 130, "6a707c")
    a.oval(46, 14, 354, 118, "2e323e", bevel=False)
    a.rect(34, 66, 366, a.high + PAD, "6a707c", rim=False, bevel=False)
    a.rect(44, 60, 356, a.high + PAD, "2e323e", rim=False, bevel=False)
    a.oval(2, 2, 30, 30, "f0ecc8", "flat")
    a.oval(10, -2, 36, 24, "000000", "flat", rim=False, bevel=False)
    a.d.ellipse((10, PAD - 2, 36, PAD + 24), fill=(0, 0, 0, 0))
    for x, y in ((372, 22), (384, 8), (16, 52)):
        a.dot(x, y, "f0ecc8")
    a.line([(70, 24), (82, 36), (76, 46)], "20222a", 2)


def grave_base(a):
    a.rect(34, -PAD, 366, 44, "6a707c")
    a.rect(44, -PAD, 356, 34, "2e323e", bevel=False)
    a.oval(-20, 44, 420, 100, "3a4a2e", "leaves")
    for x in (6, 16, 26, 366, 376, 386):
        a.poly([(x, 58), (x, 26), (x + 3, 20), (x + 6, 26), (x + 6, 58)], "33363e", "metal")
    a.line([(4, 34), (34, 34)], "33363e", 3)
    a.line([(364, 34), (394, 34)], "33363e", 3)
    for x in (58, 320):
        a.oval(x, 40, x + 22, 56, "a8c8c0", "flat")
        a.dot(x + 6, 46, "20222a", 3)
        a.dot(x + 14, 46, "20222a", 3)


# --- nemesis: a wanted poster, torn round the edge

def nail(a, x, y):
    a.oval(x, y, x + 10, y + 10, "9aa0ac", "metal")


def wanted_side(a):
    jagged(a, 28, 372, "b8955a", "stone")
    a.rect(42, -PAD, 358, a.high + PAD, "4e3420", "stone", bevel=False)


def wanted_crown(a):
    jagged(a, 28, 372, "b8955a", "stone")
    a.d.rectangle((0, 0, 399, PAD + 2), fill=(0, 0, 0, 0))
    a.poly([(28, 4), (90, 8), (150, 2), (230, 7), (300, 1), (372, 6), (372, 30), (28, 30)], "b8955a")
    a.rect(42, 26, 358, a.high + PAD, "4e3420", "stone", bevel=False)
    a.words(160, 10, "WANTED", "3a1810", 3)
    nail(a, 40, 10)
    nail(a, 350, 10)


def wanted_base(a):
    a.poly([(28, -PAD), (372, -PAD), (364, 52), (330, 58), (290, 48), (240, 60), (180, 50), (120, 62),
            (80, 50), (36, 56)], "b8955a")
    a.rect(42, -PAD, 358, 36, "4e3420", "stone", bevel=False)
    a.oval(182, 38, 218, 54, "8c2a2a", "flat")
    a.words(196, 42, "?", "f0d8a0")
    for x, y in ((14, 30), (370, 40)):
        a.line([(x, y), (x + 18, y + 18)], "c8ced8", 3)
        a.line([(x + 12, y + 18), (x + 22, y + 8)], "6b4a2a", 3)


# --- fight report: a clipboard

def clip_side(a):
    a.rect(28, -PAD, 372, a.high + PAD, "8a5a30", "planks")
    a.rect(40, -PAD, 360, a.high + PAD, "34363c", "stone", bevel=False)
    a.line([(46, -4), (46, a.high + 4)], "a83a32", 2)


def clip_crown(a):
    a.round(28, 14, 372, a.high + 30, 10, "8a5a30", "planks")
    a.rect(40, 28, 360, a.high + PAD, "34363c", "stone", bevel=False)
    a.line([(46, 30), (46, a.high + 4)], "a83a32", 2)
    a.round(150, 4, 250, 26, 4, "b8bec8", "metal")
    a.round(182, -4, 218, 10, 5, "9aa0ac", "metal")


def clip_base(a):
    a.round(28, -30, 372, 56, 10, "8a5a30", "planks")
    a.rect(40, -PAD, 360, 40, "34363c", "stone", bevel=False)
    a.poly([(342, 40), (360, 40), (390, 18), (382, 10)], "e8c23a", "flat")
    a.poly([(342, 40), (350, 40), (344, 46)], "e8d0a8", "flat")


# --- bets: a betting slip with its notches

def coins(a, x, y, high):
    for i in range(high):
        a.oval(x, y - i * 5, x + 22, y + 9 - i * 5, "e8c23a", "metal")


def slip_side(a):
    a.rect(28, -PAD, 372, a.high + PAD, "2f7a52", "wool")
    a.rect(40, -PAD, 360, a.high + PAD, "173e2c", "wool", bevel=False)
    for x in (18, 362):
        a.d.ellipse((x, PAD + 2, x + 20, PAD + 20), fill=(0, 0, 0, 0))
        a.d.arc((x, PAD + 2, x + 20, PAD + 20), -90 if x < 200 else 90, 90 if x < 200 else 270,
                fill=INK, width=2)


def slip_crown(a):
    a.rect(28, 8, 372, a.high + PAD, "2f7a52", "wool")
    a.rect(40, 22, 360, a.high + PAD, "173e2c", "wool", bevel=False)
    for x in range(34, 366, 16):
        a.d.ellipse((x, PAD + 2, x + 10, PAD + 12), fill=(0, 0, 0, 0))
    for x in range(30, 372, 12):
        a.dot(x, 20, "e8c23a", 4)


def slip_base(a):
    a.rect(28, -PAD, 372, 52, "2f7a52", "wool")
    a.rect(40, -PAD, 360, 40, "173e2c", "wool", bevel=False)
    for x in range(34, 366, 16):
        a.d.ellipse((x, PAD + 46, x + 10, PAD + 58), fill=(0, 0, 0, 0))
    coins(a, 8, 54, 7)
    coins(a, 34, 56, 4)
    coins(a, 346, 56, 3)
    coins(a, 370, 54, 6)


# --- roulette: the wheel over its table

def wheel(a, cx, cy, r):
    a.oval(cx - r, cy - r, cx + r, cy + r, "8a5a2a", "planks")
    for i in range(16):
        turn = lambda k: (cx + (r - 7) * math.cos(k * math.pi / 8), cy + (r - 7) * math.sin(k * math.pi / 8))
        a.poly([(cx, cy), turn(i), turn(i + 1)], "a83a32" if i % 2 else "1f1f24", "flat", bevel=False)
    a.oval(cx - r // 3, cy - r // 3, cx + r // 3, cy + r // 3, "e8c23a", "metal")


def roulette_side(a):
    a.rect(30, -PAD, 370, a.high + PAD, "6b4420", "planks")
    a.rect(42, -PAD, 358, a.high + PAD, "1f5a3a", "wool", bevel=False)


def roulette_crown(a):
    a.round(30, 30, 370, a.high + 40, 16, "6b4420", "planks")
    a.round(42, 40, 358, a.high + 40, 10, "1f5a3a", "wool", bevel=False)
    wheel(a, 200, 30, 30)
    wheel(a, 36, 42, 34)
    wheel(a, 364, 42, 34)


def roulette_base(a):
    a.round(30, -40, 370, 56, 26, "6b4420", "planks")
    a.round(42, -40, 358, 42, 18, "1f5a3a", "wool", bevel=False)
    coins(a, 8, 52, 5)
    coins(a, 370, 52, 3)
    for x, colour in ((150, "a83a32"), (190, "e8e8e0"), (230, "1f1f24")):
        a.oval(x, 44, x + 16, 54, colour)


# --- bounties: the board outside the saloon

def paper(a, x, y):
    a.rect(x, y, x + 20, y + 24, "e0d0a0", "flat")
    for row in range(y + 6, y + 20, 4):
        a.line([(x + 4, row), (x + 16, row)], "6b5a3a", 2)
    a.dot(x + 8, y + 1, "c8402e", 4)


def bounty_side(a):
    panel(a, 30, 370, -PAD, a.high + PAD, "6b4420", "7a5a34", "planks", "planks", 12)
    a.rect(52, -PAD, 348, a.high + PAD, "4a3420", "planks", bevel=False)


def bounty_crown(a):
    panel(a, 30, 370, 34, a.high + PAD, "6b4420", "7a5a34", "planks", "planks", 12)
    a.rect(52, 44, 348, a.high + PAD, "4a3420", "planks", bevel=False)
    a.poly([(60, 6), (340, 6), (396, 36), (396, 46), (4, 46), (4, 36)], "5a3a22", "planks")
    a.rect(4, 36, 396, 46, "7a5a34", "planks")
    a.words(172, 12, "REWARD", "f0d060")
    paper(a, 34, 52)
    paper(a, 346, 56)


def bounty_base(a):
    panel(a, 30, 370, -PAD, 40, "6b4420", "7a5a34", "planks", "planks", 12)
    a.rect(52, -PAD, 348, 32, "4a3420", "planks", bevel=False)
    for x in (44, 344):
        post(a, x, 38, 66 + PAD, "5a3a22", "planks", 14)
    a.rect(0, 58, 400, 66 + PAD, "b08a52", "stone")
    for x in (6, 372):
        a.oval(x, 34, x + 24, 62, "8a5a2a", "planks")
        a.line([(x + 2, 42), (x + 22, 42)], "55565e", 3)
        a.line([(x + 2, 54), (x + 22, 54)], "55565e", 3)


# --- events: the big top

def circus_side(a):
    a.rect(36, -PAD, 364, a.high + PAD, "3a2440", "wool")
    for x, colour in ((14, "c8402e"), (26, "e8e0d0"), (362, "e8e0d0"), (374, "c8402e")):
        a.rect(x, -PAD, x + 12, a.high + PAD, colour, "wool", rim=False)


def circus_crown(a):
    a.rect(36, 34, 364, a.high + PAD, "3a2440", "wool")
    for x, colour in ((14, "c8402e"), (26, "e8e0d0"), (362, "e8e0d0"), (374, "c8402e")):
        a.rect(x, 30, x + 12, a.high + PAD, colour, "wool", rim=False)
    edges = list(range(0, 401, 40))
    for i, (left, right) in enumerate(zip(edges, edges[1:])):
        a.poly([(200, -2), (right, 34), (left, 34)], "c8402e" if i % 2 else "e8e0d0", "wool")
        a.oval(left, 24, right, 46, "c8402e" if i % 2 else "e8e0d0", "wool")
    a.poly([(200, -6), (218, 0), (200, 6)], "e8c23a", "flat")


def circus_base(a):
    a.rect(36, -PAD, 364, 42, "3a2440", "wool")
    for x, colour in ((14, "c8402e"), (26, "e8e0d0"), (362, "e8e0d0"), (374, "c8402e")):
        a.rect(x, -PAD, x + 12, 56, colour, "wool", rim=False)
    a.rect(0, 52, 400, 66 + PAD, "b08a52", "stone")
    for x, colour in ((54, "2e62c8"), (324, "c8402e")):
        a.poly([(x, 52), (x + 6, 36), (x + 22, 36), (x + 28, 52)], colour, "wool")
        a.oval(x + 6, 24, x + 22, 38, "e8c23a")
    for x in range(100, 300, 20):
        a.poly([(x, 42), (x + 14, 42), (x + 7, 52)], "e8c23a" if x % 40 else "4cb848", "flat")


# --- clans: the castle wall and its towers

def tower(a, x, top):
    a.rect(x, top, x + 44, a.high + PAD, "787c86", "bricks")


def castle_side(a):
    a.rect(34, -PAD, 366, a.high + PAD, "4e525c", "bricks")
    tower(a, 2, -PAD)
    tower(a, 354, -PAD)


def castle_crown(a):
    a.rect(34, 26, 366, a.high + PAD, "4e525c", "bricks")
    for x in range(52, 348, 30):
        a.rect(x, 14, x + 16, 28, "4e525c", "bricks")
    tower(a, 2, 24)
    tower(a, 354, 24)
    for x in (0, 18, 36, 352, 370, 388):
        a.rect(x, 12, x + 11, 28, "787c86", "bricks")
    for x in (22, 374):
        a.line([(x, -4), (x, 16)], "c8ced8", 2)
        a.poly([(x, -4), (x + 20, 2), (x, 8)], "a83a32", "wool")
    for x in (16, 368):
        a.rect(x, 46, x + 14, 70, "1a1c22", "flat")


def castle_base(a):
    a.rect(34, -PAD, 366, 66 + PAD, "4e525c", "bricks")
    tower(a, 2, -PAD)
    tower(a, 354, -PAD)
    a.round(174, 36, 226, 90, 24, "3a2416", "planks")
    for x in (184, 196, 208):
        a.line([(x, 40), (x, 66)], "8a8e98", 3)
    for x in (58, 318):
        a.rect(x, 36, x + 24, 58, "a83a32", "wool")
        a.poly([(x, 58), (x + 12, 50), (x + 24, 58), (x + 24, 66), (x, 66)], "4e525c", "flat", rim=False)


# --- titles: a royal scroll

def roller(a, y):
    a.round(14, y, 386, y + 22, 10, "d8b86a", "planks")
    for x in (2, 378):
        a.oval(x, y - 3, x + 20, y + 25, "8c2a34", "metal")
        a.oval(x + 6, y + 6, x + 14, y + 16, "e8c23a", "metal")


def scroll_side(a):
    a.rect(32, -PAD, 368, a.high + PAD, "c8a86a", "stone")
    a.rect(44, -PAD, 356, a.high + PAD, "34284a", "wool", bevel=False)


def scroll_crown(a):
    a.rect(32, 14, 368, a.high + PAD, "c8a86a", "stone")
    a.rect(44, 24, 356, a.high + PAD, "34284a", "wool", bevel=False)
    roller(a, 4)
    a.poly([(180, 2), (184, -8), (192, -1), (200, -9), (208, -1), (216, -8), (220, 2)], "e8c23a", "metal")


def scroll_base(a):
    a.rect(32, -PAD, 368, 40, "c8a86a", "stone")
    a.rect(44, -PAD, 356, 34, "34284a", "wool", bevel=False)
    roller(a, 34)
    for x, colour in ((182, "8c2a34"), (204, "8c2a34")):
        a.poly([(x, 54), (x + 14, 54), (x + 14, 72), (x + 7, 66), (x, 72)], colour, "wool")
    a.oval(186, 40, 214, 64, "e8c23a", "metal")


# --- kit of the week: a wall calendar

def rings(a, y):
    for x in range(56, 348, 36):
        a.round(x, y, x + 8, y + 24, 4, "c8ced8", "metal")


def calendar_side(a):
    a.rect(30, -PAD, 370, a.high + PAD, "e0dcd0", "stone")
    a.rect(40, -PAD, 360, a.high + PAD, "2e3242", "stone", bevel=False)
    for y in (0, 11):
        a.line([(32, y), (38, y)], "8a8678", 2)


def calendar_crown(a):
    a.rect(30, 8, 370, a.high + PAD, "e0dcd0", "stone")
    a.rect(30, 8, 370, 26, "c8402e", "wool")
    a.rect(40, 26, 360, a.high + PAD, "2e3242", "stone", bevel=False)
    rings(a, -4)


def calendar_base(a):
    a.rect(30, -PAD, 370, 50, "e0dcd0", "stone")
    a.rect(40, -PAD, 360, 38, "2e3242", "stone", bevel=False)
    a.poly([(338, 50), (370, 20), (370, 50)], "b8b4a8", "flat")
    for x in range(56, 320, 22):
        a.rect(x, 40, x + 14, 47, "c8402e" if x == 188 else "b8b4a8", "flat")


# --- weekly recap: a newspaper

def news_side(a):
    a.rect(24, -PAD, 376, a.high + PAD, "c8c4b4", "stone")
    a.rect(36, -PAD, 364, a.high + PAD, "383838", "stone", bevel=False)
    for y in (2, 8, 14, 20):
        a.line([(26, y), (34, y)], "6a665a", 2)
        a.line([(366, y), (374, y)], "6a665a", 2)


def news_crown(a):
    a.rect(24, 4, 376, a.high + PAD, "c8c4b4", "stone")
    a.rect(36, 24, 364, a.high + PAD, "383838", "stone", bevel=False)
    a.line([(32, 9), (368, 9)], "2a2a2a", 2)
    a.words(160, 13, "MONKEY", "2a2a2a")
    a.words(212, 13, "TIMES", "2a2a2a")
    for x in (34, 80, 298, 344):
        a.line([(x, 15), (x + 22, 15)], "6a665a", 4)


def news_base(a):
    a.poly([(24, -PAD), (376, -PAD), (376, 40), (356, 60), (24, 60)], "c8c4b4")
    a.rect(36, -PAD, 364, 38, "383838", "stone", bevel=False)
    a.poly([(356, 60), (356, 40), (376, 40)], "e8e4d4", "flat")
    for y in (44, 50):
        for x in range(36, 340, 60):
            a.line([(x, y), (x + 46, y)], "6a665a", 2)


# --- the peddler's cart

def cart_side(a):
    a.rect(40, -PAD, 360, a.high + PAD, "4a3420", "planks")
    for x in (30, 358):
        post(a, x, -PAD, a.high + PAD, "8a6436", "planks", 12)


def cart_crown(a):
    a.rect(40, 30, 360, a.high + PAD, "4a3420", "planks")
    for x in (30, 358):
        post(a, x, 26, a.high + PAD, "8a6436", "planks", 12)
    for i, x in enumerate(range(8, 392, 32)):
        colour = "a83a32" if i % 2 else "e8dcb4"
        a.poly([(x + 14, 4), (x + 46 if i < 11 else x + 32, 4), (x + 32, 30), (x, 30)], colour, "wool")
        a.oval(x, 20, x + 32, 40, colour, "wool")


def wheel_wood(a, x, y, r):
    a.oval(x, y, x + r, y + r, "6b4420", "planks")
    a.oval(x + 6, y + 6, x + r - 6, y + r - 6, "2a1c10", "flat")
    mid = r // 2
    for dx, dy in ((0, 6), (6, 0), (0, r - 8), (r - 8, 0)):
        a.line([(x + mid, y + mid), (x + (dx or mid), y + (dy or mid))], "8a6436", 3)
    a.oval(x + mid - 4, y + mid - 4, x + mid + 4, y + mid + 4, "c9a23a", "metal")


def cart_base(a):
    a.rect(30, -PAD, 370, 36, "4a3420", "planks")
    a.rect(16, 34, 384, 46, "8a6436", "planks")
    wheel_wood(a, 34, 26, 40)
    wheel_wood(a, 326, 26, 40)
    for x, colour in ((106, "c8a86a"), (130, "a8884a"), (254, "8a6436")):
        a.round(x, 44, x + 22, 64, 8, colour, "wool")
    coins(a, 190, 56, 3)


# --- purchases: a till receipt

def teeth(a, y, down):
    for x in range(40, 360, 16):
        a.poly([(x, y), (x + 16, y), (x + 8, y + (10 if down else -10))], "e8e4d8", "flat")


def receipt_side(a):
    a.rect(38, -PAD, 362, a.high + PAD, "e8e4d8", "stone")
    a.rect(46, -PAD, 354, a.high + PAD, "30323a", "stone", bevel=False)


def receipt_crown(a):
    a.rect(38, 14, 362, a.high + PAD, "e8e4d8", "stone")
    a.rect(46, 22, 354, a.high + PAD, "30323a", "stone", bevel=False)
    teeth(a, 14, False)
    coins(a, 8, 58, 5)
    coins(a, 370, 58, 5)


def receipt_base(a):
    a.rect(38, -PAD, 362, 46, "e8e4d8", "stone")
    a.rect(46, -PAD, 354, 38, "30323a", "stone", bevel=False)
    teeth(a, 46, True)
    coins(a, 8, 52, 6)
    coins(a, 370, 52, 4)


# --- the fisherman: a stall on the pier

def pier_side(a):
    a.rect(38, -PAD, 362, a.high + PAD, "243c50", "planks")
    for x in (24, 362):
        post(a, x, -PAD, a.high + PAD, "7a5a34", "planks", 14)
        a.line([(x, 6), (x + 14, 10)], "d8c8a0", 3)


def fish(a, x, y, colour):
    a.oval(x, y, x + 20, y + 11, colour, "metal")
    a.poly([(x + 18, y + 5), (x + 28, y - 1), (x + 28, y + 12)], colour, "flat")
    a.dot(x + 4, y + 3, "101010")


def pier_crown(a):
    a.rect(38, 28, 362, a.high + PAD, "243c50", "planks")
    for x in (24, 362):
        post(a, x, 10, a.high + PAD, "7a5a34", "planks", 14)
    a.rect(6, 12, 394, 30, "8a6436", "planks")
    a.line([(14, 30), (14, 62)], "d8d8d0", 1)
    fish(a, 6, 60, "e8843a")
    a.line([(386, 30), (386, 50)], "d8d8d0", 1)
    fish(a, 370, 48, "5ab8d8")
    fish(a, 186, 14, "c8d8a0")


def pier_base(a):
    a.rect(38, -PAD, 362, 36, "243c50", "planks")
    a.rect(8, 36, 392, 46, "8a6436", "planks")
    for x in (24, 120, 268, 362):
        post(a, x, 44, 66 + PAD, "6b4a2a", "planks", 14)
    a.rect(0, 54, 400, 66 + PAD, "1f5f86", "wool", rim=False)
    for x in range(8, 390, 36):
        a.line([(x, 58), (x + 14, 58)], "8ac8e8", 2)
    fish(a, 66, 52, "e8843a")
    fish(a, 300, 54, "5ab8d8")


# --- the tackle shop: an open tackle box

def tackle_side(a):
    a.rect(28, -PAD, 372, a.high + PAD, "3a7a4a", "metal")
    a.rect(42, -PAD, 358, a.high + PAD, "22372c", "stone", bevel=False)


def lure(a, x, y, colour):
    a.oval(x, y, x + 10, y + 16, colour, "metal")
    a.line([(x + 5, y + 16), (x + 5, y + 22), (x + 10, y + 20)], "c8ced8", 2)


def tackle_crown(a):
    a.rect(28, 24, 372, a.high + PAD, "3a7a4a", "metal")
    a.rect(42, 30, 358, a.high + PAD, "22372c", "stone", bevel=False)
    a.round(140, 0, 260, 40, 14, "9aa0ac", "metal")
    a.round(154, 10, 246, 44, 8, "000000", "flat", rim=False, bevel=False)
    a.d.rounded_rectangle((154, PAD + 10, 246, PAD + 44), 8, fill=(0, 0, 0, 0))
    a.rect(20, 18, 380, 32, "4a9a5a", "metal")
    lure(a, 34, 40, "e8402e")
    lure(a, 356, 44, "e8c23a")


def tackle_base(a):
    a.round(28, -30, 372, 52, 8, "3a7a4a", "metal")
    a.rect(42, -PAD, 358, 36, "22372c", "stone", bevel=False)
    for x in (80, 300):
        a.rect(x, 36, x + 20, 50, "c8ced8", "metal")
    lure(a, 6, 30, "5ab8d8")
    lure(a, 384, 32, "c858c8")


# --- quests: a treasure map

def map_side(a):
    jagged(a, 24, 376, "c8aa6a", "stone", 8, 11)
    a.rect(42, -PAD, 358, a.high + PAD, "4a4028", "stone", bevel=False)
    a.line([(30, 2), (36, 8)], "8c2a2a", 3)
    a.line([(362, 13), (368, 19)], "8c2a2a", 3)


def map_crown(a):
    a.round(24, 6, 376, a.high + 30, 18, "c8aa6a")
    a.rect(42, 24, 358, a.high + PAD, "4a4028", "stone", bevel=False)
    for x, y in ((40, 12), (336, 10)):
        a.oval(x, y, x + 24, y + 24, "e8d8a8", "flat")
        a.poly([(x + 12, y + 2), (x + 16, y + 12), (x + 8, y + 12)], "a83a32", "flat", bevel=False)
        a.poly([(x + 12, y + 22), (x + 16, y + 12), (x + 8, y + 12)], "33363e", "flat", bevel=False)


def map_base(a):
    a.round(24, -30, 376, 58, 18, "c8aa6a")
    a.rect(42, -PAD, 358, 38, "4a4028", "stone", bevel=False)
    for x in range(64, 300, 20):
        a.line([(x, 48 + (x // 20) % 2 * 4), (x + 8, 48 + (x // 20) % 2 * 4)], "8c2a2a", 3)
    a.line([(314, 40), (334, 58)], "8c2a2a", 5)
    a.line([(334, 40), (314, 58)], "8c2a2a", 5)


# --- the pond book: a ledger of catches

def book_side(a):
    a.rect(10, -PAD, 390, a.high + PAD, "6b2a24", "wool")
    a.rect(22, -PAD, 378, a.high + PAD, "d8d0b8", "stone")
    a.rect(38, -PAD, 362, a.high + PAD, "2c3448", "stone", bevel=False)
    for y in (4, 15):
        a.line([(24, y), (36, y)], "a8a088", 2)
        a.line([(364, y), (376, y)], "a8a088", 2)


def book_crown(a):
    a.round(10, 8, 390, a.high + 30, 10, "6b2a24", "wool")
    a.oval(22, 12, 204, 44, "d8d0b8")
    a.oval(196, 12, 378, 44, "d8d0b8")
    a.rect(22, 26, 378, a.high + PAD, "d8d0b8", rim=False, bevel=False)
    a.rect(38, 30, 362, a.high + PAD, "2c3448", bevel=False)
    a.poly([(330, 4), (344, 4), (344, 52), (337, 44), (330, 52)], "c8402e", "wool")


def book_base(a):
    a.round(10, -30, 390, 56, 10, "6b2a24", "wool")
    a.rect(22, -PAD, 378, 46, "d8d0b8")
    a.rect(38, -PAD, 362, 36, "2c3448", bevel=False)
    a.line([(200, 38), (200, 46)], "8a826a", 4)
    fish(a, 78, 38, "5ab8d8")
    fish(a, 294, 38, "e8843a")


# --- kits: the armoury rack

def sword(a, x, y, blade):
    a.poly([(x + 3, y), (x + 8, y + 6), (x + 8, y + 34), (x - 2, y + 34), (x - 2, y + 6)], blade, "metal")
    a.rect(x - 8, y + 34, x + 14, y + 39, "6b4420", "planks")
    a.rect(x, y + 39, x + 6, y + 50, "4a3420", "planks")


def armoury_side(a):
    panel(a, 46, 354, -PAD, a.high + PAD, "55402a", "2e2a30", "bricks", "planks", 8)
    for x in (8, 368):
        post(a, x, -PAD, a.high + PAD, "6b4420", "planks", 24)
        a.line([(x + 4, 11), (x + 20, 11)], "9aa0ac", 4)


def armoury_crown(a):
    a.rect(46, 30, 354, a.high + PAD, "55402a", "planks")
    a.rect(54, 38, 346, a.high + PAD, "2e2a30", "bricks", bevel=False)
    a.rect(0, 20, 399, 34, "6b4420", "planks")
    for x in (8, 368):
        post(a, x, 30, a.high + PAD, "6b4420", "planks", 24)
    a.line([(150, 2), (250, 34)], "c8ced8", 6)
    a.line([(250, 2), (150, 34)], "c8ced8", 6)
    a.poly([(174, -2), (226, -2), (226, 18), (200, 32), (174, 18)], "a83a32", "metal")
    a.poly([(186, 6), (214, 6), (200, 24)], "e8c23a", "metal")
    sword(a, 18, 36, "8ae8e0")
    sword(a, 378, 36, "c8ced8")


def armoury_base(a):
    a.rect(46, -PAD, 354, 40, "55402a", "planks")
    a.rect(54, -PAD, 346, 34, "2e2a30", "bricks", bevel=False)
    for x in (8, 368):
        post(a, x, -PAD, 58, "6b4420", "planks", 24)
    a.rect(0, 54, 399, 66 + PAD, "4a3420", "planks")
    a.poly([(70, 54), (124, 54), (114, 46), (110, 40), (130, 36), (64, 36), (82, 40), (80, 46)],
           "55565e", "metal")
    for x, colour in ((272, "8ae8e0"), (296, "c8ced8"), (320, "e8c23a")):
        a.round(x, 36, x + 18, 54, 8, colour, "metal")


# --- practice: the training yard

def target(a, x, y, r):
    for i, colour in enumerate(("e8e0d0", "a83a32", "e8e0d0", "a83a32", "e8c23a")):
        step = i * r // 10
        a.oval(x + step, y + step, x + r - step, y + r - step, colour, "flat", bevel=False)


def range_side(a):
    a.rect(42, -PAD, 358, a.high + PAD, "3a3a2c", "wool")
    for x in (26, 358):
        post(a, x, -PAD, a.high + PAD, "8a6436", "planks", 16)


def range_crown(a):
    a.rect(42, 30, 358, a.high + PAD, "3a3a2c", "wool")
    for x in (26, 358):
        post(a, x, 20, a.high + PAD, "8a6436", "planks", 16)
    a.rect(26, 18, 374, 32, "a8804c", "planks")
    target(a, 6, 2, 56)
    target(a, 338, 2, 56)
    a.line([(150, 12), (250, 12)], "8a6436", 3)
    a.poly([(250, 6), (264, 12), (250, 18)], "c8ced8", "flat")
    a.poly([(150, 12), (138, 4), (146, 12), (138, 20)], "e8e0d0", "flat")


def bale(a, x, y):
    a.rect(x, y, x + 36, y + 20, "c9a23a", "leaves")
    for at in (x + 10, x + 26):
        a.line([(at, y), (at, y + 20)], "8a6436", 2)


def range_base(a):
    a.rect(42, -PAD, 358, 40, "3a3a2c", "wool")
    a.rect(26, 38, 374, 46, "a8804c", "planks")
    a.rect(0, 54, 400, 66 + PAD, "4c7a2e", "leaves")
    bale(a, 4, 36)
    bale(a, 44, 36)
    bale(a, 24, 20)
    post(a, 344, 24, 60, "8a6436", "planks", 6)
    a.rect(328, 28, 366, 33, "8a6436", "planks")
    a.round(337, 24, 357, 48, 7, "c9a23a", "leaves")
    a.oval(339, 8, 355, 25, "c8a86a", "wool")


# --- shields: the whole screen is one

def shield_side(a):
    a.rect(30, -PAD, 370, a.high + PAD, "8a8e98", "metal")
    a.rect(44, -PAD, 356, a.high + PAD, "2e3a5a", "planks", bevel=False)


def shield_crown(a):
    a.poly([(30, 8), (110, 18), (200, 0), (290, 18), (370, 8), (370, 96), (30, 96)], "8a8e98", "metal")
    a.poly([(44, 26), (110, 32), (200, 16), (290, 32), (356, 26), (356, 96), (44, 96)], "2e3a5a",
           "planks", bevel=False)
    for x, y in ((34, 14), (360, 14), (196, 4)):
        a.oval(x, y, x + 8, y + 8, "e8c23a", "metal")


def shield_base(a):
    a.poly([(30, -PAD), (370, -PAD), (370, 16), (300, 46), (200, 66), (100, 46), (30, 16)], "8a8e98", "metal")
    a.poly([(44, -PAD), (356, -PAD), (356, 10), (296, 36), (200, 52), (104, 36), (44, 10)], "2e3a5a",
           "planks", bevel=False)
    a.oval(190, 42, 210, 60, "e8c23a", "metal")


# --- parkour: a mountain

def mountain_side(a):
    jagged(a, 14, 386, "6a625a", "stone", 16, 11)
    a.rect(44, -PAD, 356, a.high + PAD, "2e3440", "stone", bevel=False)


def mountain_crown(a):
    a.poly([(200, -6), (262, 24), (300, 14), (386, 58), (370, 96), (30, 96), (14, 56), (96, 18),
            (140, 30)], "6a625a")
    a.poly([(200, -6), (238, 13), (222, 12), (210, 22), (196, 12), (180, 20), (166, 15)], "e8ecf0", "flat")
    a.poly([(96, 18), (122, 29), (108, 28), (98, 36), (86, 27), (74, 30)], "e8ecf0", "flat")
    a.poly([(300, 14), (330, 29), (314, 28), (304, 36), (292, 26), (276, 24)], "e8ecf0", "flat")
    a.rect(44, 40, 356, a.high + PAD, "2e3440", "stone", bevel=False)
    a.line([(200, -8), (200, 8)], "c8ced8", 2)
    a.poly([(200, -8), (220, -3), (200, 2)], "c8402e", "flat")


def mountain_base(a):
    a.poly([(14, -PAD), (386, -PAD), (400, 66 + PAD), (0, 66 + PAD)], "6a625a")
    a.rect(44, -PAD, 356, 36, "2e3440", "stone", bevel=False)
    a.rect(0, 54, 400, 66 + PAD, "4c7a2e", "leaves")
    for x in (8, 30, 356, 378):
        a.poly([(x + 8, 20), (x + 18, 58), (x - 2, 58)], "2a5a30", "leaves")
    for x, y in ((90, 46), (130, 40), (256, 42), (296, 47)):
        a.rect(x, y, x + 20, y + 6, "b08a52", "planks")


# --- bridging: a rope bridge over the drop

def bridge_side(a):
    a.rect(34, -PAD, 366, a.high + PAD, "3a5a86", "wool")
    for x in (20, 368):
        a.line([(x + 6, -PAD), (x + 6, a.high + PAD)], "c8a86a", 6)
        a.line([(x, 4), (x + 12, 14)], "8a6436", 3)


def bridge_crown(a):
    a.rect(34, 30, 366, a.high + PAD, "3a5a86", "wool")
    for x in (10, 366):
        post(a, x, 4, a.high + PAD, "6b4a2a", "planks", 24)
    for x in (20, 368):
        a.line([(x + 6, 40), (x + 6, a.high + PAD)], "c8a86a", 6)
    for sag, colour in ((36, "c8a86a"), (26, "a8884a")):
        points = [(x, 8 + sag * math.sin(math.pi * (x - 22) / 356)) for x in range(22, 379, 4)]
        a.line(points, colour, 4)
    for x in (60, 130, 340):
        a.round(x, 4, x + 30, 14, 5, "e8ecf0", "flat")


def bridge_base(a):
    a.rect(34, -PAD, 366, 38, "3a5a86", "wool")
    for x in (10, 366):
        post(a, x, 16, 56, "6b4a2a", "planks", 24)
    for x in range(34, 366, 22):
        dip = int(10 * math.sin(math.pi * (x - 34) / 332))
        a.rect(x, 38 + dip, x + 18, 48 + dip, "8a6436", "planks")
    a.line([(x, 34 + 10 * math.sin(math.pi * (x - 34) / 332)) for x in range(34, 367, 4)], "c8a86a", 3)
    for x, colour in ((0, "5a5048"), (370, "5a5048")):
        a.rect(x, 54, x + 30, 66 + PAD, colour, "stone")


# --- minigames: an arcade cabinet

def arcade_side(a):
    a.rect(28, -PAD, 372, a.high + PAD, "5a2a7a", "metal")
    a.rect(44, -PAD, 356, a.high + PAD, "14162a", "flat", bevel=False)
    for x in (32, 362):
        a.rect(x, 2, x + 6, 10, "e8c23a", "flat")
        a.rect(x, 13, x + 6, 20, "3ae8d8", "flat")


def arcade_crown(a):
    a.poly([(48, -2), (352, -2), (372, 24), (372, 96), (28, 96), (28, 24)], "5a2a7a", "metal")
    a.rect(44, 26, 356, a.high + PAD, "14162a", "flat", bevel=False)
    a.round(96, 2, 304, 22, 4, "e8e0a0", "flat")
    a.words(128, 7, "MINIGAMES", "5a2a7a")
    for x in range(52, 96, 12):
        for at in (x, 400 - x - 6):
            a.oval(at, 8, at + 6, 14, "e8402e" if x % 24 else "3ae8d8", "flat")


def arcade_base(a):
    a.rect(28, -PAD, 372, 40, "5a2a7a", "metal")
    a.rect(44, -PAD, 356, 34, "14162a", "flat", bevel=False)
    a.poly([(28, 38), (372, 38), (392, 66 + PAD), (8, 66 + PAD)], "7a3a9a", "metal")
    a.line([(70, 52), (64, 34)], "c8ced8", 5)
    a.oval(54, 24, 74, 42, "e8402e", "metal")
    for i, colour in enumerate(("e8c23a", "3ae8d8", "4cb848", "e8402e")):
        a.oval(250 + i * 28, 46, 268 + i * 28, 58, colour, "metal")
    a.rect(186, 46, 214, 58, "33363e", "metal")


# --- build battle: a building site

def hazard(a, x0, y0, x1, y1):
    a.rect(x0, y0, x1, y1, "e8c23a", "flat")
    for x in range(x0, x1 - 10, 20):
        a.poly([(x + 8, y0), (x + 18, y0), (x + 10, y1), (x, y1)], "22232a", "flat", rim=False, bevel=False)


def scaffold(a, x):
    for at in (x, x + 22):
        a.rect(at, -PAD, at + 4, a.high + PAD, "c8a030", "metal")
    a.line([(x, 0), (x + 24, 22)], "c8a030", 3)
    a.line([(x, a.high), (x + 26, a.high)], "c8a030", 3)


def site_side(a):
    a.rect(40, -PAD, 360, a.high + PAD, "3c3a34", "bricks")
    scaffold(a, 10)
    scaffold(a, 364)


def site_crown(a):
    a.rect(40, 28, 360, a.high + PAD, "3c3a34", "bricks")
    for x in (10, 32, 364, 386):
        a.rect(x, 18, x + 4, a.high + PAD, "c8a030", "metal")
    hazard(a, 4, 14, 396, 30)
    a.rect(20, 0, 380, 8, "e8c23a", "metal")
    for x in range(24, 372, 16):
        a.line([(x, 1), (x + 8, 7), (x + 16, 1)], "8a6a1a", 2)
    a.line([(346, 8), (346, 52)], "22232a", 2)
    a.rect(334, 50, 360, 70, "a86a3a", "bricks")


def site_base(a):
    a.rect(40, -PAD, 360, 38, "3c3a34", "bricks")
    scaffold(a, 10)
    scaffold(a, 364)
    hazard(a, 40, 38, 360, 50)
    a.rect(0, 54, 400, 66 + PAD, "8a7050", "stone")
    for x, colour in ((52, "a86a3a"), (78, "787c86"), (65, "6b9a3a")):
        a.rect(x, 54 - (38 if x == 65 else 20), x + 24, 54 - (20 if x == 65 else 0), colour, "bricks")
    a.poly([(300, 54), (320, 26), (340, 54)], "e8843a", "flat")
    a.line([(309, 42), (331, 42)], "f0f0e8", 4)


# --- spleef: an igloo's worth of snow

def snow_side(a):
    a.rect(34, -PAD, 366, a.high + PAD, "a8d0e8", "bricks")
    a.rect(46, -PAD, 354, a.high + PAD, "2a4a66", "stone", bevel=False)


def icicles(a, y):
    for i, x in enumerate(range(30, 366, 18)):
        a.poly([(x, y), (x + 12, y), (x + 6, y + 10 + (i * 7) % 16)], "c8ecff", "flat")


def snow_crown(a):
    a.oval(22, 0, 378, 130, "d8ecf8", "bricks")
    a.oval(46, 24, 354, 118, "2a4a66", bevel=False)
    a.rect(34, 64, 366, a.high + PAD, "a8d0e8", "bricks", rim=False)
    a.rect(46, 58, 354, a.high + PAD, "2a4a66", rim=False, bevel=False)
    icicles(a, 22)
    for x, y in ((8, 8), (16, 40), (384, 20), (370, 4), (6, 70), (388, 58)):
        a.dot(x, y, "f0f8ff", 4)


def shovel(a, x, y):
    a.line([(x + 8, y), (x + 8, y + 30)], "8a6436", 4)
    a.round(x, y + 28, x + 18, y + 46, 5, "8ae8e0", "metal")


def snow_base(a):
    a.rect(34, -PAD, 366, 40, "a8d0e8", "bricks")
    a.rect(46, -PAD, 354, 34, "2a4a66", "stone", bevel=False)
    a.oval(-30, 40, 140, 90, "e8f4fc", "stone")
    a.oval(110, 44, 290, 92, "e8f4fc", "stone")
    a.oval(260, 40, 430, 90, "e8f4fc", "stone")
    shovel(a, 8, 4)
    shovel(a, 374, 4)


# --- survival games: a supply drop

def crate_side(a):
    panel(a, 32, 368, -PAD, a.high + PAD, "8a6436", "3c3020", "planks", "planks", 14)
    for x in (34, 356):
        a.rect(x, -PAD, x + 10, a.high + PAD, "55565e", "metal")


def crate_crown(a):
    for x in (40, 130, 270, 360):
        a.line([(200 + (x - 200) // 3, 20), (x, 52)], "d8d0b8", 1)
    for i, x in enumerate(range(100, 300, 40)):
        a.oval(x, -6 + abs(i - 2) * 4, x + 44, 28 + abs(i - 2) * 4, "c8402e" if i % 2 else "e8e0d0", "wool")
    a.d.rectangle((90, PAD + 24, 310, PAD + 40), fill=(0, 0, 0, 0))
    panel(a, 32, 368, 44, a.high + PAD, "8a6436", "3c3020", "planks", "planks", 14)
    for x in (34, 356):
        a.rect(x, 46, x + 10, a.high + PAD, "55565e", "metal")
    for x in (40, 130, 270, 360):
        a.line([(200 + (x - 200) // 2, 22), (x, 46)], "d8d0b8", 1)


def crate_base(a):
    panel(a, 32, 368, -PAD, 48, "8a6436", "3c3020", "planks", "planks", 14)
    for x in (34, 356):
        a.rect(x, -PAD, x + 10, 48, "55565e", "metal")
    a.rect(186, 36, 214, 52, "c9a23a", "metal")
    a.rect(0, 56, 400, 66 + PAD, "4c7a2e", "leaves")
    for x in (4, 372):
        a.oval(x, 36, x + 26, 62, "3f7a2e", "leaves")


# --- pillars of fortune

def pillar_side(a):
    a.rect(52, -PAD, 348, a.high + PAD, "201a30", "stone")
    for x in (6, 358):
        a.rect(x, -PAD, x + 36, a.high + PAD, "3a2a5a", "bricks")


def pillar_crown(a):
    a.rect(52, 30, 348, a.high + PAD, "201a30", "stone")
    for x in (6, 358):
        a.rect(x, 24, x + 36, a.high + PAD, "3a2a5a", "bricks")
        a.rect(x - 4, 16, x + 40, 28, "8a5ac8", "metal")
        a.poly([(x + 18, -4), (x + 28, 6), (x + 18, 16), (x + 8, 6)], "3ae8d8", "metal")
    for x, y, colour in ((84, 8, "787c86"), (132, 0, "a86a3a"), (188, 6, "4c8a34"), (244, 0, "e8c23a"),
                         (296, 10, "8ae8e0")):
        a.rect(x, y, x + 18, y + 18, colour, "bricks")


def pillar_base(a):
    a.rect(52, -PAD, 348, 40, "201a30", "stone")
    for x in (6, 358):
        a.rect(x, -PAD, x + 36, 66 + PAD, "3a2a5a", "bricks")
    for x, y, colour in ((64, 44, "787c86"), (120, 50, "a86a3a"), (260, 46, "e8c23a"), (316, 52, "4c8a34")):
        a.rect(x, y, x + 16, y + 14, colour, "bricks")


# --- anything else: a plain signpost under the stars

def sign_side(a):
    panel(a, 40, 360, -PAD, a.high + PAD, "8a6436", "2a3050", "wool", "planks", 8)


def sign_crown(a):
    panel(a, 40, 360, 26, a.high + PAD, "8a6436", "2a3050", "wool", "planks", 8)
    for x, y in ((14, 10), (26, 44), (382, 16), (366, 52), (60, 6), (330, 4)):
        a.dot(x, y, "ffe890", 4)


def sign_base(a):
    panel(a, 40, 360, -PAD, 40, "8a6436", "2a3050", "wool", "planks", 8)
    post(a, 188, 38, 66 + PAD, "6b4a2a", "planks", 24)
    a.rect(0, 58, 400, 66 + PAD, "4c7a2e", "leaves")


# MenuTheme.scene picks by number: keep its list in step with this one.
SCENES = [
    (club_crown, club_side, club_base),                  # 0
    (hut_crown, hut_side, hut_base),                     # 1
    (rank_crown, rank_side, rank_base),                  # 2
    (card_crown, card_side, card_base),                  # 3
    (gantry_crown, gantry_side, gantry_base),            # 4
    (kennel_crown, kennel_side, kennel_base),            # 5
    (stage_crown, stage_side, stage_base),               # 6
    (grave_crown, grave_side, grave_base),               # 7
    (wanted_crown, wanted_side, wanted_base),            # 8
    (clip_crown, clip_side, clip_base),                  # 9
    (slip_crown, slip_side, slip_base),                  # 10
    (roulette_crown, roulette_side, roulette_base),      # 11
    (bounty_crown, bounty_side, bounty_base),            # 12
    (circus_crown, circus_side, circus_base),            # 13
    (castle_crown, castle_side, castle_base),            # 14
    (scroll_crown, scroll_side, scroll_base),            # 15
    (calendar_crown, calendar_side, calendar_base),      # 16
    (news_crown, news_side, news_base),                  # 17
    (cart_crown, cart_side, cart_base),                  # 18
    (receipt_crown, receipt_side, receipt_base),         # 19
    (pier_crown, pier_side, pier_base),                  # 20
    (tackle_crown, tackle_side, tackle_base),            # 21
    (map_crown, map_side, map_base),                     # 22
    (book_crown, book_side, book_base),                  # 23
    (armoury_crown, armoury_side, armoury_base),         # 24
    (range_crown, range_side, range_base),               # 25
    (shield_crown, shield_side, shield_base),            # 26
    (mountain_crown, mountain_side, mountain_base),      # 27
    (bridge_crown, bridge_side, bridge_base),            # 28
    (arcade_crown, arcade_side, arcade_base),            # 29
    (site_crown, site_side, site_base),                  # 30
    (snow_crown, snow_side, snow_base),                  # 31
    (crate_crown, crate_side, crate_base),               # 32
    (pillar_crown, pillar_side, pillar_base),            # 33
    (sign_crown, sign_side, sign_base),                  # 34
]


def pieces(index):
    """The crown, side and base of one scene as finished images."""
    out = []
    for name, draw, high in zip(("top", "mid", "bottom"), SCENES[index], (CROWN, TALL, BASE)):
        art = Art(high, f"{index}{name}")
        draw(art)
        out.append((name, art.done()))
    return out


def build(files):
    providers = [{"type": "space", "advances": {
        **{chr(0xF000 + bit): 1 << bit for bit in range(9)},
        **{chr(0xF010 + bit): -(1 << bit) for bit in range(9)}}}]
    for index in range(len(SCENES)):
        base = FIRST + index * 256
        for (part, im), start in zip(pieces(index), (0, 16, 128)):
            for side, name in enumerate(("left", "right")):
                half = im.crop((side * HALF, 0, (side + 1) * HALF, im.height))
                # A faint pixel in the last column holds the glyph to its full width.
                if all(half.getpixel((HALF - 1, y))[3] == 0 for y in range(half.height)):
                    half.putpixel((HALF - 1, 0), (0, 0, 0, 1))
                out = io.BytesIO()
                half.save(out, "PNG")
                path = f"font/scene_{index}_{part}_{name}.png"
                files["assets/guild/textures/" + path] = out.getvalue()
                for row in ([0] if part == "top" else range(1, ROWS)):
                    code = base + (side if part == "top" else start + 2 * row + side)
                    providers.append(dict(type="bitmap", file="guild:" + path, height=im.height,
                                          ascent=ASCENT - TALL * row, chars=[chr(code)]))
    files["assets/guild/font/backdrop.json"] = json.dumps(dict(providers=providers)).encode()
