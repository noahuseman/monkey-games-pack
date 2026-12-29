"""Rebuild the scoped menu font and sounds, preserving the rest of the server pack."""
from pathlib import Path
import io, json, zipfile
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
archive = root.parent / "monkeygames-pack.zip"
with zipfile.ZipFile(archive) as z:
    files = {n:z.read(n) for n in z.namelist() if not n.startswith("assets/guild/")}

# Old-style overrides of vanilla items. Modern clients ignore the overrides and
# read the rest, which names textures that do not exist, so the real icon is lost.
for n in ("chest", "lily_pad"):
    files.pop(f"assets/minecraft/models/item/{n}.json", None)

# Title origin (8,6), bitmap baseline y=13. Slots begin at x=8,y=18.
providers = [{"type":"space","advances":{"\ue100":-8,"\ue101":-169,"\ue102":222,**{chr(0xF000+bit):1<<bit for bit in range(9)},**{chr(0xF010+bit):-(1<<bit) for bit in range(9)}}}]
themes = [
    ("174143","57e5bc","ffd275"), ("482536","ff8463","ffcf73"),
    ("163858","62dafe","baffda"), ("372659","c39bff","ffcf64"),
    ("302f46","ffd264","78e1cd")]
import random, wardrobe
wardrobe.build(files)
import hats
hats.build(files)
import emblems, companions
emblems.build(files)
companions.build(files)
import doll
doll.build(files)

# A font glyph wider than 256px cannot be placed in the game's font atlas and
# never draws, which is why the wordmark was missing.
LOGO="assets/minecraft/textures/font/monkeygames.png"
logo=Image.open(io.BytesIO(files[LOGO])).convert("RGBA")
if max(logo.size)>240:
    logo=logo.crop(logo.getbbox()); logo.thumbnail((240,96),Image.LANCZOS)
    out=io.BytesIO(); logo.save(out,"PNG"); files[LOGO]=out.getvalue()

# Frames of the wordmark with a glint crossing it; the server steps through them.
logo=Image.open(io.BytesIO(files[LOGO])).convert("RGBA")
extra=[]
for f in range(1,9):
    frame=logo.copy(); px=frame.load()
    centre=(logo.width+logo.height)*f/9
    for y in range(logo.height):
        for x in range(logo.width):
            r,g,b,a=px[x,y]
            gap=abs(x+y-centre)
            if a and gap<18:
                k=.75*(1-gap/18)
                px[x,y]=(int(r+(255-r)*k),int(g+(255-g)*k),int(b+(255-b)*k),a)
    out=io.BytesIO(); frame.save(out,"PNG")
    files[f"assets/minecraft/textures/font/monkeygames_{f}.png"]=out.getvalue()
    extra.append(chr(0xE000+f))
for name in ("default","monkeygames"):
    path=f"assets/minecraft/font/{name}.json"
    font=json.loads(files[path])
    font["providers"]=[p for p in font["providers"] if not p.get("file","").startswith("minecraft:font/monkeygames_")]
    wordmark=next(p for p in font["providers"] if p.get("file")=="minecraft:font/monkeygames.png")
    font["providers"]+=[dict(wordmark,file=f"minecraft:font/monkeygames_{f}.png",chars=[c]) for f,c in enumerate(extra,1)]
    files[path]=json.dumps(font,separators=(",",":")).encode()

