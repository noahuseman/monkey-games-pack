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
TRAIL = [2, 3, 4, 5, 6, 5, 4, 3]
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


def box(d, slot, fill, edge, round_=3):
    x, y = at(slot)
    d.rounded_rectangle((x - 2, y - 2, x + 17, y + 17), round_, fill=fill, outline=edge)


def inventory(d, base, fill, edge):
    """The player's own slots, on a tray just big enough to hold them.

    Their positions are fixed by the game; `base` is unused beyond callers
    saying roughly where their art stops.
    """
    d.rounded_rectangle((3, 126, 172, 219), 6, fill=fill, outline=edge, width=2)
    # The game writes "Inventory" here in dark grey, so give it a pale tag.
    d.rounded_rectangle((6, 127, 58, 137), 3, fill="#e9ddbf", outline=edge)
    for row in range(4):
        y = 139 + 18 * row + (4 if row == 3 else 0)
        for col in range(9):
            x = 8 + 18 * col
            d.rectangle((x - 1, y - 1, x + 16, y + 16), fill="#00000055", outline=edge)


def plank(d, xy, fill="#a9743f", edge="#4a2c14"):
    x0, y0, x1, y1 = xy
    d.rectangle(xy, fill=fill, outline=edge, width=2)
    for y in range(y0 + 6, y1 - 2, 7):
        d.line((x0 + 3, y, x1 - 3, y), fill="#8c5c2f")


def arrow_board(d, x0, x1, y, left):
    tip = x0 if left else x1
    body = (x0 + 12, x1) if left else (x0, x1 - 12)
    poly = [(tip, y + 10), (body[0] if left else body[1], y - 2), (body[1] if left else body[0], y - 2),
            (body[1] if left else body[0], y + 22), (body[0] if left else body[1], y + 22)]
    d.polygon(poly, fill="#b98245", outline="#4a2c14")
    d.line((body[0] + 3, y + 3, body[1] - 3, y + 3), fill="#d9a866")


# ------------------------------------------------------------ section one

def info():
    im, d = canvas()
    plank(d, (82, 8, 94, 134), "#7d5030")
    d.ellipse((60, 126, 116, 140), fill="#3f7d3a", outline="#22491f")
    for i, slot in enumerate([2, 15, 20, 33, 38]):
        left = i % 2 == 0
        x, y = at(slot)
        arrow_board(d, *((12, 92) if left else (84, 164)), y - 2, left)
        box(d, slot, "#5a3a1f", "#e8c48a")
    inventory(d, 138, "#3a2a1c", "#8c5c2f")
    return im, {4: 2, 11: 15, 13: 20, 15: 33, 22: 38}


def settings():
    im, d = canvas()
    d.polygon([(18, 6), (158, 6), (172, 30), (172, 124), (150, 136), (26, 136), (4, 124), (4, 30)],
              fill="#59636f", outline="#1f252c")
    for x, y in [(14, 30), (161, 30), (14, 118), (161, 118), (86, 12)]:
        d.ellipse((x, y, x + 4, y + 4), fill="#c3ccd6", outline="#1f252c")
    for slot, lamp in [(20, "#57e5bc"), (24, "#ffd264")]:
        x, y = mid(slot)
        d.rounded_rectangle((x - 22, y - 34, x + 21, y + 40), 6, fill="#3a424c", outline="#c3ccd6")
        d.ellipse((x - 4, y - 28, x + 3, y - 21), fill=lamp, outline="#1f252c")
        d.rectangle((x - 3, y + 8, x + 2, y + 32), fill="#1f252c")
        d.line((x - 10, y + 32, x + 9, y + 32), fill="#c3ccd6", width=3)
        box(d, slot, "#222931", lamp)
    d.ellipse((76, 116, 100, 140), fill="#3a424c", outline="#c3ccd6")
    box(d, 49, "#222931", "#ff8463", 8)
    inventory(d, 140, "#2b323b", "#59636f")
    return im, {11: 20, 15: 24, 22: 49}


def social():
    im, d = canvas()
    d.rectangle((112, 0, 118, 30), fill="#22262e", outline="#0c0e12")
    d.ellipse((111, 0, 119, 7), fill="#ff8463", outline="#0c0e12")
    d.rounded_rectangle((52, 14, 124, 138), 16, fill="#2f6f62", outline="#0f2b26", width=2)
    for y in range(22, 36, 4):
        d.line((66, y, 110, y), fill="#0f2b26", width=2)
    for slot in (22, 31, 40):
        box(d, slot, "#10302a", "#9ff0da", 5)
    inventory(d, 140, "#18382f", "#2f6f62")
    return im, {11: 22, 15: 31, 22: 40}


