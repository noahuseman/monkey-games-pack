"""Pixel art given real depth: each row of like-thickness pixels is a block.

Every face takes its colour straight from the pixel it stands on, so the art
looks the same head on and has sides when it turns.
"""


def runs(depth):
    """Horizontal runs of pixels that share a front and back."""
    out = []
    for y in sorted({y for _, y in depth}):
        xs = sorted(x for x, row in depth if row == y)
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == prev + 1 and depth[x, y] == depth[start, y]:
                prev = x
                continue
            out.append((start, prev, y, depth[start, y]))
            start = prev = x
    return out


def covered(depth, cells, z):
    """Whether every neighbouring pixel is at least as thick, so a side never shows."""
    return all(c in depth and depth[c][0] <= z[0] and depth[c][1] >= z[1] for c in cells)


def elements(depth, size):
    """depth maps (x, y) to (z0, z1) in model units; size is the texture's width."""
    px = 16 / size
    out = []
    for x0, x1, y, z in runs(depth):
        u0, u1, v0, v1 = x0 * px, (x1 + 1) * px, y * px, (y + 1) * px
        faces = dict(north=[u1, v0, u0, v1], south=[u0, v0, u1, v1])
        row = range(x0, x1 + 1)
        if not covered(depth, [(x, y - 1) for x in row], z):
            faces["up"] = [u0, v0, u1, v1]
        if not covered(depth, [(x, y + 1) for x in row], z):
            faces["down"] = [u0, v0, u1, v1]
        if not covered(depth, [(x0 - 1, y)], z):
            faces["west"] = [u0, v0, u0 + px, v1]
        if not covered(depth, [(x1 + 1, y)], z):
            faces["east"] = [u1 - px, v0, u1, v1]
        out.append({"from": [u0, 16 - v1, round(z[0], 3)], "to": [u1, 16 - v0, round(z[1], 3)],
                    "faces": {f: {"uv": uv, "texture": "#t"} for f, uv in faces.items()}})
    return out


def model(texture, depth, size, gui=None):
    data = dict(textures=dict(t=texture, particle=texture), elements=elements(depth, size), gui_light="front")
    if gui:
        data["display"] = dict(gui=gui)
    return data


def puffed(im):
    """Depth for an icon: thin at its edge and fuller towards the middle."""
    w, h = im.size
    px = im.load()
    filled = {(x, y) for x in range(w) for y in range(h) if px[x, y][3]}
    inner, depth, half = set(filled), {}, (1.0, 1.6, 2.2)
    for k in range(3):
        for x, y in inner:
            depth[x, y] = (8 - half[k], 8 + half[k])
        inner = {(x, y) for x, y in inner
                 if all(n in inner for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))}
    return depth


# Turned a little in a menu slot, so the thickness shows.
ICON_GUI = dict(rotation=[14, -28, 0], translation=[0, 0, 0], scale=[0.95, 0.95, 0.95])
