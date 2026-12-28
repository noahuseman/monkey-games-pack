"""The profile figure's glances. Menus never learn where the mouse is, so the
head works round a set of poses by the clock.

Run once to rewrite the pose models in tools/static from pose 0.
"""
import copy, json
from pathlib import Path

ROOT = Path(__file__).parent / "static/assets/guild"
NECK = [8, 16, 8]
# The body stands turned 23 degrees, so a head yaw of -23 looks straight out.
POSES = [("y", -22), ("y", -45), ("y", 0), ("y", 35), ("x", -22), ("x", 22)]
# One second each, twenty to a round: mostly back to the front between glances.
ROUND = [0, 0, 1, 1, 0, 3, 3, 2, 0, 4, 4, 0, 0, 2, 3, 0, 5, 5, 0, 1]
# Right and down from where the dialog puts it, in GUI pixels.
SHIFT = [32, -54, 0]


def is_head(element):
    """Everything above the neck, which is where the pose files turn it."""
    return element["from"][1] >= 15.4 and element["from"][1] >= NECK[1] - .6


for arm in ("wide", "slim"):
    models = ROOT / "models/item/doll"
    base = json.loads((models / f"{arm}_profile_0.json").read_text())
    head = [i for i, e in enumerate(base["elements"])
            if e.get("rotation", {}).get("origin") == NECK]
    assert len(head) >= 320, (arm, len(head))
    for n, (axis, angle) in enumerate(POSES):
        data = copy.deepcopy(base)
        for i in head:
            data["elements"][i]["rotation"] = dict(origin=NECK, axis=axis, angle=angle)
        data["display"]["gui"]["translation"] = SHIFT
        (models / f"{arm}_profile_{n}.json").write_text(json.dumps(data, separators=(",", ":")))

    item = ROOT / f"items/doll/{arm}_0.json"
    data = json.loads(item.read_text())
    model = data["model"]
    plain = model["fallback"]

    def pose(n):
        return dict(plain, model=f"guild:item/doll/{arm}_profile_{n}")

    model["fallback"] = pose(0)
    model["cases"] = [dict(when=[f"{s:02d}" for s in range(60) if ROUND[s % 20] == n], model=pose(n))
                      for n in range(1, len(POSES))]
    item.write_text(json.dumps(data, separators=(",", ":")))
    print(arm, len(head), "head faces")
