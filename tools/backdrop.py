"""Scenery behind the button menus.

A dialog cannot be given a background, but its banner is text, and a glyph in
it may hang far below its own line. The buttons are drawn after it, so they
sit on top. Every menu family gets an object of its own, with its own outline:
a crown round the banner, sides that repeat for as long as the menu is, and a
base with its own props.

Buttons are the last thing in a dialog and everything below them is clipped,
so EditorDialog leaves two rows of empty buttons for the base to show in.

Font guild:backdrop, one block of 256 code points for each scene:
  +0, +1            the crown (88 px), left and right halves
  +16+2n, +17+2n    a length of side (22 px) n strips down
  +128+2n, +129+2n  the base (66 px) n strips down
MenuTheme.backdrop puts them together and picks the scene by its number here.

Where things are, in pixels: the banner covers x 72-328, y 26-66 of the crown;
buttons sit inside x 49-351 and end somewhere between y 22 and 44 of the base. Words are pale, so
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

    def done(self):
        return self.im.crop((0, PAD, W, PAD + self.high))


def coins(a, x, y, high):
    for i in range(high):
        a.oval(x, y - i * 5, x + 22, y + 9 - i * 5, "e8c23a", "metal")


def wheel(a, cx, cy, r):
    a.oval(cx - r, cy - r, cx + r, cy + r, "8a5a2a", "planks")
    for i in range(16):
        turn = lambda k: (cx + (r - 7) * math.cos(k * math.pi / 8), cy + (r - 7) * math.sin(k * math.pi / 8))
        a.poly([(cx, cy), turn(i), turn(i + 1)], "a83a32" if i % 2 else "1f1f24", "flat", bevel=False)
    a.oval(cx - r // 3, cy - r // 3, cx + r // 3, cy + r // 3, "e8c23a", "metal")


def fish(a, x, y, colour):
    a.oval(x, y, x + 20, y + 11, colour, "metal")
    a.poly([(x + 18, y + 5), (x + 28, y - 1), (x + 28, y + 12)], colour, "flat")
    a.dot(x + 4, y + 3, "101010")


def lure(a, x, y, colour):
    a.oval(x, y, x + 10, y + 16, colour, "metal")
    a.line([(x + 5, y + 16), (x + 5, y + 22), (x + 10, y + 20)], "c8ced8", 2)


def target(a, x, y, r):
    for i, colour in enumerate(("e8e0d0", "a83a32", "e8e0d0", "a83a32", "e8c23a")):
        step = i * r // 10
        a.oval(x + step, y + step, x + r - step, y + r - step, colour, "flat", bevel=False)


# ------------------------------------------------------------------ scenes
#
# Every menu is built the same way, so they read as one set: the same board at
# the same width, a cap along the top, a pair of emblems in its corners, a pair
# of posts down its sides and a floor with a prop at each end. Only the cap's
# shape, the materials, the emblem, the posts and the props change.

LEFT, RIGHT, RIM = 32, 368, 10
RIM_Y, FLOOR = 44, 56


# caps: the top edge of the board, above the banner
def cap_beam(a, c, g):
    a.rect(16, 10, 384, 24, c, g)


def cap_gable(a, c, g):
    a.poly([(200, -4), (388, 18), (388, 26), (200, 10), (12, 26), (12, 18)], c, g)
    a.poly([(200, 8), (340, 24), (60, 24)], c, g, bevel=False)


def cap_arch(a, c, g):
    dome = [(200 - 184 * math.cos(math.pi * i / 24), 24 - 24 * math.sin(math.pi * i / 24)) for i in range(25)]
    a.poly(dome, c, g)
    a.rect(16, 18, 384, 26, c, g)


def cap_barbell(a, c, g):
    cap_beam(a, c, g)
    a.rect(4, 4, 396, 9, "b8bec8", "flat")
    for x, high, colour in ((20, 22, "c8402e"), (34, 18, "2e62c8"), (46, 14, "e8c23a")):
        for at in (x, 400 - x - 10):
            a.round(at, 6 - high // 2 + 4, at + 10, 6 + high // 2 + 2, 3, colour, "metal")


def cap_crenels(a, c, g):
    for x in range(16, 372, 32):
        a.rect(x, 4, x + 18, 18, c, g)
    a.rect(16, 14, 384, 24, c, g)


def cap_awning(a, c, g):
    for i, x in enumerate(range(16, 384, 46)):
        colour = c if i % 2 == 0 else "e8dcb4"
        a.rect(x, 4, x + 46, 18, colour, g, rim=False)
        a.oval(x, 10, x + 46, 28, colour, g)


def cap_roller(a, c, g):
    a.round(14, 8, 386, 26, 9, c, g)
    for x in (2, 382):
        a.round(x, 4, x + 16, 30, 7, c, "metal")


def cap_peak(a, c, g):
    a.poly([(12, 26), (80, 8), (130, 18), (200, -4), (270, 18), (320, 8), (388, 26)], c, g)


# posts: the same place and width on every menu
def post_plain(a, x, c, grain="planks"):
    a.rect(x, -PAD, x + 12, a.high + PAD, c, grain)


def post_banded(a, x, c):
    post_plain(a, x, c, "metal")
    for y in range(-PAD, a.high + PAD, 11):
        a.rect(x, y, x + 12, y + 3, "2a2c34", "flat", rim=False, bevel=False)


def post_rope(a, x, c):
    a.rect(x + 3, -PAD, x + 9, a.high + PAD, c, "flat")
    for y in range(-PAD, a.high + PAD, 11):
        a.line([(x + 1, y), (x + 11, y + 6)], c, 3)


def post_leaf(a, x, c):
    a.rect(x, -PAD, x + 12, a.high + PAD, c, "leaves")
    a.line([(x + 6, -PAD), (x + 6, a.high + PAD)], "8a6436", 2)


# emblems: each fits a 34 px square with its top left at x, y
def em_banana(a, x, y):
    a.poly([(x + 6, y + 2), (x + 14, y + 18), (x + 28, y + 22), (x + 34, y + 18), (x + 26, y + 32),
            (x + 9, y + 28), (x + 1, y + 12)], "f0d040", "flat")


def em_house(a, x, y):
    a.rect(x + 6, y + 14, x + 28, y + 32, "c8a86a", "planks")
    a.poly([(x + 17, y), (x + 34, y + 16), (x, y + 16)], "c8402e", "bricks")
    a.rect(x + 13, y + 20, x + 21, y + 32, "4a2e1c", "flat")


def em_trophy(a, x, y):
    for at in (x, x + 24):
        a.oval(at, y + 2, at + 10, y + 16, "e8c23a", "metal")
    a.poly([(x + 5, y), (x + 29, y), (x + 24, y + 18), (x + 10, y + 18)], "e8c23a", "metal")
    a.rect(x + 14, y + 17, x + 20, y + 26, "c9a23a", "metal")
    a.rect(x + 8, y + 26, x + 26, y + 33, "6b4420", "planks")


def em_head(a, x, y):
    a.round(x + 3, y + 2, x + 31, y + 32, 6, "8a5a34")
    a.rect(x + 8, y + 12, x + 26, y + 28, "d8b08a", "flat")
    for at in (x + 11, x + 19):
        a.rect(at, y + 15, at + 4, y + 19, "1a1410", "flat", rim=False, bevel=False)


def em_flag(a, x, y):
    a.rect(x + 3, y, x + 7, y + 34, "c8ced8", "metal")
    a.rect(x + 7, y + 2, x + 33, y + 20, "e8e8e0", "flat")
    for row in range(3):
        for col in range(4):
            if (row + col) % 2:
                a.rect(x + 9 + col * 6, y + 4 + row * 5, x + 14 + col * 6, y + 8 + row * 5,
                       "1a1a1e", "flat", rim=False, bevel=False)


def em_star(a, x, y, colour="f0d040"):
    pts = []
    for i in range(10):
        r = 17 if i % 2 == 0 else 7
        t = math.pi * (i / 5 - 0.5)
        pts.append((x + 17 + r * math.cos(t), y + 17 + r * math.sin(t)))
    a.poly(pts, colour, "flat")


def em_ghost(a, x, y):
    a.oval(x + 4, y, x + 30, y + 26, "c8e8e0", "flat")
    a.poly([(x + 4, y + 13), (x + 30, y + 13), (x + 30, y + 34), (x + 23, y + 28), (x + 17, y + 34),
            (x + 11, y + 28), (x + 4, y + 34)], "c8e8e0", "flat")
    for at in (x + 10, x + 20):
        a.rect(at, y + 10, at + 4, y + 17, "20222a", "flat", rim=False, bevel=False)


def em_aim(a, x, y):
    a.oval(x + 3, y + 3, x + 31, y + 31, "c8402e", "flat")
    a.oval(x + 9, y + 9, x + 25, y + 25, "2a1818", "flat", bevel=False)
    a.rect(x + 15, y, x + 19, y + 34, "e8e0d0", "flat", rim=False, bevel=False)
    a.rect(x, y + 15, x + 34, y + 19, "e8e0d0", "flat", rim=False, bevel=False)


def em_page(a, x, y):
    a.rect(x + 5, y, x + 29, y + 33, "e8e0c8", "stone")
    for row in range(y + 8, y + 30, 6):
        a.line([(x + 10, row), (x + 24, row)], "6b5a3a", 2)
    a.rect(x + 14, y + 2, x + 20, y + 6, "c8402e", "flat")


def em_coin(a, x, y):
    a.oval(x + 1, y + 1, x + 33, y + 33, "e8c23a", "metal")
    a.oval(x + 8, y + 8, x + 26, y + 26, "c9a23a", "metal")
    a.rect(x + 15, y + 11, x + 19, y + 23, "f8e890", "flat", rim=False)


def em_wheel(a, x, y):
    wheel(a, x + 17, y + 17, 17)


def em_pennant(a, x, y):
    a.rect(x + 3, y, x + 7, y + 34, "8a6436", "planks")
    a.poly([(x + 7, y + 2), (x + 34, y + 10), (x + 7, y + 20)], "c8402e", "wool")


def em_shield(a, x, y, colour="a83a32"):
    a.poly([(x + 3, y + 1), (x + 31, y + 1), (x + 31, y + 18), (x + 17, y + 34), (x + 3, y + 18)],
           "c8ced8", "metal")
    a.poly([(x + 8, y + 6), (x + 26, y + 6), (x + 26, y + 16), (x + 17, y + 27), (x + 8, y + 16)],
           colour, "wool")


def em_crown(a, x, y):
    a.poly([(x + 2, y + 28), (x, y + 6), (x + 9, y + 16), (x + 17, y + 2), (x + 25, y + 16),
            (x + 34, y + 6), (x + 32, y + 28)], "e8c23a", "metal")
    a.rect(x + 14, y + 18, x + 20, y + 24, "c8402e", "flat")


def em_calendar(a, x, y):
    a.rect(x + 2, y + 4, x + 32, y + 32, "e8e4d8")
    a.rect(x + 2, y + 4, x + 32, y + 13, "c8402e", "wool")
    for at in (x + 8, x + 22):
        a.rect(at, y, at + 4, y + 9, "9aa0ac", "metal")
    for row in (y + 18, y + 25):
        for col in range(x + 7, x + 28, 7):
            a.rect(col, row, col + 3, row + 3, "55565e", "flat", rim=False, bevel=False)


def em_bag(a, x, y):
    a.oval(x + 3, y + 10, x + 31, y + 34, "a8804c", "wool")
    a.poly([(x + 10, y + 2), (x + 24, y + 2), (x + 20, y + 14), (x + 14, y + 14)], "a8804c", "wool")
    a.rect(x + 11, y + 11, x + 23, y + 14, "c8402e", "flat")


def em_fish(a, x, y):
    fish(a, x + 2, y + 11, "e8843a")


def em_lure(a, x, y):
    lure(a, x + 12, y + 4, "e8402e")


def em_compass(a, x, y):
    a.oval(x + 1, y + 1, x + 33, y + 33, "c9a23a", "metal")
    a.oval(x + 6, y + 6, x + 28, y + 28, "e8d8a8", "flat", bevel=False)
    a.poly([(x + 17, y + 7), (x + 22, y + 17), (x + 12, y + 17)], "a83a32", "flat", bevel=False)
    a.poly([(x + 17, y + 27), (x + 22, y + 17), (x + 12, y + 17)], "33363e", "flat", bevel=False)


def em_book(a, x, y):
    a.rect(x + 2, y + 3, x + 32, y + 31, "6b2a24", "wool")
    a.rect(x + 7, y + 7, x + 29, y + 27, "d8d0b8")
    a.line([(x + 18, y + 7), (x + 18, y + 27)], "8a826a", 2)


def em_swords(a, x, y):
    for start, end in (((x + 2, y + 2), (x + 30, y + 30)), ((x + 32, y + 2), (x + 4, y + 30))):
        a.line([start, end], "1a1410", 7)
        a.line([start, end], "c8ced8", 4)
    for at in (x, x + 24):
        a.rect(at, y + 25, at + 10, y + 31, "6b4420", "planks")


def em_target(a, x, y):
    target(a, x, y, 34)


def em_blue_shield(a, x, y):
    em_shield(a, x, y, "2e62c8")


def em_mountain(a, x, y):
    a.poly([(x + 17, y + 1), (x + 34, y + 32), (x, y + 32)], "787068")
    a.poly([(x + 17, y + 1), (x + 24, y + 14), (x + 18, y + 12), (x + 14, y + 16), (x + 10, y + 14)],
           "e8ecf0", "flat")


def em_bricks(a, x, y):
    a.rect(x + 2, y + 6, x + 32, y + 28, "a86a3a", "bricks")


def em_pad(a, x, y):
    a.rect(x + 12, y + 2, x + 22, y + 32, "e8e0a0", "flat")
    a.rect(x + 2, y + 12, x + 32, y + 22, "e8e0a0", "flat")
    a.rect(x + 13, y + 13, x + 21, y + 21, "5a2a7a", "flat", rim=False)


def em_cone(a, x, y):
    a.poly([(x + 17, y + 1), (x + 29, y + 28), (x + 5, y + 28)], "e8843a", "flat")
    a.line([(x + 11, y + 17), (x + 23, y + 17)], "f0f0e8", 4)
    a.rect(x + 1, y + 27, x + 33, y + 33, "e8843a", "flat")


def em_snow(a, x, y):
    for start, end in (((17, 1), (17, 33)), ((1, 17), (33, 17)), ((6, 6), (28, 28)), ((28, 6), (6, 28))):
        a.line([(x + start[0], y + start[1]), (x + end[0], y + end[1])], "e8f4fc", 4)


def em_chest(a, x, y):
    a.rect(x + 2, y + 6, x + 32, y + 30, "a8743a", "planks")
    a.line([(x + 3, y + 16), (x + 31, y + 16)], "3a2416", 2)
    a.rect(x + 14, y + 13, x + 20, y + 21, "c8ced8", "metal")


def em_gem(a, x, y):
    a.poly([(x + 17, y), (x + 32, y + 13), (x + 17, y + 34), (x + 2, y + 13)], "3ae8d8", "metal")


# props: each stands on the floor, its left edge at x
def pr_barrel(a, x):
    a.oval(x + 3, FLOOR - 28, x + 27, FLOOR, "8a5a2a", "planks")
    for y in (FLOOR - 20, FLOOR - 8):
        a.line([(x + 5, y), (x + 25, y)], "55565e", 3)


def pr_weight(a, x):
    a.oval(x + 8, FLOOR - 28, x + 22, FLOOR - 16, "9aa0ac", "metal")
    a.oval(x + 3, FLOOR - 22, x + 27, FLOOR, "33363e", "metal")


def pr_coins(a, x):
    coins(a, x + 4, FLOOR - 9, 5)


def pr_bush(a, x):
    a.oval(x + 1, FLOOR - 22, x + 31, FLOOR + 2, "3f7a2e", "leaves")


def pr_rock(a, x):
    a.poly([(x + 2, FLOOR), (x + 8, FLOOR - 16), (x + 19, FLOOR - 21), (x + 29, FLOOR - 8), (x + 30, FLOOR)],
           "787c86")


def pr_lamp(a, x):
    a.rect(x + 13, FLOOR - 22, x + 17, FLOOR, "55565e", "metal")
    a.rect(x + 8, FLOOR - 34, x + 22, FLOOR - 20, "ffcf64", "flat")


def pr_crate(a, x):
    a.rect(x + 3, FLOOR - 24, x + 27, FLOOR, "8a6436", "planks")
    a.line([(x + 5, FLOOR - 22), (x + 25, FLOOR - 2)], "4a3420", 2)


def pr_bale(a, x):
    a.rect(x, FLOOR - 18, x + 32, FLOOR, "c9a23a", "leaves")
    a.line([(x + 10, FLOOR - 18), (x + 10, FLOOR)], "8a6436", 2)
    a.line([(x + 22, FLOOR - 18), (x + 22, FLOOR)], "8a6436", 2)


# Frame, its grain, board, floor, cap, posts, post colour, emblem, prop.
# MenuTheme.scene picks by number: keep its list in step with this one.
W_, M_, B_, S_, L_ = "planks", "metal", "bricks", "stone", "leaves"
P, Q, R, V = post_plain, post_banded, post_rope, post_leaf
SCENES = [
    ("6b4a2a", W_, "46301c", "3f7a2e", cap_arch, V, "3c5a22", em_banana, pr_bush),      # 0 club
    ("8a6a3a", W_, "46301c", "2f6f8a", cap_gable, P, "6b4a2a", em_house, pr_barrel),    # 1 shacks
    ("80868f", M_, "1f3a30", "34363e", cap_barbell, Q, "80868f", em_trophy, pr_weight),    # 2 rankings
    ("c8c4b8", S_, "252b40", "34363e", cap_arch, P, "2e62c8", em_head, pr_lamp),        # 3 profile
    ("666c76", M_, "34363e", "26272c", cap_beam, Q, "666c76", em_flag, pr_barrel),      # 4 races
    ("a86a3a", W_, "4a2e1c", "4c7a2e", cap_gable, P, "8a5a30", em_banana, pr_bush),     # 5 pets
    ("8c2a34", "wool", "2a1c30", "8a5a2a", cap_awning, P, "8c2a34", em_star, pr_lamp),  # 6 emotes
    ("6a707c", S_, "2e323e", "3a4a2e", cap_arch, Q, "55585f", em_ghost, pr_rock),       # 7 ghosts
    ("b8955a", S_, "4e3420", "6b5030", cap_beam, P, "6b4a2a", em_aim, pr_crate),        # 8 nemesis
    ("8a5a30", W_, "34363c", "55565e", cap_beam, Q, "9aa0ac", em_page, pr_crate),       # 9 fight report
    ("2f7a52", "wool", "173e2c", "6b4420", cap_beam, P, "6b4420", em_coin, pr_coins),   # 10 bets
    ("6b4420", W_, "1f5a3a", "4a2c14", cap_arch, P, "8a5a2a", em_wheel, pr_coins),      # 11 roulette
    ("7a5a34", W_, "4a3420", "b08a52", cap_gable, P, "5a3a22", em_page, pr_barrel),     # 12 bounties
    ("c8402e", "wool", "3a2440", "b08a52", cap_awning, P, "e8e0d0", em_pennant, pr_crate),  # 13 events
    ("787c86", B_, "4e525c", "4c7a2e", cap_crenels, P, "787c86", em_shield, pr_rock),   # 14 clans
    ("c8a86a", S_, "34284a", "6b4420", cap_roller, P, "8c2a34", em_crown, pr_lamp),     # 15 titles
    ("c8402e", "wool", "2e3242", "6b6b70", cap_beam, Q, "c8ced8", em_calendar, pr_crate),  # 16 weekly
    ("c8c4b4", S_, "383838", "55565e", cap_roller, P, "8a867a", em_page, pr_lamp),      # 17 recap
    ("a83a32", "wool", "4a3420", "b08a52", cap_awning, P, "8a6436", em_bag, pr_barrel),  # 18 peddler
    ("d8d4c8", S_, "30323a", "55565e", cap_beam, P, "9a968a", em_coin, pr_coins),       # 19 purchases
    ("8a6436", W_, "243c50", "1f5f86", cap_beam, R, "d8c8a0", em_fish, pr_barrel),      # 20 fisherman
    ("3a7a4a", M_, "22372c", "55565e", cap_beam, Q, "4a9a5a", em_lure, pr_crate),       # 21 shop
    ("c8aa6a", S_, "4a4028", "6b5030", cap_roller, R, "a8884a", em_compass, pr_rock),   # 22 quests
    ("6b2a24", "wool", "2c3448", "6b4420", cap_arch, P, "d8d0b8", em_book, pr_lamp),    # 23 pond book
    ("6b4420", W_, "2e2a30", "55565e", cap_beam, Q, "80868f", em_swords, pr_weight),    # 24 kits
    ("8a6436", W_, "3a3a2c", "4c7a2e", cap_beam, P, "8a6436", em_target, pr_bale),      # 25 practice
    ("8a8e98", M_, "2e3a5a", "4a4f5e", cap_arch, Q, "8a8e98", em_blue_shield, pr_weight),  # 26 shields
    ("6a625a", S_, "2e3440", "4c7a2e", cap_peak, P, "8a6436", em_mountain, pr_rock),    # 27 parkour
    ("6b4a2a", W_, "3a5a86", "5a5048", cap_beam, R, "c8a86a", em_bricks, pr_crate),     # 28 bridging
    ("5a2a7a", M_, "14162a", "7a3a9a", cap_arch, Q, "7a3a9a", em_pad, pr_lamp),         # 29 minigames
    ("c8a030", M_, "3c3a34", "8a7050", cap_beam, Q, "c8a030", em_cone, pr_crate),       # 30 build battle
    ("a8d0e8", B_, "2a4a66", "e8f4fc", cap_arch, P, "a8d0e8", em_snow, pr_rock),        # 31 spleef
    ("8a6436", W_, "3c3020", "4c7a2e", cap_beam, Q, "55565e", em_chest, pr_bush),       # 32 survival games
    ("3a2a5a", B_, "201a30", "4a3a6a", cap_crenels, P, "5a3a8a", em_gem, pr_rock),      # 33 pillars
    ("8a6436", W_, "2a3050", "4c7a2e", cap_beam, P, "6b4a2a", em_star, pr_bush),        # 34 anything else
]


def draw_scene(a, part, scene):
    frame, grain, board, floor, cap, post, post_colour, emblem, prop = scene
    start = 18 if part == "top" else -PAD
    end = RIM_Y + 8 if part == "bottom" else a.high + PAD
    for x in (14, 374):
        a_end = a.high
        if part == "bottom":
            post(Clip(a, FLOOR), x, post_colour)
        elif part == "top":
            post(Clip(a, a_end, 30), x, post_colour)
        else:
            post(a, x, post_colour)
    a.rect(LEFT, start, RIGHT, end, frame, grain)
    a.rect(LEFT + RIM, start + RIM if part == "top" else start, RIGHT - RIM,
           RIM_Y if part == "bottom" else end, board, "wool", bevel=False)
    if part == "top":
        cap(a, frame, grain)
        for x in (13, 353):
            emblem(a, x, 26)
    if part == "bottom":
        a.rect(0, FLOOR, 400, FLOOR + 8, floor, "stone")
        for x in (64, 322):
            a.rect(x, RIM_Y + 6, x + 14, FLOOR, frame, grain)
        prop(a, 6)
        prop(a, 362)


class Clip:
    """A post that stops short: draws into an Art between two heights."""

    def __init__(self, art, end, start=-PAD):
        self.art, self.high, self.start = art, end - PAD, start

    def rect(self, x0, y0, x1, y1, *rest, **kw):
        y0, y1 = max(y0, self.start), min(y1, self.high + PAD)
        if y1 > y0:
            self.art.rect(x0, y0, x1, y1, *rest, **kw)

    def line(self, points, *rest):
        if all(self.start <= y <= self.high for _, y in points):
            self.art.line(points, *rest)


def pieces(index):
    """The crown, side and base of one scene as finished images."""
    out = []
    for name, high in zip(("top", "mid", "bottom"), (CROWN, TALL, BASE)):
        art = Art(high, f"{index}{name}")
        draw_scene(art, name, SCENES[index])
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
