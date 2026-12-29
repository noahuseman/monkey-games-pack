"""Verity, the owner's bridging block, on a block state of its own.

It is handed out as a brown mushroom block in a face pattern the game never
generates, so only that one state wears the art and yellow concrete (and every
ordinary mushroom block) stays as it is. The server needs
block-updates.disable-mushroom-block-updates in paper-global.yml.
"""
import json, os, zipfile
from pathlib import Path

archive = Path(__file__).resolve().parent.parent / "monkeygames-pack.zip"
source = Path(__file__).resolve().parent / "verity.png"
STATE = {"down": "true", "up": "false", "north": "true", "south": "false", "east": "true", "west": "false"}
FACES = {"north": {}, "east": {"y": 90}, "south": {"y": 180}, "west": {"y": 270},
         "up": {"x": 270}, "down": {"x": 90}}
OPPOSITE = {"true": "false", "false": "true"}


def dumps(value):
    return json.dumps(value, separators=(",", ":")).encode()


def build(files):
    files.pop("assets/minecraft/textures/block/yellow_concrete.png", None)
    files["assets/guild/textures/block/verity.png"] = source.read_bytes()
    files["assets/guild/models/block/verity.json"] = dumps(
        {"parent": "minecraft:block/cube_all", "textures": {"all": "guild:block/verity"}})
    files["assets/guild/items/block/verity.json"] = dumps(
        {"model": {"type": "minecraft:model", "model": "guild:block/verity"}})
    # The vanilla faces for every state except Verity's, then Verity's cube.
    other = {"OR": [{face: OPPOSITE[value]} for face, value in STATE.items()]}
    parts = []
    for face, turn in FACES.items():
        for value, model in (("true", "brown_mushroom_block"), ("false", "mushroom_block_inside")):
            apply = {"model": f"minecraft:block/{model}", **turn}
            if turn and value == "true":
                apply["uvlock"] = True
            parts.append({"when": {"AND": [{face: value}, other]}, "apply": apply})
    parts.append({"when": {"AND": [{f: v} for f, v in STATE.items()]},
                  "apply": {"model": "guild:block/verity"}})
    files["assets/minecraft/blockstates/brown_mushroom_block.json"] = dumps({"multipart": parts})


if __name__ == "__main__":
    with zipfile.ZipFile(archive) as z:
        files = {n: z.read(n) for n in z.namelist()}
    build(files)
    temp = archive.with_suffix(".tmp")
    with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items():
            z.writestr(zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)), b, compress_type=zipfile.ZIP_DEFLATED)
    os.replace(temp, archive)
