"""The crate slot machine: one cabinet picture per crate and chasing bulbs.

The cabinet is a font glyph behind a six row chest, so its reel windows sit
under slots 2, 4 and 6 of rows 1 to 3. SlotMachine.java places the items.
"""
import io,json
from PIL import Image, ImageDraw, ImageFont

THEMES=[('FIRE CRATE','#3b0f16','#8f2a24','#ff8943','#ffd36a'),
        ('GLACIER CRATE','#0d1d3f','#23508f','#79edff','#dffaff'),
        ('GROVE CRATE','#0f2a20','#27603a','#a4f05d','#eaffc2'),
        ('ECLIPSE CRATE','#1b0f33','#492174','#e490ff','#ffd9ff')]

def build(files,providers):
    def png(path,im):
        b=io.BytesIO(); im.save(b,'PNG'); files['assets/guild/textures/'+path]=b.getvalue()
    for index,(title,dark,mid,glow,pale) in enumerate(THEMES):
        im=Image.new('RGBA',(176,222),(0,0,0,0)); d=ImageDraw.Draw(im)
        d.rounded_rectangle((0,0,175,221),8,fill=dark,outline=glow,width=2)
        d.rounded_rectangle((4,4,171,128),6,fill=mid,outline=pale)
        # Marquee.
        d.rectangle((24,3,151,15),fill=dark,outline=glow)
        font=ImageFont.load_default()
        width=d.textlength(title,font=font)
        d.text(((176-width)//2,3),title,font=font,fill=pale)
        # Three reel windows.
        for col in (2,4,6):
            x=8+18*col
            d.rectangle((x-4,32,x+19,90),fill='#0a0c14',outline=glow)
            for y in range(34,89):
                k=1-abs(y-61)/34
                d.line((x-2,y,x+17,y),fill=tuple(int(28+k*190) for _ in range(3)))
        # Payline, with an arrow at each end.
        for x in (30,62,98,134):
            d.line((x,62,x+10,62),fill=pale)
        d.polygon([(19,55),(29,62),(19,69)],fill=glow,outline=pale)
        d.polygon([(156,55),(146,62),(156,69)],fill=glow,outline=pale)
        # The win tray under the reels, and the two buttons beside it.
        d.rounded_rectangle((74,86,101,109),4,fill=dark,outline=pale,width=2)
        for x in (44,116):   # slots 47 and 51
            d.rounded_rectangle((x-2,106,x+19,125),3,fill=dark,outline=glow)
        for x in range(10,62,8):
            d.rectangle((x,96,x+3,99),fill=glow)
            d.rectangle((175-x-3,96,175-x,99),fill=glow)
        # The player's own slots along the foot of the cabinet.
        for row in range(4):
            y=140+18*row+(4 if row==3 else 0)
            for col in range(9):
                x=8+18*col
                d.rectangle((x-1,y-1,x+16,y+16),fill='#10131f',outline=mid)
        png(f'font/slot_{index}.png',im)
        providers.append(dict(type='bitmap',file=f'guild:font/slot_{index}.png',ascent=13,height=222,
                              chars=[chr(0xF100+index)]))
    # Bulbs: three timings, so neighbours light one after another.
    for lit in range(3):
        im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
        if lit==0:
            d.ellipse((2,2,13,13),fill='#ffcb3d55')
            d.ellipse((4,4,11,11),fill='#fff6b8',outline='#ffb52e')
            d.point([(6,6),(7,6),(6,7)],fill='#ffffff')
        else:
            d.ellipse((4,4,11,11),fill='#8a6a2c' if lit==1 else '#5a4520',outline='#3a2c12')
        png(f'item/bulb_{lit}.png',im)
        files[f'assets/guild/models/item/slot/bulb_{lit}.json']=json.dumps(dict(
            parent='minecraft:item/generated',textures=dict(layer0=f'guild:item/bulb_{lit}'))).encode()
        files[f'assets/guild/items/slot/bulb_{lit}.json']=json.dumps(dict(model=dict(
            type='minecraft:model',model=f'guild:item/slot/bulb_{lit}'))).encode()
