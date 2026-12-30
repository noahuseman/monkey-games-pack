"""Builds the Hostile Takeover items as small 3D models and adds them to the pack.

Every item is a handful of boxes. Each face gets its own patch of the item's
texture, two pixels to a model unit: a material colour with grain, a lit top
and left edge and a shaded bottom and right one, plus any drawn detail.
Forward is -z (north), so a barrel points that way in the hand.
"""
import io, json, math, os, random, shutil, zipfile
from pathlib import Path
from PIL import Image, ImageDraw

archive = Path(__file__).resolve().parent.parent / "monkeygames-pack.zip"
TEXELS = 2

MATERIALS = {
    "steel": "565c6a", "dark": "2c2f38", "black": "17181e", "light": "8b93a5", "wood": "7a4f2a",
    "woodd": "55361c", "brass": "d0a52c", "lead": "8d8f98", "red": "c23a30", "white": "ece9e0",
    "cloth": "d8d3c4", "green": "4c9a4c", "greend": "2f6b35", "paper": "f1ebd2", "leather": "5a3822",
    "leatherd": "3b2416", "manila": "d8a84a", "manilad": "a87a28", "screen": "1f5c34", "plastic": "3b4050",
    "key": "c9ccd6", "blue": "3c78dc", "orange": "dc6e32", "flash": "ffd34a", "hot": "fff6c8",
    "ember": "ff8a1e",
}
FLAT = {"flash", "hot", "ember", "screen"}

FONT = {"A": [".#.", "#.#", "###", "#.#", "#.#"], "B": ["##.", "#.#", "##.", "#.#", "##."],
        "$": [".##", "##.", ".#.", ".##", "##."]}


def rgb(name):
    return tuple(bytes.fromhex(MATERIALS.get(name, name)))


def shade(colour, amount):
    return tuple(max(0, min(255, int(c + amount))) for c in colour) + (255,)


def box(x0, y0, z0, x1, y1, z1, material, decals=None, turn=None, glow=False):
    return dict(lo=(x0, y0, z0), hi=(x1, y1, z1), material=material, decals=decals or {}, turn=turn, glow=glow)


# ---- details drawn onto one face; (draw, width, height) in texture pixels ----

def stripes(colour, step=2, upright=False):
    def paint(d, w, h):
        for k in range(1, w if upright else h, step):
            d.line([(k, 1), (k, h - 2)] if upright else [(1, k), (w - 2, k)], fill=shade(rgb(colour), 0))
    return paint


def checker(colour):
    def paint(d, w, h):
        for y in range(1, h - 1):
            for x in range(1 + y % 2, w - 1, 2):
                d.point((x, y), fill=shade(rgb(colour), 0))
    return paint


