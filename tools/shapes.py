"""Screens with their own outline.

The vanilla chest background is blanked, so whatever is drawn here is the whole
window: any shape, with a box only where an item sits. Real chests get a plain
lookalike glyph, which the plugin adds to their titles.

Glyphs (font guild:menu): 0xF201-0xF206 plain chests of one to six rows,
0xF210 upwards the shaped screens. layout.txt tells the plugin which is which
and where each screen's items go, so this file is the only place to edit.
"""
import io, json, math, random
from pathlib import Path
from PIL import Image, ImageDraw

W, H = 176, 222
TRAIL = [2, 4, 6, 4]
TIERS = 30


def at(slot):
    """Top left of a chest slot's 16px icon."""
    return 8 + 18 * (slot % 9), 18 + 18 * (slot // 9)


def mid(slot):
    x, y = at(slot)
    return x + 8, y + 8


def canvas():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


# ------------------------------------------------------------ the pixel kit
#
# Everything is built from 2px "pixels", like a low resolution block texture:
# outlines step instead of curving, faces are speckled or grained, and each
# piece is bevelled light on the top left and dark on the bottom right.

def rgb(colour):
    return tuple(bytes.fromhex(colour.lstrip("#")[:6]))


def shade(colour, by):
    return tuple(max(0, min(255, v + by)) for v in rgb(colour)) + (255,)


def mask_of(shape):
    """Draws a shape and snaps it to the 2px grid."""
    mask = Image.new("L", (W, H), 0)
    shape(ImageDraw.Draw(mask))
    return mask.resize((W // 2, H // 2), Image.NEAREST).resize((W, H), Image.NEAREST)


def piece(im, shape, colour, grain="stone", seed=3, bevel=True):
    mask = mask_of(shape)
    on = mask.load()
    px = im.load()
    rng = random.Random(seed)
    tone = {}

    def inside(x, y):
        return 0 <= x < W and 0 <= y < H and on[x, y] > 0

    for y in range(H):
        for x in range(W):
            if not on[x, y]:
                continue
            cell = (x // 2, y // 2)
            if cell not in tone:
                if grain == "stone":
                    tone[cell] = rng.choice([0, 0, 0, 8, -8, -14])
                elif grain == "wool":
                    tone[cell] = 7 if (cell[0] + cell[1]) % 2 else -5
                elif grain == "leaves":
                    tone[cell] = rng.choice([-30, -14, 0, 0, 16, 28])
                elif grain == "planks":
                    board = cell[1] // 5
                    if cell[1] % 5 == 4 or (cell[0] + board * 11) % 23 == 0:
                        tone[cell] = -38
                    else:
                        tone[cell] = (board % 2) * 10 - 4 + rng.choice([0, 0, -10, 8])
                else:
                    tone[cell] = 0
            # Black rim, then the bevel just inside it.
            if not all(inside(x + dx, y + dy) for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2))):
                px[x, y] = (16, 12, 10, 255)
            elif bevel and not (inside(x - 4, y) and inside(x, y - 4)):
                px[x, y] = shade(colour, tone[cell] + 48)
            elif bevel and not (inside(x + 4, y) and inside(x, y + 4)):
                px[x, y] = shade(colour, tone[cell] - 48)
            else:
                px[x, y] = shade(colour, tone[cell])


def rect(xy):
    return lambda d: d.rectangle(xy, fill=255)


def poly(*points):
    return lambda d: d.polygon(list(points), fill=255)


def oval(xy):
    return lambda d: d.ellipse(xy, fill=255)


def chamfer(xy, cut=4):
    x0, y0, x1, y1 = xy
    return poly((x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1 - cut),
                (x1 - cut, y1), (x0 + cut, y1), (x0, y1 - cut), (x0, y0 + cut))


def block(d, xy, colour, edge="#100c0a"):
    d.rectangle(xy, fill=colour, outline=edge)


def box(d, slot, fill, edge=None, round_=0):
    """A Minecraft slot: sunk in, dark above and left, light below and right."""
    x, y = at(slot)
    x0, y0, x1, y1 = x - 1, y - 1, x + 16, y + 16
    d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), outline=edge or "#100c0a")
    d.rectangle((x0, y0, x1, y1), fill=fill)
    d.line((x0, y0, x1 - 1, y0), fill=shade(fill, -45))
    d.line((x0, y0, x0, y1 - 1), fill=shade(fill, -45))
    d.line((x0 + 1, y1, x1, y1), fill=shade(fill, 60))
    d.line((x1, y0 + 1, x1, y1), fill=shade(fill, 60))


