"""The duel and party screens.

Each has one background, plus small "plates" the plugin sets under whichever
slots happen to be filled, so a list of any length needs no extra art. A screen
is (image, {menu slot: drawn slot}, {menu slot: plate name}).
"""
from PIL import Image, ImageDraw, ImageFont

from shapes import at, mid, canvas, piece, rect, poly, oval, chamfer, block, box, shade

SLOT = "#8b8b8b"


def cell(col, row):
    return row * 9 + col


def boxes(im, *slots, fill=SLOT, edge=None):
    d = ImageDraw.Draw(im)
    for slot in slots:
        box(d, slot, fill, edge)


def words(im, x, y, text, colour, edge="#100c0a"):
    d = ImageDraw.Draw(im)
    font = ImageFont.load_default()
    d.fontmode = "1"
    d.text((x - d.textlength(text, font=font) // 2, y), text, font=font, fill=colour,
           stroke_width=1, stroke_fill=edge)


# Members' places round the fire, filled in this order.
RING = [cell(*p) for p in [(3, 0), (5, 0), (2, 1), (6, 1), (2, 2), (6, 2), (2, 3), (6, 3),
                           (4, 0), (3, 4), (5, 4), (4, 4), (1, 2), (7, 2)]]
MEMBERS = [10, 11, 12, 13, 14, 15, 16, 19, 20, 21, 22, 23, 24, 25]
KITS = [10, 11, 12, 13, 14, 15, 16, 19, 20, 21, 22, 23, 24, 25, 28, 29, 30, 31, 32, 33, 34]
DRAFT = list(KITS) + [37, 38, 39, 40, 41, 42, 43]


def duels():
    im, _ = canvas()
    shield = [(14, 6), (161, 6), (161, 78), (136, 114), (88, 137), (39, 114), (14, 78)]
    piece(im, poly(*shield), "#8a8f99", "stone")
    piece(im, poly((20, 12), (85, 12), (85, 130), (43, 109), (20, 76)), "#4a6fa8", "wool")
    piece(im, poly((90, 12), (155, 12), (155, 76), (132, 109), (90, 130)), "#a83a32", "wool")
    piece(im, rect((84, 8, 91, 134)), "#c9a23a", "flat")
    for slot in (20, 24):
        x, y = mid(slot)
        piece(im, oval((x - 17, y - 17, x + 16, y + 16)), "#c9a23a", "stone")
    boxes(im, 20, 24)
    words(im, 52, 18, "UNRANKED", "#e8f0ff")
    words(im, 124, 18, "RANKED", "#ffe9a8")
    return im, {11: 20, 15: 24}, {}


def queue(ranked):
    im, _ = canvas()
    cloth = "#7a2620" if ranked else "#24446e"
    piece(im, rect((2, 14, 173, 137)), "#3c3f46", "stone")
    piece(im, rect((0, 2, 175, 15)), "#8b8e96", "stone", seed=5)
    for x in (0, 166):
        piece(im, rect((x, 14, x + 9, 137)), "#8b8e96", "stone", seed=x + 1)
    piece(im, rect((2, 100, 173, 137)), "#6b5134", "planks")
    words(im, 88, 3, "RANKED QUEUE" if ranked else "UNRANKED QUEUE", "#ffffff", cloth)
    d = ImageDraw.Draw(im)
    for y in (16, 52):
        block(d, (10, y - 1, 165, y + 1), "#4a3320")
    boxes(im, 45, 49, 53)
    slots, plates = {50: 45, 51: 49, 52: 53}, {}
    for i, (row, col) in enumerate((r, c) for r in (1, 3) for c in (4, 3, 5, 2, 6, 1, 7, 0, 8)):
        slots[i] = cell(col, row)
        plates[i] = "red" if ranked else "blue"
    return im, slots, plates


def fighter(im, x, shirt, flip):
    way = -1 if flip else 1
    piece(im, rect((x - 6, 40, x + 5, 51)), "#c69272", "flat")
    piece(im, rect((x - 8, 52, x + 7, 77)), shirt, "wool")
    piece(im, rect((x - 8, 78, x - 1, 97)), "#33405e", "flat")
    piece(im, rect((x, 78, x + 7, 97)), "#33405e", "flat")
    d = ImageDraw.Draw(im)
    block(d, (x + way * 2 - 1, 44, x + way * 2, 45), "#20140c", "#20140c")
    # The sword arm, reaching towards the other side.
    for k in range(9):
        px, py = x + way * (8 + 2 * k), 62 - 2 * k
        block(d, (px - 1, py - 1, px + 2, py + 2), "#dfe8f2" if k > 2 else "#6b4a2a")


def duel_setup():
    im, _ = canvas()
    piece(im, chamfer((2, 4, 173, 137), 14), "#4b4038", "stone")
    piece(im, chamfer((27, 36, 148, 104), 8), "#b79d68", "stone", seed=8)
    fighter(im, 54, "#2f7f86", False)
    fighter(im, 121, "#8c3a34", True)
    words(im, 88, 66, "VS", "#ffd83d")
    boxes(im, 45, 49, 53)
    ring = [(2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (7, 1), (8, 2), (7, 3), (6, 4), (5, 4),
            (4, 4), (3, 4), (2, 4), (1, 3), (0, 2), (1, 1), (1, 0), (7, 0), (1, 4), (7, 4)]
    slots, plates = {47: 45, 49: 49, 51: 53}, {}
    for i, (col, row) in enumerate(ring):
        slots[i] = cell(col, row)
        plates[i] = "disc"
    return im, slots, plates


def lengths():
    im, _ = canvas()
    piece(im, rect((2, 22, 173, 137)), "#57534f", "stone")
    for i, x in enumerate(range(2, 160, 26)):
        piece(im, rect((x, 12, x + 17, 25)), "#6b6661", "stone", seed=i)
    words(im, 88, 26, "HOW LONG?", "#ffe9a8")
    boxes(im, 45)
    slots, plates = {18: 45, 26: 49}, {26: "brazier"}
    for i in range(7):
        slots[10 + i] = 19 + i
        plates[10 + i] = "torch"
    return im, slots, plates


def camp_ground():
    im, _ = canvas()
    piece(im, oval((2, 2, 173, 139)), "#4c6b34", "leaves", bevel=False)
    piece(im, oval((30, 20, 145, 122)), "#8a6b45", "stone", bevel=False, seed=9)
    return im


def fire_ring(im, lit):
    for i, (x, y) in enumerate([(70, 78), (78, 84), (90, 85), (100, 80), (68, 68), (102, 68)]):
        piece(im, rect((x - 4, y - 3, x + 5, y + 4)), "#77767a", "stone", seed=i)
    piece(im, poly((68, 76), (72, 70), (108, 80), (104, 86)), "#5a3c22", "planks")
    piece(im, poly((104, 70), (108, 76), (72, 86), (68, 80)), "#6b4a2a", "planks")
    if lit:
        piece(im, poly((74, 76), (80, 48), (86, 62), (90, 36), (98, 60), (102, 76), (88, 82)), "#e8641e", "flat")
        piece(im, poly((80, 76), (84, 58), (89, 66), (92, 52), (96, 76), (88, 80)), "#ffc43d", "flat")
    else:
        piece(im, rect((78, 72, 97, 79)), "#3a3634", "stone")


def party():
    im = camp_ground()
    fire_ring(im, True)
    boxes(im, 0, fill="#7a5a34")
    boxes(im, 8, fill="#7a2620")
    boxes(im, 46, 48, 50, 52)
    slots = {4: 0, 40: 8, 28: 46, 30: 48, 32: 50, 34: 52}
    plates = {}
    for menu, drawn in zip(MEMBERS, RING):
        slots[menu], plates[menu] = drawn, "stump"
    return im, slots, plates


def party_none():
    im = camp_ground()
    fire_ring(im, False)
    boxes(im, 22, fill="#3f7a2a")
    words(im, 88, 40, "START A CAMP", "#ffffff")
    slots, plates = {40: 22}, {}
    # The middle is where a new fire starts, so invitations sit round it.
    for menu, drawn in zip(MEMBERS, RING):
        slots.setdefault(menu, drawn)
        plates[menu] = "stump"
    return im, slots, plates


def party_duel():
    im, _ = canvas()
    piece(im, rect((2, 108, 173, 137)), "#4c6b34", "leaves", bevel=False)
    for left, colour in ((2, "#8c3a34"), (115, "#2f5f9a")):
        piece(im, poly((left, 112), (left + 29, 34), (left + 58, 112)), colour, "wool")
        piece(im, poly((left + 18, 112), (left + 29, 74), (left + 40, 112)), "#231712", "flat")
        d = ImageDraw.Draw(im)
        block(d, (left + 28, 20, left + 30, 34), "#6b4a2a")
        block(d, (left + 31, 20, left + 42, 27), colour)
    piece(im, rect((28, 6, 147, 19)), "#a8804c", "planks")
    words(im, 88, 7, "PICK A RIVAL", "#ffffff")
    boxes(im, 45)
    spots = [(c, r) for r in (1, 2, 3, 4) for c in (4, 3, 5)] + [(4, 5)]
    slots, plates = {36: 45}, {}
    for menu, (col, row) in zip(MEMBERS, spots):
        slots[menu], plates[menu] = cell(col, row), "stump"
    # "Nobody else here" takes the first place.
    slots[22] = cell(4, 1)
    return im, slots, plates


def party_kits():
    im, _ = canvas()
    piece(im, chamfer((4, 4, 171, 84), 18), "#8a5a2c", "planks")
    piece(im, rect((2, 80, 173, 137)), "#6b4420", "planks", seed=4)
    for x in (8, 160):
        piece(im, rect((x, 8, x + 7, 137)), "#5b5e66", "stone", seed=x)
    piece(im, rect((76, 80, 99, 99)), "#d8b23a", "flat")
    words(im, 88, 7, "CAMP CHEST", "#ffe9a8")
    boxes(im, 45)
    slots, plates = {36: 45}, {}
    for menu in KITS:
        slots[menu], plates[menu] = menu, "crate"
    return im, slots, plates


def draft():
    im, _ = canvas()
    piece(im, chamfer((2, 2, 173, 137), 8), "#6b4a2a", "planks")
    piece(im, rect((10, 31, 165, 106)), "#2f5a46", "wool")
    for x, y in ((6, 6), (162, 6), (6, 126), (162, 126)):
        piece(im, rect((x, y, x + 7, y + 7)), "#c9a23a", "flat")
    boxes(im, 4, fill="#d8b23a")
    boxes(im, 47, 49, 51)
    words(im, 23, 110, "GAME 1", "#ffffff")
    words(im, 88, 126, "GAME 2", "#ffffff")
    words(im, 152, 110, "BANS", "#ff8a7a")
    slots, plates = {4: 4, 47: 47, 49: 49, 51: 51}, {}
    for menu in DRAFT:
        slots[menu], plates[menu] = menu, "tablet"
    return im, slots, plates


def summary():
    im, _ = canvas()
    ragged = [(12, 14), (163, 14), (163, 122)]
    ragged += [(x, 122 + (14 if i % 2 else 4)) for i, x in enumerate(range(150, 20, -13))]
    ragged += [(12, 126)]
    piece(im, poly(*ragged), "#d9c38e", "stone")
    for y in (3, 15):
        piece(im, chamfer((4, y - 2, 171, y + 9), 4), "#b39a63", "planks", seed=y)
    words(im, 88, 6, "MATCH SUMMARY", "#ffffff")
    words(im, 45, 52, "WINNER", "#7dff6a")
    words(im, 131, 52, "DEFEATED", "#ff8a7a")
    d = ImageDraw.Draw(im)
    for y in (100, 108, 116):
        block(d, (30, y, 146, y + 1), "#8a7246", "#8a7246")
    boxes(im, 13, 29, 33, 49)
    return im, {4: 13, 20: 29, 24: 33, 49: 49}, {}


SCREENS = [("DuelsMenu", duels), ("QueueRanked", lambda: queue(True)), ("QueueUnranked", lambda: queue(False)),
           ("DuelSetupMenu", duel_setup), ("LengthMenu", lengths), ("Party", party), ("PartyNone", party_none),
           ("PartyDuel", party_duel), ("PartyKits", party_kits), ("SkillDraftMenu", draft),
           ("MatchSummary", summary)]


# ------------------------------------------------------------ plates
#
# A plate is drawn with its top left three pixels up and left of the slot's icon.

def plate(width, height):
    return Image.new("RGBA", (width, height), (0, 0, 0, 0))


def slot_in(im, fill=SLOT):
    """The sunken slot, three pixels in from the plate's corner."""
    d = ImageDraw.Draw(im)
    d.rectangle((1, 1, 20, 20), outline="#100c0a")
    d.rectangle((2, 2, 19, 19), fill=fill)
    d.line((2, 2, 18, 2), fill=shade(fill, -45))
    d.line((2, 2, 2, 18), fill=shade(fill, -45))
    d.line((3, 19, 19, 19), fill=shade(fill, 60))
    d.line((19, 3, 19, 19), fill=shade(fill, 60))


def banner(colour, light):
    im = plate(18, 34)
    d = ImageDraw.Draw(im)
    d.polygon([(1, 0), (16, 0), (16, 33), (9, 27), (8, 27), (1, 33)], fill=colour, outline="#100c0a")
    d.line((3, 1, 3, 29), fill=light)
    d.line((14, 1, 14, 29), fill=light)
    d.rectangle((1, 2, 16, 19), fill="#8b8b8b", outline="#100c0a")
    return im


def disc():
    im = plate(22, 22)
    d = ImageDraw.Draw(im)
    d.polygon([(5, 0), (16, 0), (21, 5), (21, 16), (16, 21), (5, 21), (0, 16), (0, 5)],
              fill="#9a9288", outline="#100c0a")
    slot_in(im)
    return im


def stump():
    im = plate(22, 22)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 14, 21, 21), fill="#6b4a2a", outline="#100c0a")
    for x in (5, 10, 15):
        d.line((x, 16, x, 20), fill="#4a3018")
    slot_in(im, "#b08a58")
    return im


