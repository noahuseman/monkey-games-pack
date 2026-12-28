"""The crate pets and wings.

Pets are block built like the hats, feet on y=0 and face to the north, with three
poses and a blink the server swaps between. Wings are painted in layers that
become real depth, bent three ways; the server hinges a left and a right one at
the back, swings them and changes the bend as it goes.
"""
import io, json, math
from PIL import Image, ImageDraw

import hats
import solid
from hats import skin, stone, fur, metal, scales, flat, leaves, bark

PETS = ("drake", "penguin", "fox", "cat")
WINGS = ("phoenix", "crystal", "fairy", "void")


# ------------------------------------------------------------ pets

def eyes(h, box, blink, open_, lid, shut="100c14"):
    """A pair of eyes, or their lids drawn down over them."""
    x0, y0, z0, x1, y1, z1 = box
    if not blink:
        h.both(x0, y0, z0, x1, y1, z1, open_)
        return
    h.both(x0, y0, z0, x1, y0 + 1, z1, flat(shut))
    h.both(x0, y0 + 1, z0, x1, y1, z1, lid)


def drake(h, f, blink):
    hide, belly, wing, horn = scales("b82e22"), skin("ffb84a"), scales("7a161c"), stone("ead8ae")
    h.box(5, 3, 6, 11, 8, 12, hide)                          # body
    h.box(6, 3, 5, 10, 7, 6, belly)
    h.box(4, 7, 2, 12, 13, 8, hide)                          # head
    h.box(5, 7, 0, 11, 10, 2, hide)
    eyes(h, (5, 11, 1, 7, 13, 2), blink, flat("ffe27a"), hide)
    if not blink:
        h.both(6, 11, 0, 7, 12, 1, flat("1a0a08"))
    h.both(6, 9, -1, 7, 10, 0, flat("2a0a08"))
    h.both(4, 13, 5, 6, 16, 7, horn)
    h.both(5, 0, 6, 7, 3, 9, hide)                           # feet
    h.both(5, 0, 5, 7, 1, 6, horn)
    lift = (-2, 1, 4)[f]
    h.both(0, 6 + lift, 9, 5, 9 + lift, 10, wing)
    h.both(-2, 8 + lift, 9, 1, 12 + lift, 10, wing)
    h.both(-3, 9 + lift, 9, -2, 13 + lift, 10, horn)
    h.box(7, 3, 12, 9, 5, 15, hide)
    h.box(7, 4 + f // 2, 15, 9, 6 + f // 2, 18, hide)
    h.box(6, 5 + f // 2, 18, 10, 8 + f // 2, 19, flat("ffa026"))
    for z in (8, 10):
        h.box(7, 8, z, 9, 10, z + 1, skin("ff7a24"))


def penguin(h, f, blink):
    black, white, orange, scarf = fur("26304a"), fur("f4f7fb"), skin("ffa326"), skin("4aa8e0")
    h.box(4, 1, 5, 12, 9, 12, black)
    h.box(5, 1, 4, 11, 8, 5, white)
    h.box(4, 9, 4, 12, 15, 11, black)
    h.box(5, 10, 3, 11, 13, 4, white)
    eyes(h, (5, 11, 2, 7, 13, 3), blink, flat("12141c"), white)
    if not blink:
        h.both(5, 12, 1, 6, 13, 2, flat("ffffff"))
    h.box(6, 9, 1, 10, 11, 3, orange)
    h.box(3, 8, 3, 13, 10, 12, scarf)
    h.box(9, 4 + (f == 2), 2, 11, 8, 3, scarf)               # the loose end bobs
    flap = (0, 22.5, 45)[f]
    h.both(2, 3, 7, 4, 9, 10, black, ("z", -flap - .01, (4, 8, 8)) if flap else None)
    h.box(4, 0, 3, 7, 1, 7, orange)
    h.box(9, 0, 3, 12, 1, 7, orange)
    h.box(6, 15, 6, 10, 16, 9, fur("c8d8ec"))


def fox(h, f, blink):
    coat, white, dark, leaf = fur("e8781e"), fur("fbf4e8"), fur("4a2a1a"), leaves("5aa02c")
    h.box(5, 3, 6, 11, 8, 13, coat)
    h.box(6, 3, 5, 10, 6, 6, white)
    h.box(4, 7, 2, 12, 12, 7, coat)
    h.box(4, 7, 1, 12, 9, 2, white)
    h.box(6, 7, -1, 10, 9, 1, white)
    h.box(7, 9, -2, 9, 10, -1, flat("1c100c"))
    eyes(h, (5, 9, 1, 6, 11, 2), blink, flat("20140e"), coat)
    h.both(4, 12, 4, 7, 15, 6, coat)
    h.both(5, 12, 3, 6, 14, 4, white)
    h.both(4, 15, 4, 6, 16, 6, dark)
    h.both(5, 0, 6, 7, 3, 8, dark)
    h.both(5, 0, 11, 7, 3, 13, dark)
    sway = (-3, 0, 3)[f]
    h.box(6, 6, 13, 10, 10, 16, coat)
    h.box(6 + sway, 8, 15, 10 + sway, 13, 19, coat)
    h.box(7 + sway, 12, 16, 9 + sway, 15, 19, white)
    h.box(9, 12, 4, 13, 13, 7, leaf)                         # a leaf tucked by the ear
    h.box(12, 13, 5, 13, 14, 6, bark("6a4420"))


def cat(h, f, blink):
    coat, inner, eye, star = fur("241c34"), skin("7a4a9a"), flat("f0d040"), metal("fbe58a")
    h.box(5, 3, 6, 11, 8, 12, coat)
    h.box(4, 7, 2, 12, 13, 8, coat)
    eyes(h, (5, 9, 1, 7, 11, 2), blink, eye, coat, "b89830")
    if not blink:
        h.both(6, 9, 0, 7, 11, 1, flat("100c18"))
    h.box(7, 8, 1, 9, 9, 2, flat("f49ab0"))
    h.both(4, 13, 4, 7, 15, 6, coat)
    h.both(5, 15, 4, 6, 16, 6, coat)
    h.both(5, 13, 3, 6, 14, 4, inner)
    h.box(7, 11, 1, 9, 13, 2, star)                          # the mark on the brow
    h.both(5, 0, 6, 7, 3, 8, coat)
    h.both(5, 0, 10, 7, 3, 12, coat)
    h.box(4, 6, 5, 12, 7, 9, metal("9a62d0"))                # collar
    h.box(7, 4, 4, 9, 6, 5, star)
    bend = (-2, 0, 2)[f]
    h.box(7, 6, 12, 9, 9, 14, coat)
    h.box(7, 9, 13, 9, 13, 15, coat)
    h.box(7 - bend, 13, 13, 9 - bend, 16, 15, coat)
    h.box(7 - bend, 16, 13, 9 - bend, 17, 15, inner)


CREATURES = dict(drake=drake, penguin=penguin, fox=fox, cat=cat)


# Three poses of the moving parts, and the middle one again with eyes shut.
FRAMES = dict([("0", (0, False)), ("1", (1, False)), ("2", (2, False)), ("blink", (1, True))])


def creature(name, frame):
    key = f"pet_{name}_{frame}"
    shape = hats.Hat()
    CREATURES[name](shape, *FRAMES[frame])
    hats.HATS[key] = shape
    try:
        im, data = hats.model(key)
    finally:
        del hats.HATS[key]
    return shape, im, data


# ------------------------------------------------------------ wings
# Drawn as the right wing: hinged on the left edge, tip to the right.

def colour(c):
    return tuple(bytes.fromhex(c)) + (255,)


def outlined(im, edge):
    px = im.load()
    filled = {(x, y) for x in range(32) for y in range(32) if px[x, y][3]}
    for x, y in filled:
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < 32 and 0 <= ny < 32 and (nx, ny) not in filled:
                px[nx, ny] = colour(edge)
    return im


def blade(d, root, tip, width, tones):
    """A feather or shard: a long leaf from root to tip with a lit spine."""
    (x0, y0), (x1, y1) = root, tip
    length = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / length * width, (x1 - x0) / length * width
    mx, my = x0 + (x1 - x0) * .55, y0 + (y1 - y0) * .55
    d.polygon([(x0, y0), (mx + nx, my + ny), (x1, y1), (mx - nx, my - ny)], fill=colour(tones[1]))
    d.polygon([(x0, y0), (mx + nx, my + ny), (x1, y1)], fill=colour(tones[2]))
    d.line([(x0, y0), (x1, y1)], fill=colour(tones[0]))


def layers():
    ims = [Image.new("RGBA", (32, 32), (0, 0, 0, 0)) for _ in range(4)]
    return ims, [ImageDraw.Draw(i) for i in ims]


def phoenix_wing():
    ims, d = layers()
    for i, tip in enumerate(((15, 30), (20, 28), (25, 25), (29, 21), (30, 16))):     # flight feathers
        blade(d[0], (6 + i * 2, 14), tip, 2.6, ("7a140c", "c8321e", "f05a18"))
    for i, tip in enumerate(((11, 23), (17, 21), (23, 18), (28, 11), (31, 4))):
        blade(d[1], (3 + i, 13), tip, 2.6, ("c0461a", "f0801e", "ffb02e"))
    for tip in ((9, 17), (15, 14), (21, 9), (26, 3)):
        blade(d[2], (1, 13), tip, 2.4, ("f0a01e", "ffce3a", "fff08a"))
    d[3].line([(0, 14), (8, 7), (17, 3), (27, 1)], fill=colour("fff6c0"), width=2)
    return ims, "4a0c08", ((27, 7), (22, 12), (29, 17), (19, 25)), "ffffff"


def crystal_wing():
    ims, d = layers()
    for tip, width in (((30, 3), 3.4), ((31, 12), 3), ((27, 20), 2.8), ((19, 27), 2.6), ((10, 29), 2)):
        blade(d[0], (2, 14), tip, width, ("ffffff", "4a9ad8", "a8e4fc"))
    for tip in ((20, 2), (24, 9)):
        blade(d[1], (3, 13), tip, 1.8, ("ffffff", "8ad0f4", "e8fbff"))
    d[2].polygon([(0, 14), (4, 9), (8, 14), (4, 19)], fill=colour("2f6aa8"))
    d[3].polygon([(2, 14), (4, 12), (6, 14), (4, 16)], fill=colour("e8fbff"))
    return ims, "1a3a6a", ((29, 4), (30, 12), (26, 19), (19, 26)), "ffffff"


def fairy_wing():
    ims, d = layers()
    upper = [(1, 14), (7, 4), (17, 0), (27, 1), (31, 6), (28, 13), (18, 16)]
    lower = [(1, 16), (14, 17), (24, 20), (25, 26), (20, 30), (12, 28), (5, 22)]
    for shape, inner in ((upper, "7ac83c"), (lower, "a8dc5a")):
        d[0].polygon(shape, fill=colour("2f6a2a"))
        cx, cy = (sum(p[i] for p in shape) / len(shape) for i in (0, 1))
        d[0].polygon([(cx + (x - cx) * .74, cy + (y - cy) * .74) for x, y in shape], fill=colour(inner))
        d[1].polygon([(cx + (x - cx) * .4, cy + (y - cy) * .4) for x, y in shape], fill=colour("d8f880"))
    for tip in ((28, 4), (22, 2), (27, 11), (22, 27), (14, 26)):
        d[2].line([(1, 15), tip], fill=colour("3f8a2a"))
    for x, y in ((25, 5), (23, 10), (19, 25), (14, 5)):
        d[3].rectangle((x, y, x + 1, y + 1), fill=colour("ffb0d8" if x % 2 else "fff0f8"))
    return ims, "1a3214", ((10, 9), (20, 4), (16, 23), (22, 22)), "ffffff"


def void_wing():
    ims, d = layers()
    d[0].polygon([(0, 14), (8, 4), (18, 1), (31, 4), (25, 10), (29, 18), (21, 17), (22, 27), (14, 21),
                  (10, 29), (7, 20), (1, 19)], fill=colour("34205a"))
    d[1].polygon([(2, 15), (9, 7), (18, 4), (26, 5), (20, 11), (23, 15), (16, 15), (17, 22), (11, 18),
                  (9, 23), (6, 17)], fill=colour("52308a"))
    for tip in ((31, 4), (29, 18), (22, 27), (10, 29)):
        d[2].line([(0, 14), (9, 8), tip], fill=colour("120a22"), width=2)
    d[3].line([(0, 13), (8, 3), (18, 0), (31, 3)], fill=colour("7a52b8"))
    d[3].polygon([(8, 3), (10, 0), (11, 3)], fill=colour("e8dcff"))
    return ims, "08040e", ((17, 8), (21, 6), (13, 13), (19, 20), (9, 19), (24, 8)), "ffe6ff"


# Half the thickness of each layer, in model units.
THICK = (.45, .8, 1.15, 1.6)


def wing(name, glint=0):
    """The painted right wing and, for each pixel, how far it stands out."""
    ims, edge, sparks, spark = PAINTERS[name]()
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for layer in ims:
        im.alpha_composite(layer)
    outlined(im, edge)
    px = im.load()
    half = {}
    for x in range(32):
        for y in range(32):
            if px[x, y][3]:
                half[x, y] = THICK[max([i for i, layer in enumerate(ims) if layer.getpixel((x, y))[3]], default=0)]
    for x, y in sparks[glint::2]:
        if (x, y) in half:
            px[x, y] = colour(spark)
    return im, half


PAINTERS = dict(phoenix=phoenix_wing, crystal=crystal_wing, fairy=fairy_wing, void=void_wing)

# How far the tip trails behind the root in each of the three poses: forward, level, back.
CURL = (-3.0, 1.0, 5.0)


# ------------------------------------------------------------ building

def build(files):
    def png(path, im):
        out = io.BytesIO()
        im.save(out, "PNG", optimize=True)
        files[f"assets/guild/textures/{path}.png"] = out.getvalue()

    def write(path, obj):
        files[f"assets/guild/{path}.json"] = json.dumps(obj, separators=(",", ":")).encode()

    def item(path):
        write(f"items/{path}", dict(model=dict(type="minecraft:model", model=f"guild:item/{path}")))

    for name in PETS:
        for frame in FRAMES:
            path = f"companion/{name}_{frame}"
            _, im, data = creature(name, frame)
            data["textures"] = dict(h=f"guild:item/{path}", particle=f"guild:item/{path}")
            del data["display"]["head"]
            png(f"item/{path}", im)
            write(f"models/item/{path}", data)
            item(path)

    for name in WINGS:
        for side in ("right", "left"):
            left = side == "left"
            strip = Image.new("RGBA", (32, 64))
            for f in (0, 1):
                im, half = wing(name, f)
                strip.paste(im.transpose(Image.FLIP_LEFT_RIGHT) if left else im, (0, 32 * f))
            texture = f"wing/{name}_{side}"
            png(f"item/{texture}", strip)
            files[f"assets/guild/textures/item/{texture}.png.mcmeta"] = json.dumps(
                dict(animation=dict(frametime=8))).encode()
            for pose, curl in enumerate(CURL):
                depth = {}
                for (x, y), h in half.items():
                    z = 8 + round(curl * (x / 31) ** 2 * 2) / 2
                    depth[31 - x if left else x, y] = (z - h, z + h)
                path = f"{texture}_{pose}"
                write(f"models/item/{path}", solid.model(f"guild:item/{texture}", depth, 32))
                item(path)
        # Both together, for a slot in a menu.
        icon = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        half_wing = wing(name)[0].resize((16, 26), Image.NEAREST)
        icon.paste(half_wing, (16, 3))
        icon.paste(half_wing.transpose(Image.FLIP_LEFT_RIGHT), (0, 3))
        path = f"wing/{name}_icon"
        png(f"item/{path}", icon)
        px = icon.load()
        depth = {}
        for x in range(32):
            z = 6 + round(((x - 15.5) / 16) ** 2 * 10) / 2
            for y in range(32):
                if px[x, y][3]:
                    depth[x, y] = (z - 1, z + 1)
        write(f"models/item/{path}", solid.model(f"guild:item/{path}", depth, 32,
                                                 dict(rotation=[20, -20, 0], scale=[1, 1, 1])))
        item(path)

    # An invisible item: the rest of a wide button, and nothing to look at.
    write("items/blank", dict(model=dict(type="minecraft:empty")))


if __name__ == "__main__":
    import sys
    sheet = Image.new("RGB", (4 * 300, 4 * 300), (120, 150, 190))
    for i, name in enumerate(PETS):
        for row, frame in enumerate(FRAMES):
            key = f"pet_{name}_{frame}"
            shape = hats.Hat()
            CREATURES[name](shape, *FRAMES[frame])
            hats.HATS[key] = shape
            sheet.paste(hats.render(key, wearer=False), (i * 300, row * 300))
            del hats.HATS[key]
    sheet.save(sys.argv[1])
