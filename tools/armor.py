"""The eight crate armor trims, worn and as templates.

Each set has four tones, a surface pattern of its own and a hand drawn emblem.
The painter works face by face on the game's armour layout: a brow band and
crest on the helmet, a framed breastplate, a spine, layered pauldrons, a belt,
knee guards and boot caps. Run this to redraw everything under static/.
"""
import json
from pathlib import Path
from PIL import Image

STATIC = Path(__file__).resolve().parent / "static/assets/guild"
BASES = ["diamond", "netherite", "iron", "gold", "chainmail", "copper", "leather"]


def rgba(colour):
    return tuple(bytes.fromhex(colour)) + (255,)


# ------------------------------------------------------------ surface patterns
# pattern(u, v) -> tone inside a panel: 0 shadow, 1 base, 2 light, 3 glow

def scales(u, v):
    u += (v // 3) % 2 * 2
    return 0 if v % 3 == 2 and u % 4 in (1, 2) else 0 if u % 4 == 0 else 2 if v % 3 == 0 else 1


def chevrons(u, v):
    k = (v + abs(u % 8 - 3)) % 4
    return 2 if k == 0 else 0 if k == 2 else 1


def vine(u, v):
    stem = 1 + (0, 1, 2, 1)[v % 4]
    if u % 5 == stem:
        return 2
    return 3 if (u % 5, v % 4) in ((stem + 2, 1), (stem - 1, 3)) else 0


def cracks(u, v):
    if (u * 3 + v * 2) % 11 == 0 or (u - v) % 7 == 0 and v % 3:
        return 3 if (u + v) % 3 == 0 else 2
    return 0 if (u * 5 + v * 3) % 7 < 2 else 1


def facets(u, v):
    a, b = (u + v) % 6, (u - v) % 6
    return 3 if a == 0 and b == 0 else 2 if a == 0 else 0 if b == 0 else 1


def waves(u, v):
    k = (v + (0, 0, 1, 2, 2, 1)[u % 6]) % 4
    return 2 if k == 0 else 0 if k == 3 else 1


def embers(u, v):
    h = (u * 7 + v * 13) % 17
    return 3 if h == 0 else 2 if h in (5, 11) else 0 if v % 4 == 3 else 1


def frost(u, v):
    h = (u * 11 + v * 5) % 13
    return 3 if h == 0 else 2 if (u + v) % 4 == 0 and v % 2 == 0 else 1 if h > 3 else 0


def honey(u, v):
    u += (v // 3) % 2 * 2
    if v % 3 == 0:
        return 0 if u % 4 != 2 else 2
    return 0 if u % 4 == 0 else 2 if (u % 4, v % 3) == (1, 1) else 1


def feathers(u, v):
    k = (v + (2, 1, 0, 1)[u % 4]) % 3
    return 2 if k == 0 else 0 if u % 4 == 2 and k == 2 else 1


def stars(u, v):
    h = (u * 13 + v * 7) % 19
    return 3 if h == 0 else 2 if h == 9 else 0 if (u * 3 + v) % 5 == 0 else 1


def plates(u, v):
    if v % 4 == 3:
        return 0
    if v % 4 == 0:
        return 2
    return 3 if u % 4 == 1 and v % 4 == 1 else 1


def petals(u, v):
    c = (u % 5 - 2, v % 5 - 2)
    if c == (0, 0):
        return 3
    return 2 if abs(c[0]) + abs(c[1]) == 1 else 0 if abs(c[0]) == 2 and abs(c[1]) == 2 else 1


def moss(u, v):
    h = (u * 5 + v * 9 + u * v) % 9
    return (0, 0, 1, 1, 1, 1, 2, 2, 3)[h]


def rift(u, v):
    k = (u * 2 + v + (v // 3)) % 9
    return 3 if k == 0 else 2 if k in (1, 8) else 0 if k in (4, 5) else 1


def phases(u, v):
    c = (u % 4, v % 4)
    return 2 if c in ((1, 1), (1, 2), (2, 1)) else 3 if c == (2, 2) else 0 if c[0] == 3 else 1


# ------------------------------------------------------------ the sets
# Listed by saved index, two to a crate.

def S(name, tones, pattern, emblem):
    return dict(name=name, tones=tones.split(), pattern=pattern, emblem=emblem.split())


SETS = [
    S("grove", "1f3a1c 3f6b2c 74b340 d6f27a", vine, "....#+ ...#++ .#.#.. .##... ..##.. ...##."),
    S("eclipse", "1d1536 45307a 8f6ad0 fff0b0", phases, "..++.. .++..# ++..#+ ++...# .++... ..++.."),
    S("ember", "3a0f0c 8a2418 e0581c ffd24a", cracks, "...#+. ..##.. .+#... ..##+. ...#.. ..+..."),
    S("glacier", "163058 2f6aa8 6fc4e8 f2fdff", facets, "...... ..++.. .+##+. .#..#. #....# ######"),
    S("jade", "0f3a2c 1f7a58 46c48a d0ffe4", scales, "..++.. #.##.# #.##.# ##..## .####. ..##.."),
    S("eye", "2c1440 6a2f94 b06ae0 ffc8ff", waves, "..##.. .#++#. #+##+# #+##+# .#++#. ..##.."),
    S("cinder", "140c0e 342428 6a4a48 ff8a2a", embers, "...+.. ..++.. .++#+. ++##++ +####+ .####."),
    S("icebound", "33606c 6a9ea8 b8e4e8 ffffff", frost, "..++.. #.##.# .#++#. .#++#. #.##.# ..++.."),
]
for entry in SETS:
    entry["emblem"] = [row[:6] for row in entry["emblem"]][:6]


# ------------------------------------------------------------ painting

class Sheet:
    def __init__(self, design):
        self.d = design
        self.im = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
        self.tones = [rgba(c) for c in design["tones"]]

    def dot(self, x, y, tone):
        self.im.putpixel((x, y), self.tones[tone])

    def panel(self, face, x0, y0, x1, y1, frame=True):
        """A framed piece of the set's surface; corners are inclusive."""
        fx, fy = face
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                tone = self.d["pattern"](x, y)
                if frame and (x in (x0, x1) or y in (y0, y1)):
                    tone = 2 if y == y0 or x == x0 else 0
                self.dot(fx + x, fy + y, tone)

    def line(self, face, x0, y, x1, tone):
        for x in range(x0, x1 + 1):
            self.dot(face[0] + x, face[1] + y, tone)

    def column(self, face, x, y0, y1, tone):
        for y in range(y0, y1 + 1):
            self.dot(face[0] + x, face[1] + y, tone)

    def emblem(self, face, x, y, rows=6):
        for r, row in enumerate(self.d["emblem"][:rows]):
            for c, mark in enumerate(row):
                if mark != ".":
                    self.dot(face[0] + x + c, face[1] + y + r, 3 if mark == "+" else 2)

    def backing(self, face, x0, y0, x1, y1):
        """A dark field so an emblem reads against any surface."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                corner = x in (x0, x1) and y in (y0, y1)
                if not corner:
                    self.dot(face[0] + x, face[1] + y, 0)


HEAD_TOP, HEAD = (8, 0), {"right": (0, 8), "front": (8, 8), "left": (16, 8), "back": (24, 8)}
BODY = {"right": (16, 20), "front": (20, 20), "left": (28, 20), "back": (32, 20)}
ARM_TOP, ARM = (44, 16), {"outer": (40, 20), "front": (44, 20), "inner": (48, 20), "back": (52, 20)}
LEG = {"outer": (0, 20), "front": (4, 20), "inner": (8, 20), "back": (12, 20)}


def armour(design):
    """Helmet, breastplate, pauldrons and boots."""
    s = Sheet(design)
    # Helmet: a crest front to back, and a band that leaves the face open.
    s.panel(HEAD_TOP, 2, 0, 5, 7)
    s.column(HEAD_TOP, 3, 1, 6, 3)
    s.column(HEAD_TOP, 4, 1, 6, 2)
    for x in (0, 7):
        s.column(HEAD_TOP, x, 0, 7, 1)
    front = HEAD["front"]
    s.panel(front, 0, 0, 7, 2, False)
    s.line(front, 0, 0, 7, 2)
    s.line(front, 0, 2, 7, 0)
    for x in (3, 4):
        s.column(front, x, 0, 2, 3 if x == 3 else 2)
    s.dot(front[0] + 3, front[1] + 3, 0)
    s.dot(front[0] + 4, front[1] + 3, 0)
    for x, tone in ((0, 2), (7, 0)):                     # cheek guards
        s.column(front, x, 3, 6, tone)
    for side in ("right", "left"):
        face = HEAD[side]
        s.panel(face, 0, 0, 7, 2)
        s.panel(face, 2, 3, 5, 6)
        s.dot(face[0] + 3, face[1] + 4, 3)
        s.dot(face[0] + 4, face[1] + 5, 2)
    back = HEAD["back"]
    s.panel(back, 0, 0, 7, 6)
    s.backing(back, 2, 1, 5, 5)
    s.column(back, 3, 1, 5, 3)
    s.column(back, 4, 1, 5, 2)

    # Breastplate.
    front = BODY["front"]
    s.panel(front, 0, 0, 7, 9)
    for x in (2, 3, 4, 5):                               # open collar
        s.dot(front[0] + x, front[1], 0)
    s.backing(front, 0, 1, 7, 8)
    s.emblem(front, 1, 2)
    s.line(front, 0, 10, 7, 2)
    s.line(front, 0, 11, 7, 0)
    s.dot(front[0] + 3, front[1] + 10, 3)
    s.dot(front[0] + 4, front[1] + 10, 3)
    back = BODY["back"]
    s.panel(back, 0, 0, 7, 9)
    s.backing(back, 1, 1, 6, 8)
    s.emblem(back, 1, 2)
    for y in (8, 9):
        s.dot(back[0] + 3, back[1] + y, 3)
        s.dot(back[0] + 4, back[1] + y, 2)
    s.line(back, 0, 10, 7, 2)
    s.line(back, 0, 11, 7, 0)
    for side in ("right", "left"):
        face = BODY[side]
        s.panel(face, 0, 3, 3, 9)
        s.line(face, 0, 10, 3, 2)
        s.line(face, 0, 11, 3, 0)

    # Pauldrons: two stacked lames with a stud on the outside.
    s.panel(ARM_TOP, 0, 0, 3, 3)
    s.dot(ARM_TOP[0] + 1, ARM_TOP[1] + 1, 3)
    s.dot(ARM_TOP[0] + 2, ARM_TOP[1] + 2, 3)
    for side, face in ARM.items():
        s.panel(face, 0, 0, 3, 3, False)
        s.line(face, 0, 0, 3, 2)
        s.line(face, 0, 3, 3, 0)
        s.line(face, 0, 4, 3, 2)
        s.line(face, 0, 5, 3, 0)
        if side == "outer":
            for x, y, tone in ((1, 1, 3), (2, 1, 2), (1, 2, 2), (2, 2, 0)):
                s.dot(face[0] + x, face[1] + y, tone)

    # Boot caps.
    for side, face in LEG.items():
        s.line(face, 0, 8, 3, 2)
        s.panel(face, 0, 9, 3, 10, False)
        s.line(face, 0, 11, 3, 0)
        if side == "front":
            s.dot(face[0] + 1, face[1] + 9, 3)
            s.dot(face[0] + 2, face[1] + 9, 3)
    return s.im


def leggings(design):
    """Belt, side stripes and knee guards."""
    s = Sheet(design)
    for side, face in BODY.items():
        s.line(face, 0, 7, len_of(side), 2)
        s.panel(face, 0, 8, len_of(side), 10, False)
        s.line(face, 0, 11, len_of(side), 0)
    front = BODY["front"]
    for x, y, tone in ((3, 8, 2), (4, 8, 2), (2, 9, 2), (3, 9, 3), (4, 9, 3), (5, 9, 0), (3, 10, 0), (4, 10, 0)):
        s.dot(front[0] + x, front[1] + y, tone)
    outer = LEG["outer"]
    s.panel(outer, 0, 0, 3, 8)
    s.column(outer, 1, 1, 7, 3)
    s.column(outer, 2, 1, 7, 0)
    front = LEG["front"]
    s.panel(front, 0, 0, 3, 2)
    s.panel(front, 0, 4, 3, 7)
    for x, y, tone in ((1, 5, 3), (2, 5, 2), (1, 6, 2), (2, 6, 0)):
        s.dot(front[0] + x, front[1] + y, tone)
    back = LEG["back"]
    s.panel(back, 0, 0, 3, 2)
    s.line(back, 0, 5, 3, 2)
    s.line(back, 0, 6, 3, 0)
    return s.im


def len_of(side):
    return 7 if side in ("front", "back") else 3


def equipment(name, base):
    def layers(kind):
        out = [dict(texture="minecraft:" + base)]
        if base == "leather":
            out = [dict(texture="minecraft:leather", dyeable=dict(color_when_undyed=10511680)),
                   dict(texture="minecraft:leather_overlay")]
        return out + [dict(texture="guild:trim/" + name)]
    return dict(layers={kind: layers(kind) for kind in ("humanoid", "humanoid_leggings")})


def build():
    for design in SETS:
        name = design["name"]
        for folder, paint in (("humanoid", armour), ("humanoid_leggings", leggings)):
            out = STATIC / "textures/entity/equipment" / folder / "trim"
            out.mkdir(parents=True, exist_ok=True)
            paint(design).save(out / f"{name}.png")
        for base in BASES:
            (STATIC / "equipment/trim" / f"{name}_{base}.json").write_text(
                json.dumps(equipment(name, base), separators=(",", ":")))


# ------------------------------------------------------------ preview

def worn(design):
    """The set from the front and the back, drawn flat over plain steel."""
    a, legs = armour(design), leggings(design)
    out = Image.new("RGBA", (40, 34), (110, 140, 180, 255))
    steel = (176, 182, 190, 255)
    for ox, view in ((2, "front"), (22, "back")):
        body = Image.new("RGBA", (16, 32), steel)
        body.paste((198, 146, 114, 255), (4, 3, 12, 8)) if view == "front" else None
        for sheet in (legs, a):
            def part(x, y, w, h, at, flip=False):
                tile = sheet.crop((x, y, x + w, y + h))
                body.alpha_composite(tile.transpose(Image.FLIP_LEFT_RIGHT) if flip else tile, at)
            if sheet is a:
                part(*HEAD[view], 8, 8, (4, 0))
            part(*BODY[view], 8, 12, (4, 8))
            if sheet is a:
                part(*ARM[view], 4, 12, (0, 8))
                part(*ARM[view], 4, 12, (12, 8), True)
            part(*LEG[view], 4, 12, (4, 20))
            part(*LEG[view], 4, 12, (8, 20), True)
        out.alpha_composite(body, (ox, 1))
    return out.resize((240, 204), Image.NEAREST)


if __name__ == "__main__":
    import sys
    build()
    if len(sys.argv) > 1:
        sheet = Image.new("RGBA", (6 * 240, (len(SETS) + 5) // 6 * 204))
        for i, design in enumerate(SETS):
            sheet.paste(worn(design), (i % 6 * 240, i // 6 * 204))
        sheet.save(sys.argv[1])
    print("drew", len(SETS), "sets")