def panel(colour, inset=1):
    def paint(d, w, h):
        i = min(inset, (min(w, h) - 1) // 2)
        d.rectangle([i, i, w - 1 - i, h - 1 - i], fill=shade(rgb(colour), 0))
    return paint


def glyph(letter, colour):
    def paint(d, w, h):
        x0, y0 = (w - 3) // 2, (h - 5) // 2
        for y, row in enumerate(FONT[letter]):
            for x, c in enumerate(row):
                if c == "#":
                    d.point((x0 + x, y0 + y), fill=shade(rgb(colour), 0))
    return paint


def cross(d, w, h):
    cx, cy, red = w // 2, h // 2, shade(rgb("red"), 0)
    d.rectangle([cx - 1, cy - 3, cx, cy + 2], fill=red)
    d.rectangle([cx - 3, cy - 1, cx + 2, cy], fill=red)


def screen(d, w, h):
    d.rectangle([0, 0, w - 1, h - 1], fill=(20, 24, 30, 255))
    d.rectangle([1, 1, w - 2, h - 2], fill=(31, 92, 52, 255))
    for k, length in zip(range(3, h - 2, 2), (w - 5, w - 7, w - 4, w - 8)):
        d.line([(2, k), (2 + max(1, length), k)], fill=(150, 240, 160, 255))


def both(*paints):
    def paint(d, w, h):
        for p in paints:
            p(d, w, h)
    return paint


def sides(paint):
    return {"east": paint, "west": paint}


# ---- the items ----

def pistol(mag=True):
    parts = [
        box(6.5, 9, 2, 9.5, 12, 14, "steel", {**sides(stripes("dark", 2, True)), "north": panel("black", 2)}),
        box(7, 12, 2.5, 9, 12.75, 3.5, "black"),
        box(6.75, 12, 12, 7.5, 12.75, 13.5, "black"),
        box(8.5, 12, 12, 9.25, 12.75, 13.5, "black"),
        box(6.75, 7.75, 3, 9.25, 9, 13.5, "dark"),
        box(7, 6, 8, 9, 6.75, 11, "dark"),
        box(7, 6.75, 8, 9, 7.75, 8.75, "dark"),
        box(7.5, 6.75, 9.5, 8.5, 7.75, 10.25, "brass"),
        box(6.75, 2, 10.5, 9.25, 7.75, 14, "wood", sides(checker("woodd")), turn=(-22.5, (8, 7.75, 12))),
        box(7, 7.75, 13.5, 9, 9.75, 14.5, "dark"),
    ]
    if mag:
        parts.append(box(6.9, 1.2, 10.4, 9.1, 2, 13.9, "black", turn=(-22.5, (8, 7.75, 12))))
    return parts


def rifle(mag=True):
    parts = [
        box(7.25, 9.5, -6, 8.75, 11, 2, "dark"),
        box(6.9, 9.15, -8, 9.1, 11.35, -6, "black", {"north": panel("dark", 2)}),
        box(6.5, 8, 0, 9.5, 11.5, 7, "wood", sides(stripes("woodd", 2))),
        box(7.25, 11.5, -5, 8.75, 12.5, 7, "black"),
        box(6.5, 7.5, 7, 9.5, 12, 17, "steel", {**sides(panel("dark", 1))}),
        box(9.5, 9.5, 10, 10.5, 10.5, 11.5, "light"),
        box(7, 12, 8, 9, 13, 14, "black", sides(stripes("steel", 2, True))),
        box(7.5, 12.5, -5.5, 8.5, 14.5, -4.5, "black"),
        box(6.75, 13, 13, 9.25, 14, 14, "black"),
        box(7, 3, 14, 9, 7.5, 16.5, "black", sides(checker("dark")), turn=(-22.5, (8, 7.5, 15))),
        box(7.25, 5.5, 11.5, 8.75, 6.25, 14, "dark"),
        box(7, 8, 17, 9, 11.5, 22, "wood", sides(stripes("woodd", 3))),
        box(6.75, 6, 21, 9.25, 11.5, 24, "wood", sides(stripes("woodd", 3))),
        box(6.75, 6, 24, 9.25, 11.5, 24.75, "black"),
    ]
    if mag:
        parts += [box(7, 4.5, 8, 9, 7.5, 11.5, "dark", sides(stripes("black", 2, True))),
                  box(7, 1.5, 7, 9, 4.5, 10.5, "dark", sides(stripes("black", 2, True))),
                  box(6.9, 0.5, 6.4, 9.1, 1.5, 10, "black")]
    return parts


def flash(z, y):
    """Fire at the muzzle: a hot core inside two crossed blades."""
    return [box(7, y - 1, z - 2, 9, y + 1, z, "hot", glow=True),
            box(7.6, y - 3.5, z - 4, 8.4, y + 3.5, z - 0.5, "flash", glow=True),
            box(4.5, y - 0.4, z - 4, 11.5, y + 0.4, z - 0.5, "flash", glow=True),
            box(7.4, y - 0.6, z - 7, 8.6, y + 0.6, z - 4, "ember", glow=True)]


def pistol_mag():
    return [box(6.5, 3, 6.5, 9.5, 12, 10.5, "dark", sides(stripes("black", 3))),
            box(6.25, 2, 6, 9.75, 3, 11, "black"),
            box(7, 12, 7, 9, 13.5, 9.5, "brass"),
            box(7.25, 12.25, 6, 8.75, 13.25, 7, "lead")]


def rifle_mag():
    parts = [box(6.5, 9, 7, 9.5, 13, 11, "dark", sides(stripes("black", 2, True))),
             box(6.5, 5.5, 6, 9.5, 9, 10, "dark", sides(stripes("black", 2, True))),
             box(6.5, 2.5, 4.5, 9.5, 5.5, 8.5, "dark", sides(stripes("black", 2, True))),
             box(6.25, 1.5, 3.75, 9.75, 2.5, 8.75, "black")]
    return parts + [box(7, 13, 7.5, 9, 14.5, 10, "brass"), box(7.25, 13.25, 6.25, 8.75, 14.25, 7.5, "lead")]


def phone():
    keys = [box(x, y, 9.5, x + 1.1, y + 0.8, 10, "key") for x in (5.75, 7.45, 9.15) for y in (2.5, 3.9, 5.3)]
    return [box(5, 1, 6.5, 11, 13, 9.5, "plastic", {"north": panel("dark", 2)}),
            box(5.75, 7.5, 9.5, 10.25, 12, 9.75, "screen", {"south": screen}),
            box(5.75, 1.3, 9.5, 7.5, 2.1, 10, "green"), box(8.5, 1.3, 9.5, 10.25, 2.1, 10, "red"),
            box(6.75, 6.4, 9.5, 9.25, 6.9, 9.8, "black"),
            box(9.25, 13, 7, 10.5, 16.5, 8.5, "black", sides(stripes("dark", 2))),
            box(5.75, 12.5, 9.5, 8, 13, 9.9, "black")] + keys


def cash():
    parts = []
    for n, (dx, dz) in enumerate(((0, 0), (0.4, -0.3), (-0.3, 0.2))):
        y = 5 + n * 1.6
        parts.append(box(3 + dx, y, 5 + dz, 13 + dx, y + 1.6, 11 + dz, "green",
                         {"up": both(panel("greend", 1), panel("green", 2), glyph("$", "paper")),
                          "south": stripes("paper", 2), "east": stripes("paper", 2), "west": stripes("paper", 2)}))
    parts.append(box(6.6, 4.9, 4.55, 9.4, 9.95, 11.45, "paper", {"up": glyph("$", "greend")}))
    return parts


def disk(letter, accent):
    label = both(panel("white", 1), glyph(letter, "black"))
    return [box(3.5, 2.5, 7, 12.5, 12, 8.5, "black", {"north": panel("dark", 2)}),
            box(5, 9, 8.5, 11, 12, 8.9, "light", {"south": panel("dark", 2)}),
            box(8.75, 9.5, 8.9, 10, 11.5, 9, "black"),
            box(4.25, 2.5, 8.5, 11.75, 8, 8.9, accent),
            box(5.25, 3, 8.9, 10.75, 7, 9.2, "white", {"south": label})]


def project():
    return [box(2.5, 2.5, 7, 13.5, 12, 7.75, "manilad"),
            box(2.5, 12, 7, 7, 13.25, 7.75, "manilad"),
            box(3.25, 3, 7.75, 12.75, 12.75, 8.25, "paper", {"south": stripes("lead", 2)}),
            box(2.5, 2.5, 8.25, 13.5, 10.5, 9, "manila", {"south": panel("manilad", 6)}),
            box(8.5, 3.5, 9, 12, 7, 9.5, "red", {"south": panel("white", 3)}),
            box(3.5, 8, 9, 8, 9.25, 9.2, "white", {"south": stripes("black", 2)})]


def briefcase():
    return [box(1.5, 3, 5.5, 14.5, 11, 10.5, "leather", {"south": panel("leatherd", 1), "north": panel("leatherd", 1)}),
            box(2.25, 3.75, 10.5, 13.75, 10.25, 10.75, "leather"),
            box(1.4, 7.4, 5.4, 14.6, 8, 10.85, "black"),
            box(3.25, 6.75, 10.75, 5, 8.75, 11.25, "brass"), box(11, 6.75, 10.75, 12.75, 8.75, 11.25, "brass"),
            box(6.5, 6.9, 10.75, 9.5, 8.5, 11.1, "lead", {"south": stripes("black", 2, True)}),
            box(5.25, 11, 7.25, 6.5, 13.25, 8.75, "black"), box(9.5, 11, 7.25, 10.75, 13.25, 8.75, "black"),
            box(5.25, 13.25, 7, 10.75, 14.25, 9, "leatherd"),
            *[box(x, y, 5.25, x + 1.5, y + 1.5, 10.95, "brass") for x in (1.25, 13.25) for y in (2.75, 9.75)]]


def bandage():
    return [box(4.5, 3, 5, 11.5, 11, 11, "white", {"south": both(stripes("cloth", 3), cross), "north": cross,
                                                   **sides(stripes("cloth", 2))}),
            box(5.5, 11, 5.5, 10.5, 12, 10.5, "cloth", {"up": panel("white", 2)}),
            box(5.5, 2, 5.5, 10.5, 3, 10.5, "cloth"),
            box(11.5, 3, 9.5, 14.5, 5, 10.5, "cloth", sides(stripes("white", 2)))]


def bullet():
    """A brass slug with its trail behind it; one model unit is a sixteenth of a block."""
    return [box(7.25, 7.25, -2, 8.75, 8.75, 1, "brass", glow=True),
            box(7.6, 7.6, -3, 8.4, 8.4, -2, "lead", glow=True),
            box(7.5, 7.5, 1, 8.5, 8.5, 8, "hot", glow=True),
            box(7.7, 7.7, 8, 8.3, 8.3, 18, "flash", glow=True),
            box(7.85, 7.85, 18, 8.15, 8.15, 30, "ember", glow=True)]


# ---- turning boxes into a model and its texture ----

def face_size(part, face):
    dx, dy, dz = (part["hi"][i] - part["lo"][i] for i in range(3))
    w, h = {"north": (dx, dy), "south": (dx, dy), "east": (dz, dy), "west": (dz, dy),
            "up": (dx, dz), "down": (dx, dz)}[face]
    return max(1, round(w * TEXELS)), max(1, round(h * TEXELS))


FACES = ("north", "south", "east", "west", "up", "down")


def patch(part, face, seed):
    w, h = face_size(part, face)
    base = rgb(part["material"])
    img = Image.new("RGBA", (w, h), shade(base, 0))
    if part["material"] not in FLAT:
        noise = random.Random(seed)
        for y in range(h):
            for x in range(w):
                edge = 30 if (y == 0 or x == 0) and w > 2 and h > 2 else \
                    -30 if (y == h - 1 or x == w - 1) and w > 2 and h > 2 else 0
                img.putpixel((x, y), shade(base, edge + noise.choice((-7, 0, 0, 7))))
    if face in part["decals"]:
        part["decals"][face](ImageDraw.Draw(img), w, h)
    return img


def texture(parts):
    """Shelf-pack every face's patch into one square image."""
    patches = [(i, f, patch(p, f, f"{i}{f}{p['material']}")) for i, p in enumerate(parts) for f in FACES]
    size = 32
    while True:
        x = y = row = 0
        places = {}
        for i, f, img in sorted(patches, key=lambda t: -t[2].height):
            if x + img.width > size:
                x, y, row = 0, y + row, 0
            if y + img.height > size or img.width > size:
                break
            places[i, f] = (x, y, img)
            x, row = x + img.width, max(row, img.height)
        else:
            sheet = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            for x, y, img in places.values():
                sheet.paste(img, (x, y))
            return sheet, places, size
        size *= 2


def turned(point, axis_angle):
    """Rotate a point about an x axis through an origin."""
    angle, origin = axis_angle
    a = math.radians(angle)
    x, y, z = (point[i] - origin[i] for i in range(3))
    y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    return (x + origin[0], y + origin[1], z + origin[2])


def corners(part, face):
    """A face's corners in the order texture top-left, top-right, bottom-right, bottom-left."""
    x0, y0, z0 = part["lo"]
    x1, y1, z1 = part["hi"]
    out = {"north": [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)],
           "south": [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)],
           "east": [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)],
           "west": [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)],
           "up": [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
           "down": [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)]}[face]
    return [turned(c, part["turn"]) for c in out] if part["turn"] else out