def gameplay():
    im, d = canvas()
    d.polygon([(2, 20), (14, 6), (162, 6), (174, 20), (168, 136), (8, 136)], fill="#2d2438", outline="#c39bff")
    for slot in (19, 21, 23, 25, 29, 33):
        x, y = mid(slot)
        d.rectangle((x - 2, 14, x + 1, y - 12), fill="#0f0b16")
        for k in range(5):
            d.rectangle((x + 5, 16 + 6 * k, x + 9, 19 + 6 * k),
                        fill=["#ff8463", "#ffcf64", "#9be36b", "#9be36b", "#9be36b"][k]) if slot < 27 else None
        d.rounded_rectangle((x - 11, y - 12, x + 10, y + 12), 4, fill="#4a3b5c", outline="#0f0b16")
        box(d, slot, "#1b1524", "#c39bff")
    for x in range(20, 160, 14):
        d.ellipse((x, 126, x + 7, 133), fill="#c39bff" if x % 28 else "#ffcf64", outline="#0f0b16")
    box(d, 49, "#1b1524", "#ff8463", 8)
    inventory(d, 140, "#221a2c", "#4a3b5c")
    return im, {10: 19, 12: 21, 14: 23, 16: 25, 20: 29, 24: 33, 22: 49}


def worlds():
    im, d = canvas()

    def island(cx, cy, top):
        d.polygon([(cx - 36, cy + 14), (cx + 36, cy + 14), (cx + 18, cy + 40), (cx + 4, cy + 62),
                   (cx - 10, cy + 42), (cx - 24, cy + 34)], fill="#7a5233", outline="#3a2414")
        d.ellipse((cx - 38, cy + 4, cx + 38, cy + 26), fill=top, outline="#23411f")

    for slot, top in [(20, "#63b94a"), (24, "#5fc8d9")]:
        x, y = mid(slot)
        island(x, y, top)
        d.ellipse((x - 14, y - 30, x + 13, y - 14), fill="#eaf6ff", outline="#9cc3de")
        box(d, slot, "#2d4a24" if slot == 20 else "#1f4a55", "#ffffff", 6)
    inventory(d, 138, "#24384a", "#5d86a8")
    return im, {11: 20, 15: 24}


# ------------------------------------------------------------ season trail

def trail(offset):
    """Six rows of the season trail, starting after `offset` tiers."""
    rng = random.Random(7)
    im, d = canvas()
    edge = [(20, 2), (156, 2)]
    edge += [(166 + 4 * math.sin((y + offset * 18) / 11), y) for y in range(8, 134, 6)]
    edge += [(156, 136), (20, 136)]
    edge += [(10 + 4 * math.sin((y + offset * 18) / 9), y) for y in range(130, 6, -6)]
    d.polygon(edge, fill="#2c5e34", outline="#14301a")
    for _ in range(220):
        x, y = rng.randrange(16, 158), (rng.randrange(0, TIERS * 18) - offset * 18) % (TIERS * 18)
        if y < 130:
            d.ellipse((x, y + 3, x + rng.randrange(3, 7), y + 8), fill=rng.choice(["#37733f", "#24502c", "#4c8a43"]))

    def stop(t):
        return 8 + 18 * TRAIL[(t - 1) % 8] + 8, 18 + 18 * (t - 1 - offset) + 8

    path = [stop(t) for t in range(max(1, offset), min(TIERS, offset + 7) + 1)]
    d.line(path, fill="#6e4a26", width=11, joint="curve")
    d.line(path, fill="#c9a56b", width=7, joint="curve")
    for t in range(offset + 1, offset + 7):
        x, y = stop(t)
        rim = "#ffd264" if t % 5 == 0 else "#e9ddbf"
        d.ellipse((x - 11, y - 10, x + 10, y + 11), fill="#57432a", outline=rim, width=2)
    for slot in (8, 53, 0, 18, 36, 45):
        x, y = at(slot)
        plank(d, (x - 5, y - 4, x + 20, y + 20))
        box(d, slot, "#4a2c14", "#f2d59b")
    # Vines over the top and bottom edges, so the trail runs off into them.
    for x in range(22, 156, 9):
        d.line((x, 2, x + 3, 9 + x % 7), fill="#4c8a43", width=2)
        d.line((x + 4, 136, x + 1, 130 - x % 5), fill="#4c8a43", width=2)
    inventory(d, 138, "#4a3320", "#8c5c2f")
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

    def glyph(name, im, code, shaped):
        out = io.BytesIO()
        im.save(out, "PNG")
        path = f"font/{'shape' if shaped else 'chest'}_{name}.png"
        files["assets/guild/textures/" + path] = out.getvalue()
        providers.append(dict(type="bitmap", file="guild:" + path, ascent=13, height=im.height, chars=[chr(code)]))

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
    blank = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    out = io.BytesIO()
    blank.save(out, "PNG")
    files["assets/minecraft/textures/gui/container/generic_54.png"] = out.getvalue()
    (Path(__file__).parent / "layout.txt").write_text("\n".join(layout) + "\n")