# A spinning coin for the Guild Coin counters.
strip=Image.new("RGBA",(16,16*8),(0,0,0,0))
for f,w in enumerate([12,10,6,2,6,10,12,12]):
    im=Image.new("RGBA",(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
    left=8-w//2
    d.ellipse((left,2,left+w-1,13),fill="#ffcb3d",outline="#8a5a00")
    if w>4: d.ellipse((left+2,4,left+w-3,11),outline="#c98d0c")
    if f in (0,7): d.line((5 if f==0 else 9,4,5 if f==0 else 9,6),fill="#fff6c2")
    strip.paste(im,(0,16*f))
out=io.BytesIO(); strip.save(out,"PNG")
files["assets/guild/textures/item/coin.png"]=out.getvalue()
files["assets/guild/textures/item/coin.png.mcmeta"]=json.dumps({"animation":{"frametime":2}}).encode()

# Animated medals for the top three: a light sweeps across the metal.
for metal,(edge,face,shine) in {"gold":("#8a5a00","#ffcb3d","#fff6c2"),
        "silver":("#5b6775","#d6e4f0","#ffffff"),"copper":("#6e3a1c","#e08a4e","#ffd9bd")}.items():
    frames=12
    strip=Image.new("RGBA",(16,16*frames),(0,0,0,0))
    for f in range(frames):
        im=Image.new("RGBA",(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
        d.polygon([(3,0),(6,0),(9,6),(6,6)],fill="#d8453a"); d.polygon([(12,0),(9,0),(6,6),(9,6)],fill="#3a7bd8")
        d.ellipse((2,4,13,15),fill=face,outline=edge); d.ellipse((4,6,11,13),outline=edge)
        d.polygon([(8,7),(9,9),(7,9)],fill=shine); d.rectangle((6,9,9,10),fill=shine); d.point([(7,11),(8,11)],fill=shine)
        for y in range(4,16):
            x=f*3-8+(15-y)//2
            for dx in (0,1):
                if 0<=x+dx<16 and im.getpixel((x+dx,y))[3]: im.putpixel((x+dx,y),(255,255,255,255))
        strip.paste(im,(0,16*f))
    out=io.BytesIO(); strip.save(out,"PNG")
    files[f"assets/guild/textures/item/medal_{metal}.png"]=out.getvalue()
    files[f"assets/guild/textures/item/medal_{metal}.png.mcmeta"]=json.dumps({"animation":{"frametime":2}}).encode()
for idx,screen in enumerate((root/"screens.txt").read_text().splitlines()):
    rng=random.Random(screen)
    colors=themes[2 if any(t in screen for t in ["Fish","Sell","Cooler","Shop","Quest","Upgrade","Price"]) else
                  4 if "Leaderboard" in screen or "Stats" in screen else
                  1 if any(t in screen for t in ["Kit","Duel","Queue","Draft"]) else
                  3 if "Party" in screen or "Wardrobe" in screen else 0]
    editable=screen in {"SellMenu","CoolerMenu","KitLayoutMenu","KitLayoutPlain","DrillLayoutMenu","KitContentsMenu"}
    # Only these keep the viewer's own inventory on show underneath.
    keeps=screen in {"SellMenu","CoolerMenu","KitLayoutMenu","KitContentsMenu"}

    dark,light,gold = ["#"+v for v in colors]
    for rows in range(1,7):
        h = rows*18+(114 if keeps else 22)
        im = Image.new("RGB",(176,h),"#090e1b")
        d = ImageDraw.Draw(im)
        def box(x,y,w,t,c): d.rectangle((x,y,x+w-1,y+t-1),fill=c)
        box(1,1,174,h-2,dark)
        box(3,3,170,h-6,"#111827")
        box(4,3,168,12,dark)
        box(4,3,2,12,light)
        box(8,15,160,1,light)
        # Pixel monkey crest, round ears and a gold crown.
        for y,line in enumerate(["...x.x.x...","...xxxxx...","..bbbbbbb..","bbbyyyyybbb","bbyyyyyyybb","bbyoyyyoybb",".byyyyyyyb.","..byoooyb..","...bbbbb..."]):
            for x,c in enumerate(line):
                if c!='.': box(158+x,5+y,1,1,dict(x=gold,b="#a66439",y="#ffdb98",o="#161122")[c])
        for x in (0,170):
            for y in (0,h-6):
                box(x,y,6,6,dark);box(x+1,y+1,4,4,light);box(x+2,y+2,2,2,"#131723")
        def slot(x,y,focused):
            box(x-1,y-1,18,18,"#0c1120")
            box(x,y,16,16,dark if focused else "#263349")
            box(x+1,y+1,14,14,"#182335" if not focused else "#202c3b")
            box(x+2,y+15,12,1,light if focused else "#35465c")
        # A continuous landscape behind the controls, with a unique skyline per screen.
        base=18*rows
        for y in range(16,base+18):
            factor=(y-16)/(base+2)
            rgb=tuple(int(v*(.42+.57*factor)) for v in bytes.fromhex(colors[0]))
            box(4,y,168,1,rgb)
        for _ in range(rows*6):
            box(rng.randrange(6,170),rng.randrange(17,base+12),1,1,rng.choice([light,dark,gold]))
        mx=rng.randrange(22,154)
        for i,w in enumerate([6,10,12,14,14,14,14,12,10,6]):
            box(mx-w//2,base-3+i,w,1,gold if i<6 else light)
        for layer in range(2):
            y=base+6+5*layer
            for x in range(4,172,2):
                y=min(base+15,max(base-3+layer*7,y+rng.choice([-2,-1,0,1,2])))
                box(x,y,2,base+18-y,["#1a2336","#0b1422"][layer])
        if "Leaderboard" in screen:
            for x,hp in [(57,8),(79,15),(101,5)]:
                box(x,base+17-hp,18,hp,dark)
                box(x,base+17-hp,18,1,gold)
        for r in range(rows if editable else 0):
            for col in range(9):
                slot(8+18*col,18+18*r,screen.startswith("KitLayout") and r in (3,5))
        base=18*rows
        if keeps: box(7,base+18,162,11,light)
        for i in range(5):
            box(143+5*i,base+19,2,9,dark)
            box(145+5*i,base+19,1,5,dark)
        for r in range(4 if keeps else 0):
            for col in range(9):
                slot(8+18*col,base+31+18*r+(4 if r==3 else 0),r==3)
        buf=io.BytesIO()
        im.save(buf,"PNG")
        name=f"font/panel_{idx}_{rows}.png"
        files["assets/guild/textures/"+name]=buf.getvalue()
        providers.append(dict(type="bitmap",file="guild:"+name,ascent=13,height=h,chars=[chr(0xe110+idx*6+rows-1)]))
import pets
pets.build(files)
import slots
slots.build(files,providers)
import shapes
shapes.build(files,providers)
import backdrop
backdrop.build(files)
import banners
banners.build(files,(root/"screens.txt").read_text().split())
for lang in ("en_us en_gb en_au en_ca en_nz es_es es_mx fr_fr fr_ca de_de it_it pt_br pt_pt nl_nl "
             "pl_pl ru_ru sv_se da_dk no_no fi_fi tr_tr ja_jp ko_kr zh_cn zh_tw").split():
    path=f"assets/minecraft/lang/{lang}.json"
    words=json.loads(files[path]) if path in files else {}
    words["container.inventory"]=""
    files[path]=json.dumps(words).encode()
files["assets/guild/font/menu.json"]=json.dumps(dict(providers=providers)).encode()
sounds={}
for f in sorted((root/"ui").glob("*.ogg")):
    files["assets/guild/sounds/ui/"+f.name]=f.read_bytes()
    sounds["ui."+f.stem]=dict(sounds=["guild:ui/"+f.stem])
files["assets/guild/sounds.json"]=json.dumps(sounds).encode()
# Hand-finished art the scripts above do not draw. Copied last, so a rebuild
# cannot quietly drop or flatten it.
import re
static=root/"static"
for f in sorted(static.rglob("*")):
    if f.is_file(): files[f.relative_to(static).as_posix()]=f.read_bytes()
# Effect and trail icons and the trim templates are drawn flat; give them depth.
import solid
for name in [n for n in files if re.match(r"assets/guild/models/item/(effect|trail|trim)/",n)]:
    data=json.loads(files[name])
    if data.get("parent")!="minecraft:item/generated": continue
    texture=data["textures"]["layer0"]
    art=Image.open(io.BytesIO(files["assets/guild/textures/"+texture.split(":")[1]+".png"])).convert("RGBA")
    art=art.crop((0,0,art.width,art.width))
    files[name]=json.dumps(solid.model(texture,solid.puffed(art),art.width,solid.ICON_GUI),separators=(",",":")).encode()
# Light theme: the same panels and banners with their lightness turned over,
# so hues survive. Made last, from the finished art. The plugin picks the
# light glyph for players who chose it: panels 0xEA00, banners 0xED00.
import light
light.build(files)
import takeover_items
import verity_block
takeover_items.build(files)
verity_block.build(files)
# Newer games want the range spelled out this way as well.
meta=json.loads(files["pack.mcmeta"].decode("utf-8-sig"))
meta["pack"].update(min_format=15,max_format=99,supported_formats=[15,99])
files["pack.mcmeta"]=json.dumps(meta,indent=2).encode()
# A single name the game cannot read throws away the whole font or model that
# uses it, without a word to the server, so stop here instead.
import re
bad=sorted(n for n in files if n.startswith("assets/") and not re.fullmatch(r"[a-z0-9/._-]+",n))
assert not bad, f"names the game will refuse: {bad[:8]}"
temp=archive.with_suffix(".new")
with zipfile.ZipFile(temp,"w",zipfile.ZIP_DEFLATED) as z:
    for n,b in files.items():
        z.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),b,compress_type=zipfile.ZIP_DEFLATED)
temp.replace(archive)
