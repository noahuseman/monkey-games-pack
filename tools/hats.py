"""The crate hats: thirty six chunky 3D pieces, nine to a crate.

Coordinates are head pixels. The head is the cube from 4 to 12 on every axis,
its face looks towards -z, and a model unit worn on the head is exactly one
skin pixel (the head transform below sees to that). Every face gets its own
patch of the hat's texture at one texel per pixel.

build(files) adds the models to the pack. Run the file with an output path to
render a preview sheet instead.
"""
import colorsys, io, json, math, random, sys
from PIL import Image, ImageDraw

SHEET = 128
FACES = ("north", "south", "west", "east", "up", "down")


# ------------------------------------------------------------ materials
# A material is paint(face, u, v, width, height, rng) -> colour. Each one works
# from a handful of shades the way the game's own textures do: shadows run
# cooler, highlights warmer, and pixels come in small clusters, not static.

def rgb(colour):
    return tuple(bytes.fromhex(colour))


def tint(colour, k):
    return tuple(max(0, min(255, round(v * k))) for v in colour)


def ramp(colour):
    """Five shades around a colour, darkest first."""
    h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in rgb(colour)))
    out = []
    for k in (-2, -1, 0, 1, 2):
        aim = .66 if k < 0 else .13                     # toward blue, or toward yellow
        turn = ((aim - h + .5) % 1 - .5) * abs(k) * .035
        sat = min(1, max(0, s - k * .05 if s > .08 else s))
        out.append(tuple(round(c * 255) for c in
                         colorsys.hsv_to_rgb((h + turn) % 1, sat, min(1, max(0, v * (1 + k * .11))))))
    return out


def material(colour, pick, edge=True):
    """pick(u, v, w, h, face, state, rng) names a shade from -2 to 2."""
    shades = ramp(colour)

    def paint(face, u, v, w, h, rng):
        state = paint.state.setdefault((id(rng), face, w, h), {})
        if u == 0 and v == 0:
            state.clear()
        k = pick(u, v, w, h, face, state, rng)
        if edge and face not in ("up", "down") and h >= 3 and v == h - 1:
            k -= 1                                      # sits in its own shadow
        return shades[max(0, min(4, k + 2))]
    paint.state = {}
    return paint


def runs(choices, keep):
    def pick(u, v, w, h, face, state, rng):
        if u == 0 or "k" not in state or rng.random() > keep:
            state["k"] = rng.choice(choices)
        return state["k"]
    return pick


def skin(colour):
    """Wool and cloth: soft blotches."""
    return material(colour, runs((-1, 0, 0, 0, 1), .45))


def stone(colour):
    return material(colour, runs((-2, -1, 0, 0, 0, 1), .55))


def fur(colour):
    def pick(u, v, w, h, face, state, rng):
        if v == 0 or (u, "k") not in state or rng.random() > .5:
            state[u, "k"] = rng.choice((-1, 0, 0, 0, 1))
        return state[u, "k"]
    return material(colour, pick)


def bark(colour):
    def pick(u, v, w, h, face, state, rng):
        if v == 0 or u not in state:
            state[u] = (-1, 0, 1, 0, -2, 0)[(u + w) % 6]
        return state[u] + (1 if rng.random() < .12 else 0)
    return material(colour, pick)


