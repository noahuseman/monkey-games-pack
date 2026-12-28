"""Rebuild the scoped menu font and sounds, preserving the rest of the server pack."""
from pathlib import Path
import io, json, zipfile
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
archive = root.parent / "monkeygames-pack.zip"
with zipfile.ZipFile(archive) as z:
    files = {n:z.read(n) for n in z.namelist() if not n.startswith("assets/guild/")}

# Title origin (8,6), bitmap baseline y=13. Slots begin at x=8,y=18.
providers = [{"type":"space","advances":{"\ue100":-8,"\ue101":-169}}]
themes = [
    ("174143","57e5bc","ffd275"), ("482536","ff8463","ffcf73"),
    ("163858","62dafe","baffda"), ("372659","c39bff","ffcf64"),
    ("302f46","ffd264","78e1cd")]
for idx,colors in enumerate(themes):
    dark,light,gold = ["#"+v for v in colors]
    for rows in range(1,7):
        h = rows*18+114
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
        for r in range(rows):
            for col in range(9):
                slot(8+18*col,18+18*r,idx==4 and r in (3,5))
        base=18*rows
        box(7,base+18,162,11,light)
        for i in range(5):
            box(143+5*i,base+19,2,9,dark)
            box(145+5*i,base+19,1,5,dark)
        for r in range(4):
            for col in range(9):
                slot(8+18*col,base+31+18*r+(4 if r==3 else 0),r==3)
        buf=io.BytesIO()
        im.save(buf,"PNG")
        name=f"font/panel_{idx}_{rows}.png"
        files["assets/guild/textures/"+name]=buf.getvalue()
        providers.append(dict(type="bitmap",file="guild:"+name,ascent=13,height=h,chars=[chr(0xe110+idx*6+rows-1)]))
files["assets/guild/font/menu.json"]=json.dumps(dict(providers=providers)).encode()
sounds={}
for f in sorted((root/"ui").glob("*.ogg")):
    files["assets/guild/sounds/ui/"+f.name]=f.read_bytes()
    sounds["ui."+f.stem]=dict(sounds=["guild:ui/"+f.stem])
files["assets/guild/sounds.json"]=json.dumps(sounds).encode()
# Pixel-art wardrobe chests with distinct lid badges.
for name,base,edge,badge in [
    ("hats","#994521","#ffbf43",["10101","11111","11111"]),
    ("wins","#6d35ac","#df8bff",["00100","11111","01110","01010"]),
    ("trims","#156b76","#52ffda",["11011","01110","01110","01010"])]:
    im=Image.new("RGBA",(16,16))
    d=ImageDraw.Draw(im)
    box(0,3,16,12,"#111226")
    box(1,2,14,1,"#111226")
    box(1,4,14,10,base)
    box(2,3,12,1,edge)
    box(1,4,1,10,edge)
    box(14,4,1,10,edge)
    box(1,8,14,1,"#171729")
    box(2,13,12,1,edge)
    box(4,4,8,7,"#242038")
    for y,line in enumerate(badge):
        for x,c in enumerate(line):
            if c=="1": box(5+x,5+y,1,1,edge)
    box(7,10,2,2,"#fff6c2")
    b=io.BytesIO()
    im.save(b,"PNG")
    files[f"assets/guild/textures/item/{name}.png"]=b.getvalue()
    files[f"assets/guild/models/item/{name}.json"]=json.dumps(dict(parent="minecraft:item/generated",textures=dict(layer0="guild:item/"+name))).encode()
    files[f"assets/guild/items/{name}.json"]=json.dumps(dict(model=dict(type="minecraft:model",model="guild:item/"+name))).encode()
temp=archive.with_suffix(".new")
with zipfile.ZipFile(temp,"w",zipfile.ZIP_DEFLATED) as z:
    for n,b in files.items():
        z.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),b,compress_type=zipfile.ZIP_DEFLATED)
temp.replace(archive)