def rotate(p, angles):
    """The game's display rotation: about x, then y, then z, as one XYZ matrix."""
    x, y, z = p
    rx, ry, rz = (math.radians(a) for a in angles)
    x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
    x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
    y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
    return x, y, z


def fitted(parts, angles, span):
    """A display entry that turns the item and centres it at the size asked for."""
    points = [rotate(tuple(c[i] - 8 for i in range(3)), angles)
              for p in parts for f in FACES for c in corners(p, f)]
    lo = [min(p[i] for p in points) for i in range(3)]
    hi = [max(p[i] for p in points) for i in range(3)]
    scale = min(4, span / max(hi[0] - lo[0], hi[1] - lo[1]))
    return dict(rotation=list(angles), scale=[round(scale, 3)] * 3,
                translation=[round(-(lo[i] + hi[i]) / 2 * scale, 3) for i in range(3)])


def held(first, third, size=0.6, tilt=(0, 0, 0)):
    return {"firstperson_righthand": dict(rotation=list(tilt), translation=first, scale=[size] * 3),
            "thirdperson_righthand": dict(rotation=[90 + tilt[0], tilt[1], tilt[2]], translation=third,
                                          scale=[size] * 3)}


def model(name, parts, display, atlas=None):
    sheet, places, size = atlas or texture(parts)
    unit = 16 / size
    elements = []
    for i, p in enumerate(parts):
        faces = {}
        for f in FACES:
            x, y, img = places[i, f]
            faces[f] = {"uv": [round(v * unit, 4) for v in (x, y, x + img.width, y + img.height)], "texture": "#t"}
        element = {"from": list(p["lo"]), "to": list(p["hi"]), "faces": faces}
        if p["turn"]:
            element["rotation"] = {"angle": p["turn"][0], "axis": "x", "origin": list(p["turn"][1])}
        if p["glow"]:
            element.update(shade=False, light_emission=15)
        elements.append(element)
    ref = f"guild:item/takeover/{name}"
    return sheet, {"textures": {"t": ref, "particle": ref}, "elements": elements, "display": display}