def scales(colour):
    def pick(u, v, w, h, face, state, rng):
        if v % 2:
            return -1 if (u + v // 2) % 2 else 0
        return 1 if (u + v // 2) % 2 == 0 and rng.random() < .6 else 0
    return material(colour, pick)


def metal(colour):
    """Lit along the top and left, dark along the bottom and right, with a glint."""
    def pick(u, v, w, h, face, state, rng):
        if w >= 3 and h >= 3:
            if u == 0 or v == 0:
                return 1
            if u == w - 1 or v == h - 1:
                return -1
        return 2 if (u + v) % 5 == 1 else 0
    return material(colour, pick, False)


def leaves(colour):
    return material(colour, lambda u, v, w, h, face, state, rng: rng.choice((-2, -1, -1, 0, 0, 1, 1, 2)), False)


def flat(colour):
    """Eyes and mouths: one clean colour."""
    base = rgb(colour)
    return lambda face, u, v, w, h, rng: base


def rings(a, b):
    """The cut top of a log."""
    light, dark = ramp(a), ramp(b)

    def paint(face, u, v, w, h, rng):
        ring = min(u, v, w - 1 - u, h - 1 - v)
        return (dark if ring % 2 == 0 else light)[2 + rng.choice((0, 0, 0, -1, 1))]
    return paint


def bands(a, b, period=2, across=False):
    first, second = skin(a), skin(b)

    def paint(face, u, v, w, h, rng):
        n = u if across or face in ("up", "down") else v
        return (first if (n // period) % 2 == 0 else second)(face, u, v, w, h, rng)
    return paint


def spots(colour, dot, chance=.14):
    base, mark = skin(colour), flat(dot)

    def paint(face, u, v, w, h, rng):
        under = base(face, u, v, w, h, rng)
        return mark(face, u, v, w, h, rng) if rng.random() < chance else under
    return paint


def fade(top, bottom):
    """A run from one colour to another in four hard steps, dithered between."""
    a, b = rgb(top), rgb(bottom)
    steps = [tuple(round(x + (y - x) * i / 3) for x, y in zip(a, b)) for i in range(4)]

    def paint(face, u, v, w, h, rng):
        t = v / max(1, h - 1) if face not in ("up", "down") else (0 if face == "up" else 1)
        n = t * 3 + (.25 if (u + v) % 2 else -.25)
        return tint(steps[max(0, min(3, round(n)))], rng.choice((1, 1, 1, .94, 1.05)))
    return paint


# ------------------------------------------------------------ shapes

def snap(v):
    return math.floor(v + .5 - 1e-6)


class Hat:
    def __init__(self):
        self.boxes = []

    def box(self, x0, y0, z0, x1, y1, z1, mat, rot=None):
        low = [snap(v) for v in (x0, y0, z0)]
        high = [low[i] + max(1, snap(b - a)) for i, (a, b) in enumerate(((x0, x1), (y0, y1), (z0, z1)))]
        self.boxes.append((tuple(low), tuple(high), mat, rot))

    def both(self, x0, y0, z0, x1, y1, z1, mat, rot=None):
        """A box and its mirror image on the other side of the head."""
        self.box(x0, y0, z0, x1, y1, z1, mat, rot)
        (x0, y0, z0), (x1, y1, z1) = self.boxes[-1][:2]
        other = None
        if rot:
            axis, angle, origin = rot
            other = (axis, angle if axis == "x" else -angle, (16 - origin[0], origin[1], origin[2]))
        self.box(16 - x1, y0, z0, 16 - x0, y1, z1, mat, other)

    def shell(self, mat, bottom=6, top=13.5, brow=10.5):
        """A hood: crown, sides and back, with the face left open."""
        self.box(3, 12, 3, 13, top, 13, mat)
        self.both(3, bottom, 4, 4, 12, 13, mat)
        self.box(4, bottom, 12, 12, 12, 13, mat)
        self.box(3, brow, 3, 13, 12, 4, mat)


HATS = {}


def hat(slug):
    def add(draw):
        h = Hat()
        draw(h)
        HATS[slug] = h
        return draw
    return add


# ---------------------------------------------------------------- Fire

@hat("drake")
def drake(h):
    scale, horn, tip = scales("9c2428"), stone("3a3034"), stone("ead8ae")
    h.shell(scale, 7, 14, 10.5)
    h.box(4, 10, 1, 12, 12.5, 3, scale)                      # snout over the brow
    h.both(5, 12.5, 1.2, 6, 13.5, 2.2, horn)                 # nostrils
    h.both(4.5, 11, .8, 6.5, 12, 1.1, flat("ffb938"))  # eyes
    h.both(4.5, 9, 1.2, 5.5, 10, 2.2, tip)                   # fangs
    h.both(1.5, 12, 8, 4, 14.5, 10.5, horn)
    h.both(.5, 14, 9.5, 2.5, 17, 11.5, horn)
    h.both(1, 16.5, 11, 2, 19, 12.5, tip)
    for i, z in enumerate((5, 7.5, 10)):
        h.box(7, 14, z, 9, 16 - i * .4, z + 1.5, skin("fa5728"))


@hat("phoenix")
def phoenix(h):
    body, gold = fade("ffb938", "c8321e"), metal("ffd24a")
    h.shell(body, 8, 14, 11)
    h.box(5.5, 12, 1, 10.5, 14, 3, body)
    h.box(6.5, 11, -1, 9.5, 12.5, 1, gold)                   # beak
    h.box(7, 9.8, -1, 9, 11, 0, gold)
    h.both(4.8, 12.6, .8, 6, 13.8, 1.1, flat("1c1416"))
    for i, (z, y) in enumerate(((3.5, 17.5), (6, 19), (8.5, 18))):
        h.box(7, 14, z, 9, y, z + 1.8, fade("fff6a4", "fa5728"))
    for i in range(4):                                       # wings sweeping back
        h.both(1 - i * .9, 9.5 + i * 1.3, 6 + i * 1.6, 3 - i * .9, 11.5 + i * 1.3, 13 + i * 1.2,
               fade("ffb938", "98242a"))
    h.box(6, 6, 13, 10, 8.5, 18, fade("fa5728", "98242a"))


@hat("magma")
def magma(h):
    rock, lava = stone("4a2622"), fade("ffe27a", "f0701e")
    h.box(2.5, 11.5, 2.5, 13.5, 19, 13.5, rock)
    h.both(2.5, 5, 4, 4, 11.5, 13.5, rock)
    h.box(4, 5, 12, 12, 11.5, 13.5, rock)
    h.both(4, 14, 2.2, 6.5, 16, 2.6, lava)
    h.box(5, 12.2, 2.2, 11, 13, 2.6, lava)
    for x, y in ((3, 17), (7, 18), (11.5, 16.5)):
        h.box(x, y, 2.3, x + 1.5, y + .8, 2.6, lava)
    h.box(4, 19, 5, 7, 19.4, 8, lava)
    h.box(9, 19, 9, 11, 19.4, 12, lava)


@hat("blaze")
def blaze(h):
    gold, core = fade("ffe27a", "e08a1a"), flat("fff6c0")
    h.box(3, 11.5, 3, 13, 13, 13, metal("d8821c"))
    h.box(3.5, 13, 3.5, 12.5, 14, 12.5, core)
    for x, z, y in ((0, 0, 9), (14, 0, 11), (0, 14, 11), (14, 14, 9), (7, -1.5, 14), (7, 15.5, 14)):
        h.box(x, y, z, x + 2, y + 8, z + 2, gold)
    for x, z in ((4, 4), (10.5, 4), (4, 10.5), (10.5, 10.5)):
        h.box(x, 16, z, x + 1.5, 18.5, z + 1.5, core)


@hat("campfire")
def campfire(h):
    log, rock = bark("6b4424"), stone("85858a")
    h.box(3, 11.5, 3, 13, 13, 13, skin("3a3230"))
    for x in (3, 6, 9, 11.5):
        h.box(x, 12.5, 2.5, x + 1.5, 14, 4, rock)
        h.box(x, 12.5, 12, x + 1.5, 14, 13.5, rock)
    h.box(2.5, 13, 6, 13.5, 15, 8, log, ("y", 22.5, (8, 14, 7)))
    h.box(2.5, 13, 8.5, 13.5, 15, 10.5, log, ("y", -22.5, (8, 14, 9.5)))
    h.box(6, 14.5, 6, 10, 18, 10, fade("ffb938", "e8461e"))
    h.box(7, 17, 7, 9, 21, 9, fade("fff6a4", "fa8a28"))
    h.box(4.5, 14.5, 9, 6.5, 17, 11, fade("ffd24a", "e8461e"))
    h.box(9.5, 14.5, 4.5, 11.5, 16.5, 6.5, fade("ffd24a", "e8461e"))


@hat("furnace")
def furnace(h):
    rock, dark = stone("8a8a90"), flat("2a2a30")
    h.box(3, 11.5, 3, 13, 19, 13, rock)
    h.both(3, 6, 4, 4, 11.5, 13, rock)
    h.box(4, 6, 12, 12, 11.5, 13, rock)
    h.box(4.5, 12.5, 2.7, 11.5, 15.5, 3, dark)
    h.box(5.5, 12.5, 2.4, 10.5, 14, 2.8, fade("fff6a4", "f0701e"))
    h.box(4.5, 16.5, 2.7, 11.5, 17.5, 3, dark)
    h.box(8.5, 19, 9, 11.5, 22, 12, stone("66666e"))
    h.box(9, 22, 9.5, 11, 22.4, 11.5, dark)
    h.box(9, 23.5, 9.5, 11, 25.5, 11.5, skin("c9c9cf"))


# ---------------------------------------------------------------- Glacier

@hat("fox")
def fox(h):
    fur_, white, pink, black = fur("dfeaf5"), fur("fbfdff"), skin("f4a8b8"), flat("20242e")
    h.shell(fur_, 6, 14, 10.5)
    h.box(5, 10, 1, 11, 12.5, 3, white)
    h.box(7, 12, .6, 9, 13.2, 1, black)
    h.both(4.2, 12.6, 2.6, 5.8, 13.8, 3, black)
    h.both(2.5, 13, 5, 6, 17, 7, fur_)
    h.both(3.3, 13.5, 4.7, 5.2, 16, 5, pink)
    h.both(2.8, 17, 5, 5, 19, 7, fur_)
    h.both(3, 19, 5.2, 4.2, 20.5, 6.8, skin("6f9fd8"))
    h.both(2, 5, 4, 3, 9, 8, white)                          # cheek tufts


@hat("aurora")
def aurora(h):
    h.box(3.5, 11, 3.5, 12.5, 12.5, 4.5, skin("2859a9"))
    h.box(3.5, 11, 11.5, 12.5, 12.5, 12.5, skin("2859a9"))
    h.both(3.5, 11, 4.5, 4.5, 12.5, 11.5, skin("2859a9"))
    ice = fade("f2ffff", "37b5eb")
    h.box(7, 12.5, 3.2, 9, 17.5, 4.2, ice)
    h.both(4.8, 12.5, 3.3, 6.2, 15.5, 4.3, ice)
    h.box(7, 11.2, 2.9, 9, 13, 3.4, skin("90f5ff"))
    ribbon = [("54f0b0", 0), ("4be0e8", 1.2), ("7ab8ff", 2), ("b08cff", 1.2), ("e884ff", 0)]
    for i, (colour, lift) in enumerate(ribbon):              # the lights overhead
        x = 1 + i * 2.8
        h.box(x, 18.5 + lift, 7, x + 2.8, 20.5 + lift, 8, skin(colour))


@hat("penguin")
def penguin(h):
    black, white, orange = fur("232c42"), fur("f4f7fb"), skin("ffa326")
    h.shell(black, 5, 15, 11)
    h.box(4, 11, 2.6, 12, 14, 3, white)
    h.both(5, 12, 2.3, 6.5, 13.5, 2.7, flat("11141c"))
    h.box(6, 10.3, .5, 10, 11.6, 3, orange)
    h.both(1.8, 5, 6, 3, 10, 10, black, ("z", -22.5, (3, 10, 8)))
    h.both(3.5, 4, 3.2, 4.5, 6, 4.2, skin("e8485c"))         # scarf ends
    h.box(3, 4, 12.8, 13, 6, 14, skin("e8485c"))


@hat("yeti")
def yeti(h):
    coat, face, horn = fur("e9eef6"), skin("7fa8d0"), bands("cfc2a4", "a8987c", 1)
    h.box(2, 11.5, 2, 14, 17, 14, coat)
    h.both(2, 3.5, 3, 4, 11.5, 14, coat)
    h.box(4, 3.5, 12, 12, 11.5, 14, coat)
    h.box(4, 12, 1.6, 12, 15, 2.2, face)
    h.both(5, 13, 1.3, 6.5, 14, 1.7, flat("17243a"))
    h.box(4.5, 11, 1.4, 11.5, 12, 2.2, face)
    h.both(5, 10, 1.6, 6, 11, 2.4, skin("ffffff"))
    h.both(0, 14, 6, 2, 16, 9, horn)
    h.both(-1.5, 15, 6.5, .5, 19, 8.5, horn)
    h.both(-.5, 18.5, 5, 1, 20, 7, horn)


@hat("icecrown")
def icecrown(h):
    band, ice = fade("6cd0e4", "3a6aa8"), fade("f4fdff", "4aa8e0")
    h.box(3, 11, 3, 13, 13.5, 4, band)
    h.box(3, 11, 12, 13, 13.5, 13, band)
    h.both(3, 11, 4, 4, 13.5, 12, band)
    for x, height in ((3, 4), (5.5, 2.5), (7, 7), (9, 2.5), (11, 4)):
        h.box(x, 13.5, 3, x + 2, 13.5 + height, 4.5, ice)
        h.box(x, 13.5, 11.5, x + 2, 13.5 + height * .7, 13, ice)
    h.both(3, 13.5, 7, 4.5, 18, 9, ice)
    h.box(7, 11.5, 2.5, 9, 13, 3, skin("ff5a8a"))


@hat("beanie")
def beanie(h):
    wool, fold = bands("c8324a", "f2f2f2", 2), bands("a0203a", "c8324a", 1, True)
    h.box(3, 10, 3, 13, 12.5, 13, fold)
    h.box(3.5, 12.5, 3.5, 12.5, 15.5, 12.5, wool)
    h.box(4.5, 15.5, 4.5, 11.5, 17, 11.5, wool)
    h.box(6, 17, 6, 10, 21, 10, skin("ffffff"))
    h.both(2.5, 4, 6.5, 3.5, 10, 9.5, wool)
    h.both(2.2, 2.5, 7, 3.8, 4, 9, skin("ffffff"))


# ---------------------------------------------------------------- Grove

@hat("ranger")
def ranger(h):
    felt, band = skin("3f6b33"), bark("6b4424")
    h.box(1, 11.5, 1, 15, 12.5, 15, felt)
    h.box(3.5, 12.5, 3.5, 12.5, 14, 12.5, band)
    h.box(4, 14, 4, 12, 17, 12, felt)
    h.box(5.5, 17, 4.5, 10.5, 18, 11.5, felt)
    h.box(7, 12.5, 3, 9, 14, 3.5, metal("e8c452"))
    for i in range(5):                                       # the plume
        h.box(12.5 + i * .5, 13 + i * 1.6, 6 + i * 1.4, 13.5 + i * .5, 15.5 + i * 1.6, 8.5 + i * 1.4,
              skin("e8485c" if i < 4 else "ffd24a"))


@hat("bramble")
def bramble(h):
    vine, leaf, thorn = bark("5a3d22"), leaves("4f8a2c"), skin("c9b07a")
    h.box(2.5, 11, 2.5, 13.5, 13, 4, vine)
    h.box(2.5, 11, 12, 13.5, 13, 13.5, vine)
    h.both(2.5, 11, 4, 4, 13, 12, vine)
    for x, z in ((3, 2), (6, 1.8), (10, 2), (2, 6), (2, 10), (13, 7), (13, 11), (5, 13), (9, 13.2)):
        h.box(x, 12, z, x + 2.5, 14.5, z + 1.5, leaf)
    for x, z in ((4.5, 2.5), (9, 2.5), (2.8, 8), (12.2, 5), (8, 12.5), (12, 12)):
        h.box(x, 13, z, x + 1, 16, z + 1, thorn)
    for x, z in ((7.5, 1.5), (1.8, 4), (13.2, 9)):
        h.box(x, 11.8, z, x + 1.3, 13.1, z + 1.3, skin("d83a5a"))


@hat("frog")
def frog(h):
    green, belly, white, black = skin("62b83c"), skin("cfe88a"), flat("f6faf0"), flat("14181c")
    h.shell(green, 7, 15, 11.5)
    h.box(3, 11, 2, 13, 12, 3, belly)
    h.box(4, 12, 2.6, 12, 12.6, 3, black)                    # the wide mouth
    h.both(3, 15, 3, 7, 19, 7, green)
    h.both(3.5, 15.5, 2.5, 6.5, 18.5, 3, white)
    h.both(4.3, 16.2, 2.2, 5.7, 17.8, 2.6, black)
    h.both(3.3, 13, 2.6, 4.8, 14, 3, skin("f49ab0"))
    h.box(6, 15, 8, 10, 15.6, 12, skin("4a9a2c"))


@hat("stag")
def stag(h):
    bone, hide, leaf = bark("b08254"), fur("7a4e2c"), leaves("7fae32")
    h.shell(hide, 9, 13.5, 11)
    h.both(1.5, 11, 6, 3, 14, 8, hide, ("z", 22.5, (3, 12, 7)))
    h.both(3.5, 13.5, 7, 5, 18, 8.5, bone)
    h.both(1, 17, 7, 5, 18.5, 8.5, bone)
    h.both(0, 18.5, 7, 1.5, 23, 8.5, bone)
    h.both(2.5, 18.5, 7, 4, 21, 8.5, bone)
    h.both(1, 17, 4, 2.5, 18.5, 7, bone)
    h.both(1, 18.5, 4, 2.5, 20.5, 5.5, bone)
    h.both(-.5, 22.5, 6.5, 2, 24, 9, leaf)
    h.box(6, 10.5, 2.5, 10, 12, 3.5, skin("e9d9b8"))


@hat("bee")
def bee(h):
    stripe, black, white = bands("ffc62a", "2a2420", 2), fur("2a2420"), flat("ffffff")
    h.box(2.5, 11.5, 2.5, 13.5, 18, 14, stripe)
    h.both(2.5, 7, 6, 4, 11.5, 14, stripe)
    h.box(4, 7, 12, 12, 11.5, 14, stripe)
    h.both(3.5, 13, 2.2, 6.5, 16, 2.6, black)
    h.both(4, 15, 1.9, 5, 16, 2.3, white)
    h.box(6, 12.2, 2.2, 10, 13, 2.6, black)
    h.both(5, 18, 3.5, 6, 21, 4.5, black)
    h.both(4.6, 21, 3.1, 6.4, 22.8, 4.9, black)
    h.both(-2, 16, 8, 3, 17, 13, skin("d8f4ff"), ("z", -22.5, (3, 16.5, 10)))
    h.box(7, 9, 14, 9, 11, 17, black)


@hat("stump")
def stump(h):
    wood, cut, leaf = bark("604028"), rings("c79a62", "94683c"), leaves("58a02c")
    h.box(3, 11.5, 3, 13, 17, 13, wood)
    h.box(3.8, 17, 3.8, 12.2, 17.4, 12.2, cut)
    h.both(1.5, 11.5, 6, 3, 13, 10, wood)
    h.box(6, 11.5, 13, 10, 13, 15, wood)
    h.box(8.2, 17.4, 8.2, 9.2, 20.5, 9.2, bark("6b4424"))
    h.box(6.5, 20, 7, 11, 22.5, 10.5, leaf)
    h.box(4, 17.4, 4.5, 6, 18.6, 6.5, skin("e2503c"))
    h.box(4.6, 17, 5.1, 5.4, 17.6, 5.9, skin("f2e6cf"))
    h.both(4.5, 12.5, 2.7, 6.5, 14, 3, flat("1d140c"))


# ---------------------------------------------------------------- Eclipse

@hat("diadem")
def diadem(h):
    band, gold, gem = skin("3a2470"), metal("f0c040"), metal("e070f8")
    h.box(3, 11, 3, 13, 12.8, 4, band)
    h.box(3, 11, 12, 13, 12.8, 13, band)
    h.both(3, 11, 4, 4, 12.8, 12, band)
    h.box(6.5, 12, 2.4, 9.5, 15.5, 3.2, gold)
    h.box(7.2, 12.7, 2, 8.8, 14.8, 2.5, gem)
    h.both(3.5, 12.8, 2.8, 5, 14.5, 3.8, gold)
    h.both(2, 13, 6, 3, 16, 10, gold)
    for x, y, z in ((7, 19, 7), (2, 17.5, 3), (12.5, 18, 4), (3, 18.5, 12), (12, 17, 12)):
        h.box(x, y, z, x + 2, y + 2, z + 2, gem, ("y", 45, (x + 1, y, z + 1)))


@hat("moonpriest")
def moonpriest(h):
    cloth, trim, moon = skin("2a1c4a"), skin("8a5ac8"), metal("fbe58a")
    h.shell(cloth, 4, 14, 11)
    h.box(3, 11, 2.6, 13, 12, 3, trim)
    h.both(3, 4, 3.6, 4, 11, 4, trim)
    h.box(4, 14, 7, 12, 15.5, 13, cloth)
    h.box(5, 15, 10, 11, 16.5, 14.5, cloth)
    h.box(2.5, 3, 12.5, 13.5, 6, 14.5, cloth)
    h.box(6.5, 17, 4, 9.5, 18.5, 5, moon)                    # crescent
    h.box(5, 18, 4, 7, 22, 5, moon)
    h.box(6.5, 21.5, 4, 9.5, 23, 5, moon)


@hat("stargazer")
def stargazer(h):
    cloth, gold = spots("1f2a6b", "ffe27a", .07), metal("e8b83a")
    h.box(1, 11, 1, 15, 12, 15, cloth)
    h.box(3.5, 12, 3.5, 12.5, 13.5, 12.5, gold)
    h.box(4, 13.5, 4, 12, 17, 12, cloth)
    h.box(5, 17, 5.5, 11, 20, 11.5, cloth)
    h.box(6, 20, 7.5, 10, 22.5, 11.5, cloth)
    h.box(7, 21.5, 10, 9.5, 23.5, 14, cloth)
    h.box(7.2, 19.5, 13, 9.2, 22, 15, skin("fff2b0"))
    h.box(7, 12, 3, 9, 13.5, 3.5, skin("fff2b0"))


@hat("nightwing")
def nightwing(h):
    hide, web, red = fur("2a2038"), scales("5a2a78"), flat("ff3a4a")
    h.shell(hide, 7, 14, 11)
    h.both(3, 14, 5, 5.5, 17, 6.5, hide)
    h.both(3, 17, 5, 4.2, 19, 6.5, hide)
    h.both(4.5, 12, 2.6, 6.2, 13, 3, red)
    h.both(-4, 14, 10, 3, 15.5, 11.5, hide)
    h.both(-8, 15.5, 10, -3, 17, 11.5, hide)
    h.both(-3.5, 9, 10.3, 3, 14, 11, web)
    h.both(-7.5, 11.5, 10.3, -3.5, 15.5, 11, web)
    h.both(-8, 9.5, 10, -7, 12, 11.5, hide)


@hat("blackhole")
def blackhole(h):
    void, ring, hot = skin("0c0812"), fade("f084ff", "7a3ac8"), skin("ffd24a")
    h.box(5.5, 17, 5.5, 10.5, 22, 10.5, void)
    for x0, z0, x1, z1 in ((2, 2, 14, 4), (2, 12, 14, 14), (2, 4, 4, 12), (12, 4, 14, 12)):
        h.box(x0, 19, z0, x1, 20, z1, ring)
    for x, y, z in ((-1, 19, 7), (15, 20, 8), (7, 18, -1), (8, 21, 15)):
        h.box(x, y, z, x + 2, y + 1.5, z + 2, hot)
    h.box(3.5, 11, 3.5, 12.5, 12.5, 12.5, skin("221642"))
    h.both(3, 5, 7, 4, 11, 9, skin("542473"))


@hat("jester")
def jester(h):
    a, b, bell = skin("7a2cb0"), skin("1f9a9a"), metal("f0c040")
    h.box(3, 10.5, 3, 13, 12.5, 13, bands("7a2cb0", "1f9a9a", 2, True))
    h.box(3.5, 12.5, 3.5, 8, 16, 12.5, a)
    h.box(8, 12.5, 3.5, 12.5, 16, 12.5, b)
    h.box(0, 14, 6, 4, 17.5, 10, a)
    h.box(-3, 12, 6.5, 0, 16, 9.5, a)
    h.box(-4, 9.5, 6.5, -1.5, 12, 9.5, bell)
    h.box(12, 14, 6, 16, 17.5, 10, b)
    h.box(16, 12, 6.5, 19, 16, 9.5, b)
    h.box(17.5, 9.5, 6.5, 20, 12, 9.5, bell)
    h.box(6, 16, 6, 10, 19, 10, a)
    h.box(6.8, 19, 8, 9.2, 22, 12, b)
    h.box(6.8, 19.5, 12, 9.2, 22, 14.5, bell)


# ---------------------------------------------------------------- the second wave
# Three more to a crate: rare, epic, legendary.

@hat("lantern")
def lantern(h):
    rind, rib, glow, stem = skin("e8821c"), skin("c4640e"), flat("ffe86a"), bark("5a6a22")
    h.box(3, 7, 3, 13, 17, 13, rind)
    for x in (4, 11):                                        # the pumpkin's ribs
        h.box(x, 7, 2, x + 1, 17, 14, rib)
    h.both(2, 8, 5, 3, 16, 11, rib)
    h.both(4, 13, 1, 7, 14, 2, glow)                         # carved eyes
    h.both(5, 14, 1, 6, 15, 2, glow)
    h.box(7, 11, 1, 9, 12, 2, glow)                          # nose
    h.box(4, 9, 1, 12, 10, 2, glow)                          # grin
    h.both(4, 10, 1, 5, 11, 2, glow)
    h.both(6, 8, 1, 7, 9, 2, glow)
    h.box(7, 17, 7, 9, 19, 9, stem)
    h.box(8, 19, 8, 11, 20, 9, stem)
    h.box(9, 17, 5, 13, 18, 7, leaves("5f8a2c"))


@hat("kabuto")
def kabuto(h):
    iron, lace, gold = metal("3c3038"), bands("b8242c", "7a141c", 1), metal("f0b830")
    h.box(3, 11, 3, 13, 15, 13, iron)
    h.box(4, 15, 4, 12, 16, 12, iron)
    h.box(7, 16, 7, 9, 17, 9, gold)
    for x in (5, 8, 10):                                     # riveted ridges
        h.box(x, 11, 2, x + 1, 16, 3, metal("584850"))
    for i, (y, out) in enumerate(((10, 0), (8, 1), (6, 2))):  # the laced neck guard
        h.box(3 - out, y, 13 + out - 1, 13 + out, y + 2, 14 + out, lace)
        h.both(2 - out, y, 6, 3 - out + 1, y + 2, 13, lace)
    h.both(0, 11, 3, 3, 14, 4, iron)                         # turned-back ears
    h.both(1, 12, 2, 2, 13, 3, gold)
    h.box(7, 12, 1, 9, 14, 2, gold)                          # the crest
    for i in range(5):
        h.both(6 - i, 14 + i, 2, 7 - i, 16 + i, 3, gold)


@hat("volcano")
def volcano(h):
    rock, deep, lava, smoke = stone("5a4440"), stone("3a2a28"), fade("ffe27a", "f05a14"), stone("9a9298")
    h.box(1, 11, 1, 15, 13, 15, deep)
    h.box(3, 13, 3, 13, 16, 13, rock)
    h.box(4, 16, 4, 12, 19, 12, rock)
    h.box(5, 19, 5, 11, 21, 6, deep)                         # crater rim
    h.box(5, 19, 10, 11, 21, 11, deep)
    h.both(5, 19, 6, 6, 21, 10, deep)
    h.box(6, 19, 6, 10, 20, 10, lava)
    h.box(7, 13, 2, 9, 20, 3, lava)                          # flows down the slopes
    h.box(8, 13, 1, 10, 15, 2, lava)
    h.box(3, 13, 2, 4, 15, 3, lava)
    h.box(13, 14, 8, 14, 19, 9, lava)
    h.box(2, 12, 7, 3, 17, 8, lava)
    h.box(6, 21, 7, 9, 23, 10, smoke)
    h.box(8, 23, 8, 12, 26, 12, smoke)
    h.box(5, 24, 6, 8, 26, 9, smoke)
    h.box(10, 26, 7, 13, 28, 10, smoke)


@hat("walrus")
def walrus(h):
    hide, muzzle, tusk, black = fur("8a6a58"), skin("b0907a"), skin("f6eed8"), flat("15100e")
    h.shell(hide, 7, 15, 11)
    h.box(3, 10, 1, 13, 13, 3, muzzle)
    h.both(4, 13, 2, 6, 15, 3, black)
    h.both(4, 14, 1, 5, 15, 2, flat("ffffff"))
    h.box(7, 12, 0, 9, 13, 1, black)                         # nose
    for x, y in ((4, 11), (6, 10), (5, 12)):
        h.both(x, y, 0, x + 1, y + 1, 1, flat("3a2a20"))     # whisker pits
    h.both(4, 4, 0, 6, 10, 2, tusk)
    h.both(4, 2, 0, 5, 4, 1, tusk)
    h.box(3, 15, 6, 13, 16, 11, hide)


@hat("viking")
def viking(h):
    iron, band, horn, ice = metal("9fb4c8"), metal("5a6e88"), bands("e8dcc0", "c4b48c", 1), fade("f4fdff", "4aa8e0")
    h.box(3, 11, 3, 13, 15, 13, iron)
    h.box(4, 15, 4, 12, 17, 12, iron)
    h.box(3, 11, 2, 13, 13, 3, band)
    h.box(7, 13, 2, 9, 18, 14, band)                         # ridge over the crown
    h.box(7, 8, 2, 9, 11, 3, band)                           # nose guard
    for x in (4, 11):
        h.box(x, 11, 1, x + 1, 13, 2, metal("e8c452"))
    h.both(1, 12, 6, 3, 15, 10, horn)
    h.both(-1, 13, 7, 1, 17, 10, horn)
    h.both(-2, 17, 7, 0, 21, 9, horn)
    h.both(-1, 21, 7, 0, 23, 8, ice)
    for x, z, d in ((3, 4, 3), (3, 8, 4), (4, 12, 3)):       # icicles from the rim
        h.both(x - 1, 11 - d, z, x, 11, z + 1, ice)


@hat("igloo")
def igloo(h):
    snow, seam, dark = stone("eaf4fc"), stone("a9c8e2"), flat("1c3450")
    h.box(1, 11, 1, 15, 14, 15, snow)
    h.box(2, 14, 2, 14, 17, 14, snow)
    h.box(4, 17, 4, 12, 19, 12, snow)
    h.box(6, 19, 6, 10, 20, 10, snow)
    for y, a, b in ((13, 1, 15), (16, 2, 14), (18, 4, 12)):  # block courses
        h.box(a, y, a, b, y + 1, a + 1, seam)
        h.box(a, y, b - 1, b, y + 1, b, seam)
        h.both(a, y, a + 1, a + 1, y + 1, b - 1, seam)
    h.box(5, 11, -2, 11, 16, 1, snow)                        # the porch
    h.box(6, 16, -2, 10, 17, 1, snow)
    h.box(6, 11, -3, 10, 14, -2, dark)
    h.box(7, 14, -3, 9, 15, -2, dark)
    h.box(12, 17, 8, 13, 23, 9, bark("6b4424"))              # a flag on top
    h.box(13, 20, 8, 18, 23, 9, bands("e8485c", "f4f7fb", 1))


@hat("toadstool")
def toadstool(h):
    cap, under, stem, dot = skin("cc2a2a"), bands("e8d8b8", "c8b490", 1, True), skin("e4d6b8"), skin("fbf6ea")
    h.shell(stem, 6, 13, 11)
    h.box(-1, 13, -1, 17, 15, 17, cap)
    h.box(0, 15, 0, 16, 18, 16, cap)
    h.box(2, 18, 2, 14, 20, 14, cap)
    h.box(5, 20, 5, 11, 21, 11, cap)
    h.box(0, 12, 0, 16, 13, 16, under)                       # gills
    for x, y, z in ((2, 15, -1), (9, 17, -1), (13, 14, -2)):
        h.box(x, y, z, x + 3, y + 2, z + 1, dot)
    for x, z in ((4, 4), (10, 9), (7, 3)):
        h.box(x, 20 if 2 <= z <= 4 else 21, z, x + 3, 22 if z > 4 else 21, z + 3, dot)
    h.both(-2, 14, 4, -1, 16, 7, dot)
    h.box(12, 17, 12, 15, 19, 15, dot)


@hat("nest")
def nest(h):
    twig, straw, egg, bird, wing = bark("7a5230"), bark("b08a48"), skin("cfeef2"), skin("3a86d8"), skin("2a62a8")
    h.box(1, 11, 1, 15, 13, 15, twig)
    h.box(1, 13, 1, 15, 15, 3, straw)
    h.box(1, 13, 13, 15, 15, 15, straw)
    h.both(1, 13, 3, 3, 15, 13, straw)
    for x, y, z, w in ((0, 14, 0, 6), (10, 13, 0, 6), (-1, 12, 9, 2), (14, 15, 5, 3)):
        h.box(x, y, z, x + w, y + 1, z + 1, twig)
    h.box(4, 13, 8, 6, 16, 10, egg)
    h.box(10, 13, 9, 12, 16, 11, egg)
    h.box(6, 13, 4, 10, 18, 9, bird)                         # the songbird
    h.box(6, 17, 3, 10, 21, 7, bird)
    h.box(7, 13, 3, 9, 16, 4, skin("f4a832"))                # breast
    h.both(5, 14, 5, 6, 17, 9, wing)
    h.both(6, 19, 2, 7, 20, 3, flat("14181c"))
    h.box(7, 18, 1, 9, 19, 3, skin("ffc43a"))
    h.box(7, 14, 9, 9, 15, 13, wing)
    h.box(7, 21, 5, 9, 22, 6, wing)
    h.box(2, 15, 2, 4, 16, 4, leaves("58a02c"))
    h.box(12, 15, 11, 14, 17, 13, skin("f49ab0"))


@hat("snail")
def snail(h):
    body, shell, whorl, rim = skin("cfd87a"), skin("b86a34"), skin("e8a860"), skin("7a3c20")
    h.shell(body, 9, 13, 11)
    h.box(4, 13, 0, 12, 15, 9, body)                         # the neck over the brow
    h.both(4, 15, 0, 6, 21, 2, body)                         # eye stalks
    h.both(3, 21, -1, 7, 24, 2, flat("fbfdf2"))
    h.both(4, 22, -2, 6, 23, -1, flat("14181c"))
    h.box(6, 13, -1, 10, 14, 0, flat("4a5a22"))              # smile
    h.box(5, 13, 6, 11, 25, 17, shell)                       # the coiled shell
    h.box(4, 15, 8, 12, 23, 15, whorl)
    h.box(3, 17, 10, 13, 21, 13, rim)
    h.box(2, 18, 11, 14, 20, 12, whorl)
    h.box(5, 25, 8, 11, 26, 15, rim)
    h.box(5, 15, 17, 11, 23, 18, rim)


@hat("witch")
def witch(h):
    cloth, band, gold, web = skin("2c1a48"), skin("7a3aa8"), metal("f0c040"), skin("9a62d0")
    h.box(-1, 11, -1, 17, 12, 17, cloth)
    h.box(3, 12, 3, 13, 14, 13, band)
    h.box(4, 14, 4, 12, 17, 12, cloth)
    h.box(5, 17, 5, 11, 20, 11, cloth)
    h.box(6, 20, 7, 10, 23, 11, cloth)
    h.box(7, 23, 9, 9, 25, 14, cloth)
    h.box(7, 21, 13, 9, 23, 16, cloth)                       # the bent tip
    h.box(6, 12, 2, 10, 15, 3, gold)                         # buckle
    h.box(7, 13, 1, 9, 14, 2, cloth)
    h.box(10, 15, 3, 11, 18, 4, web)                         # a patch and its stitches
    h.box(11, 16, 3, 12, 17, 4, web)
    h.both(2, 5, 5, 3, 11, 7, skin("d8701c"))                # hair
    h.both(2, 3, 8, 3, 11, 11, skin("c05a12"))
    h.box(3, 4, 13, 13, 11, 14, skin("d8701c"))


@hat("astronaut")
def astronaut(h):
    white, trim, glass, black = metal("e8edf4"), metal("8a96aa"), skin("5ad0f0"), flat("1a2230")
    h.box(2, 15, 2, 14, 18, 14, white)                       # the helmet dome
    h.box(3, 18, 3, 13, 19, 13, white)
    h.both(2, 3, 2, 3, 15, 14, white)
    h.box(3, 3, 13, 13, 15, 14, white)
    h.box(3, 13, 2, 13, 15, 3, trim)                         # visor frame
    h.box(3, 3, 2, 13, 5, 3, trim)
    h.both(3, 5, 2, 4, 13, 3, trim)
    h.box(5, 14, 1, 8, 15, 2, glass)                         # glint on the lifted visor
    h.box(4, 15, 1, 12, 17, 2, metal("e8b83a"))
    h.box(5, 16, 0, 7, 17, 1, flat("fff6c0"))
    h.both(0, 7, 6, 2, 11, 10, trim)
    h.both(-1, 8, 7, 0, 10, 9, black)
    h.box(12, 19, 9, 13, 23, 10, trim)
    h.box(11, 23, 8, 14, 25, 11, flat("ff4a5a"))
    h.box(3, 2, 3, 13, 3, 13, trim)


@hat("jackal")
def jackal(h):
    black, gold, lapis, eye = fur("24202c"), metal("f0b830"), metal("2a52b8"), flat("7af0ff")
    h.shell(black, 8, 15, 12)
    h.box(5, 10, -1, 11, 12, 3, black)                       # the long muzzle
    h.box(6, 12, 0, 10, 13, 3, black)
    h.box(7, 11, -2, 9, 12, -1, flat("0c0a10"))
    h.box(5, 9, 0, 11, 10, 3, gold)
    h.both(4, 13, 2, 6, 14, 3, eye)
    h.both(3, 14, 2, 7, 15, 3, gold)
    h.both(3, 15, 6, 6, 20, 9, black)                        # tall ears
    h.both(3, 20, 7, 5, 24, 9, black)
    h.both(4, 16, 5, 5, 21, 6, gold)
    for i in range(6):                                       # the striped headcloth
        mat = gold if i % 2 == 0 else lapis
        h.both(1, 11 - i * 2, 4, 3, 13 - i * 2, 9, mat)
        h.box(3, 11 - i * 2, 13, 13, 13 - i * 2, 14, mat)
    h.box(3, 14, 1, 13, 15, 3, lapis)
    h.box(7, 14, 0, 9, 17, 1, gold)
    h.box(7, 15, -1, 9, 16, 0, flat("e8485c"))


# ------------------------------------------------------------ building

def size_of(face, a, b):
    dx, dy, dz = (b[i] - a[i] for i in range(3))
    w, h = {"north": (dx, dy), "south": (dx, dy), "west": (dz, dy), "east": (dz, dy),
            "up": (dx, dz), "down": (dx, dz)}[face]
    return max(1, round(w)), max(1, round(h))


def layered(slug):
    """The boxes, with any face that shares a plane with an earlier one lifted
    a hair, so detail drawn later sits on top instead of flickering."""
    done = []
    for a, b, mat, rot in HATS[slug].boxes:
        a2, b2 = list(a), list(b)
        for axis in range(3):
            i, j = [k for k in range(3) if k != axis]
            for end, mine, sign in ((0, a2, -1), (1, b2, 1)):
                for other in done:
                    if other[3] == rot and abs(other[end][axis] - mine[axis]) < 1e-6 \
                            and min(b[i], other[1][i]) > max(a[i], other[0][i]) \
                            and min(b[j], other[1][j]) > max(a[j], other[0][j]):
                        mine[axis] += sign * .02
        done.append((a2, b2, mat, rot))
    return done


def texture(slug):
    """Paints the hat's sheet; returns it with each box's face rectangles."""
    im = Image.new("RGBA", (SHEET, SHEET), (0, 0, 0, 0))
    rng = random.Random(slug)
    px = im.load()
    x = y = shelf = 0
    placed = []
    for a, b, mat, _ in HATS[slug].boxes:
        rects = {}
        for face in FACES:
            w, h = size_of(face, a, b)
            if x + w > SHEET:
                x, y, shelf = 0, y + shelf, 0
            assert y + h <= SHEET, f"{slug} does not fit its sheet"
            for v in range(h):
                for u in range(w):
                    px[x + u, y + v] = mat(face, u, v, w, h, rng) + (255,)
            rects[face] = (x, y, w, h)
            x, shelf = x + w, max(shelf, h)
        placed.append(rects)
    return im, placed


def model(slug):
    im, placed = texture(slug)
    elements = []
    low, high = [99] * 3, [-99] * 3
    for (a, b, _, rot), rects in zip(layered(slug), placed):
        faces = {f: dict(uv=[x * 16 / SHEET, y * 16 / SHEET, (x + w) * 16 / SHEET, (y + h) * 16 / SHEET],
                         texture="#h") for f, (x, y, w, h) in rects.items()}
        element = {"from": list(a), "to": list(b), "faces": faces}
        if rot:
            element["rotation"] = dict(axis=rot[0], angle=rot[1], origin=list(rot[2]))
        assert all(-16 <= v <= 32 for v in a + b), (slug, a, b)
        elements.append(element)
        low = [min(p, q) for p, q in zip(low, a)]
        high = [max(p, q) for p, q in zip(high, b)]
    # In menus the hat is shrunk and centred on its own middle.
    fit = round(min(1.0, 11.5 / max(high[i] - low[i] for i in range(3))), 3)
    lift = round(-((low[1] + high[1]) / 2 - 8) * fit, 2)
    display = dict(
        head=dict(scale=[1.6, 1.6, 1.6]),
        gui=dict(rotation=[25, 145, 0], translation=[0, lift, 0], scale=[fit] * 3),
        fixed=dict(rotation=[0, 180, 0], translation=[0, lift, 0], scale=[fit] * 3),
        ground=dict(translation=[0, 3, 0], scale=[fit * .5] * 3),
        thirdperson_righthand=dict(rotation=[60, 45, 0], scale=[fit * .5] * 3),
        firstperson_righthand=dict(rotation=[0, 135, 0], scale=[fit * .5] * 3))
    skin_name = f"guild:item/hat3d/{slug}"
    return im, dict(textures=dict(h=skin_name, particle=skin_name), elements=elements, display=display)


def build(files):
    for slug in HATS:
        im, data = model(slug)
        out = io.BytesIO()
        im.save(out, "PNG", optimize=True)
        files[f"assets/guild/textures/item/hat3d/{slug}.png"] = out.getvalue()
        files[f"assets/guild/models/item/hat3d/{slug}.json"] = json.dumps(data, separators=(",", ":")).encode()
        files[f"assets/guild/items/hat3d/{slug}.json"] = json.dumps(
            dict(model=dict(type="minecraft:model", model=f"guild:item/hat3d/{slug}"))).encode()


# ------------------------------------------------------------ preview

def turn(p, axis, angle, origin):
    s, c = math.sin(math.radians(angle)), math.cos(math.radians(angle))
    x, y, z = (p[i] - origin[i] for i in range(3))
    if axis == "x":
        y, z = y * c - z * s, y * s + z * c
    elif axis == "y":
        x, z = x * c + z * s, -x * s + z * c
    else:
        x, y = x * c - y * s, x * s + y * c
    return (x + origin[0], y + origin[1], z + origin[2])


def corners(face, a, b):
    """Top left, top right and bottom left of a face, seen from outside."""
    x0, y0, z0 = a
    x1, y1, z1 = b
    return {"north": ((x1, y1, z0), (x0, y1, z0), (x1, y0, z0)),
            "south": ((x0, y1, z1), (x1, y1, z1), (x0, y0, z1)),
            "west": ((x0, y1, z0), (x0, y1, z1), (x0, y0, z0)),
            "east": ((x1, y1, z1), (x1, y1, z0), (x1, y0, z1)),
            "up": ((x0, y1, z0), (x1, y1, z0), (x0, y1, z1)),
            "down": ((x0, y0, z1), (x1, y0, z1), (x0, y0, z0))}[face]


def render(slug, yaw=35, pitch=-22, size=300, wearer=True):
    im, placed = texture(slug)
    px = im.load()

    def view(p):
        p = turn(p, "y", yaw, (8, 8, 8))
        return turn(p, "x", pitch, (8, 8, 8))

    head = skin("c69272")
    face_art = Hat()
    face_art.box(4, 4, 4, 12, 12, 12, head)
    face_art.both(5, 7.5, 3.9, 7, 8.5, 4, skin("2a2a3a"))
    quads = []
    light = {"up": 1.0, "north": .86, "south": .7, "east": .66, "west": .66, "down": .5}
    sources = [(box, None) for box in face_art.boxes if wearer] + list(zip(layered(slug), placed))
    rng = random.Random(1)
    for (a, b, mat, rot), rects in sources:
        for face in FACES:
            tl, tr, bl = corners(face, a, b)
            if rot:
                tl, tr, bl = (turn(p, rot[0], rot[1], rot[2]) for p in (tl, tr, bl))
            tl, tr, bl = view(tl), view(tr), view(bl)
            ax = [tr[i] - tl[i] for i in range(3)]
            ay = [bl[i] - tl[i] for i in range(3)]
            normal_z = ax[0] * ay[1] - ax[1] * ay[0]
            if normal_z <= 0:
                continue
            w, h = rects[face][2:] if rects else size_of(face, a, b)
            for v in range(h):
                for u in range(w):
                    pts = [[tl[i] + ax[i] * (u + du) / w + ay[i] * (v + dv) / h for i in range(3)]
                           for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1))]
                    colour = px[rects[face][0] + u, rects[face][1] + v][:3] if rects else mat(face, u, v, w, h, rng)
                    depth = sum(p[2] for p in pts) / 4
                    quads.append((depth, [(size / 2 - (p[0] - 8) * size / 34, size * .62 - (p[1] - 8) * size / 34)
                                          for p in pts], tint(colour, light[face])))
    out = Image.new("RGB", (size, size), (120, 150, 190))
    d = ImageDraw.Draw(out)
    for _, pts, colour in sorted(quads, key=lambda q: -q[0]):
        d.polygon(pts, fill=colour)
    return out


if __name__ == "__main__":
    names = list(HATS)
    sheet = Image.new("RGB", (6 * 300, (len(names) + 5) // 6 * 300), (0, 0, 0))
    d = ImageDraw.Draw(sheet)
    for i, slug in enumerate(names):
        x, y = i % 6 * 300, i // 6 * 300
        sheet.paste(render(slug, yaw=float(sys.argv[2]) if len(sys.argv) > 2 else 35), (x, y))
        d.text((x + 8, y + 8), slug, fill="white")
    sheet.save(sys.argv[1])
    print(len(names), "hats")