# ------------------------------------------------------------ section one

def info():
    im, _ = canvas()
    piece(im, rect((82, 6, 93, 134)), "#6b4a2a", "planks")
    piece(im, chamfer((56, 118, 119, 133), 6), "#5b8f3a", "leaves")
    for i, slot in enumerate([2, 15, 20, 33, 38]):
        y = at(slot)[1] - 2
        if i % 2 == 0:
            shape = poly((14, y + 10), (26, y - 2), (91, y - 2), (91, y + 20), (26, y + 20))
        else:
            shape = poly((162, y + 10), (150, y - 2), (84, y - 2), (84, y + 20), (150, y + 20))
        piece(im, shape, "#a8804c", "planks", seed=i)
        box(ImageDraw.Draw(im), slot, "#7a5a34")
    return im, {4: 2, 11: 15, 13: 20, 15: 33, 22: 38}


def settings():
    im, _ = canvas()
    piece(im, chamfer((4, 4, 171, 139), 14), "#7d7d7d", "stone")
    d = ImageDraw.Draw(im)
    for x, y in [(12, 16), (160, 16), (12, 122), (160, 122), (86, 10)]:
        block(d, (x, y, x + 3, y + 3), "#d8d8d8")
    for slot, lamp in [(20, "#4be04b"), (24, "#ffd83d")]:
        x, y = mid(slot)
        piece(im, rect((x - 22, y - 34, x + 21, y + 40)), "#5a5a5a", "stone", seed=slot)
        d = ImageDraw.Draw(im)
        block(d, (x - 4, y - 28, x + 3, y - 21), lamp)
        # A lever: the wooden handle out of its cobble foot.
        block(d, (x - 3, y + 8, x + 2, y + 30), "#8a6436")
        piece(im, rect((x - 10, y + 28, x + 9, y + 37)), "#9a9a9a", "stone")
        box(ImageDraw.Draw(im), slot, "#8b8b8b")
    piece(im, chamfer((74, 100, 101, 127), 6), "#a02c24", "wool")
    box(ImageDraw.Draw(im), 49, "#8b8b8b")
    return im, {11: 20, 15: 24, 22: 49}


def social():
    im, _ = canvas()
    piece(im, rect((110, 2, 119, 30)), "#4a4a52", "flat")
    piece(im, rect((108, 0, 121, 9)), "#d03a2e", "flat")
    piece(im, chamfer((50, 14, 125, 139), 8), "#2f7d68", "wool")
    d = ImageDraw.Draw(im)
    for y in range(22, 36, 4):
        d.rectangle((64, y, 111, y + 1), fill="#0f2b26")
    for slot in (22, 31, 40):
        box(d, slot, "#8b8b8b")
    return im, {11: 22, 15: 31, 22: 40}


def gameplay():
    im, _ = canvas()
    piece(im, poly((2, 18), (16, 4), (160, 4), (173, 18), (167, 139), (8, 139)), "#3b2e52", "stone")
    d = ImageDraw.Draw(im)
    lamps = ["#e8453a", "#ffb02e", "#6fd13c", "#6fd13c", "#6fd13c"]
    for slot in (19, 21, 23, 25, 29, 33):
        x, y = mid(slot)
        d.rectangle((x - 2, 14, x + 1, y - 12), fill="#100c0a")
        if slot < 27:
            for k, colour in enumerate(lamps):
                block(d, (x + 4, 15 + 6 * k, x + 9, 19 + 6 * k), colour)
    for slot in (19, 21, 23, 25, 29, 33):
        x, y = mid(slot)
        piece(im, rect((x - 12, y - 12, x + 11, y + 11)), "#8d7aa8", "flat")
        box(ImageDraw.Draw(im), slot, "#8b8b8b")
    d = ImageDraw.Draw(im)
    for i, x in enumerate(range(20, 156, 14)):
        block(d, (x, 126, x + 7, 133), "#b98cff" if i % 2 else "#ffcf64")
    piece(im, chamfer((74, 100, 101, 127), 6), "#a02c24", "wool")
    box(ImageDraw.Draw(im), 49, "#8b8b8b")
    return im, {10: 19, 12: 21, 14: 23, 16: 25, 20: 29, 24: 33, 22: 49}


