"""Draws the Hostile Takeover items (phone, cash, project, disks) into the pack."""
import io, json, os, shutil, zipfile
from pathlib import Path
from PIL import Image

archive = Path(__file__).resolve().parent.parent / "monkeygames-pack.zip"
# 16x16 like the vanilla items: a dark outline in each material's own colour,
# light from the top left, a handful of shades and hard pixels only.

PHONE = ({
    "o": "1b1d24", "d": "343844", "m": "4d5362", "l": "727a8c", "h": "9aa2b4",
    "s": "1f5c34", "g": "4cc86a", "G": "a8f0b4", "k": "c9ccd6", "K": "878b98",
    "r": "c8423a", "R": "7e231f",
}, [
    "..........oo....",
    "..........hlo...",
    "..........lmo...",
    "....ooooooomo...",
    "...ohhhhhllmmo..",
    "...ohssssssmdo..",
    "...olsGGgggsdo..",
    "...olsGggggsdo..",
    "...olssssssmdo..",
    "...olmmmmmmmdo..",
    "...olkKmkKmkKo..",
    "...olmmmmmmmdo..",
    "...olkKmkKmkKo..",
    "...olmmrrRmmdo..",
    "...omddddddddo..",
    "....oooooooooo..",
])

CASH = ({
    "o": "17361c", "d": "2f6b35", "m": "4c9a4c", "l": "7cc46c", "h": "b6e69a",
    "w": "f4ecc8", "W": "cdbf8c", "b": "6e5f34",
}, [
    "................",
    "................",
    "......ooooooooo.",
    ".....ohhhwwhhlo.",
    "....ohmmlwwmmlo.",
    "...ohmldwwmmlmo.",
    "..ohmmdwwdmmmlo.",
    ".ohhhhwwhhhhlodo",
    ".oooooWWooooooho",
    ".ollllWWllllmomo",
    ".oooooWWooooooho",
    ".ollllWWllllmomo",
    ".oooooWWoooooodo",
    ".oddddbbddddddoo",
    ".oooooooooooooo.",
    "................",
])

PROJECT = ({
    "o": "3f2708", "d": "8a5a1c", "m": "bd8430", "l": "dca84c", "h": "f2cc7c",
    "p": "f6f2e2", "P": "c9c3ac", "t": "8a8676", "r": "c23a30", "R": "7a1c18", "q": "ee8478",
}, [
    "................",
    ".oooooo.........",
    ".ohhhhlo........",
    ".ohmmmmooooooo..",
    ".ohppppppppppPo.",
    ".ohpttttttttpPo.",
    ".ohppppppppppPo.",
    "oooooooooooooooo",
    "ohhhhhhhhhhhhhdo",
    "ohllllllllllllmo",
    "olllllllloRRollo",
    "ollllllloRqrRomo",
    "olmmmmmmoRrrRomo",
    "ommmmmmmmoRRommo",
    "odddddddddddddmo",
    ".oooooooooooooo.",
])

DISK = ({
    "o": "12141a", "d": "262a36", "m": "3a4052", "l": "5a627a", "s": "c4c8d4",
    "S": "8c92a2", "w": "ffffff", "p": "eee8d6", "P": "c4bda6", "k": "1c1c24",
}, [
    "................",
    ".oooooooooooo...",
    ".olmsssssssSmo..",
    ".olmswsskksSmmo.",
    ".olmswsskksSmdo.",
    ".olmsSSSSSSSmdo.",
    ".olmmmmmmmmmmdo.",
    ".olCCCCCCCCCCdo.",
    ".olpppppppppPdo.",
    ".olpppppppppPdo.",
    ".olpppppppppPdo.",
    ".olpppppppppPdo.",
    ".olpppppppppPdo.",
    ".olpppppppppPdo.",
    ".oddddddddddddo.",
    "..oooooooooooo..",
])

GUN = {"o": "101116", "d": "2b2e36", "m": "454a56", "l": "6a7180", "h": "949cab",
       "w": "6e4a2a", "W": "4a3019", "b": "c9a227", "B": "8a6c12",
       "p": "f4f1e8", "P": "cbc6b4", "r": "c23a30"}

PISTOL = (GUN, [
    "................",
    "................",
    "................",
    "................",
    ".oooooooooooooo.",
    ".ohhhhhhhhhhhhlo",
    ".olllllllllllldo",
    ".oddddddddddddo.",
    "..ommmooooooooo.",
    "..omdo.od.o.....",
    "..owwo..o.o.....",
    ".owwWo.ooo......",
    ".owWWo..........",
    ".owWWo..........",
    ".ooooo..........",
    "................",
])

