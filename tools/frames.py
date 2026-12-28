"""Art for the screens whose items keep their ordinary chest slots.

The editors, the sell and cooler windows and the cosmetics pages cannot be
rearranged, so each of these is drawn round the slots the plugin already uses.
The plugin writes the screen's name over the dark strip along the top.
"""
from PIL import ImageDraw

from shapes import at, mid, canvas, piece, rect, poly, oval, chamfer, block, box, shade

SLOT = "#8b8b8b"


def rows(first, count):
    return range(first * 9, (first + count) * 9)


def inside(count):
    """The slots of a list laid out seven to a row inside a one slot border."""
    return [10 + 9 * (i // 7) + i % 7 for i in range(count)]


def boxes(im, slots, fill=SLOT):
    d = ImageDraw.Draw(im)
    for slot in slots:
        box(d, slot, fill)


def title(im, colour="#2a211c"):
    piece(im, chamfer((3, 2, 172, 15), 4), colour, "flat")


def bag(im, chest_rows, colour="#6b4a2a", slots=range(36)):
    """The player's own inventory, for the windows where it stays on show."""
    top = chest_rows * 18 + 18
    piece(im, chamfer((2, top, 173, top + 94), 6), colour, "planks", seed=chest_rows)
    d = ImageDraw.Draw(im)
    for i in slots:
        row, col = divmod(i, 9)
        x, y = 8 + 18 * col, chest_rows * 18 + 31 + 18 * row + (4 if row == 3 else 0)
        d.rectangle((x - 2, y - 2, x + 17, y + 17), outline="#100c0a")
        d.rectangle((x - 1, y - 1, x + 16, y + 16), fill=SLOT)
        d.line((x - 1, y - 1, x + 15, y - 1), fill=shade(SLOT, -45))
        d.line((x - 1, y - 1, x - 1, y + 15), fill=shade(SLOT, -45))
        d.line((x, y + 16, x + 16, y + 16), fill=shade(SLOT, 60))
        d.line((x + 16, y, x + 16, y + 16), fill=shade(SLOT, 60))


# ------------------------------------------------------------ the editors

def backpack(pockets):
    im, _ = canvas()
    # Strap loop, body, lid and the belt the hotbar hangs from.
    piece(im, rect((66, 0, 109, 9)), "#4a3320", "planks")
    piece(im, chamfer((2, 8, 173, 92), 12), "#7b5a2e", "wool")
    piece(im, rect((2, 68, 173, 90)), "#5a3c22", "planks")
    title(im, "#3a2816")
    for x in (2, 168):
        piece(im, rect((x - 1, 30, x + 6, 62)), "#c9a23a", "flat")
    boxes(im, rows(0, 3))
    boxes(im, rows(3, 1), "#9a8866")
    if pockets:
        piece(im, rect((2, 88, 173, 107)), "#4c6b34", "wool")
        boxes(im, rows(4, 1), "#7d8a6a")
    else:
        piece(im, rect((2, 89, 173, 106)), "#4a3320", "planks", seed=2)
        piece(im, chamfer((76, 90, 99, 105), 4), "#c9a23a", "flat")
    # The armour stand the worn pieces are set on.
    piece(im, rect((2, 106, 97, 127)), "#8a6436", "planks", seed=7)
    piece(im, rect((99, 106, 173, 127)), "#57534f", "stone")
    boxes(im, range(45, 50), "#b08a58")
    boxes(im, range(50, 54))
    piece(im, rect((30, 127, 69, 135)), "#5b5e66", "stone")
    return im


def backpack_cart():
    """The HT cart editor: the catalogue takes the lower half."""
    im = backpack(True)
    bag(im, 6, "#3c3f46", list(range(27)) + [27])
    return im


def supply_crate():
    im, _ = canvas()
    piece(im, rect((2, 6, 173, 92)), "#a8804c", "planks")
    for x in (0, 168):
        piece(im, rect((x, 6, x + 7, 92)), "#5b5e66", "stone", seed=x)
    title(im, "#4a3018")
    piece(im, rect((2, 90, 173, 109)), "#6b4420", "planks", seed=4)
    piece(im, rect((2, 106, 97, 127)), "#8a6436", "planks", seed=7)
    piece(im, rect((99, 106, 173, 127)), "#57534f", "stone")
    boxes(im, rows(0, 4), "#8f8676")
    boxes(im, range(45, 50), "#b08a58")
    boxes(im, (51, 53))
    bag(im, 6, "#6b4420")
    return im


def graph_paper():
    im, _ = canvas()
    piece(im, rect((2, 2, 173, 135)), "#d9d2bc", "flat")
    d = ImageDraw.Draw(im)
    for x in range(8, 172, 6):
        d.line((x, 17, x, 132), fill="#a9c2d8")
    for y in range(20, 134, 6):
        d.line((4, y, 171, y), fill="#a9c2d8")
    title(im, "#2f4a6a")
    for x in range(12, 168, 22):
        piece(im, oval((x, 0, x + 7, 7)), "#9aa0a8", "flat")
    boxes(im, rows(0, 4))
    d = ImageDraw.Draw(im)
    block(d, (8, 97, 167, 98), "#c4453a", "#c4453a")
    boxes(im, range(45, 49), "#b6ad94")
    boxes(im, (49, 51, 53))
    return im


# ------------------------------------------------------------ the fisherman

def market_scale():
    im, _ = canvas()
    piece(im, rect((2, 14, 173, 108)), "#8a8f99", "stone")
    title(im, "#3a3428")
    piece(im, rect((2, 106, 173, 127)), "#8a6436", "planks")
    for x in (0, 170):
        piece(im, rect((x, 16, x + 5, 40)), "#c9a23a", "flat")
    boxes(im, rows(0, 5), "#9aa0a8")
    boxes(im, range(45, 53), "#b08a58")
    boxes(im, (53,), "#d8b23a")
    bag(im, 6, "#3f5a66")
    return im


def icebox():
    im, _ = canvas()
    # The lid stands open behind the three rows.
    piece(im, chamfer((4, 1, 171, 22), 8), "#e8eef4", "flat")
    piece(im, chamfer((2, 14, 173, 74), 8), "#3f8fd8", "wool")
    piece(im, rect((6, 16, 169, 71)), "#cfe6f6", "flat")
    title(im, "#24506e")
    for i, x in enumerate(range(10, 166, 20)):
        piece(im, poly((x, 70), (x + 4, 70), (x + 2, 74 + i % 3 * 2)), "#bfe0ff", "flat")
    boxes(im, rows(0, 3), "#8fb4cc")
    bag(im, 3, "#2f5f7a")
    return im


# ------------------------------------------------------------ the shop

def receipt():
    im, _ = canvas()
    edge = [(20, 2), (155, 2), (155, 64)]
    edge += [(x, 74 if i % 2 else 66) for i, x in enumerate(range(150, 22, -10))]
    edge += [(20, 64)]
    piece(im, poly(*edge), "#e8e2cf", "flat")
    title(im, "#4a4438")
    d = ImageDraw.Draw(im)
    for y in (17, 56, 60):
        for x in range(28, 148, 8):
            d.rectangle((x, y, x + 3, y + 1), fill="#8a8270")
    for slot, colour in ((11, "#5f8f3a"), (13, "#b08a58"), (15, "#a8423a")):
        x, y = mid(slot)
        piece(im, rect((x - 13, y - 13, x + 12, y + 12)), colour, "flat")
        box(ImageDraw.Draw(im), slot, SLOT)
    return im


# ------------------------------------------------------------ cosmetics

def back(im):
    """The way back, on the same plaque on every page."""
    piece(im, chamfer((74, 100, 101, 127), 6), "#a02c24", "wool")
    box(ImageDraw.Draw(im), 49, SLOT)


def purse(im):
    x, y = mid(4)
    piece(im, oval((x - 14, y - 12, x + 13, y + 12)), "#d8b23a", "flat")
    box(ImageDraw.Draw(im), 4, "#f0d470")


def mirror():
    im, _ = canvas()
    piece(im, oval((6, 2, 169, 118)), "#c9a23a", "stone")
    piece(im, oval((16, 9, 159, 110)), "#9fc4d8", "flat")
    d = ImageDraw.Draw(im)
    for k in range(10):
        d.rectangle((40 + 2 * k, 60 - 2 * k, 43 + 2 * k, 63 - 2 * k), fill="#e8f6ff")
    for x in (10, 34, 140, 162):
        piece(im, oval((x, 16, x + 8, 24)), "#fff2b0", "flat")
    title(im)
    piece(im, rect((14, 58, 161, 78)), "#8a5a2c", "planks")
    for x in (24, 144):
        piece(im, rect((x, 76, x + 7, 130)), "#6b4420", "planks")
    purse(im)
    boxes(im, inside(13)[7:])
    return im


def shield_wall():
    im, _ = canvas()
    piece(im, rect((2, 14, 173, 127)), "#6e6a66", "stone")
    for i, x in enumerate(range(2, 160, 26)):
        piece(im, rect((x, 8, x + 17, 17)), "#8b8781", "stone", seed=i)
    title(im)
    purse(im)
    for slot in inside(8):
        x, y = mid(slot)
        piece(im, poly((x - 11, y - 11), (x + 10, y - 11), (x + 10, y + 4), (x, y + 13),
                       (x - 11, y + 4)), "#8a6436", "planks", seed=slot)
    boxes(im, inside(8))
    boxes(im, (30, 32), "#b08a58")
    back(im)
    return im


def easel():
    im, _ = canvas()
    for leg in (((34, 139), (44, 139), (74, 20), (68, 20)), ((131, 139), (141, 139), (107, 20), (101, 20))):
        piece(im, poly(*leg), "#8a6436", "planks")
    piece(im, rect((30, 16, 145, 60)), "#efe9d8", "flat")
    piece(im, rect((24, 58, 151, 67)), "#6b4420", "planks")
    title(im)
    purse(im)
    boxes(im, range(10, 14))
    back(im)
    return im


def palette():
    im, _ = canvas()
    piece(im, oval((0, 4, 175, 122)), "#b98a52", "planks")
    piece(im, oval((122, 82, 144, 102)), "#3a2816", "flat")
    title(im)
    dabs = ["#e8453a", "#ffb02e", "#ffd83d", "#6fd13c", "#3fa9d8", "#7a5ad8", "#e87ac0"]
    for i, x in enumerate(range(20, 152, 20)):
        piece(im, oval((x, 90, x + 11, 99)), dabs[i], "flat")
    boxes(im, inside(16), "#d8c9a8")
    back(im)
    return im


def swatches():
    im, _ = canvas()
    title(im)
    piece(im, rect((4, 14, 171, 19)), "#8a6436", "planks")
    cloths = ["#8c3a34", "#2f5f9a", "#4c6b34", "#6a4a8c", "#a8782c", "#2f7d68", "#7a7a80"]
    for i, x in enumerate(range(7, 133, 18)):
        piece(im, poly((x, 18), (x + 17, 18), (x + 17, 88), (x + 9, 95), (x, 88)), cloths[i], "wool", seed=i)
    boxes(im, inside(25))
    back(im)
    return im


def mannequin():
    im, _ = canvas()
    piece(im, chamfer((60, 14, 115, 40), 10), "#c8b48c", "wool")
    piece(im, poly((10, 34), (165, 34), (150, 90), (124, 96), (124, 112), (52, 112), (52, 96), (26, 90)),
          "#b79d68", "wool")
    piece(im, rect((84, 110, 91, 139)), "#6b4420", "planks")
    title(im)
    purse(im)
    piece(im, rect((22, 86, 153, 110)), "#b79d68", "wool")
    back(im)
    # The game's own trims, then the eight from the crates, then "no trim".
    boxes(im, inside(18))
    boxes(im, inside(26)[18:], "#d8c9a8")
    boxes(im, (43,), "#b08a58")
    return im


def jeweller():
    im, _ = canvas()
    piece(im, chamfer((2, 14, 173, 90), 8), "#6b4420", "planks")
    piece(im, rect((8, 20, 167, 80)), "#4a1f3a", "wool")
    title(im)
    d = ImageDraw.Draw(im)
    for x, y, colour in [(12, 70, "#4be0d0"), (158, 30, "#4be04b"), (150, 68, "#e8453a"), (16, 28, "#ffd83d")]:
        block(d, (x, y, x + 3, y + 3), colour)
    boxes(im, inside(11), "#7a4a66")
    back(im)
    return im


def spell_book():
    im, _ = canvas()
    piece(im, chamfer((0, 10, 175, 100), 8), "#5a2a6e", "wool")
    piece(im, rect((6, 16, 86, 92)), "#eadfc0", "flat")
    piece(im, rect((89, 16, 169, 92)), "#eadfc0", "flat")
    title(im)
    d = ImageDraw.Draw(im)
    for y in range(58, 86, 6):
        for x0 in (14, 98):
            d.rectangle((x0, y, x0 + 62 - (y % 4) * 6, y + 1), fill="#8a7a58")
    piece(im, rect((85, 16, 90, 112)), "#a02c24", "flat")
    purse(im)
    boxes(im, inside(6), "#b7a878")
    back(im)
    return im


def stickers():
    im, _ = canvas()
    piece(im, chamfer((3, 4, 172, 96), 6), "#f0ead8", "flat")
    title(im, "#4a3a5a")
    purse(im)
    colours = ["#ff8aa0", "#ffd83d", "#7dd8ff", "#a8e868", "#c8a0ff", "#ffa85a", "#6fe8c8", "#ff9ad8"]
    for i, slot in enumerate(inside(8)):
        x, y = mid(slot)
        lift = -2 if i % 2 else 2
        piece(im, chamfer((x - 12, y - 12 + lift, x + 11, y + 11 + lift), 6), colours[i], "flat")
    boxes(im, inside(8), "#f8f4e8")
    back(im)
    return im


def footprints():
    im, _ = canvas()
    piece(im, rect((2, 14, 173, 127)), "#4c6b34", "leaves", bevel=False)
    piece(im, poly((2, 100), (40, 62), (120, 58), (173, 22), (173, 58), (130, 92), (52, 96), (2, 134)),
          "#a98252", "stone", bevel=False)
    title(im)
    d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate([(14, 106), (26, 100), (38, 90), (132, 66), (144, 60), (156, 46)]):
        d.rectangle((x, y + i % 2 * 6, x + 4, y + 7 + i % 2 * 6), fill="#5a4020")
        d.rectangle((x, y - 4 + i % 2 * 6, x + 1, y - 2 + i % 2 * 6), fill="#5a4020")
    purse(im)
    boxes(im, inside(6), "#8a9a6a")
    back(im)
    return im


def vault():
    """The four crates on a shelf behind a vault door."""
    im, _ = canvas()
    piece(im, chamfer((2, 2, 173, 89), 10), "#5b5e66", "stone")
    piece(im, rect((10, 33, 165, 56)), "#2a2c33", "flat")
    piece(im, rect((8, 53, 167, 60)), "#8a6436", "planks")
    title(im)
    d = ImageDraw.Draw(im)
    for x in (8, 164):
        for y in (20, 40, 64, 80):
            block(d, (x, y, x + 3, y + 3), "#d8d8d8")
    purse(im)
    boxes(im, (10, 12, 14, 16), "#b08a58")
    boxes(im, (31,), "#a8423a")
    return im


GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 11110 10001 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "E": "11111 10000 11110 10000 10000 10000 11111",
    "F": "11111 10000 11110 10000 10000 10000 10000", "G": "01110 10001 10000 10111 10001 10001 01110",
    "H": "10001 10001 11111 10001 10001 10001 10001", "I": "11111 00100 00100 00100 00100 00100 11111",
    "K": "10001 10010 11100 11000 11100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 11001 10101 10011 10011 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100", "W": "10001 10001 10001 10101 10101 11011 10001",
    "X": "10001 10001 01010 00100 01010 10001 10001",
}


def words(d, x, y, text, colour="#fff6e0"):
    """Small capitals, five pixels wide, with a drop shadow."""
    for letter in text:
        for r, row in enumerate(GLYPHS.get(letter, "").split()):
            for c, mark in enumerate(row):
                if mark == "1":
                    d.point((x + c + 1, y + r + 1), fill="#1c140c")
                    d.point((x + c, y + r), fill=colour)
        x += 6 if letter != " " else 3


# The cosmetics home, a plaque per category: two to a row, four slots wide.
PLAQUES = [("HATS", "#8c3a34"), ("TRIMS", "#4a5a78"), ("BANNERS", "#2f6a4a"), ("TAB ICONS", "#7a5a8c"),
           ("KILL FX", "#8a2c2c"), ("WIN FX", "#a8782c"), ("ENTRANCE", "#3a4a9a"), ("TRAILS", "#3f7a7a"),
           ("PETS", "#7a5230"), ("WINGS", "#5a3a8a")]


def home():
    im, _ = canvas()
    piece(im, chamfer((0, 2, 175, 126), 8), "#5a3c22", "planks")
    title(im, "#2a1a0e")
    purse(im)
    for i, (name, colour) in enumerate(PLAQUES):
        row, col = 1 + i // 2, (i % 2) * 5
        x, y = at(row * 9 + col)
        piece(im, rect((x - 3, y - 1, x + 71, y + 16)), colour, "flat")
        d = ImageDraw.Draw(im)
        box(d, row * 9 + col, "#d8c9a8")
        words(d, x + 19, y + 5, name)
    return im


def shelf(wood, inner, trim):
    """A category's page: four shelves of nine in a cabinet of its own colour."""
    im, _ = canvas()
    piece(im, chamfer((0, 2, 175, 106), 6), wood, "planks")
    piece(im, rect((3, 33, 172, 102)), inner, "wool")
    title(im)
    purse(im)
    for x in (14, 40, 130, 156):
        piece(im, oval((x, 19, x + 7, 26)), trim, "flat")
    boxes(im, range(9, 45))
    back(im)
    return im


def treasure_map():
    """Everything in one crate: three rows of nine on a chart."""
    im, _ = canvas()
    edge = [(2, 4), (173, 4), (175, 22), (172, 40), (175, 62), (172, 92), (120, 89), (64, 93),
            (3, 90), (0, 62), (3, 42), (0, 20)]
    piece(im, poly(*edge), "#d9c38e", "stone")
    title(im, "#4a3520")
    purse(im)
    boxes(im, range(9, 36), "#b79d68")
    piece(im, chamfer((2, 104, 26, 127), 5), "#8a6436", "planks")
    piece(im, chamfer((66, 104, 109, 127), 5), "#a02c24", "wool")
    boxes(im, (45,), "#d8c9a8")
    boxes(im, (49,), "#d8a23a")
    return im


FRAMES = [("Crates", vault), ("CrateRewards", treasure_map), ("KitLayoutPlain", lambda: backpack(False)), ("KitLayoutPockets", lambda: backpack(True)),
          ("KitLayoutCart", backpack_cart), ("KitContentsMenu", supply_crate), ("DrillLayoutMenu", graph_paper),
          ("SellMenu", market_scale), ("CoolerMenu", icebox), ("PurchaseMenu", receipt),
          ("CosmeticsHome", home), ("CosmeticsShields", shield_wall), ("CosmeticsDesign", easel),
          ("CosmeticsColour", palette), ("CosmeticsPatterns", swatches), ("CosmeticsTrims", mannequin),
          ("CosmeticsMaterials", jeweller), ("CosmeticsKills", lambda: shelf("#5a2a2a", "#3a1a1a", "#e8453a")), ("CosmeticsIcons", stickers),
          ("CosmeticsTrails", lambda: shelf("#2a5a5a", "#163838", "#6fe8c8")),
          ("CosmeticsHats", lambda: shelf("#6b4420", "#8c3a34", "#ffd83d")),
          ("CosmeticsWins", lambda: shelf("#8a6a2a", "#4a3814", "#fff2b0")),
          ("CosmeticsEntrances", lambda: shelf("#2a3a6a", "#161f3e", "#7dd8ff")),
          ("CosmeticsPets", lambda: shelf("#5a4030", "#4c6b34", "#ffa85a")),
          ("CosmeticsWings", lambda: shelf("#3a2a5a", "#21143a", "#c8a0ff"))]