def everything():
    """name -> (parts, display) for every item the plugin asks for."""
    out = {}
    pistol_hand = ([0.5, 2.5, -1], [0, 1.5, 1.5])
    rifle_hand = ([0, 2.5, -2], [0, 1, -0.5])
    for gun, make, hand, muzzle, size in (("pistol", pistol, pistol_hand, (2, 10.5), 0.75),
                                          ("rifle", rifle, rifle_hand, (-8, 10.25), 0.65)):
        out[gun] = (make(), held(*hand, size=size), (0, -80, 0))
        kicked = ([hand[0][0], hand[0][1] + 0.6, hand[0][2] + 2], [hand[1][0], hand[1][1], hand[1][2] + 0.8])
        out[gun + "_fire"] = (make() + flash(*muzzle), held(*kicked, size=size, tilt=(9, 0, 0)), (0, -80, 0))
        lowered = ([hand[0][0] - 1, hand[0][1] - 1.5, hand[0][2]], hand[1])
        out[gun + "_reload"] = (make(False), held(*lowered, size=size, tilt=(28, 0, 38)), (0, -80, 0))
    small = held([0, 3, 0], [0, 3, 1], size=0.55)
    small["thirdperson_righthand"]["rotation"] = [0, 0, 0]
    for name, parts, angles in (("pistol_mag", pistol_mag(), (10, -65, 0)), ("rifle_mag", rifle_mag(), (10, -70, 0)),
                                ("phone", phone(), (8, -24, 0)), ("cash", cash(), (38, -28, 0)),
                                ("disk_alpha", disk("A", "blue"), (8, -20, 0)),
                                ("disk_beta", disk("B", "orange"), (8, -20, 0)),
                                ("project", project(), (10, -20, 0)), ("briefcase", briefcase(), (18, -28, 0)),
                                ("bandage", bandage(), (18, -30, 0))):
        out[name] = (parts, dict(small), angles)
    # The bullet is only ever seen as a display entity, so it keeps its own size.
    out["bullet"] = (bullet(), {}, (0, -90, 0))
    return out