def crate():
    im = plate(22, 22)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 21, 21), fill="#a8804c", outline="#100c0a")
    slot_in(im, "#7a5a34")
    return im


def tablet(cracked):
    im = plate(18, 18)
    d = ImageDraw.Draw(im)
    if not cracked:
        d.rectangle((0, 0, 17, 17), fill="#8f9096", outline="#2a2a2e")
        d.rectangle((2, 2, 15, 15), fill="#a9abb2")
        d.line((2, 2, 15, 2), fill="#c8cad0")
        return im
    d.rectangle((0, 0, 17, 17), outline="#ff3b2f")
    for line in ([(1, 3), (5, 6), (4, 10), (8, 13), (7, 16)], [(16, 2), (12, 5), (13, 9), (10, 12)],
                 [(5, 6), (10, 4), (12, 1)], [(8, 13), (13, 14), (16, 16)]):
        d.line([(x, y) for x, y in line], fill="#ff3b2f", width=2)
    return im


def torch():
    im = plate(22, 52)
    d = ImageDraw.Draw(im)
    d.rectangle((9, 24, 12, 48), fill="#7a5230", outline="#100c0a")
    d.rectangle((7, 48, 14, 51), fill="#5b5e66", outline="#100c0a")
    d.polygon([(11, 25), (7, 33), (11, 37), (15, 33)], fill="#ff8a1e")
    d.polygon([(11, 28), (9, 33), (11, 35), (13, 33)], fill="#ffd83d")
    slot_in(im, "#7a5a34")
    return im


def brazier():
    im = plate(22, 30)
    d = ImageDraw.Draw(im)
    d.polygon([(0, 16), (21, 16), (17, 25), (4, 25)], fill="#c9a23a", outline="#100c0a")
    d.rectangle((7, 25, 14, 29), fill="#8a6a22", outline="#100c0a")
    slot_in(im, "#d8b23a")
    return im


PLATES = {"red": lambda: banner("#8c2a24", "#d8b23a"), "blue": lambda: banner("#2b4f86", "#dfe8f2"),
          "disc": disc, "stump": stump, "crate": crate, "tablet": lambda: tablet(False),
          "crack": lambda: tablet(True), "torch": torch, "brazier": brazier}