def worlds():
    im, _ = canvas()

    def island(cx, cy, top, grain, seed):
        piece(im, poly((cx - 36, cy + 16), (cx + 36, cy + 16), (cx + 26, cy + 32), (cx + 12, cy + 36),
                       (cx + 6, cy + 62), (cx - 8, cy + 42), (cx - 22, cy + 38), (cx - 28, cy + 26)),
              "#86603f", "stone", seed)
        piece(im, chamfer((cx - 38, cy + 8, cx + 37, cy + 23), 6), top, grain, seed)

    for slot, top, grain in [(20, "#64a83c", "leaves"), (24, "#3f8fd8", "wool")]:
        x, y = mid(slot)
        island(x, y, top, grain, slot)
        piece(im, chamfer((x - 16, y - 32, x + 15, y - 17), 4), "#eef4fa", "flat")
        box(ImageDraw.Draw(im), slot, "#8b8b8b")
    return im, {11: 20, 15: 24}


# ------------------------------------------------------------ season trail

def trail(offset):
    """Six rows of the season trail, starting after `offset` tiers."""
    rng = random.Random(7)
    im, _ = canvas()

    def outline(d):
        points = [(20, 2), (156, 2)]
        points += [(166 + 5 * math.sin((y + offset * 18) / 11), y) for y in range(8, 134, 6)]
        points += [(156, 137), (20, 137)]
        points += [(10 + 5 * math.sin((y + offset * 18) / 9), y) for y in range(130, 6, -6)]
        d.polygon(points, fill=255)

    piece(im, outline, "#4c8a34", "leaves", seed=offset % 4 + 1, bevel=False)
    d = ImageDraw.Draw(im)
    for _ in range(90):
        x, y = rng.randrange(18, 154, 2), (rng.randrange(0, TIERS * 18, 2) - offset * 18) % (TIERS * 18)
        if y < 124:
            colour = rng.choice(["#e8453a", "#ffd83d", "#ffffff", "#2f6b22", "#2f6b22", "#2f6b22"])
            block(d, (x, y + 2, x + 3, y + 5), colour, colour)

    def stop(t):
        return 8 + 18 * TRAIL[(t - 1) % len(TRAIL)] + 8, 18 + 18 * (t - 1 - offset) + 8

    def path(d):
        points = [stop(t) for t in range(max(1, offset), min(TIERS, offset + 7) + 1)]
        d.line(points, fill=255, width=11)

    piece(im, path, "#a98252", "stone", bevel=False)
    for t in range(offset + 1, offset + 7):
        x, y = stop(t)
        d = ImageDraw.Draw(im)
        # Every fifth stop sits on gold, the rest on cobble.
        piece(im, rect((x - 11, y - 10, x + 10, y + 9)), "#e8b62c" if t % 5 == 0 else "#909090",
              "stone", seed=t, bevel=False)
        box(ImageDraw.Draw(im), (t - 1 - offset) * 9 + TRAIL[(t - 1) % len(TRAIL)], "#8b8b8b")
    for slot in (8, 53, 0, 18, 36, 45):
        x, y = at(slot)
        piece(im, rect((x - 5, y - 4, x + 20, min(y + 19, 137))), "#a8804c", "planks", seed=slot)
        box(ImageDraw.Draw(im), slot, "#7a5a34")
    return im