def built():
    for name, (parts, display, angles) in everything().items():
        if name != "bullet":
            body = [p for p in parts if not p["glow"]]
            display["gui"] = fitted(body, angles, 15)
            display["ground"] = fitted(body, angles, 9)
            display["fixed"] = fitted(body, angles, 13)
        sheet, data = model(name, parts, display)
        yield name, sheet, data


def build(files):
    """Add the items to the pack being assembled (menu_pack.py calls this)."""
    for name, sheet, data in built():
        png = io.BytesIO()
        sheet.save(png, "PNG")
        files[f"assets/guild/textures/item/takeover/{name}.png"] = png.getvalue()
        files[f"assets/guild/models/item/takeover/{name}.json"] = json.dumps(data, separators=(",", ":")).encode()
        # Without hand_animation_on_swap a gun would dip out of view on every shot.
        files[f"assets/guild/items/takeover/{name}.json"] = json.dumps(
            {"model": {"type": "minecraft:model", "model": f"guild:item/takeover/{name}"},
             "hand_animation_on_swap": False, "oversized_in_gui": True}, separators=(",", ":")).encode()


def preview(path):
    """A contact sheet of every item as it sits in an inventory slot."""
    cell, items, across = 200, list(everything().items()), 5
    page = Image.new("RGBA", (cell * across, cell * math.ceil(len(items) / across)), (139, 139, 139, 255))
    for n, (name, (parts, _, angles)) in enumerate(items):
        sheet, places, _ = texture(parts)
        fit = fitted(parts, angles, 14)
        s, t = fit["scale"][0], fit["translation"]
        quads = []
        for i, p in enumerate(parts):
            for f in FACES:
                x, y, img = places[i, f]
                a, b, c, d = (rotate(tuple((v[k] - 8) * s for k in range(3)), angles) for v in corners(p, f))
                w, h = img.size
                light = {"up": 1.0, "down": 0.55, "north": 0.75, "south": 0.95, "east": 0.7, "west": 0.8}[f]
                light = 1.0 if p["glow"] else light
                for u in range(w):
                    for v in range(h):
                        quad = []
                        for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                            fu, fv = (u + du) / w, (v + dv) / h
                            quad.append(tuple(a[k] + (b[k] - a[k]) * fu + (d[k] - a[k]) * fv + t[k]
                                              for k in range(3)))
                        colour = img.getpixel((u, v))
                        quads.append((sum(q[2] for q in quad),
                                      [(cell / 2 + q[0] * cell / 16, cell / 2 - q[1] * cell / 16) for q in quad],
                                      tuple(int(k * light) for k in colour[:3]) + (255,)))
        tile = Image.new("RGBA", (cell, cell), (139, 139, 139, 255))
        draw = ImageDraw.Draw(tile)
        for _, points, colour in sorted(quads, key=lambda q: q[0]):
            draw.polygon(points, fill=colour)
        draw.text((4, 4), name, fill=(20, 20, 20, 255))
        page.alpha_composite(tile, (n % across * cell, n // across * cell))
    page.save(path)


if __name__ == "__main__":
    if "PREVIEW" in os.environ:
        preview(os.environ["PREVIEW"])
    # Adds to the built pack without rebuilding everything else.
    if "DRY" not in os.environ:
        with zipfile.ZipFile(archive) as z:
            files = {n: z.read(n) for n in z.namelist()}
        build(files)
        temp = archive.with_suffix(".tmp")
        with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as z:
            for n, b in files.items():
                z.writestr(zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)), b, compress_type=zipfile.ZIP_DEFLATED)
        os.replace(temp, archive)
