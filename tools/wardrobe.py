"""Original Guild wardrobe geometry, chest props, and equipment overlays."""
import io,json
import crates
from PIL import Image, ImageDraw

THEMES=['ember','glacier','grove','eclipse']
COLORS=[['#49182a','#98242a','#fa5728','#ffb938','#fff6a4'],
        ['#112756','#2859a9','#37b5eb','#90f5ff','#f2ffff'],
        ['#183432','#236040','#73bd38','#cbf662','#fff3bb'],
        ['#221642','#542473','#934bd1','#f084ff','#fff8d4']]

def build(files):
    crates.build(files)
    def write(path,obj):
        files['assets/guild/'+path+'.json']=json.dumps(obj,separators=(',',':')).encode()
    def png(path,im):
        b=io.BytesIO()
        im.save(b,'PNG')
        files['assets/guild/textures/'+path+'.png']=b.getvalue()
    for index,(theme,c) in enumerate(zip(THEMES,COLORS)):
        im=Image.new('RGB',(16,16),c[0])
        d=ImageDraw.Draw(im)
        for i,color in enumerate(c):
            d.rectangle((3*i,0,3*i+2,15),fill=color)
        # A glint that runs down every face of the chest and hat, then rests.
        frames=16
        strip=Image.new('RGB',(16,16*frames))
        for f in range(frames):
            frame=im.copy()
            for y in range(16):
                gap=abs(y-(f*2-4))
                if f<12 and gap<=1:
                    for x in range(16):
                        r,g,b=frame.getpixel((x,y))
                        k=.6 if gap==0 else .3
                        frame.putpixel((x,y),(int(r+(255-r)*k),int(g+(255-g)*k),int(b+(255-b)*k)))
            strip.paste(frame,(0,16*f))
        png('item/'+theme,strip)
        files['assets/guild/textures/item/'+theme+'.png.mcmeta']=json.dumps({'animation':{
            'frametime':2,'frames':[dict(index=f,time=30 if f==15 else 2) for f in range(frames)]}}).encode()
        parts=[]
        def box(x,y,z,w,h,l,k):
            faces={}
            for f in ['north','south','west','east','up','down']:
                u=k*3+0.5
                faces[f]=dict(uv=[u,1,u+2,15],texture='#skin')
            parts.append({'from':[x,y,z],'to':[x+w,y+h,z+l],'faces':faces})
        def export(name,scale,lift):
            model='item/'+name
            write('models/'+model,dict(textures=dict(skin='guild:item/'+theme,particle='guild:item/'+theme),
                elements=parts,display=dict(gui=dict(rotation=[23,145,0],translation=[0,lift,0],scale=[scale]*3))))
            write('items/'+name,dict(model=dict(type='minecraft:model',model='guild:'+model)))
            parts.clear()
        badge=[['00100','01101','11111','10111','01110'],['10101','01110','11111','01110','10101'],
               ['00111','01111','11110','11100','10000'],['01110','11000','11000','11001','01110']][index]
        if index==0: # Firedrake horns and brow
            box(.7,12,.7,14.6,2,14.6,0)
            box(.6,12,.5,14.8,.6,15,2)
            for x,s in [(1,-1),(12,1)]:
                for j in range(4):box(x+s*j,14+j*1.4,4+j,3-j*.45,1.6,4-j*.5,j+1)
            for j in range(3):box(6+j,13+j,.1,4-2*j if j<2 else 1,1,.8,2+j)
        elif index==1: # Ice fox ears
            box(.8,13,.8,14.4,1.8,14.4,1)
            for x in [1,10]:
                for j in range(4):
                    box(x+j*.5,14.6+j*1.35,4,5-j,1.4,3,2 if j<3 else 4)
                    if j<3:box(x+1+j*.5,14.7+j*1.35,3.8,3-j,1.2,.3,3)
        elif index==2: # Forest ranger cap and curled plume
            box(-1,14,-1,18,.8,18,0)
            box(1,14.8,1,14,2,14,2)
            box(2,16.8,2,12,1.4,12,1)
            box(4,18.2,3,8,1,10,2)
            for j in range(5):box(12+j*.8,15+j,3+j*.45,2,2,1,3 if j<4 else 4)
        else: # Floating eclipse diadem
            for x,z,w,l in [(0,0,16,1),(0,15,16,1),(0,1,1,14),(15,1,1,14)]:
                box(x,14,z,w,1.6,l,2)
                box(x,14,z,w,.45,l,4)
            for x in [0,4,7,11,15]:
                h=5 if x==7 else 3
                box(x,15.6,0,1,h,1,3)
                box(x,16.1+h,0,1,1,1,4)
            box(6.5,13,-.5,3,3,1,1)
            box(7,13.5,-1,2,2,.6,4)
        export('hat/'+theme,.68,-5.2)
        # Equipment UV islands. Draw on top of the actual vanilla armor material.
        for layer in ['humanoid','humanoid_leggings']:
            skin=Image.new('RGBA',(64,32))
            d=ImageDraw.Draw(skin)
            for x,y,w,h in [(8,8,8,8),(24,8,8,8),(20,20,8,12),(32,20,8,12),
                            (4,20,4,12),(12,20,4,12),(44,20,4,12),(52,20,4,12)]:
                d.line((x,y,x+w-1,y),fill=c[3])
                d.line((x,y+h-2,x+w-1,y+h-2),fill=c[2])
                for j in range(w):
                    a=min(j,w-1-j)
                    v=[(j*3+2)%5,a,(j//2)%2*2,3-a][index]
                    d.point((x+j,y+1+v),fill=c[4])
                    d.point((x+j,y+2+v),fill=c[2])
            for y,row in enumerate(badge):
                for x,k in enumerate(row):
                    if k=='1': d.point((21+x,25+y),fill=c[3 if y!=2 else 4])
            png('entity/equipment/'+layer+'/trim/'+theme,skin)
        for base in ['diamond','netherite','iron','gold','chainmail','copper']:
            write('equipment/trim/'+theme+'_'+base,dict(layers={layer:[dict(texture='minecraft:'+base),
                dict(texture='guild:trim/'+theme)] for layer in ['humanoid','humanoid_leggings']}))