RIFLE = (GUN, [
    "................",
    "................",
    "............oo..",
    "...........ohlo.",
    "..........ohldo.",
    ".........ohldo..",
    "........ohldo...",
    ".....ooohldo....",
    "....ohhhldoo....",
    "...ohldddomdo...",
    "..owwoooo.omo...",
    ".owwwo....ooo...",
    "owwWWo..........",
    "owWWo...........",
    ".ooo............",
    "................",
])

PISTOL_MAG = (GUN, [
    "................",
    "................",
    "................",
    ".....oooooo.....",
    ".....obbbBo.....",
    ".....oooooo.....",
    ".....ohmmdo.....",
    ".....ohmmdo.....",
    "......ohmmdo....",
    "......ohmmdo....",
    "......ohmmdo....",
    "......oooooo....",
    "......olllllo...",
    "......ooooooo...",
    "................",
    "................",
])

RIFLE_MAG = (GUN, [
    "................",
    "...oooooo.......",
    "...obbbBo.......",
    "...oooooo.......",
    "...ohmmdo.......",
    "...ohmmdo.......",
    "...ohmmdo.......",
    "....ohmmdo......",
    "....ohmmdo......",
    ".....ohmmdo.....",
    "......ohmmdo....",
    ".......ohmmdo...",
    "........ohmmdo..",
    ".........ooooo..",
    "................",
    "................",
])

BANDAGE = (GUN, [
    "................",
    "................",
    ".....oooooo.....",
    "...ooppppppoo...",
    "..opppPPPPpppo..",
    "..opPPooooPPpo..",
    ".oppPorrrrorppo.",
    ".oppPorpprorppo.",
    ".oppPorpprorppo.",
    "..opPPooooPPpo..",
    "..opppPPPPpppPo.",
    "...ooppppppooPo.",
    ".....oooooo.oPPo",
    ".............oo.",
    "................",
    "................",
])

LETTERS = {"A": [".kk.", "k..k", "kkkk", "k..k", "k..k"],
           "B": ["kkk.", "k..k", "kkk.", "k..k", "kkk."]}


def draw(art, extra=None):
    palette, rows = art
    palette = {**palette, **(extra or {})}
    assert len(rows) == 16 and all(len(r) == 16 for r in rows)
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                img.putpixel((x, y), tuple(bytes.fromhex(palette[c])) + (255,))
    return img


def disk(letter, accent):
    img = draw(DISK, {"C": accent})
    for y, row in enumerate(LETTERS[letter]):
        for x, c in enumerate(row):
            if c != ".":
                img.putpixel((6 + x, 9 + y), (28, 28, 36, 255))
    return img


def items():
    return {"phone": draw(PHONE), "cash": draw(CASH), "project": draw(PROJECT),
            "disk_alpha": disk("A", "3c78dc"), "disk_beta": disk("B", "dc6e32"),
            "pistol": draw(PISTOL), "rifle": draw(RIFLE), "pistol_mag": draw(PISTOL_MAG),
            "rifle_mag": draw(RIFLE_MAG), "bandage": draw(BANDAGE)}


def build(files):
    """Add the items to the pack being assembled (menu_pack.py calls this)."""
    for name, img in items().items():
        png = io.BytesIO()
        img.save(png, "PNG")
        files[f"assets/guild/textures/item/takeover/{name}.png"] = png.getvalue()
        files[f"assets/guild/models/item/takeover/{name}.json"] = json.dumps(
            {"parent": "minecraft:item/generated", "textures": {"layer0": f"guild:item/takeover/{name}"}},
            separators=(",", ":")).encode()
        files[f"assets/guild/items/takeover/{name}.json"] = json.dumps(
            {"model": {"type": "minecraft:model", "model": f"guild:item/takeover/{name}"}},
            separators=(",", ":")).encode()


if __name__ == "__main__":
    # Adds to the built pack without rebuilding everything else.
    with zipfile.ZipFile(archive) as z:
        files = {n: z.read(n) for n in z.namelist()}
    build(files)
    temp = archive.with_suffix(".tmp")
    with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items():
            z.writestr(zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)), b, compress_type=zipfile.ZIP_DEFLATED)
    os.replace(temp, archive)
    if "PREVIEW" in os.environ:
        sheet = Image.new("RGBA", (len(items()) * 128, 128), (139, 139, 139, 255))
        for i, img in enumerate(items().values()):
            sheet.alpha_composite(img.resize((128, 128), Image.NEAREST), (i * 128, 0))
        sheet.save(os.environ["PREVIEW"])
