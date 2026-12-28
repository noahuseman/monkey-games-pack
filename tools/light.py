"""Light-theme copies of the menu panels and banners.

Every colour keeps its hue and has its lightness turned over: the near-black
panels become near-white, white lettering becomes dark, and bright accents
deepen so they still read on the pale ground.
"""
import colorsys, io, json
from PIL import Image

# Code point of a light glyph = its dark one plus this.
PANEL_SHIFT = 0xEA00 - 0xE110
BANNER_SHIFT = 0xED00 - 0xE400
SHAPE_SHIFT = 0x200


def flip(png):
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    seen = {}
    data = []
    for r, g, b, a in im.getdata():
        if (r, g, b) not in seen:
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            l = .97 - .80 * l
            if l > .7:
                s *= .6
            seen[r, g, b] = tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, l, s))
        data.append(seen[r, g, b] + (a,))
    im.putdata(data)
    out = io.BytesIO()
    im.save(out, "PNG")
    return out.getvalue()


def build(files):
    for font, prefix, shift in (("menu", "guild:font/panel_", PANEL_SHIFT),
                                ("banner", "guild:font/banner_", BANNER_SHIFT),
                                ("menu", "guild:font/shape_", SHAPE_SHIFT)):
        path = f"assets/guild/font/{font}.json"
        data = json.loads(files[path])
        extra = []
        for p in data["providers"]:
            if not p.get("file", "").startswith(prefix):
                continue
            name = p["file"].split(":", 1)[1]
            pale = name.replace("font/", "font/light_")
            files["assets/guild/textures/" + pale] = flip(files["assets/guild/textures/" + name])
            extra.append(dict(p, file="guild:" + pale, chars=[chr(ord(p["chars"][0]) + shift)]))
        data["providers"] += extra
        files[path] = json.dumps(data).encode()