def chest(rows):
    """A plain chest, for the real ones now that the vanilla art is blank."""
    h = rows * 18 + 114
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, h - 1), 4, fill="#c6c6c6", outline="#000000")
    d.line((2, 2, W - 4, 2), fill="#ffffff", width=2)
    d.line((2, 2, 2, h - 4), fill="#ffffff", width=2)
    d.line((3, h - 3, W - 3, h - 3), fill="#555555", width=2)
    d.line((W - 3, 3, W - 3, h - 3), fill="#555555", width=2)

    def slot(x, y):
        d.rectangle((x - 1, y - 1, x + 16, y + 16), fill="#8b8b8b")
        d.line((x - 1, y - 1, x + 15, y - 1), fill="#373737")
        d.line((x - 1, y - 1, x - 1, y + 15), fill="#373737")
        d.line((x, y + 16, x + 16, y + 16), fill="#ffffff")
        d.line((x + 16, y, x + 16, y + 16), fill="#ffffff")

    for r in range(rows):
        for c in range(9):
            slot(8 + 18 * c, 18 + 18 * r)
    for r in range(4):
        for c in range(9):
            slot(8 + 18 * c, rows * 18 + 31 + 18 * r + (4 if r == 3 else 0))
    return im


def build(files, providers):
    layout = []

    def glyph(name, im, code, shaped, top=0):
        # An all but invisible pixel in the last column, so every picture is as
        # wide to the game as it is on disk and pieces can be placed after it.
        im = im.convert("RGBA")
        if im.getpixel((im.width - 1, 0))[3] == 0:
            im.putpixel((im.width - 1, 0), (0, 0, 0, 1))
        out = io.BytesIO()
        im.save(out, "PNG")
        # The game only takes lower case file names, and one bad one costs the whole font.
        path = f"font/{'shape' if shaped else 'chest'}_{name.lower()}.png"
        files["assets/guild/textures/" + path] = out.getvalue()
        providers.append(dict(type="bitmap", file="guild:" + path, ascent=13 - top, height=im.height, chars=[chr(code)]))

    for rows in range(1, 7):
        glyph(str(rows), chest(rows), 0xF200 + rows, False)
    code = 0xF210
    for name, draw in [("InfoMenu", info), ("SettingsMenu", settings), ("SocialSettingsMenu", social),
                       ("GameplaySettingsMenu", gameplay), ("WorldsMenu", worlds)]:
        im, slots = draw()
        glyph(name, im, code, True)
        layout.append(f"{name} {code:x} " + " ".join(f"{a}:{b}" for a, b in slots.items()))
        code += 1
    for offset in range(TIERS - 5):
        glyph(f"trail{offset}", trail(offset), code, True)
        layout.append(f"SeasonPass{offset} {code:x}")
        code += 1
    import rooms
    # Plates first: one glyph for each chest row they can sit on.
    plates = {}
    base = 0xF600
    for name, draw in rooms.PLATES.items():
        im = draw()
        plates[name] = (base, im.width)
        for row in range(6):
            # Three pixels above the icon, which starts 18 down and every 18 after.
            glyph(f"plate_{name}_{row}", im, base + row, True, 15 + 18 * row)
        base += 8
    for name, draw in rooms.SCREENS:
        im, slots, under = draw()
        glyph(name, im, code, True)
        entries = []
        for menu, drawn in slots.items():
            entry = f"{menu}:{drawn}"
            if menu in under:
                start, width = plates[under[menu]]
                entry += f":{start:x}:{width}"
            entries.append(entry)
        layout.append(f"{name} {code:x} " + " ".join(entries))
        code += 1
    import frames
    for name, draw in frames.FRAMES:
        glyph(name, draw(), code, True)
        layout.append(f"{name} {code:x}")
        code += 1
    layout.append(f"Crack {plates['crack'][0]:x} 0:0:{plates['crack'][0]:x}:{plates['crack'][1]}")
    blank = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    out = io.BytesIO()
    blank.save(out, "PNG")
    files["assets/minecraft/textures/gui/container/generic_54.png"] = out.getvalue()
    (Path(__file__).parent / "layout.txt").write_text("\n".join(layout) + "\n")
